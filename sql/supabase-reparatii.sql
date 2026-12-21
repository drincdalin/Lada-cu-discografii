-- Lada cu discografii · Reparații după al doilea audit de securitate (21 decembrie 2026)
-- Rulează DUPĂ supabase-intarire.sql. Supabase -> SQL Editor -> New query -> lipește tot -> Run.
-- Se poate rula din nou fără probleme. Nu șterge și nu modifică date.
-- Dacă rulezi din nou un fișier SQL mai vechi, rulează-l și pe acesta după el.

-- 1) Activitatea privata: fara „cand”, nici in feed, nici pe profil
do $do$
declare f text;
begin
  f := pg_get_functiondef('public.friends_feed()'::regprocedure);
  f := replace(f, $a$case when jsonb_typeof(v->'ts') = 'number' then v->'ts' end$a$, $a$case when p.sa and jsonb_typeof(v->'ts') = 'number' then v->'ts' end$a$);
  f := replace(f, $a$case when jsonb_typeof(v->'date') = 'string'$a$, $a$case when p.sa and jsonb_typeof(v->'date') = 'string'$a$);
  if f not like '%p.sa and jsonb_typeof(v->''ts'')%' or f not like '%p.sa and jsonb_typeof(v->''date'')%' then raise exception 'friends_feed: textul nu se potriveste'; end if;
  execute f;
  f := pg_get_functiondef('public.profile_view(text)'::regprocedure);
  f := replace(f, $a$else v - 'note' - 'kept' - 'total' - 'hearts' end), '{}'::jsonb)$a$,
                  $a$else v - 'note' - 'kept' - 'total' - 'hearts' end
                   - case when public.can_see(p.id, pv->>'activity') then '{}'::text[] else array['ts', 'date'] end), '{}'::jsonb)$a$);
  -- zilele în care s-au deblocat insignele spun și ele „când”: rămâne insigna, cu o dată neutră
  f := replace(f, $a$'unl', coalesce(d->'unl', '{}'::jsonb)$a$,
                  $a$'unl', case when public.can_see(p.id, pv->>'activity') then coalesce(d->'unl', '{}'::jsonb)
                     else (select coalesce(jsonb_object_agg(u, '2000-01-01'), '{}'::jsonb) from jsonb_object_keys(case when jsonb_typeof(d->'unl') = 'object' then d->'unl' else '{}'::jsonb end) as u) end$a$);
  if f not like '%2000-01-01%' then raise exception 'profile_view: insignele nu se potrivesc'; end if;
  if f not like '%array[''ts'', ''date'']%' then raise exception 'profile_view: textul nu se potriveste'; end if;
  execute f;
end $do$;

-- 2) Adminul poate vedea (deci si sterge) pozele la ban
drop policy if exists "avatar: văd fișierele mele" on storage.objects;
create policy "avatar: văd fișierele mele" on storage.objects for select to authenticated
  using (bucket_id = 'avatars' and ((storage.foldername(name))[1] = (select auth.uid())::text or public.is_admin()));

-- 3) Limite de marime („not valid” = se aplica doar la randurile noi sau modificate)
alter table public.feedback drop constraint if exists feedback_marime;
alter table public.feedback add constraint feedback_marime check (
  coalesce(char_length(who), 0) <= 100 and coalesce(char_length(item_id), 0) <= 200 and coalesce(char_length(item), 0) <= 300
  and coalesce(char_length(artist), 0) <= 200 and coalesce(char_length(type), 0) <= 40 and coalesce(char_length(page), 0) <= 500) not valid;
alter table public.profiles drop constraint if exists profiles_privacy_marime;
alter table public.profiles add constraint profiles_privacy_marime check (
  jsonb_typeof(privacy) = 'object' and octet_length(privacy::text) <= 500) not valid;

-- 4) Dacă lipsește setarea pentru note, valoarea sigură e „Doar eu”
do $do$
declare f text;
begin
  f := pg_get_functiondef('public.profile_view(text)'::regprocedure);
  f := replace(f, $a$public.can_see(p.id, pv->>'notes')$a$, $a$public.can_see(p.id, coalesce(pv->>'notes', 'private'))$a$);
  if f not like '%coalesce(pv->>''notes'', ''private'')%' then raise exception 'profile_view: notele nu se potrivesc'; end if;
  execute f;
end $do$;

-- 5) Un cont suspendat nu scapă de ban ștergându-și contul (la cerere, îl ștergi tu din Supabase)
create or replace function public.delete_my_account() returns void
language plpgsql security definer set search_path = public as $$
declare me uuid := auth.uid();
begin
  if me is null then raise exception 'Nu ești logat'; end if;
  if exists (select 1 from public.profiles where id = me and banned) then
    raise exception 'Cont suspendat: scrie la contact@ladacudiscografii.com';
  end if;
  update public.feedback set who = null where user_id = me;
  delete from public.friendships where me in (requester, addressee);
  delete from public.progress where user_id = me;
  delete from public.profiles where id = me;
  delete from auth.users where id = me;
end $$;

-- Verificare: trebuie să apară „ok”.
select 'ok' as reparatii;
