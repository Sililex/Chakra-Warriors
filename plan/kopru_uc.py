"""Köprü uçları: yabani karelerdeki yol köprülerinin tabliyesi iki uçta yolla aynı kota gelir (2026-12-23: Ateş Ülkesi'nin 91 taş köprüsünün iki ucu da
yoldan 2-4 m yukarıdaydı, modelin tabliyesi tabanından 2,26 m yukarıda başlıyor). Uçları farklı kottaysa alçak uca toprak rampa.
parsel.py ve parsel_el_yaz.py'nin sonunda çalışır; tekrar çalıştırmak zararsız. KURU=1: yalnız ölç. Sınav bölgelerinin sütundan sütuna köprülerine dokunmaz."""
import json, zlib, re, glob, struct, os, math, collections, numpy as np
KOK = 'D:/Naruto 3D Game/'; O = KOK + 'godot/data/world/parsel/'; KURU = os.environ.get('KURU'); P = json.load(open(O + 'parsel.json', encoding='utf8')); AD, N, BO, X0, Z0 = P['ad'], P['n'], P['boyut'], P['x0'], P['z0']; NN = N * N
K = [i for i, a in enumerate(AD) if re.search('kopru|bridge', a) and 'rope' not in a]; kar = {tuple(j['k']): j for j in P['kare']}; F, H, MO = {}, {}, {}


def coz(k):
    if k not in H:
        j = kar.get(k); H[k] = None
        if j:
            if j['f'] not in F: F[j['f']] = open(O + 'kare_%02d.bin' % j['f'], 'rb').read()
            b = np.frombuffer(zlib.decompress(F[j['f']][j['o']:j['o'] + j['l']]), 'u1').copy(); z = (b[:NN].astype(int) | (b[NN:2 * NN].astype(int) << 8)).reshape(N, N); d = (z >> 1) ^ (-(z & 1)); d[:, 0] = np.cumsum(d[:, 0]); H[k] = [b, (np.cumsum(d, 1) & 65535) * .02 - 100, False]
    return H[k]


def yaz_h(q):   # yukseklik izgarasi -> bayt duzlemleri (parsel.gd _coz_gd ile ayni kod)
    v = np.rint((q[1] + 100) / .02).astype(int); d = v.copy(); d[:, 1:] = v[:, 1:] - v[:, :-1]; d[1:, 0] = v[1:, 0] - v[:-1, 0]; d = ((d + 32768) & 65535) - 32768; z = ((d << 1) ^ (d >> 15)) & 65535; q[0][:NN] = (z & 255).ravel(); q[0][NN:2 * NN] = (z >> 8).ravel()


# Konoha'nin arazisi (kenari 2400 m'lik kare) oyunda kir karelerini ezer: orada kare zemini degil oyunun gercek zemini (dbg_zemin_dok.gd dokumu) gecerli.
# Kare zemini okununca sur dibindeki tas kopru 2 m kaldirilip kiyinin ustunde havada kaliyordu (2026-12-24). Kapi onundeki vadi haric.
_KZ = np.fromfile(KOK + '_tmp/sehir/konoha_zemin.bin', '<f4'); KZH = _KZ[5:].reshape(int(_KZ[4]), int(_KZ[3])); KZ0 = _KZ[:5].astype(float)
def konoha_zem(x, z):
    kare = abs(x + 500.) < 1197 and abs(z - 280.) < 1197   # koyun kendi arazisi; daire: Olum Ormani yamasi (dokum 234 koprude oyunla karsilastirildi)
    if not (kare or math.hypot(x + 500., z - 750.) < 1640.) or (-1060 <= x <= 60 and 1032 <= z <= 2152): return None
    u, v = (x - KZ0[0]) / KZ0[2], (z - KZ0[1]) / KZ0[2]; i, j = int(u), int(v); a, b = u - i, v - j
    return float((KZH[j, i] * (1 - a) + KZH[j, i + 1] * a) * (1 - b) + (KZH[j + 1, i] * (1 - a) + KZH[j + 1, i + 1] * a) * b)


