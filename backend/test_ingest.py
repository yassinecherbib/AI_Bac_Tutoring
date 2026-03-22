import asyncio
import os
import sys

# Add the backend dir to path so imports work
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.data_ingestion import ingest_markdown_to_pinecone

BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))


async def run():
    # Usage: python test_ingest.py           → BAC 2019 (legacy path at repo root)
    #         python test_ingest.py 2018     → BAC 2018 from backend/data/bac_info_2018_rag.md
    year = int(sys.argv[1]) if len(sys.argv) > 1 else 2019
    if year == 2018:
        path = os.path.join(BACKEND_DIR, "data", "bac_info_2018_rag.md")
    else:
        path = os.path.join(BACKEND_DIR, "..", "# Informatique – Bac 2019.md")

    print(f"Reading markdown ({path})...")
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    print(f"Read {len(content)} bytes. Ingesting year={year}...")
    res = await ingest_markdown_to_pinecone(content, year=year)
    print(f"Result: {res}")


if __name__ == "__main__":
    asyncio.run(run())
