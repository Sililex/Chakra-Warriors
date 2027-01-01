"""Orman ışık hüzmelerinin ayıklanması (2026-12-31, kullanıcı: "eğitim alanında eski ağaçlardan kalma ışık hüzmesi duruyor").
Hüzme parsel.py'de iki ağaç tacının arasına konur; ağaçlar sonradan kaldırılınca (talim açıklığı, elle kurulan yerler) hüzme boşta kalıyordu.
Çevresinde ağaç kalmayan hüzme silinir: dikerkenki kural (en yakın ağaç 10 m, dördüncüsü 22 m içinde) küçük payla yeniden sorulur. Karelerden ağaç silen her adımdan SONRA koşulur; üst üste koşulabilir.
python plan/isik_ayikla.py [--yaz]"""
import json, sys, zlib, numpy as np
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from scipy.spatial import cKDTree
OUT = 'D:/Naruto 3D Game/godot/data/world/parsel/'
P = json.load(open(OUT + 'parsel.json', encoding='utf8')); X0, Z0, B, N, AD = P['x0'], P['z0'], P['boyut'], P['n'], P['ad']
agac = np.array([a.startswith(('flora_mese', 'flora_broad', 'flora_ladin', 'flora_maple', 'flora_pine', 'tree_', 'pine_', 'momiji', 'willow', 'flora_bambu')) for a in AD])   # parsel.py AGACLAR
KARE = {tuple(j['k']): j for j in P['kare']}; ist = set()
for (a, b), j in KARE.items():
    if j.get('isik'): ist |= {(a + i, b + k) for i in (-1, 0, 1) for k in (-1, 0, 1)}
DF = defaultdict(list); [DF[j['f']].append(j) for k, j in KARE.items() if k in ist]
def oku(f):
    ham = open(OUT + f'kare_{f:02d}.bin', 'rb').read(); C = {}
    for j in DF[f]:
        b = zlib.decompress(ham[j['o']:j['o'] + j['l']]); m = j['buyuk'] + j['kucuk']; a = 6 * N * N
        u = lambda i: np.frombuffer(b, 'u1', m, a + 2 * i * m).astype(int) | (np.frombuffer(b, 'u1', m, a + (2 * i + 1) * m).astype(int) << 8)
        q = agac[u(0)]; C[tuple(j['k'])] = np.c_[u(1) / 43. + X0 + j['k'][0] * B - 200, u(2) / 43. + Z0 + j['k'][1] * B - 200][q]
    return C
T = {}; [T.update(c) for c in ThreadPoolExecutor(6).map(oku, DF)]
top = sil = 0; yer = []
for (a, b), j in KARE.items():
    I = j.get('isik')
    if not I: continue
    A = np.concatenate([T[k] for k in ((a + i, b + l) for i in (-1, 0, 1) for l in (-1, 0, 1)) if k in T] or [np.zeros((0, 2))])
    d = cKDTree(A).query([(p[0], p[2]) for p in I], k=4)[0] if len(A) > 3 else np.full((len(I), 4), 99.); [print('  talim', p, d[i].round(1)) for i, p in enumerate(I) if abs(p[0] - 150) < 95 and abs(p[2] - 1080) < 130]; s = np.where((d[:, 0] < 11) & (d[:, 3] < 24), 2, 0); top += len(I)
    if (s < 2).any():
        n = int((s < 2).sum()); sil += n; yer.append((n, (a, b), [round(v) for v in I[int(np.argmin(s))][:3]])); j['isik'] = [p for p, q in zip(I, s) if q >= 2]
        if not j['isik']: del j['isik']
print('huzme %d, bosta kalan %d, kare %d' % (top, sil, len(yer))); [print(' ', y) for y in sorted(yer, reverse=True)[:25]]
print('talim cevresi silinen', [y for y in yer if abs(y[2][0] - 150) < 200 and abs(y[2][2] - 1080) < 200])
if '--yaz' in sys.argv and sil: json.dump(P, open(OUT + 'parsel.json', 'w'), separators=(',', ':')); print('yazildi')
