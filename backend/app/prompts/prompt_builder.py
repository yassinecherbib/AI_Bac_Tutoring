"""
Prompt Builder — Cache-friendly design for Groq Automatic Prompt Caching.

KEY PRINCIPLE:
  The system message must be byte-for-byte identical on every call for Groq cache hits.
  We achieve this by injecting the relevant Algorithm/Python conventions into the
  {{CONVENTIONS}} placeholder ONCE at load time, keyed on the exercise topic.

  The STATIC_SYSTEM_PROMPT (without conventions) is the base.
  get_static_system_prompt(question, topic) fills {{CONVENTIONS}} from conventions.json
  and returns a per-topic frozen string — still stable across messages in the same exercise.

  Dynamic per-message data (student answer, verifier diagnostic) goes in the USER message.

Public API:
  get_static_system_prompt(conventions_key)      -> str    (cached per topic)
  get_chat_prompt(question, topic="")            -> tuple[str, str] (Frozen Prefix)
  format_verifier_signal(diagnostic)             -> str    (Turn Prefix)
  build_verifier_prompt(question, student_answer,
                        official_answer)          -> str
  build_correction_prompt(...)                   -> str
"""

import json
import os
from functools import lru_cache

# ── Load files at import time ──────────────────────────────────────────────────
_PROMPTS_DIR = os.path.dirname(os.path.abspath(__file__))

with open(
    os.path.join(_PROMPTS_DIR, "test_prompt.md"), "r", encoding="utf-8", newline="\n"
) as _f:
    _BASE_SYSTEM_PROMPT: str = _f.read()

with open(
    os.path.join(_PROMPTS_DIR, "conventions.json"), "r", encoding="utf-8"
) as _f:
    _CONVENTIONS: dict = json.load(_f)


# ── DynamicPromptBuilder ───────────────────────────────────────────────────────

def _detect_relevant_sections(question_text: str, topic: str = "") -> list[str]:
    """
    Return the list of convention section keys relevant to this exercise.
    Always includes 'io' (almost every exercise uses I/O).
    Uses keyword matching on question text + topic.
    """
    combined = (question_text + " " + topic).lower()
    matched = ["io"]  # always inject I/O conventions

    for key, section in _CONVENTIONS.items():
        if key == "io":
            continue
        keywords = section.get("keywords", [])
        if any(kw in combined for kw in keywords):
            if key not in matched:
                matched.append(key)

    return matched


def _render_section(key: str) -> str:
    """Render a single convention section as a markdown block."""
    section = _CONVENTIONS.get(key, {})
    lines = [f"### {section.get('title', key)}"]

    if "mappings" in section:
        lines.append("| Algorithmique | Python |")
        lines.append("|---|---|")
        for m in section["mappings"]:
            lines.append(f"| `{m['algo']}` | `{m['python']}` |")

    if "rules" in section:
        for rule in section["rules"]:
            lines.append(f"- {rule}")

    if "note" in section:
        lines.append(f"\n> {section['note']}")

    return "\n".join(lines)


@lru_cache(maxsize=32)
def _build_conventions_block(sections_key: str) -> str:
    """
    Build and cache the markdown conventions block for a given frozenset of sections.
    sections_key is a sorted comma-joined string of section names (hashable for lru_cache).
    """
    sections = sections_key.split(",")
    return "\n\n".join(_render_section(s) for s in sections)


def get_relevant_conventions(question_text: str, topic: str = "") -> str:
    """Return the markdown conventions block for the given question/topic."""
    sections = _detect_relevant_sections(question_text, topic)
    cache_key = ",".join(sorted(sections))
    return _build_conventions_block(cache_key)


@lru_cache(maxsize=32)
def get_static_system_prompt(conventions_key: str) -> str:
    """
    Return the system prompt with conventions injected.
    Cached per conventions_key → same topic = identical string = Groq cache hit.
    """
    conventions_md = _build_conventions_block(conventions_key)
    return _BASE_SYSTEM_PROMPT.replace("{{CONVENTIONS}}", conventions_md)


