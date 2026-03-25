"""
Bulk ingest script for BAC 2015–2018 markdown files.

Usage (from the backend/ directory):
    python scripts/ingest_2015_2018.py

Each file uses the Q&A bold format:
  ## Exercice N — Title (X points)
  **QN :** question text
  **AN :** answer text

Records are upserted into Pinecone under namespace bac-<year>.
"""

import asyncio
import os
import sys

# Allow imports from backend/app
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.data_ingestion import ingest_qa_markdown_to_pinecone

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

FILES = {
    2015: os.path.join(REPO_ROOT, "bac_info_2015_qa.md"),
    2016: os.path.join(REPO_ROOT, "bac_info_2016_qa.md"),
    2017: os.path.join(REPO_ROOT, "bac_info_2017_qa.md"),
    2018: os.path.join(REPO_ROOT, "bac_info_2018_qa.md"),
}


async def ingest_all():
    for year, path in FILES.items():
        if not os.path.exists(path):
            print(f"  [SKIP] {year}: file not found at {path}")
            continue

        with open(path, "r", encoding="utf-8") as f:
            content = f.read()

        print(f"\n── BAC {year} ──────────────────────────────")
        print(f"  File : {os.path.basename(path)}")
        print(f"  Size : {len(content):,} bytes")

        result = await ingest_qa_markdown_to_pinecone(content, year=year)

        print(f"  Status    : {result['status']}")
        print(f"  Parsed    : {result['records_parsed']} records")
        print(f"  Upserted  : {result['records_upserted']} records")
        print(f"  Namespace : {result['namespace']}")

        if result.get("errors"):
            print(f"  Errors    :")
            for err in result["errors"]:
                print(f"    - {err}")

    print("\n✅ Ingestion complete.")


if __name__ == "__main__":
    asyncio.run(ingest_all())
