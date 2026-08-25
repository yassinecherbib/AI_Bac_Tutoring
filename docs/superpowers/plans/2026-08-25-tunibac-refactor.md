# TuniBAC AI Refactor Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Preserve the existing TuniBAC product architecture while making regular/practice workflows deterministic, removing hidden AI contracts, extracting practice logic, and reconciling documentation with the implementation.

**Architecture:** Keep React/Vite, FastAPI, Supabase/PostgREST, Pinecone, Groq, custom JWTs, and browser-held practice chat. Make the existing routers explicit workflow coordinators, add only small pure helpers for practice IDs, API errors, and frontend practice grading, and keep canonical answers server-side.

**Tech Stack:** Python 3.12, FastAPI, Pydantic, unittest/AsyncMock, React 18, TypeScript, Vite, Axios, Zustand.

**Spec:** `C:/Users/DELL/.codex/attachments/5d14f862-b9e4-41f7-a049-a98af22a1012/pasted-text.txt`

## Global Constraints

- Do not rewrite or migrate the backend, frontend, database, AI provider, or retrieval provider.
- Do not introduce repository classes, a DI container, queues, Redis, Redux, React Query, or a new architecture layer.
- Preserve endpoint paths, response keys, status codes, authorization behavior, persistence semantics, prompt ordering, model configuration, and retry policy unless a test documents an explicit bug fix.
- Practice submissions and follow-ups remain non-persistent; regular submissions and chat remain owner-scoped and persistent.
- Canonical official answers are server-side verifier inputs only; they must never be accepted from regular-chat clients or sent to the tutor prompt/frontend.
- For every production behavior change, write and run a failing regression test before implementation, then run the focused and full relevant suites.
- Preserve unrelated dirty-worktree changes and do not rewrite the tracked environment file.

---

### Task 1: Establish a local baseline and usage map

**Files:**
- Read: `backend/test_*.py`, `backend/app/**/*.py`, `frontend/src/**/*.ts`, `frontend/src/**/*.tsx`, `README.md`, `docs/*.md`
- Create: `docs/superpowers/baselines/2026-08-25-tunibac-refactor.md`

**Interfaces:**
- Produces: recorded commit `d824be6`, current dirty-worktree scope, backend test/compile results, frontend build/lint availability, and a usage map for compatibility helpers.

- [ ] **Step 1: Record the current worktree without editing source.**

  Run `git status --short`, `git branch --show-current`, and `git rev-parse --short HEAD`. List changed tracked files separately from untracked files so existing work is not mistaken for refactor output.

- [ ] **Step 2: Run the documented backend checks with the available Python executable.**

  Run `backend/.venv/Scripts/python.exe -m unittest test_ai_service.py test_practice_chat.py` and `backend/.venv/Scripts/python.exe -m compileall -q app` from `backend`. Record the existing `test_upstream_failure_returns_stable_retryable_503` mismatch as baseline if it remains.

- [ ] **Step 3: Scan compatibility and dead-code references.**

  Search for `generate_response`, `retrieve_for_tutor`, `_compress_for_tutor`, `search_similar_exercises`, `_parse_practice_submission`, `official_correction`, and `max_tokens=` call sites. Do not delete a symbol until this scan proves its consumers.

- [ ] **Step 4: Save the baseline report.**

  Include exact commands, exit codes, known failures, dependency-install blockage, and the no-change scope in `docs/superpowers/baselines/2026-08-25-tunibac-refactor.md`.

---

### Task 2: Centralize and test practice-ID parsing

**Files:**
- Create: `backend/app/utils/practice_ids.py`
- Modify: `backend/app/routers/chat.py`, `backend/app/routers/submissions.py`
- Test: `backend/test_practice_ids.py`

**Interfaces:**
- Produces: `PracticeId(year: int, question_id: str, exercise_number: int | None)` and `parse_practice_id(value: str) -> PracticeId | None`.
- Consumes: existing `practice-{year}-{question_id}` IDs, including IDs containing `exN` and `probleme`.

