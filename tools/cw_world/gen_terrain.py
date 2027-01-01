"""Yeni kıta (CW02 + CW04) arazi üreticisi — TASARIM ÇIKTISI, canlı oyuna yazmaz.
Girdi : _tmp/cw02/x/world2.txt, cities2.txt ; _tmp/cw04/x/*.csv
Çıktı : _tmp/world_cw/  height.bin (float32, satır 0 = kuzey), land.png, preview.png, check.txt, meta.json
Koordinat: X doğu km 0..60, N kuzey km 0..46, Y metre (deniz 0). Godot adayı ((X-30)*1000, Y, (23-N)*1000).
Sıra (CW04 §1): önce su kotları ve sırt omurgası, sonra yol profili, sonra şehir tabanları; araziyi iki yüzey arasında
duvara çevirmeden harmonik (Laplace) ara değerle doldur, sonra nehir yatağı ve yol omzunu oy / harmanla.
"""
import os, re, csv, json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
CW2 = os.path.join(ROOT, '_tmp', 'cw02', 'x')
CW4 = os.path.join(ROOT, '_tmp', 'cw04', 'x')
OUT = os.path.join(ROOT, '_tmp', 'world_cw')
os.makedirs(OUT, exist_ok=True)

RES = 32.0                       # m / piksel
WX, WN = 60000.0, 46000.0
W, H = int(WX / RES), int(WN / RES)   # 1875 x 1437
xs = (np.arange(W) + .5) * RES
ns = WN - (np.arange(H) + .5) * RES   # satır 0 = kuzey
X, N = np.meshgrid(xs, ns)
print('grid', W, H)


def rd(path):
    with open(path, encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


# ------------------------------------------------------------------ world2.txt
sec, data = None, {}
for line in open(os.path.join(CW2, 'world2.txt'), encoding='utf-8'):
    line = line.strip()
    if line.startswith('@'):
        sec = line[1:]; data[sec] = []; continue
    if sec and '|' in line:
        data[sec].append(line.split('|'))


def pts(s):
    return [(float(a) * 1000, float(b) * 1000) for a, b in (p.split(',') for p in s.split())]


coast = {r[0]: pts(r[1]) for r in data['Kıyı']}

# ------------------------------------------------------------------ gürültü
def value_noise(scale, seed):
    r = np.random.default_rng(seed)
    gw, gh = int(WX / scale) + 3, int(WN / scale) + 3
    g = r.random((gh, gw))
    fx = np.clip(X / scale, 0, gw - 2.001); fy = np.clip((WN - N) / scale, 0, gh - 2.001)
    ix, iy = fx.astype(int), fy.astype(int)
    tx, ty = fx - ix, fy - iy
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    a = g[iy, ix] * (1 - tx) + g[iy, ix + 1] * tx
    b = g[iy + 1, ix] * (1 - tx) + g[iy + 1, ix + 1] * tx
    return a * (1 - ty) + b * ty


def fbm(scale, oct_, seed, gain=.5):
    s, amp, tot = 0, 1, 0
    for o in range(oct_):
        s = s + value_noise(scale / 2 ** o, seed + o) * amp; tot += amp; amp *= gain
    return s / tot


def ridged(scale, oct_, seed):
    s, amp, tot = 0, 1, 0
    for o in range(oct_):
        v = 1 - abs(value_noise(scale / 2 ** o, seed + 31 * o) * 2 - 1)
        s = s + v * v * amp; tot += amp; amp *= .5
    return s / tot


# ------------------------------------------------------------------ kara maskesi (kıyı noktaları sabit, arası doğal kırık)
def to_px(x, n):
    return (x / RES, (WN - n) / RES)


def densify(p, step=400.0, jitter=0.0, seed=0, closed=True):
    r = np.random.default_rng(seed)
    out = []
    seq = p + [p[0]] if closed else p
    for (x0, n0), (x1, n1) in zip(seq[:-1], seq[1:]):
        L = math.hypot(x1 - x0, n1 - n0); k = max(1, int(L / step))
        nx, nn = -(n1 - n0) / (L + 1e-9), (x1 - x0) / (L + 1e-9)
        for i in range(k):
            t = i / k
            j = 0.0 if i == 0 else jitter * math.sin(math.pi * t) * (r.random() * 2 - 1)
            out.append((x0 + (x1 - x0) * t + nx * j, n0 + (n1 - n0) * t + nn * j))
    return out


land_img = Image.new('L', (W, H), 0)
dr = ImageDraw.Draw(land_img)
for i, (name, p) in enumerate(coast.items()):
    q = densify(densify(p, 1200, 420, 11 + i), 300, 90, 101 + i)
    dr.polygon([to_px(*a) for a in q], fill=255)
land = np.asarray(land_img, dtype=np.float32) / 255.0
land = ndimage.gaussian_filter(land, 1.2)
LAND = land > .5
dsea = ndimage.distance_transform_edt(~LAND) * RES     # denizde kıyıya uzaklık
dland = ndimage.distance_transform_edt(LAND) * RES     # karada kıyıya uzaklık

# ------------------------------------------------------------------ kontrol noktaları
C_pts = []   # (x, n, y, ağırlık türü)


def add_line(p, ys, kind, step=48.0):
    """p: [(x,n)], ys: köşe kotları -> eşit adımlı örnek."""
    for (a, ya), (b, yb) in zip(zip(p[:-1], ys[:-1]), zip(p[1:], ys[1:])):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); k = max(1, int(L / step))
        for i in range(k):
            t = i / k
            C_pts.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, ya + (yb - ya) * t, kind))
    C_pts.append((p[-1][0], p[-1][1], ys[-1], kind))


