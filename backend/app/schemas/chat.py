from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


# --- Requests ---


class ChatHistoryItem(BaseModel):
    role: Literal["USER", "ASSISTANT"]
    content: str = Field(min_length=1, max_length=8000)


class PracticeChatContext(BaseModel):
    year: int = Field(ge=2000, le=2100)
    exercise_number: int = Field(ge=1, le=20)
    question_text: str = Field(min_length=1, max_length=20000)
    topic: str = Field(default="Informatique", max_length=200)
    student_answer: str = Field(default="", max_length=12000)


class ChatMessageCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    content: str = Field(min_length=1, max_length=8000)
    student_work: Optional[str] = None
    ai_correction: Optional[str] = None
    official_correction: Optional[str] = None
    history: list[ChatHistoryItem] = Field(default_factory=list, max_length=10)
    practice_context: Optional[PracticeChatContext] = None


# --- Responses ---


class ChatMessageResponse(BaseModel):
    id: str
    correction_id: str
    user_id: str
    role: str
    content: str
    created_at: str
