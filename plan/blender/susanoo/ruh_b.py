"""B - Aç İz Süren (mızrak): uzun, etsiz, kaburgaları sayılan, tek noktaya kilitlenmiş av ruhu"""
from ruh import *; from ruh_a import dondur
OL = 4.4; AD = "B"; RENK = ((.80, .29, .07), (.80, .96, 1.0)); KOR = (0, -.1, 6.7)
HB = (-1.15, 8.2, 2.35); BOLCEK = 1.5; RB = dondur((0, 1, 0), -26) @ dondur((1, 0, 0), 2) @ dondur((0, 0, 1), 7)
KD = nrm((-.80, -.20, .56)); G2 = V3(2.55, 7.0, 1.55); G1 = G2 + KD * 5.3; SR, ER, WR = (-1.75, 8.05, .5), (-3.75, 6.75, 1.75), G1 + V3(.15, .42, -.75); SL, EL, WL = (1.75, 8.15, -.05), (3.95, 9.15, -.85), G2 + V3(.42, .95, -.35)
GOZ = [((sx * .215, .07, .47), (.046, .028, .035), (1, sx * .45, -.5 * sx)) for sx in (1, -1)]; AGIZ = ((0, .1, -.3), (.05, .05, .05)); YUZ_SAKIN = V3(-1.6, 8.0, 3.2); EL_SAKIN = [G1, G2, V3(*WR), V3(*WL)]; YK = (V3(*ER) + V3(*WR)) / 2; KISI = (0, 6.2, .55)
def govde(A):
    A.elp((.3, 4.5, -.75), (.72, .5, .55), .1); A.yol([(.3, 4.5, -.8), (.22, 5.3, -.6), (.05, 6.1, -.25), (-.05, 6.7, -.05)], [.55, .40, .50, .7], .25)
    A.yol([(.3, 4.6, -.75), (.2, 3.9, -.7), (.3, 3.1, -.6), (.1, 2.3, -.5)], [.55, .45, .3, .06], .2)
    A.elp((0, 7.35, .05), (1.32, 1.25, .92), .3, y=(0, 1, .28)); A.elp((0, 5.85, .62), (.75, .62, .42), .22, "-", y=(0, 1, .3))   # karın içe çökük
    for sx in (1, -1):
        A.yol([(sx * .1, 8.25, .85), (sx * .8, 8.35, .85), (sx * 1.75, 8.3, .35)], [.09, .10, .09], .07); A.yol([(sx * .15, 8.75, .4), (sx * .8, 8.65, .05), (sx * 1.7, 8.3, .0)], [.32, .36, .22], .2)
        A.elp((sx * .62, 7.85, .82), (.62, .34, .22), .1, x=(1, -.35 * sx, -.35 * sx)); A.yol([(sx * 1.35, 7.6, -.5), (sx * 1.15, 6.6, -.55), (sx * .55, 5.4, -.85)], [.26, .28, .12], .12)
        for k in range(8):   # deriyi geren kaburgalar
            y = 8.0 - k * .30; w = 1.02 + .33 * math.sin(math.pi * min(1, (k + 1.5) / 7)); dr = .34 + .06 * k; A.yol([(sx * .3, y + .1, -.80), (sx * w, y - .1, -.35), (sx * w * 1.03, y - dr * .8, .25), (sx * w * .68, y - dr * 1.45, .84 - .05 * k), (sx * (.16 + .085 * max(0, k - 2)), y - dr * 1.35, .98 - .085 * k)], [.05, .085, .09, .075, .03], .045)
        A.yol([(sx * .28, 4.95, -.25), (sx * .62, 5.05, -.45), (sx * .75, 4.75, -.8)], [.1, .13, .1], .07); A.yol([(sx * .3, 8.5, -.75), (sx * .26, 7.3, -.85), (sx * .24, 5.6, -.95)], [.2, .22, .14], .08)
    for k in range(9): y = 8.75 - k * .43; A.yol([(0, y, -.72 - .22 * math.sin(k * .35)), (.02, y + .02, -1.15 - .25 * math.sin(k * .35)), (.0, y + .24, -1.5 - .28 * math.sin(k * .35))], [.16, .10, .005], .08)   # sırt omuru dikenleri
    A.yol([(0, 8.3, .2), (-.35, 8.75, 1.0), (-.85, 8.55, 1.75), HB], [.42, .36, .33, .34], .15)   # öne uzanan boyun
    for a, b in ((-.18, .1), (.2, .1)): A.yol([(a * 2, 8.2, .75), (-.35 + a, 8.45, 1.25), (-.9 + a, 8.2, 2.0)], [.08, .10, .07], .06)
    kol(A, SR, ER, WR, (-.1, .75, .6), .80, .82); kol(A, SL, EL, WL, (.0, .5, .85), .80, .82)
    for W, G, S_, E, sx in ((WR, G1, SR, ER, 1), (WL, G2, SL, EL, -1)):
        d = G - V3(*W); d = nrm(d - KD * (d @ KD)); n = nrm(np.cross(KD, d)) * sx; b = 1.02; el(A, V3(*G) - d * .80 * b - n * .40 * b, d, n, sx, b, (68, 84, 64), .02, (48, 52), k=.04, sivri=False, ince=.82); A.kon(W, V3(*G) - d * .80 * b - n * .40 * b, .21, .19, .1)
    return G1
