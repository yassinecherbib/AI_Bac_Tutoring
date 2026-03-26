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

# Shown only to the model when RAG returns an official key — keeps tutor style, not exam-rubric dumps.
# Does NOT modify test_prompt.md; this block is appended after it and takes priority for judging this turn.
TUTOR_OFFICIAL_KEY_INSTRUCTIONS = """

---

## Pipeline RAG — priorité sur cette réponse (ne pas contredire le corrigé type ci-dessus)

Le bloc **Corrigé type (interne)** juste **au-dessus** est la **référence d’examen** pour **cette** question. Il prime sur toute habitude générale d’orienter vers Python.

### Notation algorithmique vs Python (crucial)
- Si le corrigé type utilise la **notation algorithmique tunisienne** (`←`, `Concat`, `Tronc`, `Sous-chaine`, etc.), alors une réponse de l’élève qui reprend cette logique — **y compris avec `Concat`** — est **correcte** pour le bac. **Ne dis pas** que `Concat` est « incorrect » ni qu’il faut « utiliser `+` à la place » : `Concat` est l’instruction officielle de concaténation en algorithmique.
- Le tableau Algorithm ↔ Python du prompt sert à **expliquer le lien** si l’élève parle de Python ou est confus ; il ne sert **pas** à **rejeter** une réponse algorithmique qui **correspond déjà** au corrigé type RAG.
- Si l’élève a raison (équivalent au corrigé type) : félicite brièvement, rappelle le **principe** (ex. concaténer = mettre bout à bout, avec séparateur si demandé), **sans** imposer une réécriture en Python.
- Si l’élève est faux par rapport au corrigé type : **une** question ou **un** indice — toujours **sans** livrer la ligne complète du corrigé d’un coup.

### Style tuteur (inchangé)
- **Ne recopie pas** le corrigé type mot pour mot.
- **N’écris pas** un barème ni une solution développée ligne par ligne.
- Réponse courte : environ **5–8 phrases maximum**, ton chaleureux.
"""


def get_chat_prompt(
    question: str,
    student_answer: str,
    official_correction: str | None = None,
) -> str:
    """
    Load test_prompt.md and inject question/answer variables.
    Optional official_correction: RAG key — used only to judge equivalence, not to dump the solution.
    Order: base prompt → corrigé (interne) → instructions RAG (last = highest priority for this turn).
    """
    base = get_prompt_text(SYSTEM_PROMPT_FILE)
    base = base.replace("{{QUESTION}}", question).replace("{{STUDENT_ANSWER}}", student_answer)
    if official_correction and official_correction.strip():
        base += "\n\n---\nCorrigé type (interne) — référence examen pour cette question :\n"
        base += official_correction.strip()[:4000]
        base += TUTOR_OFFICIAL_KEY_INSTRUCTIONS
    
    # Enforce JSON-only output for the tutor chat
    json_rules = """

---

## OUTPUT FORMAT (MANDATORY)
Respond with ONLY a raw JSON object — no markdown, no code fences, no extra text.
The JSON must have exactly two keys:

{"tutor_reply": "<ta réponse Socratique ici, en français>", "leaked_solution": false}

Rules:
- "tutor_reply" must contain your actual French tutoring response (NOT a placeholder, NOT this instruction).
- "leaked_solution" is true only if you gave the full solution/code directly; otherwise false.
- If you are tempted to write "Your answer here" or copy this template literally, STOP and write the real response instead.
"""
    return base + json_rules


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
    section: str = "Mathématiques",
) -> str:
    """Build the user message for the correction engine."""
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