def by_line(rows, yk):
    out = {}
    for r in rows:
        out.setdefault(r['hat'], []).append((int(r['sıra']), float(r['X_km']) * 1000, float(r['N_km']) * 1000, float(r[yk])))
    return {k: sorted(v) for k, v in out.items()}


rivers = by_line(rd(os.path.join(CW4, 'su.csv')), 'su_Y_m')
ridges = by_line(rd(os.path.join(CW4, 'sirt.csv')), 'tepe_Y_m')
roads = by_line(rd(os.path.join(CW4, 'ana_yol.csv')), 'Y_m')

def wiggle(v, amp, seed, step=500.0):
    r = np.random.default_rng(seed); out = []
    for a, b in zip(v[:-1], v[1:]):
        L = math.hypot(b[1] - a[1], b[2] - a[2]); k = max(1, int(L / step))
        nx, nn = -(b[2] - a[2]) / L, (b[1] - a[1]) / L
        ph = r.random() * 6.28
        for i in range(k):
            t = i / k
            j = amp * math.sin(math.pi * t) * (math.sin(ph + t * 7.0) * .7 + (r.random() * 2 - 1) * .3)
            out.append((a[0], a[1] + (b[1] - a[1]) * t + nx * j, a[2] + (b[2] - a[2]) * t + nn * j, a[3] + (b[3] - a[3]) * t))
    out.append(v[-1])
    return out
ridges = {k: wiggle(v, 900.0, 500 + i) for i, (k, v) in enumerate(ridges.items())}
for nm, v in ridges.items():
    add_line([(a[1], a[2]) for a in v], [a[3] for a in v], 'ridge')
for nm, v in rivers.items():
    add_line([(a[1], a[2]) for a in v], [a[3] for a in v], 'river')
for nm, v in roads.items():
    add_line([(a[1], a[2]) for a in v], [a[3] for a in v], 'road')

# şehirler: cities2.txt  ad X N baz | ... | 8 mahalle merkezi (doğu, kuzey, bağıl)
cities = []
for line in open(os.path.join(CW2, 'cities2.txt'), encoding='utf-8'):
    f = line.strip().split('|')
    if len(f) < 3:
        continue
    head = f[0].split()
    cid, cx, cn, base = head[0], float(head[1]) * 1000, float(head[2]) * 1000, float(head[3])
    ds = []
    for t in f[2].split():
        e, n_, rel = (float(v) for v in t.split(','))
        ds.append((cx + e, cn + n_, base + rel))
    cities.append({'id': cid, 'x': cx, 'n': cn, 'base': base, 'd': ds, 'links': f[3].split() if len(f) > 3 else []})
for c in cities:
    for (x, n_, y) in c['d']:
        C_pts.append((x, n_, y, 'city'))

