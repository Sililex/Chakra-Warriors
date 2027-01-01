"""Efsane yolları: kil kuş, kil ejder, kil bomba / mayın, dört iplikli maske, mühür çekirdeği, kurbağa midesi, yaşlı kurbağa.
+y ön, z yukarı. Köşe rengi kanal: R boşluk (ağız, göz, oyuk), G çizgi / desen, B çıkıntı."""
import sys, os, math
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, B); sys.path.insert(0, os.path.join(B, '..', 'katon'))
import numpy as np
from kgrup2 import Teknik, calistir
import heykel as H
AY = (-1., 1.)
def uc(x): return np.clip(x, 0, 1)
def yk(a, b, x): t = uc((x - a) / (b - a)); return t * t * (3 - 2 * t)
def Q(V): return np.stack([np.abs(V[:, 0]), V[:, 1], V[:, 2]], 1)
def ys(V, c, r): return np.linalg.norm((V - np.array(c)) / np.array(r), axis=1)
def bos(V): return np.zeros(len(V))


# ---------------------------------------------------------------- kil kuş: yassı sırtlı, kaşık gagalı, kuyruğu üç parmak izi gibi ayrık
def kus(P):
    d = H.elips(P, (0, -.10, 0), (.62, 1.12, .40))
    d = H.ekle(d, H.elips(P, (0, .92, .26), (.42, .50, .36)), .28)
    d = H.ekle(d, H.elips(P, (0, 1.42, .14), (.20, .42, .09)), .10)                                     # kaşık gaga
    d = H.ekle(d, H.elips(P, (0, 1.32, -.02), (.15, .30, .05)), .03)
    d = H.oy(d, H.elips(P, (0, -.20, .52), (.38, .52, .20)), .16)                                      # binici oturağı
    for s in AY:
        d = H.ekle(d, H.elips(P, (s * .52, .20, .10), (.26, .46, .20)), .18)                            # omuz
        d = H.oy(d, H.elips(P, (s * .37, 1.04, .36), (.10, .13, .13)), .03)
        d = H.ekle(d, H.elips(P, (s * .30, 1.02, .50), (.13, .22, .05)), .05)
        d = H.ekle(d, H.cubuk(P, [(s * .26, -.40, -.30), (s * .34, -.86, -.46), (s * .32, -1.20, -.40)], (.15, .10, .05)), .10)
    for i in (-1, 0, 1): d = H.ekle(d, H.elips(P, (i * .34, -1.42 - .12 * (i == 0), .08), (.16, .52, .05), H.don_z(-i * .34)), .12)
    return d
def r_kus(V):
    q = Q(V); x, y, z = q.T
    R = yk(1.25, .95, ys(q, (.37, 1.06, .36), (.11, .13, .13))); R = np.maximum(R, yk(.035, .015, np.abs(z - .06)) * yk(1.18, 1.26, y))
    G = yk(1.25, 1.05, ys(V, (0, -.20, .44), (.42, .56, .26))) * yk(.75, .95, ys(V, (0, -.20, .44), (.42, .56, .26)))
    G = np.maximum(G, yk(.05, .02, np.abs(y + 1.15 + .3 * x))); G = np.maximum(G, yk(.05, .02, np.abs(np.hypot(x, z + .1) - .30)) * yk(.55, .72, y) * yk(.95, .8, y))
    return np.stack([R, G, yk(.2, .42, z)], 1)
def kanat(L, w0, w1, kal, uclu):
    """kök başlangıçta, +x dışa; önde kalın yuvarlak, arkada yassı; uçta parmak izli dilimler"""
    def f(P):
        x = P[..., 0]; t = np.clip(x / L, 0, 1); w = w0 + (w1 - w0) * t; on = .10 * np.sin(t * 2.6)
        d = np.sqrt(((P[..., 1] - on + w * .45) / w) ** 2 + (P[..., 2] / (kal * (1 - .45 * t))) ** 2)
        d = (d - 1) * kal * .8; d = np.maximum(d, np.maximum(-x - .12, x - L))
        d = H.ekle(d, H.cubuk(P, [(-.05, .05, 0), (L * .5, .12 + w0 * .25, .02), (L * .98, on.max() * .4, 0)], (kal * 1.25, kal, kal * .6)), .08)
        if uclu:
            for i in range(4): d = H.ekle(d, H.elips(P, (L * (.62 + .13 * i), -w1 * (1.45 - .20 * i), 0), (.17, .50 - .05 * i, .055), H.don_z(.20 + .22 * i)), .07)
        else:
            for i in range(3): d = H.ekle(d, H.elips(P, (L * (.18 + .30 * i), -w0 * 1.35, 0), (.19, .34, .06)), .08)
        return d
    return f
