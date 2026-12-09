-- Run once in the project's Supabase SQL editor. No public access to patients' data.
create table if not exists public.prenatal_participations (
  id text primary key,
  payload jsonb not null
);
alter table public.prenatal_participations enable row level security;
revoke all on public.prenatal_participations from anon, authenticated;
grant select, insert, update on public.prenatal_participations to service_role;