# katlı geçiş alanları (dugum.csv): alt kot (sıra 0) zemindir
nodes = rd(os.path.join(CW4, 'dugum.csv'))
for r in nodes:
    if r['sıra'] == '0':
        C_pts.append((float(r['X_km']) * 1000, float(r['N_km']) * 1000, float(r['kot_m']), 'node'))

# ------------------------------------------------------------------ harmonik doldurma (çok ızgaralı)
def solve(fixed_val, fixed_mask, init, iters):
    h = init.copy()
    k = np.array([[0, .25, 0], [.25, 0, .25], [0, .25, 0]], np.float32)
    for _ in range(iters):
        h = ndimage.convolve(h, k, mode='nearest')
        h[fixed_mask] = fixed_val[fixed_mask]
    return h


def rasterize(level):
    """level: ızgara küçültme çarpanı (1 = 32 m)."""
    w, hh = int(math.ceil(W / level)), int(math.ceil(H / level))
    val = np.zeros((hh, w), np.float32); cnt = np.zeros((hh, w), np.float32)
    for (x, n_, y, kind) in C_pts:
        i = int((WN - n_) / (RES * level)); j = int(x / (RES * level))
        if 0 <= i < hh and 0 <= j < w:
            val[i, j] += y; cnt[i, j] += 1
    m = cnt > 0
    val[m] /= cnt[m]
    # deniz: kıyıdan 200 m açıkta -8 m, derine doğru -40
    sea = ndimage.zoom(dsea, (hh / H, w / W), order=1)[:hh, :w]
    lnd = ndimage.zoom(LAND.astype(np.float32), (hh / H, w / W), order=1)[:hh, :w] > .5
    smask = (~lnd) & (sea > 150)
    val[smask] = -8 - np.clip(sea[smask] / 60, 0, 32)
    m = m | smask
    # kıyı çizgisi 1.5 m
    coastm = (~lnd) & (sea <= 150)
    val[coastm] = 0.0; m = m | coastm
    return val, m


h = None
for level, iters in ((16, 1500), (8, 900), (4, 600), (2, 300), (1, 200)):
    val, m = rasterize(level)
    hh, w = val.shape
    if h is None:
        init = np.full((hh, w), 120.0, np.float32)
    else:
        init = ndimage.zoom(h, (hh / h.shape[0], w / h.shape[1]), order=1)[:hh, :w]
        if init.shape != (hh, w):
            init = np.pad(init, ((0, hh - init.shape[0]), (0, w - init.shape[1])), mode='edge')
    h = solve(val, m, init, iters)
    print('çözüm', level, h.shape, float(h.min()), float(h.max()))
base = h[:H, :W].astype(np.float64)

# ------------------------------------------------------------------ mesafe alanları (çizgilere)
def line_mask(lines, width_px=1):
    img = Image.new('L', (W, H), 0); d = ImageDraw.Draw(img)
    for v in lines:
        d.line([to_px(a[1], a[2]) for a in v], fill=255, width=width_px)
    return np.asarray(img) > 0


def line_value(lines):
    """çizgi pikseline o noktadaki ara değerli kotu yaz (en yakın çizgi pikselinden okunur)."""
    img = np.full((H, W), np.nan, np.float32)
    for v in lines:
        for a, b in zip(v[:-1], v[1:]):
            L = math.hypot(b[1] - a[1], b[2] - a[2]); k = max(2, int(L / (RES * .5)))
            for i in range(k + 1):
                t = i / k
                x = a[1] + (b[1] - a[1]) * t; n_ = a[2] + (b[2] - a[2]) * t
                r_, c_ = int((WN - n_) / RES), int(x / RES)
                if 0 <= r_ < H and 0 <= c_ < W:
                    img[r_, c_] = a[3] + (b[3] - a[3]) * t
    return img


def line_dist(lines):
    m = ~np.isnan(line_value(lines))
    d, idx = ndimage.distance_transform_edt(~m, return_indices=True)
    return d * RES, idx


riv_d, riv_i = line_dist(rivers.values())
riv_v = line_value(rivers.values())
riv_y = riv_v[riv_i[0], riv_i[1]]
rd_d, rd_i = line_dist(roads.values())
rd_v = line_value(roads.values())
road_y = rd_v[rd_i[0], rd_i[1]]
rg_d, _ = line_dist(ridges.values())

