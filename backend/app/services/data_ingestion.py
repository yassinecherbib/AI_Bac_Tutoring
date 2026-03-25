"""
Data Ingestion Service — Parses BAC markdown files and upserts to Pinecone.

Markdown format expected:
  ### 🔵 QUESTION — Exercice X — QY
  ... question content ...
  ### ✅ ANSWER — Exercice X — QY
  ... answer content ...
"""

import re
from pinecone import Pinecone
from app.config import settings

pc = Pinecone(api_key=settings.PINECONE_API_KEY)

INDEX_NAME = "tunibac-exercises"
INDEX_HOST = settings.PINECONE_INDEX_HOST


def parse_bac_markdown(content: str, year: int, session: str = "PRINCIPALE") -> list[dict]:
    """
    Parse a BAC markdown file into structured exercise records.
    
    Returns a list of dicts ready for Pinecone upsert.
    """
    records = []

    # Split into sections by ### headers
    sections = re.split(r'(?=###\s)', content)

    # Pair QUESTION sections with ANSWER sections
    questions = {}
    answers = {}

    for section in sections:
        section = section.strip()
        if not section:
            continue

        # Match QUESTION headers
        q_match = re.match(
            r'###\s*🔵\s*QUESTION\s*[—–-]\s*(.*)', section, re.IGNORECASE
        )
        if q_match:
            key = q_match.group(1).strip()
            # Extract content after the header line
            lines = section.split('\n', 1)
            body = lines[1].strip() if len(lines) > 1 else ""
            questions[key] = body
            continue

        # Match ANSWER headers
        a_match = re.match(
            r'###\s*✅\s*ANSWER\s*[—–-]\s*(.*)', section, re.IGNORECASE
        )
        if a_match:
            key = a_match.group(1).strip()
            lines = section.split('\n', 1)
            body = lines[1].strip() if len(lines) > 1 else ""
            answers[key] = body
            continue

    # Match questions with answers by key
    for key, question_body in questions.items():
        answer_body = answers.get(key, "")
        if not answer_body:
            # Try fuzzy matching
            for akey, abody in answers.items():
                if key.split('—')[0].strip() in akey or akey.split('—')[0].strip() in key:
                    answer_body = abody
                    break

        # Parse exercise number and sub-question from the key
        ex_match = re.search(r'Exercice\s*(\d+)', key, re.IGNORECASE)
        exercise_number = int(ex_match.group(1)) if ex_match else 0

        # Sub-question identifier
        sub_match = re.search(r'(Q\d+\w*|full)', key, re.IGNORECASE)
        sub_question = sub_match.group(1) if sub_match else "full"

        # Determine topic from content
        topic = _extract_topic(question_body, key)

        # Build the record
        record_id = f"bac-{year}-{session.lower()}-ex{exercise_number}-{sub_question.lower()}"
        
        # The text field is what gets embedded — combine context, question, and answer cleanly
        # Following @rag-engineer and @embedding-strategies: Avoid arbitrary truncation,
        # preserve semantic meaning, and inject rich metadata into the embeddable string.
        # Pinecone's serverless inference will handle passage prefixing automatically.
        text = (
            f"Thème: {topic}\n"
            f"Concepts clés: {_extract_concepts(answer_body)}\n"
            f"Question (Exercice {exercise_number} {sub_question}):\n{question_body.strip()}\n\n"
            f"Réponse Officielle:\n{answer_body.strip()}"
        )

        records.append({
            "_id": record_id,
            "text": text,
            "year": year,
            "session": session,
            "exercise_number": exercise_number,
            "sub_question": sub_question,
            "topic": topic,
            "question_text": question_body,
            "answer_text": answer_body,
            "key_concepts": _extract_concepts(answer_body),
            "max_points": _extract_points(key, question_body),
        })

    return records


