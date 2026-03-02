import os


def get_prompt_text(filename: str) -> str:
    """Load a prompt template from the prompts directory."""
    prompts_dir = os.path.dirname(os.path.abspath(__file__))
    filepath = os.path.join(prompts_dir, filename)
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()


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
