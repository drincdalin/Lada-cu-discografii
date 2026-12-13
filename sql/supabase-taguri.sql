-- Lada cu discografii · Tag-uri pe profil: „Founder” și bifa „Verificat”
-- Rulează DUPĂ celelalte fișiere SQL. Supabase -> SQL Editor -> New query -> lipește -> Run.

-- 1) Tag-uri pe profil (nu le poate pune nimeni singur din site, doar din Supabase sau de un admin)
alter table public.profiles add column if not exists tags text[] not null default '{}';
update public.profiles set tags = array_append(tags, 'founder')
 where id in (select user_id from public.admins) and not ('founder' = any(tags));

-- 2) „Verificat” = și-a confirmat emailul (conturile Google sunt confirmate automat)
create or replace function public.is_verified(uid uuid) returns boolean
language sql stable security definer set search_path = public as $$
  select coalesce((select email_confirmed_at is not null from auth.users where id = uid), false);
$$;
grant execute on function public.is_verified(uuid) to anon, authenticated;

-- 3) Adminii pot da sau lua tag-uri din site. Din SQL Editor merge direct:
--    update public.profiles set tags = array_append(tags, 'og') where username = 'andrei';
create or replace function public.admin_tag(uname text, tag text, give boolean) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not public.is_admin() then raise exception 'Doar adminii pot da tag-uri'; end if;
  update public.profiles set tags = case when give then array(select distinct unnest(tags || array[tag])) else array_remove(tags, tag) end
   where lower(username) = lower(uname);
end $$;
grant execute on function public.admin_tag(text, text, boolean) to authenticated;

-- 4) Profilul, lista de prieteni și căutarea trimit acum și tag-urile + bifa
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
       'bio', p.bio, 'since', p.created_at, 'tags', p.tags, 'verified', public.is_verified(p.id), 'me', p.id = auth.uid(), 'banned', p.banned,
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

create or replace function public.friends_list() returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object(
      'id', p.id, 'username', p.username, 'tags', p.tags, 'verified', public.is_verified(p.id), 'name', p.display_name, 'avatar', p.avatar_url,
      'rel', case when f.status = 'accepted' then 'friends' when f.requester = auth.uid() then 'out' else 'in' end,
      'at', coalesce(f.accepted_at, f.created_at)) order by coalesce(f.accepted_at, f.created_at) desc), '[]'::jsonb)
  from public.friendships f
  join public.profiles p on p.id = case when f.requester = auth.uid() then f.addressee else f.requester end
  where auth.uid() in (f.requester, f.addressee) and not p.banned;
$$;
grant execute on function public.friends_list() to authenticated;

create or replace function public.search_profiles(q text) returns jsonb
language sql stable security definer set search_path = public as $$
  with t as (select lower(regexp_replace(trim(coalesce(q, '')), '[%_\\]', '', 'g')) as s)
  select coalesce(jsonb_agg(x), '[]'::jsonb) from (
    select jsonb_build_object('id', p.id, 'username', p.username, 'tags', p.tags, 'verified', public.is_verified(p.id), 'name', p.display_name, 'avatar', p.avatar_url, 'rel', public.friend_rel(p.id)) as x
    from public.profiles p, t
    where char_length(t.s) >= 2 and not p.banned and p.id <> auth.uid()
      and (p.username like ltrim(t.s, '@') || '%' or lower(p.display_name) like '%' || t.s || '%')
    order by (p.username like ltrim(t.s, '@') || '%') desc, p.username
    limit 20) r;
$$;
grant execute on function public.search_profiles(text) to authenticated;
