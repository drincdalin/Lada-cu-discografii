-- Lada cu discografii · Profil v2: culoare, artist și album preferat, Instagram
-- Rulează DUPĂ celelalte fișiere SQL (inclusiv supabase-confidentialitate.sql).
-- Supabase -> SQL Editor -> New query -> lipește tot -> Run. Se poate rula de mai multe ori fără probleme.

-- 1) Câmpuri noi pe profil (sunt publice, ca numele și bio-ul)
alter table public.profiles add column if not exists color text
  check (color is null or color ~ '^#[0-9a-f]{6}$');
alter table public.profiles add column if not exists fav_artist text
  check (fav_artist is null or fav_artist ~ '^[a-z0-9-]{1,40}$');
alter table public.profiles add column if not exists fav_album text
  check (fav_album is null or (char_length(fav_album) <= 160 and fav_album ~ '^[a-z0-9-]+$'));

grant insert (id, username, display_name, avatar_url, bio, privacy, color, fav_artist, fav_album) on public.profiles to authenticated;
grant update (username, display_name, avatar_url, bio, privacy, updated_at, color, fav_artist, fav_album) on public.profiles to authenticated;

-- 2) Instagram stă într-un tabel separat: tabelul profiles poate fi citit de oricine,
--    iar Instagram-ul îl vede doar cine are voie (setarea „Instagram” din Cine vede ce).
create table if not exists public.profile_social (
  user_id    uuid primary key references public.profiles (id) on delete cascade,
  instagram  text check (instagram is null or instagram ~ '^[a-z0-9._]{1,30}$'),
  updated_at timestamptz not null default now()
);
alter table public.profile_social enable row level security;
drop policy if exists "social: doar al meu" on public.profile_social;
create policy "social: doar al meu" on public.profile_social for all to authenticated
  using (user_id = (select auth.uid())) with check (user_id = (select auth.uid()));
revoke all on public.profile_social from anon;
grant select, insert, update, delete on public.profile_social to authenticated;

-- 3) profile_view: aceeași funcție ca înainte + câmpurile noi
create or replace function public.profile_view(uname text) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare
  p public.profiles; d jsonb; r jsonb; pv jsonb; see_scores boolean; see_notes boolean; ig text;
begin
  select * into p from public.profiles where lower(username) = lower(uname);
  if not found then return null; end if;
  if p.banned and p.id is distinct from auth.uid() and not public.is_admin() then return null; end if;
  pv := p.privacy;
  if public.can_see(p.id, coalesce(pv->>'insta', 'friends')) then
    select instagram into ig from public.profile_social where user_id = p.id;
  end if;
  r := jsonb_build_object('id', p.id, 'username', p.username, 'name', p.display_name, 'avatar', p.avatar_url,
       'bio', p.bio, 'since', p.created_at, 'tags', p.tags, 'verified', public.is_verified(p.id), 'me', p.id = auth.uid(), 'banned', p.banned,
       'color', p.color, 'fav_artist', p.fav_artist, 'fav_album', p.fav_album, 'instagram', ig,
       'rel', case when auth.uid() is null or p.id = auth.uid() then null else public.friend_rel(p.id) end,
       'friends', (select count(*) from public.friendships f where f.status = 'accepted' and p.id in (f.requester, f.addressee)),
       'privacy', case when p.id = auth.uid() then pv else null end,
       'can', jsonb_build_object('progress', public.can_see(p.id, pv->>'progress'), 'tiers', public.can_see(p.id, pv->>'tiers'),
                                 'activity', public.can_see(p.id, pv->>'activity'), 'notes', public.can_see(p.id, pv->>'notes'),
                                 'insta', public.can_see(p.id, coalesce(pv->>'insta', 'friends'))));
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

-- verificare: trebuie să apară câmpurile noi (color, fav_artist, fav_album, instagram)
select public.profile_view((select username from public.profiles limit 1)) ? 'fav_album' as ok;
