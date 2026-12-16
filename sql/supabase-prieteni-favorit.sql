-- Lada cu discografii · lista de prieteni întoarce și artistul preferat (pentru „Preferatul lui …” la artiști)
-- Rulează DUPĂ supabase-profil-v2.sql. Supabase -> SQL Editor -> lipește tot -> Run. Se poate rula de mai multe ori.
-- Artistul preferat e oricum public (apare pe profil), deci nu se schimbă nimic la confidențialitate.
create or replace function public.friends_list() returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object(
      'id', p.id, 'username', p.username, 'tags', p.tags, 'verified', public.is_verified(p.id),
      'name', p.display_name, 'avatar', p.avatar_url, 'fav_artist', p.fav_artist, 'color', p.color,
      'rel', case when f.status = 'accepted' then 'friends' when f.requester = auth.uid() then 'out' else 'in' end,
      'sent', f.requester = auth.uid(),
      'at', coalesce(f.accepted_at, f.created_at)) order by coalesce(f.accepted_at, f.created_at) desc), '[]'::jsonb)
  from public.friendships f
  join public.profiles p on p.id = case when f.requester = auth.uid() then f.addressee else f.requester end
  where auth.uid() in (f.requester, f.addressee) and not p.banned;
$$;
grant execute on function public.friends_list() to authenticated;