city_d = np.full((H, W), 1e9)
for c in cities:
    city_d = np.minimum(city_d, np.hypot(X - c['x'], N - c['n']))

# ------------------------------------------------------------------ biçim: sırt kayalığı + vadi dalgası
rid = ridged(2600, 5, 7)
fb = fbm(5200, 5, 19)
near_ridge = np.exp(-(rg_d / 2600.0) ** 2)
calm = np.clip(np.minimum(np.minimum(rd_d / 700.0, riv_d / 500.0), city_d / 1100.0), 0, 1)   # yol / su / şehir yakınında sakin
detail = (rid - .45) * 160 * near_ridge + (fb - .5) * 70
h = base + detail * calm * np.clip(dland / 900.0, 0, 1) + np.clip(dland / 1500.0, 0, 1) * fb * 40 * calm

# ------------------------------------------------------------------ nehir yatağı (CW04 §1: 0–3 m ıslak kenar, 3–12 m çakıl/saz, sonra şev)
bed_w = 14.0 + 20.0 * np.clip((400 - np.nan_to_num(riv_y, nan=400)) / 400, 0, 1)   # aşağı akışta geniş
dd = riv_d - bed_w
river_floor = riv_y - 2.5
bank = np.where(dd <= 0, river_floor,
        np.where(dd < 3, riv_y + dd * .15,
        np.where(dd < 12, riv_y + .45 + (dd - 3) * .35, riv_y + 3.6 + (dd - 12) * .5)))
inriv = (riv_d < 900) & LAND
h = np.where(inriv, np.minimum(h, bank), h)

# ------------------------------------------------------------------ yol: 3,6 m ana kol, 6–12 m harmanla
road_half = 4.0
tb = np.clip((rd_d - road_half) / 10.0, 0, 1)
tb = tb * tb * (3 - 2 * tb)
on_road = rd_d < road_half + 10
# köprü: yol nehir yatağı üstündeyse araziyi doldurma (köprü kaydı aşağıda)
gap = road_y - h
bridge_px = on_road & (((riv_d < bed_w + 3) & (road_y > riv_y + 3)) | (gap > 12))
tunnel_px = on_road & (gap < -12)
h = np.where(on_road & ~bridge_px & ~tunnel_px, road_y * (1 - tb) + h * tb, h)

# ------------------------------------------------------------------ şehir mahalle düzlükleri (meydan r 45 m düz, 140 m'ye harman)
for c in cities:
    for (x, n_, y) in c['d']:
        d = np.hypot(X - x, N - n_)
        t = np.clip((d - 45) / 95.0, 0, 1); t = t * t * (3 - 2 * t)
        m = d < 140
        h[m] = y * (1 - t[m]) + h[m] * t[m]

# ------------------------------------------------------------------ deniz
h = np.where(LAND, np.maximum(h, 0.6), np.minimum(h, -1.0 - np.clip(dsea / 40, 0, 40)))
h = h.astype(np.float32)
h.tofile(os.path.join(OUT, 'height.bin'))

# ------------------------------------------------------------------ denetim
lines = []
def chk(name, lines_, key):
    errs = []
    for nm, v in lines_.items():
        for s, x, n_, y in v:
            r_, c_ = int((WN - n_) / RES), int(x / RES)
            if 0 <= r_ < H and 0 <= c_ < W:
                errs.append((abs(float(h[r_, c_]) - y), nm, s, y, float(h[r_, c_])))
    errs.sort(reverse=True)
    lines.append(f'{name}: {len(errs)} nokta, en büyük sapma ' + ', '.join(f'{e[1]}#{e[2]} hedef {e[3]:.0f} arazi {e[4]:.0f}' for e in errs[:5]))
    return errs
chk('yol', roads, 'Y_m'); chk('nehir', rivers, 'su_Y_m'); chk('sırt', ridges, 'tepe_Y_m')
for nm, v in rivers.items():
    ys = [a[3] for a in v]
    if any(b > a for a, b in zip(ys, ys[1:])):
        lines.append(f'UYARI nehir {nm} akış yönünde yükseliyor: {ys}')
