import os
import sys
from pathlib import Path

# Add the project root to sys.path to allow importing from 'app'
sys.path.append(str(Path(__file__).parent.parent))

from app.prompts.prompt_builder import get_amir_correction_system_prompt, get_chat_prompt

def test_variable_replacement():
    test_question = "CONSTRUCT A PYRAMID"
    test_answer = "print('pyramid')"
    
    print("--- TESTING CHAT PROMPT ---")
    chat_prompt = get_chat_prompt(test_question, test_answer)
    
    has_question = test_question in chat_prompt
    has_answer = test_answer in chat_prompt
    has_placeholders = "{{QUESTION}}" in chat_prompt or "{{STUDENT_ANSWER}}" in chat_prompt
    
    print(f"Question replaced: {has_question}")
    print(f"Answer replaced: {has_answer}")
    print(f"Placeholders gone: {not has_placeholders}")
    
    if has_question and has_answer and not has_placeholders:
        print("SUCCESS: Chat variables working.")
    else:
        print("FAILURE: Chat variables not working correctly.")
        
    print("\n--- TESTING CORRECTION SYSTEM PROMPT ---")
    corr_prompt = get_amir_correction_system_prompt(test_question, test_answer)
    
    has_question_corr = test_question in corr_prompt
    has_answer_corr = test_answer in corr_prompt
    has_placeholders_corr = "{{QUESTION}}" in corr_prompt or "{{STUDENT_ANSWER}}" in corr_prompt
    has_json = "VALID JSON ONLY" in corr_prompt
    
    print(f"Question replaced: {has_question_corr}")
    print(f"Answer replaced: {has_answer_corr}")
    print(f"Placeholders gone: {not has_placeholders_corr}")
    print(f"JSON rules present: {has_json}")
    
    if has_question_corr and has_answer_corr and not has_placeholders_corr and has_json:
        print("SUCCESS: Correction variables working.")
    else:
        print("FAILURE: Correction variables not working correctly.")

if __name__ == "__main__":
    test_variable_replacement()
