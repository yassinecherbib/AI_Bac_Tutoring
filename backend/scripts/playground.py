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
    print("🎓 TuniBAC AI — State Machine Tester")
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
    
    mode = input("\nChoose mode (1: Correction, 2: Chat Loop) [1]: ") or "1"
    
    if mode == "1":
        student_answer = input("\nEnter student answer to test: ")
        if not student_answer:
            student_answer = "def fact(n): return n * fact(n-1)"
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
            "missing_concepts": ["condition d'arrêt"],
            "submissions": {"answer_text": "def fact(n): return n * fact(n-1)"}
        }
        
        history = []
        print("\n--- CHAT LOOP (type 'exit' to stop) ---")
        
        while True:
            new_message = input("\nStudent: ")
            if new_message.lower() in ["exit", "quit"]:
                break
                
            print("\n🚀 Aziz is thinking...")
            try:
                ai_response = await generate_chat_response(
                    correction=mock_correction,
                    exercise=exercise,
                    chat_history=history,
                    new_message=new_message
                )
                
                if ai_response:
                    print(f"\nAziz: {ai_response}")
                    print(f"(Response length: {len(ai_response.split())} words)")
                else:
                    print("\n❌ Error: AI returned no content.")
                
                # Update history
                history.append({"role": "USER", "content": new_message})
                history.append({"role": "ASSISTANT", "content": ai_response})
                
            except Exception as e:
                print(f"❌ Error during generation: {e}")
                import traceback
                traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
