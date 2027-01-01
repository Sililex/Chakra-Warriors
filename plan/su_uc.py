"""Duz cizgiyle kesilen dere / nehir uclari (2026-12-31, oyuncu Teppei: "Missing Water at Kirigakure"): su seridi yataktan once bitiyor, ucunda kuru cukur kaliyordu.
Uc, yatagin kendi kiyi cizgisini izleyerek cukurun sonuna kadar uzatilir (her 4 m'de iki yana bakilir, kiyi suyun ustune cikinca biter). Ust uste kosulabilir.
parsel.py / parsel_el_yaz.py sonrasi, parsel_su.py'den once.   python plan/su_uc.py [--yaz]"""
import json, sys, zlib, functools, numpy as np
from collections import defaultdict
D = 'D:/Naruto 3D Game/godot/data/world/parsel/'; P = json.load(open(D + 'parsel.json', encoding='utf8')); N, R, B, X0, Z0 = P['n'], P['res'], P['boyut'], P['x0'], P['z0']; KAR = {tuple(j['k']): j for j in P['kare']}; ENCOK = 72


@functools.lru_cache(12)
def yuk(a, c):
    j = KAR.get((a, c))
    if j is None: return None
    with open(D + f"kare_{j['f']:02d}.bin", 'rb') as f: f.seek(j['o']); b = zlib.decompress(f.read(j['l']))
    a = np.frombuffer(b, 'u1', 2 * N * N).astype(int); v = a[:N * N] | (a[N * N:] << 8); z = ((v >> 1) ^ -(v & 1)).reshape(N, N).copy(); z[:, 0] = np.cumsum(z[:, 0]); return np.cumsum(z, 1) * .02 - 100


def zem(x, z):
    a, c = int((x - X0) // B), int((z - Z0) // B); h = yuk(a, c)
    if h is None: return 1e9
    u, v = (x - X0 - a * B) / R, (z - Z0 - c * B) / R; i, k = min(int(v), N - 2), min(int(u), N - 2); p, q = v - i, u - k
    return float((h[i, k] * (1 - q) + h[i, k + 1] * q) * (1 - p) + (h[i + 1, k] * (1 - q) + h[i + 1, k + 1] * q) * p)


S = [(j, s) for j in P['kare'] for s in j['dere']]; I, G = defaultdict(list), defaultdict(list)
for n, (j, s) in enumerate(S):
    for p in s: I[int(p[0] // 200), int(p[1] // 200)].append((n, p))
for j in P['kare']:
    for g in j['gol']: G[int(g[0] // 1000), int(g[1] // 1000)].append(g)


def suda(n, x, z, y):
    Y = (-1, 0, 1)
    return any(k != n and abs(p[2] - y) < 1.2 and (p[0] - x) ** 2 + (p[1] - z) ** 2 < p[3] ** 2 for q in Y for w in Y for k, p in I[int(x // 200) + q, int(z // 200) + w]) or any(((g[0] - x) / g[3]) ** 2 + ((g[1] - z) / g[4]) ** 2 < .8 for q in Y for w in Y for g in G[int(x // 1000) + q, int(z // 1000) + w])


say = uzun = 0
for n in sorted(range(len(S)), key=lambda n: S[n][0]['k']):
    j, s = S[n]
    if len(s) < 3: continue
    for bas in (True, False):
        b, a = (s[0], s[2]) if bas else (s[-1], s[-3]); y = b[2]; d = np.array([b[0] - a[0], b[1] - a[1]], float); L = np.hypot(*d)
        if L < 1 or (y < .3 and zem(b[0], b[1]) < 0): continue        # deniz duzlemi zaten kaplar
        d /= L; nn = np.array([-d[1], d[0]]); c = np.array(b[:2], float); g0 = float(b[3]); E = []; bitti = False
        for m in range(4, ENCOK + 1, 4):
            q = c + d * 4
            if suda(n, *q, y): bitti = True; break
            U = [u for u in np.arange(-g0 - 14, g0 + 14.1, 2.) if zem(*(q + nn * u)) < y - .1]
            if not U: bitti = True; break
            o = min(U, key=abs); lo = hi = o   # eksene en yakin sulu parca
            while lo - 2 in U: lo -= 2
            while hi + 2 in U: hi += 2
            if zem(*(q + nn * o)) < y - 4 or lo - 2 < -g0 - 14 or hi + 2 > g0 + 14: E = []; break      # kiyisiz / yokus asagi: duz su havada kalirdi, dokunma
            g = (hi - lo) / 2 + 1; c = q + nn * float(np.clip((lo + hi) / 2, -3, 3)); g0 = min(g, g0 + 3); E.append([round(float(c[0]), 1), round(float(c[1]), 1), y, round(float(g0), 1)])
            if g0 < 2.5: bitti = True; break
        if len(E) < 2: continue
        if not bitti: uzun += 1; print('UZUN', j['k'], j['ulke'], 'bas' if bas else 'son', b); continue
        s[:] = E[::-1] + s if bas else s + E; say += 1
        if j['ulke'] == 'water' or len(E) > 5: print(j['k'], j['ulke'], 'bas' if bas else 'son', b, '+%d m, uc genislik %.1f' % (len(E) * 4, E[-1][3]))
print('uzatilan uc', say, '| sonu bulunamayan', uzun)
if '--yaz' in sys.argv: json.dump(P, open(D + 'parsel.json', 'w'), separators=(',', ':')); print('yazildi')
