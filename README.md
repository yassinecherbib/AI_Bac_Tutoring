# TuniBAC AI

**A guided practice platform for Tunisia’s Baccalauréat Informatique.** Work through past exam questions, get feedback on your own answer, and ask follow-up questions when you get stuck.

## What students can do

| Experience | What it does |
| --- | --- |
| **Past papers** | Browse exams and exercises or open a practice pack from 2015–2019. |
| **Interactive practice** | Get immediate checks on structured questions and AI-guided correction on written or code answers. |
| **Socratic tutoring** | Get a hint grounded in the official correction, then continue the conversation around your attempt. |
| **Concept gaps** | Review recurring difficulty by concept from recorded submissions. |

## How the tutoring works

```mermaid
flowchart LR
    A["Student answer"] --> V["Structured verifier"]
    P["Scoped Pinecone retrieval"] --> V
    V --> T["Socratic tutor"]
    T --> F["Hint and next question"]
```

The FastAPI backend scopes retrieval by exam year, session, exercise, and sub-question. The verifier receives the official correction and sends a structured diagnosis to the tutor, which turns it into feedback. Both stages run through Groq. The React and TypeScript frontend talks to FastAPI, which handles authentication and persists regular submissions and chat through Supabase/PostgREST.

Practice-mode follow-ups stay in the browser. The initial attempt goes through the submissions API, and subsequent turns send browser-held context to the practice chat endpoint. Official corrections stay server-side. Structured practice packs bundle a small set of answer keys for instant feedback.

## Run locally

Use **Python 3.12**, **Node.js 20**, and your own Supabase, Pinecone, and Groq credentials. Apply the [database migrations](supabase/migrations) to your Supabase project. Keep service credentials in `backend/.env`.

From the repository root, start the backend in PowerShell.

```powershell
cd backend
python -m venv .venv
Copy-Item .env.example .env
# Fill in .env before starting the API.
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

In a second terminal, from the repository root.

```bash
cd frontend
npm ci
npm run dev
```

Open [http://localhost:5173/practice/2019](http://localhost:5173/practice/2019). Vite proxies `/api` to port 8000. For your own Pinecone index, run `.\.venv\Scripts\python.exe scripts/ingest_all.py` from `backend/` to load the maintained 2015–2019 correction packs.

## Code and documentation

| Area | Start here |
| --- | --- |
| Student experience | [Practice page](frontend/src/pages/ExamPracticePage.tsx) · [Question packs](frontend/src/data) |
| AI and retrieval | [Tutoring service](backend/app/services/ai_service.py) · [RAG service](backend/app/services/rag_service.py) |
| Developer docs | [API contract](docs/API.md) · [Architecture](docs/ARCHITECTURE.md) · [Operations and checks](docs/OPERATIONS.md) |
| Deployment | [Vercel and Render](DEPLOYMENT.md) · [Security and credential history](docs/SECURITY.md) |
