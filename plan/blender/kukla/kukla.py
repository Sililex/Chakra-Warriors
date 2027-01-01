"""Shirogane kuklaları (klan 275-285 ve oyundaki bütün savaş kuklaları). Oyun ekseninde modellenir: +Y yukarı, yüz -Z, sağ +X.
Her eklem kendi parçası: pim, eklem yuvası, iki kat ahşap kabuk. Köşe rengi sRGB; alfa = malzeme (1 ahşap, .8 metal, .6 kumaş, .4 göz, .2 saç).
Çalıştır: blender -b --python plan/blender/kukla/kukla.py  ->  godot/assets/fx_bl/kukla/{savas,sandik,parca}.glb"""
import bpy, os, math, random
import numpy as np
KOK = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..'))
CIK = KOK + '/godot/assets/fx_bl/kukla'
H = lambda s: tuple(int(s[i:i+2], 16) / 255 for i in (0, 2, 4))
KOYU, ORTA, ACIK, IC = H('493332'), H('97674C'), H('C79A6B'), H('2A1C1F')
METAL, METAL_A = H('5E6470'), H('B9C6CF')
KUMAS, KUMAS_A, KUMAS_K = H('4B4553'), H('77707E'), H('322D3B')
GOZ = H('9DE4EC'); SAC = H('2E2028'); BOYNUZ = H('7C3230'); DIS = H('E6D8BE')
AH, ME, KU, GO, SA = 1.0, .8, .6, .4, .2


class P:
    """bir parça: köşe, yüz, köşe başına renk"""
    def __init__(s): s.v, s.f, s.c = [], [], []
    def ek(s, V, F, C):
        n = len(s.v); s.v += [tuple(map(float, v)) for v in V]; s.f += [tuple(i + n for i in f) for f in F]; s.c += [tuple(c) for c in C]
    def tasi(s, q, M=None, t=(0, 0, 0)):
        V = np.array(q.v)
        if M is not None: V = V @ np.asarray(M).T
        F = q.f if M is None or np.linalg.det(np.asarray(M)) > 0 else [tuple(reversed(f)) for f in q.f]
        s.ek(V + np.array(t), F, q.c); return s


def rot(eks, d):
    a = math.radians(d); c, s = math.cos(a), math.sin(a)
    return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[eks])


def ton(r, k): return tuple(min(1, max(0, x * k)) for x in r)
def kar(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))


def kabuk(p, prof, a0, a1, n, kal, renk, m=AH, ex=1., ez=1., kenar=None, ic=IC, golge=.72):
    """dönel ahşap kabuk dilimi: prof [(r, y)...] yukarıdan aşağı ya da tersi, a0..a1 derece (0 ön -Z, 90 sağ +X); kalınlıklı, kenarı açık renk pah"""
    prof = list(prof); M = len(prof); tam = abs(a1 - a0) >= 359.9
    A = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    pah = kal * .55; kenar = kenar or kar(renk, ACIK, .75)
    # dış yüz satırları: uçlarda pah
    R = []
    for j, (r, y) in enumerate(prof):
        uc = j in (0, M - 1)
        yy = y; 
        if uc: R.append((r - pah, y, kenar, 1.)); 
        if j == 0: R.append((r, y + (prof[1][1] - y) * min(.4, pah / max(1e-5, abs(prof[1][1] - y))), kenar, 1.))
        elif j == M - 1: R.insert(-1, (r, y + (prof[-2][1] - y) * min(.4, pah / max(1e-5, abs(prof[-2][1] - y))), kenar, 1.))
        else:
            u = j / (M - 1); R.append((r, y, renk, golge + (1 - golge) * math.sin(math.pi * u) ** .6))
    V, C, F = [], [], []; W = len(R)
    for i, a in enumerate(A):
        for r, y, rk, k in R:
            yan = (i == 0 or i == n) and not tam
            rr = r - (pah * .6 if yan else 0)
            V.append((math.sin(a) * rr * ex, y, -math.cos(a) * rr * ez)); C.append((*ton(kenar if yan else rk, k), m))
    nd = len(V)
    for i, a in enumerate(A):
        for r, y, rk, k in R:
            V.append((math.sin(a) * (r - kal) * ex, y, -math.cos(a) * (r - kal) * ez)); C.append((*ic, m))
    yon = prof[0][1] > prof[-1][1]
    def q(a, b, c, d): F.append((a, b, c, d) if yon else (d, c, b, a))
    for i in range(n):
        for j in range(W - 1):
            o = i * W + j; q(o, o + 1, o + W + 1, o + W); o += nd; q(o, o + W, o + W + 1, o + 1)
        for j, t in ((0, 0), (W - 1, 1)):
            o = i * W + j
            if t == 0: q(o, o + W, o + W + nd, o + nd)
            else: q(o, o + nd, o + W + nd, o + W)
    if not tam:
        for i, t in ((0, 0), (n, 1)):
            for j in range(W - 1):
                o = i * W + j
                if t == 0: q(o, o + nd, o + nd + 1, o + 1)
                else: q(o, o + 1, o + nd + 1, o + nd)
    p.ek(V, F, C)


