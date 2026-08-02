import unittest
from unittest.mock import AsyncMock, patch

from app.routers import chat
from app.schemas.chat import ChatMessageCreate, PracticeChatContext
from app.services.ai_service import AIUpstreamError
from app.utils.exceptions import AIServiceError, BadRequestError


class DatabaseMustNotBeUsed:
    def table(self, _name):
        raise AssertionError("Practice follow-ups must not access chat tables")


def practice_payload(content: str, history=None):
    return ChatMessageCreate(
        content=content,
        history=history or [],
        practice_context=PracticeChatContext(
            year=2019,
            exercise_number=1,
            question_text="Question de test",
            topic="Exercice 1",
            student_answer="Réponse initiale",
        ),
    )


class PracticeChatTests(unittest.IsolatedAsyncioTestCase):
    async def test_ten_followups_do_not_write_chat_rows(self):
        rag = AsyncMock(return_value={"answer_text": "Correction serveur"})
        tutor = AsyncMock(side_effect=[(f"réponse {i}", None) for i in range(10)])

        with (
            patch.object(chat, "retrieve_official_answer", rag),
            patch.object(chat, "generate_chat_response", tutor),
        ):
            for turn in range(10):
                response = await chat.send_chat_message(
                    "practice-2019-ex1-q1",
                    practice_payload(f"message {turn}"),
                    current_user={"id": "user-1"},
                    db=DatabaseMustNotBeUsed(),
                )
                self.assertEqual(response["role"], "ASSISTANT")
                self.assertEqual(response["content"], f"réponse {turn}")

        self.assertEqual(rag.await_count, 10)
        self.assertEqual(tutor.await_count, 10)
        self.assertTrue(all(
            call.kwargs["official_correction"] == "Correction serveur"
            for call in tutor.await_args_list
        ))

    async def test_practice_id_context_mismatch_is_rejected(self):
        payload = practice_payload("hello")
        payload.practice_context.year = 2018

        with self.assertRaises(BadRequestError):
            await chat.send_chat_message(
                "practice-2019-ex1-q1",
                payload,
                current_user={"id": "user-1"},
                db=DatabaseMustNotBeUsed(),
            )

    async def test_upstream_failure_returns_stable_retryable_503(self):
        with (
            patch.object(
                chat,
                "retrieve_official_answer",
                new=AsyncMock(return_value={"answer_text": "server-only"}),
            ),
            patch.object(
                chat,
                "generate_chat_response",
                new=AsyncMock(side_effect=AIUpstreamError(
                    "AI_RATE_LIMITED", retryable=True, stage="Tutor"
                )),
            ),
        ):
            with self.assertRaises(AIServiceError) as raised:
                await chat.send_chat_message(
                    "practice-2019-ex1-q1",
                    practice_payload("hello"),
                    current_user={"id": "user-1"},
                    db=DatabaseMustNotBeUsed(),
                )

        self.assertEqual(raised.exception.status_code, 503)
        self.assertEqual(
            raised.exception.detail["code"], "AI_TUTOR_UPSTREAM_ERROR"
        )
        self.assertTrue(raised.exception.detail["retryable"])
        self.assertIn("request_id", raised.exception.detail)


if __name__ == "__main__":
    unittest.main()
