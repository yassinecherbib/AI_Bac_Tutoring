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


def groq_response(content: str, finish_reason="stop"):
    return SimpleNamespace(
        choices=[SimpleNamespace(
            message=SimpleNamespace(content=content), finish_reason=finish_reason
        )],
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
        self.assertEqual(kwargs["reasoning_effort"], "low")
        self.assertEqual(kwargs["response_format"]["type"], "json_schema")
        self.assertTrue(kwargs["response_format"]["json_schema"]["strict"])
        self.assertNotIn("max_tokens", kwargs)

    def test_strict_schemas_preserve_existing_response_fields(self):
        fields = {
            "Verifier": {"correct", "partial", "score_fraction", "errors",
                         "missing_concepts", "hint_direction"},
            "Tutor": {"tutor_reply", "leaked_solution"},
            "Correction": {"stepCorrect", "stepBreak", "stepWhyWrong",
                           "stepPrinciple", "stepSolution", "stepRecap",
                           "detectedErrors", "missingConcepts",
                           "prerequisiteTopics", "scoreEstimate"},
        }
        for label, expected in fields.items():
            schema = ai_service._groq_response_format(
                "openai/gpt-oss-120b", label
            )["json_schema"]["schema"]
            self.assertEqual(set(schema["properties"]), expected)
            self.assertEqual(set(schema["required"]), expected)
            self.assertFalse(schema["additionalProperties"])

    async def test_other_models_do_not_receive_reasoning_effort(self):
        client = fake_client(groq_response('{"ok": true}'))
        ai_service._clients = [client]

        await ai_service._call_groq([], 0, 2048, model="other-model")

        self.assertNotIn(
            "reasoning_effort", client.chat.completions.create.await_args.kwargs
        )
        self.assertEqual(
            client.chat.completions.create.await_args.kwargs["response_format"],
            {"type": "json_object"},
        )

    async def test_json_generation_failure_retries_same_key_with_more_tokens(self):
        for body in (
            {"code": "json_validate_failed", "failed_generation":
             "max completion tokens reached before generating a valid document"},
            {"error": {"code": "json_validate_failed", "failed_generation":
                       "invalid generated document"}},
        ):
            with self.subTest(body=body):
                error = status_error(BadRequestError, 400)
                error.body = body
                first = fake_client(error, groq_response('{"ok": true}'))
                second = fake_client(groq_response('{"ok": true}'))
                ai_service._clients = [first, second]
                ai_service._current_client_idx = 0

                result = await ai_service._call_groq([], 0, 2048, label="Verifier")

                self.assertEqual(result, '{"ok": true}')
                calls = first.chat.completions.create.await_args_list
                self.assertEqual(len(calls), 2)
                self.assertEqual(calls[0].kwargs["max_completion_tokens"], 2048)
                self.assertEqual(calls[1].kwargs["max_completion_tokens"], 4096)
                second.chat.completions.create.assert_not_awaited()

    async def test_generation_recovery_is_bounded_for_errors_and_truncation(self):
        error = status_error(BadRequestError, 400)
        error.body = {"code": "json_validate_failed"}
        for failure in (error, groq_response('{"ok": true}', finish_reason="length")):
            with self.subTest(failure=type(failure).__name__):
                first = fake_client(failure, failure)
                second = fake_client(groq_response('{"ok": true}'))
                ai_service._clients = [first, second]
                ai_service._current_client_idx = 0

                with self.assertRaises(ai_service.AIUpstreamError) as raised:
                    await ai_service._call_groq([], 0, 4096, label="Tutor")

                self.assertEqual(raised.exception.code, "AI_TUTOR_INVALID_RESPONSE")
                self.assertTrue(raised.exception.retryable)
                self.assertEqual(first.chat.completions.create.await_count, 2)
                self.assertEqual(
                    first.chat.completions.create.await_args.kwargs[
                        "max_completion_tokens"], 8192
                )
                second.chat.completions.create.assert_not_awaited()

    async def test_truncated_success_is_retried_before_using_its_content(self):
        client = fake_client(
            groq_response('{"ok": false}', finish_reason="length"),
            groq_response('{"ok": true}'),
        )
        ai_service._clients = [client]

        result = await ai_service._call_groq([], 0, 350, label="Verifier")

        self.assertEqual(result, '{"ok": true}')
        self.assertEqual(client.chat.completions.create.await_count, 2)
        self.assertEqual(
            client.chat.completions.create.await_args.kwargs[
                "max_completion_tokens"], 2048
        )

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
        self.assertEqual(kwargs["max_completion_tokens"], 2048)

    async def test_malformed_verifier_response_is_diagnostic_failure(self):
        client = fake_client(groq_response('{"correct": true}'))
        ai_service._clients = [client]

        with self.assertRaises(ai_service.AIUpstreamError) as raised:
            await ai_service.verify_student_answer("q", "a", "official")

        self.assertEqual(raised.exception.code, "AI_VERIFIER_INVALID_RESPONSE")

    async def test_tutor_and_correction_have_reasoning_and_output_budget(self):
        client = fake_client(
            groq_response('{"tutor_reply":"Examinons ton raisonnement.",'
                          '"leaked_solution":false}'),
            groq_response('{"stepCorrect":"Continue"}'),
        )
        ai_service._clients = [client]

        await ai_service.generate_chat_response(question="q", student_message="why")
        await ai_service.generate_correction({}, {}, "answer")

        calls = client.chat.completions.create.await_args_list
        self.assertEqual(calls[0].kwargs["max_completion_tokens"], 2048)
        self.assertEqual(calls[1].kwargs["max_completion_tokens"], 4096)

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
        error.body = {"code": "json_validate_failed", "failed_generation":
                      "secret-key student-answer official-answer"}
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
