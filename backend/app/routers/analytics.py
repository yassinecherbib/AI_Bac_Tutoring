from collections import Counter
from fastapi import APIRouter, Depends
from app.database import get_db
from app.utils.auth import get_current_user

router = APIRouter()


@router.get("/concept-gaps")
async def get_concept_gaps(
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db),
):
    """
    Aggregate missing_concepts and prerequisite_topics across all of the
    authenticated student's AI corrections and return a ranked gap list.
    """
    # Fetch all submissions for this user, with their corrections
    result = (
        db.table("submissions")
        .select("id, ai_corrections(missing_concepts, prerequisite_topics)")
        .eq("user_id", current_user["id"])
        .execute()
    )

    submissions = result.data or []
    total_submissions = len(submissions)

    missing_counter: Counter = Counter()
    prerequisite_counter: Counter = Counter()
    total_corrections = 0

    for submission in submissions:
        corrections = submission.get("ai_corrections") or []
        for correction in corrections:
            total_corrections += 1
            missing = correction.get("missing_concepts") or []
            prereqs = correction.get("prerequisite_topics") or []

            for concept in missing:
                if isinstance(concept, str) and concept.strip():
                    missing_counter[concept.strip()] += 1

            for topic in prereqs:
                if isinstance(topic, str) and topic.strip():
                    prerequisite_counter[topic.strip()] += 1

    # Merge into a unified ranked list (missing weighted slightly higher for ordering)
    gaps = []

    for concept, count in missing_counter.most_common(25):
        gaps.append({
            "concept": concept,
            "count": count,
            "category": "missing",
        })

    for topic, count in prerequisite_counter.most_common(25):
        # Avoid duplicating if a concept appears in both lists — keep the higher-count one
        existing = next((g for g in gaps if g["concept"].lower() == topic.lower()), None)
        if existing:
            if count > existing["count"]:
                existing["count"] = count
                existing["category"] = "prerequisite"
        else:
            gaps.append({
                "concept": topic,
                "count": count,
                "category": "prerequisite",
            })

    # Sort combined list by count desc
    gaps.sort(key=lambda x: x["count"], reverse=True)
    # Cap at top 25
    gaps = gaps[:25]

    return {
        "total_submissions": total_submissions,
        "total_corrections": total_corrections,
        "gaps": gaps,
    }
