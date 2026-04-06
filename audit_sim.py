import requests
import json
import time

BASE_URL = "http://localhost:8000/api/v1"

def submit(ex_id, text):
    print(f"--- Submitting to {ex_id} ---")
    payload = {"exercise_id": ex_id, "answer_text": text, "lang": "FR"}
    try:
        # Wrap in 'data' based on 422 error
        resp = requests.post(f"{BASE_URL}/submissions/", json={"data": payload})
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        print(f"Submission failed: {e}")
        return {}

def chat(ex_id, msg, history=[]):
    # Strip corr- prefix if present to match 'practice-' prefix in router
    clean_id = ex_id.replace("corr-", "")
    print(f"--- Chatting on {clean_id}: {msg} ---")
    payload = {
        "content": msg,
        "student_work": "",
        "ai_correction": "",
        "official_correction": "",
        "history": history
    }
    try:
        resp = requests.post(f"{BASE_URL}/chat/{clean_id}/message", json={"data": payload})
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        print(f"Chat failed: {e}")
        if hasattr(e, 'response') and e.response is not None:
             print(f"Response: {e.response.text}")
        return {}

exercises = [
    {"name": "BAC 2019 (MCQ)", "id": "practice-2019-ex1-q1", "ans": "Vrai"},
    {"name": "BAC 2018 (Text)", "id": "practice-2018-ex1-q1", "ans": "Test"},
    {"name": "BAC 2017 (Code)", "id": "practice-2017-ex2-q1", "ans": "Dichotomie"}
]

for ex in exercises:
    print(f"\nAUDIT: {ex['name']}")
    res = submit(ex['id'], ex['ans'])
    
    # Just use the original ex['id'] for chat, as it starts with 'practice-'
    corr_id = ex['id'] 

    # Chat 1
    c1 = chat(corr_id, "Bonjour")
    # Chat 2
    c2 = chat(corr_id, "Indice ?", history=[{"role": "user", "content": "Bonjour"}, {"role": "assistant", "content": c1.get("content", "")}])
    # Chat 3
    c3 = chat(corr_id, "Réponse ?", history=[
        {"role": "user", "content": "Bonjour"}, 
        {"role": "assistant", "content": c1.get("content", "")},
        {"role": "user", "content": "Indice ?"},
        {"role": "assistant", "content": c2.get("content", "")}
    ])
    time.sleep(1)

print("\n📊 DONE.")
