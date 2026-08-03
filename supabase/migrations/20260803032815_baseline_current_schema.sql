-- TuniBAC AI — baseline schema snapshot
-- Captured from Supabase project AI_Bac_Tutoring on 2026-08-03.
--
-- This migration records structure only. It does not copy rows, credentials,
-- Supabase-managed schemas, or the current broad API grants. The live project
-- currently has RLS disabled; that state is intentionally left for the
-- follow-up security migration rather than silently encoding unsafe grants here.

create extension if not exists pgcrypto with schema extensions;

do $$
begin
  if not exists (select 1 from pg_type where typnamespace = 'public'::regnamespace and typname = 'exam_session') then
    create type public.exam_session as enum ('PRINCIPALE', 'CONTROLE');
  end if;
  if not exists (select 1 from pg_type where typnamespace = 'public'::regnamespace and typname = 'lang') then
    create type public.lang as enum ('FR', 'DZ');
  end if;
  if not exists (select 1 from pg_type where typnamespace = 'public'::regnamespace and typname = 'message_role') then
    create type public.message_role as enum ('USER', 'ASSISTANT');
  end if;
  if not exists (select 1 from pg_type where typnamespace = 'public'::regnamespace and typname = 'submission_status') then
    create type public.submission_status as enum ('PENDING', 'CORRECTED', 'FAILED');
  end if;
  if not exists (select 1 from pg_type where typnamespace = 'public'::regnamespace and typname = 'user_role') then
    create type public.user_role as enum ('STUDENT', 'ADMIN');
  end if;
end
$$;

create table if not exists public.users (
  id text primary key default (gen_random_uuid())::text,
  email text not null unique,
  password_hash text not null,
  full_name text not null,
  role public.user_role default 'STUDENT'::public.user_role,
  preferred_lang public.lang default 'FR'::public.lang,
  created_at timestamptz default now(),
  updated_at timestamptz default now()
);

create table if not exists public.exams (
  id text primary key default (gen_random_uuid())::text,
  year integer not null,
  session public.exam_session default 'PRINCIPALE'::public.exam_session,
  pdf_url text,
  description text,
  created_at timestamptz default now(),
  created_by_id text not null references public.users(id),
  section text default 'Technique'::text
);

create table if not exists public.exercises (
  id text primary key default (gen_random_uuid())::text,
  exam_id text not null references public.exams(id) on delete cascade,
  exercise_number integer not null,
  title text,
  topic text not null,
  question_text text not null,
  question_image_url text,
  max_points double precision not null,
  created_at timestamptz default now()
);

create table if not exists public.official_corrections (
  id text primary key default (gen_random_uuid())::text,
  exercise_id text not null unique references public.exercises(id) on delete cascade,
  content text not null,
  key_steps jsonb,
  key_concepts jsonb,
  created_at timestamptz default now(),
  updated_at timestamptz default now()
);

create table if not exists public.submissions (
  id text primary key default (gen_random_uuid())::text,
  user_id text not null references public.users(id),
  exercise_id text not null references public.exercises(id),
  answer_text text not null,
  status public.submission_status default 'PENDING'::public.submission_status,
  submitted_at timestamptz default now()
);

create table if not exists public.ai_corrections (
  id text primary key default (gen_random_uuid())::text,
  submission_id text not null unique references public.submissions(id) on delete cascade,
  step_correct text not null,
  step_break text not null,
  step_why_wrong text not null,
  step_principle text not null,
  step_solution text not null,
  step_recap text not null,
  language public.lang default 'FR'::public.lang,
  detected_errors jsonb,
  missing_concepts jsonb,
  prerequisite_topics jsonb,
  score_estimate double precision,
  raw_ai_response text,
  tokens_used integer,
  model_used text,
  created_at timestamptz default now()
);

create table if not exists public.chat_messages (
  id text primary key default (gen_random_uuid())::text,
  correction_id text not null references public.ai_corrections(id) on delete cascade,
  user_id text not null references public.users(id),
  role public.message_role not null,
  content text not null,
  created_at timestamptz default now()
);

create index if not exists idx_chat_messages_correction_id
  on public.chat_messages (correction_id);

create index if not exists idx_exercises_exam_id
  on public.exercises (exam_id);

create index if not exists idx_exercises_topic
  on public.exercises (topic);

create index if not exists idx_submissions_exercise_id
  on public.submissions (exercise_id);

create index if not exists idx_submissions_user_id
  on public.submissions (user_id);

