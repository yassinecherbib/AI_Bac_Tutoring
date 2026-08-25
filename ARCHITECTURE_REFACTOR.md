# TuniBAC architecture refactor work log

## Findings

- The frontend practice workflow loads structured answer keys with its question packs.
- RAG retrieval did not constrain Pinecone searches by session and semantic fallback could cross exercise boundaries.
- Chat accepted legacy correction context from the browser and persisted its user turn concurrently with history loading.
- An unused server-side refresh-session path and local rate limiter had been added
  without callers.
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

- Kept the active structured-practice workflow local and removed the unregistered
  backend practice-grading route, schema, service, and frontend API client.
- Constrained exact and semantic RAG search by year, session, and exercise;
  added hit validation, a score floor, bounded LRU cache, and request coalescing.
- Replaced AI keyword-alias contracts with `TutorTurn`, `TutorResult`, and a
  strict verifier model; verifier signals never leave the backend.
- Made regular chat server-authoritative, deterministic about history, and
  transaction-ready through a chat-turn RPC.
- Kept the active JWT refresh flow and removed the unused server-side refresh
  session implementation and local in-process limiter. A forward migration
  drops their unused database objects.
- Removed duplicated Zustand token state and added request IDs for mutation
  contracts and application CI.

## Tests added

- Added retrieval scope/cache, legacy chat-context rejection, answer-key
  non-disclosure, and model-leak regression coverage.
- Updated existing practice and AI tests for typed tutor contracts.

## Remaining risks

- Database migration functions cannot be verified locally because the Supabase CLI is not installed.
- Live exam records currently have no exercises; content-dependent production workflows remain unverified.
- Durable `ai_operations` remains provisioned for a future operation-idempotency
  slice; no rate-limit implementation is currently active.

## Future improvements

- Move the remaining public practice pack metadata behind a server-owned API.
- If server-owned structured practice grading becomes necessary, reintroduce one
  complete feature path with a registered route, client, and end-to-end tests.
- Wire durable AI-operation idempotency into the active provider calls and add
  import-graph checks after that feature is designed.