def dolu(p, prof, n, renk, m=AH, ex=1., ez=1., ust=None):
    """dolu dönel cisim (çekirdek, topuz, başlık); prof yukarıdan aşağı [(r,y[,renk])]"""
    V, C, F = [], [], []
    for pr in prof:
        r, y = pr[:2]; rk = pr[2] if len(pr) > 2 else renk
        for i in range(n):
            a = 2 * math.pi * i / n; V.append((math.sin(a) * r * ex, y, -math.cos(a) * r * ez)); C.append((*rk, m))
    for j in range(len(prof) - 1):
        for i in range(n):
            a, b = j * n + i, j * n + (i + 1) % n; F.append((a, a + n, b + n, b))
    F.append(tuple(reversed([i for i in range(n)][::-1]))[::-1]); L = (len(prof) - 1) * n; F.append(tuple(L + i for i in range(n))[::-1])
    p.ek(V, F, C)


def top(p, c, r, renk, m=AH, n=12, ex=1, ey=1, ez=1, kap=None):
    pr = [(r * max(.02, math.sin(math.pi * k / 8)), r * math.cos(math.pi * k / 8) * ey, ton(renk, .7 + .3 * (1 - k / 8))) for k in range(9)]
    q = P(); dolu(q, pr, n, renk, m, ex, ez); p.tasi(q, t=c)


def mil(p, c, r, L, eks='x', renk=METAL, bas=METAL_A):
    """eklem pimi: metal mil + iki geniş başlık"""
    q = P(); b = L / 2
    dolu(q, [(r * .7, b + r * .5, bas), (r * 1.35, b + r * .25, bas), (r * 1.35, b - r * .2, renk), (r, b - r * .3, renk), (r, -b + r * .3, renk), (r * 1.35, -b + r * .2, renk), (r * 1.35, -b - r * .25, bas), (r * .7, -b - r * .5, bas)], 10, renk, ME)
    p.tasi(q, rot('z', 90) if eks == 'x' else (rot('x', 90) if eks == 'z' else None), c)


def kutu(p, c, b, renk, m=AH, pah=.18, M=None, ust=None, daral=1.):
    """pahlı blok; b = tam boy; daral: alt yüzün oranı"""
    x, y, z = [q / 2 for q in b]; k = min(b) * pah; V, C = [], []
    halka = []
    for yy, kk, dr, rk in ((y, k, 1, ACIK if m == AH else renk), (y - k, 0, 1, renk), (-y + k, 0, daral, ton(renk, .8)), (-y, k, daral, ton(renk, .62))):
        X, Z = x * dr - kk, z * dr - kk
        for a, b_ in ((-X, -Z + k), (-X + k, -Z), (X - k, -Z), (X, -Z + k), (X, Z - k), (X - k, Z), (-X + k, Z), (-X, Z - k)):
            V.append((a, yy, b_)); C.append((*(kar(renk, rk, .55) if rk == ACIK else rk), m))
    F = [tuple(range(8))[::-1], tuple(range(24, 32))]
    for j in range(3):
        for i in range(8): a, d = j * 8 + i, j * 8 + (i + 1) % 8; F.append((a, d, d + 8, a + 8))
    q = P(); q.ek(V, F, C); p.tasi(q, M, c)