# ── Verifier prompt ────────────────────────────────────────────────────────────

_VERIFIER_SYSTEM_PROMPT = """You are a precise answer verifier for Tunisian Baccalaureate Informatics exams (algorithmics and Python).

Your task: Compare the student's answer to the official answer and return a JSON diagnostic.

OUTPUT — ONLY valid JSON, no extra text:
{
  "correct": true|false,
  "partial": true|false,
  "score_fraction": 0.0,
  "errors": ["specific error description"],
  "missing_concepts": ["concept name"],
  "hint_direction": "Une phrase en français indiquant AU TUTEUR quoi guider — sans donner la solution"
}

Rules:
- "correct" = true only if the student's logic/result is equivalent to the official answer.
- Tunisian algorithmic notation (←, Concat, Tronc, Sous_chaine, etc.) is VALID — never penalize it.
- "hint_direction" must NOT contain the solution or the official code — only the direction.
- "score_fraction" is 0.0 to 1.0 (e.g. 0.5 = half credit).
- Be strict but fair. Common partial credit: correct logic but wrong variable name = 0.7."""


def build_verifier_prompt(
    question: str,
    student_answer: str,
    official_answer: str,
) -> str:
    """Build the user message for the Verifier agent."""
    return f"""ÉNONCÉ :
{question.strip()[:1500]}

---
RÉPONSE OFFICIELLE :
{official_answer.strip()[:2000]}

---
RÉPONSE DE L'ÉLÈVE :
{student_answer.strip()[:1000]}

---
Analyse et retourne le JSON de diagnostic."""


# ── Chat prompt ────────────────────────────────────────────────────────────────

_RAG_NOTE = (
    "\n\n### Note interne sur la correction\n"
    "Le système de vérification a analysé la réponse de l'élève. "
    "Utilise **uniquement** le diagnostic ci-dessous pour guider — "
    "ne révèle pas la solution complète.\n\n"
)

_TUTOR_REMINDER = (
    "\n\n---\n"
    "**Rappel** : Une seule question ou un seul indice par tour. "
    "Réponds en 3–6 phrases maximum.\n"
)


def get_chat_prompt(
    question: str,
    topic: str = "",
) -> tuple[str, str]:
    """
    Return (system_prompt, static_user_context).

    This defines the 'Frozen Prefix' of the conversation.
    It is byte-for-byte identical for the entire exercise duration.
    """
    # Detect relevant conventions for this question/topic
    sections = _detect_relevant_sections(question, topic)
    conventions_key = ",".join(sorted(sections))
    system_prompt = get_static_system_prompt(conventions_key)

    # Build static exercise context
    parts = ["## Données de l'exercice\n"]

    if question and question.strip():
        parts.append(f"**Énoncé :** {question.strip()[:800]}\n")

    if topic:
        parts.append(f"**Thème :** {topic}\n")

    return system_prompt, "".join(parts)


def format_verifier_signal(diagnostic: dict | None) -> str:
    """
    Convert the Verifier diagnostic into a compact 'Internal Note'
    to be prepended to the latest student message.
    """
    if not diagnostic:
        return ""

    correct = diagnostic.get("correct", False)
    partial = diagnostic.get("partial", False)
    errors = diagnostic.get("errors", [])
    hint_dir = diagnostic.get("hint_direction", "")

    status = "Correct" if correct else ("Partiel" if partial else "Incorrect")
    err_str = f" | Erreurs: {', '.join(errors)}" if errors else ""
    hint_str = f" | Guidance: {hint_dir}" if hint_dir else ""

    return f"[MONITEUR: Statut={status}{err_str}{hint_str}]\n\n"


# ── Correction engine prompt ───────────────────────────────────────────────────

def get_amir_correction_system_prompt(question: str = "", student_answer: str = "") -> str:
    """Return the static system prompt for the correction engine."""
    sections = _detect_relevant_sections(question)
    conventions_key = ",".join(sorted(sections))
    return get_static_system_prompt(conventions_key)


def get_max_tokens_for_state(state: str) -> int:
    """Flat token cap."""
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
Langue : {lang}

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
