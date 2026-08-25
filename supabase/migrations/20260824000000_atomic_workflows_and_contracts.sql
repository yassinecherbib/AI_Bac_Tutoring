-- TuniBAC P0/P1 workflow hardening.
-- Apply before deploying the corresponding API release.

create unique index if not exists exams_year_session_section_unique
  on public.exams (year, session, section);
create unique index if not exists exercises_exam_number_unique
  on public.exercises (exam_id, exercise_number);

alter table public.exercises
  add constraint exercises_number_positive check (exercise_number > 0),
  add constraint exercises_max_points_positive check (max_points > 0),
  add constraint exercises_question_text_nonempty check (length(trim(question_text)) > 0);

alter table public.submissions add column if not exists client_request_id text;
create unique index if not exists submissions_user_request_unique
  on public.submissions (user_id, client_request_id)
  where client_request_id is not null;

alter table public.chat_messages add column if not exists turn_id text;
create unique index if not exists chat_messages_turn_role_unique
  on public.chat_messages (correction_id, user_id, turn_id, role)
  where turn_id is not null;

create table if not exists public.ai_operations (
  id text primary key default (gen_random_uuid())::text,
  user_id text not null references public.users(id) on delete cascade,
  operation_type text not null check (operation_type in ('SUBMISSION', 'CHAT', 'PRACTICE')),
  client_request_id text not null,
  status text not null check (status in ('PENDING', 'SUCCEEDED', 'FAILED')) default 'PENDING',
  resource_id text,
  started_at timestamptz not null default now(),
  completed_at timestamptz,
  unique (user_id, operation_type, client_request_id)
);
create index if not exists ai_operations_user_started_idx on public.ai_operations (user_id, started_at desc);
create index if not exists ai_operations_user_status_idx on public.ai_operations (user_id, status);
alter table public.ai_operations enable row level security;
revoke all on public.ai_operations from public, anon, authenticated;
grant select, insert, update, delete on public.ai_operations to service_role;

create table if not exists public.rate_limit_buckets (
  bucket_key text primary key,
  window_started_at timestamptz not null,
  hit_count integer not null check (hit_count >= 0),
  expires_at timestamptz not null
);
create index if not exists rate_limit_buckets_expires_idx on public.rate_limit_buckets (expires_at);
alter table public.rate_limit_buckets enable row level security;
revoke all on public.rate_limit_buckets from public, anon, authenticated;
grant select, insert, update, delete on public.rate_limit_buckets to service_role;

create or replace function public.rotate_refresh_session(
  p_token_hash text,
  p_successor_token_hash text,
  p_successor_expires_at timestamptz
) returns table(user_id text, successor_created boolean, reuse_detected boolean)
language plpgsql
security invoker
set search_path = public
as $$
declare
  current_session public.refresh_sessions%rowtype;
  successor_id text;
begin
  select * into current_session
  from public.refresh_sessions
  where token_hash = p_token_hash
  for update;

  if not found then
    return query select null::text, false, false;
    return;
  end if;

  if current_session.revoked_at is not null or current_session.expires_at <= now() then
    update public.refresh_sessions
      set revoked_at = coalesce(revoked_at, now())
      where family_id = current_session.family_id and revoked_at is null;
    return query select null::text, false, true;
    return;
  end if;

  insert into public.refresh_sessions (user_id, token_hash, family_id, expires_at)
  values (current_session.user_id, p_successor_token_hash, current_session.family_id, p_successor_expires_at)
  returning id into successor_id;

  update public.refresh_sessions
    set revoked_at = now(), replaced_by_id = successor_id
    where id = current_session.id and revoked_at is null;

  return query select current_session.user_id, true, false;
end;
$$;

create or replace function public.finalize_submission(
  p_submission_id text,
  p_correction jsonb
) returns jsonb
language plpgsql
security invoker
set search_path = public
as $$
declare
  correction_row public.ai_corrections%rowtype;
