"""A - Kor Bekçi (kılıç)"""
from ruh import *
OL = 4.4
HB = (0.0, 8.75, 1.55)   # baş yeri
# poz: ağırlık sol önde, gövde sağa kurulu; sol el uzanıyor, kılıç kalkık
SR, ER, WR = (-2.75, 8.35, -.35), (-4.75, 7.75, -.75), (-5.15, 9.95, .35); SL, EL, WL = (2.75, 7.75, .75), (4.35, 5.95, 1.6), (3.75, 4.75, 4.0)
KD = nrm((-.66, .70, -.24)); KE = nrm(np.cross(nrm((-.12, .05, .97)), KD))   # kılıç yönü, kesen kenar yönü
def dondur(ax, d):
    ax = nrm(ax); c, s = math.cos(math.radians(d)), math.sin(math.radians(d)); x, y, z = ax; K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]); return (np.eye(3) + s * K + (1 - c) * K @ K).astype(np.float32)
RB = dondur((0, 1, 0), -12) @ dondur((1, 0, 0), 14) @ dondur((0, 0, 1), -5)
def govde(A):
    # --- karın, bel, göğüs kafesi
    A.elp((.05, 4.55, .0), (1.05, .62, .78), .1); A.yol([(.05, 4.5, .02), (.0, 5.4, .15), (0, 6.3, .2)], [.95, .8, 1.15], .3)
    A.elp((0, 7.15, .1), (2.0, 1.45, 1.25), .35, x=(1, -.12, .1), y=(0, 1, .18)); A.elp((0, 8.1, -.35), (2.3, .8, 1.05), .4, x=(1, -.14, .15))
    for sx in (1, -1):
        dy = -.28 * (sx > 0) + .12 * (sx < 0)
        A.elp((sx * .98, 7.45 + dy, 1.05), (1.12, .62, .52), .1, x=(1, sx * -.28 + .02, -.32 * sx), y=(0, 1, -.15))   # göğüs
        A.yol([(sx * .5, 8.15 + dy, 1.0), (sx * 1.3, 8.25 + dy, 1.0), (sx * 2.2, 8.4 + dy, .55), (sx * 2.7, 8.4 + dy, .2)], [.13, .15, .15, .12], .09)   # köprücük
        A.yol([(sx * .25, 8.9, .35), (sx * 1.1, 8.95 + dy, .0), (sx * 2.2, 8.65 + dy, -.1), (sx * 2.8, 8.3 + dy, -.1)], [.55, .72, .55, .3], .2)   # trapez
        A.yol([(sx * 2.35, 7.6 + dy, -.45), (sx * 1.95, 6.7, -.5), (sx * 1.2, 5.7, -.45), (sx * .5, 4.9, -.45)], [.5, .62, .42, .2], .15)   # kanat kası
        A.yol([(sx * .5, 8.4, -1.1), (sx * .42, 7.2, -1.05), (sx * .4, 5.8, -.65), (sx * .38, 4.6, -.6)], [.3, .42, .36, .25], .12); A.elp((sx * 1.35, 7.6, -1.05), (.8, .75, .36), .1, x=(1, sx * .3, .3 * sx))   # sırt
        for k in range(4): y = 6.95 - k * .37; A.yol([(sx * (1.95 - .13 * k), y + .3, .25), (sx * (1.72 - .13 * k), y + .02, .75), (sx * (1.22 - .1 * k), y - .22, 1.05)], [.1, .19, .07], .05)   # testere kası
        for k in range(3): A.elp((sx * .36, 6.42 - .5 * k, 1.12 - .16 * k), (.33, .235, .2), .05, x=(1, sx * .15, 0))   # karın
        A.elp((sx * .33, 4.95, .68), (.3, .42, .18), .06); A.yol([(sx * 1.32, 5.95, .55), (sx * 1.05, 5.2, .62), (sx * .8, 4.7, .6)], [.22, .3, .2], .08)   # yan karın
    A.kon((0, 7.9, 1.42), (0, 6.75, 1.38), .07, .07, .08, "-"); A.kon((0, 6.7, 1.42), (0, 4.9, .95), .04, .04, .05, "-"); A.kon((0, 8.3, -1.42), (0, 5.0, -.95), .09, .06, .1, "-")
    # --- kollar, eller
    kol(A, SR, ER, WR, (-.2, .6, .8), 1.3, 1.08); kol(A, SL, EL, WL, (.1, .5, .85), 1.38, 1.1)
    el(A, WL, nrm((.10, .60, .72)), (-.45, -.62, .66), -1, 1.42, ((16, 30, 34), (4, 24, 30), (12, 32, 34), (26, 38, 40)), .42, (18, 24), k=.045, ince=.74)
    # kılıç eli: avuç kabzayı sarar
    f = nrm(V3(*WR) - V3(*ER)); d = f * .55 + V3(-.1, 0, .9); d = nrm(d - KD * (d @ KD)); n = nrm(np.cross(KD, d)); G = V3(*WR) + d * .80 * 1.2 + n * .40 * 1.2; el(A, WR, d, n, 1, 1.2, (70, 86, 66), .02, (50, 55), k=.045, sivri=False)
    # --- bacaklar (diz altı alev olur)
    A.yol([(0, 4.7, 0), (-.05, 4.0, -.05), (.1, 3.2, -.1), (-.1, 2.3, -.1)], [.85, .7, .45, .1], .3)
    A.elp((0, 9.0, .6), (.85, .75, 1.0), .35)   # ense
    return G
