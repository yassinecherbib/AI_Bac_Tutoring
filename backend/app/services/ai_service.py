"""
AI Service — meta-llama/llama-4-scout-17b-16e-instruct via Groq

Two-agent architecture:
  1. Verifier (temp=0.0, max_tokens=300)
     - Receives: question + student_answer + official_answer
     - Returns: structured diagnostic (correct/errors/score/hint_direction)
     - The ONLY agent that sees the official answer

  2. Tutor (temp=0.5, max_tokens=600)
     - Receives: question + student_answer + Verifier's diagnostic (NOT the raw answer)
     - Returns: Socratic reply in JSON {"tutor_reply": "...", "leaked_solution": false}
     - Never has access to the official answer → true Socratic guidance

Groq cache strategy:
  System message = frozen string per topic (conventions injected once) → cache hit on every turn.
  All dynamic data goes in user messages after the system anchor.
"""

import asyncio
import json
import logging
import os
import re
import time
from groq import AsyncGroq

from app.config import settings
from app.prompts.prompt_builder import (
    get_chat_prompt,
    format_verifier_signal,
    get_amir_correction_system_prompt,
    build_correction_prompt,
    build_verifier_prompt,
    _VERIFIER_SYSTEM_PROMPT,
)

logger = logging.getLogger(__name__)
if not logger.handlers:
    logging.basicConfig(level=os.environ.get("LOG_LEVEL", "INFO"))

# ── API client rotation ────────────────────────────────────────────────────────
_clients = []
_current_client_idx = 0

# Primary key pool - Combining all available keys (Original + 1, 2, 3)
keys = [
    settings.GROQ_API_KEY,
    settings.GROQ_API_KEY_1,
    settings.GROQ_API_KEY_2,
    settings.GROQ_API_KEY_3
]
# Filter out empty or duplicate strings
keys = list(dict.fromkeys([k for k in keys if k]))

if keys:
    for k in keys:
        _clients.append(AsyncGroq(api_key=k))
    MODEL = settings.GROQ_MODEL
    logger.info(f"Initialized Groq pool with {len(_clients)} keys. Using model {MODEL}")
else:
    MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"
    logger.warning("No GROQ_API_KEYs found in settings.")

def get_groq_client():
    """Get the current active Groq client."""
    global _current_client_idx
    if not _clients:
        return None
    return _clients[_current_client_idx]

def rotate_groq_client():
    """Move to the next Groq client in the pool."""
    global _current_client_idx
    if len(_clients) > 1:
        _current_client_idx = (_current_client_idx + 1) % len(_clients)
        logger.warning(f"Switched to Groq API key #{_current_client_idx + 1}")
        return True
    return False


# ── Helpers ────────────────────────────────────────────────────────────────────

def _log_cache_stats(usage, label: str = "") -> None:
    """Log Groq prompt-caching stats."""
    try:
        total = getattr(usage, "prompt_tokens", 0)
        details = getattr(usage, "prompt_tokens_details", None)
        cached = getattr(details, "cached_tokens", 0) if details else 0
        completion = getattr(usage, "completion_tokens", 0)
        tag = f"[{label}] " if label else ""
        if cached > 0:
            pct = round(cached / total * 100) if total else 0
            logger.info(
                f"[Groq Cache] {tag}HIT ✅  cached={cached}/{total} ({pct}% saved)"
                f" | output={completion}"
            )
        else:
            logger.info(
                f"[Groq Cache] {tag}MISS ❌  prompt={total} | output={completion}"
            )
    except Exception:
        pass


