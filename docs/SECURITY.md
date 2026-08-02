# Security notes

## Current findings

The restored Supabase project currently has Row Level Security disabled on the public `users`, `exams`, `exercises`, `official_corrections`, `submissions`, `ai_corrections`, and `chat_messages` tables. The `anon` and `authenticated` roles also have broad table privileges. This is a critical deployment risk.

No RLS migration is included in this fix: enabling RLS without complete ownership and student-scoped policies would immediately block normal application access. Before production exposure, design and test policies for public exercise reads, authenticated ownership of submissions/corrections/chats, and restricted admin writes; then enable RLS in a reviewed migration.

## Application boundaries

- Official corrections stay server-side and are retrieved through RAG for verification.
- Practice follow-ups remain browser-held and do not persist chat rows.
- Regular chat writes are scoped by the authenticated correction workflow.
- AI/provider logs are redacted and correlated by request ID.
- Treat `backend/.env` as sensitive. It is currently tracked because this repository was explicitly requested to preserve it; rotate all live credentials and remove the file from version control before a public deployment.
