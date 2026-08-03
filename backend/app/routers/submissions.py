import re
import asyncio
import logging
from fastapi import APIRouter, Depends
from app.config import settings
from app.database import get_db
from app.schemas.submission import SubmissionCreate
from app.services.ai_service import (
    AIUpstreamError,
    generate_chat_response,
    generate_correction,
)
from app.utils.auth import get_current_user
from app.utils.exceptions import NotFoundError, AIServiceError
from app.utils.request_context import get_request_id

router = APIRouter()
logger = logging.getLogger(__name__)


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
    is_practice = data.exercise_id.startswith("practice-")
    exercise = None
    official = None
    from app.services.rag_service import retrieve_official_answer

    # 1 & 2. Parallelize: Exercise Lookup + RAG Retrieval
    async def get_exercise():
        if is_practice:
            # Practice questions live in the browser question packs and are not
            # database entities. Avoid a misleading lookup and all practice DB
            # writes while still giving the tutor an exercise number.
            return {
                "id": data.exercise_id,
                "topic": "Informatique",
                "question_text": "",
                "exercise_number": exercise_number,
                "exam_id": None,
            }
        else:
            res = await db.table("exercises").select("*").eq("id", data.exercise_id).execute_async()
            if not res.data:
                raise NotFoundError("Exercice")
            return res.data[0]

    # Temporarily set defaults to avoid async ordering issues
    year = 2019
    session = "PRINCIPALE"
    m_year = re.match(r"^practice-(\d{4})-", data.exercise_id)
    if m_year: year = int(m_year.group(1))
    exercise_number = 1
    m_exercise = re.search(r"(?:^|-)ex(\d+)(?:-|$)", data.exercise_id)
    if m_exercise:
        exercise_number = int(m_exercise.group(1))
    elif "probleme" in data.exercise_id.lower():
        exercise_number = 3

    # Trigger Exercise lookup + RAG retrieval concurrently (gather = true parallelism)
    exercise, rag_result = await asyncio.gather(
        get_exercise(),
        retrieve_official_answer(
            year=year,
            session=session,
            exercise_number=exercise_number,
            question_text=data.answer_text,
        ),
        return_exceptions=False,
    )

    # 2b. Refine Official Answer if RAG failed or needs specific exercise info
    if rag_result and rag_result.get("answer_text"):
        official = {
            "content": rag_result["answer_text"],
            "key_concepts": [c.strip() for c in rag_result.get("key_concepts", "").split(",") if c.strip()],
        }
        logger.info(
            "practice_rag_answer_selected request_id=%s year=%s exercise=%s source=%s",
            get_request_id(), year, exercise_number, rag_result.get("source"),
        )
    else:
        # Fallback to Supabase
        if is_practice:
            official = {"content": "", "key_concepts": []}
        else:
            official_result = await db.table("official_corrections").select("*").eq("exercise_id", data.exercise_id).execute_async()
            if not official_result.data:
                raise NotFoundError("Correction officielle")
            official = official_result.data[0]
            logger.info(
                "submission_official_correction_fallback request_id=%s exercise_id=%s",
                get_request_id(), data.exercise_id,
            )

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
        except AIUpstreamError as exc:
            logger.error(
                "practice_submission_ai_failed request_id=%s stage=%s code=%s",
                get_request_id(), exc.stage, exc.code,
            )
            raise AIServiceError(
                retryable=exc.retryable,
            ) from exc
        except Exception as exc:
            logger.exception(
                "practice_submission_unexpected_failure request_id=%s",
                get_request_id(),
            )
            raise AIServiceError() from exc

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
    except AIUpstreamError as exc:
        db.table("submissions").update({"status": "FAILED"}).eq(
            "id", submission["id"]
        ).execute()
        logger.error(
            "submission_ai_failed request_id=%s stage=%s code=%s",
            get_request_id(), exc.stage, exc.code,
        )
        raise AIServiceError(
            retryable=exc.retryable,
        ) from exc
    except Exception as exc:
        db.table("submissions").update({"status": "FAILED"}).eq(
            "id", submission["id"]
        ).execute()
        logger.exception(
            "submission_unexpected_failure request_id=%s",
            get_request_id(),
        )
        raise AIServiceError() from exc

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
        "model_used": settings.GROQ_MODEL,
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
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db),
):
    """Get current user's submission history (authenticated, owner-scoped)."""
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
    """Get a single submission with its correction (owner-scoped)."""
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
