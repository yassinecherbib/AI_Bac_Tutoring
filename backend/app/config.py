import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    """Environment-backed configuration shared by the API and integrations."""

    # Supabase (server-only: never expose SUPABASE_SERVICE_KEY to browsers)
    SUPABASE_URL: str
    SUPABASE_SERVICE_KEY: str
    # Unused by the server-only architecture; kept optional for compatibility.
    SUPABASE_ANON_KEY: str = ""

    # Groq AI
    GROQ_API_KEY: str
    GROQ_API_KEY_1: str = ""
    GROQ_API_KEY_2: str = ""
    GROQ_API_KEY_3: str = ""
    GROQ_MODEL: str = "openai/gpt-oss-120b"
    # Keep the verifier on a model present in Groq's current catalog. The
    # previously used llama-3.3-70b-versatile was retired and returns 404.
    GROQ_VERIFIER_MODEL: str = "openai/gpt-oss-120b"

    # Pinecone (RAG)
    PINECONE_API_KEY: str
    PINECONE_INDEX_HOST: str = "tunibac-exercises-kp8pckz.svc.aped-4627-b74a.pinecone.io"
    RAG_CACHE_MAX_ENTRIES: int = 256

    # JWT
    JWT_SECRET: str
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours
    JWT_REFRESH_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days

    # CORS
    ALLOWED_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    @property
    def allowed_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
