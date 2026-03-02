from pydantic import BaseModel


# --- Requests ---


class ChatMessageCreate(BaseModel):
    content: str


# --- Responses ---


class ChatMessageResponse(BaseModel):
    id: str
    correction_id: str
    user_id: str
    role: str
    content: str
    created_at: str
