"""Textele în engleză pentru Lada (bio, momente, note la proiecte).

  python bilingv.py export        -> scrie de-tradus.json (tot ce e în română și încă n-are engleză)
  python bilingv.py merge en.json -> pune traducerile în data.js (bio_en, moments_en, note_en)
  python bilingv.py check         -> spune ce mai lipsește în engleză

Rulează din orice folder; găsește singur data.js (două foldere mai sus).
"""
import json, os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DATA = os.path.join(ROOT, 'data.js')
HERE = os.path.dirname(os.path.abspath(__file__))
KINDS = ('projects', 'singles', 'features')


def load():
    s = open(DATA, encoding='utf-8').read()
    pre, body = s.split('=', 1)
    return pre + '=', json.loads(body.strip().rstrip(';'))


def save(pre, d):
    open(DATA, 'w', encoding='utf-8').write(pre + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + ';\n')


def items(a):
    for k in KINDS:
        for it in a.get(k, []):
            yield it


def note_ids(d, only_missing):
    """Notele unice (același text apare la colaborări de două ori) -> n1, n2, ... și lista de iteme."""
    texts, where = {}, {}
    for a in d['artists']:
        for it in items(a):
            t = it.get('note')
            if not t or (only_missing and it.get('note_en')):
                continue
            if t not in texts:
                texts[t] = f'n{len(texts) + 1}'
            where.setdefault(texts[t], []).append(it['id'])
    return {v: k for k, v in texts.items()}, where


def export():
    _, d = load()
    out = {'artists': {}, 'notes': {}}
    for a in d['artists']:
        e = {}
        if a.get('bio') and not a.get('bio_en'):
            e['bio'] = a['bio']
        if a.get('moments') and not a.get('moments_en'):
            e['moments'] = a['moments']
        if e:
            out['artists'][a['key']] = {'name': a['name'], **e}
    notes, where = note_ids(d, True)
    out['notes'] = notes
    json.dump(out, open(os.path.join(HERE, 'de-tradus.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(where, open(os.path.join(HERE, '_unde-sunt-notele.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    chars = sum(len(json.dumps(v, ensure_ascii=False)) for v in out['artists'].values()) + sum(len(v) for v in notes.values())
    print(f"de-tradus.json: {len(out['artists'])} artiști, {len(notes)} note, ~{chars} caractere")


def merge(path):
    pre, d = load()
    en = json.load(open(path, encoding='utf-8'))
    where = json.load(open(os.path.join(HERE, '_unde-sunt-notele.json'), encoding='utf-8'))
    A = {a['key']: a for a in d['artists']}
    I = {it['id']: it for a in d['artists'] for it in items(a)}
    errs, n_a, n_n = [], 0, 0
    for key, e in (en.get('artists') or {}).items():
        a = A.get(key)
        if not a:
            errs.append(f'artist necunoscut: {key}'); continue
        bio = e.get('bio_en') or e.get('bio')
        mom = e.get('moments_en') or e.get('moments')
        if mom:  # verific tot înainte să scriu ceva, ca un artist să intre ori complet, ori deloc
            ro = a.get('moments') or []
            if len(mom) != len(ro) or any(int(x[0]) != int(y[0]) for x, y in zip(mom, ro)):
                errs.append(f'{key}: momentele nu au aceiași ani ca în română, artistul a fost sărit'); continue
        if bio:
            a['bio_en'] = bio.strip()
        if mom:
            a['moments_en'] = [[int(y), t.strip()] for y, t in mom]
        n_a += 1
    for nid, t in (en.get('notes') or {}).items():
        ids = where.get(nid)
        if not ids:
            errs.append(f'notă necunoscută: {nid}'); continue
        for i in ids:
            if i in I:
                I[i]['note_en'] = t.strip()
        n_n += 1
    if errs:
        print('Probleme:\n  ' + '\n  '.join(errs))
    save(pre, d)
    print(f'Gata: {n_a} artiști, {n_n} note puse în data.js')
    check()


def check():
    _, d = load()
    miss_a = [a['key'] for a in d['artists'] if (a.get('bio') and not a.get('bio_en')) or (a.get('moments') and not a.get('moments_en'))]
    miss_n = sum(1 for a in d['artists'] for it in items(a) if it.get('note') and not it.get('note_en'))
    print(f'Lipsesc în engleză: {len(miss_a)} artiști {miss_a if miss_a else ""}, {miss_n} note')


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'check'
    {'export': export, 'check': check}.get(cmd, lambda: merge(sys.argv[2]) if cmd == 'merge' else print(__doc__))()
