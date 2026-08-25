from pydantic import BaseModel, Field


class PracticeCheckRequest(BaseModel):
    answers: dict[str, str] = Field(min_length=1, max_length=20)
    client_request_id: str = Field(min_length=8, max_length=128)


class PracticeCheckResponse(BaseModel):
    is_fully_correct: bool
    per_option: dict[str, bool]
    message: str
