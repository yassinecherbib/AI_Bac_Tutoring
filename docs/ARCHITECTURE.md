# Architecture and code map

## Request flow

1. `backend/app/main.py` creates the FastAPI application, installs CORS, and assigns request IDs and timing headers.
2. Routers validate request schemas and enforce JWT authentication where required.
3. `backend/app/services/rag_service.py` retrieves an official correction by exact metadata match first and semantic search second. Its cache key includes year, session, exercise, sub-question, and a question digest.
4. `backend/app/services/ai_service.py` calls Groq with a bounded application retry policy. The verifier sees the official answer; the tutor receives only the verifier diagnostic and conversational context.
5. `backend/app/database.py` sends PostgREST requests through a small synchronous/asynchronous client and logs only sanitized response metadata on failure.

## Backend modules

- `routers/auth.py`: registration, login, refresh, and current-user lookup.
- `routers/exams.py` and `routers/exercises.py`: public browsing and admin exercise maintenance.
- `routers/submissions.py`: initial correction workflow. Regular submissions are persisted; practice submissions use RAG and return a correction card without database writes.
- `routers/chat.py`: regular persisted chat and browser-held practice follow-ups.
- `routers/corrections.py`: stored correction retrieval and retry support.
- `routers/analytics.py`: concept-gap aggregation.
- `prompts/prompt_builder.py`: static prompt conventions, verifier prompt construction, and correction prompts.
- `services/data_ingestion.py` plus `scripts/`: parse and upload BAC source material to Pinecone.

## AI boundary

The official correction is an internal verifier input only. It is not sent to the tutor prompt as raw content and is never sent to the frontend. The tutor response must be JSON with a non-empty `tutor_reply`; malformed output becomes a diagnostic `503` rather than a successful fallback.

Groq clients use a 30-second timeout and zero SDK retries. The application rotates configured keys for rate-limit/auth/permission failures and retries transient connection, timeout, and server failures once. Logs contain stage, model, key index, status, provider request ID, retry information, and elapsed time—but never keys or user content.

## Frontend map

- `src/App.tsx`: route composition and auth shell.
- `src/api`: typed Axios clients for auth, exams, exercises, submissions, chat, and analytics.
- `src/pages/ExamPracticePage.tsx`: local question packs, structured local checks, initial submission, and follow-up chat state.
- `src/pages/ExercisePage.tsx`: regular exercise correction and persisted chat.
- `src/store`: authentication, language, exercise, and display state.
- `src/data/bac*Questions.ts`: browser-rendered BAC practice packs.
