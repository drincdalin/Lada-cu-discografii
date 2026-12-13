-- Lada cu discografii · Prieten automat cu fondatorul
-- Supabase -> SQL Editor -> New query -> lipește tot -> Run. Se poate rula din nou fără probleme.
-- Fondatorul = profilul cu tag-ul 'founder'. Oricine își face profil devine automat prieten cu el.
-- Prietenia se poate șterge oricând din aplicație (butonul de la Prieteni) și nu mai e adăugată la loc.

-- 1) La fiecare profil nou: prietenie acceptată cu fondatorul
create or replace function public.auto_friend_founder() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  insert into public.friendships (requester, addressee, status, accepted_at)
  select f.id, new.id, 'accepted', now()
    from public.profiles f
   where 'founder' = any(f.tags) and f.id <> new.id and not f.banned
  on conflict do nothing;
  return new;
end $$;

drop trigger if exists profiles_auto_friend_founder on public.profiles;
create trigger profiles_auto_friend_founder
  after insert on public.profiles
  for each row execute function public.auto_friend_founder();

-- 2) Conturile care există deja
--    a) cererile în așteptare dintre fondator și cineva devin acceptate
update public.friendships fr
   set status = 'accepted', accepted_at = coalesce(fr.accepted_at, now())
  from public.profiles f
 where 'founder' = any(f.tags) and fr.status = 'pending'
   and f.id in (fr.requester, fr.addressee);

--    b) cine nu are nicio legătură cu fondatorul devine prieten cu el
insert into public.friendships (requester, addressee, status, accepted_at)
select f.id, p.id, 'accepted', now()
  from public.profiles f
  join public.profiles p on p.id <> f.id and not p.banned
 where 'founder' = any(f.tags)
   and not exists (select 1 from public.friendships x
                    where least(x.requester, x.addressee) = least(f.id, p.id)
                      and greatest(x.requester, x.addressee) = greatest(f.id, p.id))
on conflict do nothing;

-- verificare: câți prieteni are fondatorul acum
select count(*) as prieteni_fondator
  from public.friendships fr join public.profiles f on 'founder' = any(f.tags)
 where fr.status = 'accepted' and f.id in (fr.requester, fr.addressee);
