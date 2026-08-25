import unittest
from unittest.mock import AsyncMock, patch

from app.routers import submissions
from app.schemas.submission import SubmissionCreate
from app.services import rag_service


class Result:
    def __init__(self, data):
        self.data = data


class Query:
    def __init__(self, db, table, async_only=False):
        self.db = db
        self.table = table
        self.async_only = async_only
        self.operation = "select"
        self.payload = None

    def select(self, _columns="*"):
        return self

    def eq(self, _column, _value):
        return self

    def insert(self, payload):
        self.operation = "insert"
        self.payload = payload
        return self

    def update(self, payload):
        self.operation = "update"
        self.payload = payload
        return self

    def _result(self):
        if self.table == "exercises":
            return Result([{
                "id": "exercise-1",
                "exam_id": "exam-1",
                "exercise_number": 2,
                "question_text": "Resolved exercise question",
                "topic": "algorithmique",
                "max_points": 10,
            }])
        if self.table == "official_corrections":
            return Result([{
                "content": "Canonical correction for exercise 1",
                "key_concepts": ["boucle"],
            }])
        if self.table == "submissions" and self.operation == "insert":
            return Result([{"id": "submission-1", **self.payload}])
        if self.table == "ai_corrections" and self.operation == "insert":
            return Result([{"id": "correction-1", **self.payload}])
        return Result([])

    async def execute_async(self):
        self.db.calls.append((self.table, self.operation, self.payload, "async"))
        return self._result()

    def execute(self):
        self.db.calls.append((self.table, self.operation, self.payload, "sync"))
        return self._result()


class FakeDb:
    def __init__(self):
        self.calls = []

    def table(self, table):
        return Query(self, table)


class SubmissionWorkflowTests(unittest.IsolatedAsyncioTestCase):
    async def test_regular_submission_uses_resolved_exercise_correction_without_rag(self):
        db = FakeDb()
        generate = AsyncMock(return_value={"stepCorrect": "graded"})
        data = SubmissionCreate(
            exercise_id="exercise-1",
            answer_text="student answer",
            lang="FR",
        )

        with (
            patch.object(
                rag_service,
                "retrieve_official_answer",
                new=AsyncMock(side_effect=AssertionError("regular submissions must not use default RAG")),
            ),
            patch.object(submissions, "generate_correction", generate),
        ):
            response = await submissions.submit_answer(
                data,
                current_user={"id": "user-1"},
                db=db,
            )

        self.assertEqual(response["status"], "corrected")
        generate.assert_awaited_once()
        self.assertEqual(
            generate.await_args.kwargs["official"]["content"],
            "Canonical correction for exercise 1",
        )
        self.assertEqual(
            [call[2].get("status") for call in db.calls if call[0] == "submissions" and call[1] == "update"],
            ["CORRECTED"],
        )


if __name__ == "__main__":
    unittest.main()
