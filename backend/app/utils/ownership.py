"""
Reusable ownership authorization for student-scoped resources.

The backend connects with an elevated Supabase credential that bypasses RLS,
so application-level ownership checks are the only boundary between students.
Every helper returns 404 for non-owned resources to avoid confirming that
another student's record exists.
"""

from app.utils.exceptions import NotFoundError


def resolve_submission_owner(db, submission_id: str) -> str:
    """
    Return the user_id owning a submission, or raise NotFoundError.

    Only the id and user_id columns are fetched; no other student content is
    read while resolving ownership.
    """
    result = (
        db.table("submissions")
        .select("user_id")
        .eq("id", submission_id)
        .execute()
    )
    if not result.data:
        raise NotFoundError("Soumission")
    return result.data[0]["user_id"]


async def resolve_submission_owner_async(db, submission_id: str) -> str:
    """
    Async variant of resolve_submission_owner for coroutine call sites.
    """
    result = await (
        db.table("submissions")
        .select("user_id")
        .eq("id", submission_id)
        .execute_async()
    )
    if not result.data:
        raise NotFoundError("Soumission")
    return result.data[0]["user_id"]


async def resolve_correction_owner_async(db, correction_id: str) -> str:
    """
    Resolve the user_id owning a correction through its submission.

    The correction row itself carries no user_id; ownership must be joined
    through the linked submission. Raises NotFoundError when the correction
    or its submission does not exist, so callers never learn about foreign
    corrections by probing.
    """
    result = await (
        db.table("ai_corrections")
        .select("submissions(user_id)")
        .eq("id", correction_id)
        .execute_async()
    )
    if not result.data:
        raise NotFoundError("Correction IA")
    submission = result.data[0].get("submissions") or {}
    owner_id = submission.get("user_id")
    if not owner_id:
        raise NotFoundError("Correction IA")
    return owner_id


def require_owner(owner_id: str, current_user: dict) -> None:
    """Allow only the owner; raise 404 for any other user."""
    if owner_id != current_user["id"]:
        raise NotFoundError("Ressource")
