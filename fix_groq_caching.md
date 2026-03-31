# Task: Implement Groq Prompt Caching for EdTech Tutor

## Context
Our system prompt is ~120 lines and is being re-processed on every exercise open, causing token bloat. We are using Groq with Llama 4. Groq supports **Automatic Prompt Caching** via exact prefix matching.

## Objective
Refactor the LLM service/module to ensure the `system` prompt remains a static "Anchor" that never changes between sessions or exercises.

## Critical Requirements
1. **Static Prefix:** The `system` message MUST be the first element in the messages array. 
2. **No Dynamic Injection at Top:** Do NOT prepend usernames, timestamps, or exercise IDs to the system prompt.
3. **Move Variables to User Role:** All dynamic data (Student name, Exercise ID, Problem Content) must be moved into the `user` message or a separate `developer` message (if supported) following the system prompt.
4. **Exact String Matching:** Ensure no hidden characters (whitespace, `\n` vs `\r\n`) are added dynamically to the system prompt string.

## Implementation Guide for Agent

### 1. Refactor Message Structure
**Old (Incorrect):**
```python
messages = [
    {
        "role": "system", 
        "content": f"User: {user_name}. Exercise: {ex_id}. \n {LARGE_SYSTEM_PROMPT}"
    }
]
```
**New (Correct - Cache Friendly):**
```python
messages = [
    {
        "role": "system", 
        "content": LARGE_SYSTEM_PROMPT # This string is now 100% static
    },
    {
        "role": "user", 
        "content": f"Context: Student={user_name}, Ex={ex_id}\n\nTask: {current_exercise_input}"
    }
]
```

### 2. Verification Step
After refactoring, check the API response metadata. We are looking for:

`usage.prompt_tokens_details.cached_tokens > 0`

If `cached_tokens` is 0, the prefix was not identical.
