import json
import asyncio
from cerebras.cloud.sdk import Cerebras

from app.config import settings
from app.prompts.prompt_builder import (
    get_prompt_text,
    build_correction_prompt,
    get_amir_correction_system_prompt,
    get_chat_prompt,
    get_max_tokens_for_state,
)
from app.services.classifier import classify_reply

# Configure Cerebras client
client = Cerebras(api_key=settings.CEREBRAS_API_KEY)

# Cerebras Model — gpt-oss-120b
MODEL = "gpt-oss-120b"

# Escalation threshold: after N follow-up turns still stuck, consider escalation
FOLLOW_UP_ESCALATION_THRESHOLD = 3


def strip_thought_tags(text: str) -> str:
    """Remove <thought>...</thought> tags and any content between them."""
    import re
    # Remove both the tags and the content between them
    cleaned = re.sub(r'<thought>.*?</thought>', '', text, flags=re.DOTALL)
    # Also clean up any loose tags if the model stopped halfway
    cleaned = re.sub(r'<thought>.*', '', cleaned, flags=re.DOTALL)
    return cleaned.strip()


async def generate_correction(
    exercise: dict,
    official_correction: dict,
    student_answer: str,
    lang: str = "FR",
) -> dict:
    """
    Generate a structured 6-step AI correction using Cerebras.
    """
    prompt = build_correction_prompt(
        question_text=exercise.get("question_text", ""),
        official_correction=official_correction["content"][:2400],
        student_answer=student_answer,
        topic=exercise.get("topic", "Informatique"),
        max_points=exercise.get("max_points", 5),
        key_concepts=official_correction.get("key_concepts") or [],
        lang=lang,
    )

    # Dynamic max tokens based on max points
    max_pts = float(exercise.get("max_points", 5))
    if max_pts < 3:
        max_tokens = 1200
    elif max_pts <= 5:
        max_tokens = 2000
    else:
        max_tokens = 3000

    # Build dynamic system prompt for Amir
    system_prompt = get_amir_correction_system_prompt(
        question=exercise["question_text"],
        student_answer=student_answer
    )

    # Retry loop for API errors
    for attempt in range(3):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=min(max_tokens, 1200),
                temperature=0.3,
                top_p=0.9,
                response_format={"type": "json_object"}
            )
            break
        except Exception as e:
            if ("429" in str(e) or "rate_limit" in str(e).lower()) and attempt < 2:
                wait_time = (attempt + 1) * 5
                await asyncio.sleep(wait_time)
                continue
            raise e

    raw = response.choices[0].message.content or "{}"
    
    # Try parsing directly
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        # Fallback: model might have included <thought> tags despite system prompt change
        # Extract content between first { and last }
        import re
        match = re.search(r'\{.*\}', raw, re.DOTALL)
        if match:
            try:
                parsed = json.loads(match.group(0))
            except:
                parsed = {"error": "JSON extraction failed", "raw": raw}
        else:
            parsed = {"error": "No JSON found", "raw": raw}

    tokens_used = response.usage.total_tokens if hasattr(response, "usage") else None

    return {
        **parsed,
        "language": lang,
        "rawAiResponse": raw,
        "tokensUsed": tokens_used,
        "modelUsed": MODEL,
    }


# --- Chat State Machine ---


def _determine_chat_state(chat_history: list, new_message: str) -> str:
    """
    Determine the current chat state based on conversation history.

    States:
        AWAITING_FIRST_RESPONSE — no prior chat messages exist (first turn)
        FOLLOWING_UP            — student replied with a real attempt
        RESET_TO_FOUNDATIONS    — student replied with a low-effort/disengaged answer
    """
    # 1. Classify the new student reply FIRST
    # If they say "idk" or give a micro-reply, we reset immediately, even on turn 1.
    reply_type = classify_reply(new_message)
    if reply_type == "disengaged":
        return "RESET_TO_FOUNDATIONS"

    # 2. If not disengaged, check if it's the first turn
    assistant_count = sum(1 for msg in chat_history if msg.get("role") == "ASSISTANT")
    if assistant_count == 0:
        return "AWAITING_FIRST_RESPONSE"

    # 3. Otherwise, it's a normal follow-up
    return "FOLLOWING_UP"


def _count_consecutive_follow_ups(chat_history: list) -> int:
    """
    Count how many consecutive FOLLOWING_UP turns happened
    (i.e. how many user->assistant pairs exist after the first response).
    """
    assistant_count = sum(1 for msg in chat_history if msg.get("role") == "ASSISTANT")
    # First one is the initial response, remaining are follow-ups
    return max(0, assistant_count - 1)


async def generate_chat_response(
    correction: dict,
    exercise: dict,
    chat_history: list,
    new_message: str,
    lang: str = "FR",
) -> str:
    """
    Generate a chat response using the turn-based state machine.

    Selects the appropriate prompt (A/B/C) and token cap based on
    the conversation state. Supports escalation after repeated follow-ups.
    """
    # 1. Determine state
    state = _determine_chat_state(chat_history, new_message)

    # 2. Load the correct prompt for this state
    system_prompt = get_chat_prompt(
        state=state,
        question=exercise.get("question_text", ""),
        student_answer=correction.get("submissions", {}).get(
            "answer_text",
            "Se référer à l'historique de la conversation."
        ),
    )

    # 3. Get token cap for this state, with escalation awareness
    max_tokens = get_max_tokens_for_state(state)
    follow_up_count = _count_consecutive_follow_ups(chat_history)

    # Escalation: if student has been following up many times, allow more tokens
    if state == "FOLLOWING_UP" and follow_up_count >= FOLLOW_UP_ESCALATION_THRESHOLD:
        max_tokens = min(max_tokens + 200, 600)  # Cap at 600 for escalated follow-ups

    # 4. Build RAG context (appended to system prompt with separator)
    rag_context = (
        f"\n---\n"
        f"RETRIEVED REFERENCE — INTERNAL USE ONLY. Never repeat or summarize this to the student.\n"
        f"Exercice: {exercise.get('question_text', '')[:300]}\n"
        f"Erreur principale: {correction.get('step_why_wrong', '')[:200]}\n"
        f"Concepts manquants: {correction.get('missing_concepts', [])}\n"
        f"Langue: {lang}\n"
    )

    full_system_prompt = system_prompt + rag_context

    # 5. Build messages array
    # We add a strict reminder at the bottom of the system prompt to force the model to listen.
    brevity_reminder = (
        f"\n\nCRITICAL: You have a strict budget of {max_tokens} tokens. "
        "Be extremely direct. If this is turn 1, exactly 1 acknowledgment + 1 question. No more."
    )
    
    messages = [
        {"role": "system", "content": full_system_prompt + brevity_reminder},
    ]

    # Append conversation history (last 6 turns for context window)
    for msg in chat_history[-6:]:
        role = "user" if msg["role"] == "USER" else "assistant"
        messages.append({"role": role, "content": msg["content"]})

    # Append the new user message
    messages.append({"role": "user", "content": new_message})

    # 6. Call the API with state-specific token cap
    for attempt in range(3):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                max_tokens=max_tokens,
                temperature=0.3,
                top_p=0.9,
            )
            break
        except Exception as e:
            if ("429" in str(e) or "rate_limit" in str(e).lower()) and attempt < 2:
                wait_time = (attempt + 1) * 5
                await asyncio.sleep(wait_time)
                continue
            raise e

    content = response.choices[0].message.content or ""
    return strip_thought_tags(content)
