# API contract

The API is served under `/api/v1`. Authentication uses the custom JWT endpoints in `backend/app/routers/auth.py`; authenticated requests send `Authorization: Bearer <access_token>`.

## Main resources

| Method | Path | Purpose |
| --- | --- | --- |
| `POST` | `/auth/register` | Create a student account and return tokens. |
| `POST` | `/auth/login` | Authenticate and return tokens. |
| `GET` | `/auth/me` | Return the current user. |
| `GET` | `/exams`, `/exams/{id}` | Browse exams and their exercises. |
| `GET` | `/exercises`, `/exercises/{id}` | Browse exercise content without exposing official answers. |
| `POST` | `/submissions/` | Submit an answer for an initial correction. |
| `GET` | `/corrections/{submission_id}` | Read a stored correction. |
| `GET` | `/chat/{correction_id}` | Read regular chat history; practice history is browser-held and returns an empty list. |
| `POST` | `/chat/{correction_id}/message` | Generate a regular or practice follow-up response. |
| `GET` | `/analytics/concept-gaps` | Aggregate stored concept gaps for the current student. |

## Practice chat request

```json
{
  "content": "Can you give me another hint?",
  "history": [
    {"role": "USER", "content": "I think the loop stops here."},
    {"role": "ASSISTANT", "content": "What changes on the next iteration?"}
  ],
  "practice_context": {
    "year": 2019,
    "exercise_number": 2,
    "question_text": "Describe the role of the sequence.",
    "topic": "Exercice 2",
    "student_answer": "It counts the matching values."
  }
}
```

The server validates the year and exercise number against the `practice-{year}-{question_id}` path, limits history to ten messages, retrieves the official answer through RAG, and never returns that official answer to the browser. Practice follow-ups do not insert rows into `chat_messages`.

## Regular chat request

Regular chat accepts the `content` field and retains a few legacy context fields for request compatibility, but canonical grounding is always loaded from the server and client-supplied correction text is ignored. The backend reads recent persisted messages before inserting the current user message, calls the verifier/tutor pipeline, then inserts the assistant message.

## AI failure response

Provider, timeout, malformed JSON, and unavailable-service failures return HTTP `503` with a stable public shape:

```json
{
  "detail": {
    "code": "AI_TUTOR_UPSTREAM_ERROR",
    "message": "Service IA temporairement indisponible",
    "retryable": true,
    "request_id": "server-generated-correlation-id"
  }
}
```

The frontend keeps a failed practice message visible and offers retry; it does not append a fabricated assistant response. `X-Request-ID` is also returned as a response header.