def tup(p, yol, yar, renk, m, n=7, uc=None):
    """eğri boyunca incelen tüp (boynuz, saç tutamı, halat)"""
    Y = np.array(yol, float); T = np.gradient(Y, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    u = np.cross(T[0], (0, 1, 0)); u = u if np.linalg.norm(u) > .1 else np.cross(T[0], (1, 0, 0)); u /= np.linalg.norm(u); V, C, F = [], [], []
    for i in range(len(Y)):
        u = u - T[i] * (u @ T[i]); u /= np.linalg.norm(u); w = np.cross(T[i], u); t = i / (len(Y) - 1)
        for k in range(n):
            a = 2 * math.pi * k / n; V.append(Y[i] + yar[i] * (u * math.cos(a) + w * math.sin(a))); C.append((*kar(renk, uc or renk, t), m))
    for i in range(len(Y) - 1):
        for k in range(n): a, b = i * n + k, i * n + (k + 1) % n; F.append((a, b, b + n, a + n))
    F.append(tuple(range(n))[::-1]); F.append(tuple((len(Y) - 1) * n + k for k in range(n))); p.ek(V, F, C)


def uzuv(L, r, uc=.82, ust_top=True):
    """kol / bacak parçası: köken eklemde, aşağı uzar. Koyu çekirdek + ön-arka iki yarım kabuk + üstünde ikinci kat kısa kabuk; başta top + pim, sonda yuva"""
    p = P(); dolu(p, [(r * .5, -r * .6), (r * .62, -L * .3), (r * .55, -L + r * .5)], 8, IC)
    f = lambda u: r * (1 + .16 * math.sin(math.pi * min(1, u * 1.25))) * (1 + (uc - 1) * u)
    y0, y1 = -r * .95, -L + r * .95
    pr = [(f(u) * .94, y0 + (y1 - y0) * u) for u in np.linspace(0, 1, 6)]
    for a in (0, 180): kabuk(p, pr, a - 82, a + 82, 7, r * .2, ORTA)
    ya, yb = y0 + (y1 - y0) * .16, y0 + (y1 - y0) * .66      # ikinci kat
    pr = [(f(u) * 1.14, y0 + (y1 - y0) * u) for u in np.linspace(.16, .66, 4)]
    for a in (0, 180): kabuk(p, pr, a - 58, a + 58, 6, r * .2, kar(KOYU, ORTA, .3))
    kabuk(p, [(f(.8) * 1.06, y0 + (y1 - y0) * .78), (f(.85) * 1.1, y0 + (y1 - y0) * .84), (f(.9) * 1.06, y0 + (y1 - y0) * .9)], 0, 360, 14, r * .16, METAL, ME, kenar=METAL_A)
    if ust_top: top(p, (0, 0, 0), r * .92, kar(KOYU, ORTA, .45)); mil(p, (0, 0, 0), r * .3, r * 2.25)
    kabuk(p, [(r * .72, -L + r * 1.15), (r * 1.02, -L + r * .75), (r * 1.06, -L + r * .2)], 0, 360, 14, r * .18, KOYU)      # eklem yuvası
    return p


def el(s=1., ayna=1):
    p = P(); top(p, (0, 0, 0), .036 * s, kar(KOYU, ORTA, .45)); mil(p, (0, 0, 0), .011 * s, .085 * s)
    kutu(p, (0, -.075 * s, 0), (.085 * s, .09 * s, .05 * s), ORTA, daral=1.08)
    kutu(p, (0, -.07 * s, .03 * s), (.066 * s, .07 * s, .02 * s), KOYU)
    for k in range(4):
        x = (k - 1.5) * .0225 * s; boy = [.034, .04, .038, .03][k] * s
        kutu(p, (x, -.122 * s - boy * .5, -.004 * s), (.019 * s, boy, .024 * s), ORTA, M=rot('x', 14))
        mil(p, (x, -.122 * s - boy - .003 * s, -.009 * s), .006 * s, .015 * s)
        kutu(p, (x, -.128 * s - boy * 1.5, -.020 * s), (.017 * s, boy * .9, .021 * s), kar(ORTA, ACIK, .3), M=rot('x', 38), daral=.7)
    kutu(p, (-ayna * .052 * s, -.095 * s, -.014 * s), (.02 * s, .055 * s, .024 * s), ORTA, M=rot('z', -ayna * 32) @ rot('x', 20), daral=.75)
    return p


def bicak(L, w, ucu=.35):
    """tek ağızlı kıvrık bıçak: köken pimde, aşağı uzar; ağız -Z"""
    n = 12; V, C = [], []; F = []
    for i in range(n + 1):
        u = i / n; g = w * (1 - max(0, (u - (1 - ucu)) / ucu) ** 1.6) * (.75 + .25 * min(1, u * 5)) + .001; e = -.10 * L * u * u
        for x, z, rk in ((0, e - g, METAL_A), (.010, e - g * .45, kar(METAL, METAL_A, .5)), (.012, e + g * .3, METAL), (0, e + g * .42, ton(METAL, .7)), (-.012, e + g * .3, METAL), (-.010, e - g * .45, kar(METAL, METAL_A, .5))):
            V.append((x * (1 - u * .7), -L * u, z)); C.append((*rk, ME))
    for i in range(n):
        for k in range(6): a, b = i * 6 + k, i * 6 + (k + 1) % 6; F.append((a, b, b + 6, a + 6))
    F.append(tuple(range(6))[::-1]); F.append(tuple(n * 6 + k for k in range(6)))
    p = P(); p.ek(V, F, C); mil(p, (0, 0, 0), w * .32, .06); return p


def pelerin(seed=3):
    """yırtık omuz pelerini: sırtı ve omuz üstünü örter, önü açık (ahşap ve eklemler görünür)"""
    rnd = random.Random(seed); n, m = 40, 9; V, C, F = [], [], []
    for kat in (0, 1):
        for i in range(n + 1):
            a = math.radians(42 + 276 * i / n); boy = .50 + .30 * (.5 - .5 * math.cos(a)) + .10 * math.sin(i * 2.4) + .07 * math.sin(i * 5.1 + 1)
            for j in range(m + 1):
                u = j / m; g = .175 + .20 * min(1, u * 3) ** .7 + .13 * u; kv = .035 * u * math.sin(a * 9 + 1.1 * math.sin(a * 3)) + .012 * math.sin(a * 21) * u
                omz = .10 * abs(math.sin(a)) ** 2 * min(1, u * 3.2) * (1 - .35 * u); r = g + kv + omz - kat * .012
                V.append((math.sin(a) * r * 1.02, .60 - .035 * min(1, u * 4) - boy * max(0, u - .16) * 1.19, -math.cos(a) * r * .74 + .03 + .05 * u))
                isk = .5 + .5 * math.sin(a * 9 + 1.1 * math.sin(a * 3)); rk = kar(KUMAS_K, KUMAS, .25 + .75 * isk); rk = kar(rk, KUMAS_A, .55 if (j == m or i in (0, n)) else .25 * isk * (1 - u))
                C.append((*(ton(KUMAS_K, .8) if kat else rk), KU))
    W = m + 1; N = (n + 1) * W
    for i in range(n):
        for j in range(m):
            o = i * W + j; F.append((o, o + 1, o + W + 1, o + W)); o += N; F.append((o, o + W, o + W + 1, o + 1))
        o = i * W + m; F.append((o, o + N, o + W + N, o + W))
    for i, t in ((0, 0), (n, 1)):
        for j in range(m): o = i * W + j; F.append((o, o + N, o + N + 1, o + 1) if t == 0 else (o, o + 1, o + N + 1, o + N))
    p = P(); p.ek(V, F, C)
    for q in range(15):      # yakada halat
        pass
    A = np.radians(np.linspace(38, 322, 30)); tup(p, [(math.sin(a) * .185, .605 + .012 * math.sin(a * 6), -math.cos(a) * .142 + .03) for a in A], [.024] * 30, H('8C7355'), KU, 7)
    return p


def govde():
    """göğüs kafesi: omurga direği, iki yanda kaburga tahtaları, önde iki plaka, omuz yuvaları (köken bel)"""
    p = P(); dolu(p, [(.05, .60), (.055, .3), (.05, .02)], 10, IC)
    f = lambda u: .105 + .085 * math.sin(math.pi * min(1, .18 + u * .62)); pr = [(f(u), .08 + .46 * u) for u in np.linspace(1, 0, 7)]
    for a0, a1 in ((3, 78), (-78, -3)): kabuk(p, pr, a0, a1, 7, .022, ORTA, ez=.80)
    kabuk(p, pr, 84, 276, 14, .022, kar(ORTA, KOYU, .35), ez=.80)
    for a0, a1 in ((14, 66), (-66, -14)):      # ikinci kat göğüs plakası
        kabuk(p, [(f(u) + .017, .08 + .46 * u) for u in np.linspace(.9, .42, 4)], a0, a1, 5, .018, kar(KOYU, ORTA, .35), ez=.80)
    for y in (.17, .235): kabuk(p, [(f((y - .08) / .46) + .010, y + .018), (f((y - .08) / .46) + .016, y), (f((y - .08) / .46) + .010, y - .018)], -86, 86, 14, .012, KOYU, ez=.80)
    kabuk(p, [(.098, .575), (.125, .56), (.13, .535)], 0, 360, 16, .03, KOYU, ez=.85)
    for sx in (-1, 1):
        q = P(); kabuk(q, [(.045, .055), (.075, .02), (.078, -.02)], 0, 360, 14, .016, KOYU); p.tasi(q, rot('z', 90 * sx), (sx * .205, .48, 0))
        q = P(); kabuk(q, [(.034, .045), (.056, .015), (.058, -.015)], 0, 360, 12, .013, KOYU); p.tasi(q, rot('z', 90 * sx), (sx * .185, .27, .035))
        mil(p, (sx * .055, .36, -.166), .009, .03, 'z'); mil(p, (sx * .06, .47, -.150), .009, .03, 'z')
    return p


def bel():
    p = P(); top(p, (0, .05, 0), .062, kar(KOYU, ORTA, .4)); mil(p, (0, .05, 0), .016, .15)
    kabuk(p, [(.10, .01), (.128, -.03), (.115, -.09), (.07, -.125)], 0, 360, 18, .025, ORTA, ez=.78)
    kabuk(p, [(.122, -.012), (.142, -.035), (.138, -.06)], 0, 360, 18, .018, KOYU, ez=.78); return p


def goz(p, c, r):
    q = P(); kabuk(q, [(r * .9, .012), (r * 1.4, .006), (r * 1.45, -.012)], 0, 360, 14, r * .45, KOYU); p.tasi(q, rot('x', -90), c)
    top(p, (c[0], c[1], c[2] + .010), r * .92, GOZ, GO, 12, 1, 1, .55)


def bas(tur):
    p = P(); kabuk(p, [(.03, .05), (.055, .02), (.06, -.01)], 0, 360, 12, .014, KOYU); top(p, (0, .005, 0), .042, kar(KOYU, ORTA, .4))
    if tur == 'A':      # yumurta kafa, ortadan dikişli yüz maskesi, üç göz, saz saç
        f = [(.02, .305), (.078, .285), (.122, .235), (.138, .18), (.134, .125), (.112, .085), (.085, .062)]
        kabuk(p, f, 100, 260, 14, .02, kar(ORTA, KOYU, .45), ez=1.02); m = [(r + .010, y) for r, y in f[1:]]
        kabuk(p, m, 2, 104, 9, .022, kar(ORTA, ACIK, .35), ez=1.02); kabuk(p, m, -104, -2, 9, .022, kar(ORTA, ACIK, .35), ez=1.02)
        goz(p, (-.052, .172, -.136), .026); goz(p, (.052, .172, -.136), .026); goz(p, (0, .240, -.125), .018)
        for sx in (-1, 1): kutu(p, (sx * .055, .213, -.132), (.066, .016, .026), KOYU, M=rot('z', sx * 16))
        rnd = random.Random(5)
        for k in range(26):
            a = math.radians(70 + 220 * ((k * .618) % 1)); e = .35 + .65 * ((k * .377) % 1); d = np.array([math.sin(a) * .8, e, -math.cos(a) * .75 + .1]); d /= np.linalg.norm(d); o = np.array([0, .20, 0]) + d * .10; B = .17 + .09 * ((k * .27) % 1)
            y = [o + d * B * t + np.array([0, -.16 * B * 6 * t * t * .35, .25 * B * t * t]) for t in np.linspace(0, 1, 6)]; tup(p, y, [.020, .024, .021, .016, .009, .001], SAC, SA, 5, H('5A4048'))
        kutu(p, (0, .062, -.055), (.10, .03, .11), IC)
        for t in range(5): kutu(p, ((t - 2) * .024, .070, -.118), (.019, .026, .014), DIS, pah=.25, daral=.75)
    else:      # uzun yüz, kıvrık iki boynuz, çekik göz
        f = [(.03, .275), (.09, .255), (.118, .21), (.115, .15), (.092, .085), (.066, .035)]
        kabuk(p, f, 98, 262, 14, .02, kar(ORTA, KOYU, .5), ez=1.1); m = [(r + .012, y) for r, y in f[1:]]
        kabuk(p, m, 2, 102, 9, .024, kar(ORTA, ACIK, .3), ez=1.18); kabuk(p, m, -102, -2, 9, .024, kar(ORTA, ACIK, .3), ez=1.18)
        for sx in (-1, 1):
            goz(p, (sx * .046, .168, -.138), .019); kutu(p, (sx * .05, .197, -.136), (.075, .020, .034), KOYU, M=rot('z', -sx * 24))
            tup(p, [(sx * .075, .235, -.02), (sx * .15, .295, -.03), (sx * .185, .375, -.015), (sx * .165, .46, .02), (sx * .115, .52, .05)], [.034, .032, .026, .017, .002], BOYNUZ, AH, 9, H('D9A27A'))
            q = P(); kabuk(q, [(.030, .02), (.042, .0), (.040, -.018)], 0, 360, 12, .012, METAL, ME); p.tasi(q, rot('z', -sx * 52), (sx * .082, .240, -.021))
        for k in range(12):
            a = -1.2 + 2.4 * k / 11; y = [(math.sin(a) * .10 * (1 + t * .5), .22 - .10 * t * t, .09 + .24 * t + .02 * math.cos(k * 3)) for t in np.linspace(0, 1, 5)]; tup(p, y, [.018, .022, .017, .010, .001], SAC, SA, 5, H('5A4048'))
        kutu(p, (0, .030, -.055), (.075, .026, .10), IC)
        for t in range(4): kutu(p, ((t - 1.5) * .022, .034, -.122), (.018, .026, .014), DIS, pah=.25, daral=.7)
    return p


def cene(tur):
    p = P(); g = .118 if tur == 'A' else .092; mil(p, (0, 0, 0), .012, g * 2 + .02)
    for sx in (-1, 1): kutu(p, (sx * g * .92, -.026, -.02), (.020, .07, .036), KOYU, M=rot('x', -28))
    kutu(p, (0, -.050, -.085), (g * 1.62, .046, .10), kar(ORTA, ACIK, .2), daral=.82); kutu(p, (0, -.064, -.130), (g * .9, .05, .024), KOYU, daral=.8)
    kutu(p, (0, -.028, -.080), (g * 1.25, .012, .085), IC)
    for t in range(5): kutu(p, ((t - 2) * g * .24, -.018, -.128), (g * .18, .026, .014), DIS, pah=.25, M=rot('x', 180), daral=.75)
    return p


def ayak():
    p = P(); top(p, (0, 0, 0), .036, kar(KOYU, ORTA, .4)); mil(p, (0, 0, 0), .011, .09); kutu(p, (0, -.055, -.035), (.075, .05, .17), ORTA, daral=1.1); kutu(p, (0, -.036, -.05), (.056, .03, .09), KOYU); return p


# ------------------------------------------------------------------ sandık kukla: kaburga kapaklı iri gövde
RR = lambda y: .50 + .22 * math.sin(math.pi * min(1, max(0, (y - .28) / 2.25))) ** .8
YUVA = [(118, .85), (-118, 1.15), (150, 1.5), (-150, .70), (92, 1.25), (-92, 1.62)]      # bıçak yuvaları (açı, yükseklik)


def sandik_govde():
    p = P(); ys = np.linspace(2.45, .32, 11)
    for k in range(9):      # sırt çıtaları: ikisi arasında koyu aralık
        a0 = 92 + 176 * k / 9; kabuk(p, [(RR(y), y) for y in ys], a0 + .7, a0 + 18.9, 3, .045, kar(ORTA, KOYU, .15 + .35 * (k % 2)))
    kabuk(p, [(RR(y) - .05, y) for y in ys], 88, 272, 22, .02, IC, kenar=IC)
    for y in (.52, 1.02, 1.78, 2.24): kabuk(p, [(RR(y) + .012, y + .035), (RR(y) + .03, y), (RR(y) + .012, y - .035)], 90, 270, 26, .04, METAL, ME, kenar=METAL_A)
    dolu(p, [(.10, 2.66, ORTA), (.30, 2.62, ORTA), (.50, 2.52, ACIK), (.535, 2.46, KOYU), (.50, 2.42, IC)], 28, ORTA); dolu(p, [(.50, .36, IC), (.545, .33, ACIK), (.52, .24, ORTA), (.36, .17, KOYU)], 28, ORTA)
    for sx in (-1, 1):      # yan direkler: menteşe
        kutu(p, (sx * (RR(1.4) - .01), 1.38, .01), (.075, 2.16, .10), KOYU)
        for y in (.55, 1.4, 2.2): mil(p, (sx * (RR(1.4) + .012), y, -.05), .022, .16, 'y')
        for sz in (-1, 1): tup(p, [(sx * .28, .26, sz * .26), (sx * .46, .20, sz * .42), (sx * .52, .05, sz * .47), (sx * .56, 0, sz * .52)], [.06, .055, .04, .03], KOYU, AH, 8, ORTA)
    for a, y in YUVA:      # metal çerçeveli bıçak yuvası
        r = RR(y) + .012; t = math.radians(a); M = rot('y', -a)
        for dy in (-1, 1): kutu(p, (math.sin(t) * r, y + dy * .075, -math.cos(t) * r), (.085, .022, .05), METAL_A, ME, M=M)
        for dx in (-1, 1): kutu(p, (math.sin(t) * r + math.cos(t) * dx * .032, y, -math.cos(t) * r + math.sin(t) * dx * .032), (.02, .15, .05), METAL, ME, M=M)
        kutu(p, (math.sin(t) * r, y, -math.cos(t) * r), (.045, .13, .03), IC, M=M)
    return p


def sandik_kapak(sx):
    """köken menteşede (sx*R, 0, 0); kapalıyken 0..90 derece ön çeyreği örten kıvrık kaburgalar"""
    p = P(); R0 = RR(1.4)
    a = lambda b: b if sx > 0 else -b
    for k in range(8):
        y = .46 + k * .262; h = .098; pr = [(RR(y + h) + .004, y + h), (RR(y) + .016, y), (RR(y - h) + .004, y - h)]
        A = sorted((a(3 + (k % 2) * 3), a(87))); kabuk(p, pr, A[0], A[1], 11, .05, kar(ORTA, ACIK, .12) if k % 2 else ORTA)
        A = sorted((a(24), a(64))); kabuk(p, [(r + .022, y + (yy - y) * .55) for r, yy in pr], A[0], A[1], 7, .03, kar(KOYU, ORTA, .3))
        t = math.radians(a(8 + (k % 2) * 3)); tup(p, [(math.sin(t) * (RR(y) - .02), y, -math.cos(t) * (RR(y) - .02)), (math.sin(t) * (RR(y) - .02) - sx * .05, y, -math.cos(t) * (RR(y) + .0) - .02)], [.024, .004], METAL_A, ME, 6)
    for b in (20, 72): 
        t = math.radians(a(b)); y = np.linspace(.40, 2.36, 9); tup(p, [(math.sin(t) * (RR(v) - .05), v, -math.cos(t) * (RR(v) - .05)) for v in y], [.030] * 9, KOYU, AH, 7)
    q = P(); return q.tasi(p, t=(-sx * R0, 0, 0))


# ------------------------------------------------------------------ iri kalkan kolu (Kikō Junbū) + örtü paneli, bomba
def kalkan_kol(sx):
    p = P(); r = .19; L = 1.75; f = lambda u: r * (1 + .22 * math.sin(math.pi * u))
    dolu(p, [(r * .55, 0), (r * .6, L)][::-1], 10, IC); pr = [(f(u), .16 + (L - .3) * u) for u in np.linspace(1, 0, 8)]
    for a in (0, 180): kabuk(p, pr, a - 84, a + 84, 9, .04, ORTA, ez=.8)
    kabuk(p, [(f(u) + .03, .16 + (L - .3) * u) for u in np.linspace(.82, .2, 5)], -62, 62, 8, .035, kar(KOYU, ORTA, .3), ez=.8)
    for y in (.32, 1.42): kabuk(p, [(f(.5) + .0, y + .05), (f(.5) + .03, y), (f(.5) + .0, y - .05)], 0, 360, 22, .04, METAL, ME, kenar=METAL_A, ez=.8)
    top(p, (0, .04, 0), .19, kar(KOYU, ORTA, .45)); mil(p, (0, .04, 0), .05, .46); kabuk(p, [(.17, L + .02), (.2, L - .06), (.2, L - .12)], 0, 360, 18, .035, KOYU)
    e = el(4.2, sx); return p.tasi(e, rot('x', 180) @ rot('y', 180), (0, L + .06, 0))


def panel():
    p = P(); n = 6
    for k in range(3): kutu(p, (0, (k - 1) * .30, 0), (.46, .275, .05), [ORTA, kar(ORTA, ACIK, .2), ORTA][k])
    for x in (-.15, .15): kutu(p, (x, 0, -.035), (.055, .86, .035), KOYU); [mil(p, (x, (k - 1) * .30, -.055), .014, .03, 'z') for k in range(3)]
    mil(p, (-.23, 0, 0), .024, .80, 'y'); return p


def bomba():
    p = P(); r = .15; pr = [(r * max(.05, math.sin(math.pi * k / 10)), r * math.cos(math.pi * k / 10), kar(H('23262F'), H('5B6472'), .5 + .5 * math.cos(math.pi * k / 10))) for k in range(11)]; dolu(p, pr, 16, METAL, ME)
    kabuk(p, [(r * 1.0, .022), (r * 1.07, 0), (r * 1.0, -.022)], 0, 360, 20, .02, KOYU, ME); kabuk(p, [(.035, r + .035), (.045, r + .01), (.045, r - .02)], 0, 360, 10, .015, METAL_A, ME)
    tup(p, [(0, r, 0), (.01, r + .06, 0), (.05, r + .09, 0), (.08, r + .075, 0)], [.012, .011, .010, .008], H('8C7355'), KU, 6); return p


# ------------------------------------------------------------------ çıkış
def nesne(ad, p, yer=(0, 0, 0), ana=None, aci=38):
    me = bpy.data.meshes.new(ad); me.from_pydata([(x, -z, y) for x, y, z in p.v], [], p.f); me.update()
    ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.array(p.c, np.float32).ravel()); me.color_attributes.active_color = ca
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.set_sharp_from_angle(angle=math.radians(aci))
    o = bpy.data.objects.new(ad, me); bpy.context.scene.collection.objects.link(o)
    y = np.array(yer, float); o['d'] = list(y); b = np.array(ana['d']) if ana else np.zeros(3); q = y - b; o.location = (q[0], -q[2], q[1])
    if ana: o.parent = ana
    return o


