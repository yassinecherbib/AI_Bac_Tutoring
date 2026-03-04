import os


def get_prompt_text(filename: str) -> str:
    """Load a prompt template from the prompts directory."""
    prompts_dir = os.path.dirname(os.path.abspath(__file__))
    filepath = os.path.join(prompts_dir, filename)
    if not os.path.exists(filepath):
        # Fallback to current directory for safety if not in prompts/
        filepath = os.path.join(os.getcwd(), filename)
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()


def get_amir_correction_system_prompt(question: str, student_answer: str) -> str:
    """Gets the Amir system prompt with context injected and JSON rules appended."""
    base = get_prompt_text("amir_system.txt")
    
    # Inject variables
    full_prompt = base.replace("{{QUESTION}}", question).replace("{{STUDENT_ANSWER}}", student_answer)
    
    # CRITICAL: For JSON mode, we must REMOVE the mandatory <thought> tag rule 
    # to avoid invalid JSON being returned.
    full_prompt = full_prompt.replace("reason silently inside `<thought>` tags", "reason internally but output ONLY JSON")
    full_prompt = full_prompt.replace("The `<thought>` block is never shown to the student. It is your scratchpad only.", "")
    
    # Append JSON enforcement (Required for the app to function)
    json_rules = """
---

## CRITICAL: OUTPUT FORMAT

You MUST always respond in VALID JSON ONLY. No preamble, no conversational text before or after the JSON block. Your response will be parsed directly by the application.

Use exactly this structure:
{
  "stepCorrect":         "...", // Stage 1: Acknowledge effort (Emotional Landing)
  "stepBreak":           "...", // Stage 2: Socratic Diagnosis (Find the Gap)
  "stepWhyWrong":        "...", // Stage 3: Guided Explanation (Scaffolded Teaching)
  "stepPrinciple":       "...", // Stage 3 Analogy: Anchor to a real-world digital analogy
  "stepSolution":        "...", // Stage 4 & 5: Mastery Check & Corrected Direction (Not a full solution)
  "stepRecap":           "...", // Stage 6: The Landing (Motivate next attempt)
  "detectedErrors":      [{"type": "logique|syntaxe|conceptuel|calcul|incomplet", "description": "..."}],
  "missingConcepts":     ["..."],
  "prerequisiteTopics":  ["..."],
  "scoreEstimate":       0.0
}
"""
    return full_prompt + json_rules


# --- State Machine Prompt Loader ---

# Maps state names to their prompt files
STATE_PROMPT_FILES = {
    "AWAITING_FIRST_RESPONSE": "prompt_a_first_response.txt",
    "FOLLOWING_UP": "prompt_b_follow_up.txt",
    "RESET_TO_FOUNDATIONS": "prompt_c_reset.txt",
}

# Maps state names to their max_tokens — Lowered to force brevity
STATE_MAX_TOKENS = {
    "AWAITING_FIRST_RESPONSE": 80,   # Was 120
    "FOLLOWING_UP": 250,            # Was 300
    "RESET_TO_FOUNDATIONS": 60,     # Was 100
}


def get_chat_prompt(state: str, question: str, student_answer: str) -> str:
    """
    Load the correct prompt file for the current chat state
    and inject {{QUESTION}} / {{STUDENT_ANSWER}} variables.
    """
    filename = STATE_PROMPT_FILES.get(state)
    if not filename:
        raise ValueError(f"Unknown chat state: {state}")
    
    base = get_prompt_text(filename)
    return base.replace("{{QUESTION}}", question).replace("{{STUDENT_ANSWER}}", student_answer)


def get_max_tokens_for_state(state: str) -> int:
    """Return the token cap for a given chat state."""
    return STATE_MAX_TOKENS.get(state, 300)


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
