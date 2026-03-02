"""
RAG Service — Retrieves official answers from Pinecone for AI-grounded correction.

Flow:
1. Student submits an answer for an exercise
2. This service searches Pinecone for the official answer
3. Returns the answer_text to be injected into the correction prompt
4. The student NEVER sees the official answer — only the AI correction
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
    Retrieve the official answer for an exercise from Pinecone.

    Strategy:
    1. Try EXACT metadata match (year + exercise_number + optional sub_question)
    2. Fallback to SEMANTIC search on question_text
    
    Returns dict with answer_text, key_concepts, topic or None if not found.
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
                    "answer_text": fields.get("answer_text", ""),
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
                    "key_concepts": fields.get("key_concepts", ""),
                    "topic": fields.get("topic", ""),
                    "source": "pinecone_semantic",
                    "score": best.get("_score", 0),
                }
    except Exception as e:
        print(f"[RAG] Semantic search failed: {e}")

    return None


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
