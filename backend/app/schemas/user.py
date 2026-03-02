from pydantic import BaseModel, EmailStr
from typing import Optional
from enum import Enum


class RoleEnum(str, Enum):
    STUDENT = "STUDENT"
    ADMIN = "ADMIN"


class LangEnum(str, Enum):
    FR = "FR"
    DZ = "DZ"


# --- Requests ---


class UserRegister(BaseModel):
    email: EmailStr
    password: str
    full_name: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenRefresh(BaseModel):
    refresh_token: str


# --- Responses ---


class UserResponse(BaseModel):
    id: str
    email: str
    full_name: str
    role: str
    preferred_lang: str
    created_at: str


class AuthTokens(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse
