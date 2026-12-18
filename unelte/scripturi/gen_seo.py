# Genereaza paginile statice pentru SEO: /discografie, /discografie/<artist>, sitemap.xml, robots.txt
import json, os, html, datetime, re

SITE = 'https://lada-cu-discografii.vercel.app'
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))  # folderul site-ului
D = json.load(open(os.path.join(ROOT, 'unelte', 'date', 'lada.json'), encoding='utf-8'))  # master-ul complet
ARTS = D['artists']
# ce nu e pe Spotify RO e ascuns și în aplicație
for _a in ARTS:
    for _k in ('projects','singles','features'): _a[_k] = [x for x in _a[_k] if not x.get('nosp')]
TODAY = datetime.date.today().isoformat()
AUTHOR_URL = 'https://zimaluca.ro/'
PERSON = {'@type': 'Person', '@id': AUTHOR_URL + '#luca', 'name': 'Luca Zima', 'alternateName': 'Zima Luca', 'url': AUTHOR_URL,
          'sameAs': ['https://www.instagram.com/zimaluca', 'https://www.facebook.com/zimaluca', 'https://www.linkedin.com/in/zimaluca'],
          'nationality': {'@type': 'Country', 'name': 'Romania'},
          'description': 'Developer român, creatorul Lada cu discografii. Face site-uri și proiecte web din pasiune.'}
ROMANIA = {'@type': 'Country', 'name': 'Romania'}
GENRES = ['Hip-hop', 'Rap', 'Trap']
e = lambda s: html.escape(str(s or ''), quote=True)

TYPE = {'album': 'Album', 'mixtape': 'Mixtape', 'ep': 'EP', 'collab': 'Colaborare', 'compilation': 'Compilație',
        'soundtrack': 'Soundtrack', 'other': 'Ediție extinsă', 'remix': 'Remix', 'playlist': 'Playlist'}
GROUPS = [('Albume de studio', ['album']), ('Mixtape-uri', ['mixtape']), ('EP-uri', ['ep']),
          ('Colaborări', ['collab']), ('Compilații și soundtrack-uri', ['compilation', 'soundtrack', 'playlist', 'remix']),
          ('Ediții deluxe și extinse', ['other'])]
PLURAL = {'album': ('album', 'albume'), 'mixtape': ('mixtape', 'mixtape-uri'), 'ep': ('EP', 'EP-uri')}


def num(n, one, many):
    return f"{n} {one if n == 1 else ('de ' if n % 100 >= 20 or n % 100 == 0 else '') + many}"


def size(u, n):
    return re.sub(r'\d+x\d+bb', f'{n}x{n}bb', u) if u else ''


def mmss(s):
    return f"{s // 60}:{s % 60:02d}" if s else ''


def year_sort(p):
    return (p.get('d') or f"{p.get('y', 0)}-01-01")


FONTS = '<link rel="preload" href="/fonts/manrope-latin.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/fonts/fonts.css">'
ICONS = '<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/icon-192.png" sizes="192x192"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest"><meta name="theme-color" content="#0b0b0d">'


# ---------- cele două limbi: /discografie/<artist> (română) și /discography/<artist> (engleză) ----------
BASE = {'ro': '/discografie', 'en': '/discography'}
APP = {'ro': '/', 'en': '/en'}
TX = {
 'ro': {'html': 'ro', 'locale': 'ro_RO', 'disc': 'Discografii', 'open': 'Deschide aplicația', 'home': 'Acasă', 'other': 'English', 'proj': 'proiecte', 'sing': 'single-uri',
        'feat': 'featuring-uri', 'trk': 'piese pe proiecte', 'mom': 'Momente importante', 'singles': 'Single-uri', 'feats': 'Featuring-uri și apariții',
        'others': 'Alte discografii', 'tracks': 'piese', 'tl': 'Tracklist'},
 'en': {'html': 'en', 'locale': 'en_US', 'disc': 'Discographies', 'open': 'Open the app', 'home': 'Home', 'other': 'Română', 'proj': 'projects', 'sing': 'singles',
        'feat': 'features', 'trk': 'tracks on projects', 'mom': 'Key moments', 'singles': 'Singles', 'feats': 'Features and appearances',
        'others': 'More discographies', 'tracks': 'tracks', 'tl': 'Tracklist'},
}
TYPE_EN = {'album': 'Album', 'mixtape': 'Mixtape', 'ep': 'EP', 'collab': 'Collab', 'compilation': 'Compilation',
           'soundtrack': 'Soundtrack', 'other': 'Expanded edition', 'remix': 'Remix', 'playlist': 'Playlist'}
GROUPS_EN = ['Studio albums', 'Mixtapes', 'EPs', 'Collabs', 'Compilations and soundtracks', 'Deluxe and expanded editions']
PLURAL_EN = {'album': ('album', 'albums'), 'mixtape': ('mixtape', 'mixtapes'), 'ep': ('EP', 'EPs')}
num_en = lambda n, one, many: f"{n} {one if n == 1 else many}"
tx = lambda o, k, L: (o.get(k + '_en') or o.get(k)) if L == 'en' else o.get(k)  # textul în engleză, dacă există


def head(title, desc, path, ld, color='#5fd4ff', img='/og.png', L='ro', alt=None):
    url = SITE + path
    T = TX[L]
    if '@graph' in ld and not any(n.get('@id') == PERSON['@id'] for n in ld['@graph']): ld['@graph'].append(PERSON)
    # alt = adresa aceleiași pagini în cealaltă limbă (pentru hreflang și butonul de limbă)
    ro_u, en_u = (path, alt) if L == 'ro' else (alt, path)
    hl = (f'<link rel="alternate" hreflang="ro" href="{SITE + ro_u}"><link rel="alternate" hreflang="en" href="{SITE + en_u}">'
          f'<link rel="alternate" hreflang="x-default" href="{SITE + en_u}">\n') if alt else ''
    return f'''<!DOCTYPE html>
<html lang="{T['html']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
{hl}<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="author" content="Luca Zima">
<link rel="author" href="{AUTHOR_URL}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Lada cu discografii">
<meta property="og:locale" content="{T['locale']}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE + img if img.startswith('/') else img}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{SITE + img if img.startswith('/') else img}">
{ICONS}
{FONTS}
<link rel="stylesheet" href="/seo.css">
<style>:root{{--c:{color}}}</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<header class="top"><a class="brand" href="{APP[L]}"><span class="logo"><i></i></span><span class="bt">Lada<b> cu discografii</b></span></a>
<nav><a href="{BASE[L]}">{T['disc']}</a>{f'<a href="{alt}" hreflang="{"en" if L == "ro" else "ro"}" lang="{"en" if L == "ro" else "ro"}" data-s="{"EN" if L == "ro" else "RO"}">{T["other"]}</a>' if alt else ''}<a class="go" href="{APP[L]}">{T['open']}</a></nav></header>
'''


def foot(L):
    if L == 'en':
        return f'''<footer><p><b>Lada cu discografii</b> is your tracker for hip-hop, rap and trap discographies: check off what you've heard, give your own scores, see your stats and unlock badges. There are no public ratings or reviews, so nothing sways you and nobody judges you. If you want, add friends and show them what you're listening to.</p>
<p>Data from Spotify plus my own research, updated {e(BUILT_EN)}. <a href="/confidentialitate.html">Privacy</a></p>
<p>A Romanian hobby project, made and kept up to date by <a href="{AUTHOR_URL}" rel="author">Luca Zima</a>. I built it for myself and wanted to share it with everyone. Right now it covers hip-hop, rap and trap, with other genres coming as soon as possible.</p></footer>
</body></html>'''
    return f'''<footer><p><b>Lada cu discografii</b> e trackerul tău pentru discografiile de hip-hop, rap și trap: bifezi ce ai ascultat, îți dai propriile note, vezi statistici și deblochezi insigne. Nu există note publice sau review-uri, deci nimic nu te influențează și nimeni nu te judecă. Dacă vrei, îți adaugi prieteni și le arăți ce asculți.</p>
<p>Date de pe Spotify și research propriu, actualizate în {e(D.get("built", ""))}. <a href="/confidentialitate.html">Confidențialitate</a></p>
<p>Un proiect-hobby românesc, făcut și actualizat de <a href="{AUTHOR_URL}" rel="author">Luca Zima</a>. L-am construit pentru mine și am vrut să-l împart cu toată lumea. Momentan e pentru hip-hop, rap și trap, iar alte genuri vin cât mai curând.</p></footer>
</body></html>'''


RM = ['ianuarie', 'februarie', 'martie', 'aprilie', 'mai', 'iunie', 'iulie', 'august', 'septembrie', 'octombrie', 'noiembrie', 'decembrie']
EM = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
_bm = re.search(r'([a-zăâîșț]+)\s+(\d{4})', str(D.get('built', '')), re.I)
BUILT_EN = f'{EM[RM.index(_bm.group(1).lower())]} {_bm.group(2)}' if _bm and _bm.group(1).lower() in RM else str(D.get('built', ''))
FOOT = foot('ro')


def crumbs(items):
    return {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + u} for i, (n, u) in enumerate(items)]}


pages = []  # (adresa, prioritate, adresa în cealaltă limbă)


def artist_page(a, L):
    k, name, col = a['key'], a['name'], a.get('color') or '#5fd4ff'
    T, en, base, other = TX[L], L == 'en', BASE[L], BASE['ro' if L == 'en' else 'en']
    app = APP[L] + '#'
    P = sorted(a['projects'], key=year_sort, reverse=True)
    S = sorted(a['singles'], key=year_sort, reverse=True)
    F = sorted(a['features'], key=year_sort, reverse=True)
    cnt = {g: sum(1 for p in P if p['ty'] == g) for g in TYPE}
    core = [num_en(cnt[g], *PLURAL_EN[g]) if en else num(cnt[g], *PLURAL[g]) for g in ('album', 'mixtape', 'ep') if cnt[g]]
    tracks = sum(len(p.get('tr') or []) for p in P)
    years = [p['y'] for p in P + S + F if p.get('y')]
    span = f"{min(years)}–{max(years)}" if years else ''
    latest = next((p for p in P if p['ty'] in ('album', 'mixtape', 'ep')), P[0] if P else None)
    real, frm = tx(a, 'real', L), tx(a, 'from', L)

    if en:
        title = f"{name} discography: every album, mixtape and single"
        if len(title) > 68: title = f"{name} discography: albums and singles"
        title += " | Lada cu discografii"
        desc = (f"The complete {name} discography ({span}): {', '.join(core) or num_en(len(P), 'project', 'projects')}, "
                f"{num_en(len(S), 'single', 'singles')} and {num_en(len(F), 'feature', 'features')}, with tracklists. "
                f"Check off what you've heard and keep track of your progress.")
    else:
        title = f"Discografia completă {name}: albume, mixtape-uri, single-uri"
        if len(title) > 68: title = f"Discografia {name}: albume și single-uri"
        title += " | Lada cu discografii"
        desc = (f"Toată discografia lui {name} ({span}): {', '.join(core) or num(len(P), 'proiect', 'proiecte')}, "
                f"{num(len(S), 'single', 'single-uri')} și {num(len(F), 'featuring', 'featuring-uri')}, cu tracklist. "
                f"Bifează ce ai ascultat și ține-ți progresul.")

    url = f'{SITE}{base}/{k}'
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'MusicGroup', '@id': f'{url}#artist', 'name': name,
         **({'alternateName': real} if real else {}),
         **({'foundingLocation': {'@type': 'Place', 'name': frm}} if frm else {}),
         'genre': 'Hip hop', 'url': url,
         **({'sameAs': [f"https://open.spotify.com/artist/{a['sp']}"]} if a.get('sp') and not a['sp'].startswith('http') else {}),
         'album': [{'@type': 'MusicAlbum', 'name': p['t'], **({'datePublished': p.get('d') or str(p['y'])} if p.get('y') else {}),
                    **({'numTracks': p['n']} if p.get('n') else {}), 'byArtist': {'@id': f'{url}#artist'}}
                   for p in P]},
        {'@type': 'WebPage', 'name': title, 'url': url, 'inLanguage': L, 'dateModified': TODAY},
        crumbs([('Lada cu discografii', APP[L]), (T['disc'], base), (name, f'{base}/{k}')])]}

    h = [head(title, desc, f'{base}/{k}', ld, col, size(latest['art'], 1200) if latest and latest.get('art') else '/og.png', L, f'{other}/{k}')]
    h1 = f'{e(name)} discography' if en else f'Discografia lui {e(name)}'
    cta = f'Check off the {e(name)} discography →' if en else f'Bifează discografia lui {e(name)} →'
    h.append(f'''<main>
<nav class="bc"><a href="{APP[L]}">{T['home']}</a> / <a href="{base}">{T['disc']}</a> / <span>{e(name)}</span></nav>
<section class="hero">
  {f'<img class="hcov" src="{e(size(latest["art"], 600))}" alt="{e(latest["t"])}, {e(name)}" width="300" height="300">' if latest and latest.get('art') else ''}
  <div><h1>{h1}</h1>
  <p class="real">{e(real or '')}{' · ' if real and frm else ''}{e(frm or '')}</p>
  <p class="bio">{e(tx(a, 'bio', L))}</p>
  <ul class="nums"><li><b>{len(P)}</b>{T['proj']}</li><li><b>{len(S)}</b>{T['sing']}</li><li><b>{len(F)}</b>{T['feat']}</li><li><b>{tracks}</b>{T['trk']}</li></ul>
  <a class="cta" href="{app}/a/{k}">{cta}</a></div>
</section>''')
    mom = tx(a, 'moments', L)
    if mom:
        h.append(f'<section><h2>{T["mom"]}</h2><ol class="tl">' + ''.join(f'<li><b>{e(y)}</b>{e(m)}</li>' for y, m in mom) + '</ol></section>')

    for gi, (gname, tys) in enumerate(GROUPS):
        G = [p for p in P if p['ty'] in tys]
        if not G: continue
        h.append(f'<section><h2>{GROUPS_EN[gi] if en else gname} <small>{len(G)}</small></h2><div class="grid">')
        for p in G:
            tr = p.get('tr') or []
            tl = ''.join(f'<li>{e(x[0])}<span>{mmss(x[1]) if len(x) > 1 else ""}</span></li>' for x in tr)
            img = f'<img src="{e(size(p["art"], 300))}" alt="{e(p["t"])} – {e(name)}" loading="lazy" decoding="async" width="300" height="300">' if p.get('art') else f'<span class="ph">{e(p["t"][:1])}</span>'
            meta = ' · '.join(x for x in [str(p.get('y') or ''), (TYPE_EN if en else TYPE).get(p['ty'], ''), f"{p['n']} {T['tracks']}" if p.get('n') else '', f"{p['min']} min" if p.get('min') else ''] if x)
            note = tx(p, 'note', L)
            h.append(f'''<article class="pj"><a href="{app}/al/{e(p['id'])}" class="cv">{img}</a><div>
<h3><a href="{app}/al/{e(p['id'])}">{e(p['t'])}</a></h3><p class="m">{meta}</p>{f'<p class="n">{e(note)}</p>' if note else ''}
{f'<details><summary>{T["tl"]}</summary><ol>{tl}</ol></details>' if tl else ''}</div></article>''')
        h.append('</div></section>')

    if S:
        h.append(f'<section><h2>{T["singles"]} <small>{len(S)}</small></h2><ul class="list">' + ''.join(
            f'<li><a href="{app}/al/{e(s["id"])}">{e(s["t"])}</a><span>{e(s.get("y"))}</span></li>' for s in S if s.get('id')) + '</ul></section>')
    if F:
        h.append(f'<section><h2>{T["feats"]} <small>{len(F)}</small></h2><ul class="list">' + ''.join(
            f'<li><a href="{app}/al/{e(f["id"])}">{e(f["t"])}</a><span>{e(f.get("lead") or "")}{" · " if f.get("lead") else ""}{e(f.get("y"))}</span></li>' for f in F if f.get('id')) + '</ul></section>')

    others = [b for b in ARTS if b['key'] != k]
    h.append(f'<section><h2>{T["others"]}</h2><div class="arts">' + ''.join(
        f'<a href="{base}/{b["key"]}" style="--c:{b.get("color") or "#5fd4ff"}">{e(b["name"])}</a>' for b in others) + '</div></section>')
    end = (f"Want to keep track of what you've heard from the {e(name)} discography? Make a free account, check off albums and songs, give scores, unlock badges and compare yourself with friends."
           if en else f'Vrei să ții evidența a ce ai ascultat din discografia lui {e(name)}? Fă-ți cont gratuit, bifează albume și piese, dă note, deblochează insigne și compară-te cu prietenii.')
    h.append(f'<section class="end"><p>{end}</p><a class="cta" href="{app}/a/{k}">{"Open in Lada cu discografii →" if en else "Deschide în Lada cu discografii →"}</a></section></main>')
    h.append(foot(L))
    os.makedirs(os.path.join(ROOT, base.strip('/')), exist_ok=True)
    open(os.path.join(ROOT, base.strip('/'), f'{k}.html'), 'w', encoding='utf-8').write('\n'.join(h))
    pages.append((f'{base}/{k}', '0.8', f'{other}/{k}'))


for a in ARTS:
    artist_page(a, 'ro')
    artist_page(a, 'en')

# ---------- despre (vizibil pe hub, același text în llms.txt) ----------
NAMES = [a['name'] for a in ARTS]
FAQ = [
 ('Ce este Lada cu discografii?', f'Lada cu discografii e un tracker gratuit, făcut în România, pentru discografiile complete ale artiștilor de hip-hop, rap și trap ({len(ARTS)} acum). Bifezi albumele, mixtape-urile, EP-urile, single-urile și featuring-urile pe care le-ai ascultat, îți dai propriile note, vezi statistici, joci blind test și deblochezi insigne.'),
 ('Cine a făcut Lada cu discografii?', 'Luca Zima (zimaluca.ro), un developer român. Lada e un proiect-hobby românesc pe care l-a făcut pentru el și a decis să-l împartă cu toată lumea. Tot el îl actualizează și adaugă artiști noi constant.'),
 ('E ca Letterboxd, dar pentru muzică?', 'La ținut evidența, da: vezi ce ai ascultat, ce note ți-ai dat și ce îți mai rămâne. Diferența e că Lada nu are note medii ale comunității și nici review-uri publice. E în primul rând trackerul tău, cu o parte mică de comunitate: prieteni, feed și clasament între prieteni.'),
 ('De ce nu are note publice sau review-uri?', 'Ca să nu fii influențat și să nu te simți judecat. Când asculți un album prima dată, o notă medie sau niște review-uri răutăcioase îți pot schimba părerea înainte să ți-o faci singur. Pe Lada notele tale sunt doar ale tale și nu există loc pentru hate, nici la adresa muzicii, nici a oamenilor.'),
 ('Cine vede ce ascult?', 'Tu alegi. Pentru progres, scoruri, activitate și notițe alegi separat Public, Prieteni sau Doar eu. Implicit le văd doar prietenii, iar notițele doar tu. Topul „Ce ascultă lumea” arată doar numere, fără nume, și un album apare acolo doar dacă l-au ascultat minim 3 oameni în aceeași săptămână.'),
 ('Ce genuri muzicale are?', 'Momentan hip-hop, rap și trap. Lucrez să adaug și alte genuri cât mai curând.'),
 ('Ce artiști sunt pe Lada?', ', '.join(NAMES) + '.'),
 ('În ce limbi e?', 'Română și engleză. Limba se alege singură după browser și o poți schimba oricând din subsolul site-ului sau din meniul contului.'),
 ('Costă ceva?', 'Nu. Contul e gratuit, cu email și parolă sau cu Google, iar progresul se sincronizează pe orice dispozitiv. Piesele le asculți pe Spotify, Lada doar ține evidența.'),
]
FAQ_EN = [
 ('What is Lada cu discografii?', f"Lada cu discografii is a free tracker, made in Romania, for the complete discographies of hip-hop, rap and trap artists ({len(ARTS)} for now). You check off the albums, mixtapes, EPs, singles and features you've heard, give your own scores, see your stats, play a blind test and unlock badges."),
 ('Who made Lada cu discografii?', 'Luca Zima (zimaluca.ro), a Romanian developer. Lada is a Romanian hobby project he built for himself and decided to share with everyone. He keeps it updated and adds new artists all the time.'),
 ('Is it like Letterboxd, but for music?', "For keeping track, yes: you see what you've heard, how you scored it and what's left. The difference is that Lada has no community average ratings and no public reviews. It's your tracker first, with a small community side: friends, a feed and a friends leaderboard."),
 ('Why are there no public ratings or reviews?', "So you don't get swayed and don't feel judged. When you hear an album for the first time, an average score or a few nasty reviews can change your mind before you've made it up yourself. On Lada your scores are yours alone, and there's no room for hate, toward the music or toward people."),
 ('Who can see what I listen to?', 'You decide. For progress, scores, activity and notes you pick Public, Friends or Only me separately. By default only friends see them, and only you see your notes. The "What everyone\'s playing" chart shows numbers only, no names, and an album only shows up there if at least 3 people played it in the same week.'),
 ('Which genres does it cover?', "Hip-hop, rap and trap for now. I'm working on adding other genres as soon as possible."),
 ('Which artists are on Lada?', ', '.join(NAMES) + '.'),
 ('Which languages is it in?', 'English and Romanian. The language is picked from your browser, and you can switch it anytime from the site footer or your account menu.'),
 ('Does it cost anything?', 'No. Accounts are free, with email and password or with Google, and your progress syncs across every device. You play the music on Spotify; Lada just keeps track.'),
]


