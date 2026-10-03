# TuniBAC AI

TuniBAC AI is a Tunisian Baccalaureate Informatique study platform. Students can browse BAC exercises, submit answers for guided AI correction, ask follow-up questions, practise selected BAC years interactively, and review concept gaps.

## What the project contains

- A React + TypeScript frontend for authentication, exams, exercises, practice mode, corrections, regular chat, and concept-gap views.
- A FastAPI backend with custom JWT authentication, Supabase/PostgREST persistence, Pinecone retrieval, and Groq-powered tutoring.
- A Socratic tutor and structured verifier using `openai/gpt-oss-120b` through Groq.
- BAC question packs in `frontend/src/data` and canonical retrieval sources in `backend/data`.

Practice mode keeps its conversation in the browser. The first answer uses `POST /api/v1/submissions/`; subsequent messages use `POST /api/v1/chat/{practice_id}/message`, retrieve the official answer on the server, and do not write `chat_messages`. Regular exercise chats remain persisted.

## Architecture

```text
Browser (React/Vite)
        |
        v
FastAPI /api/v1
  |       |        |
  |       |        +--> Groq tutor + verifier
  |       +-----------> Pinecone RAG (official answers)
  +-------------------> Supabase PostgREST (users, exercises, submissions, chats)
```

The backend assigns an `X-Request-ID` correlation ID to every request. Provider failures are logged with sanitized metadata and returned as retryable HTTP `503` responses; prompts, student content, official answers, and API keys are never logged.

## Local setup

### Backend

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8000
```

Fill `.env` with the Supabase, Pinecone, Groq, and JWT settings listed in `backend/.env.example`. The numbered `GROQ_API_KEY_1` through `GROQ_API_KEY_3` values are optional; duplicate and empty keys are ignored.

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

The default frontend is `http://localhost:5173` and the default API is `http://localhost:8000/api/v1`. Set `VITE_API_BASE_URL` when using another backend port.

## Verification

```powershell
# backend, from backend/
python -m unittest test_ai_service.py test_practice_chat.py
python -m compileall -q app

# frontend, from frontend/
npm run build
```

`npm run lint` currently reports legacy `any` and hook warnings in unrelated existing files; the production build and TypeScript check are the release gate.

## Data and ingestion

The root `bac_info_YYYY_qa.md` files are source material for the maintained ingestion scripts. Use `backend/scripts/ingest_all.py` for a complete BAC 2015-2019 ingest or `backend/scripts/ingest_2015_2018.py` for the older Q&A format. Official corrections remain server-side RAG metadata used by the verifier. Structured practice packs intentionally bundle their small answer keys for local feedback; those keys are the documented browser-visible exception.

## API and operations documentation

- [API contract](docs/API.md)
- [Architecture and code map](docs/ARCHITECTURE.md)
- [Development and operations](docs/OPERATIONS.md)
- [Security notes](docs/SECURITY.md)
- [Production deployment](DEPLOYMENT.md)

## Security note

The tracked Supabase hardening migration enables RLS on the application tables with no `anon`/`authenticated` policies and grants the server-only `service_role` the narrow privileges required by FastAPI. The migration includes the pre-hardening snapshot; verify the live project after applying migrations rather than assuming local files change a remote database. Treat the tracked environment file as sensitive and rotate exposed credentials before production use.
