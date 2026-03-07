import os


def get_prompt_text(filename: str) -> str:
    """Load a prompt template from the prompts directory."""
    prompts_dir = os.path.dirname(os.path.abspath(__file__))
    filepath = os.path.join(prompts_dir, filename)
    if not os.path.exists(filepath):
        filepath = os.path.join(os.getcwd(), filename)
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()


# ─────────────────────────────────────────────────────────────────────────────
# SINGLE PROMPT FILE: amir_system.txt
# Edit that file to change Amir's persona. It is read fresh on every request.
# Two variables are injected at runtime:
#   {{QUESTION}}       → the exercise text shown to the student
#   {{STUDENT_ANSWER}} → exactly what the student typed
# ─────────────────────────────────────────────────────────────────────────────

SYSTEM_PROMPT_FILE = "test_prompt.md"


def get_chat_prompt(question: str, student_answer: str) -> str:
    """
    Load test_prompt.md and inject question/answer variables.
    Used by the CHAT follow-up endpoint.
    """
    base = get_prompt_text(SYSTEM_PROMPT_FILE)
    return base.replace("{{QUESTION}}", question).replace("{{STUDENT_ANSWER}}", student_answer)


def get_amir_correction_system_prompt(question: str, student_answer: str) -> str:
    """
    Load test_prompt.md, inject variables, and append JSON output rules.
    Used by the CORRECTION engine (initial card — must return valid JSON).
    Do NOT remove the JSON block; the app parses it directly.
    """
    base = get_prompt_text(SYSTEM_PROMPT_FILE)
    full_prompt = base.replace("{{QUESTION}}", question).replace("{{STUDENT_ANSWER}}", student_answer)

    # Enforce JSON-only output for the correction card
    json_rules = """

---

## CRITICAL: OUTPUT FORMAT

You MUST respond in VALID JSON ONLY. No text before or after the JSON block.

{
  "stepCorrect":         "...",
  "stepBreak":           "...",
  "stepWhyWrong":        "...",
  "stepPrinciple":       "...",
  "stepSolution":        "...",
  "stepRecap":           "...",
  "detectedErrors":      [{"type": "logique|syntaxe|conceptuel|calcul|incomplet", "description": "..."}],
  "missingConcepts":     ["..."],
  "prerequisiteTopics":  ["..."],
  "scoreEstimate":       0.0
}
"""
    return full_prompt + json_rules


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
) -> str:
    """Build the user message for the correction engine."""
    concepts_str = ", ".join(key_concepts) if key_concepts else "Non spécifiés"

    return f"""EXERCICE — {topic}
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
