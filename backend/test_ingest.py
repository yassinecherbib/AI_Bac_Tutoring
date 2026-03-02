import asyncio
import os
import sys

# Add the backend dir to path so imports work
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.data_ingestion import ingest_markdown_to_pinecone

async def run():
    print("Reading markdown...")
    with open("../# Informatique – Bac 2019.md", "r", encoding="utf-8") as f:
        content = f.read()
    
    print(f"Read {len(content)} bytes. Ingesting...")
    res = await ingest_markdown_to_pinecone(content, year=2019)
    print(f"Result: {res}")

if __name__ == "__main__":
    asyncio.run(run())
