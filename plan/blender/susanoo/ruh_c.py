"""C - Sönmeyen Göz (yay): başı göğsüne gömülü, boynu ve ağzı olmayan, iki geniş boş gözüyle seni çoktan görmüş okçu"""
from ruh import *; from ruh_a import dondur
OL = 4.4; AD = "C"; RENK = ((.70, .10, .30), (1.0, .72, .50)); KOR = (0, -.4, 6.2)
HB = (-.15, 8.55, .85); BOLCEK = 1.45; RB = dondur((0, 1, 0), -20) @ dondur((1, 0, 0), 9)
KD = nrm((-.93, .085, .36)); G2 = V3(1.75, 7.35, 2.05); G1 = G2 + KD * 7.6; UY = nrm(V3(.10, 1, .12) - KD * (V3(.10, 1, .12) @ KD))
SR, ER, WR = (-2.45, 7.75, .35), (-4.05, 7.25, 2.0), G1 - KD * .95 + UY * .02; SL, EL, WL = (2.45, 7.95, -.1), (4.55, 8.1, .45), G2 - KD * 1.0 + V3(.1, .05, -.25)
GOZ = [((sx * .35, -.03, .56), (.075, .050, .05), (1, sx * .30, -.45 * sx)) for sx in (1, -1)]; AGIZ = ((0, -.3, .0), (.1, .1, .1)); YUZ_SAKIN = V3(-.4, 8.4, 2.2); EL_SAKIN = [G1, G2, V3(*WR), V3(*WL)]; KISI = (0, 5.75, .9)
def govde(A):
    A.elp((0, 4.6, 0), (.95, .55, .7), .1); A.yol([(0, 4.5, 0), (0, 5.4, .1), (0, 6.3, .15)], [.8, .78, 1.15], .3)
    A.yol([(0, 4.7, 0), (0, 4.0, 0), (.1, 3.2, 0), (0, 2.3, 0)], [.8, .62, .4, .08], .3)
    A.elp((0, 7.05, .05), (1.95, 1.45, 1.15), .4); A.elp((-.05, 8.35, .1), (1.45, 1.15, 1.05), .7)   # göğüs ile baş tek kütle
    for sx in (1, -1):
        A.yol([(sx * .5, 9.0, -.1), (sx * 1.4, 8.75, -.1), (sx * 2.4, 8.05, .05)], [.65, .72, .45], .35); A.elp((sx * .95, 7.0, .95), (.95, .62, .42), .12, x=(1, -.25 * sx, -.35 * sx), y=(0, 1, -.1))
        A.yol([(sx * 2.05, 7.4, -.35), (sx * 1.7, 6.4, -.4), (sx * .9, 5.2, -.35)], [.45, .5, .25], .18)
        for k in range(4): y = 6.65 - k * .36; A.yol([(sx * (1.72 - .13 * k), y + .28, .35), (sx * (1.5 - .13 * k), y, .75), (sx * (1.0 - .1 * k), y - .2, 1.0)], [.08, .15, .05], .05)
        for k in range(3): A.elp((sx * .32, 6.0 - .45 * k, 1.02 - .13 * k), (.29, .21, .17), .05)
        A.yol([(sx * .5, 8.3, -1.0), (sx * .42, 6.9, -1.0), (sx * .38, 5.0, -.6)], [.3, .36, .22], .12)
    kol(A, SR, ER, WR, (-.1, .8, .5), 1.0, .95); kol(A, SL, EL, WL, (.1, .35, .9), 1.0, 1.0)
    d = KD; n = nrm(np.cross(UY, d)); b = 1.12; W = G1 - d * .78 * b - n * .30 * b; el(A, W, d, n, 1, b, (66, 84, 62), .02, (48, 52), k=.045, sivri=False, ince=.8); A.kon(WR, W, .26, .24, .12)   # yayı kavrayan el: başparmak yukarı
    d = nrm(KD + UY * .12); n = nrm(np.cross(d, UY)) * 1; b = 1.12; W = G2 - d * 1.35 * b - n * .1; el(A, W, d, n, -1, b, ((28, 78, 62), (30, 80, 62), (36, 86, 66), (48, 88, 66)), .03, (30, 30), k=.045, sivri=False, ince=.8); A.kon(WL, W, .26, .24, .12)   # kirişi çeken el
    return G1
def zirh(A):
    """omuzlardan dışa ve yukarı savrulan, boyları eşit olmayan iki büyük levha"""
    for sx, h in ((1, 1.0), (-1, .72)):
        A.kabuk((sx * 2.45, 7.75, .05), (1.55, 1.25, 1.35), .075, [lambda u, v, w, h=h: -(v + .05 - .42 * np.maximum(u, 0) + .10 * w * w + .9 * h * np.maximum(0, 1 - np.abs(w - .15) / .55) + .45 * np.maximum(0, 1 - np.abs(w + .75) / .4))], .02, nrm((sx * .9, -.2, .1)), nrm((sx * .3, .95, .05)))