def bas(A):
    """yerel baş: insan değil. kaş iki yana bıçak gibi yükselir, göz yerinde karanlık oyuk, yanak çökük, çene uzun ve sivri, ağız ince uzun yarık"""
    A.elp((0, .36, -.25), (.58, .62, .92), .1); A.elp((0, .04, .20), (.50, .50, .56), .2); A.elp((0, -.50, .20), (.34, .64, .48), .2); A.elp((0, -1.06, .44), (.10, .18, .17), .2); A.elp((0, -.35, -.05), (.46, .5, .4), .15)
    for sx in (1, -1):
        A.yol([(sx * .53, .05, -.05), (sx * .52, -.50, .02), (sx * .30, -.92, .26), (sx * .07, -1.16, .50)], [.07, .09, .07, .05], .12)
        A.yol([(sx * .52, -.45, .0), (sx * .62, -.72, -.1), (sx * .66, -.80, -.42)], [.10, .07, .006], .1)   # çene köşesi geriye çekik uç
        A.yol([(sx * .04, .10, .80), (sx * .22, .19, .80), (sx * .42, .36, .62), (sx * .60, .62, .28), (sx * .72, .92, -.18)], [.07, .10, .095, .07, .006], .07)   # kaş bıçağı
        A.yol([(sx * .14, -.24, .72), (sx * .34, -.22, .66), (sx * .53, -.04, .34), (sx * .66, .16, -.10)], [.03, .075, .075, .008], .06)   # elmacık bıçağı
    for sx in (1, -1):
        A.duz((sx * .30, -.52, .54), (sx * .82, -.16, .55), .03, lambda x, y, z: (x * sx > 0) & (y < -.10))
        A.elp((sx * .27, -.005, .74), (.24, .145, .36), .02, "-", x=(1, sx * .50, -.50 * sx))   # göz oyuğu
        A.elp((sx * .41, -.56, .44), (.13, .32, .26), .10, "-", x=(1, .1 * sx, -.6 * sx))   # çökük yanak
        A.elp((sx * .045, -.33, .84), (.020, .05, .06), .012, "-", x=(1, .5 * sx, 0))
    A.kon((0, .10, .78), (0, -.30, .84), .035, .075, .09)
    A.yol([(-.34, -.70, .36), (-.20, -.685, .56), (0, -.665, .64), (.20, -.685, .56), (.34, -.70, .36)], [.010, .024, .034, .024, .010], .01, "-")   # ağız yarığı
    A.kon((0, -.78, .70), (0, -1.0, .62), .02, .015, .06, "-")
def bas_golge(A):
    """oyukların içi karanlık: 1 = göz oyuğu ve ağız"""
    x, y, z = A.xyz((slice(None),) * 3); o = np.zeros(A.n, np.float32)
    for sx in (1, -1): u = (x * sx - .26) * .90 + (y - .0) * .42; v = -(x * sx - .26) * .42 + (y - .0) * .90; o = np.maximum(o, ((u / .25) ** 2 + (v / .125) ** 2 < 1) & (z > .3) & (z < .74 - .25 * np.abs(x)))
    return o.astype(np.float32)
def bas_alev(A, sure):
    """alın çizgisinden ve şakaktan geriye yanan alev: baş çıplak kalmaz"""
    rg = np.random.default_rng(31)
    for i in range(44):
        a = rg.uniform(-1.3, 1.3); g = 0 if i < 19 else rg.uniform(.1, 1); c = math.cos(a); p = (math.sin(a) * .54, .34 + .40 * c + .16 * g * c, .80 - .42 * a * a - .95 * g); r = rg.uniform(.06, .12) if i < 19 else rg.uniform(.08, .19); dil(A, p, nrm((math.sin(a) * .5, .75, -.2 if g else .12)), r, rg.uniform(.9, 2.1) * (.75 + .5 * c), np.random.default_rng(100 + i), nrm((math.sin(a) * .25, 1.0, -.6)), .3, i * 1.7, sure, 0, .09, cocuk=1)
