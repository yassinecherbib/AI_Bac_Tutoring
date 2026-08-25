"""Parsing for the shared browser-held practice correction identifier."""

from dataclasses import dataclass
import re


_PRACTICE_ID = re.compile(r"^practice-(?P<year>\d{4})-(?P<question_id>.+)$")
_EXERCISE_ID = re.compile(r"(?:^|-)ex(?P<number>\d+)(?:-|$)")


@dataclass(frozen=True)
class PracticeId:
    year: int
    question_id: str
    exercise_number: int | None


def parse_practice_id(value: str) -> PracticeId | None:
    """Return the structured parts of a practice ID, or ``None`` if regular."""
    match = _PRACTICE_ID.fullmatch(value)
    if match is None:
        return None

    question_id = match.group("question_id").strip()
    if not question_id:
        return None

    exercise_match = _EXERCISE_ID.search(question_id)
    exercise_number = int(exercise_match.group("number")) if exercise_match else None
    if exercise_number is None and "probleme" in question_id.lower():
        exercise_number = 3

    return PracticeId(
        year=int(match.group("year")),
        question_id=question_id,
        exercise_number=exercise_number,
    )
