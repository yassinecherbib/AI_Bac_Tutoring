from fastapi import HTTPException, status

from app.utils.request_context import get_request_id


class NotFoundError(HTTPException):
    def __init__(self, resource: str = "Ressource"):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{resource} non trouvé(e)",
        )


class ConflictError(HTTPException):
    def __init__(self, detail: str = "Conflit de données"):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=detail,
        )


class AIServiceError(HTTPException):
    def __init__(
        self,
        message: str = "Service IA temporairement indisponible",
        *,
        code: str = "AI_TUTOR_UPSTREAM_ERROR",
        retryable: bool = True,
        request_id: str | None = None,
    ):
        super().__init__(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "code": code,
                "message": message,
                "retryable": retryable,
                "request_id": request_id or get_request_id(),
            },
        )


class BadRequestError(HTTPException):
    def __init__(self, detail: str = "Requête invalide"):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail,
        )
