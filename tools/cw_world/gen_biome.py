"""Yeni kıta ülke + biyom + renk haritası (gen_terrain.py çıktısından). TASARIM ÇIKTISI.
Çıktı _tmp/world_cw/: country.png (R = ülke sırası), biome.png (R biyom id, G yol, B nehir/ıslak, A ayrıntı), albedo.png, map.png
Biyom kimlikleri oyundaki tools/bake_world.py BIOMES ile aynı.
Ülke biyomu: plan/DUNYA_PLANI.md §10 tablosu; renk: CW02 world2.txt @Peyzaj.
"""
import os, json, math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
CW2 = os.path.join(ROOT, '_tmp', 'cw02', 'x')
OUT = os.path.join(ROOT, '_tmp', 'world_cw')
meta = json.load(open(os.path.join(OUT, 'meta.json'), encoding='utf-8'))
RES, W, H = meta['res'], meta['w'], meta['h']
WN = 46000.0
h = np.fromfile(os.path.join(OUT, 'height.bin'), dtype=np.float32).reshape(H, W).astype(np.float64)
xs = (np.arange(W) + .5) * RES
ns = WN - (np.arange(H) + .5) * RES
X, N = np.meshgrid(xs, ns)

BIOMES = ['sea', 'beach', 'forest', 'desert', 'rain', 'rock', 'rice', 'grass', 'snow', 'mountain', 'swamp', 'village', 'road',
          'village_sand', 'village_stone', 'village_snow']
BID = {b: i for i, b in enumerate(BIOMES)}
CBIOME = {'fire': 'forest', 'rivers': 'rock', 'wind': 'desert', 'rain': 'rain', 'grass': 'grass', 'stone': 'rock',
          'earth': 'mountain', 'waterfall': 'forest', 'sound': 'rice', 'hotwater': 'grass', 'frost': 'snow',
          'lightning': 'mountain', 'iron': 'snow', 'north': 'snow', 'water': 'swamp', 'waves': 'forest', 'whirlpool': 'grass'}
CITY_C = {'konoha': 'fire', 'suna': 'wind', 'kiri': 'water', 'kumo': 'lightning', 'iwa': 'earth', 'ame': 'rain', 'kusa': 'grass',
          'taki': 'waterfall', 'oto': 'sound', 'yu': 'hotwater', 'shimo': 'frost', 'tani': 'rivers', 'nami': 'waves',
          'uzushio': 'whirlpool', 'tetsu': 'iron'}
ISLAND_C = ('water', 'waves', 'whirlpool')

# --- peyzaj
pey = []
sec = None
for line in open(os.path.join(CW2, 'world2.txt'), encoding='utf-8'):
    line = line.strip()
    if line.startswith('@'):
        sec = line[1:]; continue
    if sec == 'Peyzaj' and '|' in line:
        f = line.split('|')
        a, b = f[1].split(',')
        pey.append({'id': f[0], 'x': float(a) * 1000, 'n': float(b) * 1000, 'col': tuple(int(f[2][i:i + 2], 16) for i in (0, 2, 4)), 'text': f[3]})
CID = [p['id'] for p in pey]
seeds = [(p['x'], p['n'], CID.index(p['id'])) for p in pey]
for c in meta['cities']:
    seeds.append((c['x'], c['n'], CID.index(CITY_C[c['id']])))


def value_noise(scale, seed):
    r = np.random.default_rng(seed)
    gw, gh = int(60000 / scale) + 3, int(WN / scale) + 3
    g = r.random((gh, gw))
    fx = np.clip(X / scale, 0, gw - 2.001); fy = np.clip((WN - N) / scale, 0, gh - 2.001)
    ix, iy = fx.astype(int), fy.astype(int)
    tx, ty = fx - ix, fy - iy
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    a = g[iy, ix] * (1 - tx) + g[iy, ix + 1] * tx
    b = g[iy + 1, ix] * (1 - tx) + g[iy + 1, ix + 1] * tx
    return a * (1 - ty) + b * ty