for c in cities:
    errs = []
    for (x, n_, y) in c['d']:
        r_, c_ = int((WN - n_) / RES), int(x / RES)
        errs.append(abs(float(h[r_, c_]) - y))
    lines.append(f"şehir {c['id']}: baz {c['base']:.0f}, mahalle kot sapması en çok {max(errs):.1f} m")
br = ndimage.label(bridge_px)[1]
lines.append(f'köprü adayı (yol nehir yatağı üstünde ya da araziden >12 m yüksek): {br} bölge')
tl, tn = ndimage.label(tunnel_px)
lines.append(f'tünel / yarma adayı (yol araziden >12 m alçak): {tn} bölge, ' + ', '.join(f'{X[sl].mean()/1000:.1f},{N[sl].mean()/1000:.1f}' for sl in ndimage.find_objects(tl)[:12]))
blk = ndimage.label(bridge_px)[0]
lines.append('köprü yerleri: ' + ', '.join(f'{X[sl].mean()/1000:.1f},{N[sl].mean()/1000:.1f}' for sl in ndimage.find_objects(blk)[:60]))
slope = np.degrees(np.arctan(np.hypot(*np.gradient(h, RES))))
lines.append(f'eğim (kara): ortanca {np.median(slope[LAND]):.1f}°, %95 {np.percentile(slope[LAND], 95):.1f}°, en çok {slope[LAND].max():.1f}°')
road_slope = slope[(rd_d < 4) & LAND & ~bridge_px & ~tunnel_px]
lines.append(f'yol üstü eğim: ortanca {np.median(road_slope):.1f}°, %95 {np.percentile(road_slope, 95):.1f}° (hedef ≤ 4.8° = 1:12)')
lines.append(f'kara {LAND.mean()*100:.1f}% ; kot aralığı {h.min():.0f} .. {h.max():.0f} m')
open(os.path.join(OUT, 'check.txt'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
json.dump({'res': RES, 'w': W, 'h': H, 'x_km': [0, 60], 'n_km': [0, 46], 'row0': 'north',
           'godot': '((X-30)*1000, Y, (23-N)*1000)', 'cities': cities}, open(os.path.join(OUT, 'meta.json'), 'w', encoding='utf-8'), ensure_ascii=False)

# ------------------------------------------------------------------ önizleme: hipsometrik renk + gölgeleme + çizgiler
gy, gx = np.gradient(h, RES)
shade = np.clip(.75 + (-gx * .7 + gy * .7) * 1.6, .35, 1.25)
stops = [(-60, (30, 60, 110)), (-2, (70, 120, 170)), (0, (214, 200, 150)), (20, (120, 160, 90)), (120, (90, 140, 70)),
         (300, (150, 140, 90)), (550, (140, 115, 95)), (800, (225, 225, 225))]
col = np.zeros((H, W, 3))
for k in range(3):
    col[..., k] = np.interp(h, [s[0] for s in stops], [s[1][k] for s in stops])
col = np.clip(col * np.where(LAND, shade, 1.0)[..., None], 0, 255).astype(np.uint8)
im = Image.fromarray(col)
d = ImageDraw.Draw(im)
for v in rivers.values():
    d.line([to_px(a[1], a[2]) for a in v], fill=(40, 110, 220), width=3)
for v in ridges.values():
    d.line([to_px(a[1], a[2]) for a in v], fill=(120, 60, 40), width=1)
for v in roads.values():
    d.line([to_px(a[1], a[2]) for a in v], fill=(250, 235, 120), width=2)
for c in cities:
    px, py = to_px(c['x'], c['n'])
    d.ellipse([px - 18, py - 18, px + 18, py + 18], outline=(255, 60, 60), width=2)
    d.text((px + 20, py - 8), f"{c['id']} {c['base']:.0f}m", fill=(255, 255, 255))
for r in nodes:
    if r['kod'] == 'U':
        px, py = to_px(float(r['X_km']) * 1000, float(r['N_km']) * 1000)
        d.rectangle([px - 5, py - 5, px + 5, py + 5], outline=(255, 0, 255), width=2)
        d.text((px + 7, py + 4), r['alan'], fill=(255, 180, 255))
im.save(os.path.join(OUT, 'preview.png'))
im.resize((W // 2, H // 2), Image.LANCZOS).save(os.path.join(OUT, 'preview_small.jpg'), quality=88)
print('yazıldı', OUT)
