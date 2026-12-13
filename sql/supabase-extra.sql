-- Lada cu discografii · Extra: limită la username, ștergere cont, cereri acceptate, top general
-- Rulează DUPĂ celelalte fișiere SQL. Supabase -> SQL Editor -> New query -> lipește -> Run.

-- 1) Username-ul se poate schimba o dată la 30 de zile (prima schimbare e liberă)
alter table public.profiles add column if not exists username_changed_at timestamptz;
create or replace function public.username_limit() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if new.username is distinct from old.username then
    if old.username_changed_at is not null and old.username_changed_at > now() - interval '30 days' then
      raise exception 'USERNAME_LIMIT:%', to_char(old.username_changed_at + interval '30 days', 'YYYY-MM-DD');
    end if;
    new.username_changed_at := now();
  end if;
  return new;
end $$;
drop trigger if exists profiles_username_limit on public.profiles;
create trigger profiles_username_limit before update on public.profiles
  for each row execute function public.username_limit();

-- 2) „Șterge-mi contul”: șterge contul, profilul, progresul și prieteniile (feedback-ul rămâne, fără nume)
create or replace function public.delete_my_account() returns void
language plpgsql security definer set search_path = public as $$
declare me uuid := auth.uid();
begin
  if me is null then raise exception 'Nu ești logat'; end if;
  delete from public.friendships where me in (requester, addressee);
  delete from public.progress where user_id = me;
  delete from public.profiles where id = me;
  delete from auth.users where id = me;
end $$;
revoke execute on function public.delete_my_account() from anon;
grant execute on function public.delete_my_account() to authenticated;

-- 3) Lista de prieteni spune și cine a trimis cererea (pentru „X ți-a acceptat cererea”)
create or replace function public.friends_list() returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object(
      'id', p.id, 'username', p.username, 'tags', p.tags, 'verified', public.is_verified(p.id),
      'name', p.display_name, 'avatar', p.avatar_url,
      'rel', case when f.status = 'accepted' then 'friends' when f.requester = auth.uid() then 'out' else 'in' end,
      'sent', f.requester = auth.uid(),
      'at', coalesce(f.accepted_at, f.created_at)) order by coalesce(f.accepted_at, f.created_at) desc), '[]'::jsonb)
  from public.friendships f
  join public.profiles p on p.id = case when f.requester = auth.uid() then f.addressee else f.requester end
  where auth.uid() in (f.requester, f.addressee) and not p.banned;
$$;
grant execute on function public.friends_list() to authenticated;

-- 4) „Ce ascultă lumea”: doar numere, fără nume. Un album intră doar dacă l-au bifat minim 3 oameni în 7 zile.
create or replace function public.top_week() returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', k, 'n', n) order by n desc, k), '[]'::jsonb) from (
    select e.k, count(distinct pr.user_id) as n
    from public.progress pr
    join public.profiles p on p.id = pr.user_id and not p.banned
    cross join lateral jsonb_each(coalesce(pr.data->'checks', '{}'::jsonb)) as e(k, v)
    where position('-p-' in e.k) > 0
      and coalesce((e.v->>'done')::boolean, false)
      and coalesce((e.v->>'ts')::bigint, 0) > (extract(epoch from now()) * 1000)::bigint - 7::bigint * 86400000
    group by e.k
    having count(distinct pr.user_id) >= 3
    order by n desc
    limit 12) t;
$$;
grant execute on function public.top_week() to anon, authenticated;