def parse_qa_markdown(content: str, year: int, session: str = "PRINCIPALE") -> list[dict]:
    """
    Parse the Q&A bold format used in bac_info_YYYY_qa.md files.

    Expected structure:
      ## Exercice N — Title (X points)
      **QN :** question text
      **AN :** answer text
    """
    records = []

    # Split into exercice blocks
    exercise_blocks = re.split(r'(?=^## Exercice)', content, flags=re.MULTILINE)

    for block in exercise_blocks:
        block = block.strip()
        if not block or not block.startswith("## Exercice"):
            continue

        # Extract exercise header line
        header_line = block.split('\n', 1)[0]
        ex_match = re.search(r'Exercice\s*(\d+)', header_line, re.IGNORECASE)
        exercise_number = int(ex_match.group(1)) if ex_match else 0

        # Extract points from header
        pts_match = re.search(r'([\d.]+)\s*points?', header_line, re.IGNORECASE)
        max_points = float(pts_match.group(1)) if pts_match else 5.0

        # Try extracting topic from header title
        topic_from_header = ""
        dash_match = re.search(r'Exercice\s*\d+\s*[—–-]\s*(.+?)(?:\(|$)', header_line)
        if dash_match:
            topic_from_header = dash_match.group(1).strip()

        # Find all Q/A pairs in this block
        # Pattern: **Q<n> :**, then content until the next **Q or **A or end
        qa_pattern = re.compile(
            r'\*\*([QA])(\d+)\s*:\*\*\s*([\s\S]*?)(?=\*\*[QA]\d+\s*:|^\#{2,}|\Z)',
            re.MULTILINE
        )

        questions = {}
        answers = {}

        for m in qa_pattern.finditer(block):
            qtype, num, body = m.group(1), m.group(2), m.group(3).strip()
            # Strip trailing separator lines
            body = re.sub(r'\n---+\s*$', '', body).strip()
            if qtype == 'Q':
                questions[num] = body
            else:
                answers[num] = body

        for num, question_body in questions.items():
            answer_body = answers.get(num, "")
            topic = _extract_topic(question_body, topic_from_header) if not topic_from_header else _extract_topic(question_body, topic_from_header)
            if topic_from_header:
                # Prefer header-derived topic but fall back to content-based
                header_topic = _extract_topic(topic_from_header, "")
                topic = header_topic if header_topic != "Informatique générale" else _extract_topic(question_body, "")

            sub_question = f"Q{num}"
            record_id = f"bac-{year}-{session.lower()}-ex{exercise_number}-{sub_question.lower()}"

            text = (
                f"Thème: {topic}\n"
                f"Concepts clés: {_extract_concepts(answer_body)}\n"
                f"Question (Exercice {exercise_number} {sub_question}):\n{question_body.strip()}\n\n"
                f"Réponse Officielle:\n{answer_body.strip()}"
            )

            records.append({
                "_id": record_id,
                "text": text,
                "year": year,
                "session": session,
                "exercise_number": exercise_number,
                "sub_question": sub_question,
                "topic": topic,
                "question_text": question_body,
                "answer_text": answer_body,
                "key_concepts": _extract_concepts(answer_body),
                "max_points": max_points,
            })

    return records


async def ingest_qa_markdown_to_pinecone(
    content: str, year: int, session: str = "PRINCIPALE"
) -> dict:
    """
    Parse a Q&A-format markdown file and upsert all records to Pinecone.
    Used for bac_info_YYYY_qa.md files (2015-2018 format).
    """
    records = parse_qa_markdown(content, year, session)

    if not records:
        return {"status": "error", "message": "No records parsed from QA markdown"}

    index = pc.Index(host=INDEX_HOST)
    namespace = f"bac-{year}"

    batch_size = 10
    total_upserted = 0
    errors = []

    for i in range(0, len(records), batch_size):
        batch = records[i : i + batch_size]
        try:
            index.upsert_records(namespace=namespace, records=batch)
            total_upserted += len(batch)
        except Exception as e:
            errors.append(f"Batch {i//batch_size + 1}: {str(e)}")

    return {
        "status": "success" if not errors else "partial",
        "records_parsed": len(records),
        "records_upserted": total_upserted,
        "namespace": namespace,
        "index": INDEX_NAME,
        "errors": errors,
    }


def _extract_topic(question_body: str, key: str) -> str:
    """Try to extract a topic from the question content."""
    # Common BAC CS topics
    topics = {
        "tri": "Algorithmes de tri",
        "boucle": "Structures itératives",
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
    }
    combined = (question_body + " " + key).lower()
    for keyword, topic in topics.items():
        if keyword in combined:
            return topic
    return "Informatique générale"


def _extract_concepts(answer_body: str) -> str:
    """Extract key concepts from the answer."""
    # Look for bold terms or specific patterns
    bold_terms = re.findall(r'\*\*(.*?)\*\*', answer_body)
    if bold_terms:
        return ", ".join(bold_terms[:5])
    return ""


def _extract_points(key: str, body: str) -> int:
    """Try to extract max points from the section."""
    pts_match = re.search(r'(\d+)\s*points?', key + " " + body, re.IGNORECASE)
    if pts_match:
        return int(pts_match.group(1))
    return 5  # Default


async def ingest_markdown_to_pinecone(
    content: str, year: int, session: str = "PRINCIPALE"
) -> dict:
    """
    Parse a markdown file and upsert all records to Pinecone.
    Returns summary of ingested records.
    """
    records = parse_bac_markdown(content, year, session)
    
    if not records:
        return {"status": "error", "message": "No records parsed from markdown"}

    index = pc.Index(host=INDEX_HOST)
    namespace = f"bac-{year}"

    # Upsert in batches of 10
    batch_size = 10
    total_upserted = 0
    
    for i in range(0, len(records), batch_size):
        batch = records[i : i + batch_size]
        index.upsert_records(namespace=namespace, records=batch)
        total_upserted += len(batch)

    return {
        "status": "success",
        "records_parsed": len(records),
        "records_upserted": total_upserted,
        "namespace": namespace,
        "index": INDEX_NAME,
    }
