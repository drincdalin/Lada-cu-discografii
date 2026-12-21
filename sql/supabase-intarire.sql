-- Lada cu discografii · Întărire după auditul de securitate (21 decembrie 2026)
-- Rulează DUPĂ toate celelalte fișiere SQL. Supabase -> SQL Editor -> New query -> lipește tot -> Run.
-- Se poate rula din nou fără probleme. Nu șterge și nu modifică date.

-- 1) Poza de profil poate fi doar fișierul propriu din bucket-ul „avatars” (nu un link din altă parte)
alter table public.profiles drop constraint if exists profiles_avatar_propriu;
alter table public.profiles add constraint profiles_avatar_propriu check (
  avatar_url is null or avatar_url ~ ('^https://bjonpwvdsbbpetfzuilc\.supabase\.co/storage/v1/object/public/avatars/' || id::text || '/avatar(\?v=[0-9]{1,16})?$'));

-- 2) Username-urile rezervate sunt blocate și în baza de date, nu doar în site
alter table public.profiles drop constraint if exists profiles_username_rezervat;
alter table public.profiles add constraint profiles_username_rezervat check (username not in (
  'admin','admini','administrator','root','lada','discografie','discografii','api','u','null','undefined','support','suport',
  'help','login','settings','setari','profil','founder','moderator','contact','noreply'));

-- 3) Progresul unui cont are o limită de mărime (toată discografia bifată are sub 1 MB)
alter table public.progress drop constraint if exists progress_marime;
alter table public.progress add constraint progress_marime check (octet_length(data::text) <= 3000000);

-- 4) Un singur fișier de poză per cont
drop policy if exists "avatar: urc doar în folderul meu"        on storage.objects;
drop policy if exists "avatar: înlocuiesc doar în folderul meu" on storage.objects;
create policy "avatar: urc doar în folderul meu" on storage.objects for insert to authenticated
  with check (bucket_id = 'avatars' and name = (select auth.uid())::text || '/avatar'
              and not exists (select 1 from public.profiles where id = (select auth.uid()) and banned));
create policy "avatar: înlocuiesc doar în folderul meu" on storage.objects for update to authenticated
  using (bucket_id = 'avatars' and name = (select auth.uid())::text || '/avatar')
  with check (bucket_id = 'avatars' and name = (select auth.uid())::text || '/avatar'
              and not exists (select 1 from public.profiles where id = (select auth.uid()) and banned));

-- 5) Feed-ul nu se mai strică și nu mai trimite text în locul numerelor, dacă un cont are date greșite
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
                 'ts', case when jsonb_typeof(v->'ts') = 'number' then v->'ts' end,
                 'd',  case when jsonb_typeof(v->'date') = 'string' then to_jsonb(left(v->>'date', 10)) end,
                 'k',  case when p.ss and jsonb_typeof(v->'kept')  = 'number' then v->'kept'  end,
                 't',  case when p.ss and jsonb_typeof(v->'total') = 'number' then v->'total' end))), '{}'::jsonb)
        from jsonb_each(case when jsonb_typeof(p.d->'checks') = 'object' then p.d->'checks' else '{}'::jsonb end) as e(k, v)
        where v->'done' = 'true'::jsonb
          and (p.sp or (p.sa and case when jsonb_typeof(v->'ts') = 'number' then (v->>'ts')::numeric else 0 end
                                 > extract(epoch from now()) * 1000 - 30::bigint * 86400000))),
      'tiers', case when p.ss then coalesce(p.d->'tiers', '{}'::jsonb) else null end
    )), '[]'::jsonb)
  from ppl p
  where p.sp or p.sa;
$$;

-- 6) La fel pentru „Ce ascultă lumea”
create or replace function public.top_week() returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', k, 'n', n) order by n desc, k), '[]'::jsonb) from (
    select e.k, count(distinct pr.user_id) as n
    from public.progress pr
    join public.profiles p on p.id = pr.user_id
                          and not p.banned
                          and coalesce(p.privacy->>'activity', 'friends') <> 'private'
    cross join lateral jsonb_each(case when jsonb_typeof(pr.data->'checks') = 'object' then pr.data->'checks' else '{}'::jsonb end) as e(k, v)
    where position('-p-' in e.k) > 0
      and e.v->'done' = 'true'::jsonb
      and case when jsonb_typeof(e.v->'ts') = 'number' then (e.v->>'ts')::numeric else 0 end > extract(epoch from now()) * 1000 - 7::bigint * 86400000
    group by e.k
    having count(distinct pr.user_id) >= 3
    order by n desc
    limit 12) t;
$$;

-- Verificare: ambele trebuie să răspundă fără eroare.
select public.top_week() as top, public.friends_feed() as feed;
