import asyncio
from datetime import datetime, timezone
import logging
import re
from uuid import uuid4

from fastapi import APIRouter, Depends

from app.database import get_db
from app.schemas.chat import ChatMessageCreate, ChatMessageResponse
from app.services.ai_service import AIUpstreamError, generate_chat_response
from app.services.rag_service import retrieve_official_answer
from app.utils.auth import get_current_user
from app.utils.exceptions import AIServiceError, BadRequestError, NotFoundError
from app.utils.ownership import resolve_correction_owner_async, require_owner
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


@router.post("/{correction_id}/message")
async def send_chat_message(
    correction_id: str,
    data: ChatMessageCreate,
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db),
):
    """
    Send a follow-up message.
    Returns the assistant message plus optional verifier diagnostic signals.

    Response shape:
      {
        "role": "ASSISTANT",
        "content": "...",
        "correction_id": "...",
        "verifier_signals": {          # null if verifier wasn't run
          "correct": bool,
          "partial": bool,
          "score_fraction": float,
          "errors": [...],
          "missing_concepts": [...],
          "hint_direction": "..."
        }
      }
    """
    student_work      = data.student_work
    ai_correction     = data.ai_correction
    official_correction = data.official_correction
    question_text     = ""
    topic             = ""
    history_data      = []

    # ── Practice mode ─────────────────────────────────────────────────────────
    if correction_id.startswith("practice-"):
        practice_match = re.fullmatch(r"practice-(\d{4})-(.+)", correction_id)
        context = data.practice_context
        if not practice_match or context is None:
            raise BadRequestError("Contexte de pratique manquant ou invalide")

        id_year = int(practice_match.group(1))
        question_id = practice_match.group(2)
        id_exercise_match = re.search(r"(?:^|-)ex(\d+)(?:-|$)", question_id)
        id_exercise_number = (
            int(id_exercise_match.group(1)) if id_exercise_match else None
        )
        if context.year != id_year:
            raise BadRequestError("L'année ne correspond pas à l'identifiant de pratique")
        if id_exercise_number and context.exercise_number != id_exercise_number:
            raise BadRequestError("L'exercice ne correspond pas à l'identifiant de pratique")

        question_text = context.question_text
        topic = context.topic
        student_work = context.student_answer or student_work
        history_data = [item.model_dump() for item in data.history[-10:]]

        rag_result = await retrieve_official_answer(
            year=context.year,
            session="PRINCIPALE",
            exercise_number=context.exercise_number,
            question_text=context.question_text,
        )
        official_correction = (
            rag_result.get("answer_text") if rag_result else None
        )

    # ── Regular mode ──────────────────────────────────────────────────────────
    else:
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

        correction_data  = correction.data[0]
        submission_data  = correction_data["submissions"]
        exercise_data    = submission_data["exercises"]

        question_text = exercise_data.get("question_text", "")
        topic         = exercise_data.get("topic", "")

        if not student_work:
            student_work = submission_data.get("answer_text", "")
        if not ai_correction:
            ai_correction = (
                f"Correction: {correction_data.get('step_correct')}\n"
                f"Points: {correction_data.get('step_break')}"
            )
        if not official_correction:
            # official_corrections.exercise_id is unique, so PostgREST embeds
            # it as a JSON object rather than an array; accept both shapes.
            embedded = exercise_data.get("official_corrections")
            if isinstance(embedded, list):
                if embedded:
                    official_correction = embedded[0].get("content")
            elif embedded:
                official_correction = embedded.get("content")

        # Save user message + fetch history in parallel (non-blocking)
        insert_task = db.table("chat_messages").insert({
            "correction_id": correction_id,
            "user_id":       current_user["id"],
            "role":          "USER",
            "content":       data.content,
        }).execute_async()

        history_task = (
            db.table("chat_messages")
            .select("role, content")
            .eq("correction_id", correction_id)
            .order("created_at", desc=True)
            .limit(10)
            .execute_async()
        )

        # Run both DB ops concurrently
        _, history_res = await asyncio.gather(insert_task, history_task)
        # Reverse to restore chronological order [oldest -> newest] for the AI
        history_data = history_res.data[::-1]

    # ── Generate AI response (Verifier → Tutor) ───────────────────────────────
    try:
        ai_response, verifier_diagnostic = await generate_chat_response(
            user_message=data.content,
            history=history_data,
            question=question_text or "Question d'examen",
            student_work=student_work,
            ai_correction=ai_correction,
            official_correction=official_correction,
            topic=topic,
        )
    except AIUpstreamError as exc:
        logger.error(
            "chat_ai_failed request_id=%s correction_id=%s stage=%s code=%s",
            get_request_id(), correction_id, exc.stage, exc.code,
        )
        raise AIServiceError(
            code=exc.code,
            retryable=exc.retryable,
        ) from exc
    except Exception as exc:
        logger.exception(
            "chat_unexpected_failure request_id=%s correction_id=%s",
            get_request_id(), correction_id,
        )
        raise AIServiceError() from exc

    # ── Persist and return ────────────────────────────────────────────────────
    base_response = {
        "id":                f"practice-assistant-{uuid4().hex}",
        "role":              "ASSISTANT",
        "content":          ai_response,
        "correction_id":   correction_id,
        "user_id":         "amir",
        "created_at":      datetime.now(timezone.utc).isoformat(),
        "verifier_signals": verifier_diagnostic,   # null-safe; frontend can ignore if null
    }

    if not correction_id.startswith("practice-"):
        result = await db.table("chat_messages").insert({
            "correction_id": correction_id,
            "user_id":       current_user["id"],
            "role":          "ASSISTANT",
            "content":       ai_response,
        }).execute_async()
        # Merge DB row with signals so the frontend gets one unified object
        return {**result.data[0], "verifier_signals": verifier_diagnostic}

    return base_response
