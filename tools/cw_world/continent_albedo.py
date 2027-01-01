"""Kıta boyalı renk haritası (kuşbakışı onay görüntüsü için): biyom rengi + orman lekeleri + kaya yamaç + kar + nehir/yol/kumsal.
Girdi _tmp/continent/{height,country}.npy + features.json; çıktı _tmp/continent/albedo.png (tam çözünürlük, kuzey yukarı = satır 0).
python tools/cw_world/continent_albedo.py
"""
import json
import os

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
C = os.path.join(ROOT, "_tmp", "continent")
H = np.load(os.path.join(C, "height.npy")).astype(np.float32)   # satır 0 = güney (y=0)
CT = np.load(os.path.join(C, "country.npy"))
F = json.load(open(os.path.join(C, "features.json"), encoding="utf8"))
ny, nx = H.shape
RES = F["res_km"]
rng = np.random.default_rng(7)


def noise(scale_px, seed, oct=4):
    r = np.random.default_rng(seed)
    out = np.zeros((ny, nx), np.float32)
    amp, tot = 1.0, 0.0
    s = scale_px
    for _ in range(oct):
        g = r.standard_normal((ny // max(1, int(s)) + 3, nx // max(1, int(s)) + 3)).astype(np.float32)
        z = ndi.zoom(g, (ny / (g.shape[0] - 2), nx / (g.shape[1] - 2)), order=3)[:ny, :nx]
        out += z * amp
        tot += amp
        amp *= 0.5
        s /= 2.0
    return out / tot


# biyom paleti (ülke sırası continent.py COUNTRIES ile aynı, 0 = deniz)
#            açık zemin           orman/koyu          yükseklik rengi
PAL = {
    1: ((0.36, 0.56, 0.20), (0.12, 0.30, 0.10), (0.42, 0.46, 0.30)),   # Ateş: yeşil, yoğun orman
    2: ((0.86, 0.70, 0.45), (0.72, 0.52, 0.32), (0.66, 0.44, 0.28)),   # Rüzgâr: kum + kızıl kaya
    3: ((0.42, 0.58, 0.26), (0.20, 0.36, 0.16), (0.46, 0.48, 0.34)),   # Nehirler
    4: ((0.34, 0.40, 0.36), (0.20, 0.27, 0.24), (0.38, 0.40, 0.40)),   # Yağmur: gri-yeşil bataklık
    5: ((0.56, 0.62, 0.28), (0.36, 0.46, 0.20), (0.50, 0.52, 0.34)),   # Çimen: açık ova
    6: ((0.52, 0.48, 0.40), (0.30, 0.36, 0.24), (0.58, 0.54, 0.50)),   # Toprak: kaya
    7: ((0.30, 0.50, 0.24), (0.10, 0.28, 0.14), (0.38, 0.44, 0.34)),   # Şelale: koyu orman
    8: ((0.58, 0.62, 0.30), (0.34, 0.44, 0.20), (0.50, 0.50, 0.36)),   # Pirinç: tarla
    9: ((0.56, 0.38, 0.22), (0.52, 0.20, 0.10), (0.46, 0.40, 0.36)),   # Sıcak Su: momiji + kükürt
    10: ((0.86, 0.89, 0.92), (0.34, 0.42, 0.38), (0.96, 0.97, 0.99)),  # Don: kar + çam
    11: ((0.78, 0.80, 0.84), (0.30, 0.38, 0.34), (0.96, 0.97, 0.99)),  # Demir: kar
    12: ((0.58, 0.56, 0.50), (0.30, 0.40, 0.28), (0.70, 0.68, 0.62)),  # Yıldırım: açık kaya
    13: ((0.32, 0.52, 0.30), (0.14, 0.32, 0.18), (0.40, 0.44, 0.36)),  # Su: ada ormanı
    14: ((0.40, 0.44, 0.38), (0.24, 0.30, 0.24), (0.44, 0.44, 0.42)),  # Girdap: harabe
    15: ((0.78, 0.72, 0.52), (0.40, 0.52, 0.30), (0.60, 0.58, 0.48)),  # Dalga: kumsal adası
    16: ((0.40, 0.58, 0.28), (0.18, 0.36, 0.16), (0.46, 0.48, 0.36)),  # Ayı
}
FOREST = {1: 0.62, 2: 0.0, 3: 0.40, 4: 0.30, 5: 0.12, 6: 0.18, 7: 0.75, 8: 0.15, 9: 0.45, 10: 0.30,
          11: 0.15, 12: 0.25, 13: 0.55, 14: 0.3, 15: 0.2, 16: 0.5}

land = H > 0.5
light = np.zeros((ny, nx, 3), np.float32)
dark = np.zeros((ny, nx, 3), np.float32)
high = np.zeros((ny, nx, 3), np.float32)
fden = np.zeros((ny, nx), np.float32)
for k, (a, b, c) in PAL.items():
    m = CT == k
    light[m] = a
    dark[m] = b
    high[m] = c
    fden[m] = FOREST[k]
# sınırlar yumuşak: renkleri ~0.8 km bulanıklaştır, kıyıda deniz rengine sızmasın diye ağırlıklı
w = ndi.gaussian_filter(land.astype(np.float32), 7) + 1e-4
for arr in (light, dark, high):
    for ch in range(3):
        arr[..., ch] = ndi.gaussian_filter(arr[..., ch] * land, 7) / w
fden = ndi.gaussian_filter(fden * land, 7) / w

# orman lekeleri: büyük + küçük gürültü, eşik ülke yoğunluğundan
n1 = noise(70, 1) * 0.7 + noise(14, 2) * 0.3
n1 = (n1 - n1.mean()) / (n1.std() + 1e-6)
thr = np.interp(fden, [0, 1], [3.0, -1.6])
forest = np.clip((n1 - thr) * 1.4, 0, 1)
gy, gx = np.gradient(H, RES * 1000)
slope = np.hypot(gx, gy)
forest *= np.clip(1.4 - slope * 1.6, 0, 1)            # dik yamaçta orman seyrek
forest *= np.clip((1100 - H) / 300, 0, 1)             # ağaç sınırı
col = light * (1 - forest[..., None]) + dark * forest[..., None]
# alçak/yüksek renk geçişi
t = np.clip((H - 250) / 700, 0, 1)[..., None]
col = col * (1 - t) + high * t
# kaya yamaç
rock = high * 0.82                                   # yamaç kayası biyomun kendi kaya renginden (kumda kızıl, karda gri)
s = np.clip((slope - 0.35) * 1.2, 0, 0.85)[..., None]
col = col * (1 - s) + rock * s
# kar: Demir/Don/Toprak yüksekleri + kuzey
snow_line = 820 - np.clip((np.arange(ny)[:, None] * RES - 30) * 40, 0, 400)
sn = np.clip((H - snow_line) / 120, 0, 1) * np.clip(1.2 - s[..., 0], 0, 1)
sn *= ndi.gaussian_filter(np.isin(CT, (6, 10, 11)).astype(np.float32), 10)   # kar yalnız Toprak/Demir/Don (Kumo kızıl-bej kaya)
col = col * (1 - sn[..., None]) + np.array([0.95, 0.96, 0.98], np.float32) * sn[..., None]
# kumsal: kıyı şeridi (kar bölgesi dışında)
dist_sea = ndi.distance_transform_edt(land) * RES * 1000
beach = np.clip(1 - dist_sea / 90, 0, 1) * np.clip(1 - H / 12, 0, 1) * (1 - sn)
col = col * (1 - beach[..., None]) + np.array([0.86, 0.80, 0.62], np.float32) * beach[..., None]
# küçük ton gürültüsü (boyalı his)
tn = noise(6, 9, 3)
col *= (1 + tn[..., None] * 0.06)

# deniz: sığ turkuaz -> derin lacivert
dsea = ndi.distance_transform_edt(~land) * RES * 1000
d = np.clip(dsea / 1600, 0, 1)[..., None]
sea = np.array([0.30, 0.68, 0.72], np.float32) * (1 - d) + np.array([0.08, 0.26, 0.48], np.float32) * d
col = np.where(land[..., None], col, sea)

img = Image.fromarray((np.clip(col, 0, 1) ** (1 / 1.0) * 255).astype(np.uint8)[::-1])  # kuzey yukarı
dr = ImageDraw.Draw(img)


def px(p):
    return (p[0] / RES, ny - 1 - p[1] / RES)


# yollar (toprak rengi, ince)
for r in F["roads"]:
    pts = [px(p) for p in r["pts"]]
    dr.line(pts, fill=(176, 150, 108), width=3, joint="curve")
# nehirler (çizgi; kaynağa doğru incelir)
for nm, pts in F["rivers"].items():
    n = len(pts)
    for i in range(n - 1):
        wdt = int(2 + 5 * (i / max(1, n - 1)))
        dr.line([px(pts[i]), px(pts[i + 1])], fill=(52, 128, 168), width=wdt)
img.save(os.path.join(C, "albedo.png"))
print("albedo", img.size)
