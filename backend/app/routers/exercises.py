from fastapi import APIRouter, Depends, Query
from typing import Optional

from app.database import get_db
from app.schemas.exercise import (
    ExerciseCreate,
    ExerciseUpdate,
    OfficialCorrectionCreate,
    OfficialCorrectionUpdate,
)
from app.utils.auth import require_admin
from app.utils.exceptions import NotFoundError

router = APIRouter()


@router.get("/")
async def list_exercises(
    exam_id: Optional[str] = Query(None),
    topic: Optional[str] = Query(None),
    year: Optional[int] = Query(None),
    db=Depends(get_db),
):
    """List exercises. Filterable by exam_id, topic, or year."""
    query = db.table("exercises").select("*, exams(year, session)")

    if exam_id:
        query = query.eq("exam_id", exam_id)
    if topic:
        query = query.eq("topic", topic)

    result = query.order("exercise_number").execute()

    exercises = result.data

    # Filter by year if specified (through exam relation)
    if year:
        exercises = [
            ex for ex in exercises
            if ex.get("exams", {}).get("year") == year
        ]

    return {"exercises": exercises, "total": len(exercises)}


@router.get("/{exercise_id}")
async def get_exercise(exercise_id: str, db=Depends(get_db)):
    """Get a single exercise. Official correction is NOT exposed to students."""
    result = (
        db.table("exercises")
        .select("*, exams(year, session)")
        .eq("id", exercise_id)
        .execute()
    )

    if not result.data:
        raise NotFoundError("Exercice")

    return result.data[0]


@router.post("/", status_code=201)
async def create_exercise(
    data: ExerciseCreate,
    admin: dict = Depends(require_admin),
    db=Depends(get_db),
):
    """Create a new exercise. Admin only."""
    # Verify exam exists
    exam = db.table("exams").select("id").eq("id", data.exam_id).execute()
    if not exam.data:
        raise NotFoundError("Examen")

    exercise_data = data.model_dump()
    result = db.table("exercises").insert(exercise_data).execute()
    return result.data[0]


@router.patch("/{exercise_id}")
async def update_exercise(
    exercise_id: str,
    data: ExerciseUpdate,
    admin: dict = Depends(require_admin),
    db=Depends(get_db),
):
    """Update an exercise. Admin only."""
    existing = db.table("exercises").select("id").eq("id", exercise_id).execute()
    if not existing.data:
        raise NotFoundError("Exercice")

    update_data = data.model_dump(exclude_none=True)
    result = (
        db.table("exercises").update(update_data).eq("id", exercise_id).execute()
    )
    return result.data[0]


@router.delete("/{exercise_id}", status_code=204)
async def delete_exercise(
    exercise_id: str,
    admin: dict = Depends(require_admin),
    db=Depends(get_db),
):
    """Delete an exercise. Admin only."""
    existing = db.table("exercises").select("id").eq("id", exercise_id).execute()
    if not existing.data:
        raise NotFoundError("Exercice")

    db.table("exercises").delete().eq("id", exercise_id).execute()
    return None


# --- Official Correction ---


@router.post("/{exercise_id}/correction", status_code=201)
async def add_official_correction(
    exercise_id: str,
    data: OfficialCorrectionCreate,
    admin: dict = Depends(require_admin),
    db=Depends(get_db),
):
    """Add or update the official correction for an exercise. Admin only."""
    # Check exercise exists
    exercise = db.table("exercises").select("id").eq("id", exercise_id).execute()
    if not exercise.data:
        raise NotFoundError("Exercice")

    # Check if correction already exists
    existing = (
        db.table("official_corrections")
        .select("id")
        .eq("exercise_id", exercise_id)
        .execute()
    )

    correction_data = {
        "exercise_id": exercise_id,
        "content": data.content,
        "key_steps": data.key_steps,
        "key_concepts": data.key_concepts,
    }

    if existing.data:
        # Update existing correction
        result = (
            db.table("official_corrections")
            .update(correction_data)
            .eq("exercise_id", exercise_id)
            .execute()
        )
    else:
        # Insert new correction
        result = db.table("official_corrections").insert(correction_data).execute()

    return result.data[0]


@router.get("/{exercise_id}/correction")
async def get_official_correction(
    exercise_id: str,
    admin: dict = Depends(require_admin),
    db=Depends(get_db),
):
    """Get the official correction for an exercise. Admin only."""
    result = (
        db.table("official_corrections")
        .select("*")
        .eq("exercise_id", exercise_id)
        .execute()
    )

    if not result.data:
        raise NotFoundError("Correction officielle")

    return result.data[0]