# --- ülke: bükülmüş Voronoi (sınır kıvrık), adalar kendi ada ülkesine
wx = X + (value_noise(5000, 3) - .5) * 3200 + (value_noise(1400, 4) - .5) * 700
wn_ = N + (value_noise(5000, 5) - .5) * 3200 + (value_noise(1400, 6) - .5) * 700
LAND = h > 0.3
lab, nlab = ndimage.label(LAND)
sizes = ndimage.sum(LAND, lab, range(1, nlab + 1))
main = 1 + int(np.argmax(sizes))
best = np.full(h.shape, 1e18); country = np.zeros(h.shape, np.int32)
for (sx, sn, ci) in seeds:
    isl = CID[ci] in ISLAND_C
    d = (wx - sx) ** 2 + (wn_ - sn) ** 2
    ok = (lab != main) if isl else (lab == main)
    upd = ok & (d < best)
    best[upd] = d[upd]; country[upd] = ci
# deniz: en yakın kara ülkesi (renk için)
_, idx = ndimage.distance_transform_edt(~LAND, return_indices=True)
country = country[idx[0], idx[1]]

# --- ağırlıklar (yumuşak geçiş bandı 90-180 m: CW04 §8)
onehot = np.zeros((len(CID),) + h.shape, np.float32)
for i in range(len(CID)):
    onehot[i] = ndimage.gaussian_filter((country == i).astype(np.float32), 140 / RES)

gy, gx = np.gradient(h, RES)
slope = np.degrees(np.arctan(np.hypot(gx, gy)))
biome = np.zeros(h.shape, np.uint8)
for i, cid in enumerate(CID):
    biome[country == i] = BID[CBIOME[cid]]
dshore = ndimage.distance_transform_edt(LAND) * RES
biome[(h < 2.5) & (h > -.5) & (dshore < 140)] = BID['beach']
biome[h <= -.5] = BID['sea']
# kar çizgisi ülkeye göre: kuzey ülkeleri 420, diğerleri 700
snowline = np.where(np.isin(country, [CID.index(c) for c in ('frost', 'iron', 'north', 'lightning')]), 420, 700)
biome[(h > snowline) & (biome != BID['sea'])] = BID['snow']
VB = {'desert': 'village_sand', 'rock': 'village_stone', 'mountain': 'village_stone', 'swamp': 'village_stone', 'snow': 'village_snow'}
for c in meta['cities']:
    cb = CBIOME[CITY_C[c['id']]]
    d = np.hypot(X - c['x'], N - c['n'])
    biome[(d < 600) & LAND] = BID[VB.get(cb, 'village')]

# --- yol / nehir kanalları (biome.png G / B)
road = np.zeros(h.shape, np.float32); wet = np.zeros(h.shape, np.float32)
import csv
def rd(p):
    with open(p, encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
CW4 = os.path.join(ROOT, '_tmp', 'cw04', 'x')
def lines_of(rows, step=1):
    o = {}
    for r in rows:
        o.setdefault(r['hat'], []).append((int(r['sıra']), float(r['X_km']) * 1000, float(r['N_km']) * 1000))
    return [[(a[1] / RES, (WN - a[2]) / RES) for a in sorted(v)] for v in o.values()]
img = Image.new('L', (W, H), 0); d_ = ImageDraw.Draw(img)
for l in lines_of(rd(os.path.join(CW4, 'ana_yol.csv'))):
    d_.line(l, fill=255, width=1)
road = ndimage.gaussian_filter(np.asarray(img, np.float32) / 255, .8); road = np.clip(road * 3, 0, 1)
img = Image.new('L', (W, H), 0); d_ = ImageDraw.Draw(img)
for l in lines_of(rd(os.path.join(CW4, 'su.csv'))):
    d_.line(l, fill=255, width=2)
wet = np.clip(ndimage.gaussian_filter(np.asarray(img, np.float32) / 255, 1.5) * 2.5, 0, 1)

# --- ayrıntı genliği
AMP = {'sea': 0, 'beach': .1, 'forest': 1.0, 'desert': .45, 'rain': .45, 'rock': .95, 'rice': .3, 'grass': .55,
       'snow': .85, 'mountain': 1.0, 'swamp': .25}
amp = np.zeros(h.shape, np.float32)
for i, cid in enumerate(CID):
    amp += onehot[i] * AMP[CBIOME[cid]]
for c in meta['cities']:
    d = np.hypot(X - c['x'], N - c['n'])
    amp *= np.clip((d - 570) / 450, 0, 1)
amp *= (1 - .9 * road) * (1 - wet) * np.clip(h / 6, 0, 1)
amp = np.clip(amp, 0, 1)

Image.fromarray(np.dstack([biome, (road * 255).astype(np.uint8), (wet * 255).astype(np.uint8), (amp * 255).astype(np.uint8)]).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'biome.png'))
Image.fromarray(country.astype(np.uint8)).save(os.path.join(OUT, 'country.png'))

