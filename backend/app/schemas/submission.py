from pydantic import BaseModel
from typing import Optional


# --- Requests ---


class SubmissionCreate(BaseModel):
    exercise_id: str
    answer_text: str
    lang: str = "FR"  # "FR" | "DZ"


# --- Responses ---


class AiCorrectionResponse(BaseModel):
    id: str
    submission_id: str
    step_correct: str
    step_break: str
    step_why_wrong: str
    step_principle: str
    step_solution: str
    step_recap: str
    language: str
    detected_errors: Optional[list] = None
    missing_concepts: Optional[list] = None
    prerequisite_topics: Optional[list] = None
    score_estimate: Optional[float] = None
    created_at: str


class SubmissionResponse(BaseModel):
    submission_id: str
    status: str
    correction: Optional[AiCorrectionResponse] = None


class SubmissionListItem(BaseModel):
    id: str
    exercise_id: str
    answer_text: str
    status: str
    submitted_at: str
    correction: Optional[AiCorrectionResponse] = None
