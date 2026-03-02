from fastapi import APIRouter, Depends, Query
from typing import Optional

from app.database import get_db
from app.schemas.exam import ExamCreate, ExamUpdate, ExamResponse
from app.utils.auth import get_current_user, require_admin
from app.utils.exceptions import NotFoundError

router = APIRouter()


@router.get("/")
async def list_exams(
    year: Optional[int] = Query(None),
    session: Optional[str] = Query(None),
    db=Depends(get_db),
):
    """List all exams. Public endpoint. Filterable by year and session."""
    query = db.table("exams").select("*")

    if year:
        query = query.eq("year", year)
    if session:
        query = query.eq("session", session)

    result = query.order("year", desc=True).execute()

    # Enrich with exercise count
    exams = []
    for exam in result.data:
        ex_count = (
            db.table("exercises")
            .select("id", count="exact")
            .eq("exam_id", exam["id"])
            .execute()
        )
        exams.append({**exam, "exercise_count": ex_count.count or 0})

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
