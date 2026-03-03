import json
import asyncio
from cerebras.cloud.sdk import Cerebras

from app.config import settings
from app.prompts.prompt_builder import get_prompt_text, build_correction_prompt, get_amir_correction_system_prompt

# Configure Cerebras client
client = Cerebras(api_key=settings.CEREBRAS_API_KEY)

# Load system prompts
# Note: CORRECTION_SYSTEM_PROMPT is now built dynamically in generate_correction
AMIR_BASE_PROMPT = get_prompt_text("amir_system.txt")
CHAT_SYSTEM_PROMPT = get_prompt_text("amir_system.txt") # Reusing persona for chat

# Cerebras Model (using a high-performance model)
MODEL = "gpt-oss-120b"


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

    # Dynamic max tokens based on max points (Roughly assuming: <3 short, <=5 multi-step, >5 full breakdown)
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

    # Simple retry loop for API errors
    for attempt in range(3):
        try:
            # Cerebras uses an OpenAI-compatible chat completion interface
            response = client.chat.completions.create(
                model=MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                max_completion_tokens=max_tokens,
                temperature=0.7, # Increased to match prompt recommendation for "warm and natural"
                top_p=1,
                response_format={"type": "json_object"}
            )
            break
        except Exception as e:
            if ("429" in str(e) or "rate_limit" in str(e).lower()) and attempt < 2:
                wait_time = (attempt + 1) * 5 # Cerebras is fast, so less wait
                print(f"Rate limit hit, retrying in {wait_time}s...")
                await asyncio.sleep(wait_time)
                continue
            raise e

    raw = response.choices[0].message.content

    # The format is already JSON thanks to response_format
    parsed = json.loads(raw)

    # Token usage
    tokens_used = response.usage.total_tokens if hasattr(response, "usage") else None

    return {
        **parsed,
        "language": lang,
        "rawAiResponse": raw,
        "tokensUsed": tokens_used,
        "modelUsed": MODEL,
    }


async def generate_chat_response(
    correction: dict,
    exercise: dict,
    chat_history: list,
    new_message: str,
    lang: str = "FR",
) -> str:
    """
    Generate a follow-up chat response using Cerebras.
    """
    # Build context from correction
    context = (
        f"[CONTEXTE]\n"
        f"Exercice: {exercise['question_text'][:300]}\n"
        f"Erreur principale: {correction.get('step_why_wrong', '')[:200]}\n"
        f"Concepts manquants: {correction.get('missing_concepts', [])}\n"
        f"Langue: {lang}\n"
        f"[FIN]"
    )

    # Use Amir persona for chat, inject context variables if they exist in the base prompt
    # Even if they are already in the history, we want the system instructions to be clean
    system_prompt = AMIR_BASE_PROMPT.replace("{{QUESTION}}", exercise['question_text']).replace("{{STUDENT_ANSWER}}", "Se référer à l'historique de la conversation.")

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "system", "content": context}
    ]

    for msg in chat_history[-6:]:
        role = "user" if msg["role"] == "USER" else "assistant"
        messages.append({"role": role, "content": msg["content"]})

    messages.append({"role": "user", "content": new_message})

    # Simple retry loop for API errors
    for attempt in range(3):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                max_completion_tokens=400,  # Short question followup
                temperature=0.3,
                top_p=1,
            )
            break
        except Exception as e:
            if ("429" in str(e) or "rate_limit" in str(e).lower()) and attempt < 2:
                wait_time = (attempt + 1) * 5
                await asyncio.sleep(wait_time)
                continue
            raise e

    return response.choices[0].message.content
