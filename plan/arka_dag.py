"""KONOHA'NIN ARKASI (2026-12-20): eski haritadan kalan dikdortgen plato yerine akarsu asindirmasiyla bicimlenen siradag.
Kayaligin tepesi (koy karesi) sabit kalir, sirtlar kuzeye yukselir, vadiler kiyiya iner. yollar.py height.bin'i yazdiktan SONRA kosulur
(yollar.py kendisi cagirir). Girdi _tmp/yol_ham/height_yol.bin (yollar.py ciktisi), cikti godot/data/world/height.bin"""
import json, os, shutil, heapq
import numpy as np, scipy.ndimage as nd
from PIL import Image
W = 'D:/Naruto 3D Game/godot/data/world/'; G = 'D:/Naruto 3D Game/_tmp/yol_ham/height_yol.bin'
if not os.path.exists(G): shutil.copy2(W + 'height.bin', G)
q = json.load(open(W + 'world.json', encoding='utf8'))['world']; RS = q['res']; H = np.fromfile(G, '<f4').reshape(q['h'], q['w']).astype(float)
r0, r1 = int((q['y1'] - 3900) / RS), int((q['y1'] - 200) / RS); c0, c1 = int((-3000 - q['x0']) / RS), int((2000 - q['x0']) / RS); h0 = H[r0:r1, c0:c1].copy(); n, m = h0.shape
r, c = np.mgrid[0:n, 0:m]; X = q['x0'] + (c + c0 + .5) * RS; Y = q['y1'] - (r + r0 + .5) * RS; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
# 1) plato kaldirilir: cevredeki arazi iceri dogru uzatilir (Laplace)
PL = (X > -2180) & (X < 1200) & (Y > 560) & (Y < 3330); b = h0.copy(); i = nd.distance_transform_edt(PL, return_distances=False, return_indices=True); b = np.where(PL, b[i[0], i[1]], b)
for _ in range(4000): b = np.where(PL, nd.convolve(b, np.array([[0, .25, 0], [.25, 0, .25], [0, .25, 0]]), mode='nearest'), b)
rg = np.random.default_rng(7)
def gur(s): z = nd.zoom(rg.random((n // s + 4, m // s + 4)), s, order=3)[:n, :m]; return (z - z.mean()) / z.std()
b = np.where(PL, b + (gur(14) * 9 + gur(6) * 4) * ss(0, 8, nd.distance_transform_edt(PL)), b)
KARE = (X > -1700) & (X < 700) & (Y > 380) & (Y < 950)   # koy karesi: kayaligin tepesi
# 2) akarsu asindirmasi: deniz, cevre ve kayaligin tepesi taban; arada yukselen kutle
z = np.where(KARE, 172., b); KARE &= (Y < 900 + gur(10) * 22) & (np.abs(X + 500) < 1130 + gur(8) * 60); sabit = KARE | ~PL | (b < 1.); z = np.where(sabit, z, np.maximum(z, 2) + rg.random((n, m)) * 6)
gx = (X + 450 + gur(18) * 190) / 1300; gy = (Y - 1500 + gur(18) * 170) / 830; U = ss(0, 520, Y - 900) * .75 + .25; U = U * np.exp(-(gx ** 2) ** 1.25 - (gy ** 2) ** 1.1) * (1 + .22 * gur(10)); U = np.clip(U, .02, None) * 2.3
KM = [(-1, -1, 1.414), (-1, 0, 1.), (-1, 1, 1.414), (0, -1, 1.), (0, 1, 1.), (1, -1, 1.414), (1, 0, 1.), (1, 1, 1.414)]; sb = sabit.ravel(); N = n * m
for it in range(110):
    z = np.where(sabit, z, z + U); zz = z.ravel().tolist(); al = [None] * N; sira = []; hp = [(zz[k], k) for k in np.flatnonzero(sb)]; gor = sb.copy().tolist(); heapq.heapify(hp)
    while hp:   # cukursuz akis agaci (oncelikli tasma)
        v, k = heapq.heappop(hp); sira.append(k); y0, x0 = divmod(k, m)
        for dy, dx, L in KM:
            a, e = y0 + dy, x0 + dx
            if 0 <= a < n and 0 <= e < m and not gor[a * m + e]: j = a * m + e; gor[j] = True; al[j] = (k, L); heapq.heappush(hp, (max(zz[j], v), j))
    A = [1.] * N
    for k in reversed(sira):
        if al[k]: A[al[k][0]] += A[k]
    for k in sira:
        if al[k]: j, L = al[k]; f = .034 * A[k] ** .45 / L; zz[k] = (zz[k] + f * min(zz[j], zz[k])) / (1 + f)
    z = np.array(zz).reshape(n, m); z = np.where(sabit, z, z + .06 * nd.laplace(z))
print('tepe', round(z.max()), 'ort', round(z[PL & ~sabit].mean()))
# 3) kenarlar yumusar; koy karesinin ici ve cevre eski degerinde
z = np.where(PL, nd.gaussian_filter(z, .7), z); ic = ss(0, 6, nd.distance_transform_edt(PL)); z = np.where(PL, b * (1 - ic) + z * ic, h0)
yz = ss(-60, 260, Y - 420); z = h0 * (1 - yz) + z * yz; H[r0:r1, c0:c1] = z; H.astype('<f4').tofile(W + 'height.bin')
g = np.hypot(*np.gradient(z, RS)); print('egim %50/95/100', [round(float(v), 2) for v in np.percentile(g[PL], (50, 95, 100))])
if __name__ == '__main__':
    def gol(v): gy, gx = np.gradient(nd.zoom(v, 6, order=1), RS / 6); s = (.62 + (gx * .7 + gy * .7) * .75).clip(.12, 1.15); t = nd.zoom(v, 6, order=1); k = np.where((t < .5)[..., None], [60, 110, 170], np.array([90, 130, 70]) + (t[..., None] / 330).clip(0, 1) * [110, 70, 80]); return Image.fromarray((k * np.where(t < .5, 1, s)[..., None]).clip(0, 255).astype('uint8'))
    a, d = gol(h0), gol(z); O = Image.new('RGB', (a.width * 2 + 10, a.height)); O.paste(a, (0, 0)); O.paste(d, (a.width + 10, 0)); O.save('D:/Naruto 3D Game/_tmp/sehir/arka.png')