# --- renk: ülkenin peyzaj rengi + eğimde kaya + kar + kumsal + ıslak kıyı
col = np.zeros(h.shape + (3,), np.float32)
for i, p in enumerate(pey):
    col += onehot[i][..., None] * np.array(p['col'], np.float32)
col /= onehot.sum(0)[..., None] + 1e-6
rock = np.clip((slope - 22) / 18, 0, 1)
col = col * (1 - rock[..., None]) + np.array([118, 108, 96]) * rock[..., None]
sn = biome == BID['snow']
col[sn] = col[sn] * .2 + np.array([232, 238, 244]) * .8
bch = biome == BID['beach']
col[bch] = np.array([226, 208, 160])
vm = np.isin(biome, [BID[k] for k in ('village', 'village_sand', 'village_stone', 'village_snow')])
col[vm] = col[vm] * .75 + np.array([170, 150, 120]) * .25
col = col * (1 - (wet * .35)[..., None]) + np.array([60, 90, 70]) * (wet * .35)[..., None]
col = col * (1 - (road * .7)[..., None]) + np.array([190, 160, 115]) * (road * .7)[..., None]
col *= 1 + (value_noise(900, 70) - .5)[..., None] * .25
sea = h <= 0
dep = np.clip(-h / 40, 0, 1)
col[sea] = (np.array([70, 130, 170]) * (1 - dep[sea][:, None]) + np.array([24, 60, 110]) * dep[sea][:, None])
col = np.clip(col, 0, 255).astype(np.uint8)
Image.fromarray(col).save(os.path.join(OUT, 'albedo.png'))

# --- harita görseli: renk + gölgeleme + ülke sınırı + şehir/ülke adları
shade = np.clip(.8 + (-gx * .7 + gy * .7) * 1.4, .45, 1.2)
m = (col * np.where(sea, 1.0, shade)[..., None]).clip(0, 255).astype(np.uint8)
edge = (ndimage.maximum_filter(country, 3) != ndimage.minimum_filter(country, 3)) & LAND
m[edge] = (m[edge] * .45).astype(np.uint8)
im = Image.fromarray(m); dr = ImageDraw.Draw(im)
for p in pey:
    px, py = p['x'] / RES, (WN - p['n']) / RES
    dr.text((px - 20, py + 22), p['id'].upper(), fill=(255, 255, 230))
for c in meta['cities']:
    px, py = c['x'] / RES, (WN - c['n']) / RES
    dr.ellipse([px - 6, py - 6, px + 6, py + 6], fill=(200, 40, 40), outline=(255, 255, 255))
    dr.text((px + 9, py - 7), c['id'], fill=(255, 255, 255))
im.save(os.path.join(OUT, 'map.png'))
im.resize((W // 2, H // 2), Image.LANCZOS).save(os.path.join(OUT, 'map_small.jpg'), quality=88)
cnt = {CID[i]: round(float((country == i)[LAND].mean() * 100), 1) for i in range(len(CID))}
print('ülke alanı %:', cnt)
print('biyom %:', {b: round(float((biome == i).mean() * 100), 1) for i, b in enumerate(BIOMES) if (biome == i).any()})
