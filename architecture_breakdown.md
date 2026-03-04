# AI Tutor — Architectural Breakdown (v2 Enhanced)

---

## Architecture Overview

The core idea is a **turn-based state machine**. Each student turn has a defined state, and each state maps to a specific API call with its own system prompt and token cap. The app controls what Amir is allowed to do — not the prompt alone.

---

## States & Transitions

```mermaid
stateDiagram-v2
    [*] --> AWAITING_FIRST_RESPONSE: Student submits exercise
    AWAITING_FIRST_RESPONSE --> AWAITING_STUDENT_REPLY: Amir asks diagnostic question
    
    AWAITING_STUDENT_REPLY --> FOLLOWING_UP: Real attempt detected
    AWAITING_STUDENT_REPLY --> RESET_TO_FOUNDATIONS: Disengaged/Stuck detected
    
    FOLLOWING_UP --> AWAITING_STUDENT_REPLY: Amir gives hint/analogy
    RESET_TO_FOUNDATIONS --> AWAITING_STUDENT_REPLY: Amir explains basic concept
```

| State | Description | API Prompt | Max Tokens |
|---|---|---|---|
| **AWAITING_FIRST_RESPONSE** | Initial reaction to a submitted exercise. | Prompt A (Strict) | 120 |
| **FOLLOWING_UP** | Student is trying. Amir provides scaffolding. | Prompt B (Permissive) | 300 |
| **RESET_TO_FOUNDATIONS** | Student is lost. Reset context to basics. | Prompt C (Reset) | 100 |

---

## Enhanced Classification Logic

The `classify_reply` function now handles three tiers of input to better direct the state machine:

1.  **Direct Disengagement**: "idk", "je sais pas", "tell me". -> `RESET_TO_FOUNDATIONS`
2.  **Low Effort / Short**: Replies < 15 chars (e.g., "oui", "pourquoi?"). -> `RESET_TO_FOUNDATIONS`
3.  **Real Attempt**: Anything else. -> `FOLLOWING_UP`

### Proposed Improvement: Sentiment & Confidence
*   **Frustration Detection**: If "c'est trop dur" or "marre" is detected, force `RESET_TO_FOUNDATIONS` even if long.
*   **Validation Check**: If the student simply repeats Amir's last question, trigger `RESET_TO_FOUNDATIONS`.

---

## Token Budgeting Strategy

| State | Budget | Goal |
|---|---|---|
| **AWAITING_FIRST_RESPONSE** | 120 tokens | 1 Acknowledgment + 1 specific question. |
| **FOLLOWING_UP** | 300 tokens | 1 Analogy OR 1 Hint + 1 Question. |
| **RESET_TO_FOUNDATIONS** | 100 tokens | 1 Encouragement + 1 Foundational concept question. |

---

## Prompt Optimization Rules

### Prompt A — First Response (The Hook)
*   **Constraint**: No solutions allowed. No hints. Only diagnostic.
*   **Goal**: Find exactly where the misconception started.

### Prompt B — Follow-up (The Ladder)
*   **Rule of One**: Only ONE analogy per turn. Only ONE hint per turn.
*   **Escalation**: If the user is still stuck after 3 follow-ups, the state machine should suggest a "Full Breakdown" (State D).

### Prompt C — Reset (The Safety Net)
*   **Memory Wipe (Partial)**: Amir ignores the code/exercise details and asks about the *concept* (e.g., "Do you know what a loop does?" instead of "Why is your loop wrong?").

---

## Data Flow (RAG Integration)

RAG content (curriculum, analogies) is injected via a **System Block** to prevent Amir from "hallucinating" student info as context:

```
[SYSTEM PROMPT]
{{STATE_PROMPT_A/B/C}}

--- INTERNAL REFERENCE ONLY ---
Question: {q}
Missing Concepts: {c}
Relevant Analogy: {a}
-------------------------------
```

---

## Improvements for v3 (Future)
- **State D: FULL_BREAKDOWN**: If student fails 3 turns, Amir provides the full solution but as a "Guided Walkthrough".
- **Latency Padding**: Use smaller models (Llama 8B) for first-turn responses to minimize user wait time during the "hook".
