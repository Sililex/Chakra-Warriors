"""HAM HARITA DUZELTMESI (2026-12-23): eski dunyadan kalan 1,6 m'lik dumduz guney ovalari (216 km2) uretici tarafindan deniz sayilip hic islenmiyordu; kuzey / guney
birlesme satirinda (z = 0) kiyi cetvelle cizilmis gibiydi; Nami ve Uzushio'nun denizi karanin ortasinda yuvarlak goldu. Burada: ova yukselir, kiyi girintili olur,
iki ada koyunun denizi gercek denize acilir. Hep yol_height_1220.bin'den baslar. python plan/ham_duzelt.py -> plan/dogal.py -> kumul -> parsel -> koy_taban"""
import json, numpy as np, scipy.ndimage as nd
from PIL import Image
KOK = 'D:/Naruto 3D Game/'; K = KOK + '_tmp/yol_ham/'; w = json.load(open(KOK + 'godot/data/world/world.json', encoding='utf8')); q = w['world']; RS, X0, Z0 = q['res'], q['x0'], -q['y1']; HW, HH = q['w'], q['h']
B = np.fromfile(K + 'yol_height_1220.bin', '<f4').reshape(HH, HW).astype(float); H = B.copy(); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
R = np.random.default_rng(1223); gur1 = lambda n, o: (lambda a: (a - a.mean()) / a.std())(nd.gaussian_filter1d(R.standard_normal(n), o)); gur2 = lambda o: (lambda a: (a - a.mean()) / a.std())(nd.gaussian_filter(R.standard_normal((HH, HW)), o))
SAT = np.arange(HH)[:, None]; L0 = 1190
# 1) duz kiyi: guney parcanin ust siniri denizde bittigi yerlerde kiyi iceri dogru girintili cizilir
kuz_deniz = (B[L0 - 6:L0 - 2] < .5).all(0); guney_kara = (B[L0 + 2:L0 + 6] > .5).all(0); duz = kuz_deniz & guney_kara; et, n = nd.label(nd.binary_closing(duz, iterations=6))
for i in range(1, n + 1):
    x = np.flatnonzero(et == i)
    if len(x) < 8: continue
    a, b = x[0], x[-1] + 1; m = b - a; u = np.minimum(np.arange(m) + 1, 999); v = np.arange(m)[::-1] + 1; bk = B[L0 - 3:L0 + 3, max(a - 4, 0)].max() > 2; ks = B[L0 - 3:L0 + 3, min(b + 3, HW - 1)].max() > 2
    if m < 110 and B[L0 + 14:L0 + 26, a:b].max() < .5: H[L0 - 6:L0 + 22, a - 4:b + 4] = np.minimum(H[L0 - 6:L0 + 22, a - 4:b + 4], -8); print('ada artigi silindi', a, b); continue
    c = 17 + 9 * gur1(m, 16) + 3.2 * gur1(m, 5) + 1.2 * gur1(m, 1.6); c = np.maximum(c, 1.5)
    if bk: c = c * ss(0, 26, u)
    if ks: c = c * ss(0, 26, v)
    yeni = L0 + c; s = SAT[L0 - 4:L0 + 60] - yeni[None]; H[L0 - 4:L0 + 60, a:b] = np.where(s < 0, np.minimum(H[L0 - 4:L0 + 60, a:b], np.maximum(-9, s * 2.2)), np.minimum(H[L0 - 4:L0 + 60, a:b], 1.2 + s * 1.6)); print('kiyi', a, b, 'girinti sutun ort %.0f en cok %.0f m' % (c.mean() * RS, c.max() * RS))
# 2) Nami ve Uzushio: koyun denizi gercek denize acilir (huni bicimli koy)
V = {v['id']: (v['x'], -v['y']) for v in w['villages']}; xs, zs = X0 + (np.arange(HW) + .5) * RS, Z0 + (np.arange(HH) + .5) * RS; X, Z = np.meshgrid(xs, zs); g1, g2 = gur2(9), gur2(3)
def koy_ac(ad, P, G):   # P: koyden denize orta cizgi (koye gore), G: yari genislik
    ox, oz = V[ad]; P = np.array(P, float); t = np.linspace(0, 1, 90) * (len(P) - 1); i = np.minimum(t.astype(int), len(P) - 2); f = (t - i)[:, None]; C = P[i] * (1 - f) + P[i + 1] * f; g = np.interp(t, np.arange(len(G)), G); D = np.full(X.shape, 1e9)
    for (cx, cz), r in zip(C, g): D = np.minimum(D, np.hypot(X - ox - cx, Z - oz - cz) - r)
    D = D + g1 * 70 + g2 * 26; H[:] = np.where(D < 0, np.minimum(H, np.maximum(-9, D / 14 - .5)), np.where(D < 260, np.minimum(H, 1.3 + D * .05), H)); print(ad, 'koyu acildi, deniz km2 %.1f' % ((D < 0).sum() * RS * RS / 1e6))
koy_ac('nami', [(-560, 560), (-1100, 1150), (-1750, 1900), (-2500, 2900), (-3100, 3800)], [330, 330, 430, 640, 900])
koy_ac('uzushio', [(600, 560), (1000, 900), (1500, 1400), (2100, 2000)], [200, 260, 380, 560])
# 3) dumduz ovalar: denizden iceri dogru yukselen, hafif dalgali kiyi ovasi (uretici artik kara sayar ve isler)
kara = H > .5; dz = nd.distance_transform_edt(kara) * RS; kv = np.full(X.shape, 1e9)
for ad, (x, z) in V.items(): kv = np.minimum(kv, np.hypot(X - x, Z - z) - (1650 if ad == 'konoha' else 1150))
ova = 2.3 + 6.2 * ss(70, 760, dz) + 1.3 * g1 * ss(150, 600, dz); H = np.where(kara & (dz > 40), H + (np.maximum(H, ova) - H) * ss(0, 420, kv), H)
once = ((B >= .5) & (B < 2)).sum(); son = ((H >= .5) & (H < 2)).sum(); print('dumduz kare once %d (%.0f km2) sonra %d (%.0f km2)' % (once, once * RS * RS / 1e6, son, son * RS * RS / 1e6)); H.astype('<f4').tofile(K + 'yol_height.bin')
Y = [np.array([(p[0], -p[1]) for p in r['pts']]) for r in json.load(open(KOK + 'godot/data/world/roads.json'))]; Y = np.vstack(Y); i, j = ((Y[:, 1] - Z0) / RS).astype(int), ((Y[:, 0] - X0) / RS).astype(int); s = (H[i, j] < .5) & (B[i, j] > .5); print('denizde kalan yol noktasi', int(s.sum()), [tuple(p.round()) for p in Y[s][:12]])
c = np.zeros(H.shape + (3,), 'u1'); c[H < .5] = (60, 90, 160); c[(H >= .5) & (H < 2)] = (230, 60, 40); c[(H >= 2) & (H < 9)] = (200, 200, 90); c[H >= 9] = (110, 150, 95); Image.fromarray(c).crop((0, 1050, 2400, 1900)).resize((1600, 566)).save(KOK + '_tmp/kenar/kiyi2.png')
