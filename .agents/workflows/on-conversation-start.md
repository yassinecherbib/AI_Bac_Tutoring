---
description: Automated codebase analysis on conversation start
---

This workflow is triggered at the start of every conversation to ensure the agent is aligned with the project's architecture, AI features, and data flow.

1. Read the core skills for this project:
   - [ai-agents-architect](file:///C:/Users/User/.gemini/antigravity/skills/ai-agents-architect/SKILL.md)
   - [ai-engineer](file:///C:/Users/User/.gemini/antigravity/skills/ai-engineer/SKILL.md)
   - [data-engineer](file:///C:/Users/User/.gemini/antigravity/skills/data-engineer/SKILL.md)

2. Perform a high-level scan of the codebase:
   - List contents of `backend/app/` to understand the API and services structure.
   - List contents of `frontend/src/` to understand the UI and state management.

3. Analysis Objectives:
   - **Architectural Check**: Verify that the project follows the patterns defined in [.agents/agents.md](file:///c:/Users/User/Desktop/AI_Bac_Tutoring/.agents/agents.md).
   - **AI/LLM Readiness**: Check `backend/app/services/ai_service.py` and `backend/app/prompts/` for current implementation state.
   - **Data Integrity**: Review `backend/app/schemas/` and `backend/app/database.py` for model consistency.

4. Output:
   - Provide a concise summary of the current project health and any immediate technical debt or missing features observed during the scan.
