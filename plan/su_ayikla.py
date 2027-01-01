"""Planli koylerde suyun dibine dusen esyayi ayiklar: kopru basindaki fener / kaldirim tasi / tezgah dere yatagina konuyordu (2026-12-31).
Sazlik ve bataklik otu sig suda (1.2 m'ye dek) kalir. Koy plani / sokak esyasi yeniden uretilince EN SON kosulur: python plan/su_ayikla.py"""
import json, glob, os, math, collections
import numpy as np
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'godot/data/world/sehir/')
SAZ = ('gc_reeds', 'gc_water', 'reed', 'lily')


def derinlik(v, d):
    H = np.fromfile(S + v + '_arazi.bin', '<f4').reshape(900, 900); t = 0. if isinstance(d['taban'], str) else float(d['taban'])
    P = np.array([[q[0], q[1], t + q[2], q[3]] for s in d.get('dere', []) for q in s]).reshape(-1, 4)
    G = [(g[0], g[1], t + g[2], g[3], g[4]) for g in d.get('gol', [])]

    def f(x, z):
        i, j = int((x + 900) / 2), int((z + 900) / 2); y = -1e9
        if not (0 <= i < 900 and 0 <= j < 900): return 0.
        if len(P):
            r = np.hypot(P[:, 0] - x, P[:, 1] - z); k = int(r.argmin())
            if r[k] < P[k, 3] + 1: y = P[k, 2]
        for g in G:
            if ((x - g[0]) / g[3]) ** 2 + ((z - g[1]) / g[4]) ** 2 < 1: y = max(y, g[2])
        return float(max(0., y - H[j, i]))
    return f


for p in sorted(glob.glob(S + '*_arazi.bin')):
    v = os.path.basename(p)[:-10]; yol = S + v + '.json'; ham = open(yol, encoding='utf8').read(); d = json.loads(ham); f = derinlik(v, d); c = collections.Counter()

    def kalir(e):
        ok = f(e[1], e[2]) <= (1.2 if e[0].startswith(SAZ) else .35)
        if not ok: c[e[0]] += 1
        return ok
    for l in [d.get('esya', []), d.get('agac', []), (d.get('sokak') or {}).get('esya', [])]: l[:] = [e for e in l if kalir(e)]
    if c:
        open(yol, 'w', encoding='utf8', newline='').write(json.dumps(d, ensure_ascii=False, separators=(',', ':') if '": ' not in ham[:3000] else (', ', ': ')))
        print(v, sum(c.values()), c.most_common(4))
