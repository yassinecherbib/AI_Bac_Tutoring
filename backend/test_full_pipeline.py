import asyncio
import os
import sys
import time

# Ensure backend folder is in path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.rag_service import retrieve_official_answer
from app.services.ai_service import generate_chat_response

async def run_test():
    print("--- 🚀 Starting Full Pipeline Diagnostic ---")
    t0 = time.perf_counter()
    
    # 1. Simulate the exercise lookup (RAG)
    # Most practice IDs are like: practice-2019-bac-exo1
    year = 2019
    exo_num = 1
    q_text = "Écrire un algorithme qui remplit un tableau par N entiers."
    
    print(f"[1/3] Searching Pinecone for Year {year}, Exo {exo_num}...")
    t_rag = time.perf_counter()
    record = await retrieve_official_answer(
        year=year,
        session="principale",
        exercise_number=exo_num,
        question_text=q_text
    )
    rag_duration = time.perf_counter() - t_rag
    print(f"   ✅ RAG Step took {rag_duration:.2f}s (Source: {record.get('source') if record else 'Not Found'})")
    
    if not record:
        print("❌ Exercise not found in Pinecone. Aborting.")
        return

    # 2. Simulate the AI Chain
    print("[2/3] Calling AI Chain (Verifier + Tutor)...")
    t_ai = time.perf_counter()
    reply, diagnostic = await generate_chat_response(
        question=record.get("question_text", q_text),
        student_message="Voici ma solution en Python: def remplir(T, N): for i in range(N): T[i] = int(input())",
        official_correction=record.get("answer_text", ""),
        topic=record.get("topic", "Algorithmique")
    )
    ai_duration = time.perf_counter() - t_ai
    print(f"   ✅ AI Chain took {ai_duration:.2f}s")
    
    total = time.perf_counter() - t0
    print(f"\n--- 🏁 Total Backend Latency: {total:.2f}s ---")
    print(f"Reply: {reply[:100]}...")

if __name__ == "__main__":
    asyncio.run(run_test())
