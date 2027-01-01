# Nehir / dere yataginda su altinda kalan kara bitkilerini kare paketlerinden cikarir (2026-12-31 kullanici: "su yollarini kontrol et").
# plan/parsel.py (ya da parsel_el_yaz.py) kareleri yeniden yazinca bundan sonra kosulur:  python plan/parsel_su.py --yaz
import json, zlib, sys, os, collections, numpy as np
from scipy.spatial import cKDTree
W = 'godot/data/world/'; YAZ = '--yaz' in sys.argv; d = json.load(open(W + 'parsel/parsel.json', encoding='utf8')); n, ad = d['n'], d['ad']; nn = n * n
SU_BITKI = ('reed', 'lily', 'algae', 'swamp', 'mangrove', 'kiyi', 'beach', 'mercan', 'yosun', 'water')
KARA = np.array([a.startswith(('flora_', 'tree_', 'pine_', 'willow', 'dead_tree', 'birch', 'momiji', 'gc_', 'bush', 'date_palm')) and not any(s in a for s in SU_BITKI) for a in ad])
def dizi(L):   # nokta dizisi; kot komsularin en alcagi (selale ustu / alti karismasin)
    o = []
    for p in L:
        p = np.array([q[:4] for q in p], float)
        if len(p) < 2: continue
        y = p[:, 2]; p[:, 2] = np.minimum(np.minimum(np.r_[y[0], y[:-1]], np.r_[y[1:], y[-1]]), y)
        for t in np.arange(0, 1, .25): o.append(p[:-1] * (1 - t) + p[1:] * t)
    return np.vstack(o) if o else np.zeros((0, 4))
NE = dizi(json.load(open(W + 'nehirler.json'))); DE = dizi([L for b in d['kare'] for L in b['dere']]); print('nokta', len(NE), len(DE)); P = np.vstack([NE, DE]); T = cKDTree(P[:, :2])
C = collections.Counter(); yeni = {}; ic = {}; kar = 0
for f in sorted({b['f'] for b in d['kare']}): ic[f] = open(W + 'parsel/kare_%02d.bin' % f, 'rb').read()
for b in d['kare']:
    ham = ic[b['f']][b['o']:b['o'] + b['l']]; ox, oz = d['x0'] + b['k'][0] * 1120, d['z0'] + b['k'][1] * 1120
    if T.query((ox + 560, oz + 560))[0] < 1100:
        p = np.frombuffer(zlib.decompress(ham), np.uint8); z = p[:nn].astype(int) | (p[nn:2 * nn].astype(int) << 8); v = ((z >> 1) ^ (-(z & 1))).reshape(n, n); v[:, 0] = np.cumsum(v[:, 0]); H = (np.cumsum(v, 1) & 65535) * .02 - 100
        m = b['buyuk'] + b['kucuk']; q = 6 * nn; K = p[q:q + 13 * m].reshape(13, m); al = lambda c: K[2 * c].astype(int) | (K[2 * c + 1].astype(int) << 8); X, Z = ox - 200 + al(1) / 43, oz - 200 + al(2) / 43
        D, k = T.query(np.c_[X, Z]); s = P[k]; u, w = np.clip((X - ox) / 4, 0, n - 1.01), np.clip((Z - oz) / 4, 0, n - 1.01); i, j = u.astype(int), w.astype(int); u = u - i; w = w - j
        yer = (H[j, i] * (1 - u) + H[j, i + 1] * u) * (1 - w) + (H[j + 1, i] * (1 - u) + H[j + 1, i + 1] * u) * w
        at = KARA[al(0)] & (D < s[:, 3] * .5) & (yer < s[:, 2] - .3)
        if at.any():
            assert len(p) == q + 13 * m, (len(p), q, m)
            for g in np.where(at)[0]: C[ad[al(0)[g]]] += 1
            kal = ~at; b['buyuk'], b['kucuk'] = int(kal[:b['buyuk']].sum()), int(kal[b['buyuk']:].sum()); r = p[:q].tobytes() + K[:, kal].tobytes(); ham = zlib.compress(r, 9); b['n'] = len(r); kar += 1
    B = yeni.setdefault(b['f'], bytearray()); b['o'], b['l'] = len(B), len(ham); B += ham
print('kare', kar, 'cikan', sum(C.values()), C.most_common(20))
if YAZ:
    for f, B in yeni.items(): open(W + 'parsel/kare_%02d.bin' % f, 'wb').write(B)
    json.dump(d, open(W + 'parsel/parsel.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('YAZILDI')
