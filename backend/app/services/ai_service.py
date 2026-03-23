"""
AI Service — gpt-oss-120b via Cerebras

Three responsibilities only:
  1. Connect to the Cerebras API and select the model
  2. Keep the technical parameters (temperature, top_p, max_tokens)
  3. Follow the system prompt from amir_system.txt

Student sends a message → AI reads the system prompt → AI responds.
That's it.
"""

import asyncio
import json
import re
from cerebras.cloud.sdk import Cerebras

from app.config import settings
from app.prompts.prompt_builder import (
    get_chat_prompt,
    get_amir_correction_system_prompt,
    build_correction_prompt,
)

# ── 1. API CONNECTION ──────────────────────────────────────────────────────────
client = Cerebras(api_key=settings.CEREBRAS_API_KEY)
MODEL = "llama3.1-8b"


# ── 2 & 3. CHAT RESPONSE FUNCTION ─────────────────────────────────────────────
async def generate_chat_response(
    question: str,
    student_message: str,
    chat_history: list = None,
    official_correction: str | None = None,
    max_tokens: int = 800,
) -> str:
    """
    Load the system prompt, call the model, return plain text.
    official_correction: optional RAG key — used in prompt to judge equivalence without dumping the solution.
    """
    # Load system prompt fresh from test_prompt.md (configured in prompt_builder)
    system_prompt = get_chat_prompt(
        question=question,
        student_answer=student_message,
        official_correction=official_correction,
    )

    # Build the messages array
    messages = [{"role": "system", "content": system_prompt}]

    # Append conversation history so the model has context
    for msg in (chat_history or [])[-6:]:
        role = "user" if msg.get("role") == "USER" else "assistant"
        messages.append({"role": role, "content": msg["content"]})

    # The student's new message
    messages.append({"role": "user", "content": student_message})

    # Call the API — retry up to 3 times on rate limit
    for attempt in range(3):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                max_tokens=max_tokens,
                temperature=0.35,
                top_p=0.9,
            )
            break
        except Exception as e:
            if ("429" in str(e) or "rate_limit" in str(e).lower()) and attempt < 2:
                await asyncio.sleep((attempt + 1) * 5)
                continue
            raise e

    return response.choices[0].message.content or ""


# ── 4. STRUCTURED CORRECTION FUNCTION ─────────────────────────────────────────
async def generate_correction(
    exercise: dict,
    official: dict,
    student_answer: str,
) -> dict:
    """
    The main correction logic. Returns a dictionary with structured feedback.
    """
    # 1. Build the system prompt (Amina/Amir Persona + JSON instructions)
    system_prompt = get_amir_correction_system_prompt(
        question=exercise.get("question_text", ""),
        student_answer=student_answer
    )

    # 2. Build the user prompt (Data about exercise + student answer)
    user_prompt = build_correction_prompt(
        question_text=exercise.get("question_text", ""),
        official_correction=official.get("content", ""),
        student_answer=student_answer,
        topic=exercise.get("topic", "Informatique"),
        max_points=exercise.get("max_points", 20.0),
        key_concepts=official.get("key_concepts", [])
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]

    # 3. Call Cerebras
    for attempt in range(3):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                max_tokens=1000,
                temperature=0.1, # Lower temperature for better JSON
            )
            raw_content = response.choices[0].message.content or ""
            break
        except Exception as e:
            if ("429" in str(e) or "rate_limit" in str(e).lower()) and attempt < 2:
                await asyncio.sleep((attempt + 1) * 5)
                continue
            raise e

    # 4. Extract and Parse JSON
    try:
        # AI might wrap JSON in backticks
        json_match = re.search(r"(\{.*\})", raw_content, re.DOTALL)
        if json_match:
            return json.loads(json_match.group(1))
        
        return json.loads(raw_content)
    except (json.JSONDecodeError, AttributeError):
        # Fallback in case of parsing failure
        return {
            "stepCorrect": raw_content,
            "stepWhyWrong": "Désolé, l'IA a rencontré un problème de formatage.",
            "detectedErrors": [],
            "scoreEstimate": 0.0
        }

# Keep alias for compatibility during migration
generate_response = generate_chat_response