begin
  update public.submissions
    set status = 'CORRECTED'
    where id = p_submission_id and status = 'PENDING';
  if not found then
    raise exception 'submission is not pending' using errcode = 'P0001';
  end if;

  insert into public.ai_corrections (
    submission_id, step_correct, step_break, step_why_wrong, step_principle,
    step_solution, step_recap, language, detected_errors, missing_concepts,
    prerequisite_topics, score_estimate, model_used
  ) values (
    p_submission_id,
    coalesce(p_correction->>'step_correct', ''), coalesce(p_correction->>'step_break', ''),
    coalesce(p_correction->>'step_why_wrong', ''), coalesce(p_correction->>'step_principle', ''),
    coalesce(p_correction->>'step_solution', ''), coalesce(p_correction->>'step_recap', ''),
    coalesce((p_correction->>'language')::public.lang, 'FR'::public.lang),
    coalesce(p_correction->'detected_errors', '[]'::jsonb),
    coalesce(p_correction->'missing_concepts', '[]'::jsonb),
    coalesce(p_correction->'prerequisite_topics', '[]'::jsonb),
    (p_correction->>'score_estimate')::double precision,
    p_correction->>'model_used'
  ) returning * into correction_row;

  return to_jsonb(correction_row);
end;
$$;

create or replace function public.fail_submission(p_submission_id text)
returns boolean
language sql
security invoker
set search_path = public
as $$
  with updated as (
    update public.submissions
    set status = 'FAILED'
    where id = p_submission_id and status = 'PENDING'
    returning 1
  ) select exists(select 1 from updated);
$$;

create or replace function public.append_chat_turn(
  p_correction_id text,
  p_user_id text,
  p_turn_id text,
  p_user_content text,
  p_assistant_content text
) returns jsonb
language plpgsql
security invoker
set search_path = public
as $$
declare
  existing_assistant public.chat_messages%rowtype;
  assistant_row public.chat_messages%rowtype;
begin
  select * into existing_assistant from public.chat_messages
  where correction_id = p_correction_id and user_id = p_user_id
    and turn_id = p_turn_id and role = 'ASSISTANT';
  if found then
    return to_jsonb(existing_assistant);
  end if;

  insert into public.chat_messages (correction_id, user_id, turn_id, role, content)
  values (p_correction_id, p_user_id, p_turn_id, 'USER', p_user_content)
  on conflict (correction_id, user_id, turn_id, role) where turn_id is not null do nothing;
  select * into existing_assistant from public.chat_messages
  where correction_id = p_correction_id and user_id = p_user_id
    and turn_id = p_turn_id and role = 'ASSISTANT';
  if found then
    return to_jsonb(existing_assistant);
  end if;
  insert into public.chat_messages (correction_id, user_id, turn_id, role, content)
  values (p_correction_id, p_user_id, p_turn_id, 'ASSISTANT', p_assistant_content)
  on conflict (correction_id, user_id, turn_id, role) where turn_id is not null do nothing
  returning * into assistant_row;
  if assistant_row.id is null then
    select * into assistant_row from public.chat_messages
    where correction_id = p_correction_id and user_id = p_user_id
      and turn_id = p_turn_id and role = 'ASSISTANT';
  end if;
  return to_jsonb(assistant_row);
end;
$$;

create or replace function public.create_exercise_with_correction(
  p_exercise jsonb,
  p_correction jsonb default null
) returns jsonb
language plpgsql
security invoker
set search_path = public
as $$
declare
  exercise_row public.exercises%rowtype;
begin
  insert into public.exercises (
    exam_id, exercise_number, title, topic, question_text, question_image_url, max_points
  ) values (
    p_exercise->>'exam_id', (p_exercise->>'exercise_number')::integer,
    p_exercise->>'title', p_exercise->>'topic', p_exercise->>'question_text',
    p_exercise->>'question_image_url', (p_exercise->>'max_points')::double precision
  ) returning * into exercise_row;

  if p_correction is not null then
    insert into public.official_corrections (exercise_id, content, key_steps, key_concepts)
    values (
      exercise_row.id, p_correction->>'content',
      coalesce(p_correction->'key_steps', '[]'::jsonb),
      coalesce(p_correction->'key_concepts', '[]'::jsonb)
    );
  end if;
  return to_jsonb(exercise_row);
end;
$$;

revoke all on function public.rotate_refresh_session(text, text, timestamptz) from public, anon, authenticated;
revoke all on function public.finalize_submission(text, jsonb) from public, anon, authenticated;
revoke all on function public.fail_submission(text) from public, anon, authenticated;
revoke all on function public.append_chat_turn(text, text, text, text, text) from public, anon, authenticated;
revoke all on function public.create_exercise_with_correction(jsonb, jsonb) from public, anon, authenticated;
grant execute on function public.rotate_refresh_session(text, text, timestamptz) to service_role;
grant execute on function public.finalize_submission(text, jsonb) to service_role;
grant execute on function public.fail_submission(text) to service_role;
grant execute on function public.append_chat_turn(text, text, text, text, text) to service_role;
grant execute on function public.create_exercise_with_correction(jsonb, jsonb) to service_role;
