import re
import traceback
import time
import logging
from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from app.database import get_db
from app.schemas.submission import SubmissionCreate
from app.services.ai_service import generate_chat_response, generate_correction
from app.utils.auth import get_current_user
from app.utils.exceptions import NotFoundError, AIServiceError

router = APIRouter()


def _parse_practice_submission(text: str) -> tuple[str, str, bool]:
    """
    Returns (question_block, student_answer_or_full_payload, is_chat_followup).
    Chat uses the whole payload as context; graded submit splits énoncé vs réponse.
    """
    if "[CHATTING WITH AMIR]" in text or "LATEST USER QUESTION:" in text:
        return "", text, True
    sep = "[Réponse de l'étudiant:]"
    if sep in text:
        q, a = text.split(sep, 1)
        return q.strip(), a.strip(), False
    return text.strip(), "", False


@router.post("/", status_code=201)
async def submit_answer(
    data: SubmissionCreate,
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db),
):
    """Submit an answer for AI correction."""
    try:
        return await _submit_answer_impl(data, current_user, db)
    except Exception as e:
        # ── Full traceback → uvicorn logs (never silent again) ──────────────
        logging.error(
            f"[SubmitAnswer] UNHANDLED EXCEPTION: {type(e).__name__}: {e}\n"
            + traceback.format_exc()
        )
        # Return a JSON error so the frontend always gets a readable response
        return JSONResponse(
            status_code=500,
            content={
                "detail": f"Erreur interne du serveur: {type(e).__name__}: {str(e)}",
                "hint": "Vérifie les logs du serveur pour plus de détails.",
            },
        )


async def _submit_answer_impl(data, current_user, db):
    """Inner implementation — separated so the outer handler can catch all exceptions."""
    t0 = time.perf_counter()
    is_practice = data.exercise_id.startswith("practice-")
    exercise = None
    official = None

    if is_practice:
        # For practice mode, we don't strictly need the exercise to be in the DB
        # We'll try to find it, but fallback to metadata
        result = (
            db.table("exercises").select("*").eq("id", data.exercise_id).execute()
        )
        if result.data:
            exercise = result.data[0]
        else:
            # Synthetic exercise object for RAG
            exercise = {
                "id": data.exercise_id,
                "topic": "Informatique",
                "question_text": "",  # Context lives in answer_text in legacy flow
                "exercise_number": 1,  # Default
                "exam_id": None,
            }
            # Try to extract exercise number from ID (e.g., practice-ex2-q2 -> 2)
            match = re.search(r'ex(\d+)', data.exercise_id)
            if match:
                exercise["exercise_number"] = int(match.group(1))
            elif "probleme" in data.exercise_id:
                exercise["exercise_number"] = 3
    else:
        # Regular flow: Exercise MUST exist in DB
        result = (
            db.table("exercises").select("*").eq("id", data.exercise_id).execute()
        )
        if not result.data:
            raise NotFoundError("Exercice")
        exercise = result.data[0]

    # 2. Retrieve official answer via RAG (Pinecone) → Supabase fallback
    from app.services.rag_service import retrieve_official_answer

    # Get info for year/session (default to 2019 for practice)
    year = 2019
    session = "PRINCIPALE"
    if is_practice:
        m_year = re.match(r"^practice-(\d{4})-", data.exercise_id)
        if m_year:
            year = int(m_year.group(1))
    if exercise.get("exam_id"):
        exam = db.table("exams").select("year, session").eq("id", exercise["exam_id"]).execute()
        if exam.data:
            year = exam.data[0].get("year", 2019)
            session = exam.data[0].get("session", "PRINCIPALE")

    rag_result = await retrieve_official_answer(
        year=year,
        session=session,
        exercise_number=exercise.get("exercise_number", 1),
        question_text=data.answer_text, # Use submitted text containing context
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
            if is_practice:
                official = {"content": "Correction indisponible pour cet exercice de pratique.", "key_concepts": []}
            else:
                raise NotFoundError("Correction officielle")
        else:
            official = official_result.data[0]
            print("[RAG] Fallback to Supabase official_corrections")

    # 3. Handle Practice Mode (Skip DB) — tutor chat + RAG key only as internal reference (no JSON rubric)
    if is_practice:
        from datetime import datetime

        q_block, student_or_full, is_chat = _parse_practice_submission(data.answer_text)
        try:
            off = official.get("content") if official else None
            if is_chat:
                ai_text, _ = await generate_chat_response(
                    question="",
                    student_message=data.answer_text,
                    official_correction=off,
                    max_tokens=520,
                )
            else:
                ai_text, _ = await generate_chat_response(
                    question=q_block or data.answer_text,
                    student_message=student_or_full or data.answer_text,
                    official_correction=off,
                    max_tokens=520,
                )
            now = datetime.utcnow().isoformat()
            return {
                "submission_id": f"practice-{data.exercise_id}",
                "status": "corrected",
                "correction": {
                    "id": f"corr-{data.exercise_id}",
                    "submission_id": f"practice-{data.exercise_id}",
                    "step_correct": ai_text,
                    "step_break": "",
                    "step_why_wrong": "",
                    "step_principle": "",
                    "step_solution": "",
                    "step_recap": "",
                    "language": data.lang,
                    "detected_errors": [],
                    "missing_concepts": [],
                    "prerequisite_topics": [],
                    "score_estimate": None,
                    "created_at": now,
                },
            }
        except Exception as e:
            raise AIServiceError(f"Service IA indisponible (Pratique): {str(e)}")

    # 4. Create submission record (Regular workflow)
    submission_data = {
        "user_id": current_user["id"],
        "exercise_id": data.exercise_id,
        "answer_text": data.answer_text,
        "status": "PENDING",
    }
    submission = db.table("submissions").insert(submission_data).execute()
    submission = submission.data[0]

    # 5. Generate AI response (Structured Correction)
    try:
        correction_result = await generate_correction(
            exercise=exercise,
            official=official,
            student_answer=data.answer_text,
        )
    except Exception as e:
        db.table("submissions").update({"status": "FAILED"}).eq(
            "id", submission["id"]
        ).execute()
        raise AIServiceError(f"Service IA indisponible: {str(e)}")

    # 6. Store AI response
    correction_data = {
        "submission_id": submission["id"],
        "step_correct": correction_result.get("stepCorrect", ""),
        "step_break": correction_result.get("stepBreak", ""),
        "step_why_wrong": correction_result.get("stepWhyWrong", ""),
        "step_principle": correction_result.get("stepPrinciple", ""),
        "step_solution": correction_result.get("stepSolution", ""),
        "step_recap": correction_result.get("stepRecap", ""),
        "language": data.lang,
        "detected_errors": correction_result.get("detectedErrors", []),
        "missing_concepts": correction_result.get("missingConcepts", []),
        "prerequisite_topics": correction_result.get("prerequisiteTopics", []),
        "score_estimate": correction_result.get("scoreEstimate"),
        "model_used": "llama3.1-8b",
    }
    correction_db = db.table("ai_corrections").insert(correction_data).execute()
    correction_db = correction_db.data[0]

    # 7. Mark submission as corrected
    db.table("submissions").update({"status": "CORRECTED"}).eq(
        "id", submission["id"]
    ).execute()

    return {
        "submission_id": submission["id"],
        "status": "corrected",
        "correction": correction_db,
    }


@router.get("/")
async def list_submissions(
    current_user: dict = {"id": "test_user"},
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
    current_user: dict = {"id": "test_user"},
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