def zirh(A):
    """tek omuzdan sarkan eğri sivri levha ve sırt boyu: asimetrik"""
    A.kabuk((1.95, 8.0, -.1), (1.05, .85, .95), .06, [lambda u, v, w: -(v + .05 - .25 * np.maximum(u, 0) + .7 * np.maximum(0, 1 - np.abs(w - .1) / .45))], .02, nrm((.9, -.25, .0)), nrm((.3, .95, .05)))
    f = nrm(V3(*WR) - V3(*ER)); A.kabuk(V3(*ER) + f * .8, (1.55, .52, .50), .05, [lambda u, v, w: -(v + .05), lambda u, v, w: u - 1.0 + 1.1 * np.abs(w)], .02, -f, nrm((-.3, .9, .2)))
def bas(A):
    """uzun etsiz yüz: iri karanlık göz çukuru, erimiş burun, aşağı sarkmış ve hiç kapanmayan çene; dişler seyrek ve eşitsiz"""
    A.elp((0, .42, -.28), (.47, .52, .74), .1); A.elp((0, .02, .16), (.36, .52, .44), .16); A.elp((0, -.38, .30), (.23, .26, .28), .14)   # kafatası, yüz, üst çene
    for sx in (1, -1):
        A.yol([(sx * .04, .22, .60), (sx * .22, .29, .56), (sx * .40, .44, .30), (sx * .52, .72, -.25)], [.055, .085, .07, .006], .06)   # kaş çıkıntısı
        A.yol([(sx * .12, -.17, .55), (sx * .28, -.15, .47), (sx * .43, -.02, .16), (sx * .41, .08, -.2)], [.03, .065, .07, .04], .05)   # elmacık yayı
        A.elp((sx * .215, .07, .58), (.165, .165, .26), .025, "-", x=(1, sx * .25, -.55 * sx)); A.elp((sx * .33, -.36, .24), (.10, .20, .22), .07, "-")
        A.elp((sx * .042, -.20, .60), (.028, .085, .09), .015, "-", x=(1, .25 * sx, 0))   # erimiş burun
        A.yol([(sx * .40, .0, -.16), (sx * .41, -.50, -.10), (sx * .36, -1.02, .06), (sx * .22, -1.42, .34), (sx * .05, -1.54, .50)], [.07, .09, .085, .075, .075], .07)   # sarkık alt çene
        A.yol([(sx * .40, -.85, -.02), (sx * .48, -1.12, -.14), (sx * .49, -1.25, -.45)], [.07, .05, .005], .06)
        A.yol([(sx * .27, -.32, .30), (sx * .33, -.70, .20), (sx * .32, -1.10, .12)], [.04, .016, .04], .05); A.yol([(sx * .33, -.22, .16), (sx * .385, -.62, .07), (sx * .37, -.98, .04)], [.04, .018, .04], .05)   # gerilen kirişler
    for x, h, r in ((-.21, .30, .034), (-.12, .16, .028), (-.03, .22, .032), (.06, .13, .026), (.13, .36, .038), (.22, .20, .030)): z = .56 - 2.4 * x * x; A.yol([(x, -.52, z - .05), (x, -.58 - h * .5, z), (x * .9, -.60 - h, z - .03)], [r * 1.2, r * .75, .003], .012)
    for x, h, r in ((-.20, .18, .030), (-.11, .30, .034), (-.01, .15, .028), (.08, .22, .032), (.19, .32, .034)): z = .50 - 3.0 * x * x; y = -1.47 + 1.2 * x * x; A.yol([(x, y, z - .03), (x, y + .05 + h * .5, z + .02), (x * 1.05, y + .06 + h, z)], [r * 1.2, r * .75, .003], .012)
