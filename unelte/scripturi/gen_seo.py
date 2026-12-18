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
TAGLINE = 'un fel de Letterboxd pentru muzică'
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


def head(title, desc, path, ld, color='#5fd4ff', img='/og.png'):
    url = SITE + path
    if '@graph' in ld and not any(n.get('@id') == PERSON['@id'] for n in ld['@graph']): ld['@graph'].append(PERSON)
    return f'''<!DOCTYPE html>
<html lang="ro">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="author" content="Luca Zima">
<link rel="author" href="{AUTHOR_URL}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Lada cu discografii">
<meta property="og:locale" content="ro_RO">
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
<header class="top"><a class="brand" href="/"><span class="logo"><i></i></span><span class="bt">Lada<b> cu discografii</b></span></a>
<nav><a href="/discografie">Discografii</a><a class="go" href="/">Deschide aplicația</a></nav></header>
'''


FOOT = f'''<footer><p><b>Lada cu discografii</b> e trackerul tău pentru discografiile de hip-hop, rap și trap: bifezi ce ai ascultat, îți dai propriile note, vezi statistici și deblochezi insigne. Nu există note publice sau review-uri, deci nimic nu te influențează și nimeni nu te judecă. Dacă vrei, îți adaugi prieteni și le arăți ce asculți.</p>
<p>Date de pe Spotify și research propriu, actualizate în {e(D.get("built", ""))}. <a href="/confidentialitate.html">Confidențialitate</a></p>
<p>Un proiect-hobby românesc, făcut și actualizat de <a href="{AUTHOR_URL}" rel="author">Luca Zima</a>. L-am construit pentru mine și am vrut să-l împart cu toată lumea. Momentan e pentru hip-hop, rap și trap, iar alte genuri vin cât mai curând.</p></footer>
</body></html>'''


def crumbs(items):
    return {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + u} for i, (n, u) in enumerate(items)]}


pages = []