def zirh(A):
    """bedenden büyüyen az sayıda büyük levha: sol omuz dalgası, ön kol bıçakları, kalça kanatları"""
    X, Y = nrm((.85, -.45, .15)), nrm((.45, .87, .1))
    A.kabuk((2.95, 7.85, .55), (1.55, 1.15, 1.35), .075, [lambda u, v, w: -(v + .02 - .30 * np.maximum(u, 0) + .10 * w * w + .55 * np.maximum(0, 1 - np.abs(w - .62) / .42) + .85 * np.maximum(0, 1 - np.abs(w + .25) / .5)), lambda u, v, w: -(u + 1.15)], .02, X, Y)
    A.kabuk((3.35, 7.35, .55), (1.5, 1.3, 1.4), .07, [lambda u, v, w: -(v - .1 + .28 * u + .12 * np.abs(w) + .8 * np.maximum(0, 1 - np.abs(w - .2) / .5)), lambda u, v, w: -(u - .1)], .02, X, Y)
    f = nrm(V3(*WL) - V3(*EL)); A.kabuk(V3(*EL) + f * 1.05 + V3(.1, .1, 0), (1.75, .78, .72), .06, [lambda u, v, w: -(v + .1 + .1 * u), lambda u, v, w: u - 1.15 + .8 * np.abs(w)], .02, -f, nrm((.45, .8, .25)))
    f = nrm(V3(*WR) - V3(*ER)); A.kabuk(V3(*ER) + f * .95, (1.75, .74, .7), .06, [lambda u, v, w: -(v + .1 + .1 * u), lambda u, v, w: u - 1.15 + .8 * np.abs(w)], .02, -f, nrm((-.9, .1, .2)))
def kemik(A):
    """içte ışıyan iskelet"""
    A.yol([(0, 4.4, -.35), (0, 5.6, -.3), (0, 7.0, -.55), (0, 8.4, -.6), (0, 9.1, .2)], [.17] * 5, .05)
    for k in range(17): y = 4.4 + k * .27; z = -.35 - .3 * math.exp(-((y - 7.4) / 1.4) ** 2); A.elp((0, y, z), (.27, .085, .24), .04); A.kon((0, y, z - .15), (0, y - .12, z - .5), .07, .02, .04)
    for sx in (1, -1):
        for k in range(7):
            y = 8.45 - k * .41; w = 1.28 + .42 * math.sin(pi_ * min(1, (k + 1.6) / 6)); dr = .35 + .06 * k; fz = 1.0 - .03 * k; P = [(sx * .15, y, -.62), (sx * w * .7, y + .12, -.8), (sx * w, y - dr * .9, -.1), (sx * w * .84, y - dr * 1.9, .62), (sx * (.32 + .13 * max(0, k - 3)), y - dr * (1.9 if k < 5 else 2.5), fz)]; A.yol(P, [.045, .07, .08, .065, .02], .04)
        A.yol([(sx * .25, 8.05, .95), (sx * 1.3, 8.3, .75), (sx * 2.4, 8.2, .1)], [.1, .09, .1], .04); A.yol([(sx * .15, 4.75, -.3), (sx * .9, 5.05, -.1), (sx * .85, 4.5, .35), (sx * .2, 4.2, .45)], [.16, .2, .15, .1], .1)
    for S, E, W, k in ((SR, ER, WR, 1), (SL, EL, WL, 1)):
        S, E, W = V3(*S), V3(*E), V3(*W); A.yol([S, S * .5 + E * .5, E], [.24, .12, .2], .05); y = nrm(np.cross(E - S, W - E)) * .13; A.yol([E + y, E * .5 + W * .5 + y * 1.6, W + y], [.13, .08, .11], .04); A.yol([E - y, E * .5 + W * .5 - y * 1.6, W - y], [.13, .08, .11], .04)
