"""YENİ DÜNYA adım 2: kıta omurgası (plan/YENI_DUNYA/01_HARITA.md).

56 x 44 km, 32 m çözünürlük (1750 x 1375). Büyük biçim elle tanımlı (kıyı çokgeni, ülke yer şekilleri, sıradağ sırtları,
havza, krater, kanyon, yarıklar, basamaklar, nehir ve yollar); gürültü yalnız ince ayrıntı. Dikey yüzeyler (yar, kayalık,
şelale) haritada değil, ayrı Blender modeli: burada yalnız taban ve basamak yerleri işaretlenir.

Çıktı _tmp/continent/:
  height.npy (float32, m), height16.png (0..1400 m -> 0..65535), country.png (indeks), biome.png (indeks),
  features.json (köyler, nehirler, yollar, yarlar, simge yerler), preview.jpg (gölgeli renkli kuşbakışı).
Kullanım: python tools/cw_world/continent.py
"""
import json
import math
import os

import numpy as np
from PIL import Image

W_KM, H_KM = 56.0, 44.0
RES = 0.032  # km / piksel
NX, NY = int(W_KM / RES), int(H_KM / RES)
OUT = os.path.join(os.path.dirname(__file__), "..", "..", "_tmp", "continent")
os.makedirs(OUT, exist_ok=True)

xs = (np.arange(NX) + 0.5) * RES
ys = (np.arange(NY) + 0.5) * RES
X, Y = np.meshgrid(xs, ys)  # Y = kuzey (satır 0 = güney; görüntüde ters çevrilir)

rng = np.random.default_rng(7)


# ---------------------------------------------------------------- yardımcılar
def value_noise(scale_km, seed, octaves=4, persist=0.5):
    """periyodik olmayan çok oktavlı değer gürültüsü (-1..1)."""
    r = np.random.default_rng(seed)
    out = np.zeros_like(X)
    amp, tot, sc = 1.0, 0.0, scale_km
    for _ in range(octaves):
        gx, gy = int(W_KM / sc) + 3, int(H_KM / sc) + 3
        g = r.uniform(-1, 1, (gy, gx))
        fx, fy = X / sc, Y / sc
        ix, iy = fx.astype(int), fy.astype(int)
        tx, ty = fx - ix, fy - iy
        tx = tx * tx * (3 - 2 * tx)
        ty = ty * ty * (3 - 2 * ty)
        a = g[iy, ix] * (1 - tx) + g[iy, ix + 1] * tx
        b = g[iy + 1, ix] * (1 - tx) + g[iy + 1, ix + 1] * tx
        out += amp * (a * (1 - ty) + b * ty)
        tot += amp
        amp *= persist
        sc *= 0.5
    return out / tot