def r_kanat(V):
    x, y, z = V.T; G = yk(.04, .015, np.abs(((x * 3.1) % 1) - .5) * .32) * yk(-.05, -.35, y); return np.stack([bos(V), G, yk(-.02, .08, y)], 1)


# ---------------------------------------------------------------- kil ejder: küt kürek başlı, sırtı kat kat, boynunda binici yuvası
def ejder(P):
    d = H.elips(P, (0, -.6, 0), (.95, 1.55, .78)); d = H.ekle(d, H.elips(P, (0, .75, .12), (.80, .85, .66)), .30)
    d = H.ekle(d, H.cubuk(P, [(0, 1.0, .20), (0, 1.75, .55), (0, 2.45, .72)], (.56, .44, .38)), .24)
    d = H.oy(d, H.elips(P, (0, 1.22, 1.00), (.36, .46, .34)), .14)                                       # oturak
    for s in AY:
        d = H.ekle(d, H.elips(P, (s * .82, .45, .22), (.34, .55, .28)), .20)
        for y, k in ((.55, 1.), (-1.25, 1.12)):
            d = H.ekle(d, H.cubuk(P, [(s * .62, y, -.35), (s * .98, y - .15, -.80), (s * .86, y - .62, -1.12)], (.32 * k, .22, .15)), .14)
            for j in (-1, 0, 1): d = H.ekle(d, H.elips(P, (s * (.86 + .13 * j), y - .82, -1.20), (.07, .20, .07)), .05)
    for i in range(6): d = H.ekle(d, H.elips(P, (0, .15 - .42 * i, .74 - .05 * (i - 1.5) ** 2 * .5), (.34 - .02 * i, .16, .13), None), .07)    # kat kat sırt
    for i in range(3): d = H.ekle(d, H.elips(P, (0, 1.72 + .32 * i, 1.00 + .12 * i), (.16, .12, .14)), .06)
    return d
def r_ejder(V):
    q = Q(V); x, y, z = q.T; G = yk(.05, .02, np.abs(((y * 1.55 + 9) % 1) - .5) * .64) * yk(-.05, -.35, z) * yk(1.4, .9, np.abs(y)); G = np.maximum(G, yk(1.22, 1.08, ys(V, (0, 1.22, .95), (.40, .50, .34))) * yk(.86, .98, ys(V, (0, 1.22, .95), (.40, .50, .34))))
    return np.stack([yk(.28, .18, np.hypot(x, z + .72)) * yk(.45, .3, np.abs(y + .6)), G, yk(.5, .8, z) * yk(.4, .2, x)], 1)
def ebas(P):   # boyun ucu başlangıçta
    d = H.elips(P, (0, .25, .12), (.44, .52, .36)); d = H.ekle(d, H.elips(P, (0, .92, .02), (.50, .52, .15)), .16)       # kürek burun
    for s in AY:
        d = H.ekle(d, H.elips(P, (s * .36, .32, .32), (.16, .26, .12)), .06); d = H.oy(d, H.elips(P, (s * .43, .44, .20), (.09, .13, .10)), .03)
        d = H.ekle(d, H.cubuk(P, [(s * .30, .00, .30), (s * .52, -.40, .50), (s * .50, -.80, .54)], (.13, .10, .06)), .06); d = H.oy(d, H.elips(P, (s * .17, 1.34, .13), (.06, .07, .04)), .02)
        for j in range(4): d = H.ekle(d, H.elips(P, (s * (.44 - .04 * j), .66 + .20 * j, -.12), (.055, .08, .09)), .02)
    return d
def r_ebas(V):
    q = Q(V); R = np.maximum(yk(1.25, .95, ys(q, (.43, .45, .20), (.10, .13, .10))), yk(1.3, 1., ys(q, (.17, 1.36, .13), (.07, .08, .05)))); R = np.maximum(R, yk(-.09, -.13, q[:, 2]) * yk(.36, .28, q[:, 0]) * yk(.4, .55, q[:, 1]))
    return np.stack([R, yk(.05, .02, np.abs(q[:, 1] - .62 + .4 * q[:, 0])) * (q[:, 2] > .05), yk(.2, .4, q[:, 2])], 1)
