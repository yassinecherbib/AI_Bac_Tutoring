"""
Bulk ingest script for BAC 2015–2019 markdown files.

Usage (from the backend/ directory):
    python scripts/ingest_all.py           # ingest all years
    python scripts/ingest_all.py 2017      # ingest a specific year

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

BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

FILES = {
    2015: os.path.join(BACKEND_DIR, "data", "bac_info_2015_rag.md"),
    2016: os.path.join(BACKEND_DIR, "data", "bac_info_2016_rag.md"),
    2017: os.path.join(BACKEND_DIR, "data", "bac_info_2017_rag.md"),
    2018: os.path.join(BACKEND_DIR, "data", "bac_info_2018_rag.md"),
    2019: os.path.join(BACKEND_DIR, "data", "bac_info_2019_rag.md"),
}


async def ingest_all(years: list[int] | None = None):
    targets = {y: p for y, p in FILES.items() if years is None or y in years}

    for year, path in sorted(targets.items()):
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
    # Optional: pass specific years as arguments, e.g. python ingest_all.py 2015 2017
    if len(sys.argv) > 1:
        requested = [int(a) for a in sys.argv[1:]]
        asyncio.run(ingest_all(requested))
    else:
        asyncio.run(ingest_all())
