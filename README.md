<div align="center">

![Lada cu discografii](docs/banner.png)

# Lada cu discografii

**Un fel de Letterboxd pentru rap.** Bifezi ce ai ascultat, dai scor pieselor, îți faci tier list-ul și joci blind test, iar progresul e salvat în cont, pe orice dispozitiv.

[**🎧 Deschide site-ul →**](https://lada-cu-discografii.vercel.app)

![18 artiști](https://img.shields.io/badge/artiști-18-5fd4ff?style=flat-square)
![1873 intrări](https://img.shields.io/badge/intrări-1873-a47bff?style=flat-square)
![5562 piese](https://img.shields.io/badge/piese-5562-7ee08a?style=flat-square)
![Vercel](https://img.shields.io/badge/hosting-Vercel-000?style=flat-square&logo=vercel)
![Supabase](https://img.shields.io/badge/conturi-Supabase-3ecf8e?style=flat-square&logo=supabase&logoColor=white)

</div>

---

## Ce e

Lada are discografia completă a 18 artiști de rap: albume de studio, mixtape-uri, EP-uri, colaborări, ediții deluxe, single-uri și featuring-uri, cu coperți, tracklist-uri și preview-uri de 30 de secunde.

**Artiștii:** Yeat · Don Toliver · Drake · Future · ian · Zukenee · YoungBoy Never Broke Again · Travis Scott · Eminem · Lil Wayne · J. Cole · 21 Savage · Lil Baby · Lil Uzi Vert · A$AP Rocky · Playboi Carti · Young Thug · Gunna

## Ce poți face

| | |
|---|---|
| ✅ **Bifează și dă scor** | Pui inimă la piesele pe care le păstrezi, iar scorul albumului se calculează singur. |
| 🎲 **Alege-mi ce să ascult** | Spui câte minute ai și din ce artiști, iar discul îți alege un album (sau 2–3 proiecte scurte) care încape exact. |
| 🏆 **Clasament și tier list** | Clasament după scor și tier list S–D cu drag & drop. |
| ⚔️ **Comparații** | Doi artiști față în față: cât ai ascultat, scoruri, ore, ce au făcut împreună. |
| 👂 **Blind test** | 30 de secunde dintr-o piesă și 4 variante. Filtre pe artiști, tip de proiect și perioadă. |
| 🏅 **Insigne** | Bronz, argint, aur și diamant, plus câteva secrete. Se deblochează singure. |
| 📊 **Statistici** | Progres pe artist, ore lună de lună, distribuția scorurilor, curiozități. |
| ☁️ **Cont și sincronizare** | Email și parolă sau Google. Progresul se sincronizează între laptop, telefon și tabletă și merge și offline. |

<!-- CAPTURI: când există docs/acasa.png, docs/album.png, docs/insigne.png și docs/blind.png, scoate comentariul din jurul blocului de mai jos.
<div align="center">
<img src="docs/acasa.png" width="49%" alt="Acasă"> <img src="docs/album.png" width="49%" alt="Pagina unui album">
<img src="docs/insigne.png" width="49%" alt="Insigne"> <img src="docs/blind.png" width="49%" alt="Blind test">
</div>
-->

## Cum e făcut

- **Frontend:** HTML, CSS și JavaScript simplu, fără framework și fără build. `index.html` + `app.js` + `style.css`, iar datele stau în `data.js`.
- **Date:** discografiile vin de pe Spotify (paginile publice), completate cu date de la Apple Music și research manual.
- **Conturi și progres:** [Supabase](https://supabase.com). Auth cu email/parolă și Google, iar progresul fiecărui cont e un document JSON protejat cu Row Level Security. Sincronizarea unește modificările de pe mai multe dispozitive bifă cu bifă.
- **Hosting:** [Vercel](https://vercel.com).

```
├── index.html              pagina
├── app.js                  toată aplicația (rutare, liste, album, player, blind test, insigne, cont)
├── style.css               stilul (temă întunecată + luminoasă, mobil, ecrane 2560×1440)
├── data.js                 discografiile
├── config.js               adresa proiectului Supabase + cheia publică
├── animate/                coperți animate
├── confidentialitate.html  politica de confidențialitate
└── supabase.sql            tabelele și regulile de acces pentru Supabase
```

## Rulare locală

```bash
npx http-server -p 5500 -c-1
```

Apoi deschide <http://127.0.0.1:5500>. Pe Windows merge și dublu-click pe `Porneste site-ul.bat`.

## Mulțumiri și drepturi

Copertele, preview-urile și numele pieselor aparțin artiștilor și caselor de discuri. Le folosim doar ca să arătăm ce e în discografie, iar fiecare intrare duce spre Spotify. Proiectul e personal și necomercial și nu e afiliat cu Spotify, Apple sau vreun artist.

Codul e sub licență MIT (vezi `LICENSE`).
