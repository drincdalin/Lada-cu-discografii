-- Lada cu discografii · Confidențialitate: „Ce ascultă lumea” respectă setarea de activitate
-- Rulează DUPĂ supabase-extra.sql. Supabase -> SQL Editor -> New query -> lipește -> Run.
-- Se poate rula din nou fără probleme.
-- Ce schimbă:
--   1) cine are „Activitate” pe „Doar eu” nu mai e numărat nici în topul anonim „Ce ascultă lumea”;
--   2) „Șterge-mi contul” scoate și numele de pe feedback-ul trimis (înainte rămânea în coloana „who”).

-- 1) Topul anonim al săptămânii
create or replace function public.top_week() returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', k, 'n', n) order by n desc, k), '[]'::jsonb) from (
    select e.k, count(distinct pr.user_id) as n
    from public.progress pr
    join public.profiles p on p.id = pr.user_id
                          and not p.banned
                          and coalesce(p.privacy->>'activity', 'friends') <> 'private'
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

-- 2) Ștergerea contului: feedback-ul rămâne (ca să pot repara greșelile raportate), dar fără nume și fără cont
create or replace function public.delete_my_account() returns void
language plpgsql security definer set search_path = public as $$
declare me uuid := auth.uid();
begin
  if me is null then raise exception 'Nu ești logat'; end if;
  update public.feedback set who = null where user_id = me;
  delete from public.friendships where me in (requester, addressee);
  delete from public.progress where user_id = me;
  delete from public.profiles where id = me;
  delete from auth.users where id = me;
end $$;
revoke execute on function public.delete_my_account() from anon;
grant execute on function public.delete_my_account() to authenticated;

-- Verificare: ar trebui să vezi o listă (poate goală, dacă nu sunt 3 oameni pe același album).
select public.top_week();