pi_ = math.pi
def kilic(G, Lk=10.2):
    """tek uzun dış çizgi: sap -> namlu. döner: köşeler, dörtgenler, bant"""
    d, e = KD, nrm(KE - KD * (KE @ KD)); t = np.cross(d, e); N = 150; P, F, B = [], [], []
    for i in range(N + 1):
        u = i / N; s = -2.1 + (Lk + 2.1) * u; v = max(0, s) / Lk
        if s < 0: w0, w1, th = -.115 - .03 * (s / 2.1) ** 2, .115 + .03 * (s / 2.1) ** 2, .1
        else:
            g = yumusak(0, .055, v); ge = .5 + .16 * v + .1 * math.sin(pi_ * min(1, v / .8)); uc = 1 - yumusak(.78, 1.0, v) if v < 1 else 0
            w0 = -(.115 + (.36 * ge) * g * (1 if v < .8 else max(0, 1 - ((v - .8) / .2) ** 2.4))); w1 = .115 + (.86 * ge) * g * (1 if v < .72 else max(0, 1 - ((v - .72) / .28) ** 1.7)); th = .1 * (1 - g) + .13 * g * (1 - .75 * v)
        eg = -1.45 * (max(0, s) / Lk) ** 2 * 1.1; c = G + d * s + e * eg   # sırta doğru eğri
        if s >= Lk * .999: w0 = w1 = 0
        k = w1 - w0; pts = [(w1, 0), (w1 - .24 * k, th * .75), (w0 + .2 * k, th), (w0, th * .45), (w0, -th * .45), (w0 + .2 * k, -th), (w1 - .24 * k, -th * .75)]
        if s < 0: pts = [(.115 * math.cos(a) * (w1 / .115), .115 * math.sin(a)) for a in [2 * pi_ * j / 7 for j in range(7)]]
        P += [c + e * a + t * b for a, b in pts]
    for i in range(N):
        for j in range(7): a, b = i * 7 + j, i * 7 + (j + 1) % 7; F.append((a, b, b + 7, a + 7)); B.append((i / N, j))
    return np.array(P, np.float32), np.array(F), B

AD = "A"; GOZ = [((sx * .255, -.03, .52), (.125, .022, .07), (1, sx * .48, -.5 * sx)) for sx in (1, -1)]; AGIZ = ((0, -.67, .42), (.16, .05, .15)); BOLCEK = 1.5; EL_SAKIN = [V3(*WL) + V3(-.1, .5, .7), V3(*WL) + V3(-.1, 1.5, 1.6), V3(*WL) + V3(-1.0, .8, .9)]; YUZ_SAKIN = V3(HB[0], HB[1] - .4, HB[2] + .6); KISI = (0, 6.35, .86)
def ust(x, y, z): return (y > .27 + .72 * np.abs(x)) & (z > -.2) | (y > .55)
def silah(G):
    P, Q, B = kilic(G); isi = np.array([[.95, .60, .32, .1, .1, .32, .60][i % 7] if i >= 7 * 26 else (.5, .3, .1, .1, .1, .3, .5)[i % 7] for i in range(len(P))], np.float32)
    return [(P, Q, isi)], [(P[k * 7 + 3], P[k * 7]) for k in range(151)], KD, [(.20, .5), (.31, 1.2), (.37, .8), (.55, 1.5), (.60, .6), (.74, .9), (.90, 1.25), (.97, .6)], 80
def kokler(rg, G):
    K = []
    for i in range(15): x_ = -3.1 + 6.2 * (i + rg.uniform(-.4, .4)) / 14; K.append((V3(x_, 8.35 - .09 * x_ * x_ + rg.uniform(-.5, .2), rg.uniform(-1.1, -.5)), nrm((x_ * .16, 1, -.25)), rg.uniform(.28, .58), rg.uniform(3.4, 9.5) * (1.1 - .09 * abs(x_)), int(rg.integers(1 << 30)), "y"))   # sırttaki yangın
    for sx, S0, E0, W0 in ((-1, SR, ER, WR), (1, SL, EL, WL)):   # dirsekten ve ön koldan kopan uzun diller
        S0, E0, W0 = V3(*S0), V3(*E0), V3(*W0)
        for u in np.linspace(-.05, .62, 9): p = E0 + (W0 - E0) * u + V3(sx * .15, .15 if sx > 0 else 0, -.35); K.append((p, nrm(nrm(E0 - W0) * .5 + V3(sx * .35, .7, -.5)), rg.uniform(.09, .22), rg.uniform(1.6, 3.2), int(rg.integers(1 << 30)), "b"))
    return K
OBEK = [(0.35, 1.0), (1.25, .7), (2.1, 1.15), (3.05, .8), (3.9, 1.2), (4.75, .65), (5.5, 1.1)]
KAM = {"tam": ((-20, -86, 3.0), (-8, 0, 32.5), 75, (1920, 1200)), "yuz": ((-9, -46, 24), (0, -7, 34.5), 38, (1600, 1200)), "el": ((-40, -46, 40), (-24, -3, 47), 26, (1600, 1200)), "silah": ((-34, -60, 52), (-31, 0, 60), 50, (1600, 1200))}
KUTU = ((-8.0, -1.3, -6.0), (7.0, 16.8, 6.2))

SILAH_KAM = (tuple(V3(*((KD * 3.9 + KE * -.35)[[0, 2, 1]] * V3(1, -1, 1) * OL))), None, 0)
_n = nrm(np.cross(KD, KE)); _y = V3(*((KD * 3.9 + KE * -.35 + _n * 18.5)[[0, 2, 1]] * V3(1, -1, 1) * OL)); SILAH_KAM = (SILAH_KAM[0], tuple(_y), -45)
