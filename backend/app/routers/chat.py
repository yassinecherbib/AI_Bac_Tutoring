from datetime import datetime, timezone
import logging
from uuid import uuid4

from fastapi import APIRouter, Depends

from app.database import get_db
from app.schemas.chat import ChatMessageCreate
from app.services.ai_service import AIUpstreamError, generate_chat_response
from app.services.rag_service import retrieve_official_answer
from app.utils.auth import get_current_user
from app.utils.exceptions import AIServiceError, BadRequestError, NotFoundError
from app.utils.ownership import resolve_correction_owner_async, require_owner
from app.utils.practice_ids import parse_practice_id
from app.utils.request_context import get_request_id


router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/{correction_id}")
async def get_chat_history(
    correction_id: str,
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db),
):
    """Get full chat history for a correction. Owner-scoped."""
    if correction_id.startswith("practice-"):
        return {"messages": []}

    owner_id = await resolve_correction_owner_async(db, correction_id)
    require_owner(owner_id, current_user)

    result = await (
        db.table("chat_messages")
        .select("*")
        .eq("correction_id", correction_id)
        .order("created_at")
        .execute_async()
    )
    return {"messages": result.data}


async def _prepare_practice_chat_context(
    correction_id: str,
    data: ChatMessageCreate,
) -> dict:
    parsed = parse_practice_id(correction_id)
    context = data.practice_context
    if parsed is None or context is None:
        raise BadRequestError("Contexte de pratique manquant ou invalide")
    if context.year != parsed.year:
        raise BadRequestError("L'année ne correspond pas à l'identifiant de pratique")
    if parsed.exercise_number and context.exercise_number != parsed.exercise_number:
        raise BadRequestError("L'exercice ne correspond pas à l'identifiant de pratique")

    rag_result = await retrieve_official_answer(
        year=context.year,
        session="PRINCIPALE",
        exercise_number=context.exercise_number,
        question_text=context.question_text,
    )
    return {
        "question_text": context.question_text,
        "topic": context.topic,
        "official_correction": rag_result.get("answer_text") if rag_result else None,
        "student_answer": context.student_answer,
        "history": [item.model_dump() for item in data.history[-10:]],
    }


async def _prepare_regular_chat_context(
    correction_id: str,
    data: ChatMessageCreate,
    current_user: dict,
    db,
) -> dict:
    owner_id = await resolve_correction_owner_async(db, correction_id)
    require_owner(owner_id, current_user)

    correction = await (
        db.table("ai_corrections")
        .select("*, submissions(*, exercises(*, official_corrections(*)))")
        .eq("id", correction_id)
        .execute_async()
    )
    if not correction.data:
        raise NotFoundError("Correction IA")

    correction_data = correction.data[0]
    submission_data = correction_data["submissions"]
    exercise_data = submission_data["exercises"]
    embedded_official = exercise_data.get("official_corrections")
    if isinstance(embedded_official, list):
        embedded_official = embedded_official[0] if embedded_official else None
    official_correction = (embedded_official or {}).get("content")

    # Read prior turns before inserting the current user message. The tutor
    # appends the current turn itself, so this ordering guarantees one copy.
    history_result = await (
        db.table("chat_messages")
        .select("role, content")
        .eq("correction_id", correction_id)
        .order("created_at", desc=True)
        .limit(10)
        .execute_async()
    )
    history = history_result.data[::-1]
    await db.table("chat_messages").insert({
        "correction_id": correction_id,
        "user_id": current_user["id"],
        "role": "USER",
        "content": data.content,
    }).execute_async()

    return {
        "question_text": exercise_data.get("question_text", ""),
        "topic": exercise_data.get("topic", ""),
        "official_correction": official_correction,
        "student_answer": submission_data.get("answer_text", ""),
        "history": history,
    }


@router.post("/{correction_id}/message")
async def send_chat_message(
    correction_id: str,
    data: ChatMessageCreate,
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db),
):
    """Send a regular persisted or browser-held practice follow-up."""
    if correction_id.startswith("practice-"):
        context = await _prepare_practice_chat_context(correction_id, data)
    else:
        context = await _prepare_regular_chat_context(
            correction_id, data, current_user, db
        )

    try:
        ai_response, verifier_diagnostic = await generate_chat_response(
            question=context["question_text"] or "Question d'examen",
            student_message=data.content,
            student_answer=context["student_answer"],
            chat_history=context["history"],
            official_correction=context["official_correction"],
            topic=context["topic"],
        )
    except AIUpstreamError as exc:
        logger.error(
            "chat_ai_failed request_id=%s correction_id=%s stage=%s code=%s",
            get_request_id(), correction_id, exc.stage, exc.code,
        )
        raise AIServiceError(
            code="AI_TUTOR_UPSTREAM_ERROR",
            retryable=exc.retryable,
        ) from exc
    except Exception as exc:
        logger.exception(
            "chat_unexpected_failure request_id=%s correction_id=%s",
            get_request_id(), correction_id,
        )
        raise AIServiceError() from exc

    base_response = {
        "id": f"practice-assistant-{uuid4().hex}",
        "role": "ASSISTANT",
        "content": ai_response,
        "correction_id": correction_id,
        "user_id": "amir",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "verifier_signals": verifier_diagnostic,
    }

    if not correction_id.startswith("practice-"):
        result = await db.table("chat_messages").insert({
            "correction_id": correction_id,
            "user_id": current_user["id"],
            "role": "ASSISTANT",
            "content": ai_response,
        }).execute_async()
        return {**result.data[0], "verifier_signals": verifier_diagnostic}

    return base_response
