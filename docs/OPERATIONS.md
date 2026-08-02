# Development and operations

## Configuration

Use `backend/.env.example` as the variable reference. Required groups are Supabase URL/keys, Pinecone credentials, Groq keys, and JWT signing settings. Keep values out of logs, screenshots, issue reports, and committed documentation.

The default local ports are backend `8000` and frontend `5173`. Override the frontend API with `VITE_API_BASE_URL` and include the frontend origin in `ALLOWED_ORIGINS`.

## RAG ingestion

The maintained source files are `bac_info_2015_qa.md` through `bac_info_2019_qa.md` at the repository root and the normalized files under `backend/data`. Run ingestion from `backend/`:

```powershell
python scripts/ingest_all.py
python scripts/ingest_all.py 2019
```

Ingestion stores question text for embeddings and keeps the official answer as metadata. Verify the target Pinecone namespace and credentials before running an ingest.

## Diagnostics

Use the server-generated request ID to correlate browser responses, backend logs, Groq provider metadata, RAG events, and PostgREST errors. Sanitized Supabase failures include status, code, message, details, and hint. Never add prompts, answers, passwords, tokens, or API keys to diagnostic logs.

## Verification checklist

```powershell
# backend
cd backend
python -m unittest test_ai_service.py test_practice_chat.py
python -m compileall -q app

# frontend
cd ..\frontend
npm run build
```

For a manual smoke test, submit one text/code practice answer, send two follow-ups, confirm the browser uses `/submissions/` only once and `/chat/.../message` thereafter, and verify a failed provider call shows a retry state with its request ID.