# ---------- pagini de artist ----------
for a in ARTS:
    k, name, col = a['key'], a['name'], a.get('color') or '#5fd4ff'
    P = sorted(a['projects'], key=year_sort, reverse=True)
    S = sorted(a['singles'], key=year_sort, reverse=True)
    F = sorted(a['features'], key=year_sort, reverse=True)
    cnt = {g: sum(1 for p in P if p['ty'] == g) for g in TYPE}
    core = [num(cnt[g], *PLURAL[g]) for g in ('album', 'mixtape', 'ep') if cnt[g]]
    tracks = sum(len(p.get('tr') or []) for p in P)
    years = [p['y'] for p in P + S + F if p.get('y')]
    span = f"{min(years)}–{max(years)}" if years else ''
    latest = next((p for p in P if p['ty'] in ('album', 'mixtape', 'ep')), P[0] if P else None)

    title = f"Discografia completă {name}: albume, mixtape-uri, single-uri"
    if len(title) > 68:
        title = f"Discografia {name}: albume și single-uri"
    title += " | Lada cu discografii"
    desc = (f"Toată discografia lui {name} ({span}): {', '.join(core) or num(len(P), 'proiect', 'proiecte')}, "
            f"{num(len(S), 'single', 'single-uri')} și {num(len(F), 'featuring', 'featuring-uri')}, cu tracklist. "
            f"Bifează ce ai ascultat și ține-ți progresul.")

    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'MusicGroup', '@id': f'{SITE}/discografie/{k}#artist', 'name': name,
         **({'alternateName': a['real']} if a.get('real') else {}),
         **({'foundingLocation': {'@type': 'Place', 'name': a['from']}} if a.get('from') else {}),
         'genre': 'Hip hop', 'url': f'{SITE}/discografie/{k}',
         **({'sameAs': [f"https://open.spotify.com/artist/{a['sp']}"]} if a.get('sp') and not a['sp'].startswith('http') else {}),
         'album': [{'@type': 'MusicAlbum', 'name': p['t'], **({'datePublished': p.get('d') or str(p['y'])} if p.get('y') else {}),
                    **({'numTracks': p['n']} if p.get('n') else {}), 'byArtist': {'@id': f'{SITE}/discografie/{k}#artist'}}
                   for p in P]},
        {'@type': 'WebPage', 'name': title, 'url': f'{SITE}/discografie/{k}', 'inLanguage': 'ro', 'dateModified': TODAY},
        crumbs([('Lada cu discografii', '/'), ('Discografii', '/discografie'), (name, f'/discografie/{k}')])]}

    h = [head(title, desc, f'/discografie/{k}', ld, col, size(latest['art'], 1200) if latest and latest.get('art') else '/og.png')]
    h.append(f'''<main>
<nav class="bc"><a href="/">Acasă</a> / <a href="/discografie">Discografii</a> / <span>{e(name)}</span></nav>
<section class="hero">
  {f'<img class="hcov" src="{e(size(latest["art"], 600))}" alt="{e(latest["t"])}, {e(name)}" width="300" height="300">' if latest and latest.get('art') else ''}
  <div><h1>Discografia lui {e(name)}</h1>
  <p class="real">{e(a.get('real') or '')}{' · ' if a.get('real') and a.get('from') else ''}{e(a.get('from') or '')}</p>
  <p class="bio">{e(a.get('bio'))}</p>
  <ul class="nums"><li><b>{len(P)}</b>proiecte</li><li><b>{len(S)}</b>single-uri</li><li><b>{len(F)}</b>featuring-uri</li><li><b>{tracks}</b>piese pe proiecte</li></ul>
  <a class="cta" href="/#/a/{k}">Bifează discografia lui {e(name)} →</a></div>
</section>''')
    if a.get('moments'):
        h.append('<section><h2>Momente importante</h2><ol class="tl">' + ''.join(
            f'<li><b>{e(y)}</b>{e(m)}</li>' for y, m in a['moments']) + '</ol></section>')

    for gname, tys in GROUPS:
        L = [p for p in P if p['ty'] in tys]
        if not L:
            continue
        h.append(f'<section><h2>{gname} <small>{len(L)}</small></h2><div class="grid">')
        for p in L:
            tr = p.get('tr') or []
            tl = ''.join(f'<li>{e(x[0])}<span>{mmss(x[1]) if len(x) > 1 else ""}</span></li>' for x in tr)
            img = f'<img src="{e(size(p["art"], 300))}" alt="{e(p["t"])} – {e(name)}" loading="lazy" decoding="async" width="300" height="300">' if p.get('art') else f'<span class="ph">{e(p["t"][:1])}</span>'
            meta = ' · '.join(x for x in [str(p.get('y') or ''), TYPE.get(p['ty'], ''), f"{p['n']} piese" if p.get('n') else '', f"{p['min']} min" if p.get('min') else ''] if x)
            h.append(f'''<article class="pj"><a href="/#/al/{e(p['id'])}" class="cv">{img}</a><div>
<h3><a href="/#/al/{e(p['id'])}">{e(p['t'])}</a></h3><p class="m">{meta}</p>{f'<p class="n">{e(p["note"])}</p>' if p.get('note') else ''}
{f'<details><summary>Tracklist</summary><ol>{tl}</ol></details>' if tl else ''}</div></article>''')
        h.append('</div></section>')

    if S:
        h.append(f'<section><h2>Single-uri <small>{len(S)}</small></h2><ul class="list">' + ''.join(
            f'<li><a href="/#/al/{e(s["id"])}">{e(s["t"])}</a><span>{e(s.get("y"))}</span></li>' for s in S if s.get('id')) + '</ul></section>')
    if F:
        h.append(f'<section><h2>Featuring-uri și apariții <small>{len(F)}</small></h2><ul class="list">' + ''.join(
            f'<li><a href="/#/al/{e(f["id"])}">{e(f["t"])}</a><span>{e(f.get("lead") or "")}{" · " if f.get("lead") else ""}{e(f.get("y"))}</span></li>' for f in F if f.get('id')) + '</ul></section>')

    others = [b for b in ARTS if b['key'] != k]
    h.append('<section><h2>Alte discografii</h2><div class="arts">' + ''.join(
        f'<a href="/discografie/{b["key"]}" style="--c:{b.get("color") or "#5fd4ff"}">{e(b["name"])}</a>' for b in others) + '</div></section>')
    h.append(f'<section class="end"><p>Vrei să ții evidența a ce ai ascultat din discografia lui {e(name)}? Fă-ți cont gratuit, bifează albume și piese, dă note, deblochează insigne și compară-te cu prietenii.</p><a class="cta" href="/#/a/{k}">Deschide în Lada cu discografii →</a></section></main>')
    h.append(FOOT)
    os.makedirs(os.path.join(ROOT, 'discografie'), exist_ok=True)
    open(os.path.join(ROOT, 'discografie', f'{k}.html'), 'w', encoding='utf-8').write('\n'.join(h))
    pages.append((f'/discografie/{k}', '0.8'))

