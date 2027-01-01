"""Hokage kayasinin arkasindaki duzlukte bitki / kaya GERCEK zemine oturur (2026-12-30, Discord flyingtrees.png: agaclar 10-15 m havada).
Kok: parsel.py kon_yer Konoha yamasinin kuzey seridini (z < -940) koyun zemini saymiyordu, esya arkadaki eski dagin kotuna dikiliyordu;
kon_yer duzeltildi, bu betik eldeki kareleri ayni kurala gore yerinde duzeltir (harita bastan uretilmez, ust uste kosulabilir).
Once godot/tests/dbg_zemin_dok.gd (oyundaki gercek zemin), sonra: python plan/konoha_agac.py   (KURU=1: yalniz sayar)"""
import json, os, zlib, numpy as np, scipy.ndimage as nd
KOK = 'D:/Naruto 3D Game/'; OUT = KOK + 'godot/data/world/parsel/'
P = json.load(open(OUT + 'parsel.json', encoding='utf8')); X0, Z0, B, RES, N = P['x0'], P['z0'], P['boyut'], P['res'], P['n']
z = np.fromfile(KOK + '_tmp/sehir/konoha_zemin.bin', '<f4'); K0 = z[:5].astype(float); ZH = z[5:].reshape(int(K0[4]), int(K0[3]))
zem = lambda A, x, zz: nd.map_coordinates(A, [(zz - K0[1]) / K0[2], (x - K0[0]) / K0[2]], order=1, mode='nearest')
dip = lambda x, zz: np.min([zem(ZH, x + a, zz + c) for a, c in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))], 0)   # dik yerde govdenin alt kenari: kok havada kalmaz
pl = lambda a: (a & 255).astype('u1').tobytes() + (a >> 8).astype('u1').tobytes()
yama = lambda x, zz: (abs(x + 500) < 1440) & (zz > -1160) & (zz < 1700)   # koy yamasi (oyunda 722 x 4 m)
top = 0; Y = {}
D = {f: open(OUT + f'kare_{f:02d}.bin', 'rb').read() for f in {k['f'] for k in P['kare']}}
for j in P['kare']:
    f = j['f']; ham = D[f][j['o']:j['o'] + j['l']]; ox, oz = X0 + j['k'][0] * B, Z0 + j['k'][1] * B; Y.setdefault(f, [[], 0, 0])
    if ox < 940 and ox + B > -1940 and oz < 1700 and oz + B > -1160:
        b = zlib.decompress(ham); n = N * N; zz = (np.frombuffer(b, 'u1', n, 0).astype(np.int64) | (np.frombuffer(b, 'u1', n, n).astype(np.int64) << 8)).reshape(N, N)
        d = np.where(zz & 1, -(zz + 1) // 2, zz // 2); d[:, 0] = np.cumsum(d[:, 0]) % 65536; H = (np.cumsum(d, 1) % 65536) / 50. - 100
        hc = lambda x, q: nd.map_coordinates(H, [(q - oz) / RES, (x - ox) / RES], order=1, mode='nearest')
        a = 6 * n; m = (len(b) - a) // 13; assert a + 13 * m == len(b) and m == j['buyuk'] + j['kucuk'], j['k']
        u = lambda i: np.frombuffer(b, 'u1', m, a + 2 * i * m).astype(np.int64) | (np.frombuffer(b, 'u1', m, a + (2 * i + 1) * m).astype(np.int64) << 8)
        x, q, y = u(1) / 43. + ox - 200, u(2) / 43. + oz - 200, u(3) / 50. - 100
        def yeni(x, y, q):
            g, h = zem(ZH, x, q), hc(x, q); s = yama(x, q) & (abs(y - g) > .8) & (abs(y - h) < 4.5) & (abs(y - g) > abs(y - h) + .5); return np.where(s, dip(x, q) + np.minimum(y - h, 0), y), s
        yy, s = yeni(x, y, q); top += int(s.sum())
        if s.any():
            print(j['k'], 'esya', m, 'duzelen', int(s.sum()), 'en cok %.1f m' % abs(yy - y).max()); Y[f][2] = 1
            b = b[:a + 6 * m] + pl(np.clip(np.round((yy + 100) * 50), 0, 65535).astype(np.uint16)) + b[a + 8 * m:]; ham = zlib.compress(b, 7); j['l'] = len(ham); assert len(b) == j['n']
        if j.get('isik'):
            I = np.array(j['isik'], float); iy, si = yeni(I[:, 0], I[:, 1], I[:, 2]); I[:, 1] = np.round(iy, 1); j['isik'] = I.tolist()
    j['o'] = Y[f][1]; Y[f][0].append(ham); Y[f][1] += len(ham)
print('toplam', top)
if 'KURU' not in os.environ:
    for f, (L, _, deg) in Y.items():
        if deg or b''.join(L) != D[f]: open(OUT + f'kare_{f:02d}.bin', 'wb').write(b''.join(L)); print('yazildi', f)
    json.dump(P, open(OUT + 'parsel.json', 'w'), separators=(',', ':'))
