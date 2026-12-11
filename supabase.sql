-- Lada cu discografii: tabelele pentru progres și feedback.
-- Rulează tot fișierul o singură dată în Supabase: SQL Editor -> New query -> lipește -> Run.

-- 1) Progresul fiecărui cont (un rând per utilizator)
create table if not exists public.progress (
  user_id    uuid primary key references auth.users (id) on delete cascade,
  data       jsonb not null default '{}'::jsonb,
  updated_at timestamptz not null default now()
);
alter table public.progress enable row level security;

drop policy if exists "progres: citesc doar al meu"   on public.progress;
drop policy if exists "progres: creez doar al meu"    on public.progress;
drop policy if exists "progres: modific doar al meu"  on public.progress;
drop policy if exists "progres: șterg doar al meu"    on public.progress;
create policy "progres: citesc doar al meu"  on public.progress for select to authenticated using ((select auth.uid()) = user_id);
create policy "progres: creez doar al meu"   on public.progress for insert to authenticated with check ((select auth.uid()) = user_id);
create policy "progres: modific doar al meu" on public.progress for update to authenticated using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);
create policy "progres: șterg doar al meu"   on public.progress for delete to authenticated using ((select auth.uid()) = user_id);
grant select, insert, update, delete on public.progress to authenticated;

-- 2) Feedback trimis de pe site (îl citești tu din Table Editor -> feedback)
create table if not exists public.feedback (
  id         bigint generated always as identity primary key,
  user_id    uuid references auth.users (id) on delete set null default auth.uid(),
  who        text,
  item_id    text,
  item       text,
  artist     text,
  type       text,
  message    text not null check (char_length(message) between 1 and 4000),
  page       text,
  created_at timestamptz not null default now()
);
alter table public.feedback enable row level security;
drop policy if exists "feedback: trimit doar în numele meu" on public.feedback;
drop policy if exists "feedback: îl văd doar pe al meu"     on public.feedback;
create policy "feedback: trimit doar în numele meu" on public.feedback for insert to authenticated with check ((select auth.uid()) = user_id);
create policy "feedback: îl văd doar pe al meu"     on public.feedback for select to authenticated using ((select auth.uid()) = user_id);
grant select, insert on public.feedback to authenticated;
