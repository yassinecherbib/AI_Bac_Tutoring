import unittest
from unittest.mock import AsyncMock, patch

from app.routers import chat
from app.schemas.chat import ChatMessageCreate


class FakeQuery:
    def __init__(self, db, table):
        self.db = db
        self.table = table
        self.selected = "*"
        self.operation = "select"

    def select(self, columns="*"):
        self.selected = columns
        return self

    def eq(self, _column, _value):
        return self

    def order(self, _column, desc=False):
        return self

    def limit(self, _count):
        return self

    def insert(self, payload):
        self.operation = "insert"
        self.payload = payload
        return self

    async def execute_async(self):
        self.db.calls.append((self.table, self.operation, self.selected, getattr(self, "payload", None)))
        if self.table == "ai_corrections" and self.selected == "submissions(user_id)":
            return Result([{"submissions": {"user_id": "user-1"}}])
        if self.table == "ai_corrections":
            return Result([{
                "id": "correction-1",
                "step_correct": "good",
                "step_break": "keep going",
                "submissions": {
                    "answer_text": "student answer",
                    "exercises": {
                        "question_text": "question",
                        "topic": "algorithmique",
                        "official_corrections": {"content": "server correction"},
                    },
                },
            }])
        if self.table == "chat_messages" and self.operation == "select":
            return Result([
                {"role": "ASSISTANT", "content": "older assistant"},
                {"role": "USER", "content": "older user"},
            ])
        if self.table == "chat_messages" and self.operation == "insert":
            if self.payload["role"] == "ASSISTANT":
                return Result([{
                    "id": "assistant-1",
                    "role": "ASSISTANT",
                    "content": self.payload["content"],
                    "correction_id": self.payload["correction_id"],
                    "user_id": "amir",
                    "created_at": "now",
                }])
            return Result([self.payload])
        raise AssertionError((self.table, self.operation, self.selected))


class Result:
    def __init__(self, data):
        self.data = data


class FakeDb:
    def __init__(self):
        self.calls = []

    def table(self, table):
        return FakeQuery(self, table)


class RegularChatWorkflowTests(unittest.IsolatedAsyncioTestCase):
    async def test_history_is_prior_only_and_server_correction_wins(self):
        db = FakeDb()
        tutor = AsyncMock(return_value=("reply", {"correct": False}))
        payload = ChatMessageCreate(
            content="current question",
            official_correction="browser supplied answer",
        )

        with patch.object(chat, "generate_chat_response", tutor):
            response = await chat.send_chat_message(
                "correction-1",
                payload,
                current_user={"id": "user-1"},
                db=db,
            )

        self.assertEqual(response["content"], "reply")
        kwargs = tutor.await_args.kwargs
        self.assertEqual(kwargs["student_message"], "current question")
        self.assertEqual(kwargs["chat_history"], [
            {"role": "USER", "content": "older user"},
            {"role": "ASSISTANT", "content": "older assistant"},
        ])
        self.assertEqual(kwargs["official_correction"], "server correction")
        self.assertNotIn("current question", [item["content"] for item in kwargs["chat_history"]])

        history_select = next(
            index for index, call in enumerate(db.calls)
            if call[0] == "chat_messages" and call[1] == "select"
        )
        user_insert = next(
            index for index, call in enumerate(db.calls)
            if call[0] == "chat_messages" and call[1] == "insert" and call[3]["role"] == "USER"
        )
        self.assertLess(history_select, user_insert)


if __name__ == "__main__":
    unittest.main()
