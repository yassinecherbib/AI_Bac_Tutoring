-- ============================================================================
-- TuniBAC AI — lock down the Supabase Data API (server-only persistence model)
--
-- Architecture: FastAPI is the ONLY component allowed to call PostgREST,
-- using the elevated service_role credential. Browsers never hold a Supabase
-- key; the React app talks exclusively to FastAPI. RLS is enabled with NO
-- policies (deny-by-default) because Supabase Auth is unused and custom JWTs
-- are never forwarded to PostgREST.
--
-- This migration runs in a single transaction.
--
-- Applied to the live AI_Bac_Tutoring project as 20260803150726.
--
-- ============================================================================
-- 1. Deployment-record snapshot (captured 2026-08-03, pre-change)
--    RLS flags: all seven public tables had relrowsecurity = false.
--    Policies:  pg_policies contained 0 rows.
--    Table grants: anon, authenticated, service_role held SELECT, INSERT,
--      UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER on all seven tables.
--    Default ACLs (public schema):
--      FOR ROLE postgres        tables arwdDxtm, sequences rwU, functions X
--      FOR ROLE supabase_admin  tables arwdDxtm, sequences rwU, functions X
--      granted to anon, authenticated, service_role.
--    Row counts: users=9, exams=61, exercises=2, official_corrections=2,
--      submissions=30, ai_corrections=20, chat_messages=34.
--    Migration versions applied: 20260228145341_create_initial_schema,
--      20260324001551_add_section_to_exams.
--    Public functions/sequences: 0 each.
--    Executor: postgres (pg_auth_members shows no memberships, so postgres
--      cannot alter supabase_admin's default privileges; that part is
--      guarded below and skipped with a notice when membership is absent).
-- ============================================================================

-- 2. Revoke schema access on public from every role except the elevated client.
revoke usage on schema public from public, anon, authenticated;

-- 3. Revoke all privileges on every existing public table, sequence, and
--    function from PUBLIC, anon, and authenticated.
revoke all on all tables in schema public from public, anon, authenticated;
revoke all on all sequences in schema public from public, anon, authenticated;
revoke all on all functions in schema public from public, anon, authenticated;

-- 4. Revoke the existing broad privileges from service_role.
revoke all on all tables in schema public from service_role;
revoke all on all sequences in schema public from service_role;
revoke all on all functions in schema public from service_role;

-- 5. Enable RLS on all seven application tables. No user policies are added:
--    Supabase Auth is not used, so deny-by-default is intentional.
alter table public.users enable row level security;
alter table public.exams enable row level security;
alter table public.exercises enable row level security;
alter table public.official_corrections enable row level security;
alter table public.submissions enable row level security;
alter table public.ai_corrections enable row level security;
alter table public.chat_messages enable row level security;

-- 7. Grant schema usage only to the elevated backend client.
grant usage on schema public to service_role;

-- 8. Re-grant only the privileges required by the current backend code.
--    No TRUNCATE / TRIGGER / REFERENCES / ALL anywhere.
grant select, insert on public.users to service_role;
grant select, insert, update, delete on public.exams to service_role;
grant select, insert, update, delete on public.exercises to service_role;
grant select, insert, update on public.official_corrections to service_role;
grant select, insert, update on public.submissions to service_role;
grant select, insert on public.ai_corrections to service_role;
grant select, insert on public.chat_messages to service_role;

-- 9. Revoke automatic privileges for FUTURE objects created by postgres so
--    every new object needs an explicit privilege decision in the migration
--    that creates it.
alter default privileges for role postgres in schema public
  revoke all on tables from public, anon, authenticated, service_role;
alter default privileges for role postgres in schema public
  revoke all on sequences from public, anon, authenticated, service_role;
alter default privileges for role postgres in schema public
  revoke all on functions from public, anon, authenticated, service_role;

-- 9b. The same for supabase_admin, guarded: altering those defaults requires
--     membership in supabase_admin, which the migration executor (postgres)
--     does not hold in this project. When membership is absent the block is
--     skipped with a notice; supabase_admin does not create public-schema
--     objects for this application, so the effective risk is nil.
do $$
begin
  if exists (
    select 1
    from pg_auth_members m
    join pg_roles parent on parent.oid = m.roleid
    where parent.rolname = 'supabase_admin'
      and m.member = (select oid from pg_roles where rolname = current_user)
  ) then
    execute 'alter default privileges for role supabase_admin in schema public revoke all on tables from public, anon, authenticated, service_role';
    execute 'alter default privileges for role supabase_admin in schema public revoke all on sequences from public, anon, authenticated, service_role';
    execute 'alter default privileges for role supabase_admin in schema public revoke all on functions from public, anon, authenticated, service_role';
  else
    raise notice 'supabase_admin default privileges left unchanged: migration executor is not a member of supabase_admin';
  end if;
end $$;

-- 10/11/12. Policy notes for future migrations:
--   - Every future object must receive an explicit grant in the same
--     migration that creates it (service_role gets only what it needs).
--   - Do not modify auth, storage, realtime, graphql, or extension-managed
--     schemas.
--   - Do not add SECURITY DEFINER functions as a workaround; future
--     functions must use a fixed empty search_path, explicit grants, and
--     SECURITY INVOKER unless a separately reviewed use case proves otherwise.