def temiz():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)


def yaz(ad):
    ek = {}
    pr = bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
    if 'export_vertex_color' in pr: ek.update(export_vertex_color='ACTIVE')
    if 'export_colors' in pr: ek['export_colors'] = True
    bpy.ops.export_scene.gltf(filepath=CIK + '/%s.glb' % ad, export_format='GLB', export_yup=True, export_animations=False, export_materials='NONE', **ek)
    print('CIKTI', ad, len(bpy.data.objects), 'parca', sum(len(o.data.vertices) for o in bpy.data.objects), 'kose', os.path.getsize(CIK + '/%s.glb' % ad) // 1024, 'KB')


temiz()
b = nesne('bel', bel(), (0, .86, 0)); g = nesne('govde', govde(), (0, .94, 0), b); nesne('pelerin', pelerin(), (0, .94, 0), g)
for t, cy in (('A', .068), ('B', .040)):
    k = nesne('bas' + t, bas(t), (0, 1.555, 0), g); nesne('cene' + t, cene(t), (0, 1.555 + cy, -.012), k)
for ad, sx in (('R', 1), ('L', -1)):
    for q, (x, y, z, L1, L2, r) in enumerate(((.265, 1.42, 0, .30, .29, .050), (.230, 1.21, .035, .24, .24, .038))):
        a = nesne('ust%s%d' % (ad, q), uzuv(L1, r), (sx * x, y, z), g); c = nesne('on%s%d' % (ad, q), uzuv(L2, r * .92, .74), (sx * x, y - L1, z), a); nesne('el%s%d' % (ad, q), el(1. if q == 0 else .82, sx), (sx * x, y - L1 - L2, z), c)
    a = nesne('but' + ad, uzuv(.36, .058), (sx * .085, .775, 0), b); c = nesne('baldir' + ad, uzuv(.33, .048, .72), (sx * .085, .415, 0), a); nesne('ayak' + ad, ayak(), (sx * .085, .085, 0), c)
yaz('savas')
temiz()
g = nesne('sgovde', sandik_govde()); R0 = RR(1.4)
nesne('kapakR', sandik_kapak(1), (R0, 0, 0), g); nesne('kapakL', sandik_kapak(-1), (-R0, 0, 0), g); k = nesne('sbas', bas('B'), (0, 2.66, 0), g); nesne('scene', cene('B'), (0, 2.70, -.012), k)
yaz('sandik')
temiz()
nesne('bicak', bicak(.72, .040)); nesne('uzunbicak', bicak(1.0, .034, .5)); nesne('kalkanR', kalkan_kol(1)); nesne('kalkanL', kalkan_kol(-1)); nesne('panel', panel()); nesne('bomba', bomba())
yaz('parca')
