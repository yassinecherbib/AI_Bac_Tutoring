-- Keep foreign-key lookups bounded as authentication and admin activity grows.
create index if not exists refresh_sessions_replaced_by_id_idx
  on public.refresh_sessions (replaced_by_id);

create index if not exists exams_created_by_id_idx
  on public.exams (created_by_id);

create index if not exists chat_messages_user_id_idx
  on public.chat_messages (user_id);
