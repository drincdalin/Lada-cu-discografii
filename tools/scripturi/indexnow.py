"""Anunță Bing (și Copilot, ChatGPT search, Yandex, Seznam) că paginile din sitemap s-au schimbat. Protocolul IndexNow.

Rulare (din folderul proiectului, după ce s-a publicat pe Vercel):  python tools/scripturi/indexnow.py
Pe GitHub rulează singur după fiecare actualizare de lansări.
Cheia e publică prin design: fișierul /f41d7ac9331d758c7aec65dae3a682eb.txt de pe site dovedește că site-ul e al tău.
"""
import json, os, re, urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SITE = 'https://lada-cu-discografii.vercel.app'
KEY = 'f41d7ac9331d758c7aec65dae3a682eb'

urls = re.findall(r'<loc>([^<]+)</loc>', open(os.path.join(ROOT, 'public', 'sitemap.xml'), encoding='utf-8').read())
body = json.dumps({'host': SITE.split('//')[1], 'key': KEY, 'keyLocation': f'{SITE}/{KEY}.txt', 'urlList': urls}).encode()
req = urllib.request.Request('https://api.indexnow.org/indexnow', data=body, headers={'Content-Type': 'application/json; charset=utf-8'})
try:
    with urllib.request.urlopen(req, timeout=30) as r:
        print(f'IndexNow: {len(urls)} adrese trimise, răspuns {r.status}')
except urllib.error.HTTPError as e:
    print(f'IndexNow: răspuns {e.code} ({e.read()[:200]!r})')
