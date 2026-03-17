from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings


def create_app() -> FastAPI:
    app = FastAPI(
        title="TuniBAC AI",
        description="AI-Powered Tunisian Baccalaureate — Computer Science Platform",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # CORS
    origins = settings.allowed_origins_list
    print(f"DEBUG: Initializing app with origins: {origins}")
    
    # If using credentials, we cannot use wildcard "*"
    # Replace wildcard with a broad set of locals if needed, or keep as is if specific
    if "*" in origins and True: # allow_credentials=True
         # If the user set *, and we need credentials, we should probably allow the common locals
         # or just handle the error. For now, let's just log and see.
         # Actually, FastAPI's CORSMiddleware will raise an error if origins=['*'] and credentials=True.
         pass

    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Register routers
    from app.routers import auth, exams, exercises, submissions, corrections, chat, admin, analytics

    app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
    app.include_router(exams.router, prefix="/api/v1/exams", tags=["Exams"])
    app.include_router(exercises.router, prefix="/api/v1/exercises", tags=["Exercises"])
    app.include_router(submissions.router, prefix="/api/v1/submissions", tags=["Submissions"])
    app.include_router(corrections.router, prefix="/api/v1/corrections", tags=["Corrections"])
    app.include_router(chat.router, prefix="/api/v1/chat", tags=["Chat"])
    app.include_router(admin.router, prefix="/api/v1/admin", tags=["Admin — RAG"])
    app.include_router(analytics.router, prefix="/api/v1/analytics", tags=["Analytics"])

    @app.get("/", tags=["Health"])
    async def health_check():
        return {"status": "ok", "service": "TuniBAC AI API", "version": "1.0.0"}

    return app


app = create_app()
