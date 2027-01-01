"""Yolu kesen ama koprusu olmayan dere gecislerine kopru (2026-12-31, oyuncu: "Missing Bridge in the Land of Fire"): parsel.py ikinci koprüyü 60 m kurali yuzunden atliyordu.
Yalniz boyali yolun iki yakada da surdugu, ortasinda suyun oldugu yerler. Model: en yakin koprununku. Sonunda kopru_uc.py (kot, rampa, liste).   python plan/kopru_ek.py [--yaz]"""
import json, math, sys, zlib, subprocess, collections, numpy as np
sys.argv, ARG = sys.argv[:1], sys.argv[1:]; K = 'D:/Naruto 3D Game/'; sys.path.insert(0, K + 'plan'); import su_uc as S
P, N, B, X0, Z0, D = S.P, S.N, S.B, S.X0, S.Z0, S.D; AD = P['ad']; R = json.load(open(K + 'godot/data/world/roads.json', encoding='utf8')); KP = json.load(open(K + 'godot/data/world/kopru_dunya.json')); HAM = {}
def ham(k):
    if k not in HAM:
        j = S.KAR.get(k); HAM[k] = None
        if j: f = open(D + f"kare_{j['f']:02d}.bin", 'rb'); f.seek(j['o']); HAM[k] = zlib.decompress(f.read(j['l'])); f.close()
    return HAM[k]
