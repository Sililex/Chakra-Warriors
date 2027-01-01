"""YOL AGI (2026-12-20): koy kapisindan koy kapisina, egimi ve denizi hesaba katan yollar; arazinin yukseklik haritasina yumusak set / yarma olarak islenir.
Ham harita _tmp/yol_ham/ altinda saklanir: betik her kosuda ondan baslar (ust uste kazimaz). Cikti: roads.json (koy sokaklari korunur), height.bin, biome.png, kopruler.json"""
import os, json, math, shutil, heapq
import numpy as np, scipy.ndimage as nd
from PIL import Image, ImageDraw
W = 'D:/Naruto 3D Game/godot/data/world/'; HAM = 'D:/Naruto 3D Game/_tmp/yol_ham/'; os.makedirs(HAM, exist_ok=True)
for f in ('height.bin', 'biome.png', 'roads.json'):
    if not os.path.exists(HAM + f): shutil.copy2(W + f, HAM + f)
w = json.load(open(W + 'world.json', encoding='utf8')); q = w['world']; RS = q['res']; V = {v['id']: v for v in w['villages']}
H = np.fromfile(HAM + 'dunya_height.bin', '<f4').reshape(q['h'], q['w']).copy(); B = np.asarray(Image.open(HAM + 'dunya_biome.png').convert('RGBA')).copy()
px = lambda x, y: ((x - q['x0']) / RS - .5, (q['y1'] - y) / RS - .5)   # sutun, satir
dun = lambda c, r: (q['x0'] + (c + .5) * RS, q['y1'] - (r + .5) * RS)
VE = (1500., 6200.)   # Sonun Vadisi dogu duzlugu (kanyonun ustu)
BAG = [('konoha', 180, 'tani', 13.9), ('konoha', 260, 'ame', 82.), ('konoha', 260, 'kusa', 133.4), ('tani', 258.6, 'suna', 96.), ('suna', 29.5, 'ame', 181.7), ('ame', 355.8, 'kusa', 185.1), ('kusa', 27.5, 'taki', 211.9), ('taki', 327.9, 'iwa', 107.4),
       ('valley_end', None, 'oto', 204.8), ('oto', 88.4, 'yu', 259.9), ('konoha', 100, 'yu', 186.9), ('yu', 72.4, 'shimo', 233.8), ('shimo', 44.3, 'kumo', 234.2), ('kumo', 287.5, 'tetsu', 111.2), ('konoha', 100, 'nami', 345.2),
       ('konoha', 260, 'konoha_guney', None), ('konoha', 100, 'konoha_guney', None), ('konoha', 100, 'valley_end', None)]   # Konoha'nin tek kapisi guneyde (vadi): bati ve dogu yollari ona baglanir
NOKTA = {'konoha_guney': (-500., -2310.), 'valley_end': VE}


def uc(v, g):   # kapidan cikan koy yolunun bittigi nokta + disariya dogru ikinci nokta
    if g is None: return [NOKTA[v]]
    k = V[v]; a = math.radians(g); R = {'konoha': 1560., 'suna': 1260., 'kumo': 1260., 'iwa': 900., 'ame': 900.}.get(v, 870.)
    return [(k['x'] + math.sin(a) * r, k['y'] + math.cos(a) * r) for r in (R, R + 260.)]


K = 2; h2 = nd.uniform_filter(H, 3)[::K, ::K]; gy, gx = np.gradient(h2, RS * K); egim = np.hypot(gx, gy); deniz = nd.minimum_filter(H, 3)[::K, ::K] < 1.2
mal = 1 + (egim * 9) ** 2 * 1.6 + .9 * (nd.gaussian_filter(h2, 6) / 120).clip(0, 3); mal = np.where(deniz, 26., mal); mal *= .85 + .5 * nd.zoom(np.random.default_rng(5).random((52, 62)), (h2.shape[0] / 52, h2.shape[1] / 62), order=3).clip(0, 1)   # hafif kivrim
yy, xx = np.mgrid[0:h2.shape[0], 0:h2.shape[1]]
for v in V.values():   # koylerin icinden gecilmez
    c, r = px(v['x'], v['y']); mal = np.where(np.hypot(xx - c / K, yy - r / K) * RS * K < v['r'] * 1.12 + 120, 400., mal)
#c, r = px(4300, -3000); mal = np.where(np.hypot(xx - c / K, yy - r / K) * RS * K < 1300, 60., mal)   # Olum Ormani


def ara(A, Z):
    n, m = mal.shape; s = tuple(int(round(t / K)) for t in px(*A)[::-1]); e = tuple(int(round(t / K)) for t in px(*Z)[::-1]); D = np.full(mal.shape, np.inf); D[s] = 0; G = {}; Q = [(0., s)]; enk = float(mal.min())
    while Q:
        f, u = heapq.heappop(Q)
        if u == e: break
        if f - enk * math.dist(u, e) > D[u] + 1e-6: continue
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)):
            t = (u[0] + dy, u[1] + dx)
            if not (0 <= t[0] < n and 0 <= t[1] < m): continue
            y = D[u] + math.hypot(dy, dx) * (mal[u] + mal[t]) / 2
            if y < D[t]: D[t] = y; G[t] = u; heapq.heappush(Q, (y + enk * math.dist(t, e), t))
    P = [e]
    while P[-1] != s: P.append(G[P[-1]])
    return P[::-1]


def yumusat(P, adim=40.):
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; n = max(4, int(d[-1] / adim)); t = np.linspace(0, d[-1], n); Q = np.c_[np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1])]; S = nd.gaussian_filter1d(Q, 4.5, axis=0, mode='nearest'); k = np.minimum(np.arange(n), np.arange(n)[::-1])[:, None] / 9.; k = k.clip(0, 1); return S * k + Q * (1 - k)


