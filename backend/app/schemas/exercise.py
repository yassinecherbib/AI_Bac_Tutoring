from pydantic import BaseModel
from typing import Optional


# --- Requests ---


class ExerciseCreate(BaseModel):
    exam_id: str
    exercise_number: int
    title: Optional[str] = None
    topic: str
    question_text: str
    question_image_url: Optional[str] = None
    max_points: float


class ExerciseUpdate(BaseModel):
    exercise_number: Optional[int] = None
    title: Optional[str] = None
    topic: Optional[str] = None
    question_text: Optional[str] = None
    question_image_url: Optional[str] = None
    max_points: Optional[float] = None


class OfficialCorrectionCreate(BaseModel):
    content: str
    key_steps: Optional[list[str]] = None
    key_concepts: Optional[list[str]] = None


class OfficialCorrectionUpdate(BaseModel):
    content: Optional[str] = None
    key_steps: Optional[list[str]] = None
    key_concepts: Optional[list[str]] = None


# --- Responses ---


class OfficialCorrectionResponse(BaseModel):
    id: str
    exercise_id: str
    content: str
    key_steps: Optional[list] = None
    key_concepts: Optional[list] = None
    created_at: str
    updated_at: str


class ExerciseResponse(BaseModel):
    id: str
    exam_id: str
    exercise_number: int
    title: Optional[str] = None
    topic: str
    question_text: str
    question_image_url: Optional[str] = None
    max_points: float
    created_at: str
    official_correction: Optional[OfficialCorrectionResponse] = None
