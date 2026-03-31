"""
Prompt Builder — Cache-friendly design for Groq Automatic Prompt Caching.

KEY PRINCIPLE (Groq exact-prefix matching):
  The system message MUST be a byte-for-byte identical string on every call.
  Even a single extra space or newline breaks the cache.

  ✅ STATIC  → system message   (loaded once from test_prompt.md, never mutated)
  ✅ DYNAMIC → user context block injected as the FIRST user message in the turn

This means get_chat_prompt() now returns (system_prompt, user_context) as a tuple.
ai_service.py assembles the final messages list like:
  [
    {"role": "system",  "content": system_prompt},   # ← STATIC, cache anchor
    {"role": "user",    "content": user_context},     # ← dynamic exercise data
    *history,                                          # ← previous turns
    {"role": "user",    "content": student_message},  # ← current message
  ]
"""

import os

# ── Load the static system prompt ONCE at import time ─────────────────────────
# Reading it here (module level) means:
#   1. No file I/O on every request.
#   2. The string object is identical in memory → guaranteed exact-match for Groq.

_PROMPTS_DIR = os.path.dirname(os.path.abspath(__file__))
_SYSTEM_PROMPT_PATH = os.path.join(_PROMPTS_DIR, "test_prompt.md")

with open(_SYSTEM_PROMPT_PATH, "r", encoding="utf-8", newline="\n") as _f:
    # Force LF line endings — \r\n would change the prefix hash and break caching.
    STATIC_SYSTEM_PROMPT: str = _f.read()


# ── RAG instructions block (appended to user context, NOT the system prompt) ──
_RAG_INSTRUCTIONS = (
    "\n\n---\n"
    "## Corrigé type (interne) — référence examen pour cette question\n"
    "Le bloc ci-dessous est la référence officielle. "
    "Utilise-le UNIQUEMENT pour juger si la réponse de l'élève est correcte. "
    "Ne le recopie PAS mot pour mot. "
    "Si le corrigé utilise la notation algorithmique tunisienne (`←`, `Concat`, etc.), "
    "une réponse utilisant ces notations est correcte pour le bac.\n\n"
)

_TUTOR_KEY_INSTRUCTIONS = (
    "\n\n---\n"
    "### Rappel style tuteur\n"
    "- Si l'élève a raison : félicite brièvement + explique le principe.\n"
    "- Si l'élève est faux : une seule question ou un seul indice — jamais la ligne complète.\n"
    "- Réponse courte : 3–6 phrases maximum.\n"
)


def get_chat_prompt(
    question: str,
    student_answer: str,
    official_correction: str | None = None,
) -> tuple[str, str]:
    """
    Return (system_prompt, user_context_block).

    system_prompt   → 100% static; serves as Groq cache anchor.
    user_context    → per-request dynamic data injected as the first user message.

    The caller (ai_service.py) is responsible for assembling the final
    messages list in the correct order.
    """
    # Build the dynamic user context block
    parts = ["## Contexte de l'exercice en cours\n"]

    if question and question.strip():
        parts.append(f"**Énoncé :**\n{question.strip()}\n")

    if student_answer and student_answer.strip():
        parts.append(f"\n**Réponse de l'élève :**\n{student_answer.strip()}\n")

    if official_correction and official_correction.strip():
        parts.append(_RAG_INSTRUCTIONS)
        parts.append(official_correction.strip()[:4000])
        parts.append(_TUTOR_KEY_INSTRUCTIONS)

    user_context = "".join(parts)
    return STATIC_SYSTEM_PROMPT, user_context


def get_amir_correction_system_prompt(question: str, student_answer: str) -> str:
    """
    Return the static system prompt for the CORRECTION engine.
    The caller appends the user prompt (build_correction_prompt) as a separate message.
    """
    return STATIC_SYSTEM_PROMPT


def get_max_tokens_for_state(state: str) -> int:
    """Flat token cap — state machine removed."""
    return 400


def build_correction_prompt(
    question_text: str,
    official_correction: str,
    student_answer: str,
    topic: str,
    max_points: float,
    key_concepts: list = None,
    lang: str = "FR",
    section: str = "Mathématiques",
) -> str:
    """Build the user message for the correction engine (sent as 'user' role)."""
    concepts_str = ", ".join(key_concepts) if key_concepts else "Non spécifiés"

    return f"""EXERCICE — {topic}
Section : {section}
Points maximum : {max_points}
Concepts clés : {concepts_str}
Langue de correction : {lang}

---
ÉNONCÉ :
{question_text}

---
CORRECTION OFFICIELLE :
{official_correction[:2400]}

---
RÉPONSE DE L'ÉLÈVE :
{student_answer}

---
TÂCHE :
Analyse la réponse. Retourne UNIQUEMENT ce JSON :

{{
  "stepCorrect":         "...",
  "stepBreak":           "...",
  "stepWhyWrong":        "...",
  "stepPrinciple":       "...",
  "stepSolution":        "...",
  "stepRecap":           "...",
  "detectedErrors":      [{{"type": "logique|syntaxe|conceptuel|calcul|incomplet", "description": "..."}}],
  "missingConcepts":     ["..."],
  "prerequisiteTopics":  ["..."],
  "scoreEstimate":       0.0
}}"""
