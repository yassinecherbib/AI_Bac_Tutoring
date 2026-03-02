from fastapi import APIRouter, Depends

from app.database import get_db
from app.schemas.submission import SubmissionCreate
from app.services.ai_service import generate_correction
from app.utils.auth import get_current_user
from app.utils.exceptions import NotFoundError, AIServiceError

router = APIRouter()


@router.post("/", status_code=201)
async def submit_answer(
    data: SubmissionCreate,
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db),
):
    """Submit an answer for AI correction."""
    # 1. Fetch exercise
    exercise = (
        db.table("exercises").select("*").eq("id", data.exercise_id).execute()
    )
    if not exercise.data:
        raise NotFoundError("Exercice")
    exercise = exercise.data[0]

    # 2. Retrieve official answer via RAG (Pinecone) → Supabase fallback
    from app.services.rag_service import retrieve_official_answer

    # Get exam info for year/session
    exam = db.table("exams").select("year, session").eq("id", exercise["exam_id"]).execute()
    exam_data = exam.data[0] if exam.data else {}

    rag_result = await retrieve_official_answer(
        year=exam_data.get("year", 2019),
        session=exam_data.get("session", "PRINCIPALE"),
        exercise_number=exercise.get("exercise_number", 1),
        question_text=exercise.get("question_text", ""),
    )

    if rag_result and rag_result.get("answer_text"):
        # RAG found an answer — use it as the official correction source
        official = {
            "content": rag_result["answer_text"],
            "key_concepts": [c.strip() for c in rag_result.get("key_concepts", "").split(",") if c.strip()],
        }
        print(f"[RAG] Using Pinecone answer ({rag_result['source']}, score={rag_result['score']:.3f})")
    else:
        # Fallback to Supabase official_corrections table
        official_result = (
            db.table("official_corrections")
            .select("*")
            .eq("exercise_id", data.exercise_id)
            .execute()
        )
        if not official_result.data:
            raise NotFoundError("Correction officielle")
        official = official_result.data[0]
        print("[RAG] Fallback to Supabase official_corrections")

    # 3. Create submission record
    submission_data = {
        "user_id": current_user["id"],
        "exercise_id": data.exercise_id,
        "answer_text": data.answer_text,
        "status": "PENDING",
    }
    submission = db.table("submissions").insert(submission_data).execute()
    submission = submission.data[0]

    # 4. Generate AI correction
    try:
        ai_result = await generate_correction(
            exercise=exercise,
            official_correction=official,
            student_answer=data.answer_text,
            lang=data.lang,
        )
    except Exception as e:
        # Mark submission as failed
        db.table("submissions").update({"status": "FAILED"}).eq(
            "id", submission["id"]
        ).execute()
        raise AIServiceError(f"Service IA indisponible: {str(e)}")

    # 5. Store AI correction
    correction_data = {
        "submission_id": submission["id"],
        "step_correct": ai_result["stepCorrect"],
        "step_break": ai_result["stepBreak"],
        "step_why_wrong": ai_result["stepWhyWrong"],
        "step_principle": ai_result["stepPrinciple"],
        "step_solution": ai_result["stepSolution"],
        "step_recap": ai_result["stepRecap"],
        "language": data.lang,
        "detected_errors": ai_result.get("detectedErrors"),
        "missing_concepts": ai_result.get("missingConcepts"),
        "prerequisite_topics": ai_result.get("prerequisiteTopics"),
        "score_estimate": ai_result.get("scoreEstimate"),
        "raw_ai_response": ai_result.get("rawAiResponse"),
        "tokens_used": ai_result.get("tokensUsed"),
        "model_used": ai_result.get("modelUsed"),
    }
    correction = db.table("ai_corrections").insert(correction_data).execute()
    correction = correction.data[0]

    # 6. Mark submission as corrected
    db.table("submissions").update({"status": "CORRECTED"}).eq(
        "id", submission["id"]
    ).execute()

    return {
        "submission_id": submission["id"],
        "status": "corrected",
        "correction": correction,
    }


@router.get("/")
async def list_submissions(
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db),
):
    """Get current user's submission history."""
    result = (
        db.table("submissions")
        .select("*, ai_corrections(*)")
        .eq("user_id", current_user["id"])
        .order("submitted_at", desc=True)
        .execute()
    )

    return {"submissions": result.data, "total": len(result.data)}


@router.get("/{submission_id}")
async def get_submission(
    submission_id: str,
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db),
):
    """Get a single submission with its correction."""
    result = (
        db.table("submissions")
        .select("*, ai_corrections(*)")
        .eq("id", submission_id)
        .eq("user_id", current_user["id"])
        .execute()
    )

    if not result.data:
        raise NotFoundError("Soumission")

    return result.data[0]
