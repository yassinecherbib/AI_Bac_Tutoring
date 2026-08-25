# Architecture and code map

## Access boundaries

- The React application communicates only with FastAPI (`VITE_API_BASE_URL`).
- Supabase is a server-only persistence layer: only FastAPI holds a Supabase
  key (`SUPABASE_SERVICE_KEY`), and only FastAPI calls PostgREST.
- Custom JWTs authenticate FastAPI users; they are never forwarded to
  PostgREST. Supabase's `anon`/`authenticated` roles have no access to the
  `public` schema.
- Public exam and exercise browsing is public through FastAPI endpoints, not
  through Supabase. Official corrections, submissions, AI corrections, chats,
  and password hashes never become directly browser-readable.
- Student-scoped resources are authorized in FastAPI (`app/utils/ownership.py`)
  and return `404` for non-owned records; RLS is enabled with no policies as
  deny-by-default.

## Request flow

1. `backend/app/main.py` creates the FastAPI application, installs CORS, and assigns request IDs and timing headers.
2. Routers validate request schemas and enforce JWT authentication where required.
3. `backend/app/services/rag_service.py` retrieves an official correction within the requested year/session/exercise scope, preferring the scoped match and using a scoped semantic fallback. Its cache key includes year, session, exercise, sub-question, and a question digest.
4. `backend/app/services/ai_service.py` calls Groq with a bounded application retry policy. The verifier sees the official answer; the tutor receives only the verifier diagnostic and conversational context.
5. `backend/app/database.py` sends PostgREST requests through a small synchronous/asynchronous client, logs only sanitized response metadata on failure, and fails closed at startup when the server-side Supabase URL or service key is missing.

## Backend modules

- `routers/auth.py`: registration, login, refresh, and current-user lookup. `password_hash` is read only by login; every other projection excludes it.
- `routers/exams.py` and `routers/exercises.py`: public browsing and admin exercise maintenance.
- `routers/submissions.py`: initial correction workflow. Regular submissions are persisted; practice submissions use RAG and return a correction card without database writes. History endpoints require a bearer token and are owner-scoped.
- `routers/chat.py`: regular persisted chat and browser-held practice follow-ups. Ownership is verified against the linked submission before reading or writing messages.
- `routers/corrections.py`: stored correction retrieval (owner-scoped through the submission) and admin retry support.
- `routers/analytics.py`: concept-gap aggregation, scoped to the authenticated student.
- `utils/ownership.py`: reusable submission/correction ownership resolution returning `404` for non-owned resources.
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
- `src/data/bac*Questions.ts`: browser-rendered BAC practice packs. Structured-question answer keys are intentionally bundled for immediate local feedback; they are the narrow exception to the server-only official-correction boundary.
