import logging
import time
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.database import validate_supabase_config
from app.utils.request_context import get_request_id, reset_request_id, set_request_id


logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    """Create the API application and install request-wide middleware/routers."""

    validate_supabase_config()

    app = FastAPI(
        title="TuniBAC AI",
        description="AI-Powered Tunisian Baccalaureate — Computer Science Platform",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # CORS
    origins = settings.allowed_origins_list
    logger.info("app_initializing allowed_origin_count=%s", len(origins))
    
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
        expose_headers=["X-Process-Time", "X-Server-Stamps", "X-Request-ID"],
    )

    # Request correlation + timing. The ID is generated server-side so an
    # untrusted client cannot forge log correlations.
    @app.middleware("http")
    async def add_process_time_header(request: Request, call_next):
        request_id = uuid4().hex
        token = set_request_id(request_id)
        request.state.request_id = request_id
        start_perf = time.perf_counter()
        received_at = time.time()

        try:
            response = await call_next(request)
            process_time = time.perf_counter() - start_perf
            response.headers["X-Process-Time"] = f"{process_time:.4f}s"
            response.headers["X-Server-Stamps"] = (
                f"S2:{received_at:.4f} | S5:{time.time():.4f}"
            )
            response.headers["X-Request-ID"] = request_id
            logger.info(
                "request_complete request_id=%s method=%s path=%s status=%s elapsed=%.4f",
                request_id,
                request.method,
                request.url.path,
                response.status_code,
                process_time,
            )
            return response
        finally:
            reset_request_id(token)

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        """Return a redacted JSON error so browser clients keep CORS headers.

        Unhandled exceptions otherwise escape Starlette's CORS middleware and
        appear in browsers as a misleading network/CORS failure. Keep the
        server-side traceback in logs, but expose only a request-correlated,
        retry-safe error envelope to clients.
        """
        request_id = getattr(request.state, "request_id", get_request_id())
        logger.exception(
            "unhandled_request_exception request_id=%s method=%s path=%s",
            request_id,
            request.method,
            request.url.path,
            exc_info=exc,
        )
        return JSONResponse(
            status_code=500,
            content={
                "detail": {
                    "code": "INTERNAL_SERVER_ERROR",
                    "message": "Une erreur interne est survenue.",
                    "retryable": False,
                    "request_id": request_id,
                }
            },
            headers={"X-Request-ID": request_id},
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