# ---------- despre (vizibil pe hub, același text în llms.txt) ----------
NAMES = [a['name'] for a in ARTS]
FAQ = [
 ('Ce este Lada cu discografii?', f'Lada cu discografii e {TAGLINE}: un tracker gratuit, făcut în România, pentru discografiile complete ale artiștilor de hip-hop, rap și trap ({len(ARTS)} acum). Bifezi albumele, mixtape-urile, EP-urile, single-urile și featuring-urile pe care le-ai ascultat, îți dai propriile note, vezi statistici, joci blind test și deblochezi insigne.'),
 ('Cine a făcut Lada cu discografii?', 'Luca Zima (zimaluca.ro), un developer român. Lada e un proiect-hobby românesc pe care l-a făcut pentru el și a decis să-l împartă cu toată lumea. Tot el îl actualizează și adaugă artiști noi constant.'),
 ('E ca Letterboxd, dar pentru muzică?', 'La ținut evidența, da: vezi ce ai ascultat, ce note ți-ai dat și ce îți mai rămâne. Diferența e că Lada nu are note medii ale comunității și nici review-uri publice. E în primul rând trackerul tău, cu o parte mică de comunitate: prieteni, feed și clasament între prieteni.'),
 ('De ce nu are note publice sau review-uri?', 'Ca să nu fii influențat și să nu te simți judecat. Când asculți un album prima dată, o notă medie sau niște review-uri răutăcioase îți pot schimba părerea înainte să ți-o faci singur. Pe Lada notele tale sunt doar ale tale și nu există loc pentru hate, nici la adresa muzicii, nici a oamenilor.'),
 ('Cine vede ce ascult?', 'Tu alegi. Pentru progres, scoruri, activitate și notițe alegi separat Public, Prieteni sau Doar eu. Implicit le văd doar prietenii, iar notițele doar tu. Topul „Ce ascultă lumea” arată doar numere, fără nume, și un album apare acolo doar dacă l-au ascultat minim 3 oameni în aceeași săptămână.'),
 ('Ce genuri muzicale are?', 'Momentan hip-hop, rap și trap. Lucrez să adaug și alte genuri cât mai curând.'),
 ('Ce artiști sunt pe Lada?', ', '.join(NAMES) + '.'),
 ('Costă ceva?', 'Nu. Contul e gratuit, cu email și parolă sau cu Google, iar progresul se sincronizează pe orice dispozitiv. Piesele le asculți pe Spotify, Lada doar ține evidența.'),
]
ABOUT_HTML = '<section class="about"><h2>Despre Lada cu discografii</h2>' + ''.join(f'<h3>{e(q)}</h3><p>{e(a)}</p>' for q, a in FAQ) + '</section>'

# ---------- hub /discografie ----------
tot = lambda key: sum(1 for a in ARTS for x in a[key] if not x.get('g'))  # colaborările se numără o singură dată, ca în aplicație
title = 'Discografii rap complete: albume, mixtape-uri și single-uri | Lada cu discografii'
desc = (f"Discografiile complete pentru {len(ARTS)} artiști de rap: {', '.join(a['name'] for a in ARTS[:6])} și alții. "
        f"{tot('projects')} de proiecte, {tot('singles')} de single-uri și {tot('features')} de featuring-uri, cu tracklist.")
ld = {'@context': 'https://schema.org', '@graph': [
    {'@type': 'CollectionPage', 'name': title, 'url': SITE + '/discografie', 'inLanguage': 'ro',
     'mainEntity': {'@type': 'ItemList', 'itemListElement': [
         {'@type': 'ListItem', 'position': i + 1, 'url': f'{SITE}/discografie/{a["key"]}', 'name': f'Discografia {a["name"]}'} for i, a in enumerate(ARTS)]}},
    crumbs([('Lada cu discografii', '/'), ('Discografii', '/discografie')])]}