YOL, KOP = [], []; HY = H.copy(); AG = np.zeros_like(H); HT = np.zeros_like(H); rr, cc = np.mgrid[0:q['h'], 0:q['w']]
for a, ga, b, gb in BAG:
    A, Z = uc(a, ga), uc(b, gb); P = ara(A[-1], Z[-1])
    for u in P: mal[u] = min(mal[u], .42 if mal[u] < 20 else 4.)   # sonraki yollar var olani paylasir
    P = yumusat([A[0]] + [dun(u[1] * K, u[0] * K) for u in P] + [Z[0]] if len(A) > 1 else A + [dun(u[1] * K, u[0] * K) for u in P[1:]] + [Z[0]])
    c, r = px(P[:, 0], P[:, 1]); hp = nd.map_coordinates(H, [r, c], order=1, mode='nearest'); su = hp < 1.; hd = np.where(su, np.nan, hp); i = np.arange(len(hd)); ok = ~su; hd = np.interp(i, i[ok], hd[ok]); hs = np.maximum(nd.gaussian_filter1d(hd, 5., mode='nearest'), 2.2); 
    for _s in (8., 12., 18., 26., 36.):   # yol en cok %30 egimli: gerekiyorsa daha uzun yumusat (set / yarma)
        if np.abs(np.diff(hs)).max() < 12.: break
        hs = np.maximum(nd.gaussian_filter1d(hd, _s, mode='nearest'), 2.2)
    _k = (np.minimum(np.arange(len(hs)), np.arange(len(hs))[::-1]) / 8.).clip(0, 1); hs = hs * _k + np.where(_k < 1, np.where(np.arange(len(hs)) < len(hs) / 2, hd[0], hd[-1]), 0) * (1 - _k)
    j = 0
    while j < len(su):   # denizi gecen parca: kopru
        if not su[j]: j += 1; continue
        e = j
        while e + 1 < len(su) and su[min(e + 1, len(su) - 1)]: e += 1
        if e - j < 12: su[j:e + 1] = False; j = e + 1; continue   # dar koy: kopru degil, kiyi setinden gecer
        s0, s1 = max(j - 1, 0), min(e + 1, len(su) - 1); KOP.append([[round(float(P[t][0]), 1), round(float(P[t][1]), 1), round(float(max(hs[t], 6.)), 1)] for t in range(s0, s1 + 1)]); j = e + 1
    for t in range(len(P)):
        if su[t]: continue
        c0, r0 = int(c[t]), int(r[t]); k = (slice(max(r0 - 6, 0), r0 + 8), slice(max(c0 - 6, 0), c0 + 8)); d = np.hypot(cc[k] - c[t], rr[k] - r[t]) * RS; m = np.clip(1 - (d - 34) / 130, 0, 1); m = m * m * (3 - 2 * m); y = m > AG[k]; HT[k] = np.where(y, hs[t], HT[k]); AG[k] = np.maximum(AG[k], m)
    YOL.append(dict(a=a, b=b, kind='road', pts=[[round(float(x), 1), round(float(y), 1)] for x, y in P])); L = np.hypot(*np.diff(P, axis=0).T).sum(); print(a, '->', b, round(L / 1000, 1), 'km', 'deniz', int(su.sum()) * 40, 'm', 'dik en cok', round(float(np.abs(np.diff(hs)).max() / 40), 2))
koru = np.zeros(H.shape, bool)   # koylerin kendi duzlugu bozulmaz
for v in V.values(): c, r = px(v['x'], v['y']); koru |= np.hypot(cc - c, rr - r) * RS < v['r']
AG = np.where(koru, 0, AG); HT = nd.gaussian_filter(np.where(AG > 0, HT, H), 1.); H2 = H * (1 - AG) + HT * AG; H2.astype('<f4').tofile(W + 'height.bin'); H2.astype('<f4').tofile(HAM + 'yol_height.bin')
B[..., 3] = (B[..., 3] * (1 - np.clip(AG * 1.25, 0, 1))).astype('uint8'); Image.fromarray(B, 'RGBA').save(W + 'biome.png'); Image.fromarray(B, 'RGBA').save(HAM + 'yol_biome.png')   # parsel.py bunlardan baslar
ES = [r for r in json.load(open(HAM + 'roads.json')) if r['a'] == r['b']];   # eski haritanin ulke yollari (denize giden Son Vadisi yolu, bos kalan eski Olum Ormani yolu) alinmaz
YOL.append(dict(a='konoha', b='konoha_guney', kind='road', pts=[[-500., float(y)] for y in range(-2080, -2320, -20)] + [[-500., -2310.]]))   # vadi yolunun ucu -> ulke yolu
json.dump(ES + YOL, open(W + 'roads.json', 'w'), separators=(',', ':')); json.dump(KOP, open(W + 'kopruler.json', 'w'), separators=(',', ':')); print('kopru', len(KOP), [len(k) * 40 for k in KOP])
im = np.where((H < 0)[..., None], [52, 92, 150], (np.clip(H / 260, 0, 1)[..., None] * [150, 140, 110] + [90, 120, 80])).clip(0, 255).astype('uint8'); im = Image.fromarray(im); d = ImageDraw.Draw(im)
for y in YOL: d.line([px(*p) for p in y['pts']], fill=(255, 230, 150), width=5)
for k in KOP: d.line([px(p[0], p[1]) for p in k], fill=(230, 60, 40), width=7)
for v in V.values(): c, r = px(v['x'], v['y']); d.ellipse([c - 12, r - 12, c + 12, r + 12], (230, 30, 30)); d.text((c + 14, r), v['id'], (255, 255, 255))
im.resize((1500, 1250), Image.LANCZOS).save('D:/Naruto 3D Game/_tmp/sehir/yollar.png')