- [ ] **Step 1: Write failing parser tests.**

  Test that `practice-2019-ex1-q1` returns year `2019`, question ID `ex1-q1`, exercise `1`; `practice-2019-probleme` returns exercise `3`; malformed/non-practice IDs return `None`; and a mismatched embedded exercise is exposed rather than silently normalized.

- [ ] **Step 2: Run `backend/.venv/Scripts/python.exe -m unittest test_practice_ids.py` and confirm the new import/behavior fails.**

- [ ] **Step 3: Implement the small frozen dataclass and one regex-based parser.**

  Keep the parser pure, reject non-four-digit years and empty question IDs, and preserve the existing `probleme -> 3` convention.

- [ ] **Step 4: Replace duplicated regex logic in chat and submissions.**

  Keep route-specific error messages and response shapes unchanged; use the parser only for interpretation.

- [ ] **Step 5: Rerun the focused test and the existing practice chat tests.**

---

### Task 3: Make regular chat deterministic and server-authoritative

**Files:**
- Modify: `backend/app/routers/chat.py`, `backend/app/schemas/chat.py`
- Test: `backend/test_chat_workflow.py`

**Interfaces:**
- Produces: a regular-chat flow that reads the last ten persisted messages before inserting the current user turn, passes the current turn exactly once, and derives official grounding only from the server-loaded exercise.
- Consumes: `generate_chat_response(user_message, history, question, student_work, ai_correction, official_correction, topic)` until Task 4 removes aliases.

- [ ] **Step 1: Write a fake PostgREST builder and failing tests.**

  Assert that the history query completes before the current insert is visible to the AI call, that the history is chronological and contains at most ten prior messages, that `data.official_correction` cannot replace the embedded server correction, and that the current content occurs exactly once in the AI call inputs.

- [ ] **Step 2: Run `backend/.venv/Scripts/python.exe -m unittest test_chat_workflow.py` and observe failure caused by the concurrent gather/client fallback.**

- [ ] **Step 3: Extract `_prepare_practice_chat_context` and `_prepare_regular_chat_context` in `chat.py`.**

  Practice context continues to use request history and RAG without DB access. Regular context loads/authorizes the correction, fetches prior history deterministically, and inserts the user turn after the history query. Ignore the client’s legacy official correction for regular mode.

- [ ] **Step 4: Keep assistant persistence and error translation unchanged.**

  Preserve 404 ownership behavior, `verifier_signals`, practice non-persistence, and the response envelope.

- [ ] **Step 5: Run focused chat tests and all current backend tests.**

---

### Task 4: Simplify the AI tutor contract and invalid-output handling

**Files:**
- Modify: `backend/app/services/ai_service.py`, `backend/app/routers/chat.py`, `backend/app/routers/submissions.py`
- Test: `backend/test_ai_service.py`

**Interfaces:**
- Produces: one explicit `generate_chat_response(*, question, student_message, chat_history, official_correction, topic) -> tuple[str, dict | None]` contract; no `**kwargs` aliases; placeholder tutor output raises `AI_TUTOR_INVALID_RESPONSE`.
- Consumes: all call sites migrated to the explicit names.

- [ ] **Step 1: Add failing tests for placeholder rejection and the explicit signature.**

  Assert that a JSON response containing `"your socratic response here"` raises `AIUpstreamError` and that the function signature does not accept `user_message`, `history`, `student_work`, or `ai_correction` aliases.

- [ ] **Step 2: Run the focused AI tests and confirm they fail against the current placeholder clearing/`**kwargs` behavior.**

- [ ] **Step 3: Make placeholder detection raise the same sanitized invalid-response error as malformed JSON.**

  Log only stage/error type. Do not include verifier `errors` text in logs; log booleans/counts instead.

- [ ] **Step 4: Migrate every production caller and remove ignored `max_tokens=520` arguments.**

  Preserve the actual internal model token limits in `_call_groq` and preserve prompt ordering byte-for-byte for valid calls.

