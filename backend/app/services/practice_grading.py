"""Server-owned answer keys and pure structured-practice grading.

Question wording remains a public learning asset.  Answer keys never cross the
HTTP boundary; callers receive only per-option correctness and Socratic-safe
feedback.
"""

from dataclasses import dataclass


ANSWER_KEYS: dict[int, dict[str, dict[str, str]]] = {
    2015: {
        "ex1-q1": {"q1-a": "V", "q1-b": "F", "q1-c": "F"},
        "ex1-q2": {"q2-a": "F", "q2-b": "V", "q2-c": "F"},
        "ex1-q3": {"q3-a": "F", "q3-b": "V", "q3-c": "V"},
        "ex1-q4": {"q4-a": "F", "q4-b": "V", "q4-c": "V"},
        "ex1-q5": {"q5-a": "F", "q5-b": "V", "q5-c": "V"},
    },
    2016: {
        "ex1-q1": {"q1-a": "V", "q1-b": "F", "q1-c": "V"},
        "ex1-q2": {"q2-a": "F", "q2-b": "V", "q2-c": "F"},
        "ex1-q3": {"q3-a": "F", "q3-b": "F", "q3-c": "V"},
        "ex1-q4": {"q4-a": "F", "q4-b": "V", "q4-c": "V"},
    },
    2018: {
        "ex2-q5": {"f1": "V", "f2": "F", "f3": "F", "f4": "F", "f5": "F"},
        "ex2-q6": {"f1": "F", "f2": "V", "f3": "F", "f4": "F", "f5": "F"},
        "ex2-q7": {"f1": "F", "f2": "F", "f3": "F", "f4": "V", "f5": "V"},
        "ex2-q8": {"f1": "F", "f2": "F", "f3": "V", "f4": "F", "f5": "F"},
    },
    2019: {
        "ex1-q1a": {"prop1": "F", "prop2": "F", "prop3": "F", "prop4": "V"},
        "ex1-q1b": {"inst1": "F", "inst2": "V", "inst3": "F", "inst4": "F"},
        "ex1-q2a": {"seq1": "V", "seq2": "F", "seq3": "V", "seq4": "V"},
        "ex1-q2b": {"hdr1": "F", "hdr2": "V", "hdr3": "F", "hdr4": "F"},
        "ex2-q1": {"x5403": "4", "x176": "3", "x3": "1"},
    },
}


@dataclass(frozen=True)
class StructuredGrade:
    is_fully_correct: bool
    per_option: dict[str, bool]
    message: str


def grade_structured_attempt(year: int, question_id: str, answers: dict[str, str]) -> StructuredGrade | None:
    expected = ANSWER_KEYS.get(year, {}).get(question_id)
    if expected is None:
        return None
    per_option = {option_id: answers.get(option_id, "").strip() == value for option_id, value in expected.items()}
    complete = all(answers.get(option_id, "").strip() for option_id in expected)
    fully_correct = complete and all(per_option.values())
    if fully_correct:
        message = "🎉 Félicitations ! Toutes tes réponses sont correctes."
    elif not complete:
        message = "⚠️ Réponds à toutes les propositions avant de valider."
    else:
        wrong_count = sum(not correct for correct in per_option.values())
        message = f"Il y a {wrong_count} erreur{'s' if wrong_count > 1 else ''}. Relis les propositions en rouge et réessaie."
    return StructuredGrade(fully_correct, per_option, message)
