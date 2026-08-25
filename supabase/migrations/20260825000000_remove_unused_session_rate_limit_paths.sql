-- Remove abandoned server-side session and local rate-limit paths.
-- The original migrations remain immutable; this forward migration cleans up
-- objects they created after confirming the API never called them.

begin;

drop function if exists public.rotate_refresh_session(text, text, timestamptz);
drop table if exists public.refresh_sessions cascade;
drop table if exists public.rate_limit_buckets cascade;

commit;
