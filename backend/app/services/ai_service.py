"""
AI Service — meta-llama/llama-4-scout-17b-16e-instruct via Groq

Cache-friendly message assembly (Groq Automatic Prompt Caching):
  Groq caches the FIRST 1 024+ token prefix when it is byte-for-byte identical.
  We guarantee this by:
    1. System message = STATIC_SYSTEM_PROMPT (loaded once at import, never mutated).
    2. Dynamic exercise context always goes into a leading 'user' message.
    3. Conversation history follows.
    4. The current student message is last.

  Expected response: usage.prompt_tokens_details.cached_tokens > 0 from the 2nd call onward.
"""

import asyncio
import json
import logging
import os
import re
from groq import AsyncGroq

from app.config import settings
from app.prompts.prompt_builder import (
    get_chat_prompt,
    get_amir_correction_system_prompt,
    build_correction_prompt,
)

logger = logging.getLogger(__name__)
if not logger.handlers:
    logging.basicConfig(level=os.environ.get("LOG_LEVEL", "INFO"))

# ── 1. API CONNECTION ──────────────────────────────────────────────────────────
if settings.GROQ_API_KEY:
    client = AsyncGroq(api_key=settings.GROQ_API_KEY)
    MODEL = settings.GROQ_MODEL
    logger.info(f"Using Groq with model {MODEL}")
else:
    client = None
    MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"
    logger.warning("GROQ_API_KEY not found in settings.")


# ── 2. HELPERS ─────────────────────────────────────────────────────────────────

def _log_cache_stats(usage) -> None:
    """Log Groq prompt-caching stats for monitoring."""
    try:
        total = getattr(usage, "prompt_tokens", 0)
        details = getattr(usage, "prompt_tokens_details", None)
        cached = getattr(details, "cached_tokens", 0) if details else 0
        completion = getattr(usage, "completion_tokens", 0)
        if cached > 0:
            pct = round(cached / total * 100) if total else 0
            logger.info(
                f"[Groq Cache] HIT ✅  cached={cached}/{total} tokens ({pct}% saved)"
                f" | output={completion}"
            )
        else:
            logger.info(
                f"[Groq Cache] MISS ❌  prompt={total} tokens (no cache)"
                f" | output={completion}"
            )
    except Exception:
        pass  # Never let logging crash a response


def _safe_extract_reply(content: str) -> tuple[str, bool]:
    """
    Parse Groq's response and return (tutor_reply, leaked_solution).
    Falls back to raw content on JSON parse failure.
    """
    PLACEHOLDER_SIGNS = [
        "your socratic response here",
        "ta réponse socratique ici",
        "your answer here",
        "output format",
        "mandatory",
    ]

    try:
        json_str = content
        if "```json" in content:
            m = re.search(r"```json\s*(.*?)\s*```", content, re.DOTALL)
            if m:
                json_str = m.group(1)
        elif "```" in content:
            m = re.search(r"```\s*(.*?)\s*```", content, re.DOTALL)
            if m:
                json_str = m.group(1)

        data = json.loads(json_str)
        reply = data.get("tutor_reply", "")
        leaked = bool(data.get("leaked_solution", False))

        # Guard: model echoed the prompt template
        if reply and any(p in reply.lower() for p in PLACEHOLDER_SIGNS):
            logger.warning("tutor_reply looks like a leaked prompt placeholder — discarding.")
            reply = ""

        if reply:
            return reply, leaked
        logger.warning("tutor_reply empty after JSON parse; returning raw content.")
        return content, leaked

    except (json.JSONDecodeError, AttributeError, KeyError):
        logger.warning("AI did not return valid JSON. Returning raw content.")
        return content, False