def ss(e0, e1, v):
    t = np.clip((v - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = np.clip(((px - ax) * dx + (py - ay) * dy) / max(L, 1e-9), 0, 1)
    return np.hypot(px - (ax + t * dx), py - (ay + t * dy)), t


def poly_dist(pts, closed=False):
    """çoklu çizgiye uzaklık (km) + boyunca konum (0..1)."""
    d = np.full_like(X, 1e9)
    along = np.zeros_like(X)
    lens = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    tot = sum(lens)
    acc = 0.0
    for i in range(len(pts) - 1):
        di, t = seg_dist(X, Y, *pts[i], *pts[i + 1])
        m = di < d
        d = np.where(m, di, d)
        along = np.where(m, (acc + t * lens[i]) / tot, along)
        acc += lens[i]
    return d, along


def inside_poly(pts):
    """çift-tek kuralıyla çokgen içi."""
    n = len(pts)
    ins = np.zeros_like(X, dtype=bool)
    j = n - 1
    for i in range(n):
        xi, yi = pts[i]
        xj, yj = pts[j]
        cond = ((yi > Y) != (yj > Y)) & (X < (xj - xi) * (Y - yi) / (yj - yi + 1e-12) + xi)
        ins ^= cond
        j = i
    return ins


def blob(cx, cy, rx, ry, rot=0.0):
    c, s = math.cos(rot), math.sin(rot)
    dx, dy = X - cx, Y - cy
    u = (dx * c + dy * s) / rx
    v = (-dx * s + dy * c) / ry
    return np.hypot(u, v)  # 1 = kenar


# ---------------------------------------------------------------- kıyı
COAST = [(1.5, 3), (5, 1.5), (10, 2.5), (14, 1.2), (18, 2.5), (20, 1.0), (23, 1.5), (25, 3.8), (28, 4.2), (31, 6.5),
         (34.5, 7.2), (36.5, 9.8), (38.8, 11.5), (39.6, 15), (40.6, 18.6), (43.2, 20.2), (44.8, 23.8), (44.0, 27.0),
         (46.5, 28.6), (50.5, 27.6), (53.2, 28.2), (55.3, 31), (54.2, 34.5), (55.2, 37.5), (54.6, 41.5), (51, 43.2),
         (46.5, 42.2), (43.5, 40.0), (40.2, 41.2), (37.5, 43.0), (31, 42.7), (27, 43.5), (22, 42.4), (17, 43.3),
         (12, 42.2), (7, 43.0), (3, 41.5), (1.3, 37), (2.4, 33), (1.0, 28), (2.2, 24), (0.9, 19), (2.0, 14), (0.8, 8)]
ISLANDS = [  # (cx, cy, rx, ry, rot) — Su ülkesi + diğer adalar
    (50.0, 10.5, 4.6, 3.6, 0.3),   # Kiri ana ada (9 x 7)
    (46.0, 16.5, 1.4, 1.0, 0.5), (53.8, 16.0, 1.6, 1.2, -0.4), (47.0, 4.0, 1.5, 1.1, 0.2),
    (54.0, 4.5, 1.3, 1.6, 0.0), (45.2, 9.0, 0.9, 0.7, 0.0), (53.5, 19.5, 1.0, 0.8, 0.7),
    (42.0, 15.0, 1.1, 1.0, 0.0),   # Uzushio
    (39.5, 4.3, 1.6, 1.8, 0.2),    # Dalga
    (55.0, 41.0, 0.7, 0.55, 0.0),  # Kaplumbağa adası (kıta kenarında, ayrı)
]

from scipy import ndimage as ndi
_wx = value_noise(6.0, 201, 5) * 2.4
_wy = value_noise(6.0, 202, 5) * 2.4
_X0, _Y0 = X.copy(), Y.copy()
X, Y = X + _wx, Y + _wy   # kıyıyı kıvır: körfez / burun
coast_d, _ = poly_dist(COAST + [COAST[0]])
inland = inside_poly(COAST)
X, Y = _X0, _Y0
sdist = np.where(inland, coast_d, -coast_d)  # + kara içi km
for (cx, cy, rx, ry, rot) in ISLANDS:
    e = blob(cx, cy, rx, ry, rot) + value_noise(1.2, int(cx * 10 + cy), 3) * 0.35
    isd = (1 - e) * min(rx, ry)
    sdist = np.maximum(sdist, isd)
sdist += value_noise(1.6, 3, 4) * 0.45 + value_noise(0.4, 4, 3) * 0.12  # kıyı kıvrımı
land = sdist > 0

# ---------------------------------------------------------------- ülkeler (indeks + merkez)
COUNTRIES = [  # id, ad, (x0,x1,y0,y1) alan, renk
    ("fire", "Ateş", (22, 38, 9, 24), (98, 160, 70)),
    ("wind", "Rüzgâr", (2, 18, 3, 22), (214, 178, 112)),
    ("rivers", "Nehirler", (16, 22, 7, 18), (120, 170, 110)),
    ("rain", "Yağmur", (16, 21, 19, 25), (110, 120, 128)),
    ("grass", "Çimen", (20, 27, 24, 29), (150, 180, 80)),
    ("earth", "Toprak", (2, 17, 24, 41), (150, 140, 128)),
    ("falls", "Şelale", (27, 33, 25, 30), (80, 150, 120)),
    ("rice", "Pirinç", (33, 38, 24, 29), (170, 175, 90)),
    ("hot", "Sıcak Su", (38, 44, 21, 28), (180, 90, 60)),
    ("frost", "Don", (30, 38, 30, 35), (215, 225, 235)),
    ("iron", "Demir", (19, 28, 32, 41), (190, 195, 205)),
    ("lightning", "Yıldırım", (40, 55, 30, 43), (175, 170, 150)),
    ("water", "Su", (44, 56, 1, 20), (90, 140, 130)),
    ("whirl", "Girdap", (41, 43, 13.5, 16.5), (120, 110, 140)),
    ("wave", "Dalga", (38, 41, 2.5, 6), (200, 200, 150)),
    ("bear", "Ayı", (18, 24, 1, 6), (120, 150, 90)),
]
# her pikselin ülkesi: ülke kutusu içine serpilmiş tohumlara warp'lı Voronoi (doğal sınırlar)
best = np.full_like(X, 1e9)
country = np.zeros(X.shape, dtype=np.uint8)
warp_x = value_noise(4.0, 11, 4) * 2.2
warp_y = value_noise(4.0, 12, 4) * 2.2
sr = np.random.default_rng(5)
for i, (cid, nm, (x0, x1, y0, y1), col) in enumerate(COUNTRIES):
    n_seed = max(1, int((x1 - x0) * (y1 - y0) / 20))
    pts = [((x0 + x1) / 2, (y0 + y1) / 2)] + [(sr.uniform(x0 + 0.8, x1 - 0.8), sr.uniform(y0 + 0.8, y1 - 0.8)) for _ in range(n_seed)]
    for (cx, cy) in pts:
        d = np.hypot(X + warp_x - cx, Y + warp_y - cy)
        m = d < best
        best = np.where(m, d, best)
        country = np.where(m, i + 1, country).astype(np.uint8)
country = np.where(land, country, 0).astype(np.uint8)


_mask_cache = {}


def cmask(cid, soft=1.2):
    """ülke maskesi, sınırda yumuşak (km, gauss)."""
    key = (cid, soft)
    if key not in _mask_cache:
        i = [c[0] for c in COUNTRIES].index(cid) + 1
        _mask_cache[key] = ndi.gaussian_filter((country == i).astype(np.float32), soft / RES / 2.5)
    return _mask_cache[key]


# ---------------------------------------------------------------- yer şekli (m)
H = np.zeros_like(X)
base_n = value_noise(4.0, 21, 5)
fine = value_noise(0.25, 22, 3)

# genel kara: kıyıdan içeri yükselen taban + yumuşak tepeler
H += ss(0, 2.5, sdist) * 40 + np.clip(sdist, 0, 8) * 4
H += base_n * 25

# Ateş: alçak tepeler 20-80 m, Konoha havzası (taban 60 m), kuzeyinde Hokage kayalığı (70 m basamak)
f = cmask("fire")
hills = (value_noise(2.2, 31, 4) * 0.5 + 0.5) ** 1.5 * 70
hills += (1 - np.abs(value_noise(0.7, 34, 4))) ** 2.5 * 45      # sırtlı orta ölçek: tepeler okunur
H += f * hills
kb = blob(30.0, 17.2, 1.9, 1.5)
H = np.where(f > 0.5, H * (0.25 + 0.75 * ss(0.7, 1.4, kb)) + (1 - ss(0.7, 1.4, kb)) * 60 * f, H)
cliff_y = 18.6 + (X - 30) * 0.08 + value_noise(0.8, 33, 2) * 0.15
_dy = Y - cliff_y
H += 70 * ss(0.0, 0.12, _dy) * (1 - ss(1.2, 3.0, _dy)) * (1 - ss(2.2, 3.4, np.abs(X - 30))) * f   # kayalık + arkası yamaçla iner

# Rüzgâr: kumul denizi (sırtlı gürültü), Suna krateri, mesalar
w = cmask("wind")
ridged = 1 - np.abs(value_noise(0.9, 41, 4))
dunes = ridged ** 3 * 35 + (1 - np.abs(np.sin((X * 0.9 + Y * 0.35 + value_noise(1.5, 42, 2) * 2) * 6.0))) ** 4 * 8
H += w * (dunes + 15)
crater = blob(8.0, 12.5, 1.6, 1.6)
H += w * (np.exp(-((crater - 1.0) / 0.18) ** 2) * 130)  # krater duvarı
H -= w * (1 - ss(0.0, 0.9, crater)) * 10  # krater içi alçak
mesa_n = value_noise(1.2, 43, 3)
H += w * np.where((mesa_n > 0.35) & (crater > 1.6), ss(0.35, 0.42, mesa_n) * 90, 0)

# Nehirler: geniş alçak vadi
r = cmask("rivers")
H = H * (1 - r * 0.6) + r * 12

# Yağmur: göl çanağı (göl yüzü 60 m), çevresi 200 m kayalık
ra = cmask("rain")
lb = blob(18.5, 22.3, 2.2, 1.6, 0.2)
rim = np.exp(-((lb - 1.15) / 0.35) ** 2) * 200
H = H * (1 - ra) + ra * (np.where(lb < 1.0, 40, 90) + rim + value_noise(0.6, 51, 3) * 20)

# Çimen: düz ova 40 m (yarıklar aşağıda)
g = cmask("grass")
H = H * (1 - g * 0.8) + g * (40 + value_noise(1.0, 61, 3) * 6)

# Toprak: Iwa'dan kuzeydoğuya Demir'e sıradağ (900-1100), Iwa çanağı
e = cmask("earth", 2.0)
spine, along = poly_dist([(5, 28), (9, 34.5), (14, 38), (19, 39.5), (24, 39.0), (27, 37.5)])
ridge = np.exp(-(spine / 3.2) ** 2) * (750 + 300 * np.sin(along * 9) ** 2)
craggy = (1 - np.abs(value_noise(1.1, 71, 5))) ** 2 * 260
H += (e + cmask("iron", 2.0)) * np.clip(ridge + craggy * np.exp(-(spine / 5) ** 2), 0, None)
ib = blob(9.0, 32.0, 1.5, 1.2)
H -= e * (1 - ss(0.8, 1.6, ib)) * 0.75 * H  # Iwa çanağı

# Şelale: 3 basamaklı yar (40 + 60 + 90), Taki gölü en altta
fa = cmask("falls")
steps = 40 * ss(28.2, 28.3, Y) + 60 * ss(28.9, 29.0, Y) + 90 * ss(29.6, 29.7, Y)
steps = steps * (1 - ss(2.0, 3.2, np.abs(X - 30.0)))
H = H * (1 - fa) + fa * (30 + steps + value_noise(0.8, 81, 3) * 8)
tl = blob(30.0, 27.2, 1.0, 0.7)
H -= fa * (1 - ss(0.8, 1.0, tl)) * 18

# Pirinç: teraslı alçak tepeler
ri = cmask("rice")
rh = (value_noise(1.4, 91, 3) * 0.5 + 0.5) * 90
H = H * (1 - ri) + ri * (np.floor(rh / 4) * 4 + 15)

# Sıcak Su: volkanik koniler
ho = cmask("hot")
cones = np.zeros_like(X)
for (cx, cy, hh) in [(40.5, 26.5, 480), (42.8, 23.0, 360), (39.2, 22.5, 260)]:
    dd = np.hypot(X - cx, Y - cy)
    cones = np.maximum(cones, hh * np.clip(1 - dd / 2.4, 0, 1) ** 1.6 - np.where(dd < 0.35, 60, 0))
H += ho * cones

# Don: yayla 200 m
fr = cmask("frost")
H = H * (1 - fr) + fr * (200 + value_noise(1.2, 101, 3) * 30)

# Yıldırım: yarımada; iğnelerin tabanı (asıl iğneler model) + derin boğazlar
li = cmask("lightning", 2.0)
needles = np.zeros_like(X)
_nr = np.random.default_rng(113)
# sıradağ: sırtlı gürültü (300-800 m) + Kumo çevresinde sık iğne kümesi (asıl iğneler model)
massif = (1 - np.abs(value_noise(1.6, 114, 5))) ** 2.2 * 650
for _ in range(45):
    ang, rad = _nr.uniform(0, 6.283), _nr.uniform(0.6, 3.2)
    cx, cy = 47.0 + np.cos(ang) * rad, 36.5 + np.sin(ang) * rad * 0.8
    needles = np.maximum(needles, np.exp(-(np.hypot(X - cx, Y - cy) / _nr.uniform(0.12, 0.22)) ** 2) * _nr.uniform(200, 420))
needles += massif
H += li * (150 + needles + value_noise(2.5, 112, 3) * 40)

# Su ülkesi adaları: kıyı yarları + iç tepeler
wa = cmask("water")
H += wa * (value_noise(0.9, 121, 4) * 0.5 + 0.5) * 120

H += fine * 3.0

# ---------------------------------------------------------------- nehirler (yatak oyulur)
RIVERS = {
    "Naka": [(30.4, 19.5), (30.1, 17.6), (31.2, 15.5), (33.5, 13.0), (35.8, 10.8), (37.6, 9.6)],
    "Sonun": [(28.5, 26.5), (28.5, 24.5), (29.2, 21.5), (30.4, 19.5)],
    "Nehirler": [(16.5, 21.0), (18.0, 17.5), (19.2, 14.0), (19.6, 11.0), (20.5, 6.0), (21.5, 2.0)],
    "Taki": [(30.0, 29.8), (30.0, 27.2), (31.5, 25.5), (33.0, 22.5), (35.5, 19.5), (38.8, 16.0), (40.0, 14.5)],
    "Toprak": [(11.0, 36.0), (9.5, 32.5), (7.0, 29.0), (4.0, 25.0), (1.5, 22.0)],
    "Kanyon": [(9.6, 12.8), (12.0, 13.5), (14.5, 12.5), (16.5, 12.0), (18.5, 12.2)],   # Suna kanyonu (140 m)
    "Yıldırım": [(47.0, 37.5), (48.5, 33.0), (49.5, 29.5), (50.5, 27.2)],
    "Sıcak": [(41.0, 24.5), (43.0, 22.0), (44.3, 21.0)],
}
def meander(pts, amp, seed, depth=5):
    r = np.random.default_rng(seed)
    for _ in range(depth):
        out = [pts[0]]
        for i in range(len(pts) - 1):
            (ax, ay), (bx, by) = pts[i], pts[i + 1]
            L = math.dist(pts[i], pts[i + 1])
            nx, ny = -(by - ay) / (L or 1), (bx - ax) / (L or 1)
            o = r.uniform(-1, 1) * L * amp
            out += [((ax + bx) / 2 + nx * o, (ay + by) / 2 + ny * o), pts[i + 1]]
        pts = out
        amp *= 0.85
    return pts


riv_mask = np.zeros_like(X)
RIV_FINE = {}
for k_, (nm, pts) in enumerate(RIVERS.items()):
    fp = meander(pts, 0.22 if nm != "Kanyon" else 0.12, 300 + k_)
    RIV_FINE[nm] = [(round(a_, 3), round(b_, 3)) for a_, b_ in fp]
    d, al = poly_dist(fp)
    width = 0.05 if nm != "Kanyon" else 0.11
    bank = 0.5 if nm != "Kanyon" else 0.3
    # yatak yüksekliği: yol boyunca örneklenen arazinin akış yönünde kümülatif minimumu (su yokuş yukarı akmaz)
    samp = []
    for (px, py) in fp:
        ix, iy = min(NX - 1, max(0, int(px / RES))), min(NY - 1, max(0, int(py / RES)))
        samp.append(H[iy, ix])
    bed = np.minimum.accumulate(np.array(samp)) - (140 if nm == "Kanyon" else 6)
    bed = np.maximum(bed, -3 if nm != "Kanyon" else bed.min())
    bed_px = np.interp(al, np.linspace(0, 1, len(bed)), bed)
    deep = float(np.mean(np.array(samp) - bed))   # derin yarılan vadi daha geniş yamaçla iner (duvar gibi değil)
    w_ = 1 - ss(width, width + bank + (0 if nm == "Kanyon" else deep / 120.0), d)
    H = np.where(w_ > 0, H * (1 - w_) + np.minimum(H, bed_px) * w_, H)
    riv_mask = np.maximum(riv_mask, 1 - ss(width * 0.5, width, d))

# Çimen yarıkları: Kannabi (60 m) ve Tenchi
RAVINES = {"Kannabi": [(21.2, 24.6), (22.5, 25.3), (24.2, 25.8)], "Tenchi": [(19.6, 23.4), (20.5, 24.2), (21.6, 24.9)]}
for nm, pts in RAVINES.items():
    d, _ = poly_dist(pts)
    H -= (1 - ss(0.03, 0.09, d)) * 60

H = np.where(land, np.maximum(H, 1.0), -25 + sdist * 8)  # deniz tabanı
H = np.clip(H, -60, 1350).astype(np.float32)

# ---------------------------------------------------------------- yollar (köyler arası)
VILLAGES = {"Konoha": (30, 17.5), "Suna": (8, 12.5), "Ame": (18.5, 22.5), "Iwa": (9, 32), "Kumo": (47, 36.5),
            "Kiri": (50, 10.5), "Tanzaku": (25.5, 13.5), "Otafuku": (35, 21), "Kusa": (23.5, 26.5), "Taki": (30, 27.5),
            "Oto": (35.5, 26), "Yu": (41, 24.5), "Shimo": (34, 32.5), "Tetsu": (23.5, 37), "Tani": (19, 11),
            "Vaha": (13, 6), "Hoshi": (21, 3.5), "Uzushio": (42, 15), "Dalga": (39.5, 4.5)}
ROADS = [("Konoha", "Tanzaku"), ("Tanzaku", "Tani"), ("Tani", "Suna"), ("Suna", "Vaha"), ("Konoha", "Otafuku"),
         ("Otafuku", "Yu"), ("Konoha", "Taki"), ("Taki", "Kusa"), ("Kusa", "Ame"), ("Ame", "Iwa"), ("Taki", "Oto"),
         ("Oto", "Shimo"), ("Shimo", "Kumo"), ("Yu", "Kumo"), ("Kusa", "Tetsu"), ("Tani", "Hoshi"), ("Konoha", "Dalga")]
roads = []
for a, b in ROADS:
    (ax, ay), (bx, by) = VILLAGES[a], VILLAGES[b]
    # orta noktalar: düz çizgiye dik hafif sapma (yer şekline uyması 3. adımda ayrıntılanır)
    n = max(3, int(math.dist((ax, ay), (bx, by)) / 2.5))
    pts = []
    for k in range(n + 1):
        t = k / n
        px, py = ax + (bx - ax) * t, ay + (by - ay) * t
        off = math.sin(t * math.pi) * math.sin(len(a) * 1.7 + k) * 0.6
        nx, ny = -(by - ay), (bx - ax)
        L = math.hypot(nx, ny) or 1
        pts.append((round(px + nx / L * off, 3), round(py + ny / L * off, 3)))
    roads.append({"from": a, "to": b, "pts": pts})

# ---------------------------------------------------------------- biyom (basit: ülke + yükseklik + eğim)
gy, gx = np.gradient(H, RES * 1000)
slope = np.hypot(gx, gy)
biome = country.copy()

# ---------------------------------------------------------------- kayıt
np.save(os.path.join(OUT, "height.npy"), H)
np.save(os.path.join(OUT, "country.npy"), country)
Image.fromarray(np.flipud(np.clip((H + 60) / 1410 * 65535, 0, 65535).astype(np.uint16))).save(os.path.join(OUT, "height16.png"))
Image.fromarray(np.flipud(country)).save(os.path.join(OUT, "country.png"))
feat = {"size_km": [W_KM, H_KM], "res_km": RES, "villages": VILLAGES, "rivers": RIV_FINE, "ravines": RAVINES, "roads": roads,
        "countries": [{"id": c[0], "name": c[1], "box": c[2]} for c in COUNTRIES],
        "cliffs": {"hokage": [[27.4, 18.6], [32.6, 19.0]], "taki_steps": [28.25, 28.95, 29.65]}}
json.dump(feat, open(os.path.join(OUT, "features.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)

# önizleme: ülke rengi x yükseklik tonu x tepe gölgesi
cols = np.array([(40, 90, 140)] + [c[3] for c in COUNTRIES], dtype=np.float32)
rgb = cols[country]
shade = np.clip(0.75 + (-gx * 0.7 + gy * 0.7) * 2.2, 0.35, 1.35)[..., None]
hl = np.clip(H / 900, 0, 1)[..., None]
rgb = rgb * (0.8 + hl * 0.45) * shade
sea = ~land
depth = np.clip(-H / 60, 0, 1)
rgb[sea] = (np.array([70, 150, 190]) * (1 - depth[sea, None] * 0.5))
rgb = np.where(riv_mask[..., None] > 0.5, np.array([70, 140, 200]), rgb)
for r_ in roads:
    for (px, py) in r_["pts"]:
        pass
img = Image.fromarray(np.flipud(np.clip(rgb, 0, 255).astype(np.uint8)))
from PIL import ImageDraw
dr = ImageDraw.Draw(img)
def tp(p):
    return (p[0] / RES, NY - p[1] / RES)
for r_ in roads:
    dr.line([tp(p) for p in r_["pts"]], fill=(150, 110, 60), width=3)
for nm, p in VILLAGES.items():
    x, y = tp(p)
    dr.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(230, 60, 40), outline=(0, 0, 0))
    dr.text((x + 9, y - 7), nm, fill=(0, 0, 0))
img.save(os.path.join(OUT, "preview.jpg"), quality=88)
print("KITA", NX, NY, "kara km2 %.0f" % (land.sum() * RES * RES), "en yüksek %.0f" % H.max(), "ort kara %.0f" % H[land].mean())
