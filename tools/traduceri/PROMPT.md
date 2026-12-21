# Prompt pentru traducerea textelor din Lada în engleză

Cum îl folosești:
1. Deschide o conversație nouă cu **Sonnet** (merge și Haiku, dar Sonnet scrie engleza mai natural).
2. Atașează fișierul `de-tradus.json` din folderul ăsta.
3. Lipește tot textul de mai jos, de la linia cu `---`.
4. Descarcă fișierul `en.json` primit și trimite-l în conversația cu Claude din proiectul Lada. El îl pune în site cu `bilingv.py merge`.

---

You are translating the Romanian texts of "Lada cu discografii", a free music-tracking site for hip-hop, rap and trap discographies (think Letterboxd for music). The attached `de-tradus.json` has two parts:

- `artists`: for each artist key, a short `bio` and a list of `moments` (`[year, text]`).
- `notes`: short notes shown under specific albums or mixtapes, keyed `n1`, `n2`, ...

Translate everything into English and return **one JSON file named `en.json`** with exactly this shape:

```json
{
  "artists": {
    "yeat": { "bio_en": "...", "moments_en": [[2018, "..."], [2021, "..."]] }
  },
  "notes": { "n1": "...", "n2": "..." }
}
```

Rules:
- Keep every artist key and every note id exactly as in the input. Do not skip, merge or add any.
- `moments_en` must have the same number of entries, in the same order, with the same years as `moments`.
- Translate the meaning faithfully. Do not add facts, chart positions, dates or opinions that are not in the Romanian text, and do not remove any.
- Keep names, album and song titles, and their stylisation exactly as written (for example "Gët Busy", "2 Alivë", "$ome $exy $ongs 4 U"). Romanian quote marks „…” become regular English double quotes "…".
- Tone: casual and clear, like a music fan who knows the subject wrote it for other fans. Short sentences. American English spelling.
- Avoid filler and AI-sounding phrasing: no "delve", "showcase", "testament", "pivotal", "iconic", "seamless", "cemented his legacy", no "not just X, but Y", no em dashes. Use plain verbs.
- Source notes stay matter-of-fact: "Wikipedia îl trece ca mixtape" → "Wikipedia lists it as a mixtape". "Apple Music RO" → "Apple Music Romania". "N-am confirmat…" → "Not confirmed…" or "I couldn't confirm…".
- Output only the JSON file, no commentary. Make sure it is valid JSON.