def ecene(P):
    d = H.elips(P, (0, .72, -.05), (.42, .60, .11)); d = H.ekle(d, H.elips(P, (0, .10, 0), (.32, .26, .16)), .12); d = H.oy(d, H.elips(P, (0, .78, .10), (.30, .48, .09)), .05)
    for s in AY:
        for j in range(3): d = H.ekle(d, H.elips(P, (s * (.37 - .05 * j), .72 + .20 * j, .06), (.05, .07, .09)), .02)
    return d
def ekuyruk(P):
    d = H.elips(P, (0, 0, 0), (.46, .30, .40)); return H.ekle(d, H.elips(P, (0, -.05, .40), (.12, .14, .14)), .07)
def bomba(P):
    d = H.elips(P, (0, 0, 0), (.20, .26, .19)); d = H.ekle(d, H.cubuk(P, [(0, -.18, .02), (0, -.38, .10), (.10, -.48, .20), (.18, -.40, .30)], (.10, .06, .05, .03)), .06)
    for a in range(4): t = a * math.pi / 2 + .4; d = H.ekle(d, H.elips(P, (math.cos(t) * .20, .06, math.sin(t) * .19), (.07, .12, .07)), .04)
    return d
def r_bomba(V): return np.stack([yk(.07, .04, np.hypot(V[:, 0], V[:, 2])) * (V[:, 1] > .1), yk(.03, .012, np.abs(V[:, 1] + .04)), yk(.05, .2, V[:, 2])], 1)
def mayin(P):
    d = H.elips(P, (0, 0, 0), (.42, .42, .22))
    for a in range(7): t = a * math.tau / 7; d = H.ekle(d, H.elips(P, (math.cos(t) * .44, math.sin(t) * .44, -.03), (.12, .12, .08)), .06)
    d = H.ekle(d, H.elips(P, (0, 0, .18), (.24, .22, .10)), .05); return H.oy(d, H.elips(P, (0, 0, .28), (.17, .10, .08)), .02)
def r_mayin(V): return np.stack([yk(1.2, .95, ys(V, (0, 0, .24), (.17, .10, .08))), yk(.04, .015, np.abs(np.hypot(V[:, 0], V[:, 1]) - .33)), yk(.1, .22, V[:, 2])], 1)


# ---------------------------------------------------------------- iplikli maskeler: aynı kabuk değil, dört ayrı yüz; önü +y
def kabuk(P, r, kal=.07, y0=0.):
    d = H.elips(P, (0, y0, 0), r); return np.maximum(np.maximum(d, -(d + kal)), -P[..., 1] + y0 - .02)
def m_katon(P):   # geniş ağızlı, alnı yarık fırın kapağı
    d = kabuk(P, (.52, .30, .56), .09)
    for s in AY:
        d = H.ekle(d, H.cubuk(P, [(s * .08, .30, .16), (s * .30, .27, .30), (s * .55, .08, .54)], (.05, .085, .02)), .05); d = H.oy(d, H.elips(P, (s * .23, .26, .13), (.14, .14, .055), H.don_y(-s * .35)), .02)
        d = H.ekle(d, H.elips(P, (s * .42, .12, -.12), (.12, .14, .20)), .06)
    d = H.ekle(d, H.elips(P, (0, .30, .02), (.07, .09, .14)), .05); return H.oy(d, H.elips(P, (0, .24, -.34), (.34, .30, .17)), .03)
def c_katon(P):
    d = H.elips(P, (0, .12, -.52), (.36, .20, .10)); d = H.oy(d, H.elips(P, (0, .14, -.44), (.27, .20, .08)), .03)
    for x in (-.24, 0, .24): d = H.ekle(d, H.elips(P, (x, .27, -.43), (.055, .045, .11)), .02)
    return d
