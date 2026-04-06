from fastapi import APIRouter, Depends

from app.database import get_db
from app.schemas.chat import ChatMessageCreate, ChatMessageResponse
from app.services.ai_service import generate_chat_response
from app.utils.auth import get_current_user
from app.utils.exceptions import NotFoundError, AIServiceError

router = APIRouter()


@router.get("/{correction_id}")
async def get_chat_history(
    correction_id: str,
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db),
):
    """Get full chat history for a correction."""
    if correction_id.startswith("practice-"):
        return {"messages": []}

    correction = (
        db.table("ai_corrections").select("id").eq("id", correction_id).execute()
    )
    if not correction.data:
        raise NotFoundError("Correction IA")

    result = (
        db.table("chat_messages")
        .select("*")
        .eq("correction_id", correction_id)
        .order("created_at")
        .execute()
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
        exercise_id = correction_id.replace("practice-", "")
        if not official_correction or not question_text:
            try:
                ex_res = (
                    db.table("exercises")
                    .select("*, official_corrections(*)")
                    .eq("id", exercise_id)
                    .execute()
                )
                if ex_res.data:
                    exercise_data = ex_res.data[0]
                    question_text = exercise_data.get("question_text", "")
                    topic         = exercise_data.get("topic", "")
                    if not official_correction and exercise_data.get("official_corrections"):
                        official_correction = exercise_data["official_corrections"][0].get("content")
            except Exception:
                pass

    # ── Regular mode ──────────────────────────────────────────────────────────
    else:
        correction = (
            db.table("ai_corrections")
            .select("*, submissions(*, exercises(*, official_corrections(*)))")
            .eq("id", correction_id)
            .execute()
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
        if not official_correction and exercise_data.get("official_corrections"):
            official_correction = exercise_data["official_corrections"][0].get("content")

        # Save user message
        db.table("chat_messages").insert({
            "correction_id": correction_id,
            "user_id":       current_user["id"],
            "role":          "USER",
            "content":       data.content,
        }).execute()

        # Fetch sliding window of recent history (last 5 turns = 10 messages)
        history_res = (
            db.table("chat_messages")
            .select("role, content")
            .eq("correction_id", correction_id)
            .order("created_at", desc=True)
            .limit(10)
            .execute()
        )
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
    except Exception as e:
        raise AIServiceError(f"Service IA indisponible: {str(e)}")

    # ── Persist and return ────────────────────────────────────────────────────
    base_response = {
        "role":              "ASSISTANT",
        "content":          ai_response,
        "correction_id":   correction_id,
        "verifier_signals": verifier_diagnostic,   # null-safe; frontend can ignore if null
    }

    if not correction_id.startswith("practice-"):
        result = db.table("chat_messages").insert({
            "correction_id": correction_id,
            "user_id":       current_user["id"],
            "role":          "ASSISTANT",
            "content":       ai_response,
        }).execute()
        # Merge DB row with signals so the frontend gets one unified object
        return {**result.data[0], "verifier_signals": verifier_diagnostic}

    return base_response
