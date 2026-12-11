-- Lada cu discografii · Faza 1: profiluri, poze de profil, confidențialitate, ban
-- Rulează tot fișierul o singură dată: Supabase -> SQL Editor -> New query -> lipește -> Run.
-- Se poate rula din nou fără probleme (nu șterge date).

-- 1) Administratori (cei care pot da ban). Primul cont creat pe site devine admin.
create table if not exists public.admins (
  user_id uuid primary key references auth.users (id) on delete cascade
);
alter table public.admins enable row level security;
insert into public.admins (user_id)
  select id from auth.users order by created_at asc limit 1
  on conflict do nothing;

create or replace function public.is_admin() returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from public.admins where user_id = auth.uid());
$$;
grant execute on function public.is_admin() to anon, authenticated;

-- 2) Profiluri
create table if not exists public.profiles (
  id           uuid primary key references auth.users (id) on delete cascade,
  username     text not null check (username ~ '^[a-z0-9_.]{3,20}$'),
  display_name text not null check (char_length(display_name) between 1 and 40),
  avatar_url   text check (avatar_url is null or char_length(avatar_url) < 500),
  bio          text check (bio is null or char_length(bio) <= 160),
  privacy      jsonb not null default '{"progress":"friends","tiers":"friends","activity":"friends","notes":"private"}'::jsonb,
  banned       boolean not null default false,
  created_at   timestamptz not null default now(),
  updated_at   timestamptz not null default now()
);
create unique index if not exists profiles_username_lower on public.profiles (lower(username));
alter table public.profiles enable row level security;

drop policy if exists "profil: îl vede oricine (fără ban)" on public.profiles;
drop policy if exists "profil: îl creez doar pe al meu"    on public.profiles;
drop policy if exists "profil: îl modific doar pe al meu"  on public.profiles;
create policy "profil: îl vede oricine (fără ban)" on public.profiles for select to anon, authenticated
  using (not banned or id = (select auth.uid()) or public.is_admin());
create policy "profil: îl creez doar pe al meu" on public.profiles for insert to authenticated
  with check (id = (select auth.uid()));
create policy "profil: îl modific doar pe al meu" on public.profiles for update to authenticated
  using (id = (select auth.uid()) and not banned) with check (id = (select auth.uid()));

-- coloana "banned" nu o poate schimba nimeni din site, doar funcția de admin de mai jos
revoke insert, update on public.profiles from anon, authenticated;
grant select on public.profiles to anon, authenticated;
grant insert (id, username, display_name, avatar_url, bio, privacy) on public.profiles to authenticated;
grant update (username, display_name, avatar_url, bio, privacy, updated_at) on public.profiles to authenticated;

-- 3) Cine ce vede. Acum: tu sau „public”. În faza 2 se adaugă și „doar prietenii”.
create or replace function public.can_see(owner uuid, lvl text) returns boolean
language sql stable security definer set search_path = public as $$
  select owner = auth.uid() or coalesce(lvl, 'friends') = 'public';
$$;

-- 4) Ce vede cineva când deschide /u/username (progresul nu se citește niciodată direct)
create or replace function public.profile_view(uname text) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare
  p public.profiles; d jsonb; r jsonb; pv jsonb; see_scores boolean; see_notes boolean;
begin
  select * into p from public.profiles where lower(username) = lower(uname);
  if not found then return null; end if;
  if p.banned and p.id is distinct from auth.uid() and not public.is_admin() then return null; end if;
  pv := p.privacy;
  r := jsonb_build_object('id', p.id, 'username', p.username, 'name', p.display_name, 'avatar', p.avatar_url,
       'bio', p.bio, 'since', p.created_at, 'me', p.id = auth.uid(), 'banned', p.banned,
       'privacy', case when p.id = auth.uid() then pv else null end,
       'can', jsonb_build_object('progress', public.can_see(p.id, pv->>'progress'), 'tiers', public.can_see(p.id, pv->>'tiers'),
                                 'activity', public.can_see(p.id, pv->>'activity'), 'notes', public.can_see(p.id, pv->>'notes')));
  select data into d from public.progress where user_id = p.id;
  if d is null then return r; end if;
  see_scores := public.can_see(p.id, pv->>'tiers');
  see_notes  := public.can_see(p.id, pv->>'notes');
  if public.can_see(p.id, pv->>'progress') then
    r := r || jsonb_build_object(
      'checks', (select coalesce(jsonb_object_agg(k,
                   case when see_scores and see_notes then v
                        when see_scores then v - 'note'
                        when see_notes then v - 'kept' - 'total' - 'hearts'
                        else v - 'note' - 'kept' - 'total' - 'hearts' end), '{}'::jsonb)
                 from jsonb_each(coalesce(d->'checks', '{}'::jsonb)) as e(k, v)),
      'unl', coalesce(d->'unl', '{}'::jsonb), 'blind', coalesce(d->'blind', '{}'::jsonb), 'meta', coalesce(d->'meta', '{}'::jsonb));
  end if;
  if see_scores then r := r || jsonb_build_object('tiers', coalesce(d->'tiers', '{}'::jsonb)); end if;
  return r;
end $$;
grant execute on function public.profile_view(text) to anon, authenticated;

-- 5) Ban (doar adminii)
create or replace function public.admin_ban(uname text, ban boolean) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not public.is_admin() then raise exception 'Doar adminii pot da ban'; end if;
  update public.profiles set banned = ban, avatar_url = case when ban then null else avatar_url end
   where lower(username) = lower(uname);
end $$;
grant execute on function public.admin_ban(text, boolean) to authenticated;

-- 6) Pozele de profil: bucket public „avatars”, maxim 1 MB, doar imagini
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('avatars', 'avatars', true, 1048576, array['image/webp', 'image/jpeg', 'image/png'])
on conflict (id) do update set public = true, file_size_limit = 1048576, allowed_mime_types = array['image/webp', 'image/jpeg', 'image/png'];

drop policy if exists "avatar: văd fișierele mele"            on storage.objects;
drop policy if exists "avatar: urc doar în folderul meu"      on storage.objects;
drop policy if exists "avatar: înlocuiesc doar în folderul meu" on storage.objects;
drop policy if exists "avatar: șterg al meu sau admin"         on storage.objects;
create policy "avatar: văd fișierele mele" on storage.objects for select to authenticated
  using (bucket_id = 'avatars' and (storage.foldername(name))[1] = (select auth.uid())::text);
create policy "avatar: urc doar în folderul meu" on storage.objects for insert to authenticated
  with check (bucket_id = 'avatars' and (storage.foldername(name))[1] = (select auth.uid())::text
              and not exists (select 1 from public.profiles where id = (select auth.uid()) and banned));
create policy "avatar: înlocuiesc doar în folderul meu" on storage.objects for update to authenticated
  using (bucket_id = 'avatars' and (storage.foldername(name))[1] = (select auth.uid())::text)
  with check (bucket_id = 'avatars' and (storage.foldername(name))[1] = (select auth.uid())::text);
create policy "avatar: șterg al meu sau admin" on storage.objects for delete to authenticated
  using (bucket_id = 'avatars' and ((storage.foldername(name))[1] = (select auth.uid())::text or public.is_admin()));