def m_futon(P):   # uzun, dar; yanakları içeri çökük, yuvarlak üfleme ağzı
    d = kabuk(P, (.40, .27, .66), .08)
    for s in AY:
        d = H.oy(d, H.elips(P, (s * .34, .22, -.16), (.13, .16, .26)), .08); d = H.oy(d, H.elips(P, (s * .17, .24, .20), (.10, .14, .035), H.don_y(s * .25)), .02)
        for j in range(3): d = H.ekle(d, H.cubuk(P, [(s * .26, .20, .42 - .05 * j), (s * (.50 + .05 * j), .02, .52 - .20 * j), (s * (.70 + .04 * j), -.10, .42 - .22 * j)], (.05, .04, .015)), .03)
    d = H.ekle(d, H.elips(P, (0, .30, -.34), (.17, .12, .17)), .06); return H.oy(d, H.elips(P, (0, .34, -.34), (.095, .30, .095)), .02)
def m_raiton(P):   # köşeli; dişler arasında yarık, çift boynuzlu alın
    d = np.maximum(kabuk(P, (.50, .30, .58), .09), np.abs(P[..., 0]) + np.abs(P[..., 2]) * .55 - .62)
    for s in AY:
        d = H.ekle(d, H.cubuk(P, [(s * .16, .26, .30), (s * .26, .22, .58), (s * .18, .12, .84), (s * .34, .04, 1.04)], (.10, .08, .05, .012)), .04); d = H.oy(d, H.elips(P, (s * .22, .25, .10), (.15, .15, .05), H.don_y(-s * .55)), .015)
    d = H.oy(d, H.elips(P, (0, .24, -.24), (.34, .30, .055)), .02)
    for i in range(6): x = -.25 + .10 * i; d = np.minimum(d, H.cubuk(P, [(x, .235 - x * x * .8, -.17), (x, .25 - x * x * .8, -.245)], (.045, .006)))
    return d
def c_raiton(P):
    d = np.maximum(kabuk(P, (.48, .30, .58), .10), np.maximum(P[..., 2] + .30, np.abs(P[..., 0]) - .30))
    for i in range(5): x = -.20 + .10 * i; d = np.minimum(d, H.cubuk(P, [(x, .235 - x * x * .8, -.33), (x, .25 - x * x * .8, -.245)], (.045, .006)))
    return d
def m_suiton(P):   # yuvarlak yanaklı, dalga kaşlı
    d = kabuk(P, (.50, .30, .52), .09)
    for s in AY:
        d = H.ekle(d, H.cubuk(P, [(0, .30, .20), (s * .20, .27, .34), (s * .36, .18, .24), (s * .52, .06, .38), (s * .62, -.06, .30)], (.05, .075, .06, .05, .015)), .04); d = H.oy(d, H.elips(P, (s * .21, .25, .10), (.10, .14, .06)), .02); d = H.ekle(d, H.elips(P, (s * .32, .20, -.10), (.15, .12, .13)), .06)
    return H.oy(d, H.elips(P, (0, .24, -.30), (.25, .30, .11)), .03)
def c_suiton(P):  # kepçe çene: su birikir
    d = H.elips(P, (0, .20, -.46), (.38, .34, .20)); return H.oy(d, H.elips(P, (0, .22, -.36), (.30, .28, .17)), .03)
def r_maske(goz, agiz, cz):
    def f(V):
        q = Q(V); R = yk(1.25, .95, ys(q, *goz)); R = np.maximum(R, yk(1.15, .98, ys(q, *agiz))); R = np.maximum(R, yk(.03, -.02, V[:, 1])); x, z = q[:, 0], q[:, 2]
        if cz == 0: G = yk(.05, .025, np.abs(x - .34 - .10 * np.sin(z * 9))) * yk(.05, -.05, z); G = np.maximum(G, yk(.045, .02, x) * (z > .22))
        elif cz == 1: G = yk(.035, .015, np.abs(((z * 4.2 + 5) % 1) - .5) * .24) * yk(.18, .24, x) * (z < .1)
        elif cz == 2: G = yk(.05, .02, np.abs(x - .10 - .12 * np.abs(((z * 3 + 5) % 1) - .5) * 2)) * (z > .16)
        else: G = yk(.045, .02, np.abs(np.hypot(x - .32, z + .10) - .09)) * (V[:, 1] > .1); G = np.maximum(G, yk(.04, .02, np.abs(z - .44 - .03 * np.sin(x * 16))))
        return np.stack([R, G, yk(.24, .32, V[:, 1])], 1)
    return f
