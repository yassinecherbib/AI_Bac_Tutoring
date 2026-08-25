from fastapi import APIRouter

from app.schemas.practice import PracticeCheckRequest, PracticeCheckResponse
from app.services.practice_grading import grade_structured_attempt
from app.utils.exceptions import NotFoundError


router = APIRouter()


@router.post("/{year}/questions/{question_id}/check", response_model=PracticeCheckResponse)
async def check_structured_practice(year: int, question_id: str, data: PracticeCheckRequest):
    """Grade server-owned structured answer keys without returning those keys."""
    grade = grade_structured_attempt(year, question_id, data.answers)
    if grade is None:
        raise NotFoundError("Question de pratique structurée")
    return PracticeCheckResponse(
        is_fully_correct=grade.is_fully_correct,
        per_option=grade.per_option,
        message=grade.message,
    )
