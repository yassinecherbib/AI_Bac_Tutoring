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
        # Practice mode is stateless, no DB history
        return {"messages": []}

    # Verify correction exists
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
    """Send a follow-up question. AI responds using the correction context."""
    
    # 1. Fetch context (from DB or from payload for Practice Mode)
    student_work = data.student_work
    ai_correction = data.ai_correction
    official_correction = data.official_correction
    question_text = ""

    if correction_id.startswith("practice-"):
        # For practice mode, we rely on the payload but can extract the exercise ID if needed
        # We don't save history to DB for practice to keep it fast/stateless
        # But we still want to provide a response.
        exercise_id = correction_id.replace("practice-", "")
        if not official_correction or not question_text:
            try:
                ex_res = db.table("exercises").select("*, official_corrections(*)").eq("id", exercise_id).execute()
                if ex_res.data:
                    exercise_data = ex_res.data[0]
                    question_text = exercise_data.get("question_text", "")
                    if not official_correction and exercise_data.get("official_corrections"):
                        official_correction = exercise_data["official_corrections"][0].get("content")
            except Exception:
                pass
        
        # We also need a placeholder for history if frontend doesn't provide it
        # (Frontend should ideally send the history in the messages list if it wants continuity)
        # For now, let's assume we just handle the current message context.
        history_data = []
    else:
        # Regular mode - fetch from DB
        correction = (
            db.table("ai_corrections")
            .select("*, submissions(*, exercises(*, official_corrections(*)))")
            .eq("id", correction_id)
            .execute()
        )
        if not correction.data:
            raise NotFoundError("Correction IA")

        correction_data = correction.data[0]
        submission_data = correction_data["submissions"]
        exercise_data = submission_data["exercises"]
        
        question_text = exercise_data.get("question_text", "")
        # Use DB values if not provided in payload
        if not student_work:
            student_work = submission_data.get("answer_text", "") # Checked table: it's answer_text
        if not ai_correction:
            # Format correction summary
            ai_correction = f"Correction: {correction_data.get('step_correct')}\nPoints: {correction_data.get('step_break')}"
        
        if not official_correction and exercise_data.get("official_corrections"):
            official_correction = exercise_data["official_corrections"][0].get("content")

        # 2. Save user message
        user_message = {
            "correction_id": correction_id,
            "user_id": current_user["id"],
            "role": "USER",
            "content": data.content,
        }
        db.table("chat_messages").insert(user_message).execute()

        # 3. Fetch recent history
        history_res = (
            db.table("chat_messages")
            .select("*")
            .eq("correction_id", correction_id)
            .order("created_at")
            .limit(10)
            .execute()
        )
        history_data = history_res.data

    # 4. Generate AI response
    try:
        ai_response = await generate_chat_response(
            user_message=data.content,
            history=history_data,
            question=question_text or "Question d'examen",
            student_work=student_work,
            ai_correction=ai_correction,
            official_correction=official_correction,
        )
    except Exception as e:
        raise AIServiceError(f"Service IA indisponible: {str(e)}")

    # 5. Save and return assistant message (only if NOT practice)
    if not correction_id.startswith("practice-"):
        assistant_message = {
            "correction_id": correction_id,
            "user_id": current_user["id"],
            "role": "ASSISTANT",
            "content": ai_response,
        }
        result = db.table("chat_messages").insert(assistant_message).execute()
        return result.data[0]
    else:
        # Practice mode return
        return {
            "role": "ASSISTANT",
            "content": ai_response,
            "correction_id": correction_id
        }