def r_cene(V): return np.stack([yk(.02, -.04, V[:, 1]), yk(.04, .015, np.abs(V[:, 2] + .52)), yk(.18, .28, V[:, 1])], 1)
def cekirdek(P):  # altı kollu düğüm
    d = H.elips(P, (0, 0, 0), (.10, .07, .10))
    for i in range(6): a = i * math.pi / 3; b = a + 1.0; d = H.ekle(d, H.cubuk(P, [(math.cos(a) * .05, 0, math.sin(a) * .05), (math.cos(a) * .15, .03, math.sin(a) * .15), (math.cos(b) * .13, -.03, math.sin(b) * .13)], (.035, .028, .018)), .02)
    return d


# ---------------------------------------------------------------- mide: katmanlı içbükey kas sırtları (iç yüzü -y... merkez +y'de)
def duvar(i):
    r = np.random.default_rng(7 + i); fz = r.uniform(0, 6, 6); ka = r.uniform(.75, 1.15, 6)
    def f(P):
        x, y, z = P[..., 0], P[..., 1], P[..., 2]; h = 3.4; t = np.clip(z / h, 0, 1); en = 1.30 * (1 - .42 * t ** 2.4) * (.92 + .08 * np.sin(z * 2.2 + i))
        ic = .9 * np.sin(t * math.pi * .55) ** 1.6 * 1.25; ic = ic + .22 * (x / 1.3) ** 2                    # tepede merkeze eğilir, yatayda içbükey
        d = np.abs(y - ic) - .20 * (1 - .55 * t) - .05
        for j in range(6): z0 = .25 + .54 * j + .10 * np.sin(x * 1.6 + fz[j]); d = H.ekle(d, np.sqrt((y - ic - .14) ** 2 + (z - z0) ** 2) - .19 * ka[j] * (1 - .35 * t), .14)
        return np.maximum(np.maximum(d, np.abs(x) - en), np.maximum(-z - .25, z - h)) if False else H.oy(np.maximum(d, np.maximum(-z - .25, z - h)), en - np.abs(x), .18)
    return f
def r_duvar(V):
    x, y, z = V.T; K = .5 + .5 * np.sin(z * math.tau / .54 + 1.6 + .6 * np.sin(x * 1.6)); return np.stack([yk(.35, .0, K) * yk(3.4, 2.6, z), yk(.05, .02, np.abs(x - .35 * np.sin(z * 2.4))) + yk(.04, .015, np.abs(x + .55 - .25 * np.sin(z * 1.9 + 1))), yk(.6, .95, K)], 1)


# ---------------------------------------------------------------- yaşlı kurbağa: omuzda bağdaş kuran, sırtı kambur; ağzı yana geniş
def yasli(P):
    d = H.elips(P, (0, -.02, .16), (.17, .17, .17)); d = H.ekle(d, H.elips(P, (0, .05, .36), (.19, .16, .12)), .06); d = H.ekle(d, H.elips(P, (0, .15, .33), (.16, .08, .06)), .04)
    for s in AY:
        d = H.ekle(d, H.elips(P, (s * .11, .08, .47), (.065, .065, .060)), .02); d = H.ekle(d, H.elips(P, (s * .17, .06, .07), (.10, .15, .06)), .04); d = H.ekle(d, H.cubuk(P, [(s * .15, .02, .25), (s * .22, .10, .15), (s * .14, .19, .10)], (.05, .04, .035)), .03)
        for j in (-1, 0, 1): d = H.ekle(d, H.elips(P, (s * .22 + j * .035, .22, .03), (.018, .045, .018)), .015)
        d = H.ekle(d, H.cubuk(P, [(s * .10, .13, .53), (s * .16, .10, .555), (s * .23, .03, .54)], (.022, .028, .008)), .01)    # kaş
    for x, y, z in ((.06, -.16, .24), (-.08, -.15, .16), (0, -.12, .32), (.11, -.12, .13), (-.10, -.08, .36)): d = H.ekle(d, H.elips(P, (x, y, z), (.032, .03, .032)), .02)
    return d