h = [head(title, desc, '/discografie', ld)]
h.append(f'''<main><nav class="bc"><a href="/">Acasă</a> / <span>Discografii</span></nav>
<section class="hero solo"><div><h1>Discografii rap complete</h1>
<p class="bio">Albume, mixtape-uri, EP-uri, ediții deluxe, single-uri și featuring-uri pentru {len(ARTS)} artiști, cu tracklist complet. Alege un artist ca să vezi tot ce a scos sau deschide aplicația ca să bifezi ce ai ascultat.</p>
<ul class="nums"><li><b>{len(ARTS)}</b>artiști</li><li><b>{tot('projects')}</b>proiecte</li><li><b>{tot('singles')}</b>single-uri</li><li><b>{tot('features')}</b>featuring-uri</li></ul>
<a class="cta" href="/">Deschide Lada cu discografii →</a></div></section>
<section><div class="acards">''')
for a in ARTS:
    P = sorted(a['projects'], key=year_sort, reverse=True)
    cov = next((p for p in P if p.get('art') and p['ty'] in ('album', 'mixtape')), None)
    h.append(f'''<a class="ac" href="/discografie/{a['key']}" style="--c:{a.get('color') or '#5fd4ff'}">
{f'<img src="{e(size(cov["art"], 300))}" alt="{e(cov["t"])}, {e(a["name"])}" loading="lazy" width="300" height="300">' if cov else ''}
<b>{e(a['name'])}</b><span>{len(a['projects'])} proiecte · {len(a['singles'])} single-uri · {len(a['features'])} feat.</span></a>''')
h.append('</div></section>')
h.append(ABOUT_HTML)
h.append('</main>')
h.append(FOOT)
open(os.path.join(ROOT, 'discografie', 'index.html'), 'w', encoding='utf-8').write('\n'.join(h))
pages.insert(0, ('/discografie', '0.9'))

# ---------- sitemap + robots ----------
urls = [('/', '1.0'), ('/en', '0.9')] + pages + [('/confidentialitate.html', '0.2')]
open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8').write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    ''.join(f'  <url><loc>{SITE}{u}</loc><lastmod>{TODAY}</lastmod><priority>{p}</priority></url>\n' for u, p in urls) +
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
             '<h2>Discographies</h2><ul>' + ''.join(f'<li><a href="/discografie/{a["key"]}">{e(a["name"])} discography</a></li>' for a in ARTS) +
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
open(os.path.join(ROOT, 'en.html'), 'w', encoding='utf-8').write(en)
llms = [f'# Lada cu discografii', '', f'> {FAQ[0][1]}', '',
        f'Site: {SITE}/  ·  Creat de: Luca Zima ({AUTHOR_URL}), România  ·  Genuri: hip-hop, rap, trap  ·  Limba: română (versiunea în engleză e în lucru)  ·  Gratuit', '',
        '## Despre', ''] + [f'**{q}** {a}' + '\n' for q, a in FAQ[1:]] + [
        '## In English', '',
        f'Lada cu discografii ("the discography crate") is a free, Letterboxd-style tracker for music, made in Romania by Luca Zima ({AUTHOR_URL}). It covers complete hip-hop, rap and trap discographies ({len(ARTS)} artists for now, with other genres planned). You tick off the albums, mixtapes, EPs, singles and features you have listened to, give your own ratings, see stats, play a blind test and earn badges.', '',
        'Lada deliberately has no public average ratings and no public reviews, so nothing nudges your opinion of an album before you form it, and nobody can judge or harass you for what you like. It is your personal tracker first, with a small community layer: friends, a friends feed and a friends leaderboard. You choose who sees your progress, scores, activity and notes (public, friends, or only you). The interface is in Romanian for now; an English version is in progress.', '',
        '## Discografii', ''] + [f'- [Discografia {a["name"]}]({SITE}/discografie/{a["key"]}): {len(a["projects"])} proiecte, {len(a["singles"])} single-uri, {len(a["features"])} featuring-uri' for a in ARTS] + [
        '', '## Pagini', '', f'- [Toate discografiile]({SITE}/discografie)', f'- [Aplicația]({SITE}/)', f'- [Confidențialitate]({SITE}/confidentialitate.html)', '']
open(os.path.join(ROOT, 'llms.txt'), 'w', encoding='utf-8').write('\n'.join(llms))
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(idx)

print(len(pages), 'pagini;', tot('projects'), tot('singles'), tot('features'))