def zem(x, z):
    g = konoha_zem(x, z)
    if g is not None: return g
    k = (int((x - X0) // BO), int((z - Z0) // BO)); q = coz(k)
    if q is None: return np.nan
    u, v = (x - X0 - k[0] * BO) / BO * (N - 1), (z - Z0 - k[1] * BO) / BO * (N - 1); i, j = min(int(u), N - 2), min(int(v), N - 2); a, b = u - i, v - j; h = q[1]; return (h[j, i] * (1 - a) + h[j, i + 1] * a) * (1 - b) + (h[j + 1, i] * (1 - a) + h[j + 1, i + 1] * a) * b


def model(ad):   # (uzun eksen, uc-, uc+, tabliye kotu uc-, uc+)
    if ad in MO: return MO[ad]
    b = open(glob.glob(KOK + 'godot/assets/world_bl/*/%s.glb' % ad)[0], 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]; T = []
    def oku(i, t, w): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; return np.frombuffer(B, t, a['count'] * w, v.get('byteOffset', 0) + a.get('byteOffset', 0))
    for q in j['nodes']:
        if 'mesh' not in q or 'uzak' in q['name'] or q.get('rotation'): continue
        for x in j['meshes'][q['mesh']]['primitives']: T.append((oku(x['attributes']['POSITION'], '<f4', 3).reshape(-1, 3) + np.array(q.get('translation', [0, 0, 0])))[oku(x['indices'], {5121: 'u1', 5123: '<u2', 5125: '<u4'}[j['accessors'][x['indices']]['componentType']], 1)].reshape(-1, 3, 3))
    T = np.vstack(T); lo, hi = T.min((0, 1)), T.max((0, 1)); ax = 0 if hi[0] - lo[0] > hi[2] - lo[2] else 2; dk = 2 - ax; A, B_, C = T[:, 0][:, [ax, dk]], T[:, 1][:, [ax, dk]], T[:, 2][:, [ax, dk]]; D = (B_[:, 0] - A[:, 0]) * (C[:, 1] - A[:, 1]) - (C[:, 0] - A[:, 0]) * (B_[:, 1] - A[:, 1]); D = np.where(abs(D) < 1e-9, 1e-9, D)
    def ust(u, w): l1 = ((u - A[:, 0]) * (C[:, 1] - A[:, 1]) - (C[:, 0] - A[:, 0]) * (w - A[:, 1])) / D; l2 = ((B_[:, 0] - A[:, 0]) * (w - A[:, 1]) - (u - A[:, 0]) * (B_[:, 1] - A[:, 1])) / D; m = (l1 >= 0) & (l2 >= 0) & (l1 + l2 <= 1); y = (T[:, 0, 1] + (T[:, 1, 1] - T[:, 0, 1]) * l1 + (T[:, 2, 1] - T[:, 0, 1]) * l2)[m]; return y.max() if len(y) else np.nan
    e = hi[dk] - lo[dk]; r = [float(np.nanmedian([ust(u + s * g, w * e) for g in (.2, .35, .5, .7) for w in (-.12, -.05, .02, .06, .13)])) for u, s in ((lo[ax], 1), (hi[ax], -1))]; MO[ad] = (ax, float(lo[ax]), float(hi[ax]), *r); return MO[ad]


say = collections.Counter(); kal = []
for k in list(kar):
    j = kar[k]; n = j['buyuk'] + j['kucuk']; q = coz(k) if n else None
    if q is None: continue
    e = q[0][6 * NN:]; c = lambda i: e[2 * i * n:(2 * i + 1) * n].astype(int) | (e[(2 * i + 1) * n:(2 * i + 2) * n].astype(int) << 8)
    ox, oz = X0 + k[0] * BO, Z0 + k[1] * BO; no, cx, cz, cy, cw, cs = [c(i) for i in range(6)]
    for i in np.flatnonzero(np.isin(no, K)):
        ad = AD[no[i]]; x, z, y, yaw, sc = ox - 200 + cx[i] / 43, oz - 200 + cz[i] / 43, -100 + cy[i] * .02, cw[i] * 1e-4, cs[i] * 5e-4; ax, lo, hi, a, b = model(ad); d = np.array([math.cos(yaw), -math.sin(yaw)] if ax == 0 else [math.sin(yaw), math.cos(yaw)]); U = [(np.array([x, z]) + d * lo * sc, -d, a * sc), (np.array([x, z]) + d * hi * sc, d, b * sc)]
        g = [y + t - zem(*(p + v * .6)) for p, v, t in U]
        if not all(np.isfinite(g)) or min(g) > 5 or (ad == 'bridge_red_steel' and max(g) > 5): say['sutun/kenar'] += 1; continue
        ort = sum(g) / 2 if abs(g[0] - g[1]) < 1.2 else min(g); ort = 0. if abs(ort) < .3 else ort - .08; y -= ort; g = [v - ort for v in g]
        if ort: say[ad + ' indi'] += 1; v = int(round((y + 100) / .02)); e[6 * n + i], e[7 * n + i] = v & 255, v >> 8; q[2] = True
        for (p, v, t), f in zip(U, g):   # alcak uca toprak rampa
            if f < .45: continue
            say[ad + ' rampa'] += 1; ko = y + t - .06; L = min(max(f / .22, 10.), 34.); r = 5.5 * max(1, sc * .8); kal.append((ad, round(p[0]), round(p[1]), round(f, 1)))
            for kk in {(int((p[0] + s * 45 - X0) // BO), int((p[1] + t2 * 45 - Z0) // BO)) for s in (-1, 1) for t2 in (-1, 1)}:
                w = coz(kk)
                if w is None: continue
                gx, gz = np.meshgrid(X0 + kk[0] * BO + np.arange(N) * BO / (N - 1), Z0 + kk[1] * BO + np.arange(N) * BO / (N - 1)); s = (gx - p[0]) * v[0] + (gz - p[1]) * v[1]; u = abs(-(gx - p[0]) * v[1] + (gz - p[1]) * v[0]); m = (s > -1.) & (s < L + 6) & (u < r + 12); hd = ko - np.clip(s - 3, 0, None) * f / L; hd = hd - np.clip(u - r, 0, None) * .62; w[1] = np.where(m & (hd > w[1]), hd, w[1]); w[2] = True; w.append(1)
# altinda cukur / su olmayan boru kopruler (Yagmur Ulkesi, yolun 24 m yaninda sus diye dizilmisti): kareden silinir
sil = AD.index('bridge_pipe') if 'bridge_pipe' in AD else -1
for k in list(kar):
    j = kar[k]; n = j['buyuk'] + j['kucuk']; q = H.get(k)
    if not n or q is None or sil < 0: continue
    e = q[0][6 * NN:]; no = e[:n].astype(int) | (e[n:2 * n].astype(int) << 8); kal_ = no != sil
    if kal_.all(): continue
    say['kuru boru kopru silindi'] += int((~kal_).sum()); assert len(e) == 13 * n; q[0] = np.r_[q[0][:6 * NN], e.reshape(13, n)[:, kal_].ravel()]; nb = j['buyuk']; j['buyuk'] -= int((~kal_[:nb]).sum()); j['kucuk'] -= int((~kal_[nb:]).sum()); assert j['buyuk'] + j['kucuk'] == kal_.sum(); j['n'] = len(q[0]); q[2] = True
print('kopru', dict(say)); print('rampa', kal)
if not KURU:
    Y = {}
    for j in sorted(P['kare'], key=lambda j: (j['f'], j['o'])):
        f = j['f']; k = tuple(j['k']); q = H.get(k); Y.setdefault(f, [b'', 0])
        if f not in F: F[f] = open(O + 'kare_%02d.bin' % f, 'rb').read()
        if q and q[2]:
            if len(q) > 3: yaz_h(q)
            z = zlib.compress(q[0].tobytes(), 7); assert len(q[0]) == j['n']
        else: z = F[f][j['o']:j['o'] + j['l']]
        j['o'], j['l'] = Y[f][1], len(z); Y[f][0] += z; Y[f][1] += len(z)
    for f in Y: open(O + 'kare_%02d.bin' % f, 'wb').write(Y[f][0])
    json.dump(P, open(O + 'parsel.json', 'w'), separators=(',', ':')); print('YAZILDI', sum(1 for q in H.values() if q and q[2]), 'kare')

import subprocess, sys
if not KURU: subprocess.run([sys.executable, KOK + 'plan/kopru_liste.py'], check=True)   # oyunun kopru tabliyesi listesi
