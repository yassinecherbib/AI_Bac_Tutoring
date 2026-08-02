# TuniBAC AI backend

The backend is a FastAPI service mounted under `/api/v1`. It owns authentication, exercise/correction APIs, RAG retrieval, Groq orchestration, PostgREST persistence, request correlation, and sanitized diagnostics.

## Development

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8000
```

## Tests

```powershell
python -m unittest test_ai_service.py test_practice_chat.py
python -m compileall -q app
```

See the repository [API contract](../docs/API.md), [architecture](../docs/ARCHITECTURE.md), and [operations guide](../docs/OPERATIONS.md) for the request flow, AI boundary, RAG ingestion, and troubleshooting rules.
