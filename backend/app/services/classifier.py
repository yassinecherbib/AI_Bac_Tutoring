"""
Enhanced disengagement classifier for the chat state machine.

Determines whether a student's reply is a genuine attempt or a disengaged response.
Includes frustration detection and short-reply handling.
"""


# --- Phrase dictionaries ---

DISENGAGED_PHRASES = [
    # French
    "je sais pas", "jsais pas", "j'sais pas", "je sais po",
    "je comprends pas", "j'comprends pas", "je ne comprends pas",
    "dis moi", "dites moi", "montre moi",
    "je ne sais pas", "aucune idée", "aucune idee",
    "c'est quoi", "c quoi", "je sais plus",
    "donne moi la réponse", "donne moi la reponse",
    # English
    "i don't know", "idk", "i dont know",
    "i don't understand", "i dont understand",
    "just tell me", "tell me", "show me",
    "no idea", "no clue", "give me the answer",
    # Darija
    "ma3raftch", "ma3reftch", "manich fahem", "mafhemtch",
    "blaps", "wella", "goli", "9oli", "ma3andich fikra",
]

FRUSTRATION_PHRASES = [
    # French
    "c'est trop dur", "trop difficile", "j'en ai marre",
    "je comprends rien", "rien compris", "ca sert a rien",
    "ça sert à rien", "je peux pas", "impossible",
    "j'arrive pas", "j'y arrive pas", "laisse tomber",
    # English
    "too hard", "too difficult", "i give up",
    "this is impossible", "i can't", "forget it",
    # Darija
    "barsha s3iba", "ma9ditch", "5alini",
]

# Minimum character threshold for a "real" reply
MIN_REPLY_LENGTH = 15


def classify_reply(student_text: str) -> str:
    """
    Classify a student's reply as 'attempt' or 'disengaged'.

    Logic order:
        1. Empty / very short  -> disengaged
        2. Known frustration   -> disengaged
        3. Known disengagement -> disengaged
        4. Else                -> attempt

    Returns:
        'attempt'     — the student made a real effort
        'disengaged'  — low-effort or frustrated reply, needs a foundation reset
    """
    cleaned = student_text.strip().lower()

    # 1. Empty or very short replies
    if len(cleaned) < MIN_REPLY_LENGTH:
        return "disengaged"

    # 2. Frustration detection (even if long, frustration = reset)
    if any(phrase in cleaned for phrase in FRUSTRATION_PHRASES):
        return "disengaged"

    # 3. Known disengagement phrases
    if any(phrase in cleaned for phrase in DISENGAGED_PHRASES):
        return "disengaged"

    return "attempt"