def bas_golge(A):
    x, y, z = A.xyz((slice(None),) * 3); o = np.zeros(A.n, np.float32)
    for sx in (1, -1): o = np.maximum(o, (((x * sx - .22) / .17) ** 2 + ((y - .07) / .17) ** 2 < 1) & (z > .15) & (z < .56 - .3 * np.abs(x)))
    return o.astype(np.float32)
def ust(x, y, z): return (y > .46 + .35 * np.maximum(z, 0)) | (z < -.5 + .2 * np.abs(y))
def bas_alev(A, sure):
    rg = np.random.default_rng(8)
    for i in range(34): u = rg.uniform(0, 1); b = rg.uniform(0, 1) ** 1.7; p = (rg.normal() * .20, .80 + .08 * math.sin(3 * u), .22 - 1.1 * u); dil(A, p, nrm((rg.normal() * .25, .6, -.7)), .03 + .10 * b, .5 + 2.3 * b, np.random.default_rng(300 + i), nrm((rg.normal() * .2 + .15, .55 + .5 * rg.uniform(), -.9)), rg.uniform(.12, .35), i * 1.3, sure, float(rg.uniform(.25, .5)) if rg.uniform() < .2 else 0, .1, cocuk=1)
def kemik(A):
    A.yol([(.3, 4.4, -.95), (.2, 5.6, -.8), (0, 7.0, -.6), (0, 8.3, -.45), (-.4, 8.75, .8), (-.95, 8.45, 1.8)], [.13] * 6, .05)
    for k in range(20): u = k / 19; y = 4.5 + 3.9 * u; A.elp((.28 * (1 - u), y, -.95 + .5 * u), (.22, .075, .2), .03)
    for sx in (1, -1):
        for k in range(7): y = 8.05 - k * .33; w = .85 + .25 * math.sin(math.pi * min(1, (k + 1.5) / 6)); dr = .34 + .06 * k; A.yol([(sx * .12, y, -.5), (sx * w, y - .05, -.3), (sx * w * .98, y - dr * .9, .2), (sx * w * .6, y - dr * 1.5, .64), (sx * (.15 + .1 * max(0, k - 3)), y - dr * 1.5, .78 - .05 * k)], [.045, .06, .065, .05, .02], .03)
    for S, E, W in ((SR, ER, WR), (SL, EL, WL)): S, E, W = V3(*S), V3(*E), V3(*W); A.yol([S, S * .5 + E * .5, E], [.17, .08, .14], .04); y = nrm(np.cross(E - S, W - E)) * .09; A.yol([E + y, E * .5 + W * .5 + y * 1.6, W + y], [.09, .055, .08], .03); A.yol([E - y, E * .5 + W * .5 - y * 1.6, W - y], [.09, .055, .08], .03)
