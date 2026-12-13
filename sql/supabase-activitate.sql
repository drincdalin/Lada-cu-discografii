-- Lada cu discografii · Fazele 3–4: feed de activitate și clasament între prieteni
-- Rulează DUPĂ supabase-prieteni.sql. Supabase -> SQL Editor -> New query -> lipește -> Run.
-- Nu creează tabele noi: citește progresul tău și al prietenilor, filtrat după setările fiecăruia.

create or replace function public.friends_feed() returns jsonb
language sql stable security definer set search_path = public as $$
  with me as (select auth.uid() as uid),
  ppl as (
    select p.*, pr.data as d,
           public.can_see(p.id, p.privacy->>'progress') as sp,
           public.can_see(p.id, p.privacy->>'activity') as sa,
           public.can_see(p.id, p.privacy->>'tiers')    as ss
    from public.profiles p
    join public.progress pr on pr.user_id = p.id, me
    where me.uid is not null and not p.banned
      and (p.id = me.uid or public.are_friends(p.id, me.uid))
  )
  select coalesce(jsonb_agg(jsonb_build_object(
      'id', p.id, 'username', p.username, 'name', p.display_name, 'avatar', p.avatar_url,
      'me', p.id = auth.uid(), 'prog', p.sp, 'act', p.sa, 'sc', p.ss,
      'checks', (
        select coalesce(jsonb_object_agg(k, jsonb_strip_nulls(jsonb_build_object(
                 'ts', v->'ts', 'd', v->'date',
                 'k', case when p.ss then v->'kept' end,
                 't', case when p.ss then v->'total' end))), '{}'::jsonb)
        from jsonb_each(coalesce(p.d->'checks', '{}'::jsonb)) as e(k, v)
        where coalesce((v->>'done')::boolean, false)
          and (p.sp or (p.sa and coalesce((v->>'ts')::bigint, 0) > (extract(epoch from now()) * 1000)::bigint - 30::bigint * 86400000))),
      'tiers', case when p.ss then coalesce(p.d->'tiers', '{}'::jsonb) else null end
    )), '[]'::jsonb)
  from ppl p
  where p.sp or p.sa;
$$;
grant execute on function public.friends_feed() to authenticated;