- [ ] **Step 5: Remove `generate_response = generate_chat_response` only if Task 1 found no consumers, then run all backend AI/chat tests.**

---

### Task 5: Split submission practice and regular workflows and fix regular grounding

**Files:**
- Modify: `backend/app/routers/submissions.py`
- Test: `backend/test_submissions_workflow.py`

**Interfaces:**
- Produces: `submit_answer()` dispatching to `_submit_practice` or `_submit_regular`, with pure `_parse_practice_submission` and correction-row construction helpers where useful.
- Consumes: `parse_practice_id`, RAG retrieval for practice only unless a fixture proves regular RAG is required.

- [ ] **Step 1: Write failing characterization tests.**

  Cover practice no-DB-write behavior, regular exercise/correction lookup, regular `PENDING -> CORRECTED`, AI failure `PENDING -> FAILED`, 404 missing exercise/correction, and a fixture where the student answer cannot select BAC-2019 content for a different regular exercise.

- [ ] **Step 2: Run the focused submission tests and confirm the current parallel default-RAG path is observable.**

- [ ] **Step 3: Implement `_submit_practice` with practice-ID parsing before retrieval.**

  Keep synthetic IDs, status `201`, correction field names, language, and non-persistence identical.

- [ ] **Step 4: Implement `_submit_regular` with exercise/canonical correction resolution before AI.**

  Do not query RAG with `data.answer_text` and BAC-2019 defaults. Use the exercise’s stored official correction; if a real fixture proves RAG is required, derive year/session/exercise/question from the resolved exercise and document that test.

- [ ] **Step 5: Preserve failure status updates and convert only touched PostgREST calls to `execute_async()`.**

- [ ] **Step 6: Run focused submission tests, compileall, and the full backend suite.**

---

### Task 6: Make RAG scope and naming match behavior

**Files:**
- Modify: `backend/app/services/rag_service.py`
- Test: `backend/test_rag_service.py`

**Interfaces:**
- Produces: `_sync_search_scoped(ref: PracticeQuestionRef, ...)` or equivalent behavior with year/session/exercise filters on exact and semantic fallback, bounded cache identity, and accurate names/docstrings.
- Consumes: current Pinecone metadata schema from `backend/app/services/data_ingestion.py`.

- [ ] **Step 1: Write failing tests for session filtering, semantic scope, cache identity, exact preference, miss, and result validation.**

- [ ] **Step 2: Run the focused RAG tests and confirm the current semantic fallback and exact filter omit session.**

- [ ] **Step 3: Add the smallest pure reference/filter/result-validation helpers.**

  Include session in every Pinecone filter and cache key; reject hits whose returned metadata does not match the requested reference.

- [ ] **Step 4: Rename `_sync_search_exact` to an accurate scoped-search name and remove only confirmed-unused `INDEX_NAME`, exception variables, tutor compression, or similar helpers.**

  Keep `retrieve_for_tutor`/`search_similar_exercises` until the usage scan proves they are dead.

- [ ] **Step 5: Run focused RAG tests and the full backend suite.**

---

### Task 7: Extract pure frontend practice logic and normalize API errors

**Files:**
- Create: `frontend/src/pages/examPracticeLogic.ts`
- Modify: `frontend/src/pages/ExamPracticePage.tsx`, `frontend/src/api/client.ts`, `frontend/src/types/index.ts`
- Test: existing TypeScript build; add no test framework unless one already exists

**Interfaces:**
- Produces: typed pure helpers for `checkLocally`, answer serialization, practice ID construction, full-question formatting, and `readApiError(error: unknown) -> { message: string; requestId?: string; retryable: boolean }`.
- Consumes: existing `PracticeQuestion`, `ChatMessage`, and Axios error envelopes.

- [ ] **Step 1: Write the helper signatures and a manual TypeScript usage matrix before moving code.**

  Preserve exact French feedback strings and local structured-question behavior until canonical keys are fully server-owned.

