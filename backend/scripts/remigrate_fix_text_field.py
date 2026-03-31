"""
remigrate_fix_text_field.py  —  One-shot migration for tunibac-exercises
==========================================================================
BUG FIXED: The `text` field previously concatenated question + answer,
so the official answer was embedded AND returned to the Tutor agent on
every retrieval hit — breaking the Socratic tutor architecture.

NEW SCHEMA:
  text        = "Thème: ...\nConcepts clés: ...\nQuestion (...)\n{question_body}"
                ↑ This is the field Pinecone embeds. NO answer here.
  answer_text = full official answer  ← stored as metadata ONLY, never embedded

All other fields (topic, year, session, exercise_number, sub_question,
key_concepts, max_points) stay the same.

Source files used: bac_info_YYYY_qa.md (root-level, Q&A bold format)
Namespaces targeted: bac-2015, bac-2016, bac-2017, bac-2018, bac-2019

Usage (from backend/ directory):
    python scripts/remigrate_fix_text_field.py           # all years
    python scripts/remigrate_fix_text_field.py 2015 2016 # specific years
"""

import os
import re
import sys
import time

# ── Allow imports from backend/app ────────────────────────────────────────────
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pinecone import Pinecone
from app.config import settings

# ── Config ────────────────────────────────────────────────────────────────────
INDEX_NAME = "tunibac-exercises"
INDEX_HOST = settings.PINECONE_INDEX_HOST
BATCH_SIZE = 10

# Source files: root-level bac_info_YYYY_qa.md (Q&A bold format)
ROOT_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)  # c:\Users\User\Desktop\AI_Bac_Tutoring\

FILES = {
    2015: os.path.join(ROOT_DIR, "bac_info_2015_qa.md"),
    2016: os.path.join(ROOT_DIR, "bac_info_2016_qa.md"),
    2017: os.path.join(ROOT_DIR, "bac_info_2017_qa.md"),
    2018: os.path.join(ROOT_DIR, "bac_info_2018_qa.md"),
    2019: os.path.join(ROOT_DIR, "bac_info_2019_qa.md"),
}


# ── Pure helpers (no service import — keeps script self-contained) ────────────

TOPIC_MAP = {
    "tri": "Algorithmes de tri",
    "boucle": "Structures itératives",
    "itérat": "Structures itératives",
    "récur": "Récursivité",
    "tableau": "Tableaux",
    "chaîne": "Manipulation de chaînes",
    "fichier": "Fichiers",
    "enregistrement": "Enregistrements",
    "arbre": "Arbres",
    "pile": "Piles",
    "file": "Files",
    "base de données": "Bases de données",
    "suite": "Suites numériques",
    "matrice": "Matrices",
    "premier": "Nombres premiers",
    "kaprekar": "Suites numériques",
    "bateau": "Algorithmique appliquée",
    "distance": "Algorithmique appliquée",
}


def _extract_topic(question_body: str, header_hint: str = "") -> str:
    combined = (question_body + " " + header_hint).lower()
    for keyword, topic in TOPIC_MAP.items():
        if keyword in combined:
            return topic
    return "Informatique générale"


def _extract_concepts(text: str) -> str:
    """Extract bold terms from answer text as key concepts."""
    bold_terms = re.findall(r"\*\*(.*?)\*\*", text)
    if bold_terms:
        return ", ".join(bold_terms[:5])
    return ""


def build_question_only_text(
    topic: str, key_concepts: str, exercise_number: int, sub_question: str, question_body: str
) -> str:
    """
    Build the embeddable text field — question context ONLY, no answer.
    This is the critical fix: answer is stored separately as metadata.
    """
    return (
        f"Thème: {topic}\n"
        f"Concepts clés: {key_concepts}\n"
        f"Question (Exercice {exercise_number} {sub_question}):\n"
        f"{question_body.strip()}"
    )


