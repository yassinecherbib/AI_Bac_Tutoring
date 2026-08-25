import unittest

from pydantic import ValidationError

from app.schemas.chat import ChatMessageCreate
from app.services import rag_service
from app.services.ai_service import _contains_official_material
from app.services.practice_grading import grade_structured_attempt


class RetrievalIdentityTests(unittest.TestCase):
    def test_scope_filter_includes_year_session_and_exercise(self):
        ref = rag_service.PracticeQuestionRef(2019, "principale", 2, "Question")
        self.assertEqual(rag_service._scope_filter(ref), {
            "year": {"$eq": 2019},
            "session": {"$eq": "PRINCIPALE"},
            "exercise_number": {"$eq": 2},
        })

    def test_wrong_session_hit_is_rejected_even_if_vector_search_returns_it(self):
        ref = rag_service.PracticeQuestionRef(2019, "PRINCIPALE", 2, "Question")
        hit = {
            "_score": 0.99,
            "fields": {"year": 2019, "session": "CONTROLE", "exercise_number": 2, "answer_text": "wrong"},
        }
        self.assertIsNone(rag_service._result_from_hit(hit, ref, "test"))

    def test_rag_cache_is_bounded(self):
        old_limit = rag_service.settings.RAG_CACHE_MAX_ENTRIES
        rag_service.settings.RAG_CACHE_MAX_ENTRIES = 2
        rag_service._RAG_CACHE.clear()
        try:
            for index in range(3):
                rag_service._cache_set((index,), {"answer_text": str(index)})
            self.assertEqual(len(rag_service._RAG_CACHE), 2)
        finally:
            rag_service.settings.RAG_CACHE_MAX_ENTRIES = old_limit
            rag_service._RAG_CACHE.clear()


class SafeBoundaryTests(unittest.TestCase):
    def test_legacy_regular_chat_context_is_rejected(self):
        with self.assertRaises(ValidationError):
            ChatMessageCreate(
                content="hello",
                turn_id="turn-12345678",
                official_correction="must not be accepted",
            )

    def test_structured_grade_never_returns_correct_values(self):
        grade = grade_structured_attempt(2019, "ex1-q1a", {"prop1": "V", "prop2": "F", "prop3": "F", "prop4": "V"})
        self.assertIsNotNone(grade)
        self.assertFalse(grade.is_fully_correct)
        self.assertNotIn("F", grade.message)

    def test_long_official_answer_fragment_is_treated_as_leak(self):
        official = "un deux trois quatre cinq six sept huit neuf dix onze douze treize"
        self.assertTrue(_contains_official_material("Voici: un deux trois quatre cinq six sept huit neuf dix onze douze", official))


if __name__ == "__main__":
    unittest.main()
