"""Dere yataklarini su seridinin altinda kesintisiz kazar (kare dosyalari uzerinde; tekrar kosmak zararsiz).
Kok: parsel.py yatagi 8 m arayla dizili dere NOKTALARINA uzaklikla kaziyordu; dar derede iki nokta arasi kazilmiyor,
su seridi cimin altinda parca parca kaliyordu. Burada uzaklik nokta degil PARCA (dogru parcasi) uzakligidir.
parsel.py'den sonra ve parsel_el_yaz.py'den sonra kosulur: python plan/dere_oy.py"""
import json, zlib, numpy as np
OUT = 'D:/Naruto 3D Game/godot/data/world/parsel/'
P = json.load(open(OUT + 'parsel.json', encoding='utf8'))
n, res, B, X0, Z0 = P['n'], P['res'], P['boyut'], P['x0'], P['z0']
SEG = []
for k in P['kare']:
    for s in k['dere']:
        a = np.array(s, float)
        SEG.extend(np.c_[a[:-1], a[1:]])          # x0 z0 lv0 g0 x1 z1 lv1 g1
# Genis nehrin icindeki elle yapilmis adalar (Kiri limani, parseller/p03_sis_halici.py ADA): kazilmaz. 2026-12-31: kaziliyordu, evler havada kaliyordu
ADA = [(30385., 6800., 50.), (30706., 6952., 25.), (30596., 6806., 11.), (30560., 6925., 15.), (30770., 6820., 17.), (30480., 6905., 12.), (30655., 6985., 10.), (30850., 6870., 12.), (30520., 6745., 13.), (30735., 6765., 10.)]
SEG = np.unique(np.round(np.array(SEG), 2), axis=0)
EN = {}
for q in SEG:
    r = max(q[3], q[7]) + 2
    for i in range(int((min(q[0], q[4]) - r - X0) // B), int((max(q[0], q[4]) + r - X0) // B) + 1):
        for j in range(int((min(q[1], q[5]) - r - Z0) // B), int((max(q[1], q[5]) + r - Z0) // B) + 1):
            EN.setdefault((i, j), []).append(q)


def coz(z):
    raw = zlib.decompress(z)
    N = n * n
    lo, hi = np.frombuffer(raw, 'u1', N, 0).astype(np.int64), np.frombuffer(raw, 'u1', N, N).astype(np.int64)
    zz = (lo | (hi << 8)).reshape(n, n)
    d = np.where(zz & 1, -((zz + 1) >> 1), zz >> 1)
    d[:, 0] = np.cumsum(d[:, 0])
    return raw, np.cumsum(d, axis=1) % 65536


def paketle(raw, u):
    d = u.copy(); d[:, 1:] = u[:, 1:] - u[:, :-1]; d[1:, 0] = u[1:, 0] - u[:-1, 0]
    d = ((d + 32768) % 65536 - 32768)
    zz = np.where(d >= 0, d * 2, -d * 2 - 1).astype(np.uint16).ravel()
    return zlib.compress((zz & 255).astype('u1').tobytes() + (zz >> 8).astype('u1').tobytes() + raw[2 * n * n:], 7)


D, say, kare = {}, 0, 0
yeni = {}
for j in P['kare']:
    f = j['f']
    if f not in D:
        D[f] = open(OUT + f'kare_{f:02d}.bin', 'rb').read(); yeni[f] = []
    z = D[f][j['o']:j['o'] + j['l']]
    k = tuple(j['k'])
    if k in EN:
        raw, u = coz(z)
        h = u / 50. - 100
        ox, oz = X0 + k[0] * B, Z0 + k[1] * B
        once = h.copy()
        M = np.frombuffer(raw, 'u1', 4 * n * n, 2 * n * n).reshape(4, n, n).copy()   # orman, toprak, camur, ot
        M0 = M.copy()
        for x0, z0, l0, g0, x1, z1, l1, g1 in EN[k]:
            r = max(g0, g1) + 2
            a0, a1 = max(0, int((min(x0, x1) - r - ox) // res)), min(n, int((max(x0, x1) + r - ox) // res) + 2)
            b0, b1 = max(0, int((min(z0, z1) - r - oz) // res)), min(n, int((max(z0, z1) + r - oz) // res) + 2)
            if a0 >= a1 or b0 >= b1: continue
            X, Z = np.meshgrid(ox + np.arange(a0, a1) * res, oz + np.arange(b0, b1) * res)
            vx, vz = x1 - x0, z1 - z0
            t = np.clip(((X - x0) * vx + (Z - z0) * vz) / max(vx * vx + vz * vz, .01), 0, 1)
            d = np.hypot(X - x0 - vx * t, Z - z0 - vz * t)
            lv = l0 + (l1 - l0) * t
            hw = g0 + (g1 - g0) * t - 2.2                 # oyundaki serit yari eni = yatak + 2.2
            e = d - np.maximum(hw, 2.4)                   # 4 m izgarada dar yatak da en az bir sira nokta tutsun
            hedef = lv - .35 - 1.0 * np.clip(-e / 2.4, 0, 1)
            s = h[b0:b1, a0:a1]
            # yalniz su duzeyinin az ustunde kalan yer: tepe icinden / koprudeki yuksek zemine dokunulmaz
            m = (e < 0) & (s > hedef) & (s - lv < 2.5)
            for ax, az, ar in ADA:
                if abs(ax - x0) < ar * 1.5 + r + 60 and abs(az - z0) < ar * 1.5 + r + 60: m &= np.hypot(X - ax, Z - az) > ar * 1.5
            s[m] = hedef[m]
            # suyun altinda ve dibinde ot bitmez, zemin camur
            islak = (e < 1.2) & (s < lv + .3)
            M[3, b0:b1, a0:a1][(e < 3.4) & (s < lv + .9)] = 0   # ot yogunlugu 4 m izgarada yayilir: kiyida bir sira pay
            c = M[2, b0:b1, a0:a1]
            c[islak & (c < 6)] = 6
        fark = int((np.abs(h - once) > .01).sum())
        if fark or (M != M0).any():
            raw = raw[:2 * n * n] + M.tobytes() + raw[6 * n * n:]
            u2 = np.clip(np.round((h + 100) * 50), 0, 65535).astype(np.int64)
            u2 = np.where(np.abs(h - once) > .01, u2, u)
            z = paketle(raw, u2)
            say += fark; kare += 1
    j['o'] = sum(len(q) for q in yeni[f]); j['l'] = len(z); yeni[f].append(z)
for f in D:
    open(OUT + f'kare_{f:02d}.bin', 'wb').write(b''.join(yeni[f]))
json.dump(P, open(OUT + 'parsel.json', 'w'), separators=(',', ':'), default=float)
print('dere parcasi', len(SEG), 'degisen kare', kare, 'nokta', say)
