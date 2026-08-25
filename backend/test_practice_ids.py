import unittest

from app.utils.practice_ids import parse_practice_id


class PracticeIdParserTests(unittest.TestCase):
    def test_parses_year_question_and_embedded_exercise(self):
        parsed = parse_practice_id("practice-2019-ex1-q1")

        self.assertIsNotNone(parsed)
        self.assertEqual(parsed.year, 2019)
        self.assertEqual(parsed.question_id, "ex1-q1")
        self.assertEqual(parsed.exercise_number, 1)

    def test_parses_problem_as_exercise_three(self):
        parsed = parse_practice_id("practice-2019-probleme")

        self.assertIsNotNone(parsed)
        self.assertEqual(parsed.exercise_number, 3)

    def test_rejects_malformed_or_regular_ids(self):
        self.assertIsNone(parse_practice_id("regular-exercise-id"))
        self.assertIsNone(parse_practice_id("practice-19-ex1-q1"))
        self.assertIsNone(parse_practice_id("practice-2019-"))


if __name__ == "__main__":
    unittest.main()
