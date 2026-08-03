from fastapi import APIRouter, Depends
from app.database import get_db
from app.utils.auth import get_current_user, require_admin
from app.utils.exceptions import NotFoundError
from app.utils.ownership import resolve_submission_owner, require_owner
from app.services.ai_service import generate_correction

router = APIRouter()


@router.get("/{submission_id}")
async def get_correction(
    submission_id: str,
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db),
):
    """Fetch correction for a submission. Owner-scoped: the correction is
    returned only when the submission belongs to the authenticated student."""
    owner_id = resolve_submission_owner(db, submission_id)
    require_owner(owner_id, current_user)

    result = (
        db.table("ai_corrections")
        .select("*")
        .eq("submission_id", submission_id)
        .execute()
    )

    if not result.data:
        raise NotFoundError("Correction IA")

    return result.data[0]


@router.post("/{correction_id}/retry")
async def retry_correction(
    correction_id: str,
    admin: dict = Depends(require_admin),
    db=Depends(get_db),
):
    """Retry a failed AI correction. Admin only."""
    # Get the submission linked to this correction attempt
    correction = (
        db.table("ai_corrections")
        .select("*, submissions(*, exercises(*, official_corrections(*)))")
        .eq("id", correction_id)
        .execute()
    )

    if not correction.data:
        # Try to find by submission_id in case correction doesn't exist yet
        raise NotFoundError("Correction IA")

    return {"message": "Retry non implémenté dans cette version MVP"}