- [ ] **Step 2: Extract pure helpers without changing render behavior.**

  Keep page-local session state and presentation in `ExamPracticePage.tsx`; only move logic with no React or network side effects.

- [ ] **Step 3: Replace structured submission error interpolation with `readApiError`.**

  Structured `{ message, request_id, retryable }` details must render the message text rather than `[object Object]`; failed practice messages remain retryable and do not fabricate assistant replies.

- [ ] **Step 4: Run the TypeScript build using the existing local dependency tree if available.**

  If package installation is required, request approval for network access rather than rewriting dependencies.

---

### Task 8: Simplify auth and remove confirmed dead code

**Files:**
- Modify: `backend/app/routers/auth.py`, `backend/app/main.py`, `backend/app/schemas/chat.py`
- Tests: `backend/test_security.py` and new `backend/test_auth_workflow.py` only if current coverage lacks the behavior

**Interfaces:**
- Produces: shared local user-response/token helpers, explicit login projection, dead no-op CORS branch removal, and removal of unused `ChatMessageResponse` only if no consumer exists.

- [ ] **Step 1: Add characterization tests for register, login, refresh, `/me`, claims, and response keys where absent.**
- [ ] **Step 2: Run them and confirm baseline behavior.**
- [ ] **Step 3: Extract `_to_user_response` and `_issue_auth_tokens`; change login from `select("*")` to the explicit password-needed projection.**
- [ ] **Step 4: Remove the no-op CORS branch and confirmed unused imports/constants only.**
- [ ] **Step 5: Run security/auth tests and compileall.**

---

### Task 9: Reconcile documentation with verified implementation

**Files:**
- Modify: `README.md`, `docs/ARCHITECTURE.md`, `docs/SECURITY.md`, `docs/API.md`, `docs/OPERATIONS.md`

**Interfaces:**
- Produces: one consistent description of RLS/grants, regular vs. practice persistence, server-owned official answers, the actual RAG/tutor path, and current verification commands.

- [ ] **Step 1: Inspect tracked Supabase migrations and any available project configuration; do not change RLS.**

  Record whether claims in README and `docs/SECURITY.md` are locally verifiable. If live grants cannot be queried, explicitly label the deployment state as unverified rather than asserting both states.

- [ ] **Step 2: Update architecture/API/operations descriptions to match the final code and preserve the browser-held practice-chat contract.**
- [ ] **Step 3: Document that any deliberately browser-bundled structured answer keys are an exception, or remove them from browser packs if Task 7’s server-owned grading is complete.**
- [ ] **Step 4: Run a repo-wide search for contradictory RLS, answer-key, and persistence claims.**

---

### Task 10: Final verification and handoff

**Files:**
- Read: all changed files and `docs/superpowers/baselines/2026-08-25-tunibac-refactor.md`

- [ ] **Step 1: Run the complete backend test suite with the repository Python executable.**

  Run `backend/.venv/Scripts/python.exe -m unittest discover -s . -p "test_*.py"` and `backend/.venv/Scripts/python.exe -m compileall -q app` from `backend`.

- [ ] **Step 2: Run frontend build and lint with the available local package manager.**

  Use the existing dependency tree when possible; report registry/permission blockers with exact command output if not runnable.

- [ ] **Step 3: Recheck the diff and worktree.**

  Confirm no unrelated dirty files were altered, no secrets were added, and no deleted compatibility symbol still has a production reference.

- [ ] **Step 4: Report implemented scope, explicit bug fixes, tests run with exit codes, and any remaining blockers.**

## Self-review checklist

- Spec coverage: Tasks 2–6 cover backend refactoring/correctness, Task 7 covers frontend logic/errors, Task 8 covers auth/main cleanup, Task 9 covers documentation/security consistency, Task 10 covers verification.
- Placeholder scan: no task relies on TBD/TODO or an unspecified “handle edge cases” instruction.
- Type consistency: parser, tutor signature, RAG reference, and frontend error helper are named consistently across tasks.