def r_yasli(V):
    q = Q(V); R = yk(.022, .008, np.abs(V[:, 2] - .335 - .25 * q[:, 0] ** 2 * 4)) * yk(.14, .17, V[:, 1]); R = np.maximum(R, yk(.030, .020, np.hypot(q[:, 0] - .115, (V[:, 2] - .475) * 2.4)) * (V[:, 1] > .125))
    G = yk(.08, .12, V[:, 1]) * yk(.30, .24, V[:, 2]) * yk(.15, .10, q[:, 0]); B = yk(.07, .058, np.linalg.norm(q - [.11, .085, .47], axis=1)) * (V[:, 1] > .10); return np.stack([R, G, B], 1)


def j_yol_hayvan():
    T = Teknik('yol_hayvan')
    def yap(ad, f, a, b, s, renk): V, F = H.ag(f, a, b, s); print(ad, len(V), len(F)); T.kati(ad, [(V, F, np.clip(renk(V), 0, 1))], 180)
    yap('kus', kus, (-1.0, -2.2, -.7), (1.0, 2.0, .8), .035, r_kus)
    yap('kus_kanat', kanat(1.25, .62, .55, .10, False), (-.3, -1.4, -.25), (1.45, .7, .25), .03, r_kanat); yap('kus_uc', kanat(1.35, .55, .24, .07, True), (-.25, -1.4, -.2), (1.65, .6, .2), .028, r_kanat)
    yap('ejder', ejder, (-1.6, -2.4, -1.5), (1.6, 3.0, 1.6), .055, r_ejder); yap('ejder_bas', ebas, (-.8, -1.0, -.4), (.8, 1.6, .8), .036, r_ebas); yap('ejder_cene', ecene, (-.6, -.3, -.3), (.6, 1.5, .3), .034, lambda V: np.stack([yk(0, .05, V[:, 2]) * yk(.33, .25, np.abs(V[:, 0])) * yk(.3, .45, V[:, 1]), bos(V), bos(V)], 1))
    yap('ejder_kanat', kanat(2.3, 1.0, .85, .15, False), (-.4, -2.0, -.35), (2.6, 1.0, .35), .05, r_kanat); yap('ejder_uc', kanat(2.5, .85, .35, .10, True), (-.4, -1.9, -.3), (2.9, .8, .3), .045, r_kanat)
    yap('ejder_kuyruk', ekuyruk, (-.6, -.5, -.6), (.6, .5, .7), .045, lambda V: np.stack([bos(V), yk(.05, .02, np.abs(V[:, 1] - .16)), yk(.25, .45, V[:, 2])], 1))
    yap('bomba', bomba, (-.4, -.65, -.4), (.4, .4, .5), .022, r_bomba); yap('mayin', mayin, (-.7, -.7, -.35), (.7, .7, .45), .03, r_mayin)
    G = {'katon': ((.23, .27, .13), (.15, .15, .065)), 'futon': ((.17, .25, .20), (.11, .15, .05)), 'raiton': ((.22, .26, .10), (.15, .15, .06)), 'suiton': ((.21, .26, .10), (.11, .15, .07))}
    Z = {'katon': ((0, .2, -.34), (.34, .30, .17)), 'futon': ((0, .30, -.34), (.10, .25, .10)), 'raiton': ((0, .18, -.24), (.33, .20, .055)), 'suiton': ((0, .2, -.30), (.25, .30, .11))}
    for i, (ad, f) in enumerate((('katon', m_katon), ('futon', m_futon), ('raiton', m_raiton), ('suiton', m_suiton))): yap('maske_' + ad, f, (-.85, -.25, -.8), (.85, .55, 1.15), .022, r_maske(G[ad], Z[ad], i))
    for ad, f in (('katon', c_katon), ('raiton', c_raiton), ('suiton', c_suiton)): yap('cene_' + ad, f, (-.5, -.2, -.8), (.5, .65, -.1), .020, r_cene)
    yap('cekirdek', cekirdek, (-.22, -.12, -.22), (.22, .12, .22), .010, lambda V: np.stack([bos(V), yk(.03, .015, np.hypot(V[:, 0], V[:, 2])), yk(.02, .05, np.abs(V[:, 1]))], 1))
    for i in range(3): yap('duvar%d' % i, duvar(i), (-1.6, -.6, -.5), (1.6, 2.3, 3.7), .065, r_duvar)
    yap('yasli', yasli, (-.36, -.26, -.05), (.36, .34, .66), .0125, r_yasli); T.bitir()


if __name__ == '__main__': calistir(globals())