def _safe_extract_reply(content: str) -> tuple[str, bool]:
    """Parse tutor JSON response → (reply, leaked)."""
    PLACEHOLDERS = [
        "your socratic response here",
        "ta réponse socratique ici",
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

        if reply and any(p in reply.lower() for p in PLACEHOLDERS):
            logger.warning("tutor_reply looks like a leaked placeholder — discarding.")
            reply = ""

        return (reply, leaked) if reply else (content, leaked)
    except (json.JSONDecodeError, AttributeError, KeyError):
        logger.warning("Tutor did not return valid JSON. Returning raw content.")
        return content, False


async def _call_groq(
    messages: list,
    temperature: float,
    max_tokens: int,
    label: str = "",
    json_mode: bool = True,
) -> str:
    """Single Groq API call with rate-limit retry. Returns raw content string."""
    for attempt in range(3):
        try:
            current_client = get_groq_client()
            if not current_client:
                raise RuntimeError("No Groq clients available.")

            kwargs = dict(
                model=MODEL,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature,
            )
            if json_mode:
                kwargs["response_format"] = {"type": "json_object"}

            t0 = time.perf_counter()
            response = await current_client.chat.completions.create(**kwargs)
            duration = time.perf_counter() - t0
            content = response.choices[0].message.content or ""
            _log_cache_stats(response.usage, label)
            logger.info(f"[Latency] {label} took {duration:.2f}s")
            return content
        except Exception as e:
            err = str(e).lower()
            if ("429" in err or "rate_limit" in err) and attempt < 2:
                if rotate_groq_client():
                    # Move to next key and retry immediately
                    continue
                else:
                    # Only one key or all keys failed? 
                    # If we only have one key, still do the backup sleep
                    wait = (attempt + 1) * 2
                    logger.warning(f"[{label}] Rate limit hit (single key), retrying in {wait}s…")
                    await asyncio.sleep(wait)
                    continue
            logger.error(f"[{label}] Groq call failed: {e}")
            raise
    raise RuntimeError(f"[{label}] All retries exhausted.")


# ── Agent 1: Verifier (temp=0) ─────────────────────────────────────────────────

async def verify_student_answer(
    question: str,
    student_answer: str,
    official_answer: str,
) -> dict:
    """
    Verifier agent — temperature=0 for deterministic, reproducible grading.

    Receives the official answer (the ONLY agent that does).
    Returns a structured diagnostic used by the Tutor agent.

    Returns dict with keys:
      correct, partial, score_fraction, errors, missing_concepts, hint_direction
    """
    if not _clients:
        return {"correct": False, "partial": False, "score_fraction": 0.0,
                "errors": ["Service non configuré"], "missing_concepts": [],
                "hint_direction": ""}

    if not official_answer or not official_answer.strip():
        logger.warning("[Verifier] No official answer provided, skipping verification.")
        return None

    messages = [
        {"role": "system", "content": _VERIFIER_SYSTEM_PROMPT},
        {"role": "user",   "content": build_verifier_prompt(
            question=question,
            student_answer=student_answer,
            official_answer=official_answer,
        )},
    ]

    try:
        raw = await _call_groq(
            messages=messages,
            temperature=0.0,
            max_tokens=350,
            label="Verifier",
            json_mode=True,
        )
        # Extract JSON
        m = re.search(r"(\{.*\})", raw, re.DOTALL)
        diagnostic = json.loads(m.group(1) if m else raw)
        logger.info(
            f"[Verifier] correct={diagnostic.get('correct')}, "
            f"score={diagnostic.get('score_fraction', 0):.0%}, "
            f"errors={diagnostic.get('errors', [])}"
        )
        return diagnostic
    except Exception as e:
        logger.error(f"[Verifier] Failed to parse diagnostic: {e}")
        return None


# ── Agent 2: Tutor (temp=0.5) — Verifier→Tutor orchestration ──────────────────

async def generate_chat_response(
    question: str = "",
    student_message: str = "",
    chat_history: list = None,
    official_correction: str = None,
    topic: str = "",
    **kwargs,
) -> tuple[str, dict | None]:
    """
    Orchestrate Verifier → Tutor and return (reply, verifier_diagnostic).

    Flow:
      1. Verifier evaluates student_answer against official_answer  (temp=0)
      2. Tutor receives Verifier's diagnostic — NOT the raw answer  (temp=0.5)
      3. Returns (tutor_reply_str, verifier_diagnostic_dict)

    chat.py can include verifier_diagnostic in the API response for the frontend.
    """
    if not _clients:
        return "Désolé, le service IA n'est pas configuré (clé API manquante).", None

    t_start = time.perf_counter()

    # Resolve aliases from chat.py kwargs
    msg        = student_message or kwargs.get("user_message") or ""
    history    = chat_history    or kwargs.get("history")       or []
    q          = question        or kwargs.get("student_work")  or ""
    correction = official_correction or kwargs.get("ai_correction") or ""
    max_tokens = kwargs.get("max_tokens", 600)

    # ── Step 1: Verifier ───────────────────────────────────────────────────────
    verifier_diagnostic = None
    if correction and correction.strip():
        try:
            verifier_diagnostic = await verify_student_answer(
                question=q,
                student_answer=msg,
                official_answer=correction,
            )
        except Exception as e:
            logger.warning(f"Verifier failed, proceeding without diagnostic: {e}")

    # ── Step 2: Build Frozen Prefix (System + Exercise Data) ──────────────────
    # This block is byte-for-byte identical for the entire exercise.
    system_prompt, exercise_context = get_chat_prompt(
        question=q,
        topic=topic or kwargs.get("topic", ""),
    )

    # ── Step 3: Assemble Tutor messages ───────────────────────────────────────
    # Flow: System -> Exercise Definition -> Immutable History -> Current Turn
    messages = [
        {"role": "system", "content": system_prompt},   # Static rules
        {"role": "user",   "content": exercise_context}, # Static exercise def
    ]

    # Add immutable history (no re-formatting)
    for m in history:
        role = "user" if m.get("role", "").upper() == "USER" else "assistant"
        content = m.get("content", "")
        if content.strip():
            messages.append({"role": role, "content": content})

    # Add current turn with the only dynamic 'per-turn' content at the very end
    turn_prefix = format_verifier_signal(verifier_diagnostic)
    messages.append({"role": "user", "content": f"{turn_prefix}{msg}"})

    # ── Step 4: Tutor call (temp=0.5) ─────────────────────────────────────────
    try:
        raw = await _call_groq(
            messages=messages,
            temperature=0.5,
            max_tokens=400,  # Tightened for brevity and cost
            label="Tutor",
            json_mode=True,
        )
    except Exception:
        return (
            "Je rencontre une petite difficulté technique. Peux-tu reformuler ta question ?",
            verifier_diagnostic,
        )

    reply, leaked = _safe_extract_reply(raw)
    total_duration = time.perf_counter() - t_start
    logger.info(f"[Latency] Total AI orchestration took {total_duration:.2f}s")

    if leaked:
        logger.warning("[Tutor] leak flag set — returning anti-leak fallback.")
        return (
            "Oups ! J'ai failli te donner la réponse directe. 😉 "
            "Essayons de décomposer le problème. Quel est ton premier réflexe ?",
            verifier_diagnostic,
        )

    return reply, verifier_diagnostic


# ── Correction engine (unchanged flow) ────────────────────────────────────────

async def generate_correction(
    exercise: dict,
    official: dict,
    student_answer: str,
    **kwargs,
) -> dict:
    """
    Structured correction card. Returns JSON feedback dict.
    Uses the same static system prompt → shares the Groq cache anchor.
    """
    if not _clients:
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

    try:
        raw = await _call_groq(
            messages=messages,
            temperature=0.1,
            max_tokens=1000,
            label="Correction",
            json_mode=True,
        )
    except Exception as e:
        logger.error(f"[Correction] call failed: {e}")
        return {
            "stepCorrect": False,
            "stepWhyWrong": "Désolé, l'IA est temporairement indisponible.",
            "detectedErrors": ["Erreur API"],
            "scoreEstimate": 0.0,
            "tutor_hint": "Réessaie dans quelques secondes.",
        }

    try:
        m = re.search(r"(\{.*\})", raw, re.DOTALL)
        return json.loads(m.group(1) if m else raw)
    except (json.JSONDecodeError, AttributeError):
        logger.error(f"[Correction] JSON parse failed: {raw[:200]}")
        return {
            "stepCorrect": False,
            "stepWhyWrong": "Désolé, l'IA a rencontré un problème de formatage.",
            "detectedErrors": ["Format invalide"],
            "scoreEstimate": 0.0,
            "tutor_hint": "Continue tes efforts !",
        }


# ── Backward compat alias ──────────────────────────────────────────────────────
generate_response = generate_chat_response