kk = lambda x, z: (int((x - X0) // B), int((z - Z0) // B))
def yol(x, z):
    k = kk(x, z); b = ham(k)
    if b is None: return 0
    M = np.frombuffer(b, 'u1', N * N, 3 * N * N).reshape(N, N); u, v = int(round((x - X0 - k[0] * B) / S.R)), int(round((z - Z0 - k[1] * B) / S.R)); return int(M[max(v - 1, 0):v + 2, max(u - 1, 0):u + 2].max())
seg = collections.defaultdict(list)
for j in P['kare']:
    for s in j['dere']:
        for a, b in zip(s, s[1:]): seg[int(a[0] // 100), int(a[1] // 100)].append((a, b))
E_ = []
for r in R:
    T = [(x, -y) for x, y in r['pts']]
    for p, q in zip(T, T[1:]):
        L = math.dist(p, q)
        if L < 1e-6: continue
        t = ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
        for m in np.arange(0, L, 4.):
            x, z = p[0] + t[0] * m, p[1] + t[1] * m
            for u in (-1, 0, 1):
                for w in (-1, 0, 1):
                    for a, b in seg.get((int(x // 100) + u, int(z // 100) + w), ()):
                        d = (b[0] - a[0], b[1] - a[1]); n = t[0] * d[1] - t[1] * d[0]
                        if abs(n) < 1e-6: continue
                        k = ((a[0] - x) * d[1] - (a[1] - z) * d[0]) / n; v = ((a[0] - x) * t[1] - (a[1] - z) * t[0]) / n
                        if 0 <= k < 4 and 0 <= v <= 1: E_.append((x + t[0] * k, z + t[1] * k, t, a[2]))
yeni = []
for x, z, t, y in E_:
    if abs(x + 500) < 700 and 900 < z < 2160 or any(math.hypot(x - q[0], z - q[1]) < 25 for q in yeni) or min(math.hypot((k[0] + k[2]) / 2 - x, (k[1] + k[3]) / 2 - z) for k in KP) < 25: continue
    kuru = []
    for s in (-1, 1): kuru.append(next((g for g in range(0, 60, 2) if S.zem(x + t[0] * g * s, z + t[1] * g * s) > y + .4), 99))
    if S.zem(x, z) > y - .3 or max(kuru) > 40 or min(yol(x + t[0] * (kuru[i] + 5) * s, z + t[1] * (kuru[i] + 5) * s) for i, s in enumerate((-1, 1))) < 6: continue
    o = (kuru[1] - kuru[0]) / 2; yeni.append((x + t[0] * o, z + t[1] * o, t, y, sum(kuru)))
L = []
for k in S.KAR:   # var olan yol koprusu ornekleri: model + yon farki
    b = ham(k); j = S.KAR[k]; n = j['buyuk'] + j['kucuk']; e = np.frombuffer(b, 'u1', 13 * n, 6 * N * N); c = lambda i: e[2 * i * n:(2 * i + 1) * n].astype(int) | (e[(2 * i + 1) * n:(2 * i + 2) * n].astype(int) << 8); no = c(0)
    for i in np.flatnonzero(np.isin(no, [q for q, a in enumerate(AD) if a.endswith('_kopru') or a in ('konoha_bridge_stone_arch', 'konoha_bridge_wood')])):
        x, z = c(1)[i] / 43 + X0 + k[0] * B - 200, c(2)[i] / 43 + Z0 + k[1] * B - 200; m = min(KP, key=lambda q: math.hypot((q[0] + q[2]) / 2 - x, (q[1] + q[3]) / 2 - z))
        if math.hypot((m[0] + m[2]) / 2 - x, (m[1] + m[3]) / 2 - z) < 4: L.append((x, z, int(no[i]), (c(4)[i] / 1e4 - math.atan2(m[2] - m[0], m[3] - m[1])) % math.pi, math.dist(m[:2], m[2:4]) / (c(5)[i] / 2000)))
pl = lambda a: (a & 255).astype('u1').tobytes() + (a >> 8).astype('u1').tobytes()
for x, z, t, y, su in yeni:
    o = min(L, key=lambda q: math.hypot(q[0] - x, q[1] - z)); sc = max(1., (su + 12) / o[4]); yaw = (math.atan2(t[0], t[1]) + o[3]) % (2 * math.pi); print([round(x), round(z)], 'su genisligi', su, AD[o[2]], 'olcek %.2f' % sc, 'ornek %d m' % math.hypot(o[0] - x, o[1] - z))
    k = kk(x, z); j = S.KAR[k]; b = HAM[k]; n = j['buyuk'] + j['kucuk']; a = 6 * N * N; W = [np.frombuffer(b, 'u1', n, a + 2 * i * n).astype(int) | (np.frombuffer(b, 'u1', n, a + (2 * i + 1) * n).astype(int) << 8) for i in range(6)]; son = np.frombuffer(b, 'u1', n, a + 12 * n)
    V = (o[2], round((x - X0 - k[0] * B + 200) * 43), round((z - Z0 - k[1] * B + 200) * 43), round((y + 1.2 + 100) * 50), round(yaw * 1e4), round(sc * 2000)); W = [np.insert(w, j['buyuk'], v) for w, v in zip(W, V)]; son = np.insert(son, j['buyuk'], 0); j['buyuk'] += 1; HAM[k] = b[:a] + b''.join(pl(w) for w in W) + son.tobytes(); j['_yeni'] = 1
print('kopru eklenecek', len(yeni))
if '--yaz' in ARG and yeni:
    Y, F = {}, {}
    for j in sorted(P['kare'], key=lambda j: (j['f'], j['o'])):
        f = j['f']; F.setdefault(f, open(D + f'kare_{f:02d}.bin', 'rb').read()); q = Y.setdefault(f, [[], 0])
        if j.pop('_yeni', 0): b = HAM[tuple(j['k'])]; z = zlib.compress(b, 7); j['n'] = len(b)
        else: z = F[f][j['o']:j['o'] + j['l']]
        j['o'], j['l'] = q[1], len(z); q[0].append(z); q[1] += len(z)
    for f in Y: open(D + f'kare_{f:02d}.bin', 'wb').write(b''.join(Y[f][0]))
    json.dump(P, open(D + 'parsel.json', 'w'), separators=(',', ':')); print('yazildi'); subprocess.run([sys.executable, '-X', 'utf8', K + 'plan/kopru_uc.py'], check=True)
