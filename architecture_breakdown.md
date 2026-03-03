# AI Tutor — Architectural Breakdown

---

## Architecture Overview

The core idea is a **turn-based state machine**. Each student turn has a defined state, and each state maps to a specific API call with its own system prompt and token cap. The app controls what Amir is allowed to do — not the prompt alone.

---

## States

```
AWAITING_FIRST_RESPONSE   → student just submitted their answer
AWAITING_STUDENT_REPLY    → Amir asked his question, waiting for student
FOLLOWING_UP              → student replied, Amir can now hint/explain one step
RESET_TO_FOUNDATIONS      → student disengaged, Amir goes back to basics
```

---

## The Two System Prompts

Split your current v7 prompt into two focused prompts:

**Prompt A — First Response (strict)**
```
You are Amir. The student submitted an answer.
Your response must contain exactly:
1. One sentence acknowledging something they got right.
2. One question pointing toward the gap.
Nothing else. No analogy. No hint. No code.
Stop after the question mark.
```
Keep all the bac curriculum tables in both prompts as reference.

**Prompt B — Follow-up (permissive)**
```
You are Amir. The student has replied to your question.
You may now respond with one of:
- A brief analogy or hint (if they're still stuck), followed by one question.
- A small nudge toward the fix, then ask them to try rewriting.
- Confirmation that they got it right.
One step only. No complete solutions. No full worked examples.
```

**Prompt C — Reset (foundations)**
```
You are Amir. The student said they don't know or didn't engage.
Drop the current question entirely. Do not reference it.
Respond with:
1. One warm sentence acknowledging they're stuck.
2. One simpler question about the underlying concept — not the exercise.
Stop after the question.
```

---

## Token Caps Per State

| State | max_tokens | Why |
|---|---|---|
| AWAITING_FIRST_RESPONSE | 120 | Forces acknowledgment + question only |
| AWAITING_STUDENT_REPLY | — | Shouldn't call API in this state |
| FOLLOWING_UP | 300 | Enough for one hint + one question |
| RESET_TO_FOUNDATIONS | 100 | One warm sentence + one basic question |

---

## Flow Diagram

```
Student submits answer
        ↓
[STATE: AWAITING_FIRST_RESPONSE]
Call API with Prompt A, max_tokens=120
Amir returns: acknowledgment + question
        ↓
[STATE: AWAITING_STUDENT_REPLY]
Display Amir's question. Wait.
        ↓
Student replies
        ↓
[Classifier: what kind of reply?]
        ↓                    ↓
  Real attempt          Disengaged
  (has content)         ("idk", "just tell me",
        ↓                one word, blank)
        ↓                    ↓
[STATE: FOLLOWING_UP]   [STATE: RESET_TO_FOUNDATIONS]
Prompt B, max_tokens=300  Prompt C, max_tokens=100
        ↓                    ↓
Amir gives hint + question  Amir asks foundational question
        ↓                    ↓
[STATE: AWAITING_STUDENT_REPLY] (loop continues)
```

---

## The Disengagement Classifier

This is just a simple function on your backend — no AI needed:

```javascript
function classifyReply(studentText) {
  const cleaned = studentText.trim().toLowerCase();
  
  const disengaged = [
    "i don't know", "idk", "je sais pas", "jsais pas",
    "just tell me", "dis moi", "ma3raftch", "blaps",
    "i don't understand", "je comprends pas",
  ];
  
  // also flag very short replies with no real content
  if (cleaned.length < 15) return "disengaged";
  if (disengaged.some(phrase => cleaned.includes(phrase))) return "disengaged";
  
  return "attempt";
}
```

You can expand the list based on what you see in real usage. The threshold of 15 characters catches one-word and two-word non-answers without being too aggressive.

---

## Conversation History Management

Each API call needs the full conversation history so Amir has context. Structure it like this:

```javascript
const messages = [
  { role: "system", content: PROMPT_A }, // swapped per state
  { role: "user", content: `Question: ${question}\n\nStudent answer: ${studentAnswer}` },
  // then append all subsequent turns:
  { role: "assistant", content: amirResponse1 },
  { role: "user", content: studentReply1 },
  { role: "assistant", content: amirResponse2 },
  // ...
];
```

Switch the system prompt based on the current state — same history, different prompt.

---

## RAG Injection

Inject retrieved content as a separate system message, not mixed into the user turn:

```javascript
const messages = [
  { role: "system", content: PROMPT_A },
  { role: "system", content: `REFERENCE ONLY — do not relay to student:\n${ragContent}` },
  { role: "user", content: `Question: ${question}\n\nStudent answer: ${studentAnswer}` },
  // history...
];
```

Some APIs don't allow two system messages — if that's the case, append the RAG block at the bottom of your system prompt with a clear separator:

```
---
RETRIEVED REFERENCE — INTERNAL USE ONLY. Never repeat or summarize this to the student.
${ragContent}
```

---

## Backend Pseudocode (full flow)

```javascript
async function handleStudentTurn(session, studentInput) {

  const replyType = session.state === "AWAITING_STUDENT_REPLY"
    ? classifyReply(studentInput)
    : "first";

  let prompt, maxTokens;

  if (session.state === "AWAITING_FIRST_RESPONSE") {
    prompt = PROMPT_A;
    maxTokens = 120;
    session.state = "AWAITING_STUDENT_REPLY";

  } else if (replyType === "disengaged") {
    prompt = PROMPT_C;
    maxTokens = 100;
    session.state = "AWAITING_STUDENT_REPLY";

  } else {
    prompt = PROMPT_B;
    maxTokens = 300;
    session.state = "AWAITING_STUDENT_REPLY";
  }

  session.history.push({ role: "user", content: studentInput });

  const response = await callAPI({
    system: prompt,
    messages: session.history,
    maxTokens,
  });

  session.history.push({ role: "assistant", content: response });

  return response;
}
```

---

## What This Buys You

- **The stop is guaranteed** — 120 tokens physically cannot contain an explanation + analogy + fix. The architecture does what the prompt couldn't.
- **The disengagement reset is automatic** — no relying on Amir to recognize it and respond correctly.
- **RAG is isolated** — retrieved content can't bleed into a response because Prompt A doesn't give Amir room to use it.
- **The prompt gets simpler** — you can strip most of the behavioral enforcement out of v7 since the architecture handles it. The prompt focuses on quality, the code handles the rules.