def bas(A):
    """ağız yok. iki sarkık karanlık oyuk, dibinde küçük bir kor; alın gözlerin üstüne ağır bir kapak gibi iner, yüz aşağıda göğse erir"""
    A.elp((0, .05, -.05), (.84, .84, .76), .1); A.elp((0, -.75, -.10), (.74, .80, .66), .35); A.elp((0, .33, .42), (.70, .22, .36), .18)
    for sx in (1, -1):
        A.yol([(sx * .03, .06, .84), (sx * .30, .21, .82), (sx * .62, .37, .56), (sx * .92, .66, .02)], [.075, .115, .10, .008], .10)   # ağır kapak
        A.yol([(sx * .11, -.30, .72), (sx * .34, -.42, .66), (sx * .62, -.26, .44), (sx * .84, .04, .02)], [.02, .055, .055, .008], .08)
        A.elp((sx * .355, -.06, .72), (.255, .205, .36), .02, "-", x=(1, sx * .38, -.50 * sx))
        A.yol([(sx * .30, -.36, .68), (sx * .33, -.70, .56), (sx * .26, -1.15, .46)], [.030, .022, .004], .012, "-"); A.yol([(sx * .52, -.30, .54), (sx * .52, -.55, .46), (sx * .44, -.90, .42)], [.022, .016, .004], .012, "-")   # gözden aşağı çatlaklar
    A.yol([(.01, -.18, .74), (-.015, -.6, .60), (.01, -1.3, .50)], [.006, .026, .006], .012, "-")
def bas_golge(A):
    x, y, z = A.xyz((slice(None),) * 3); o = np.zeros(A.n, np.float32)
    for sx in (1, -1): u = (x * sx - .355) * .93 + (y + .06) * .36; v = -(x * sx - .355) * .36 + (y + .06) * .93; o = np.maximum(o, ((u / .27) ** 2 + (v / .21) ** 2 < 1) & (z > .2) & (z < .78 - .45 * np.abs(x)))
    return o.astype(np.float32)
def ust(x, y, z): return y > .52 - .5 * np.maximum(0, np.abs(x) - .3) - .35 * np.maximum(0, -z)
def bas_alev(A, sure):
    rg = np.random.default_rng(21); ob = [(-1.0, 1.0), (-.55, 1.6), (.1, 1.1), (.45, 2.1), (1.05, 1.3)]
    for i in range(48): o, w = ob[rg.integers(5)]; a = o + rg.normal() * .16; g = rg.uniform(0, 1); b = rg.uniform(0, 1) ** 1.7; dil(A, (math.sin(a) * .72, .45 + .32 * math.cos(a), .32 - .4 * abs(a) - .8 * g), nrm((math.sin(a) * .8, .9, -.25)), .035 + .105 * b, (.3 + 1.9 * b) * w, np.random.default_rng(500 + i), nrm((math.sin(a) * .5 + rg.normal() * .15, 1, -.3)), rg.uniform(.14, .4), i * 1.1, sure, float(rg.uniform(.25, .5)) if rg.uniform() < .2 else 0, .1, cocuk=1)
def kemik(A):
    A.yol([(0, 4.4, -.3), (0, 5.6, -.3), (0, 7.0, -.45), (0, 8.4, -.4)], [.16] * 4, .05)
    for k in range(15): A.elp((0, 4.5 + k * .27, -.38), (.25, .085, .22), .04)
    for sx in (1, -1):
        for k in range(7): y = 7.75 - k * .40; w = (1.2 + .3 * math.sin(math.pi * min(1, (k + 1.6) / 6))) * (1 - .10 * max(0, k - 3)); dr = .35 + .06 * k; A.yol([(sx * .15, y, -.5), (sx * w * .7, y + .12, -.68), (sx * w, y - dr * .9, -.1), (sx * w * .84, y - dr * 1.9, .55), (sx * (.32 + .10 * max(0, k - 3)), y - dr * 1.9, .9 - .03 * k)], [.045, .07, .08, .065, .02], .04)
    for S, E, W in ((SR, ER, WR), (SL, EL, WL)): S, E, W = V3(*S), V3(*E), V3(*W); A.yol([S, S * .5 + E * .5, E], [.2, .1, .17], .05); y = nrm(np.cross(E - S, W - E)) * .11; A.yol([E + y, E * .5 + W * .5 + y * 1.6, W + y], [.11, .07, .09], .04); A.yol([E - y, E * .5 + W * .5 - y * 1.6, W - y], [.11, .07, .09], .04)
