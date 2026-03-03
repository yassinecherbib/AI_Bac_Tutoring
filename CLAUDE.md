# Persistent Instructions

Whenever you start a new conversation in this project, you MUST immediately run the automated analysis workflow to familiarize yourself with the current state of the architecture, AI features, and data engineering.

## Commands to run first:
1. `/on-conversation-start` (triggers the workflow defined in `.agents/workflows/on-conversation-start.md`)
2. `cd backend; .\venv\Scripts\Activate.ps1; uvicorn app.main:app --reload` (Backend with reload)
3. `cd backend; .\venv\Scripts\Activate.ps1; python scripts/playground.py` (Prompt Playground)

## Project Context
- **Name**: AI_Bac_Tutoring (TuniBAC AI)
- **Tech Stack**: FastAPI (Python), React (TypeScript), Supabase (PostgreSQL + Storage), Google AI (Gemini 1.5 Pro).
- **Core Personas**: Agent Architect, LLM Application Developer, Data Engineering.

Follow the instructions in [.agents/agents.md](file:///c:/Users/User/Desktop/AI_Bac_Tutoring/.agents/agents.md) for detailed architecture and coding standards.