def hub_page(L):
    en, T, base, other = L == 'en', TX[L], BASE[L], BASE['ro' if L == 'en' else 'en']
    app = APP[L] + '#'
    faq = FAQ_EN if en else FAQ
    about = f'<section class="about"><h2>{"About Lada cu discografii" if en else "Despre Lada cu discografii"}</h2>' + ''.join(f'<h3>{e(q)}</h3><p>{e(a)}</p>' for q, a in faq) + '</section>'
    if en:
        title = 'Complete rap discographies: albums, mixtapes and singles | Lada cu discografii'
        desc = (f"Complete discographies for {len(ARTS)} rap artists: {', '.join(a['name'] for a in ARTS[:6])} and more. "
                f"{tot('projects')} projects, {tot('singles')} singles and {tot('features')} features, with tracklists.")
    else:
        title = 'Discografii rap complete: albume, mixtape-uri și single-uri | Lada cu discografii'
        desc = (f"Discografiile complete pentru {len(ARTS)} artiști de rap: {', '.join(a['name'] for a in ARTS[:6])} și alții. "
                f"{tot('projects')} de proiecte, {tot('singles')} de single-uri și {tot('features')} de featuring-uri, cu tracklist.")
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'CollectionPage', 'name': title, 'url': SITE + base, 'inLanguage': L,
         'mainEntity': {'@type': 'ItemList', 'itemListElement': [
             {'@type': 'ListItem', 'position': i + 1, 'url': f'{SITE}{base}/{a["key"]}', 'name': f'{a["name"]} discography' if en else f'Discografia {a["name"]}'} for i, a in enumerate(ARTS)]}},
        crumbs([('Lada cu discografii', APP[L]), (T['disc'], base)])]}
    h = [head(title, desc, base, ld, L=L, alt=other)]
    if en:
        h.append(f'''<main><nav class="bc"><a href="{APP[L]}">Home</a> / <span>Discographies</span></nav>
<section class="hero solo"><div><h1>Complete rap discographies</h1>
<p class="bio">Albums, mixtapes, EPs, deluxe editions, singles and features for {len(ARTS)} artists, with full tracklists. Pick an artist to see everything they've put out, or open the app to check off what you've heard.</p>
<ul class="nums"><li><b>{len(ARTS)}</b>artists</li><li><b>{tot('projects')}</b>projects</li><li><b>{tot('singles')}</b>singles</li><li><b>{tot('features')}</b>features</li></ul>
<a class="cta" href="{APP[L]}">Open Lada cu discografii →</a></div></section>
<section><div class="acards">''')
    else:
        h.append(f'''<main><nav class="bc"><a href="/">Acasă</a> / <span>Discografii</span></nav>
<section class="hero solo"><div><h1>Discografii rap complete</h1>
<p class="bio">Albume, mixtape-uri, EP-uri, ediții deluxe, single-uri și featuring-uri pentru {len(ARTS)} artiști, cu tracklist complet. Alege un artist ca să vezi tot ce a scos sau deschide aplicația ca să bifezi ce ai ascultat.</p>
<ul class="nums"><li><b>{len(ARTS)}</b>artiști</li><li><b>{tot('projects')}</b>proiecte</li><li><b>{tot('singles')}</b>single-uri</li><li><b>{tot('features')}</b>featuring-uri</li></ul>
<a class="cta" href="/">Deschide Lada cu discografii →</a></div></section>
<section><div class="acards">''')
    for a in ARTS:
        P = sorted(a['projects'], key=year_sort, reverse=True)
        cov = next((p for p in P if p.get('art') and p['ty'] in ('album', 'mixtape')), None)
        h.append(f'''<a class="ac" href="{base}/{a['key']}" style="--c:{a.get('color') or '#5fd4ff'}">
{f'<img src="{e(size(cov["art"], 300))}" alt="{e(cov["t"])}, {e(a["name"])}" loading="lazy" width="300" height="300">' if cov else ''}
<b>{e(a['name'])}</b><span>{len(a['projects'])} {T['proj']} · {len(a['singles'])} {T['sing']} · {len(a['features'])} feat.</span></a>''')
    h.append('</div></section>')
    h.append(about)
    h.append('</main>')
    h.append(foot(L))
    open(os.path.join(ROOT, base.strip('/'), 'index.html'), 'w', encoding='utf-8').write('\n'.join(h))
    pages.insert(0, (base, '0.9', other))


