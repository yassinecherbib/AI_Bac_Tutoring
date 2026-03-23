from typing import Optional
from pydantic import BaseModel


# --- Requests ---


class ChatMessageCreate(BaseModel):
    content: str
    student_work: Optional[str] = None
    ai_correction: Optional[str] = None
    official_correction: Optional[str] = None


# --- Responses ---


class ChatMessageResponse(BaseModel):
    id: str
    correction_id: str
    user_id: str
    role: str
    content: str
    created_at: str