def silah(G):
    """tek akan çizgi: kalın kabza, geriye gerilen iki kol, uçlarda ileri kıvrım. kiriş ve ok yoğun ışık"""
    N = 120; C, E, T, W, I = [], [], [], [], []; t0 = np.cross(KD, UY)
    def orta(u):   # u -1..1
        a = abs(u); return G + UY * (5.9 * math.sin(a * 1.18) / math.sin(1.18)) * np.sign(u) * (1.08 if u > 0 else .92) - KD * (3.1 * a ** 2.1 - 1.25 * yumusak(.72, 1.0, a))
    for i in range(N + 1):
        u = -1 + 2 * i / N; c = orta(u); tg = nrm(orta(min(1, u + .01)) - orta(max(-1, u - .01))); e = nrm(np.cross(t0, tg)); e = e * np.sign(e @ KD); C.append(c); E.append(e); T.append(t0); a = abs(u); g = .15 + .17 * yumusak(.05, .30, a) * (1 - yumusak(.35, 1.0, a)) - .10 * yumusak(.5, 1, a); g = 0 if a > .999 else g
        W.append((g, g * 1.15, .15 * (1 - .7 * a) if a < .999 else 0, 0)); I.append([.95, .55, .18, .28, .10, .28, .18, .55] if a > .07 else [.3, .2, .12, .1, .1, .1, .12, .2])
    P, Q = kesitli(C, E, T, W); isi = np.array(I, np.float32).ravel(); parca = [(P, Q, isi)]; cek = G - KD * 7.6 + KD * .05; ut = [orta(.965), orta(-.965)]
    for tip in ut:   # kiriş
        n = 12; c = [tip + (cek - tip) * k / n for k in range(n + 1)]; d = nrm(cek - tip); y = nrm(np.cross(d, t0)); p, q = kesitli(c, [y] * (n + 1), [t0] * (n + 1), [(.045, .045, .045, 1)] * (n + 1)); parca.append((p, q, np.full(len(p), .95, np.float32), 3.0))
    n = 60; c, w, ii = [], [], []; L = 10.6
    for k in range(n + 1):   # ok: ince gövde, uzun uç
        v = k / n; s = v * L; c.append(cek + KD * s); h = (v - .84) / .16
        if h < 0: r = .085 + .02 * v; w.append((r, r, r, 1)); ii += [.95, .7, .6, .7, .95, .7, .6, .7]
        else: g = .09 + .30 * yumusak(0, .22, h) * (1 - max(0, (h - .2) / .8)) - .06 * h; g = 0 if h > .998 else g; w.append((g, g, .08 * (1 - h), 0)); ii += [.95, .8, .6, .8, .95, .8, .6, .8]
    p, q = kesitli(c, [UY] * (n + 1), [t0] * (n + 1), w); parca.append((p, q, np.array(ii, np.float32), 3.0))
    sirt = [(C[k] + E[k] * W[k][1] * .8, C[k] - E[k] * .4) for k in range(3, N - 2)]
    return parca, sirt, KD * 0 + nrm((.4, -.6, 0)), [(.08, .5), (.20, .9), (.27, .5), (.60, .7), (.72, 1.4), (.80, .8), (.93, 1.3)], 74
def kokler(rg, G):
    K = []
    for i in range(17): x_ = -2.6 + 5.2 * (i + rg.uniform(-.4, .4)) / 16; K.append((V3(x_, 8.9 - .14 * x_ * x_ + rg.uniform(-.5, .1), rg.uniform(-1.0, -.4)), nrm((x_ * .28, 1, -.2)), rg.uniform(.22, .52), rg.uniform(3.0, 8.5) * (1.1 - .07 * abs(x_)) * (1.25 if x_ > .3 else .8), int(rg.integers(1 << 30)), "y"))   # yarım kalkmış yele
    for E, W, n in ((EL, WL, 7), (ER, WR, 6)):
        for u in np.linspace(-.1, .6, n): p = V3(*E) + (V3(*W) - V3(*E)) * u; K.append((p + V3(0, .15, -.2), nrm((.35, .8, -.4)), rg.uniform(.09, .22), rg.uniform(1.3, 3.2), int(rg.integers(1 << 30)), "b"))
    return K
OBEK = [(0.6, .9), (1.35, 1.15), (2.4, .7), (3.2, 1.05), (4.2, .6), (4.9, 1.1), (5.9, .8)]
KUTU = ((-8.0, -1.3, -5.6), (7.0, 16.0, 6.8)); ZKUTU = ((-4, 5, -3), (4, 12.5, 3))
KAM = {"tam": ((-10, -92, 3.0), (-8, 0, 32.0), 73, (1920, 1200)), "yuz": ((-16, -46, 30), (0, -6, 35.5), 34, (1600, 1200)), "el": ((-46, -62, 35), (-24, -20, 36), 32, (1600, 1200))}
_t = np.cross(KD, UY); SILAH_KAM = (tuple(V3(*((KD * -3.0)[[0, 2, 1]] * V3(1, -1, 1) * OL))), tuple(V3(*((KD * -3.0 + _t * -26)[[0, 2, 1]] * V3(1, -1, 1) * OL))), 0)