# ── 3. CHAT RESPONSE (Cache-friendly) ─────────────────────────────────────────
async def generate_chat_response(
    question: str = "",
    student_message: str = "",
    chat_history: list = None,
    official_correction: str = None,
    **kwargs,
) -> str:
    """
    Generate a Socratic tutor response.

    Message layout (cache-optimised):
      [0] system      → STATIC_SYSTEM_PROMPT         ← Groq cache anchor
      [1] user        → exercise context block        ← dynamic, but first after system
      [2..N] history  → previous turns
      [N+1] user      → current student message

    The system prefix (slot 0) is byte-identical on every call → cache hits.
    """
    if not client:
        return "Désolé, le service IA n'est pas configuré (clé API manquante)."

    # Resolve argument aliases (chat.py passes keyword variants)
    msg = student_message or kwargs.get("user_message") or ""
    history = chat_history or kwargs.get("history") or []
    q = question or kwargs.get("student_work") or ""
    correction = official_correction or kwargs.get("ai_correction") or ""
    max_tokens = kwargs.get("max_tokens", 600)  # Reduced: tutor replies are short

    # 1. Get static system prompt + dynamic user context (NEW tuple API)
    system_prompt, user_context = get_chat_prompt(
        question=q,
        student_answer=msg,
        official_correction=correction,
    )

    # 2. Assemble messages — system MUST be first, context MUST be second
    messages = [
        {"role": "system", "content": system_prompt},   # ← static cache anchor
        {"role": "user",   "content": user_context},    # ← dynamic exercise data
    ]

    # 3. Append conversation history
    if history:
        for m in history:
            role = "user" if m.get("role", "").upper() == "USER" else "assistant"
            content = m.get("content", "")
            if content.strip():
                messages.append({"role": role, "content": content})

    # 4. Append the current student message
    messages.append({"role": "user", "content": msg})

    # 5. Call Groq (retry on rate-limit)
    for attempt in range(3):
        try:
            response = await client.chat.completions.create(
                model=MODEL,
                messages=messages,
                max_tokens=max_tokens,
                temperature=0.7,
                response_format={"type": "json_object"},
            )
            content = response.choices[0].message.content or ""

            # Log caching stats
            _log_cache_stats(response.usage)

            reply, leaked = _safe_extract_reply(content)

            if leaked:
                logger.warning("AI detected its own solution leak. Using fallback.")
                return (
                    "Oups ! J'ai failli te donner la réponse directe. 😉 "
                    "Essayons plutôt de décomposer le problème ensemble. "
                    "Quel est ton premier réflexe pour cette question ?"
                )

            return reply

        except Exception as e:
            err_msg = str(e).lower()
            if ("429" in err_msg or "rate_limit" in err_msg) and attempt < 2:
                await asyncio.sleep((attempt + 1) * 5)
                continue
            logger.error(f"Error generating chat response: {e}")
            return "Je rencontre une petite difficulté technique. Peux-tu reformuler ta question ?"

    return "Je rencontre une petite difficulté technique. Peux-tu reformuler ta question ?"


# ── 4. CORRECTION ENGINE ───────────────────────────────────────────────────────
async def generate_correction(
    exercise: dict,
    official: dict,
    student_answer: str,
    **kwargs,
) -> dict:
    """
    Structured correction. Returns a dictionary with JSON feedback.
    Uses the same static system prompt → shares the Groq cache anchor.
    """
    if not client:
        return {
            "stepCorrect": False,
            "stepWhyWrong": "Désolé, le service IA n'est pas configuré.",
            "detectedErrors": ["Configuration manquante"],
            "scoreEstimate": 0.0,
            "tutor_hint": "Veuillez contacter l'administrateur.",
        }

    system_prompt = get_amir_correction_system_prompt(
        question=exercise.get("question_text", ""),
        student_answer=student_answer,
    )

    user_prompt = build_correction_prompt(
        question_text=exercise.get("question_text", ""),
        official_correction=official.get("content", ""),
        student_answer=student_answer,
        topic=exercise.get("topic", "Informatique"),
        max_points=exercise.get("max_points", 20.0),
        key_concepts=official.get("key_concepts", []),
        section=exercise.get("section", "Mathématiques"),
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user",   "content": user_prompt},
    ]

    for attempt in range(3):
        try:
            response = await client.chat.completions.create(
                model=MODEL,
                messages=messages,
                max_tokens=1000,
                temperature=0.1,
                response_format={"type": "json_object"},
            )
            raw_content = response.choices[0].message.content or ""
            _log_cache_stats(response.usage)
            break
        except Exception as e:
            err_msg = str(e).lower()
            if ("429" in err_msg or "rate_limit" in err_msg) and attempt < 2:
                await asyncio.sleep((attempt + 1) * 5)
                continue
            raise e

    try:
        json_match = re.search(r"(\{.*\})", raw_content, re.DOTALL)
        if json_match:
            return json.loads(json_match.group(1))
        return json.loads(raw_content)
    except (json.JSONDecodeError, AttributeError):
        logger.error(f"Failed to parse JSON from correction: {raw_content[:200]}...")
        return {
            "stepCorrect": False,
            "stepWhyWrong": "Désolé, l'IA a rencontré un problème de formatage.",
            "detectedErrors": ["Format de réponse invalide"],
            "scoreEstimate": 0.0,
            "tutor_hint": "L'IA a eu du mal à formater sa réponse, mais continue tes efforts !",
        }


# Keep alias for backward compatibility
generate_response = generate_chat_response
