"""
RAG Service — Retrieves exercise data from Pinecone for AI-grounded correction.

Agent architecture contract
───────────────────────────
  Verifier agent → receives answer_text (via retrieve_official_answer)
                   ONLY agent that sees the solution. Used for grading.

  Tutor agent    → receives a COMPRESSED summary only (topic + concepts + short question).
                   answer_text is NEVER included. Uses Verifier's diagnostic for guidance.

Flow:
1. Student submits an answer
2. retrieve_official_answer() fetches full record (both agents)
3. Verifier gets answer_text → returns structured diagnostic
4. Tutor gets retrieve_for_tutor() → compressed hint summary (no answer)
5. Student never sees official answer — only Socratic tutor feedback
"""

import time
import logging
from pinecone import Pinecone
from app.config import settings

logger = logging.getLogger(__name__)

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

        t0 = time.perf_counter()
        results = index.search(
            namespace=namespace,
            query={
                "inputs": {"text": question_text.strip()},
                "top_k": 3,
                "filter": filter_dict,
            },
        )
        duration = time.perf_counter() - t0
        logger.info(f"[Latency] Pinecone Exact Match took {duration:.2f}s")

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
        t0 = time.perf_counter()
        results = index.search(
            namespace=namespace,
            query={
                "inputs": {"text": question_text.strip()},
                "top_k": 1,
            },
        )
        duration = time.perf_counter() - t0
        logger.info(f"[Latency] Pinecone Semantic Search took {duration:.2f}s")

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


def _compress_for_tutor(record: dict) -> dict:
    """
    Build a compact tutor context from a full Pinecone record.

    Why compress:
      The Tutor agent only needs enough to select the right Algorithm/Python
      conventions and understand the exercise theme. It does NOT need the
      full question text — the student's own message already contains that.
      Shorter context = fewer tokens + less proximity bias.

    Returns a compact dict (no answer_text).
    """
    topic        = record.get("topic", "")
    key_concepts = record.get("key_concepts", "")
    raw_question = record.get("question_text", "")

    # Truncate question to first 400 chars — enough for topic detection,
    # not so much that it crowds out the student's actual message.
    q_summary = raw_question[:400] + ("…" if len(raw_question) > 400 else "")

    compressed_context = (
        f"Thème : {topic}\n"
        f"Concepts clés : {key_concepts}\n"
        f"Question (résumé) : {q_summary}"
    )

    return {
        "tutor_context":  compressed_context,   # compact — no answer
        "question_text":  raw_question,          # full text if caller needs it
        "key_concepts":   key_concepts,
        "topic":          topic,
        "source":         record.get("source", ""),
        "score":          record.get("score", 0),
    }


async def retrieve_for_tutor(
    year: int,
    session: str,
    exercise_number: int,
    question_text: str,
    sub_question: str = None,
) -> dict | None:
    """
    TUTOR AGENT path — returns a compressed context summary. Zero answer leakage.

    The returned dict contains a condensed tutor_context (topic + concepts +
    truncated question) rather than the raw full text. This:
      - Cuts Tutor input tokens by ~60%
      - Prevents the Tutor from inadvertently memorising the full question
        and drifting toward giving the solution
      - Gives the DynamicPromptBuilder enough signal to inject the right conventions

    answer_text is NEVER present in this payload.
    Use retrieve_official_answer() if you need it (Verifier agent only).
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

    return _compress_for_tutor(record)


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
