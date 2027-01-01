"""Taki selaleleri: her selalenin dibine havuz kazar, su seridini kaldirir, model yerini plana yazar, yamac kesitini Blender'a verir.
Sira: sehir_taki.py -> agac_boy -> agac_mesafe -> sokak -> koy_taban -> BU -> blender -b --python plan/blender/taki_selale.py
Ham veri _tmp/kenar/yedek/taki_1223 degil, plan icindeki 'selale_ham' alaninda saklanir; ikinci kosu yeniden kazmaz."""
import sys


def kiyi():
    """havuzlari kiyi haritasina ekler (1 = su, 0 = cayir, ~7 m): su icinde cimen bitmez, kenari camur -> cakil -> seyrek ot. Tekrar kosulabilir."""
    import json, os
    import numpy as np
    import scipy.ndimage as nd
    from PIL import Image
    K = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/godot/data/world/sehir/'
    a = json.load(open(K + 'taki_arazi.json')); n, r = a['n'], a['res']; d = json.load(open(K + 'taki.json', encoding='utf8'))
    H = np.fromfile(K + 'taki_arazi.bin', '<f4').reshape(n, n); g = (np.arange(n) + .5) * r - n * r / 2; X, Z = np.meshgrid(g, g); su = np.zeros((n, n), bool)
    for x, z, y, rx, rz in d['gol']: su |= (((X - x) / rx) ** 2 + ((Z - z) / rz) ** 2 < 1.05) & (H < float(d['taban']) + y + .15)
    k = np.clip(1 - nd.distance_transform_edt(~su) * r / 7., 0, 1) ** 1.3; e = np.asarray(Image.open(K + 'taki_kiyi.png'), float) / 255
    Image.fromarray((np.maximum(k, e) * 255).astype(np.uint8)).save(K + 'taki_kiyi.png'); print('kiyi: havuz suyu', int(su.sum() * r * r), 'm2')


if 'kiyi' in sys.argv:
    kiyi(); sys.exit()

import json, math, sys, os
import numpy as np
from scipy import ndimage as nd
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\', '/') + '/'
K = KOK + 'godot/data/world/sehir/taki'
m = json.load(open(K + '_arazi.json')); d = json.load(open(K + '.json', encoding='utf8')); T = d['taban']
if d.get('selale_model'): sys.exit('zaten islenmis (selale_model var); once sehir_taki.py ile plani yeniden uret')
N, rs = m['n'], m['res']; H = np.fromfile(K + '_arazi.bin', '<f4').reshape(N, N).astype(float) - T
ek = (np.arange(N) + .5) * rs - N * rs / 2; X, Z = np.meshgrid(ek, ek)


def al(x, z):
    f = lambda q: (np.atleast_1d(np.asarray(q, float)) + N * rs / 2) / rs - .5
    return nd.map_coordinates(H, [f(z), f(x)], order=1, mode='nearest')


GEN = [16, 20, 24, 15, 26, 18, 22, 28, 20, 17, 21]   # her selale kendi genisliginde
veri = []; model = []; gol = []; sil = 0
for i, s in enumerate(d['selale']):
    a = np.array(s[0][:2]); u = a / np.hypot(*a); r1 = np.hypot(*s[2][:2]) + 3; w = GEN[i % len(GEN)]
    r = np.arange(r1 + 30, r1 - 56, -1.); h = al(r * u[0], r * u[1])
    dud = next(k for k in range(1, len(h)) if h[k] < h[:k].max() - 2.); dip = next((k for k in range(dud, len(h)) if h[k] < h[dud:].min() + 3.), len(h) - 1)
    rd, yd = float(r[dip]), float(h[dip]); R = w * .62 + 5.; rc = rd - R * .55; cx, cz = rc * u[0], rc * u[1]
    # havuz: cember ustundeki en alcak zeminden biraz asagi su; canak kiyidan ortaya iner; alcak kalan kiyi suya set olur
    D = np.hypot(X - cx, Z - cz); D = D + 1.6 * np.sin(np.arctan2(Z - cz, X - cx) * 3 + i) + .9 * np.sin(np.arctan2(Z - cz, X - cx) * 7 + 2 * i)
    kiyi = (D > R) & (D < R + 5) & (np.hypot(X, Z) < rd); wl = float(np.percentile(H[kiyi], 25)) - .35
    if wl < -1.: wl = -1.8   # dereye denk gelen selale: havuz derenin kendi su yuzu
    t = np.clip((R - D) / 5., 0, 1); H = np.where(D < R, np.minimum(H, wl - .15 - 2.1 * t * t * (3 - 2 * t)), H)
    set_ = (D >= R) & (D < R + 6) & (wl > -1.); H = np.where(set_, np.maximum(H, wl + .45 - .25 * np.clip((D - R - 2) / 4, 0, 1)), H)
    gol.append([round(cx, 1), round(cz, 1), round(wl, 2), round(R + 2.5, 1), round(R + 2.5, 1)])
    f = -u; yaw = math.atan2(f[0], f[1]); e = np.array([math.cos(yaw), -math.sin(yaw)]); ox, oz = rd * u[0], rd * u[1]
    lat = np.arange(-w / 2 - 6, w / 2 + 6.1, 1.); ileri = np.arange(-60., 14.1, 1.)     # ileri: vadiye dogru (+), yamac icine (-)
    G = np.array([al(ox + q * e[0] + ileri * f[0], oz + q * e[1] + ileri * f[1]) - wl for q in lat])
    veri.append(dict(i=i, w=w, R=R, merkez=(rd - rc), lat=lat.tolist(), ileri=ileri.tolist(), G=np.round(G, 2).tolist()))
    model.append(['tk_selale_%d' % i, round(ox, 2), round(oz, 2), round(yaw, 4), round(wl, 2), w])
    for k in ('agac', 'esya', 'kaya'):   # havuzda ve su perdesinde kalan bitki / esya
        L = d[k]; Y = []
        for q in L:
            x, z = [c for c in q if isinstance(c, (int, float))][:2]; p = np.array([x - ox, z - oz]); il = p @ f; yn = abs(p @ e)
            if math.hypot(x - cx, z - cz) < R + 2 or (yn < w / 2 + 2.5 and -45 < il < 4): sil += 1
            else: Y.append(q)
        d[k] = Y
    yp = [(q[0], round(math.hypot(q[1] - cx, q[2] - cz) - R, 1)) for q in d['yapi'] if math.hypot(q[1] - cx, q[2] - cz) < R + 9]
    print(i, 'w', w, 'dip r%.0f' % rd, 'havuz su %.1f R %.1f' % (wl, R), 'dudak +%.0f' % (h[dud - 1] - wl), 'yapi cakisma', yp)
d['selale_ham'] = d['selale']; d['selale'] = []; d['selale_model'] = model
G0 = d.get('gol') or []; G0 = [G0] if G0 and not isinstance(G0[0], list) else G0; d['gol'] = G0 + gol
(H + T).astype('<f4').tofile(K + '_arazi.bin'); b = open(K + '.json', 'rb').read(200); json.dump(d, open(K + '.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
os.makedirs(KOK + '_tmp/kenar', exist_ok=True); json.dump(veri, open(KOK + '_tmp/kenar/taki_selale_veri.json', 'w')); print('silinen bitki/esya', sil, 'gol', len(d['gol']))
kiyi()