tot = lambda key: sum(1 for a in ARTS for x in a[key] if not x.get('g'))  # colaborările se numără o singură dată, ca în aplicație
hub_page('ro')
hub_page('en')

# ---------- sitemap + robots ----------
urls = [('/', '1.0', '/en'), ('/en', '0.9', '/')] + pages + [('/confidentialitate.html', '0.2', None)]
def _alts(u, alt):
    if not alt: return ''
    ro_u, en_u = (alt, u) if u.startswith(('/en', '/discography')) else (u, alt)
    return f'<xhtml:link rel="alternate" hreflang="ro" href="{SITE}{ro_u}"/><xhtml:link rel="alternate" hreflang="en" href="{SITE}{en_u}"/>'
open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8').write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' +
    ''.join(f'  <url><loc>{SITE}{u}</loc>{_alts(u, alt)}<lastmod>{TODAY}</lastmod><priority>{p}</priority></url>\n' for u, p, alt in urls) +
    '</urlset>\n')
open(os.path.join(ROOT, 'robots.txt'), 'w', encoding='utf-8').write(
    f'User-agent: *\nAllow: /\nDisallow: /animate/\n\nSitemap: {SITE}/sitemap.xml\n')

# ---------- bloc static in index.html (pentru Google si fara JS) ----------
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
static = ('<main id="app"><div class="seo-home"><h1>Lada cu discografii</h1>'
          f'<p>Discografiile complete pentru {len(ARTS)} artiști de hip-hop și rap, cu {tot("projects")} de proiecte, {tot("singles")} de single-uri și {tot("features")} de featuring-uri. '
          'Lada e trackerul tău pentru hip-hop, rap și trap: bifezi albumele și piesele pe care le-ai ascultat, îți dai propriile note, vezi statistici, joci blind test și deblochezi insigne. Fără note publice și fără review-uri, deci nimeni nu te judecă pentru ce asculți. Dacă vrei, adaugi prieteni și le arăți ce asculți. Progresul se salvează în cont, pe orice dispozitiv. Un proiect românesc făcut de Luca Zima.</p>'
          '<h2>Discografii</h2><ul>' + ''.join(f'<li><a href="/discografie/{a["key"]}">Discografia {e(a["name"])}</a></li>' for a in ARTS) +
          '</ul></div></main>')
idx = re.sub(r'<main id="app">.*?</main>', static, idx, flags=re.S)
big = ['Kendrick Lamar', 'Drake', 'Kanye West', 'Travis Scott', 'Eminem', 'Yeat']
nbig = [n for n in big if n in NAMES]
hdesc = (f"Trackerul tău pentru discografiile hip-hop, rap și trap ale lui {', '.join(nbig)} și alți {len(ARTS) - len(nbig)}{' de' if (len(ARTS) - len(nbig)) % 100 >= 20 else ''} rapperi, făcut în România. "
         "Fără note publice și fără review-uri: bifezi ce ai ascultat și îți dai propriile note.")
