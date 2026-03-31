"""
RAG Service — Retrieves exercise data from Pinecone for AI-grounded correction.

Agent architecture contract
───────────────────────────
  Tutor agent   → receives fields["text"] or fields["question_text"] ONLY
                   Never receives answer_text. Stays Socratic.
  Verifier agent → receives fields["answer_text"] injected separately
                   via `retrieve_official_answer` which returns answer_text.

Flow:
1. Student submits an answer for an exercise
2. This service searches Pinecone for the matching record
3. Tutor agent receives only tutor_context (question text, theme, concepts)
4. Verifier agent receives answer_text for grading
5. The student NEVER sees the official answer — only the AI feedback
"""

from pinecone import Pinecone
from app.config import settings

# Initialize Pinecone client
pc = Pinecone(api_key=settings.PINECONE_API_KEY)

INDEX_NAME = "tunibac-exercises"
INDEX_HOST = settings.PINECONE_INDEX_HOST


async def retrieve_official_answer(
    year: int,
    session: str,
    exercise_number: int,
    question_text: str,
    sub_question: str = None,
) -> dict | None:
    """
    Retrieve the full record for an exercise from Pinecone.

    VERIFIER AGENT path — returns answer_text for grading.
    Also returns tutor_context so callers can split by agent role.

    Strategy:
    1. Try EXACT metadata match (year + exercise_number + optional sub_question)
    2. Fallback to SEMANTIC search on question_text

    Returns:
        {
          "answer_text": str,       # Verifier agent only
          "tutor_context": str,     # Tutor agent safe: theme + question (no answer)
          "question_text": str,     # Raw question
          "key_concepts": str,
          "topic": str,
          "source": str,
          "score": float,
        }
        or None if not found.
    """
    index = pc.Index(host=INDEX_HOST)
    namespace = f"bac-{year}"

    # --- Strategy 1: Exact metadata filter ---
    try:
        filter_dict = {
            "year": {"$eq": year},
            "exercise_number": {"$eq": exercise_number},
        }
        if sub_question:
            filter_dict["sub_question"] = {"$eq": sub_question}

        results = index.search(
            namespace=namespace,
            query={
                "inputs": {"text": question_text.strip()},
                "top_k": 3,
                "filter": filter_dict,
            },
        )

        if results and results.get("result", {}).get("hits"):
            hits = results["result"]["hits"]
            if hits:
                best = hits[0]
                fields = best.get("fields", {})
                return {
                    # ✔ Verifier agent: receives this
                    "answer_text": fields.get("answer_text", ""),
                    # ✔ Tutor agent: receives only this (question context, no answer)
                    "tutor_context": fields.get("text", ""),
                    "question_text": fields.get("question_text", ""),
                    "key_concepts": fields.get("key_concepts", ""),
                    "topic": fields.get("topic", ""),
                    "source": "pinecone_exact",
                    "score": best.get("_score", 0),
                }
    except Exception as e:
        print(f"[RAG] Exact match failed: {e}")

    # --- Strategy 2: Semantic search fallback (no filter, broader namespace) ---
    try:
        results = index.search(
            namespace=namespace,
            query={
                "inputs": {"text": question_text.strip()},
                "top_k": 1,
            },
        )

        if results and results.get("result", {}).get("hits"):
            hits = results["result"]["hits"]
            if hits:
                best = hits[0]
                fields = best.get("fields", {})
                return {
                    "answer_text": fields.get("answer_text", ""),
                    "tutor_context": fields.get("text", ""),
                    "question_text": fields.get("question_text", ""),
                    "key_concepts": fields.get("key_concepts", ""),
                    "topic": fields.get("topic", ""),
                    "source": "pinecone_semantic",
                    "score": best.get("_score", 0),
                }
    except Exception as e:
        print(f"[RAG] Semantic search failed: {e}")

    return None


async def retrieve_for_tutor(
    year: int,
    session: str,
    exercise_number: int,
    question_text: str,
    sub_question: str = None,
) -> dict | None:
    """
    TUTOR AGENT path — returns question context ONLY. Zero answer leakage.

    Returns:
        {
          "tutor_context": str,    # Thème + concepts clés + question text
          "question_text": str,    # Raw question (no answer)
          "key_concepts": str,
          "topic": str,
          "source": str,
          "score": float,
        }
        or None if not found.

    NOTE: answer_text is deliberately excluded from this payload.
    If you need the answer, use retrieve_official_answer() and extract
    only the 'answer_text' key — never pass the full dict to the Tutor.
    """
    record = await retrieve_official_answer(
        year=year,
        session=session,
        exercise_number=exercise_number,
        question_text=question_text,
        sub_question=sub_question,
    )
    if record is None:
        return None

    # Explicitly strip answer_text — Tutor agent must never see it
    return {
        "tutor_context": record["tutor_context"],
        "question_text": record["question_text"],
        "key_concepts": record["key_concepts"],
        "topic": record["topic"],
        "source": record["source"],
        "score": record["score"],
    }


async def search_similar_exercises(
    question_text: str,
    year: int = None,
    top_k: int = 3,
) -> list[dict]:
    """
    Search for similar exercises across all years.
    Useful for finding related problems for additional context.
    """
    index = pc.Index(host=INDEX_HOST)
    
    # Search across all namespaces if no year specified
    namespace = f"bac-{year}" if year else ""

    try:
        filter_dict = {}
        if year:
            filter_dict["year"] = {"$eq": year}

        results = index.search(
            namespace=namespace,
            query={
                "inputs": {"text": question_text.strip()},
                "top_k": top_k,
                "filter": filter_dict if filter_dict else None,
            },
        )

        exercises = []
        if results and results.get("result", {}).get("hits"):
            for hit in results["result"]["hits"]:
                fields = hit.get("fields", {})
                exercises.append({
                    "id": hit.get("_id", ""),
                    "topic": fields.get("topic", ""),
                    "question_text": fields.get("question_text", "")[:200],
                    "score": hit.get("_score", 0),
                })
        return exercises
    except Exception as e:
        print(f"[RAG] Similar search failed: {e}")
        return []
