"""CW02 şehir yerleşimi -> gösterim / aktarım verisi.  python tools/cw_world/gen_city.py konoha
Çıktı _tmp/world_cw/city_<id>.json:
  grid 4 m yerel arazi (merkez = şehir X,N; y = baza göre bağıl), parseller (tip, yer, cephe, ölçü, kot), sokak çizgileri.
Arazi: parsel tabanları düz (H), mahalle meydanları düz, sokaklar merkez -> ara nokta -> merkez kot doğrusu; arası Laplace,
şehir dışı kıta arazisine (height.bin) harmanlanır.
"""
import os, sys, csv, json, math
import numpy as np
from scipy import ndimage

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
CW2 = os.path.join(ROOT, '_tmp', 'cw02', 'x')
OUT = os.path.join(ROOT, '_tmp', 'world_cw')
cid = sys.argv[1] if len(sys.argv) > 1 else 'konoha'
meta = json.load(open(os.path.join(OUT, 'meta.json'), encoding='utf-8'))
city = [c for c in meta['cities'] if c['id'] == cid][0]
base = city['base']
cx, cn = city['x'], city['n']
centers = [(x - cx, n - cn, y - base) for (x, n, y) in city['d']]

GR, HALF = 4.0, 900.0
n = int(2 * HALF / GR)
gx = -HALF + (np.arange(n) + .5) * GR
gn = HALF - (np.arange(n) + .5) * GR
GX, GN = np.meshgrid(gx, gn)

# kıta arazisi (32 m) -> bilinear
H0 = np.fromfile(os.path.join(OUT, 'height.bin'), dtype=np.float32).reshape(meta['h'], meta['w'])
col = (cx + GX) / 32.0 - .5
row = (46000.0 - (cn + GN)) / 32.0 - .5
world = ndimage.map_coordinates(H0, [row, col], order=1, mode='nearest') - base

with open(os.path.join(CW2, 'parseller.csv'), encoding='utf-8-sig') as f:
    parcels = [r for r in csv.DictReader(f) if r['şehir'] == cid]
with open(os.path.join(CW2, 'sokaklar.csv'), encoding='utf-8-sig') as f:
    streets = [r for r in csv.DictReader(f) if r['şehir'] == cid]

val = np.zeros((n, n)); cnt = np.zeros((n, n)); fixed = np.zeros((n, n), bool)


def stamp(mask, y, w=1.0):
    val[mask] += y * w; cnt[mask] += w


# mahalle meydanları
for (x, nn, y) in centers:
    stamp(np.hypot(GX - x, GN - nn) < 22, y, 4)
# sokaklar: merkez a -> ara -> merkez b
lines = []
for s in streets:
    a, b = centers[int(s['hat'][0])], centers[int(s['hat'][1])]
    mx, mn = float(s['ara_X']), float(s['ara_N'])
    pts = []
    for (p, q) in (((a[0], a[1], a[2]), (mx, mn, (a[2] + b[2]) / 2)), ((mx, mn, (a[2] + b[2]) / 2), (b[0], b[1], b[2]))):
        L = math.hypot(q[0] - p[0], q[1] - p[1]); k = max(2, int(L / 4))
        for i in range(k + (1 if q is not None else 0)):
            t = i / k
            pts.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t))
    # yumuşat (Catmull benzeri: 3 tur ortalama), uçlar sabit
    P = np.array(pts)
    for _ in range(40):
        P[1:-1, :2] = P[1:-1, :2] * .5 + (P[:-2, :2] + P[2:, :2]) * .25
    lines.append({'id': s['hat'], 'kind': s['tür'], 'w': 7.0 if s['tür'] != 'köprü' else 5.0, 'pts': [[round(v, 2) for v in p] for p in P]})
    for (x, nn, y) in P:
        i, j = int((HALF - nn) / GR), int((x + HALF) / GR)
        if 0 <= i < n and 0 <= j < n:
            val[max(0, i - 1):i + 2, max(0, j - 1):j + 2] += y
            cnt[max(0, i - 1):i + 2, max(0, j - 1):j + 2] += 1