def parse_qa_markdown_fixed(content: str, year: int, session: str = "PRINCIPALE") -> list[dict]:
    """
    Parse bac_info_YYYY_qa.md (Q&A bold format) into records with the FIXED schema.

    Expected format per exercise block:
        ## Exercice N — Title (X points)
        **Contexte :** optional context paragraph
        **QN :** question text
        **AN :** answer text

    Special handling:
    - **Contexte :** blocks are prepended to the following question's text
      so that the embedding captures full context without the answer.
    - answer_text is stored as pure metadata, NOT included in `text`.
    """
    records = []

    # Split into exercise blocks
    exercise_blocks = re.split(r"(?=^## (?:Exercice|Problème))", content, flags=re.MULTILINE)

    for block in exercise_blocks:
        block = block.strip()
        if not block:
            continue
        if not (block.startswith("## Exercice") or block.startswith("## Problème")):
            continue

        # --- Parse header ---
        header_line = block.split("\n", 1)[0]

        ex_match = re.search(r"(?:Exercice|Problème)\s*(\d*)", header_line, re.IGNORECASE)
        exercise_number = int(ex_match.group(1)) if ex_match and ex_match.group(1) else 0

        pts_match = re.search(r"([\d.]+)\s*points?", header_line, re.IGNORECASE)
        max_points = float(pts_match.group(1)) if pts_match else 5.0

        # Topic hint from header title
        dash_match = re.search(r"(?:Exercice|Problème)\s*\d*\s*[—–-]\s*(.+?)(?:\(|$)", header_line)
        header_hint = dash_match.group(1).strip() if dash_match else ""

        # --- Extract optional Contexte block ---
        context_match = re.search(
            r"\*\*Contexte\s*:\*\*\s*([\s\S]*?)(?=\*\*[QA]\d+\s*:|$)",
            block,
            re.MULTILINE,
        )
        context_text = context_match.group(1).strip() if context_match else ""

        # --- Extract all Q/A pairs ---
        qa_pattern = re.compile(
            r"\*\*([QA])(\d+)\s*:\*\*\s*([\s\S]*?)(?=\*\*[QA]\d+\s*:|^#{2,}|\Z)",
            re.MULTILINE,
        )

        questions: dict[str, str] = {}
        answers: dict[str, str] = {}

        for m in qa_pattern.finditer(block):
            qtype, num, body = m.group(1), m.group(2), m.group(3).strip()
            body = re.sub(r"\n---+\s*$", "", body).strip()
            if qtype == "Q":
                questions[num] = body
            else:
                answers[num] = body

        # --- Build records ---
        for num, question_body in questions.items():
            answer_body = answers.get(num, "")

            # Enrich question with context if present
            full_question_for_embedding = (
                f"{context_text}\n\n{question_body}".strip()
                if context_text
                else question_body
            )

            topic = _extract_topic(full_question_for_embedding, header_hint)
            key_concepts = _extract_concepts(answer_body)
            sub_question = f"Q{num}"
            record_id = f"bac-{year}-{session.lower()}-ex{exercise_number}-{sub_question.lower()}"

            # ✅ FIXED: text = question context ONLY  (no answer)
            text = build_question_only_text(
                topic=topic,
                key_concepts=key_concepts,
                exercise_number=exercise_number,
                sub_question=sub_question,
                question_body=full_question_for_embedding,
            )

            records.append(
                {
                    "_id": record_id,
                    "text": text,                          # embedded field — question only
                    "answer_text": answer_body,            # metadata only — never embedded
                    "year": year,
                    "session": session,
                    "exercise_number": exercise_number,
                    "sub_question": sub_question,
                    "topic": topic,
                    "question_text": question_body,        # raw question without context prefix
                    "key_concepts": key_concepts,
                    "max_points": max_points,
                }
            )

    return records


def remigrate(years: list[int] | None = None):
    pc = Pinecone(api_key=settings.PINECONE_API_KEY)
    index = pc.Index(host=INDEX_HOST)

    targets = {y: p for y, p in FILES.items() if years is None or y in years}

    if not targets:
        print("❌ No matching years found. Valid years: 2015, 2016, 2017, 2018")
        return

    grand_total = 0

    for year, path in sorted(targets.items()):
        print(f"\n{'─'*54}")
        print(f"  BAC {year}  →  {os.path.basename(path)}")
        print(f"{'─'*54}")

        if not os.path.exists(path):
            print(f"  [SKIP] File not found: {path}")
            continue

        with open(path, "r", encoding="utf-8") as f:
            content = f.read()

        records = parse_qa_markdown_fixed(content, year)
        print(f"  Parsed   : {len(records)} records")

        if not records:
            print("  [WARN] No records parsed — check markdown format.")
            continue

        # Dry-run preview (first record)
        r0 = records[0]
        print(f"\n  Preview record[0]  _id: {r0['_id']}")
        print(f"  text (first 150 chars):\n    {r0['text'][:150].replace(chr(10), ' ')!r}")
        print(f"  answer_text (first 80 chars):\n    {r0['answer_text'][:80].replace(chr(10), ' ')!r}")
        print(f"  answer IN text? {'⚠️  YES — FIX FAILED' if r0['answer_text'][:20].strip() and r0['answer_text'][:20] in r0['text'] else '✅ NO — clean'}")

        # Upsert
        namespace = f"bac-{year}"
        upserted = 0
        errors = []

        for i in range(0, len(records), BATCH_SIZE):
            batch = records[i : i + BATCH_SIZE]
            try:
                index.upsert_records(namespace=namespace, records=batch)
                upserted += len(batch)
                print(f"  Batch {i // BATCH_SIZE + 1}: upserted {len(batch)} records ✓", flush=True)
            except Exception as e:
                errors.append(f"Batch {i // BATCH_SIZE + 1}: {e}")
                print(f"  Batch {i // BATCH_SIZE + 1}: ERROR — {e}")
            # Small delay to respect Pinecone rate limits
            time.sleep(0.3)

        grand_total += upserted
        status = "✅ success" if not errors else f"⚠️  partial ({len(errors)} batch errors)"
        print(f"\n  Upserted : {upserted}/{len(records)}  [{status}]")
        if errors:
            for err in errors:
                print(f"    Error: {err}")

    print(f"\n{'═'*54}")
    print(f"  Migration complete. Total upserted: {grand_total} records")
    print(f"{'═'*54}\n")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        requested = [int(a) for a in sys.argv[1:]]
        remigrate(requested)
    else:
        remigrate()
