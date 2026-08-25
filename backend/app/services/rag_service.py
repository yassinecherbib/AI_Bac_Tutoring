"""Scoped Pinecone retrieval for verifier grounding."""

import asyncio
from collections import OrderedDict
from dataclasses import dataclass
import hashlib
import logging
import time

from pinecone import Pinecone

from app.config import settings
from app.utils.request_context import get_request_id


logger = logging.getLogger(__name__)
pc = Pinecone(api_key=settings.PINECONE_API_KEY)
INDEX_HOST = settings.PINECONE_INDEX_HOST
_index = None


@dataclass(frozen=True)
class PracticeQuestionRef:
    year: int
    session: str
    exercise_number: int
    question_text: str
    sub_question: str | None = None


def _get_index():
    global _index
    if _index is None:
        _index = pc.Index(host=INDEX_HOST)
    return _index


_RAG_CACHE: OrderedDict[tuple, tuple[dict | None, float]] = OrderedDict()
_RAG_CACHE_TTL_SECONDS = 600


def _scope_filter(ref: PracticeQuestionRef) -> dict:
    scope = {
        "year": {"$eq": ref.year},
        "session": {"$eq": ref.session.upper()},
        "exercise_number": {"$eq": ref.exercise_number},
    }
    if ref.sub_question:
        scope["sub_question"] = {"$eq": ref.sub_question}
    return scope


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
    entry = _RAG_CACHE.get(key)
    if entry is None:
        return False, None
    result, timestamp = entry
    if time.time() - timestamp > _RAG_CACHE_TTL_SECONDS:
        _RAG_CACHE.pop(key, None)
        return False, None
    _RAG_CACHE.move_to_end(key)
    return True, result


def _cache_set(key: tuple, result: dict | None) -> None:
    _RAG_CACHE[key] = (result, time.time())
    _RAG_CACHE.move_to_end(key)
    max_entries = max(1, int(getattr(settings, "RAG_CACHE_MAX_ENTRIES", 256)))
    while len(_RAG_CACHE) > max_entries:
        _RAG_CACHE.popitem(last=False)


def _result_from_hit(hit: dict, ref: PracticeQuestionRef, source: str) -> dict | None:
    fields = hit.get("fields", {}) or {}
    if fields.get("year") is not None and int(fields["year"]) != ref.year:
        return None
    if fields.get("session") is not None and str(fields["session"]).upper() != ref.session.upper():
        return None
    if fields.get("exercise_number") is not None and int(fields["exercise_number"]) != ref.exercise_number:
        return None
    if ref.sub_question and fields.get("sub_question") not in (None, ref.sub_question):
        return None

    return {
        "answer_text": fields.get("answer_text", ""),
        "tutor_context": fields.get("text", ""),
        "question_text": fields.get("question_text", ""),
        "key_concepts": fields.get("key_concepts", ""),
        "topic": fields.get("topic", ""),
        "source": source,
        "score": hit.get("_score", 0),
    }


def _search_hit(index, ref: PracticeQuestionRef, *, scoped: bool) -> dict | None:
    filter_dict = _scope_filter(ref) if scoped else None
    result = index.search(
        namespace=f"bac-{ref.year}",
        query={
            "inputs": {"text": ref.question_text.strip()},
            "top_k": 3 if scoped else 1,
            "filter": filter_dict,
        },
    )
    hits = (result or {}).get("result", {}).get("hits", [])
    if not hits:
        return None
    source = "pinecone_scoped" if scoped else "pinecone_semantic"
    return _result_from_hit(hits[0], ref, source)


def _sync_search_scoped(ref: PracticeQuestionRef) -> dict | None:
    """Search within the requested year/session/exercise scope."""
    try:
        return _search_hit(_get_index(), ref, scoped=True)
    except Exception:
        logger.exception(
            "rag_scoped_failed request_id=%s year=%s session=%s exercise_number=%s",
            get_request_id(), ref.year, ref.session, ref.exercise_number,
        )
        return None


