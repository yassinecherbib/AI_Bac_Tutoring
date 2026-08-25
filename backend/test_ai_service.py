import unittest
import inspect
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import httpx
from groq import (
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    BadRequestError,
    PermissionDeniedError,
    RateLimitError,
)

from app.services import ai_service


def groq_response(content: str):
    return SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content=content))],
        usage=SimpleNamespace(
            prompt_tokens=1,
            completion_tokens=1,
            prompt_tokens_details=None,
        ),
    )


def status_error(error_type, status: int):
    request = httpx.Request(
        "POST", "https://api.groq.com/openai/v1/chat/completions"
    )
    response = httpx.Response(
        status,
        request=request,
        headers={"x-request-id": "provider-request-id"},
    )
    return error_type("provider failure", response=response, body={})


def fake_client(*effects):
    create = AsyncMock(side_effect=list(effects))
    return SimpleNamespace(
        chat=SimpleNamespace(completions=SimpleNamespace(create=create))
    )


class GroqHardeningTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.original_clients = ai_service._clients
        self.original_index = ai_service._current_client_idx
        ai_service._current_client_idx = 0

    def tearDown(self):
        ai_service._clients = self.original_clients
        ai_service._current_client_idx = self.original_index

    async def test_uses_current_model_and_max_completion_tokens(self):
        client = fake_client(groq_response('{"ok": true}'))
        ai_service._clients = [client]

        result = await ai_service._call_groq(
            messages=[{"role": "user", "content": "hello"}],
            temperature=0.2,
            max_tokens=321,
            label="Tutor",
            model="openai/gpt-oss-120b",
        )

        self.assertEqual(result, '{"ok": true}')
        kwargs = client.chat.completions.create.await_args.kwargs
        self.assertEqual(kwargs["model"], "openai/gpt-oss-120b")
        self.assertEqual(kwargs["max_completion_tokens"], 321)
        self.assertNotIn("max_tokens", kwargs)

    async def test_rate_limit_rotates_to_the_next_key(self):
        first = fake_client(status_error(RateLimitError, 429))
        second = fake_client(groq_response('{"ok": true}'))
        ai_service._clients = [first, second]

        result = await ai_service._call_groq([], 0, 10, label="Tutor")

        self.assertEqual(result, '{"ok": true}')
        first.chat.completions.create.assert_awaited_once()
        second.chat.completions.create.assert_awaited_once()

    async def test_key_specific_auth_failures_rotate(self):
        for error_type, status in (
            (AuthenticationError, 401),
            (PermissionDeniedError, 403),
        ):
            with self.subTest(error_type=error_type.__name__):
                first = fake_client(status_error(error_type, status))
                second = fake_client(groq_response('{"ok": true}'))
                ai_service._clients = [first, second]
                ai_service._current_client_idx = 0

                result = await ai_service._call_groq([], 0, 10, label="Tutor")

                self.assertEqual(result, '{"ok": true}')
                second.chat.completions.create.assert_awaited_once()

    async def test_bad_request_fails_without_rotating(self):
        first = fake_client(status_error(BadRequestError, 400))
        second = fake_client(groq_response('{"ok": true}'))
        ai_service._clients = [first, second]

        with self.assertRaises(ai_service.AIUpstreamError) as raised:
            await ai_service._call_groq([], 0, 10, label="Tutor")

        self.assertEqual(raised.exception.code, "AI_MODEL_REQUEST_INVALID")
        self.assertFalse(raised.exception.retryable)
        second.chat.completions.create.assert_not_awaited()

    async def test_timeout_retries_once_even_with_one_key(self):
        request = httpx.Request(
            "POST", "https://api.groq.com/openai/v1/chat/completions"
        )
        client = fake_client(
            APITimeoutError(request),
            groq_response('{"ok": true}'),
        )
        ai_service._clients = [client]

        with patch.object(ai_service.asyncio, "sleep", new=AsyncMock()):
            result = await ai_service._call_groq([], 0, 10, label="Tutor")

        self.assertEqual(result, '{"ok": true}')
        self.assertEqual(client.chat.completions.create.await_count, 2)

    async def test_server_error_retries_once(self):
        client = fake_client(
            status_error(APIStatusError, 503),
            groq_response('{"ok": true}'),
        )
        ai_service._clients = [client]

        with patch.object(ai_service.asyncio, "sleep", new=AsyncMock()):
            result = await ai_service._call_groq([], 0, 10, label="Tutor")

        self.assertEqual(result, '{"ok": true}')
        self.assertEqual(client.chat.completions.create.await_count, 2)

    async def test_verifier_uses_supported_model_and_validates_fields(self):
        valid = {
            "correct": False,
            "partial": True,
            "score_fraction": 0.5,
            "errors": [],
            "missing_concepts": [],
            "hint_direction": "continue",
        }
        import json

        client = fake_client(groq_response(json.dumps(valid)))
        ai_service._clients = [client]

        result = await ai_service.verify_student_answer("q", "a", "official")

        self.assertEqual(result, valid)
        kwargs = client.chat.completions.create.await_args.kwargs
        self.assertEqual(kwargs["model"], "openai/gpt-oss-120b")

    async def test_malformed_verifier_response_is_diagnostic_failure(self):
        client = fake_client(groq_response('{"correct": true}'))
        ai_service._clients = [client]

        with self.assertRaises(ai_service.AIUpstreamError) as raised:
            await ai_service.verify_student_answer("q", "a", "official")

        self.assertEqual(raised.exception.code, "AI_VERIFIER_INVALID_RESPONSE")

    def test_malformed_tutor_json_never_becomes_a_fake_reply(self):
        with self.assertRaises(ai_service.AIUpstreamError) as raised:
            ai_service._safe_extract_reply("not-json")

        self.assertEqual(raised.exception.code, "AI_TUTOR_INVALID_RESPONSE")

    def test_placeholder_tutor_json_is_an_invalid_upstream_response(self):
        with self.assertRaises(ai_service.AIUpstreamError) as raised:
            ai_service._safe_extract_reply(
                '{"tutor_reply":"your socratic response here", "leaked_solution":false}'
            )

        self.assertEqual(raised.exception.code, "AI_TUTOR_INVALID_RESPONSE")

    def test_chat_response_contract_has_no_alias_kwargs(self):
        signature = inspect.signature(ai_service.generate_chat_response)

        self.assertNotIn(
            "kwargs",
            [parameter.name for parameter in signature.parameters.values()
             if parameter.kind is inspect.Parameter.VAR_KEYWORD],
        )

    def test_failure_log_does_not_include_exception_message(self):
        error = RuntimeError("secret-key student-answer official-answer")
        with patch.object(ai_service.logger, "error") as log_error:
            ai_service._log_groq_failure(
                error,
                label="Tutor",
                model="model",
                key_index=0,
                attempt=1,
                elapsed=0.1,
            )

        rendered = repr(log_error.call_args)
        self.assertNotIn("secret-key", rendered)
        self.assertNotIn("student-answer", rendered)
        self.assertNotIn("official-answer", rendered)


if __name__ == "__main__":
    unittest.main()
