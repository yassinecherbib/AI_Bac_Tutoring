# TuniBAC architecture refactor work log

## Findings

- The frontend practice workflow loaded answer keys with its question packs.
- RAG retrieval did not constrain Pinecone searches by session and semantic fallback could cross exercise boundaries.
- Chat accepted legacy correction context from the browser and persisted its user turn concurrently with history loading.
- Refresh rotation and submission finalization used separate remote writes.
- The access token was duplicated between the Axios client and Zustand.

## Confirmed bugs

- Wrong official answer selection was possible when year metadata matched but session/exercise metadata did not.
- A regular chat caller could override server context through legacy fields.
- A current regular chat turn could be included zero, one, or two times in the tutor prompt.
- Practice state was not reset on a year change.

## Root causes

- HTTP routers and route pages own orchestration, persistence, and presentation together.
- Shared mutable services expose provider details and evolved contracts.
- Multi-step transitions have no atomic owner.

## Architectural issues

- Backend feature boundaries, frontend public feature interfaces, and import rules are not yet enforced.
- Database access remains a shared PostgREST gateway while feature repositories are introduced incrementally.

## Changes completed

- Moved structured practice keys to backend-only `practice_grading` and removed
  them from every frontend question pack.
- Added an answer-free structured-practice check endpoint.
- Constrained exact and semantic RAG search by year, session, and exercise;
  added hit validation, a score floor, bounded LRU cache, and request coalescing.
- Replaced AI keyword-alias contracts with `TutorTurn`, `TutorResult`, and a
  strict verifier model; verifier signals never leave the backend.
- Made regular chat server-authoritative, deterministic about history, and
  transaction-ready through a chat-turn RPC.
- Made refresh rotation, submission finalization/failure, and admin
  exercise-plus-correction creation database-atomic through migration RPCs.
- Removed browser-visible refresh credentials and duplicated Zustand token state.
- Added bounded local limiter storage, request IDs for mutation contracts, and
  application CI.

## Tests added

- Added retrieval scope/cache, legacy chat-context rejection, answer-key
  non-disclosure, and model-leak regression coverage.
- Updated existing practice and AI tests for typed tutor contracts.

## Remaining risks

- Database migration functions cannot be verified locally because the Supabase CLI is not installed.
- Live exam records currently have no exercises; content-dependent production workflows remain unverified.
- Durable `ai_operations` and rate-limit tables are provisioned but not yet
  wired into every paid operation; the existing local limiter remains a safety
  net until that migration is deployed and the next migration slice activates it.

## Future improvements

- Move the remaining public practice pack metadata behind a server-owned API.
- Wire durable AI-operation quotas into all provider calls and add import-graph
  checks after the current feature migration is complete.
