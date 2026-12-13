# Leaga acelasi proiect/single aparut la mai multi artisti (colaborari): seteaza 'g' = id-ul canonic
import json,re,collections,unicodedata,sys
import os
F=os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'data.js'))
t=open(F,encoding='utf-8').read(); pre,post=t[:t.index('{')],t[t.rindex('}')+1:]
d=json.loads(t[t.index('{'):t.rindex('}')+1])
def nt(s):
    s=unicodedata.normalize('NFKD',s.lower()); s=''.join(c for c in s if not unicodedata.combining(c))
    s=re.sub(r'\((feat|with|ft)[^)]*\)|\[(feat|with)[^\]]*\]','',s); return re.sub(r'[^a-z0-9]','',s)
def arts(s):
    s=unicodedata.normalize('NFKD',(s or '').lower()); s=''.join(c for c in s if not unicodedata.combining(c))
    return {re.sub(r'[^a-z0-9$]','',x) for x in re.split(r',|&|\band\b|\bfeat\.?|\bwith\b|\(|\)',s) if x.strip()}
par={}
def find(x):
    while par.setdefault(x,x)!=x: par[x]=par[par[x]]; x=par[x]
    return x
def uni(a,b):
    ra,rb=find(a),find(b)
    if ra!=rb: par[rb]=ra  # primul ramane canonic
order=[]; info={}
for a in d['artists']:
    for p in a['projects']+a['singles']+a['features']:
        p.pop('g',None)
for a in d['artists']:
    for kind in ('projects','singles','features'):
        for p in a[kind]:
            if 'id' not in p: continue
            order.append(p['id']); find(p['id'])
            info[p['id']]=(a['key'],a['name'],kind,p)
# proiecte: acelasi album Spotify la artisti diferiti
by=collections.defaultdict(list)
for i in order:
    k,n,kind,p=info[i]
    if kind=='projects' and p.get('sp'): by[p['sp']].append(i)
for L in by.values():
    for x in L[1:]:
        if info[x][0]!=info[L[0]][0]: uni(L[0],x)
# single-uri si featuring-uri: acelasi titlu+an, artisti compatibili
by=collections.defaultdict(list)
for i in order:
    k,n,kind,p=info[i]
    if kind!='projects': by[(nt(p['t']),p.get('y'))].append(i)
def compat(x,y):
    kx,nx,cx,px=info[x]; ky,ny,cy,py=info[y]
    if cx=='singles' and cy=='singles': return kx!=ky
    if cx=='singles': kx,nx,cx,px,ky,ny,cy,py=ky,ny,cy,py,kx,nx,cx,px
    if cy=='singles': return bool(arts(ny)&arts(px.get('lead')))
    return bool(arts(px.get('lead'))&arts(py.get('lead')))
for L in by.values():
    for i in range(len(L)):
        for j in range(i+1,len(L)):
            if compat(L[i],L[j]): uni(L[i],L[j])
groups=collections.defaultdict(list)
for i in order: groups[find(i)].append(i)
n=0
for root,L in groups.items():
    if len(L)<2: continue
    canon=L[0]
    for x in L[1:]: info[x][3]['g']=canon; n+=1
    if '-v' in sys.argv: print([f"{info[x][0]}:{info[x][3]['t']}" for x in L])
open(F,'w',encoding='utf-8').write(pre+json.dumps(d,ensure_ascii=False,separators=(',',':'))+post)
print('legate',n,'grupuri',sum(1 for L in groups.values() if len(L)>1))
