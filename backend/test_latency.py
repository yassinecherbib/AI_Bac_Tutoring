import asyncio
import os
import sys

# Ensure backend folder is in path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.ai_service import generate_chat_response

async def run_test():
    print("--- 🚀 Starting Latency Diagnostic Test ---")
    question = "Dans quel cas la proposition [Vrai] serait-elle fausse selon toi ?"
    student_work = "Un exercice sur les tableaux et les boucles Pour."
    
    # Simulate a first turn (no history)
    # This will measure: Pinecone (if any) + Verifier + Tutor
    reply, diagnostic = await generate_chat_response(
        question=student_work,
        student_message="Le bouton est Vrai",
        official_correction="Vrai",
        topic="Algorithmique"
    )
    
    print(f"\n--- 🏁 Test Finished ---")
    print(f"Reply: {reply}")
    print(f"Diagnostic present: {diagnostic is not None}")

if __name__ == "__main__":
    asyncio.run(run_test())
