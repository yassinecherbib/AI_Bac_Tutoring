from datetime import datetime, timezone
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
from app.services.rag_service import retrieve_official_answer
from app.utils.auth import get_current_user
from app.utils.exceptions import NotFoundError, AIServiceError
from app.utils.practice_ids import parse_practice_id
from app.utils.request_context import get_request_id


router = APIRouter()
logger = logging.getLogger(__name__)


def _parse_practice_submission(text: str) -> tuple[str, str, bool]:
    """Split a graded practice payload, preserving the chat compatibility marker."""
    if "[CHATTING WITH AMIR]" in text or "LATEST USER QUESTION:" in text:
        return "", text, True
    separator = "[Réponse de l'étudiant:]"
    if separator in text:
        question, answer = text.split(separator, 1)
        return question.strip(), answer.strip(), False
    return text.strip(), "", False


def _build_correction_data(
    submission_id: str,
    correction_result: dict,
    language: str,
) -> dict:
    return {
        "submission_id": submission_id,
        "step_correct": correction_result.get("stepCorrect", ""),
        "step_break": correction_result.get("stepBreak", ""),
        "step_why_wrong": correction_result.get("stepWhyWrong", ""),
        "step_principle": correction_result.get("stepPrinciple", ""),
        "step_solution": correction_result.get("stepSolution", ""),
        "step_recap": correction_result.get("stepRecap", ""),
        "language": language,
        "detected_errors": correction_result.get("detectedErrors", []),
        "missing_concepts": correction_result.get("missingConcepts", []),
        "prerequisite_topics": correction_result.get("prerequisiteTopics", []),
        "score_estimate": correction_result.get("scoreEstimate"),
        "model_used": settings.GROQ_MODEL,
    }


async def _submit_practice(data: SubmissionCreate) -> dict:
    parsed = parse_practice_id(data.exercise_id)
    if parsed is None:
        raise NotFoundError("Exercice de pratique")

    question_text, student_answer, is_chat = _parse_practice_submission(data.answer_text)
    exercise_number = parsed.exercise_number or 1
    rag_result = await retrieve_official_answer(
        year=parsed.year,
        session="PRINCIPALE",
        exercise_number=exercise_number,
        question_text=question_text or data.answer_text,
    )
    official_answer = rag_result.get("answer_text") if rag_result else ""
    if rag_result and official_answer:
        logger.info(
            "practice_rag_answer_selected request_id=%s year=%s exercise=%s source=%s",
            get_request_id(), parsed.year, exercise_number, rag_result.get("source"),
        )

    try:
        ai_text, _ = await generate_chat_response(
            question="" if is_chat else question_text or data.answer_text,
            student_message=data.answer_text if is_chat else student_answer or data.answer_text,
            student_answer="" if is_chat else student_answer or data.answer_text,
            official_correction=official_answer,
        )
    except AIUpstreamError as exc:
        logger.error(
            "practice_submission_ai_failed request_id=%s stage=%s code=%s",
            get_request_id(), exc.stage, exc.code,
        )
        raise AIServiceError(retryable=exc.retryable) from exc
    except Exception as exc:
        logger.exception(
            "practice_submission_unexpected_failure request_id=%s",
            get_request_id(),
        )
        raise AIServiceError() from exc

    now = datetime.now(timezone.utc).isoformat()
    correction_id = f"corr-{data.exercise_id}"
    submission_id = f"practice-{data.exercise_id}"
    return {
        "submission_id": submission_id,
        "status": "corrected",
        "correction": {
            "id": correction_id,
            "submission_id": submission_id,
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


async def _submit_regular(data: SubmissionCreate, current_user: dict, db) -> dict:
    exercise_result = await (
        db.table("exercises")
        .select("*")
        .eq("id", data.exercise_id)
        .execute_async()
    )
    if not exercise_result.data:
        raise NotFoundError("Exercice")
    exercise = exercise_result.data[0]

    official_result = await (
        db.table("official_corrections")
        .select("*")
        .eq("exercise_id", data.exercise_id)
        .execute_async()
    )
    if not official_result.data:
        raise NotFoundError("Correction officielle")
    official = official_result.data[0]

    submission_result = await db.table("submissions").insert({
        "user_id": current_user["id"],
        "exercise_id": data.exercise_id,
        "answer_text": data.answer_text,
        "status": "PENDING",
    }).execute_async()
    submission = submission_result.data[0]

    try:
        correction_result = await generate_correction(
            exercise=exercise,
            official=official,
            student_answer=data.answer_text,
        )
    except AIUpstreamError as exc:
        await db.table("submissions").update({"status": "FAILED"}).eq(
            "id", submission["id"]
        ).execute_async()
        logger.error(
            "submission_ai_failed request_id=%s stage=%s code=%s",
            get_request_id(), exc.stage, exc.code,
        )
        raise AIServiceError(retryable=exc.retryable) from exc
    except Exception as exc:
        await db.table("submissions").update({"status": "FAILED"}).eq(
            "id", submission["id"]
        ).execute_async()
        logger.exception(
            "submission_unexpected_failure request_id=%s",
            get_request_id(),
        )
        raise AIServiceError() from exc

    correction_db = await db.table("ai_corrections").insert(
        _build_correction_data(submission["id"], correction_result, data.lang)
    ).execute_async()
    correction = correction_db.data[0]

    await db.table("submissions").update({"status": "CORRECTED"}).eq(
        "id", submission["id"]
    ).execute_async()

    return {
        "submission_id": submission["id"],
        "status": "corrected",
        "correction": correction,
    }


@router.post("/", status_code=201)
async def submit_answer(
    data: SubmissionCreate,
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db),
):
    """Submit an answer for regular correction or browser-held practice."""
    if data.exercise_id.startswith("practice-"):
        return await _submit_practice(data)
    return await _submit_regular(data, current_user, db)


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
