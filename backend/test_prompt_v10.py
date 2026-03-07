import os
import sys

# Add the project root to sys.path to allow imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.prompts.prompt_builder import get_amir_correction_system_prompt

def test_prompt_loading():
    question = "Test Question"
    student_answer = "Test Answer"
    
    # Load the prompt
    full_prompt = get_amir_correction_system_prompt(question, student_answer)
    
    # Check for v10 content markers
    markers = [
        "Amir — Identity & Behavior Contract",
        "The tutor operates in a strict conversational loop",
        "1. QUESTION",
        "2. CONFIRMATION",
        "3. MICRO_HINT",
        "Absolute Prohibitions",
        "Internal Reasoning — Mandatory"
    ]
    
    print("--- AMIR SYSTEM PROMPT VERIFICATION ---")
    all_present = True
    for marker in markers:
        if marker in full_prompt:
            print(f"[OK] Found marker: '{marker}'")
        else:
            print(f"[FAIL] Missing marker: '{marker}'")
            all_present = False
            
    if all_present:
        print("\nSUCCESS: All v10 system prompt markers found in the loaded prompt!")
    else:
        print("\nFAILURE: Some v10 system prompt markers are missing!")
        
    print("\n--- FIRST 500 CHARS OF LOADED PROMPT ---")
    print(full_prompt[:500])

if __name__ == "__main__":
    test_prompt_loading()
