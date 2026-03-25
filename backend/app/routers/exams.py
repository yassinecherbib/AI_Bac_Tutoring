from fastapi import APIRouter, Depends, Query
from typing import Optional

from app.database import get_db
from app.schemas.exam import ExamCreate, ExamUpdate, ExamResponse, SectionEnum
from app.utils.auth import get_current_user, require_admin
from app.utils.exceptions import NotFoundError

router = APIRouter()


@router.get("/")
async def list_exams(
    year: Optional[int] = Query(None),
    session: Optional[str] = Query(None),
    section: Optional[SectionEnum] = Query(None),
    db=Depends(get_db),
):
    """List all exams. Public endpoint. Filterable by year, session, and section."""
    query = db.table("exams").select("*")

    if year:
        query = query.eq("year", year)
    if session:
        query = query.eq("session", session)
    if section:
        query = query.eq("section", section.value)

    result = query.order("year", desc=True).execute()

    exam_ids = [exam["id"] for exam in result.data]
    if not exam_ids:
        return {"exams": [], "total": 0}

    # Fetch exercise IDs in one go to prevent N+1 queries
    ex_result = (
        db.table("exercises")
        .select("exam_id")
        .in_("exam_id", exam_ids)
        .execute()
    )

    from collections import Counter
    counts = Counter(ex["exam_id"] for ex in ex_result.data)

    exams = []
    for exam in result.data:
        count = counts.get(exam["id"], 0)
        # Only include exams with at least 1 exercise
        if count > 0:
            exams.append({**exam, "exercise_count": count})

    return {"exams": exams, "total": len(exams)}


@router.get("/{exam_id}")
async def get_exam(exam_id: str, db=Depends(get_db)):
    """Get a single exam with its exercises."""
    result = db.table("exams").select("*").eq("id", exam_id).execute()
    if not result.data:
        raise NotFoundError("Examen")

    exam = result.data[0]

    # Fetch exercises for this exam
    exercises = (
        db.table("exercises")
        .select("*")
        .eq("exam_id", exam_id)
        .order("exercise_number")
        .execute()
    )

    return {**exam, "exercises": exercises.data}


@router.post("/", status_code=201)
async def create_exam(
    data: ExamCreate,
    admin: dict = Depends(require_admin),
    db=Depends(get_db),
):
    """Create a new exam. Admin only."""
    exam_data = {
        "year": data.year,
        "session": data.session.value,
        "description": data.description,
        "created_by_id": admin["id"],
    }

    result = db.table("exams").insert(exam_data).execute()
    return result.data[0]


@router.patch("/{exam_id}")
async def update_exam(
    exam_id: str,
    data: ExamUpdate,
    admin: dict = Depends(require_admin),
    db=Depends(get_db),
):
    """Update an exam. Admin only."""
    existing = db.table("exams").select("id").eq("id", exam_id).execute()
    if not existing.data:
        raise NotFoundError("Examen")

    update_data = data.model_dump(exclude_none=True)
    if "session" in update_data:
        update_data["session"] = update_data["session"].value if hasattr(update_data["session"], "value") else update_data["session"]

    result = db.table("exams").update(update_data).eq("id", exam_id).execute()
    return result.data[0]


@router.delete("/{exam_id}", status_code=204)
async def delete_exam(
    exam_id: str,
    admin: dict = Depends(require_admin),
    db=Depends(get_db),
):
    """Delete an exam. Admin only."""
    existing = db.table("exams").select("id").eq("id", exam_id).execute()
    if not existing.data:
        raise NotFoundError("Examen")

    db.table("exams").delete().eq("id", exam_id).execute()
    return None
