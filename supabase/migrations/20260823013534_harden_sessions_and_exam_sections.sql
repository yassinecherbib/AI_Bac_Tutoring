-- TuniBAC runtime hardening: canonical sections and server-owned refresh sessions.
-- This migration is intentionally transactional. Unknown historical section values
-- abort the migration rather than silently changing an academic category.

do $$
begin
  if exists (
    select 1
    from public.exams
    where section is not null
      and upper(trim(section)) not in (
        'SI', 'SCIENCES DE L''INFORMATIQUE', 'SCIENCES DE L’INFORMATIQUE',
        'MATH', 'MATHÉMATIQUES', 'MATHEMATIQUES',
        'SC_EXP', 'SCIENCES', 'SCIENCES EXPÉRIMENTALES', 'SCIENCES EXPERIMENTALES',
        'TECH', 'TECHNIQUE', 'TECHNIQUES',
        'ECO_GEST', 'ECONOMIE ET GESTION', 'ÉCONOMIE ET GESTION',
        'LETTRES', 'SPORT'
      )
  ) then
    raise exception 'Unknown exams.section value found; normalize it before this migration.';
  end if;
end $$;

update public.exams
set section = case upper(trim(section))
  when 'SI' then 'SI'
  when 'SCIENCES DE L''INFORMATIQUE' then 'SI'
  when 'SCIENCES DE L’INFORMATIQUE' then 'SI'
  when 'MATH' then 'MATH'
  when 'MATHÉMATIQUES' then 'MATH'
  when 'MATHEMATIQUES' then 'MATH'
  when 'SC_EXP' then 'SC_EXP'
  when 'SCIENCES' then 'SC_EXP'
  when 'SCIENCES EXPÉRIMENTALES' then 'SC_EXP'
  when 'SCIENCES EXPERIMENTALES' then 'SC_EXP'
  when 'TECH' then 'TECH'
  when 'TECHNIQUE' then 'TECH'
  when 'TECHNIQUES' then 'TECH'
  when 'ECO_GEST' then 'ECO_GEST'
  when 'ECONOMIE ET GESTION' then 'ECO_GEST'
  when 'ÉCONOMIE ET GESTION' then 'ECO_GEST'
  when 'LETTRES' then 'LETTRES'
  when 'SPORT' then 'SPORT'
  else section
end;

alter table public.exams alter column section set default 'TECH';
alter table public.exams drop constraint if exists exams_section_code_check;
alter table public.exams add constraint exams_section_code_check
  check (section in ('SI', 'MATH', 'SC_EXP', 'TECH', 'ECO_GEST', 'LETTRES', 'SPORT'));

create unique index if not exists users_email_lower_unique on public.users (lower(email));

create table if not exists public.refresh_sessions (
  id text primary key default (gen_random_uuid())::text,
  user_id text not null references public.users(id) on delete cascade,
  token_hash text not null unique,
  family_id text not null,
  expires_at timestamptz not null,
  revoked_at timestamptz,
  replaced_by_id text references public.refresh_sessions(id),
  created_at timestamptz not null default now()
);

create index if not exists refresh_sessions_family_id_idx on public.refresh_sessions (family_id);
create index if not exists refresh_sessions_user_id_idx on public.refresh_sessions (user_id);
alter table public.refresh_sessions enable row level security;
revoke all on public.refresh_sessions from public, anon, authenticated;
grant select, insert, update, delete on public.refresh_sessions to service_role;