def _sync_search_semantic(ref: PracticeQuestionRef) -> dict | None:
    """Use semantic ranking without leaving the requested exercise scope."""
    try:
        return _search_hit(_get_index(), ref, scoped=True)
    except Exception:
        logger.exception(
            "rag_semantic_failed request_id=%s year=%s session=%s exercise_number=%s",
            get_request_id(), ref.year, ref.session, ref.exercise_number,
        )
        return None


async def retrieve_official_answer(
    year: int,
    session: str,
    exercise_number: int,
    question_text: str,
    sub_question: str | None = None,
) -> dict | None:
    """Retrieve a scoped canonical record, preferring the scoped match."""
    ref = PracticeQuestionRef(
        year, session.upper(), exercise_number, question_text, sub_question
    )
    key = _cache_key(year, session, exercise_number, question_text, sub_question)
    hit, cached = _cache_get(key)
    if hit:
        source = cached.get("source", "none") if cached else "none"
        logger.info(
            "rag_cache_hit request_id=%s year=%s session=%s exercise_number=%s source=%s",
            get_request_id(), year, session, exercise_number, source,
        )
        return cached

    loop = asyncio.get_running_loop()
    started = time.perf_counter()
    scoped_future = loop.run_in_executor(None, _sync_search_scoped, ref)
    semantic_future = loop.run_in_executor(None, _sync_search_semantic, ref)
    scoped, semantic = await asyncio.gather(scoped_future, semantic_future)
    result = scoped or semantic
    strategy = "scoped" if scoped else "semantic" if semantic else "none"
    logger.info(
        "rag_complete request_id=%s strategy=%s year=%s session=%s "
        "exercise_number=%s elapsed=%.3f",
        get_request_id(), strategy, year, session, exercise_number,
        time.perf_counter() - started,
    )
    _cache_set(key, result)
    return result


def _compress_for_tutor(record: dict) -> dict:
    """Return retrieval metadata without the canonical answer."""
    raw_question = record.get("question_text", "")
    question_summary = raw_question[:400] + ("…" if len(raw_question) > 400 else "")
    return {
        "tutor_context": (
            f"Thème : {record.get('topic', '')}\n"
            f"Concepts clés : {record.get('key_concepts', '')}\n"
            f"Question (résumé) : {question_summary}"
        ),
        "question_text": raw_question,
        "key_concepts": record.get("key_concepts", ""),
        "topic": record.get("topic", ""),
        "source": record.get("source", ""),
        "score": record.get("score", 0),
    }


async def retrieve_for_tutor(
    year: int,
    session: str,
    exercise_number: int,
    question_text: str,
    sub_question: str | None = None,
) -> dict | None:
    record = await retrieve_official_answer(
        year, session, exercise_number, question_text, sub_question
    )
    return _compress_for_tutor(record) if record is not None else None


async def search_similar_exercises(
    question_text: str,
    year: int | None = None,
    top_k: int = 3,
) -> list[dict]:
    """Search related exercises for optional admin/content tooling."""
    loop = asyncio.get_running_loop()
    namespace = f"bac-{year}" if year else ""

    def search() -> list[dict]:
        try:
            index = _get_index()
            filter_dict = {"year": {"$eq": year}} if year else None
            result = index.search(
                namespace=namespace,
                query={
                    "inputs": {"text": question_text.strip()},
                    "top_k": top_k,
                    "filter": filter_dict,
                },
            )
            return [
                {
                    "id": hit.get("_id", ""),
                    "topic": hit.get("fields", {}).get("topic", ""),
                    "question_text": hit.get("fields", {}).get("question_text", "")[:200],
                    "score": hit.get("_score", 0),
                }
                for hit in (result or {}).get("result", {}).get("hits", [])
            ]
        except Exception:
            logger.exception("rag_similar_failed request_id=%s year=%s", get_request_id(), year)
            return []

    return await loop.run_in_executor(None, search)
