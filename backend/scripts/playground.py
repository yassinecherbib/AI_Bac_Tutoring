import sys
import os
import asyncio
import json
from pathlib import Path

# Add the project root to sys.path to allow importing from 'app'
sys.path.append(str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

from app.services.ai_service import generate_correction, generate_chat_response
from app.prompts.prompt_builder import get_prompt_text

async def main():
    print("🎓 TuniBAC AI — Prompt Playground")
    print("--------------------------------")
    
    # Default mock data
    exercise = {
        "question_text": "Écrire une fonction récursive qui calcule la factorielle d'un entier n.",
        "topic": "Algorithmique / Récursivité",
        "max_points": 3
    }
    
    official_correction = {
        "content": "def fact(n):\n    if n == 0:\n        return 1\n    else:\n        return n * fact(n-1)",
        "key_concepts": ["récursivité", "condition d'arrêt", "cas de base"]
    }
    
    print("\n📝 Current prompt files found:")
    prompt_dir = Path("app/prompts")
    for f in prompt_dir.glob("*.txt"):
        print(f" - {f.name} ({f.stat().st_size} bytes)")

    mode = input("\nChoose mode (1: Correction, 2: Chat) [1]: ") or "1"
    
    if mode == "1":
        student_answer = input("\nEnter student answer to test: ")
        if not student_answer:
            student_answer = "def fact(n): return n * fact(n-1)" # Common mistake: no base case
            print(f"Using default mistake: {student_answer}")
            
        print("\n🚀 Generating correction via Cerebras...")
        try:
            result = await generate_correction(exercise, official_correction, student_answer)
            print("\n✅ AI RESPONSE:")
            print(json.dumps(result, indent=2, ensure_ascii=False))
        except Exception as e:
            print(f"❌ Error: {e}")
            
    else:
        # Mock correction context for chat
        mock_correction = {
            "step_why_wrong": "Il manque la condition d'arrêt dans votre fonction.",
            "missing_concepts": ["condition d'arrêt"]
        }
        new_message = input("\nEnter follow-up question: ")
        if not new_message:
            new_message = "Pourquoi ma fonction ne s'arrête pas ?"
            print(f"Using default question: {new_message}")
            
        print("\n🚀 Generating chat response...")
        try:
            result = await generate_chat_response(mock_correction, exercise, [], new_message)
            print(f"\n✅ AI RESPONSE: {result}")
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