# parseller: taban düz (rotasyonlu dikdörtgen + 2 m pay)
out_p = []
for r in parcels:
    x, nn, H = float(r['X']), float(r['N']), float(r['H'])
    yaw = math.radians(float(r['cephe_derece']))
    en, dp = float(r['en']), float(r['derinlik'])
    fx, fn = math.sin(yaw), math.cos(yaw)            # cephe yönü (pusula)
    rx, rn = math.cos(yaw), -math.sin(yaw)           # sağ
    dx, dn = GX - x, GN - nn
    a_ = dx * rx + dn * rn; b_ = dx * fx + dn * fn
    m = (np.abs(a_) < en / 2 + 2) & (np.abs(b_) < dp / 2 + 2)
    stamp(m, H, 2)
    out_p.append({'tip': r['tip'], 'ad': r['ad'], 'mah': r['mahalle'], 'x': x, 'n': nn, 'y': H, 'face': float(r['cephe_derece']),
                  'en': en, 'dp': dp, 'h': float(r['yükseklik']), 'out': [float(r['çıkış_X']), float(r['çıkış_N'])]})

m = cnt > 0
val[m] /= cnt[m]
# şehir dışı (r > 760 m): kıta arazisi sabit
rr = np.hypot(GX, GN)
outer = rr > 800
val[outer] = world[outer]; m = m | outer
h = np.where(m, val, np.median(val[m]))
kern = np.array([[0, .25, 0], [.25, 0, .25], [0, .25, 0]])
for lvl in (8, 4, 2, 1):
    if lvl > 1:
        sh = (n // lvl, n // lvl)
        vs = ndimage.zoom(np.where(m, val, 0), 1 / lvl, order=0)
        ms = ndimage.zoom(m.astype(float), 1 / lvl, order=0) > .5
        hh = ndimage.zoom(h, 1 / lvl, order=1)
        for _ in range(600):
            hh = ndimage.convolve(hh, kern, mode='nearest'); hh[ms] = vs[ms]
        h = ndimage.zoom(hh, n / hh.shape[0], order=1)[:n, :n]
    else:
        for _ in range(400):
            h = ndimage.convolve(h, kern, mode='nearest'); h[m] = val[m]
# boş arazide hafif dalga (parsel / sokak dışında)
r_ = np.random.default_rng(3)
noise = ndimage.gaussian_filter(r_.standard_normal((n, n)), 6) * 6
free = ndimage.distance_transform_edt(~(m & ~outer)) * GR
h = h + noise * np.clip((free - 6) / 20, 0, 1) * np.clip((800 - rr) / 100, 0, 1)

# ara doku: paket yalnız ana sokak + temsilci parselleri veriyor. Ana döngünün (mahalle merkezleri) içi ara sokaklarla
# (ana sokaklara paralel, 34 m arayla) bölünür, ara sokağın iki yanına ev sırası; ev tabanı arazide düzlenir.
from matplotlib.path import Path as MPath
loop = [5, 2, 4, 7, 3, 1] if cid == 'konoha' else list(range(len(centers)))
poly = np.array([centers[i][:2] for i in loop])
cen = poly.mean(0); poly = cen + (poly - cen) * 1.12
inside = MPath(poly)
taken = []   # (x, n, r)
for p in out_p:
    taken.append((p['x'], p['n'], max(p['en'], p['dp']) * 0.55 + 2))
def dist_main(x, nn):
    best = 1e9
    for l in lines:
        P = np.array(l['pts'])[:, :2]
        best = min(best, float(np.min(np.hypot(P[:, 0] - x, P[:, 1] - nn))))
    return best
lanes = []
rng = np.random.default_rng(9)
for l in lines:
    P = np.array(l['pts'])[:, :2]
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    Nn = np.stack([-T[:, 1], T[:, 0]], 1)
    for side in (-1, 1):
        for k in (1, 2, 3, 4):
            Q = P + Nn * side * 34 * k
            ok = inside.contains_points(Q) & np.array([dist_main(*q) > 34 * k - 8 for q in Q])
            # en uzun kesintisiz parça
            runs = []; cur = []
            for i, o in enumerate(ok):
                if o: cur.append(i)
                elif cur: runs.append(cur); cur = []
            if cur: runs.append(cur)
            for r_ in runs:
                if len(r_) * 4 < 50: continue
                seg = Q[r_]
                lanes.append(seg)
lane_out = []
for seg in lanes:
    ys = [float(ndimage.map_coordinates(h, [[(HALF - q[1]) / GR - .5], [(q[0] + HALF) / GR - .5]], order=1)[0]) for q in seg]
    lane_out.append({'id': 'ara', 'kind': 'ara', 'w': 4.0, 'pts': [[round(float(q[0]), 2), round(float(q[1]), 2), round(y, 2)] for q, y in zip(seg, ys)]})
    acc = 8.0
    for i in range(1, len(seg)):
        acc += float(np.hypot(*(seg[i] - seg[i - 1])))
        if acc < 15.0: continue
        acc = 0.0
        t = seg[i] - seg[i - 1]; t /= np.linalg.norm(t) + 1e-9
        nrm = np.array([-t[1], t[0]])
        for sd in (-1, 1):
            c = seg[i] + nrm * sd * 9.5
            if not inside.contains_point(c) or dist_main(*c) < 11: continue
            if any(math.hypot(c[0] - a, c[1] - b) < r + 6.5 for (a, b, r) in taken): continue
            fd = -nrm * sd          # cephe ara sokağa bakar
            face = math.degrees(math.atan2(fd[0], fd[1])) % 360
            i0, j0 = int((HALF - c[1]) / GR), int((c[0] + HALF) / GR)
            H = float(h[i0, j0])
            out_p.append({'tip': 'home', 'ad': 'Ara ev', 'mah': 'ara', 'x': round(float(c[0]), 2), 'n': round(float(c[1]), 2), 'y': round(H, 2),
                          'face': round(face, 1), 'en': 11.0, 'dp': 10.0, 'h': 8.0, 'out': [0, 0], 'gen': True})
            taken.append((c[0], c[1], 6.5))
            m2 = np.hypot(GX - c[0], GN - c[1]) < 8.5
            h[m2] = H
lines = lines + lane_out
h = ndimage.gaussian_filter(h, .6) * 0 + h
print('ara sokak', len(lane_out), 'ara ev', sum(1 for p in out_p if p.get('gen')))

# yüzey: R = yol (toprak), G = meydan / avlu (taş)
from PIL import Image, ImageDraw
img = Image.new('L', (n, n), 0); d = ImageDraw.Draw(img)
for l in lines:
    d.line([((x + HALF) / GR, (HALF - nn) / GR) for (x, nn, y) in l['pts']], fill=255, width=max(1, int(l['w'] / GR)))
road = ndimage.gaussian_filter(np.asarray(img, np.float32) / 255, .7)
road = np.clip(road * 1.6, 0, 1)
plaza = np.zeros((n, n))
for (x, nn, y) in centers:
    plaza = np.maximum(plaza, np.clip((26 - np.hypot(GX - x, GN - nn)) / 4, 0, 1))
surf = [int(a) for a in (np.clip(road, 0, 1) * 255).astype(np.uint8).ravel()]
surf2 = [int(a) for a in (plaza * 255).astype(np.uint8).ravel()]
res = {'road': surf, 'plaza': surf2, 'id': cid, 'base': base, 'grid': GR, 'half': HALF, 'n': n, 'h': [round(float(v), 2) for v in h.ravel()],
       'centers': centers, 'parcels': out_p, 'streets': lines}
json.dump(res, open(os.path.join(OUT, f'city_{cid}.json'), 'w', encoding='utf-8'), ensure_ascii=False)
err = []
for p in out_p:
    i, j = int((HALF - p['n']) / GR), int((p['x'] + HALF) / GR)
    err.append(abs(h[i, j] - p['y']))
print(cid, 'parsel', len(out_p), 'sokak', len(lines), 'arazi', round(float(h.min()), 1), '..', round(float(h.max()), 1),
      'parsel kot sapması en çok', round(max(err), 2))
