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

# Initialize logger
logger = logging.getLogger(__name__)
if not logger.handlers:
    logging.basicConfig(level=os.environ.get("LOG_LEVEL", "INFO"))

# ── 1. API CONNECTION ──────────────────────────────────────────────────────────
# Prioritize Groq
if settings.GROQ_API_KEY:
    client = AsyncGroq(api_key=settings.GROQ_API_KEY)
    MODEL = settings.GROQ_MODEL
    logger.info(f"Using Groq with model {MODEL}")
else:
    client = None
    MODEL = "llama3.1-8b"
    logger.warning("GROQ_API_KEY not found in settings.")

# ── 2 & 3. CHAT RESPONSE FUNCTION ─────────────────────────────────────────────
async def generate_chat_response(
    question: str = "",
    student_message: str = "",
    chat_history: list = None,
    official_correction: str = None,
    **kwargs
) -> str:
    """
    Generate a tutor-style chat response using the Groq model.
    Includes anti-leak protection for Tunisia's Bac Exam.
    Supports user_message/history/student_work/ai_correction for chat.py.
    """
    if not client:
        return "Désolé, le service IA n'est pas configuré (clé API manquante)."

    # Handle chat.py naming
    msg = student_message or kwargs.get("user_message") or ""
    history = chat_history or kwargs.get("history") or []
    q = question or kwargs.get("student_work") or ""  # Use student_work as question context if provided
    correction = official_correction or kwargs.get("ai_correction") or ""
    max_tokens = kwargs.get("max_tokens", 800)

    # 1. Build context/system prompt
    full_system_prompt = get_chat_prompt(
        question=q,
        student_answer=msg,
        official_correction=correction
    )

    # 2. Format history for Groq
    messages = [{"role": "system", "content": full_system_prompt}]
    
    if history:
        for m in history:
            role = "user" if m.get("role", "").upper() == "USER" else "assistant"
            messages.append({"role": role, "content": m.get("content", "")})

    # Add the current user message
    messages.append({"role": "user", "content": msg})

    try:
        # Call the API — retry up to 3 times on rate limit
        for attempt in range(3):
            try:
                # Use AsyncGroq client directly
                response = await client.chat.completions.create(
                    model=MODEL,
                    messages=messages,
                    max_tokens=max_tokens,
                    temperature=0.7,
                    # Groq specific: some models support JSON mode
                    response_format={"type": "json_object"} if "70b" in MODEL.lower() or "preview" in MODEL.lower() or "scout" in MODEL.lower() else None
                )
                content = response.choices[0].message.content or ""
                
                # 3. Parse JSON or Extract Content
                try:
                    # Attempt to extract JSON from markdown if present, or parse raw
                    json_str = content
                    if "```json" in content:
                        json_str = re.search(r"```json\s*(.*?)\s*```", content, re.DOTALL).group(1)
                    elif "```" in content:
                        # Fallback for generic code block
                        match = re.search(r"```\s*(.*?)\s*```", content, re.DOTALL)
                        if match:
                            json_str = match.group(1)
                    
                    data = json.loads(json_str)
                    tutor_reply = data.get("tutor_reply", "")
                    leaked = data.get("leaked_solution", False)

                    # Guard: detect if the model echoed the prompt template literally
                    PLACEHOLDER_SIGNS = [
                        "Your Socratic response here",
                        "ta réponse Socratique ici",
                        "Your answer here",
                        "OUTPUT FORMAT",
                        "MANDATORY",
                    ]
                    if tutor_reply and any(p.lower() in tutor_reply.lower() for p in PLACEHOLDER_SIGNS):
                        logger.warning("tutor_reply looks like a leaked prompt placeholder — discarding and using raw content.")
                        tutor_reply = ""

                    if leaked:
                        logger.warning("AI detected its own solution leak. Using fallback.")
                        return "Oups ! J'ai failli te donner la réponse directe. 😉 Essayons plutôt de décomposer le problème ensemble. Quel est ton premier réflexe pour cette question ?"
                    
                    if tutor_reply:
                        return tutor_reply
                    # tutor_reply was empty or a placeholder — fall back to raw content
                    logger.warning("tutor_reply empty after JSON parse; returning raw content.")
                    return content
                except (json.JSONDecodeError, AttributeError, KeyError):
                    logger.warning("AI did not return valid JSON for chat. Returning raw content if safe.")
                    # Safety check for raw content
                    if "```" in content or "code" in content.lower() or "import" in content.lower():
                        if leaked_check := ("correct_solution" in content.lower() or "solution is" in content.lower()):
                            return "Désolé, je ne peux pas donner la solution directement. Essayons de réfléchir ensemble : quel concept de ton cours pourrais-tu utiliser ici ?"
                    return content

            except Exception as e:
                err_msg = str(e).lower()
                if ("429" in err_msg or "rate_limit" in err_msg) and attempt < 2:
                    await asyncio.sleep((attempt + 1) * 5)
                    continue
                raise e

    except Exception as e:
        logger.error(f"Error generating chat response: {e}")
        return "Je rencontre une petite difficulté technique pour te répondre. Peux-tu reformuler ta question ?"

# ── 4. STRUCTURED CORRECTION FUNCTION ─────────────────────────────────────────
async def generate_correction(
    exercise: dict,
    official: dict,
    student_answer: str,
    **kwargs
) -> dict:
    """
    The main correction logic. Returns a dictionary with structured feedback.
    """
    if not client:
        return {
            "stepCorrect": False,
            "stepWhyWrong": "Désolé, le service IA n'est pas configuré.",
            "detectedErrors": ["Configuration manquante"],
            "scoreEstimate": 0.0,
            "tutor_hint": "Veuillez contacter l'administrateur."
        }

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
        key_concepts=official.get("key_concepts", []),
        section=exercise.get("section", "Mathématiques")
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]

    # 3. Call Groq
    for attempt in range(3):
        try:
            response = await client.chat.completions.create(
                model=MODEL,
                messages=messages,
                max_tokens=1000,
                temperature=0.1, # Lower temperature for better JSON
                response_format={"type": "json_object"}
            )
            raw_content = response.choices[0].message.content or ""
            break
        except Exception as e:
            err_msg = str(e).lower()
            if ("429" in err_msg or "rate_limit" in err_msg) and attempt < 2:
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
        logger.error(f"Failed to parse JSON from correction: {raw_content[:200]}...")
        return {
            "stepCorrect": False,
            "stepWhyWrong": "Désolé, l'IA a rencontré un problème de formatage.",
            "detectedErrors": ["Format de réponse invalide"],
            "scoreEstimate": 0.0,
            "tutor_hint": "L'IA a eu du mal à formater sa réponse, mais continue tes efforts !"
        }

# Keep alias for compatibility during migration
generate_response = generate_chat_response

# Keep alias for compatibility during migration
generate_response = generate_chat_response
