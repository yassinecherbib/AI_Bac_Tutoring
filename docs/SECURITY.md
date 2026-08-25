# Security notes

## Server-only access model (enforced)

- The React application communicates only with FastAPI. No Supabase key exists
  in frontend environment variables, browser bundles, API responses, logs, or
  source maps.
- FastAPI is the only application component allowed to call PostgREST, using
  the elevated `service_role` credential.
- Custom JWTs authenticate FastAPI users only; they are never accepted as
  Supabase credentials.
- `anon` and `authenticated` receive no access to the `public` schema or its
  application objects (schema usage and all privileges revoked).
- RLS is enabled on all seven application tables with no policies. This
  deny-by-default result is intentional: Supabase Auth is unused, and
  ownership authorization happens in FastAPI under the `service_role` client.
- Official corrections, password hashes, submissions, AI corrections, and
  chats never become directly browser-readable.
- Every future database object must receive an explicit privilege decision in
  the same migration that creates it; default privileges no longer grant
  future objects to API roles.

## Ownership authorization

FastAPI verifies resource ownership for every route touching submissions,
AI corrections, and chat messages (`app/utils/ownership.py`). Non-owned
resources return `404` to avoid confirming another student's records exist;
browser-supplied user IDs, roles, or correction contexts are never trusted.
Administrative routes re-read the user's role from the database; forged
`role` claims in student-issued JWTs grant nothing.

## Tracked-secret risk (unresolved — accepted)

`backend/.env` contains the live Supabase service-role key, Groq keys,
Pinecone credentials, and the JWT secret, and is tracked in Git history.

This is an explicitly accepted stop-ship risk: the service-role key bypasses
RLS, and because it is committed, this deployment is NOT production-secure
and must not be described as such. RLS, narrowed grants, and ownership checks
do not neutralize a leaked service-role key.

Mandatory procedure before any production deployment:

1. Replace tracked values with placeholders; load real values from deployment
   secrets.
2. Remove the live file from the Git index.
3. Rewrite Git history if repository access or distribution warrants it.
4. Create a modern Supabase secret key.
5. Deploy the backend with the new key.
6. Verify all flows and logs.
7. Disable the legacy service-role key.
8. Rotate the custom JWT secret and all other credentials in the same file.
9. Invalidate existing custom JWT sessions.
10. Run a repository secret scan and verify no live credentials remain.

A CI check (`.github/workflows/security-env-check.yml`) fails on accidental
addition of new credential names or additional environment files;
`backend/.env` is the sole approved exception.

## Application boundaries

- Official corrections stay server-side and are retrieved through RAG for
  verification.
- Structured practice packs intentionally include limited answer keys for
  local feedback; those keys are not the persisted official-correction records
  and are the only documented browser-visible answer material.
- Practice follow-ups remain browser-held and do not persist chat rows.
- Regular chat writes are scoped by the authenticated correction workflow and
  ownership checks.
- AI/provider logs are redacted and correlated by request ID; PostgREST error
  logs carry only status/code/message/details/hint — never headers, keys,
  request bodies, password hashes, or user answers.
- Login is the only code path that reads `password_hash`; all other user
  projections exclude it.

## Known advisor findings (documented)

The Security Advisor reports `rls_enabled_no_policy` (INFO) on the seven
application tables. This is intentional deny-by-default per the architecture
above; no `anon`/`authenticated` policies may be added unless the
server-only model is abandoned.
