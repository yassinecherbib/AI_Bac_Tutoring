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
    # 1. Verify correction exists and fetch context
    correction = (
        db.table("ai_corrections")
        .select("*, submissions(*, exercises(*))")
        .eq("id", correction_id)
        .execute()
    )
    if not correction.data:
        raise NotFoundError("Correction IA")

    correction = correction.data[0]
    exercise = correction["submissions"]["exercises"]

    # 2. Save user message
    user_message = {
        "correction_id": correction_id,
        "user_id": current_user["id"],
        "role": "USER",
        "content": data.content,
    }
    db.table("chat_messages").insert(user_message).execute()

    # 3. Fetch recent chat history (last 6 messages)
    history = (
        db.table("chat_messages")
        .select("*")
        .eq("correction_id", correction_id)
        .order("created_at")
        .limit(6)
        .execute()
    )

    # 4. Generate AI response
    try:
        ai_response = await generate_chat_response(
            correction=correction,
            exercise=exercise,
            chat_history=history.data,
            new_message=data.content,
            lang=correction.get("language", "FR"),
        )
    except Exception as e:
        raise AIServiceError(f"Service IA indisponible: {str(e)}")

    # 5. Save assistant message
    assistant_message = {
        "correction_id": correction_id,
        "user_id": current_user["id"],
        "role": "ASSISTANT",
        "content": ai_response,
    }
    result = db.table("chat_messages").insert(assistant_message).execute()

    return result.data[0]
