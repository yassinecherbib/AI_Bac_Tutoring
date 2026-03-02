from fastapi import HTTPException, status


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
    def __init__(self, detail: str = "Service IA indisponible"):
        super().__init__(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=detail,
        )


class BadRequestError(HTTPException):
    def __init__(self, detail: str = "Requête invalide"):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail,
        )
