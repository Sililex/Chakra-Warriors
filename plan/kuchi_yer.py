"""Kuchiyose salonlarini (plan/blender/kuchi/kuchi.py) sehir planindaki ayrilmis parsele yazar.
Sehir plani (plan/sehir_<koy>.py) yeniden uretilince TEKRAR kosulur. python plan/kuchi_yer.py"""
import json, glob, os, re
K = 'D:/Naruto 3D Game/'; S = K + 'godot/data/world/sehir/'
def yaz(f, d, bos): open(f, 'w', encoding='utf8').write(json.dumps(d, ensure_ascii=False, separators=bos))
def bosluk(f): t = open(f, encoding='utf8').read(4000); return (', ', ': ') if '": ' in t else (',', ':')
for f in sorted(glob.glob(K + '_tmp/kuchi/*.json')):
    v = os.path.basename(f)[:-5]
    if v == 'kumo_plan': continue
    if v == 'konoha':   # salon eski simge yapisinin adiyla durur (konoha_bl.gd _landmarks); yalniz cephesini kapatan agaclar kalkar
        g = S + 'konoha.json'; t = open(g, encoding='utf8').read(); d = json.loads(t); n0 = len(d['agac']); d['agac'] = [e for e in d['agac'] if not (30 < e[1] < 62 and 34 < e[2] < 70)]
        if len(d['agac']) != n0: yaz(g, d, bosluk(g)); print('konoha: kalkan agac', n0 - len(d['agac']))
        continue
    ad, fp, yuk = json.load(open(f))
    if v == 'suna':
        g = K + 'godot/scripts/world/s2_olcu.gd'; t = open(g, encoding='utf8').read()
        t = re.sub(r'"s2_kuchi": (\[[^\]]*\]|[\d.]+), ', '', t); t = t.replace('const FP := {', 'const FP := {"s2_kuchi": %s, ' % json.dumps(fp), 1).replace('const YUK := {', 'const YUK := {"s2_kuchi": %s, ' % yuk, 1); open(g, 'w', encoding='utf8', newline='').write(t)
    else:
        g = S + v + '_olcu.json'; d = json.load(open(g, encoding='utf8')); b = bosluk(g); d['FP'][ad] = fp; d['YUK'][ad] = yuk; yaz(g, d, b)
    if v == 'kumo': continue
    g = S + v + '.json'; b = bosluk(g); d = json.load(open(g, encoding='utf8')); d['oda']['contract_hall'][0] = ad; yaz(g, d, b); print(v, d['oda']['contract_hall'])
# Kumo: Merkez Raf'taki evlerden meydana en yakin olan yayvan binanin yeri salona ayrilir
g = K + 'godot/data/world/kumo_plan.json'; b = bosluk(g); d = json.load(open(g, encoding='utf8'))
if not any(q['a'] == 'kumo_contract' for q in d['b']):
    say = {}
    for q in d['b']: say[q['a']] = say.get(q['a'], 0) + 1
    c = next(n for n in d['needles'] if n['id'] == 'center'); L = [q for q in d['b'] if q['n'] == 'center' and q.get('m') and say[q['a']] > 2]
    print('aday', len(L)); L.sort(key=lambda q: (q['x'] - c['x']) ** 2 + (q['z'] - c['z']) ** 2); q = L[0]; print('kumo', q); q['a'] = 'kumo_contract'; q['m'] = 'ku_kuchi'; q['ms'] = 1.; yaz(g, d, b)
