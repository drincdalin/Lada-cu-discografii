-- Lada cu discografii · Faza 2: prieteni (cereri, acceptare, „doar prietenii”)
-- Rulează DUPĂ supabase-profiluri.sql. Supabase -> SQL Editor -> New query -> lipește -> Run.
-- Se poate rula din nou fără probleme.

-- 1) Prieteniile: o cerere = un rând; când e acceptată, status devine 'accepted'
create table if not exists public.friendships (
  id          bigint generated always as identity primary key,
  requester   uuid not null references auth.users (id) on delete cascade,
  addressee   uuid not null references auth.users (id) on delete cascade,
  status      text not null default 'pending' check (status in ('pending', 'accepted')),
  created_at  timestamptz not null default now(),
  accepted_at timestamptz,
  check (requester <> addressee)
);
create unique index if not exists friendships_pair on public.friendships (least(requester, addressee), greatest(requester, addressee));
create index if not exists friendships_addr on public.friendships (addressee);
alter table public.friendships enable row level security;

-- numărul de cereri trimise și neacceptate (funcție separată, ca politica să nu se citească pe ea însăși)
create or replace function public.my_pending_out() returns int
language sql stable security definer set search_path = public as $$
  select count(*)::int from public.friendships where requester = auth.uid() and status = 'pending';
$$;

drop policy if exists "prieteni: văd ce mă privește"    on public.friendships;
drop policy if exists "prieteni: trimit cereri"          on public.friendships;
drop policy if exists "prieteni: accept cererile primite" on public.friendships;
drop policy if exists "prieteni: șterg / refuz / anulez"  on public.friendships;
create policy "prieteni: văd ce mă privește" on public.friendships for select to authenticated
  using ((select auth.uid()) in (requester, addressee));
create policy "prieteni: trimit cereri" on public.friendships for insert to authenticated
  with check (requester = (select auth.uid()) and status = 'pending'
    and exists (select 1 from public.profiles where id = addressee and not banned)
    and exists (select 1 from public.profiles where id = (select auth.uid()) and not banned)
    and public.my_pending_out() < 50);
create policy "prieteni: accept cererile primite" on public.friendships for update to authenticated
  using (addressee = (select auth.uid()) and status = 'pending')
  with check (addressee = (select auth.uid()) and status = 'accepted');
create policy "prieteni: șterg / refuz / anulez" on public.friendships for delete to authenticated
  using ((select auth.uid()) in (requester, addressee));

revoke insert, update on public.friendships from anon, authenticated;
grant select, delete on public.friendships to authenticated;
grant insert (requester, addressee) on public.friendships to authenticated;
grant update (status, accepted_at) on public.friendships to authenticated;

-- 2) Sunt prieteni?
create or replace function public.are_friends(a uuid, b uuid) returns boolean
language sql stable security definer set search_path = public as $$
  select a is not null and b is not null and exists (
    select 1 from public.friendships
    where status = 'accepted' and least(requester, addressee) = least(a, b) and greatest(requester, addressee) = greatest(a, b));
$$;

-- 3) „Doar prietenii” devine real
create or replace function public.can_see(owner uuid, lvl text) returns boolean
language sql stable security definer set search_path = public as $$
  select owner = auth.uid()
      or coalesce(lvl, 'friends') = 'public'
      or (coalesce(lvl, 'friends') = 'friends' and public.are_friends(owner, auth.uid()));
$$;

-- 4) Relația mea cu cineva: none / friends / out (am trimis) / in (am primit)
create or replace function public.friend_rel(other uuid) returns text
language sql stable security definer set search_path = public as $$
  select coalesce((
    select case when status = 'accepted' then 'friends' when requester = auth.uid() then 'out' else 'in' end
    from public.friendships
    where least(requester, addressee) = least(other, auth.uid()) and greatest(requester, addressee) = greatest(other, auth.uid())
  ), 'none');
$$;
grant execute on function public.friend_rel(uuid) to authenticated;

-- 5) Lista mea: prieteni + cereri primite + cereri trimise
create or replace function public.friends_list() returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object(
      'id', p.id, 'username', p.username, 'name', p.display_name, 'avatar', p.avatar_url,
      'rel', case when f.status = 'accepted' then 'friends' when f.requester = auth.uid() then 'out' else 'in' end,
      'at', coalesce(f.accepted_at, f.created_at)) order by coalesce(f.accepted_at, f.created_at) desc), '[]'::jsonb)
  from public.friendships f
  join public.profiles p on p.id = case when f.requester = auth.uid() then f.addressee else f.requester end
  where auth.uid() in (f.requester, f.addressee) and not p.banned;
$$;
grant execute on function public.friends_list() to authenticated;

-- 6) Căutare după username sau nume (maxim 20 de rezultate)
create or replace function public.search_profiles(q text) returns jsonb
language sql stable security definer set search_path = public as $$
  with t as (select lower(regexp_replace(trim(coalesce(q, '')), '[%_\\]', '', 'g')) as s)
  select coalesce(jsonb_agg(x), '[]'::jsonb) from (
    select jsonb_build_object('id', p.id, 'username', p.username, 'name', p.display_name, 'avatar', p.avatar_url, 'rel', public.friend_rel(p.id)) as x
    from public.profiles p, t
    where char_length(t.s) >= 2 and not p.banned and p.id <> auth.uid()
      and (p.username like ltrim(t.s, '@') || '%' or lower(p.display_name) like '%' || t.s || '%')
    order by (p.username like ltrim(t.s, '@') || '%') desc, p.username
    limit 20) r;
$$;
grant execute on function public.search_profiles(text) to authenticated;

-- 7) Profilul arată și relația cu cel care se uită (folosită pentru butonul „Adaugă prieten”)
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
       'rel', case when auth.uid() is null or p.id = auth.uid() then null else public.friend_rel(p.id) end,
       'friends', (select count(*) from public.friendships f where f.status = 'accepted' and p.id in (f.requester, f.addressee)),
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
