"""CW04 katlı geçiş alanları -> kat kaydı verisi + gri maket arazisi.
Çıktı _tmp/world_cw/layers.json : 17 alanın düğümleri (yerel m, L merkez), bağlar (profil: düz eğim / merdiven kolları),
imza modülü (U gövdesi: boy x en x kalınlık, yön), kat kimlikleri.
Ayrıca _tmp/world_cw/pilot_<alan>.json : 2 m ızgara yerel arazi (gri maket için), merdiven / gövde geometrisi.
Kurallar (CW04 §3-4): rıht ≤ 0,16, basış 0,34, en çok 12 rıht sonra 2,4 m sahanlık; ana kol 3,6 m, yan 2,4 m;
kesintisiz eğimli çarpışma, korkuluk 1,05 m; U katı yalnız kısa merkez açıklıkta model, gerisi yamaç.
"""
import os, csv, json, math, re, sys
import numpy as np
from scipy import ndimage

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
CW4 = os.path.join(ROOT, '_tmp', 'cw04', 'x')
OUT = os.path.join(ROOT, '_tmp', 'world_cw')


def rd(n):
    with open(os.path.join(CW4, n), encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def num(s):
    return float(str(s).replace(',', '.'))


nodes, links, sig, reg = {}, {}, {}, {}
for r in rd('dugum.csv'):
    nodes.setdefault(r['alan'], {})[r['kod']] = r
for r in rd('bag.csv'):
    links.setdefault(r['alan'], []).append(r)
for r in rd('imza.csv'):
    sig[r['ulke']] = r
for r in rd('bolge.csv'):
    reg[r['id']] = r

RISER, TREAD, MAXR, LAND = 0.16, 0.34, 12, 2.4


def module_dims(txt):
    m = re.search(r'(\d+(?:,\d+)?)\s*[×x]\s*(\d+(?:,\d+)?)\s*[×x]\s*(\d+(?:,\d+)?)', txt)
    return [num(m.group(i)) for i in (1, 2, 3)] if m else [18.0, 3.6, 2.4]


def profile(L, dy, risers, flights):
    """bağ profili: [(tür, yatay uzunluk, dy)] — merdiven ortada, kalanı iki yanda eşit düz (eğimsiz)."""
    if risers <= 0:
        return [('slope', L, dy)]
    rise = abs(dy) / risers
    segs = []
    left = risers
    stair_len = 0.0
    fl = []
    while left > 0:
        k = min(MAXR, left); left -= k
        fl.append(k)
    stair_len = sum(k * TREAD for k in fl) + LAND * (len(fl) - 1)
    pad = max(0.0, (L - stair_len) / 2)
    sgn = 1 if dy > 0 else -1
    segs.append(('flat', pad, 0.0))
    for i, k in enumerate(fl):
        segs.append(('stair', k * TREAD, sgn * k * rise))
        if i < len(fl) - 1:
            segs.append(('landing', LAND, 0.0))
    segs.append(('flat', max(0.0, L - pad - stair_len), 0.0))
    return segs


out = {}
focus = {}
for area, nd in nodes.items():
    if 'L' not in nd:   # odak noktası (A-D anlatım sırası), katlı alan değil
        focus[area] = {k: {'x_km': num(r['X_km']), 'n_km': num(r['N_km']), 'y': num(r['kot_m']), 'name': r['ad']} for k, r in nd.items()}
        continue
    L0 = nd['L']
    cx, cn, cy = num(L0['X_km']) * 1000, num(L0['N_km']) * 1000, num(L0['kot_m'])
    loc = {}
    for k, r in nd.items():
        loc[k] = {'x': round(num(r['X_km']) * 1000 - cx, 2), 'n': round(num(r['N_km']) * 1000 - cn, 2),
                  'y': round(num(r['kot_m']) - cy, 2), 'floor': int(r['sıra']), 'name': r['ad']}
    lk = []
    for r in links.get(area, []):
        a, b = loc[r['bas']], loc[r['son']]
        L = math.hypot(b['x'] - a['x'], b['n'] - a['n'])
        dy = b['y'] - a['y']
        risers, flights = int(num(r['riht'])), int(num(r['kol']))
        width = 3.6 if r['erisim'] == 'yaya' else 2.4
        lk.append({'a': r['bas'], 'b': r['son'], 'use': r['islev'], 'access': r['erisim'], 'len': round(L, 2), 'dy': dy,
                   'risers': risers, 'flights': flights, 'width': width, 'segs': profile(L, dy, risers, flights)})
    s = sig.get(area, {})
    dims = module_dims(s.get('referans_modul', ''))
    out[area] = {'name': reg[area]['ad'], 'origin_km': [cx / 1000, cn / 1000], 'base_y': cy,
                 'floors': reg[area]['katlar'].split(' / '), 'levels': [num(v) - cy for v in reg[area]['kotlar'].split()],
                 'nodes': loc, 'links': lk,
                 'span': {'yaw_deg': num(s.get('boyuna_yon', 0)), 'len': dims[0], 'w': dims[1], 'thick': dims[2],
                          'top': num(s.get('U_Y', cy)) - cy, 'text': s.get('referans_modul', '')}}
out_all = {'regions': out, 'focus': focus}
json.dump(out_all, open(os.path.join(OUT, 'layers.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('katlı alan', len(out), 'odak', len(focus), 'bağ', sum(len(v['links']) for v in out.values()))

# ------------------------------------------------------------------ pilot arazi (2 m ızgara)
GR, HALF = 2.0, 200.0


def pilot(area):
    A = out[area]
    n = int(2 * HALF / GR)
    val = np.zeros((n, n)); cnt = np.zeros((n, n))
    nofill = np.zeros((n, n), bool)

    def put(x, nn, y, rad=0):
        i, j = int((HALF - nn) / GR), int((x + HALF) / GR)
        for di in range(-rad, rad + 1):
            for dj in range(-rad, rad + 1):
                if 0 <= i + di < n and 0 <= j + dj < n:
                    val[i + di, j + dj] += y; cnt[i + di, j + dj] += 1
    sp = A['span']
    U = A['nodes']['U']
    ax = (math.sin(math.radians(sp['yaw_deg'])), math.cos(math.radians(sp['yaw_deg'])))   # pusula: 0 kuzey, 90 doğu
    stairs = []
    for l in A['links']:
        a, b = A['nodes'][l['a']], A['nodes'][l['b']]
        dx, dn = b['x'] - a['x'], b['n'] - a['n']
        L = math.hypot(dx, dn); ux, un = dx / L, dn / L
        t, y = 0.0, a['y']
        for kind, sl, sdy in l['segs']:
            k = max(1, int(sl / 1.0))
            for i in range(k + 1):
                f = i / k
                px, pn = a['x'] + ux * (t + sl * f), a['n'] + un * (t + sl * f)
                py = y + sdy * f
                # U gövdesinin üstündeki kısım: arazi değil gövde (açıklık ±len/2)
                along = (px - U['x']) * ax[0] + (pn - U['n']) * ax[1]
                across = -(px - U['x']) * ax[1] + (pn - U['n']) * ax[0]
                on_span = abs(py - sp['top']) < .5 and abs(along) < sp['len'] / 2 + 1 and abs(across) < 4
                if on_span:
                    continue
                if kind in ('stair', 'landing'):
                    if 0.1 < f < 0.9:
                        put(px, pn, py - 0.45, 0)     # merdiven geometrisi arazinin 0,45 m üstünde kalsın (düz kısma taşmasın)
                else:
                    put(px, pn, py, 1)
            if kind in ('stair', 'landing'):
                stairs.append({'kind': kind, 'x0': round(a['x'] + ux * t, 3), 'n0': round(a['n'] + un * t, 3), 'y0': round(y, 3),
                               'x1': round(a['x'] + ux * (t + sl), 3), 'n1': round(a['n'] + un * (t + sl), 3), 'y1': round(y + sdy, 3),
                               'w': l['width'], 'link': l['a'] + l['b']})
            t += sl; y += sdy
    m = cnt > 0
    val[m] /= cnt[m]
    # ölçekli çok ızgaralı Laplace doldurma (Neumann kenar)
    h = np.full((n, n), float(np.mean(val[m])))
    kern = np.array([[0, .25, 0], [.25, 0, .25], [0, .25, 0]])
    for lvl in (8, 4, 2, 1):
        if lvl > 1:
            vs = ndimage.zoom(np.where(m, val, 0), 1 / lvl, order=0); ms = ndimage.zoom(m.astype(float), 1 / lvl, order=0) > .5
            cs = ndimage.zoom(cnt, 1 / lvl, order=0)
            hh = ndimage.zoom(h, 1 / lvl, order=1)
            for _ in range(800):
                hh = ndimage.convolve(hh, kern, mode='nearest'); hh[ms] = vs[ms]
            h = ndimage.zoom(hh, n / hh.shape[0], order=1)[:n, :n]
        else:
            for _ in range(600):
                h = ndimage.convolve(h, kern, mode='nearest'); h[m] = val[m]
    # merdiven / sahanlık izinin altında arazi rampanın en az 0,3 m altında kalsın (komşu düz kısımdan taşmasın)
    gx = (np.arange(n) + .5) * GR - HALF
    GX, GN = np.meshgrid(gx, HALF - (np.arange(n) + .5) * GR)
    for st in stairs:
        dx, dn = st['x1'] - st['x0'], st['n1'] - st['n0']
        L2 = dx * dx + dn * dn
        tr = ((GX - st['x0']) * dx + (GN - st['n0']) * dn) / L2
        t = np.clip(tr, 0, 1)
        dist = np.hypot(GX - (st['x0'] + dx * t), GN - (st['n0'] + dn * t))
        lim = st['y0'] + (st['y1'] - st['y0']) * t - 0.3
        msk = (dist < st['w'] / 2 + 1.5) & (tr > 0.02) & (tr < 0.98)
        h[msk] = np.minimum(h[msk], lim[msk])
    # gövde açıklığının altında alt yolun geçtiği yarık: gövde iki ucu yamaca otursun (uçlarda kot = üst)
    res = {'area': area, 'grid': GR, 'half': HALF, 'n': n, 'h': [round(float(v), 2) for v in h.ravel()],
           'stairs': stairs, 'span': {**sp, 'x': U['x'], 'n': U['n']}, 'nodes': A['nodes'], 'links': A['links']}
    json.dump(res, open(os.path.join(OUT, f'pilot_{area}.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    # denetim: düğüm kotu / arazi
    for k, v in A['nodes'].items():
        i, j = int((HALF - v['n']) / GR), int((v['x'] + HALF) / GR)
        print(f"  {area} {k} hedef {v['y']:+.1f}  arazi {h[i, j]:+.1f}  ({v['name']})")
    print(' ', area, 'merdiven/sahanlık parçası', len(stairs), 'arazi', round(float(h.min()), 1), '..', round(float(h.max()), 1))


pilot(sys.argv[1] if len(sys.argv) > 1 else 'fire')
