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

Performance notes
─────────────────
- Exact + semantic Pinecone searches run IN PARALLEL (asyncio.gather).
  Exact match is preferred if both return results.
- Results are cached in-memory for 10 minutes per (year, session, exercise_number).
  This eliminates all Pinecone round-trips for repeated submissions on the same exercise.
"""

import asyncio
import hashlib
import logging
import time
from pinecone import Pinecone
from app.config import settings
from app.utils.request_context import get_request_id


logger = logging.getLogger(__name__)

# Initialize Pinecone client
pc = Pinecone(api_key=settings.PINECONE_API_KEY)

INDEX_NAME = "tunibac-exercises"
INDEX_HOST = settings.PINECONE_INDEX_HOST

# Cache the index object (avoid re-instantiating per request)
_index = None

def _get_index():
    global _index
    if _index is None:
        _index = pc.Index(host=INDEX_HOST)
    return _index


# ── In-memory RAG result cache ─────────────────────────────────────────────────
# Key: (year, session, exercise_number, sub-question, question digest)
# Value: (result_dict | None, timestamp_float)
# TTL: 10 minutes — official answers don't change across a session
_RAG_CACHE: dict = {}
_RAG_CACHE_TTL_SECONDS = 600  # 10 minutes


def _cache_key(
    year: int,
    session: str,
    exercise_number: int,
    question_text: str,
    sub_question: str | None,
) -> tuple:
    digest = hashlib.sha256(question_text.strip().encode("utf-8")).hexdigest()[:16]
    return (
        year,
        session.upper(),
        exercise_number,
        sub_question or "",
        digest,
    )


def _cache_get(key: tuple) -> tuple[bool, dict | None]:
    """Returns (hit, result). hit=True means cache is fresh."""
    entry = _RAG_CACHE.get(key)
    if entry is None:
        return False, None
    result, ts = entry
    if time.time() - ts > _RAG_CACHE_TTL_SECONDS:
        del _RAG_CACHE[key]
        return False, None
    return True, result


def _cache_set(key: tuple, result: dict | None) -> None:
    _RAG_CACHE[key] = (result, time.time())


# ── Synchronous Pinecone workers (called via run_in_executor) ──────────────────

def _sync_search_exact(year: int, exercise_number: int, question_text: str, sub_question: str = None) -> dict | None:
    """Synchronous Pinecone exact-match search. Must be called via run_in_executor."""
    index = _get_index()
    namespace = f"bac-{year}"
    filter_dict = {
        "year": {"$eq": year},
        "exercise_number": {"$eq": exercise_number},
    }
    if sub_question:
        filter_dict["sub_question"] = {"$eq": sub_question}
    try:
        results = index.search(
            namespace=namespace,
            query={"inputs": {"text": question_text.strip()}, "top_k": 3, "filter": filter_dict},
        )
        if results and results.get("result", {}).get("hits"):
            best = results["result"]["hits"][0]
            fields = best.get("fields", {})
            return {
                "answer_text": fields.get("answer_text", ""),
                "tutor_context": fields.get("text", ""),
                "question_text": fields.get("question_text", ""),
                "key_concepts": fields.get("key_concepts", ""),
                "topic": fields.get("topic", ""),
                "source": "pinecone_exact",
                "score": best.get("_score", 0),
            }
    except Exception as e:
        logger.exception(
            "rag_exact_failed request_id=%s year=%s exercise_number=%s",
            get_request_id(), year, exercise_number,
        )
    return None


def _sync_search_semantic(year: int, question_text: str) -> dict | None:
    """Synchronous Pinecone semantic search. Must be called via run_in_executor."""
    index = _get_index()
    namespace = f"bac-{year}"
    try:
        results = index.search(
            namespace=namespace,
            query={"inputs": {"text": question_text.strip()}, "top_k": 1},
        )
        if results and results.get("result", {}).get("hits"):
            best = results["result"]["hits"][0]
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
        logger.exception(
            "rag_semantic_failed request_id=%s year=%s",
            get_request_id(), year,
        )
    return None


async def retrieve_official_answer(
    year: int,
    session: str,
    exercise_number: int,
    question_text: str,
    sub_question: str = None,
) -> dict | None:
    """
    Retrieve the full record for an exercise from Pinecone.

    Performance optimisations:
      1. In-memory cache hit → skip all network calls entirely.
      2. Exact + semantic searches run IN PARALLEL via asyncio.gather.
         Exact match is preferred when both return results.
      3. Thread executor ensures Pinecone's sync SDK never blocks the event loop.
    """
    key = _cache_key(
        year, session, exercise_number, question_text, sub_question
    )

    # ── Cache check ───────────────────────────────────────────────────────────
    hit, cached = _cache_get(key)
    if hit:
        src = cached.get("source", "?") if cached else "None"
        logger.info(
            "rag_cache_hit request_id=%s year=%s session=%s "
            "exercise_number=%s source=%s",
            get_request_id(), year, session, exercise_number, src,
        )
        return cached

    loop = asyncio.get_running_loop()
    t0 = time.perf_counter()

    # ── Parallel Pinecone searches ────────────────────────────────────────────
    # Both run simultaneously; we take exact if available, semantic as fallback.
    exact_fut = loop.run_in_executor(
        None, _sync_search_exact, year, exercise_number, question_text, sub_question
    )
    semantic_fut = loop.run_in_executor(
        None, _sync_search_semantic, year, question_text
    )

    exact_result, semantic_result = await asyncio.gather(exact_fut, semantic_fut)

    dt = time.perf_counter() - t0

    # Prefer exact match; fall back to semantic
    if exact_result:
        logger.info(
            "rag_complete request_id=%s strategy=exact year=%s "
            "exercise_number=%s elapsed=%.3f",
            get_request_id(), year, exercise_number, dt,
        )
        result = exact_result
    elif semantic_result:
        logger.info(
            "rag_complete request_id=%s strategy=semantic year=%s "
            "exercise_number=%s elapsed=%.3f",
            get_request_id(), year, exercise_number, dt,
        )
        result = semantic_result
    else:
        logger.warning(
            "rag_complete request_id=%s strategy=none year=%s "
            "exercise_number=%s elapsed=%.3f",
            get_request_id(), year, exercise_number, dt,
        )
        result = None

    # ── Cache the result ──────────────────────────────────────────────────────
    _cache_set(key, result)
    return result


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
    loop = asyncio.get_running_loop()
    index = _get_index()
    namespace = f"bac-{year}" if year else ""

    def _sync_similar():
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
        except Exception:
            logger.exception(
                "rag_similar_failed request_id=%s year=%s",
                get_request_id(), year,
            )
            return []

    return await loop.run_in_executor(None, _sync_similar)