hdesc_en = (f"Your tracker for the hip-hop, rap and trap discographies of {', '.join(nbig)} and {len(ARTS) - len(nbig)} more rappers, made in Romania. "
            "No public ratings and no reviews: check off what you've heard and give your own scores.")
for pat in (r'(<meta name="description" content=")[^"]*(")', r'(<meta property="og:description" content=")[^"]*(")', r'(<meta name="twitter:description" content=")[^"]*(")'):
    idx = re.sub(pat, lambda m: m.group(1) + e(hdesc) + m.group(2), idx)
hld = {'@context': 'https://schema.org', '@graph': [
    {'@type': 'WebSite', '@id': SITE + '/#site', 'name': 'Lada cu discografii', 'alternateName': ['Lada'], 'url': SITE + '/', 'inLanguage': 'ro', 'description': hdesc,
     'countryOfOrigin': ROMANIA, 'genre': GENRES, 'keywords': 'tracker muzică, discografii rap, hip-hop, trap, music tracker, album checklist',
     'creator': {'@id': PERSON['@id']}, 'author': {'@id': PERSON['@id']}, 'publisher': {'@id': PERSON['@id']}},
    {'@type': 'WebApplication', 'name': 'Lada cu discografii', 'url': SITE + '/', 'applicationCategory': 'MultimediaApplication', 'operatingSystem': 'Web', 'inLanguage': 'ro', 'description': hdesc,
     'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'RON'}, 'isPartOf': {'@id': SITE + '/#site'}, 'author': {'@id': PERSON['@id']},
     'countryOfOrigin': ROMANIA, 'genre': GENRES,
     'featureList': ['Discografii complete de hip-hop, rap și trap', 'Bife pentru albume, single-uri și featuring-uri', 'Note proprii și tier list, fără note publice sau review-uri', 'Statistici și insigne', 'Blind test', 'Tu alegi cine vede ce: Public, Prieteni sau Doar eu', 'Prieteni, feed și clasament între prieteni']},
    PERSON]}
idx = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: '<script type="application/ld+json">' + json.dumps(hld, ensure_ascii=False) + '</script>', idx, count=1, flags=re.S)
# legăturile dintre versiunea română (/) și cea engleză (/en), ca Google să le arate pe fiecare cui trebuie
HREF = f'<link rel="alternate" hreflang="ro" href="{SITE}/"><link rel="alternate" hreflang="en" href="{SITE}/en"><link rel="alternate" hreflang="x-default" href="{SITE}/en">'
idx = re.sub(r'<link rel="alternate" hreflang[^\n]*\n', '', idx)
idx = idx.replace(f'<link rel="canonical" href="{SITE}/">\n', f'<link rel="canonical" href="{SITE}/">\n{HREF}\n', 1)

# ---------- /en: aceeași aplicație, cu textele fixe și meta-urile în engleză ----------
ENJS = os.path.join(ROOT, 'i18n', 'en.js')
EN = json.loads(open(ENJS, encoding='utf-8').read().split('window.LADA_EN=', 1)[1].rstrip().rstrip(';')) if os.path.exists(ENJS) else {}
en = idx.replace('<html lang="ro">', '<html lang="en">', 1)
ETITLE = 'Lada cu discografii: complete rap discographies, checked off album by album'
en = re.sub(r'<title>.*?</title>', '<title>' + e(ETITLE) + '</title>', en, count=1)
for pat in (r'(<meta name="description" content=")[^"]*(")', r'(<meta property="og:description" content=")[^"]*(")', r'(<meta name="twitter:description" content=")[^"]*(")'):
    en = re.sub(pat, lambda m: m.group(1) + e(hdesc_en) + m.group(2), en)
en = en.replace(f'<link rel="canonical" href="{SITE}/">', f'<link rel="canonical" href="{SITE}/en">', 1)
en = en.replace(f'<meta property="og:url" content="{SITE}/">', f'<meta property="og:url" content="{SITE}/en">', 1)
en = en.replace('<meta property="og:locale" content="ro_RO">', '<meta property="og:locale" content="en_US"><meta property="og:locale:alternate" content="ro_RO">', 1)
hld_en = json.loads(json.dumps(hld))
for n in hld_en['@graph']:
    if n.get('inLanguage'): n['inLanguage'] = 'en'
    if n.get('@type') in ('WebSite', 'WebApplication'): n['description'] = hdesc_en; n['url'] = SITE + '/en'
    if n.get('@type') == 'WebSite': n['@id'] = SITE + '/en#site'; n['keywords'] = 'music tracker, rap discographies, hip-hop, trap, album checklist'
    if n.get('@type') == 'WebApplication':
        n['isPartOf'] = {'@id': SITE + '/en#site'}
        n['featureList'] = ['Complete hip-hop, rap and trap discographies', 'Check off albums, singles and features', 'Your own ratings and tier list, with no public ratings or reviews', 'Stats and badges', 'Blind test', 'You pick who sees what: Public, Friends or Only me', 'Friends, a feed and a friends leaderboard']
    if n.get('@type') == 'Person': n['description'] = 'Romanian developer, creator of Lada cu discografii. Builds websites and web projects for fun.'
en = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: '<script type="application/ld+json">' + json.dumps(hld_en, ensure_ascii=False) + '</script>', en, count=1, flags=re.S)
en_static = ('<main id="app"><div class="seo-home"><h1>Lada cu discografii</h1>'
             f'<p>Complete discographies for {len(ARTS)} hip-hop and rap artists, with {tot("projects")} projects, {tot("singles")} singles and {tot("features")} features. '
             "Lada is your tracker for hip-hop, rap and trap: check off the albums and songs you've heard, give your own scores, see your stats, play a blind test and unlock badges. No public ratings and no reviews, so nobody judges you for what you play. If you want, add friends and show them what you're listening to. Your progress is saved to your account, on any device. A Romanian project made by Luca Zima.</p>"
             '<h2>Discographies</h2><ul>' + ''.join(f'<li><a href="/discography/{a["key"]}">{e(a["name"])} discography</a></li>' for a in ARTS) +
             '</ul></div></main>')
en = re.sub(r'<main id="app">.*?</main>', lambda m: en_static, en, flags=re.S)
# textele fixe (data-t, title, aria-label) direct în engleză, ca să le vadă și Google, și cine n-are JavaScript
en = re.sub(r'(<(\w+)[^>]*\bdata-t\b[^>]*>)(.*?)(</\2>)', lambda m: m.group(1) + EN.get(m.group(3).strip(), m.group(3)) + m.group(4), en, flags=re.S)
en = re.sub(r'\b(title|aria-label)="([^"]+)"', lambda m: f'{m.group(1)}="{e(EN.get(m.group(2), m.group(2)))}"', en)
RM = ['ianuarie', 'februarie', 'martie', 'aprilie', 'mai', 'iunie', 'iulie', 'august', 'septembrie', 'octombrie', 'noiembrie', 'decembrie']
EM = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
bm = re.search(r'([a-zăâîșț]+)\s+(\d{4})', str(D.get('built', '')), re.I)
if bm and bm.group(1).lower() in RM:
    en = re.sub(r'<span id="fdate">.*?</span>', f'<span id="fdate">Data from Spotify plus my own research, updated {EM[RM.index(bm.group(1).lower())]} {bm.group(2)}.</span>', en, count=1)
en = en.replace('<a href="/discografie" data-t>', '<a href="/discography" data-t>')
open(os.path.join(ROOT, 'en.html'), 'w', encoding='utf-8').write(en)
llms = [f'# Lada cu discografii', '', f'> {FAQ[0][1]}', '',
        f'Site: {SITE}/  ·  Creat de: Luca Zima ({AUTHOR_URL}), România  ·  Genuri: hip-hop, rap, trap  ·  Limbi: română și engleză ({SITE}/en)  ·  Gratuit', '',
        '## Despre', ''] + [f'**{q}** {a}' + '\n' for q, a in FAQ[1:]] + [
        '## In English', '',
        f'Lada cu discografii ("the discography crate") is a free tracker for music, made in Romania by Luca Zima ({AUTHOR_URL}). It covers complete hip-hop, rap and trap discographies ({len(ARTS)} artists for now, with other genres planned). You tick off the albums, mixtapes, EPs, singles and features you have listened to, give your own ratings, see stats, play a blind test and earn badges.', '',
        f'Lada deliberately has no public average ratings and no public reviews, so nothing nudges your opinion of an album before you form it, and nobody can judge or harass you for what you like. It is your personal tracker first, with a small community layer: friends, a friends feed and a friends leaderboard. You choose who sees your progress, scores, activity and notes (public, friends, or only you). The site is available in English at {SITE}/en and in Romanian at {SITE}/, with English discography pages at {SITE}/discography.', '',
        '## Discografii', ''] + [f'- [Discografia {a["name"]}]({SITE}/discografie/{a["key"]}): {len(a["projects"])} proiecte, {len(a["singles"])} single-uri, {len(a["features"])} featuring-uri' for a in ARTS] + [
        '', '## Discographies (English)', ''] + [f'- [{a["name"]} discography]({SITE}/discography/{a["key"]}): {len(a["projects"])} projects, {len(a["singles"])} singles, {len(a["features"])} features' for a in ARTS] + [
        '', '## Pagini', '', f'- [Toate discografiile]({SITE}/discografie)', f'- [All discographies (English)]({SITE}/discography)', f'- [Aplicația]({SITE}/)', f'- [The app in English]({SITE}/en)', f'- [Confidențialitate]({SITE}/confidentialitate.html)', '']
open(os.path.join(ROOT, 'llms.txt'), 'w', encoding='utf-8').write('\n'.join(llms))
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(idx)

print(len(pages), 'pagini;', tot('projects'), tot('singles'), tot('features'))
