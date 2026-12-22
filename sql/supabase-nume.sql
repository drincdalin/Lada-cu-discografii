-- Lada cu discografii · Nume fără insulte rasiste sau de ură (22 decembrie 2026)
-- Rulează DUPĂ celelalte fișiere SQL. Supabase -> SQL Editor -> New query -> lipește tot -> Run. Se poate rula din nou.

-- 1) Verificarea: textul e adus la litere simple (0 -> o, 1 -> i, @ -> a), fără spații, puncte sau liniuțe
create or replace function public.nume_ok(t text) returns boolean
language sql immutable set search_path = public as $$
  select coalesce(regexp_replace(translate(lower(t), '013457@$!|ăâîșşțţáàäéèëíìïóòöúùü', 'oieastasiiaaissttaaaeeeiiiooouuu'), '[^a-z]', '', 'g')
    !~ 'n+[i]+g{2,}(e+r|a+|u+h)|f+a+g{2,}[oi]+t|h+i+t+l+e+r|j+i+d+a+n(?!e)|b+o+z+g+o+r|p+o+p+o+n+a+r|r+e+t+a+r+d', true)
$$;
grant execute on function public.nume_ok(text) to anon, authenticated;

-- 2) Profilurile care au deja un astfel de nume primesc unul neutru (contul, progresul și prietenii rămân; își pot alege imediat altul)
alter table public.profiles disable trigger profiles_username_limit;
update public.profiles set
  username     = case when public.nume_ok(username) then username else 'user_' || left(replace(id::text, '-', ''), 8) end,
  display_name = case when public.nume_ok(display_name) then display_name else 'Utilizator' end,
  username_changed_at = case when public.nume_ok(username) then username_changed_at else null end,
  bio          = case when public.nume_ok(bio) then bio else null end
where not (public.nume_ok(username) and public.nume_ok(display_name) and public.nume_ok(bio));
alter table public.profiles enable trigger profiles_username_limit;

-- 3) De acum, baza de date refuză astfel de nume, oricum ar fi trimise
alter table public.profiles drop constraint if exists profiles_nume_ok;
alter table public.profiles add constraint profiles_nume_ok check (
  public.nume_ok(username) and public.nume_ok(display_name) and public.nume_ok(bio));

-- Verificare: trebuie să dea 0
select count(*) as nume_nepotrivite from public.profiles
where not (public.nume_ok(username) and public.nume_ok(display_name) and public.nume_ok(bio));
