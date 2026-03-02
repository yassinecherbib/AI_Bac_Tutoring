from pydantic import BaseModel
from typing import Optional
from enum import Enum


class SessionEnum(str, Enum):
    PRINCIPALE = "PRINCIPALE"
    CONTROLE = "CONTROLE"


# --- Requests ---


class ExamCreate(BaseModel):
    year: int
    session: SessionEnum = SessionEnum.PRINCIPALE
    description: Optional[str] = None


class ExamUpdate(BaseModel):
    year: Optional[int] = None
    session: Optional[SessionEnum] = None
    description: Optional[str] = None
    pdf_url: Optional[str] = None


# --- Responses ---


class ExamResponse(BaseModel):
    id: str
    year: int
    session: str
    pdf_url: Optional[str] = None
    description: Optional[str] = None
    created_at: str
    created_by_id: str
    exercise_count: Optional[int] = None


class ExamListResponse(BaseModel):
    exams: list[ExamResponse]
    total: int