def silah(G, L0=-7.4, L1=2.3, U=3.5):
    """sap + tek parça uzun yaprak uç. ince boyun, en geniş yer dipte, iğne gibi biter"""
    e = nrm(np.cross(KD, nrm(np.cross(KD, (0, 1, 0))))) * -1; t = np.cross(KD, e); C, W, I = [], [], []; N = 170; Lt = L1 + U
    for i in range(N + 1):
        s = L0 + (Lt - L0) * i / N; C.append(G + KD * s + e * .05 * math.sin((s - L0) / (Lt - L0) * math.pi)); v = (s - L1) / U
        if v < 0: r = .10 + .045 * yumusak(-.35, 0, v) - .05 * yumusak(L0 + 1.2, L0, s); W.append((r, r, r, 1)); I.append([.30, .27, .12, .1, .1, .1, .12, .27])
        else: g = .13 + .50 * yumusak(0, .20, v) * (1 - max(0, (v - .16) / .84) ** 1.25) - .13 * yumusak(.2, 1, v); g = max(g, 0) if v < .999 else 0; W.append((g, g, .13 * (1 - .8 * v) if v < .999 else 0, 0)); I.append([.95, .62, .20, .62, .95, .62, .20, .62])
    P, Q = kesitli(C, [e] * (N + 1), [t] * (N + 1), W); isi = np.array(I, np.float32).ravel()
    sirt = [(C[k] + e * W[k][1] * .9, C[k] - e * .4) for k in range(int(N * .45), int(N * .97))]
    return [(P, Q, isi)], sirt, KD, [(.10, .35), (.30, .6), (.52, 1.0), (.60, 1.5), (.66, 1.1), (.80, .7), (.92, .5)], 70
def kokler(rg, G):
    K = []
    for i in range(12): u = i / 11; K.append((V3(.1 + rg.normal() * .25, 8.7 - 3.4 * u, -1.0 - .3 * math.sin(3 * u)), nrm((rg.normal() * .25 + .25, .8, -.7)), rg.uniform(.16, .36), rg.uniform(2.4, 6.5) * (1.1 - .5 * u), int(rg.integers(1 << 30)), "b"))   # omurga boyunca arkaya savrulan yangın
    for E, W, n in ((EL, WL, 7), (ER, WR, 3)):
        for u in np.linspace(-.1, .5 if E is EL else .1, n): p = V3(*E) + (V3(*W) - V3(*E)) * u; K.append((p + V3(0, .1, -.15), nrm((.45, .7, -.6)), rg.uniform(.08, .2), rg.uniform(1.2, 3.4), int(rg.integers(1 << 30)), "b"))
    return K
OBEK = [(0.1, .8), (1.0, 1.05), (1.7, .55), (2.75, .9), (3.7, .6), (4.4, 1.1), (5.6, .75)]
KUTU = ((-7.5, -1.3, -6.0), (7.0, 14.5, 6.6)); ZKUTU = ((-6, 4, -3), (5, 11, 5))
KAM = {"tam": ((-6, -92, 3.0), (-6, 0, 26.5), 66, (1920, 1200)), "yuz": ((9, -48, 27), (-5, -8, 33.5), 32, (1600, 1200)), "el": ((6, -56, 20), (-7, -18, 27.5), 27, (1600, 1200))}
_e = nrm(np.cross(KD, nrm(np.cross(KD, (0, 1, 0))))) * -1; _t = np.cross(KD, _e); SILAH_KAM = (tuple(V3(*((KD * -.8 + _e * .4)[[0, 2, 1]] * V3(1, -1, 1) * OL))), tuple(V3(*((KD * -.8 + _e * .4 + _t * 21)[[0, 2, 1]] * V3(1, -1, 1) * OL))), -28)
