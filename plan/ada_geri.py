"""Kiri limanindaki elle yapilmis adalari (parseller/p03_sis_halici.py ADA) nehir kazisindan sonra geri koyar: 29 Aralik'ta dere_oy.py adalari kazip
suyun altina gommustu, evler havada duruyordu (2026-12-31, oyuncu Teppei). dere_oy.py artik adalara dokunmuyor; bu betik bozulmus veriyi onarir. Ust uste kosulabilir.   python plan/ada_geri.py [--yaz]"""
import json, sys, zlib, numpy as np
OUT = 'D:/Naruto 3D Game/godot/data/world/parsel/'; P = json.load(open(OUT + 'parsel.json', encoding='utf8')); n, R, B, X0, Z0 = P['n'], P['res'], P['boyut'], P['x0'], P['z0']; SU = 4.7
ADA = [(30385., 6800., 50., 2.2), (30706., 6952., 25., 1.7), (30596., 6806., 11., 1.2), (30560., 6925., 15., .9), (30770., 6820., 17., .9), (30480., 6905., 12., .8), (30655., 6985., 10., .7), (30850., 6870., 12., .8), (30520., 6745., 13., .9), (30735., 6765., 10., .7)]
ss = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((v - a) / (b - a), 0, 1))
def lat(ix, iz, s): h = (ix.astype(np.int64) * 374761393 + iz.astype(np.int64) * 668265263 + s * 2246822519) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; h ^= h >> 16; return (h & 16777215) / 16777215.
def vn(x, z, s): ix, iz = np.floor(x), np.floor(z); fx, fz = x - ix, z - iz; ux, uz_ = fx * fx * (3 - 2 * fx), fz * fz * (3 - 2 * fz); a = lat(ix, iz, s) * (1 - ux) + lat(ix + 1, iz, s) * ux; b = lat(ix, iz + 1, s) * (1 - ux) + lat(ix + 1, iz + 1, s) * ux; return a * (1 - uz_) + b * uz_
def fbm(x, z, o, s): return vn(x / o, z / o, s) * .55 + vn(x / o * 2.1 + 5, z / o * 2.1, s + 1) * .3 + vn(x / o * 4.3, z / o * 4.3 + 9, s + 2) * .15


D = {}; yeni = {}
for j in P['kare']:
    f = j['f']
    if f not in D: D[f] = open(OUT + f'kare_{f:02d}.bin', 'rb').read(); yeni[f] = []
    z = D[f][j['o']:j['o'] + j['l']]; ox, oz = X0 + j['k'][0] * B, Z0 + j['k'][1] * B
    if any(ox - a[2] * 1.5 < a[0] < ox + B + a[2] * 1.5 and oz - a[2] * 1.5 < a[1] < oz + B + a[2] * 1.5 for a in ADA):
        raw = zlib.decompress(z); N = n * n; zz = np.frombuffer(raw, 'u1', N).astype(np.int64) | (np.frombuffer(raw, 'u1', N, N).astype(np.int64) << 8)
        d = np.where(zz & 1, -((zz + 1) >> 1), zz >> 1).reshape(n, n); d[:, 0] = np.cumsum(d[:, 0]); u = np.cumsum(d, 1) % 65536; h = u / 50. - 100; once = h.copy()
        X, Z = np.meshgrid(ox + np.arange(n) * R, oz + np.arange(n) * R); M = np.frombuffer(raw, 'u1', 4 * N, 2 * N).reshape(4, n, n).copy()
        for px, pz, r, a in ADA:
            q = np.hypot(X - px, Z - pz) + 7 * (fbm(X, Z, 16, 407) - .5); h = np.where(q < r * 1.5, np.maximum(h, SU + a - (a + 1.6) * ss(r * .7, r * 1.3, q)), h)
        kuru = (h - once > .3) & (h > SU + .35); M[2][kuru] = 0; M[3][kuru] = np.maximum(M[3][kuru], 7)   # ada kuru: camur kalkar, seyrek ot
        u2 = np.where(np.abs(h - once) > .01, np.clip(np.round((h + 100) * 50), 0, 65535).astype(np.int64), u); d = u2.copy(); d[:, 1:] = u2[:, 1:] - u2[:, :-1]; d[1:, 0] = u2[1:, 0] - u2[:-1, 0]; d = (d + 32768) % 65536 - 32768
        zz = np.where(d >= 0, d * 2, -d * 2 - 1).astype(np.uint16).ravel(); print(j['k'], 'yukselen nokta', int((h - once > .01).sum()), 'en cok', round(float((h - once).max()), 2))
        z = zlib.compress((zz & 255).astype('u1').tobytes() + (zz >> 8).astype('u1').tobytes() + M.tobytes() + raw[6 * N:], 7)
    j['o'] = sum(map(len, yeni[f])); j['l'] = len(z); yeni[f].append(z)
# Limandan denize inen nehir: halic 4.7 m, deniz kolu 0.05 m'de idi; 29630'da dimdik basamak vardi. 80 m'lik akintiyla iner, ust uste binen ilk parca kalkar
for j in P['kare']:
    for i, s in enumerate(j['dere']):
        a = np.array(s, float)
        if np.hypot(a[0, 0] - 29659.6, a[0, 1] - 6705.4) < 1 and a[0, 2] < 1:
            a = a[4:]; t = np.r_[0, np.cumsum(np.hypot(*np.diff(a[:, :2], axis=0).T))]; a[:, 2] = np.maximum(a[:, 2], SU + (a[:, 2] - SU) * np.clip(t / 80., 0, 1)); j['dere'][i] = [[round(float(v), 2) for v in q] for q in a]; print('nehir inisi', a[:12, 2].round(2))
if '--yaz' in sys.argv:
    for f in D:
        b = b''.join(yeni[f])
        if b != D[f]: open(OUT + f'kare_{f:02d}.bin', 'wb').write(b); print('yazildi', f)
    json.dump(P, open(OUT + 'parsel.json', 'w'), separators=(',', ':'), default=float)
