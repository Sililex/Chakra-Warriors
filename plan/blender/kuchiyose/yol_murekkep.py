"""Efsane yolları, mürekkep: kaplan, yeleli baş, binek kuş, ejder başı, dev bekçi, ahtapot vantuzu.
+y ön, z yukarı. Kanal: R kağıt boşluğu (göz, ağız), G kuru fırça boşluğu, B ıslak kabarık boya."""
import sys, os, math
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, B); sys.path.insert(0, os.path.join(B, '..', 'katon'))
import numpy as np
from kgrup2 import Teknik, calistir
import heykel as H
AY = (-1., 1.)
def uc(x): return np.clip(x, 0, 1)
def yk(a, b, x): t = uc((x - a) / (b - a)); return t * t * (3 - 2 * t)
def ys(V, c, r): return np.linalg.norm((np.stack([np.abs(V[:, 0]), V[:, 1], V[:, 2]], 1) - np.array(c)) / np.array(r), axis=1)
def bos(V): return np.zeros(len(V))
def kuru(enine, boyuna, sik=9., esik=.62, f=0.):
    """fırça kılı: enine sık, boyuna uzun ve kesik beyaz boşluklar"""
    k = np.sin(enine * sik * 2.1 + f) * .5 + np.sin(enine * sik * 4.7 + 1.3 * f + 1) * .5
    b = np.sin(boyuna * 3.1 + 2.2 * np.sin(enine * sik * .9 + f)) * .5 + .5
    return yk(esik, esik + .14, k * .5 + b * .62)


# ---------------------------------------------------------------- kaplan
def k_govde(P):
    d = H.elips(P, (0, .50, .02), (.29, .46, .35)); d = H.ekle(d, H.elips(P, (0, 0, .05), (.205, .60, .235)), .16); d = H.ekle(d, H.elips(P, (0, -.55, .03), (.25, .40, .30)), .18)
    for s in AY:
        d = H.ekle(d, H.elips(P, (s * .15, .56, .24), (.12, .22, .17)), .08); d = H.ekle(d, H.elips(P, (s * .17, -.60, .10), (.13, .26, .23)), .08)
    d = H.ekle(d, H.cubuk(P, [(0, .74, .10), (0, 1.06, .25)], (.24, .185)), .14)
    return H.ekle(d, H.cubuk(P, [(0, -.86, .16), (0, -1.02, .20)], (.10, .06)), .08)
def r_kgovde(V):   # yandan inen, sırtta kalın karında sivri çizgiler
    x, y, z = V.T; a = np.abs(x); f = y * 3.3 + .45 * np.sin(z * 7 + y * 3.1) + a * 1.6 + .35 * np.sin(y * 5.3); s = np.abs((f % 1) - .5) * 2; no = .5 + .5 * np.sin(np.floor(f) * 2.7 + 1)
    en = .10 + .20 * no; G = yk(en + .08, en, s) * yk(-.16 + .14 * no, .02 + .14 * no, z) * yk(.40, .27, z) * yk(1.0, .85, y); return np.stack([bos(V), np.maximum(G * .95, yk(-.20, -.27, z)), yk(.22, .34, z) * (1 - G)], 1)
def k_bas(P):   # boyun ucu başlangıçta
    d = H.elips(P, (0, .10, .05), (.225, .23, .205)); d = H.ekle(d, H.elips(P, (0, .33, .00), (.125, .16, .095)), .07); d = H.ekle(d, H.elips(P, (0, .46, .055), (.055, .04, .035)), .02)
    for s in AY:
        d = H.ekle(d, H.elips(P, (s * .165, -.01, .235), (.075, .040, .095)), .03); d = H.oy(d, H.elips(P, (s * .165, .04, .245), (.045, .035, .060)), .015)
        d = H.ekle(d, H.elips(P, (s * .10, .25, .155), (.085, .09, .030), H.don_y(s * .35)), .025); d = H.oy(d, H.elips(P, (s * .115, .295, .100), (.050, .06, .030), H.don_y(s * .35)), .012)
        for j in range(3): d = H.ekle(d, H.cubuk(P, [(s * .17, .08 - .04 * j, .02 - .07 * j), (s * .29, -.04 - .06 * j, -.05 - .07 * j), (s * .36, -.17 - .06 * j, -.07 - .06 * j)], (.065, .045, .006)), .03)
        d = np.minimum(d, H.cubuk(P, [(s * .075, .43, -.05), (s * .078, .45, -.17)], (.022, .003)))
    return H.oy(d, H.elips(P, (0, .34, -.115), (.085, .15, .045)), .015)
def r_kbas(V):
    x, y, z = np.abs(V[:, 0]), V[:, 1], V[:, 2]; R = yk(1.25, 1., ys(V, (.115, .30, .100), (.05, .06, .03))); R = np.maximum(R, yk(-.045, -.075, z) * yk(.095, .08, x) * (y > .26)); R = np.maximum(R, (z < -.055) * (y > .41) * 1.)
    G = yk(.028, .012, np.abs(np.abs(x - .045) - .02 - .05 * np.abs(z - .2))) * (z > .14) * (y > .0); G = np.maximum(G, yk(.020, .009, np.abs(((z * 9 - x * 5) % 1) - .5) * .11) * yk(.15, .19, x) * (y < .22)); return np.stack([R, G, yk(.14, .2, z) * yk(.18, .26, y)], 1)
def k_cene(P):
    d = H.elips(P, (0, .20, -.02), (.085, .17, .045)); d = H.oy(d, H.elips(P, (0, .23, .025), (.055, .13, .035)), .012)
    for s in AY: d = np.minimum(d, H.cubuk(P, [(s * .055, .32, .0), (s * .057, .335, .085)], (.018, .003)))
    return d
def bacak(yol, R, pati, on):
    def f(P):
        d = H.cubuk(P, yol, R)
        if on is not None: d = H.ekle(d, H.elips(P, on[0], on[1]), .08)
        if pati is not None:
            c = np.array(pati, float); d = H.ekle(d, H.elips(P, c, (.095, .14, .065)), .05)
            for j in (-1, 0, 1): d = H.ekle(d, H.elips(P, c + (j * .058, .10, -.01), (.032, .06, .045)), .015); d = np.minimum(d, H.cubuk(P, [c + (j * .060, .15, .005), c + (j * .064, .215, -.035)], (.016, .002)))
        return d
    return f
def r_bacak(V): x, y, z = V.T; return np.stack([bos(V), yk(.24, .13, np.abs(((z * 4.1 + 2.4 * np.abs(x) + .4 * y) % 1) - .5) * 2) * yk(-.42, -.30, z) * yk(-.02, -.12, z) * yk(.03, -.03, y), yk(.04, .09, y)], 1)
def a_bas(P):   # yeleli baş: geriye savrulan kalın fırça dilimleri
    d = k_bas(P)
    for h, (n, r, g, u) in enumerate(((11, .20, .0, .40), (13, .27, -.12, .52), (11, .25, -.26, .60))):
        for i in range(n):
            a = math.tau * (i + .5 * (h % 2)) / n + .1 * math.sin(i * 5.); c, s = math.cos(a), math.sin(a); u2 = u * (1 + .22 * math.sin(i * 2.7 + h))
            d = H.ekle(d, H.cubuk(P, [(c * r * .8, g + .06, .04 + s * r * .8), (c * (r + u2 * .45), g - .10, .05 + s * (r + u2 * .45)), (c * (r + u2 * .72), g - .10 - u2 * .62, .10 + s * (r + u2 * .62))], (.085, .062, .005)), .025)
    return d
def r_abas(V):
    r = r_kbas(V); x, y, z = V.T; ro = np.hypot(x, z - .04); a = np.arctan2(z - .04, x); m = yk(.24, .30, ro); r[:, 0] *= 1 - m; r[:, 1] = r[:, 1] * (1 - m) + m * kuru(a, ro * 4 - y * 3, 7., .66); r[:, 2] = np.maximum(r[:, 2] * (1 - m), 0); return r


# ---------------------------------------------------------------- binek kuş: turna boyunlu, iki uzun kuyruk teli
def t_govde(P):
    d = H.elips(P, (0, -.05, 0), (.42, .98, .34)); d = H.ekle(d, H.elips(P, (0, .52, -.03), (.38, .48, .42)), .18)
    d = H.ekle(d, H.cubuk(P, [(0, .82, .10), (0, 1.20, .34), (0, 1.46, .62), (0, 1.62, .74)], (.27, .17, .125, .12)), .14); d = H.ekle(d, H.elips(P, (0, 1.70, .76), (.13, .19, .12)), .04)
    d = H.ekle(d, H.cubuk(P, [(0, 1.84, .76), (0, 2.12, .71), (0, 2.26, .60)], (.070, .042, .006)), .03); d = H.oy(d, H.elips(P, (0, -.02, .42), (.30, .42, .15)), .10)
    for j, (u, h) in enumerate(((.62, .30), (.50, .12), (.36, .40))): d = H.ekle(d, H.cubuk(P, [(0, 1.60, .84), (0, 1.60 - u * .5, .92 + h * .5), (0, 1.60 - u, .92 + h * .6)], (.045, .035, .004)), .02)
    for s in AY: d = H.oy(d, H.elips(P, (s * .115, 1.76, .79), (.030, .045, .026)), .01); d = H.ekle(d, H.cubuk(P, [(s * .16, -.45, -.26), (s * .18, -.95, -.34), (s * .16, -1.35, -.28)], (.08, .045, .02)), .06)
    for i in (-2, -1, 0, 1, 2): L = .82 - .10 * abs(i); d = H.ekle(d, H.elips(P, (i * .20, -1.35 - (.25 if abs(i) == 1 else 0), .06 - .02 * abs(i)), (.105, L, .035), H.don_z(-i * .17)), .06)
    return d
def r_tgovde(V):
    x, y, z = V.T; R = yk(1.3, 1., ys(V, (.118, 1.76, .79), (.035, .045, .028)))
    G = np.maximum(kuru(x, y, 14., .66) * yk(-.75, -1.0, y), yk(.40, .26, np.abs(((y * 3.4 + 2.2 * np.abs(x)) % 1) - .5) * 2) * yk(-.05, -.22, z) * yk(.95, .75, y) * yk(-.7, -.5, y)); G = np.maximum(G, yk(.35, .24, np.abs(((y * 5.) % 1) - .5) * 2) * yk(.95, 1.1, y) * yk(1.55, 1.45, y) * (np.abs(x) > .04))
    return np.stack([R, G, yk(.2, .34, z) * yk(1.0, .8, y)], 1)
def t_kanat(L, w0, w1, kal, tuy):
    def f(P):
        x = P[..., 0]; t = np.clip(x / L, 0, 1); w = w0 + (w1 - w0) * t; d = (np.sqrt(((P[..., 1] + w * .40 - .10 * np.sin(t * 2.6)) / w) ** 2 + (P[..., 2] / (kal * (1 - .5 * t))) ** 2) - 1) * kal * .8
        d = np.maximum(d, np.maximum(-x - .12, x - L)); d = H.ekle(d, H.cubuk(P, [(-.05, .05, 0), (L * .5, .20, .02), (L, .06, 0)], (kal * 1.4, kal * 1.1, kal * .5)), .06)
        for x0, uz, en, a in tuy: d = H.ekle(d, H.elips(P, (x0 + math.sin(a) * uz * .7, -w1 * .7 - math.cos(a) * uz * .7, 0), (en, uz, .028), H.don_z(a)), .035)
        return d
    return f
def r_tkanat(V): x, y, z = V.T; return np.stack([bos(V), kuru(x, y, 9., .60) * yk(-.10, -.45, y), yk(.02, .12, y)], 1)


# ---------------------------------------------------------------- ejder: başı uzun, boynuzu geriye çatallı; gövde oyunda akar
def e_bas(P):
    d = H.elips(P, (0, .28, .05), (.28, .40, .25)); d = H.ekle(d, H.elips(P, (0, .82, .00), (.185, .42, .125)), .12); d = H.ekle(d, H.elips(P, (0, 1.16, .06), (.15, .11, .09)), .05); d = H.ekle(d, H.cubuk(P, [(0, -.35, .0), (0, .1, .03)], (.24, .25)), .10)
    for s in AY:
        d = H.ekle(d, H.elips(P, (s * .085, 1.20, .11), (.06, .07, .05)), .03); d = H.oy(d, H.elips(P, (s * .095, 1.27, .11), (.028, .05, .022)), .01)
        d = H.ekle(d, H.cubuk(P, [(s * .06, .72, .17), (s * .17, .48, .27), (s * .30, .22, .36), (s * .36, .05, .46)], (.055, .075, .06, .006)), .04); d = H.oy(d, H.elips(P, (s * .205, .52, .13), (.055, .10, .050), H.don_y(s * .4)), .018)
        d = H.ekle(d, H.cubuk(P, [(s * .12, .16, .24), (s * .22, -.18, .48), (s * .20, -.60, .62), (s * .33, -1.02, .82)], (.070, .055, .038, .005)), .03); d = H.ekle(d, H.cubuk(P, [(s * .21, -.38, .55), (s * .36, -.58, .74), (s * .40, -.72, .92)], (.036, .026, .004)), .02)
        for j in range(4): d = H.ekle(d, H.cubuk(P, [(s * .22, .20 - .06 * j, .06 - .10 * j), (s * .42, -.05 - .10 * j, .04 - .13 * j), (s * .52, -.42 - .12 * j, .10 - .12 * j)], (.080, .055, .005)), .03)
        for j in range(5): y = 1.18 - .13 * j; d = np.minimum(d, H.cubuk(P, [(s * (.115 + .012 * j), y, -.06), (s * (.120 + .012 * j), y + .01, -.17 - (.07 if j == 0 else 0))], (.026, .003)))
    return H.oy(d, H.elips(P, (0, .88, -.12), (.10, .34, .05)), .02)
def r_ebas(V):
    x, y, z = np.abs(V[:, 0]), V[:, 1], V[:, 2]; R = yk(1.25, 1., ys(V, (.215, .52, .13), (.055, .10, .05))); R = np.maximum(R, (z < -.085) * (y > .60) * yk(.17, .15, x))
    G = kuru(x + z * .6, y, 10., .70) * yk(.30, .10, y); G = np.maximum(G, yk(.35, .22, np.abs(((y * 6.5) % 1) - .5) * 2) * yk(.10, .06, x) * (z > .08) * (y > .55)); return np.stack([R, G, yk(.24, .34, z) * (y > 0)], 1)
def e_cene(P):
    d = H.elips(P, (0, .46, -.02), (.145, .48, .055)); d = H.oy(d, H.elips(P, (0, .52, .04), (.10, .40, .05)), .015)
    for s in AY:
        for j in range(4): d = np.minimum(d, H.cubuk(P, [(s * (.085 + .014 * j), .84 - .14 * j, .0), (s * (.088 + .014 * j), .85 - .14 * j, .12 + (.05 if j == 0 else 0))], (.024, .003)))
    for x0, u in ((-.07, .34), (0, .46), (.07, .32)): d = H.ekle(d, H.cubuk(P, [(x0, .80, -.05), (x0 * 1.6, .74, -.05 - u * .5), (x0 * 1.2, .52, -.05 - u)], (.045, .032, .004)), .02)
    return d
def e_sirt(P): return H.cubuk(P * np.array([2.6, 1, 1]), [(0, .06, -.04), (0, -.10, .20), (0, -.42, .42)], (.13, .085, .006)) * .55
def e_pence(P):
    d = H.cubuk(P, [(0, 0, 0), (0, -.20, -.22), (0, .06, -.48)], (.12, .075, .055))
    for a in (-.7, 0, .7, 2.9): d = H.ekle(d, H.cubuk(P, [(0, .06, -.48), (math.sin(a) * .15, .06 + math.cos(a) * .15, -.50), (math.sin(a) * .22, .06 + math.cos(a) * .22, -.62)], (.045, .036, .003)), .02)
    return d


# ---------------------------------------------------------------- dev bekçi: tapınak kapısı duruşlu, geniş omuzlu; eklemlerde fırça boşluğu
def d_govde(P):   # bel başlangıçta
    d = H.elips(P, (0, .02, .22), (.50, .36, .40)); d = H.ekle(d, H.elips(P, (0, .02, .86), (.66, .40, .46)), .20); d = H.ekle(d, H.elips(P, (0, .20, .20), (.36, .26, .30)), .10); d = H.ekle(d, H.cubuk(P, [(0, -.02, 1.2), (0, .02, 1.46)], (.24, .20)), .10)
    for s in AY:
        d = H.ekle(d, H.elips(P, (s * .30, .30, .92), (.29, .15, .20)), .06); d = H.ekle(d, H.elips(P, (s * .72, -.02, 1.10), (.27, .29, .27)), .10); d = H.ekle(d, H.elips(P, (s * .34, -.04, 1.26), (.26, .18, .14)), .08)
        for j in range(3): d = H.ekle(d, H.elips(P, (s * .13, .36 - .02 * j, .50 - .17 * j), (.12, .08, .075)), .03)
    for k in range(9): a = math.tau * k / 9 + .2; d = H.ekle(d, H.elips(P, (math.cos(a) * .47, math.sin(a) * .35, -.10), (.20, .16, .26)), .06)        # kuşak ve sarkan kumaş
    for a in AY: d = H.ekle(d, H.cubuk(P * np.array([1, .8, 1]), [(a * .62, -.30, 1.20), (a * 1.02, -.40, 1.55), (a * 1.10, -.44, 1.95), (a * .86, -.46, 2.30), (a * .42, -.46, 2.50), (a * -.02, -.46, 2.56)], (.10, .085, .080, .075, .070, .066)), .05); d = H.ekle(d, H.cubuk(P, [(a * .95, -.36, 1.40), (a * 1.18, -.50, .95), (a * 1.05, -.55, .45), (a * 1.25, -.62, .0)], (.07, .075, .060, .005)), .04)        # başın ardında halka olan göksel kuşak
    return d
def r_dgovde(V):
    x, y, z = V.T; a = np.abs(x); G = kuru(a, z, 8., .70) * (y < .12); G = np.maximum(G, yk(.045, .022, np.abs(np.hypot(a - .62, z - 1.02) - .33)) * (a < .8) * (a > .28)); G = np.maximum(G, yk(.030, .014, a) * (z < .72) * (z > .16) * (y > 0)); G = np.maximum(G, yk(.032, .015, np.abs(z - .73 + .10 * np.abs(a - .28))) * (a < .55) * (y > .1)); G = np.maximum(G, yk(.035, .018, np.abs(z - .10)) * 1.); return np.stack([bos(V), G, yk(.36, .44, y) + yk(1.18, 1.3, z) * (y > -.3)], 1)
def d_bas(P):   # öfkeli bekçi: çatık kaş, açık ağız, tepede topuz
    d = H.elips(P, (0, .02, .20), (.24, .25, .28)); d = H.ekle(d, H.elips(P, (0, .12, .04), (.19, .17, .15)), .06); d = H.ekle(d, H.elips(P, (0, .27, .16), (.055, .07, .07)), .03); d = H.ekle(d, H.elips(P, (0, -.02, .56), (.11, .11, .13)), .03); d = H.ekle(d, H.elips(P, (0, -.02, .46), (.14, .14, .035)), .02)
    for s in AY:
        d = H.ekle(d, H.cubuk(P, [(s * .03, .27, .245), (s * .13, .25, .32), (s * .25, .12, .40)], (.045, .055, .008)), .025); d = H.oy(d, H.elips(P, (s * .10, .245, .225), (.055, .06, .032), H.don_y(-s * .3)), .012); d = H.ekle(d, H.elips(P, (s * .245, .0, .16), (.035, .06, .10)), .02)
        d = H.ekle(d, H.cubuk(P, [(s * .14, .18, -.04), (s * .20, .14, -.18), (s * .12, .16, -.32)], (.06, .045, .004)), .03)
    d = H.oy(d, H.elips(P, (0, .28, .045), (.095, .09, .055)), .015); return H.ekle(d, H.cubuk(P, [(0, .24, -.06), (0, .24, -.22), (.05, .20, -.42)], (.06, .045, .004)), .03)
def r_dbas(V):
    x, y, z = np.abs(V[:, 0]), V[:, 1], V[:, 2]; R = np.maximum(yk(1.25, 1., ys(V, (.10, .25, .225), (.055, .06, .032))), yk(1.15, .98, ys(V, (0, .28, .045), (.095, .10, .055)))); return np.stack([R, np.maximum(kuru(V[:, 0], z, 13., .66) * (z > .40), yk(.02, .01, np.abs(z - .38 + x * .3)) * (y > .05)), yk(.24, .30, y)], 1)
def d_uzuv(L, r0, r1, kas):
    def f(P):
        d = H.cubuk(P, [(0, 0, 0), (0, 0, -L)], (r0, r1))
        for c, r in kas: d = H.ekle(d, H.elips(P, c, r), .06)
        return d
    return f
def d_onkol(P):
    d = d_uzuv(.80, .17, .13, [((0, .02, -.24), (.20, .20, .28)), ((0, 0, -.72), (.17, .17, .07))])(P); d = H.ekle(d, H.elips(P, (0, .02, -.98), (.20, .21, .19)), .05)
    for j in range(4): d = H.ekle(d, H.elips(P, (-.135 + .09 * j, .16, -1.04), (.050, .085, .10)), .015)
    return H.ekle(d, H.cubuk(P, [(-.17, .04, -.90), (-.13, .22, -.94), (.0, .27, -.95)], (.065, .055, .045)), .015)
def d_baldir(P):
    d = d_uzuv(.80, .19, .12, [((0, -.07, -.28), (.18, .19, .28))])(P); d = H.ekle(d, H.elips(P, (0, .14, -.90), (.17, .34, .10)), .08)
    for j in range(4): d = H.ekle(d, H.elips(P, (-.12 + .08 * j, .46, -.94), (.045, .07, .055)), .012)
    return d
def r_uzuv(L):
    def f(V): x, y, z = V.T; G = kuru(np.arctan2(x, y) * .35, z, 9., .70); G = np.maximum(G, yk(.045, .02, np.abs(z + .03 + .03 * np.sin(np.arctan2(x, y) * 3)))); return np.stack([bos(V), G, yk(.12, .2, y)], 1)
    return f
def vantuz(P):   # ağzı +z'ye bakan kadeh; dudağı kalın, ortası çukur
    a = np.arctan2(P[..., 1], P[..., 0]); ro = np.hypot(P[..., 0], P[..., 1]) * (1 + .05 * np.sin(a * 5 + 1)); d = np.sqrt((ro - .34) ** 2 + ((P[..., 2] - .20) * 1.0) ** 2) - .125
    d = H.ekle(d, H.elips(P, (0, 0, .0), (.36, .36, .20)), .10); return H.oy(d, H.elips(P, (0, 0, .30), (.20, .20, .22)), .05)
def r_vantuz(V): ro = np.hypot(V[:, 0], V[:, 1]); return np.stack([yk(.22, .14, ro) * (V[:, 2] > .02), yk(.06, .03, np.abs(ro - .25)) * (V[:, 2] > .1), yk(.24, .30, V[:, 2])], 1)


def j_yol_murekkep():
    T = Teknik('yol_murekkep')
    def yap(ad, f, a, b, s, renk): V, F = H.ag(f, a, b, s); print(ad, len(V), len(F)); T.kati(ad, [(V, F, np.clip(renk(V), 0, 1))], 180)
    yap('kap_govde', k_govde, (-.5, -1.2, -.5), (.5, 1.35, .6), .026, r_kgovde); yap('kap_bas', k_bas, (-.5, -.5, -.35), (.5, .6, .45), .0155, r_kbas); yap('kap_cene', k_cene, (-.2, -.1, -.15), (.2, .5, .18), .0125, lambda V: np.stack([yk(.005, .03, V[:, 2]), bos(V), bos(V)], 1))
    b0, b1 = (-.28, -.45, -.62), (.28, .40, .30)
    yap('kap_on', bacak([(0, 0, 0), (0, -.07, -.40)], (.125, .080), None, ((0, 0, -.08), (.12, .16, .20))), b0, b1, .0185, r_bacak); yap('kap_on2', bacak([(0, 0, 0), (0, .03, -.36)], (.080, .058), (0, .07, -.42), None), b0, b1, .0165, r_bacak)
    yap('kap_ar', bacak([(0, 0, 0), (0, .12, -.38)], (.13, .078), None, ((0, .01, -.12), (.125, .20, .25))), b0, b1, .0185, r_bacak); yap('kap_ar2', bacak([(0, 0, 0), (0, -.24, -.22), (0, -.16, -.42)], (.078, .052, .050), (0, -.08, -.46), None), b0, b1, .0165, r_bacak)
    yap('aslan_bas', a_bas, (-1., -1.1, -.9), (1., .6, 1.), .026, r_abas)
    yap('tori_govde', t_govde, (-1., -2.6, -.6), (1., 2.4, 1.4), .034, r_tgovde)
    yap('tori_kanat', t_kanat(1.45, .55, .46, .085, [(.18, .46, .17, 0), (.55, .52, .17, .04), (.92, .56, .16, .09), (1.26, .58, .15, .15)]), (-.3, -1.9, -.22), (1.8, .6, .22), .026, r_tkanat)
    yap('tori_uc', t_kanat(1.35, .44, .16, .060, [(.12, .66, .14, .20), (.40, .74, .13, .34), (.68, .80, .12, .52), (.94, .82, .11, .74), (1.16, .78, .095, .98)]), (-.3, -1.7, -.18), (2.8, .5, .18), .025, r_tkanat)
    yap('ryu_bas', e_bas, (-.8, -1.2, -.8), (.8, 1.45, 1.05), .028, r_ebas); yap('ryu_cene', e_cene, (-.3, -.1, -.6), (.3, 1.05, .25), .018, lambda V: np.stack([yk(.0, .03, V[:, 2]) * yk(.15, .3, V[:, 1]), bos(V), bos(V)], 1))
    yap('ryu_sirt', e_sirt, (-.12, -.55, -.25), (.12, .3, .55), .016, lambda V: np.stack([bos(V), kuru(V[:, 2] * .55 + V[:, 1] * .8, V[:, 1] - V[:, 2], 16., .74), bos(V)], 1)); yap('ryu_pence', e_pence, (-.35, -.45, -.75), (.35, .45, .2), .017, r_bacak)
    yap('dev_govde', d_govde, (-1.35, -1.2, -.5), (1.35, .75, 2.65), .045, r_dgovde); yap('dev_bas', d_bas, (-.4, -.4, -.55), (.4, .5, .8), .021, r_dbas)
    yap('dev_ustkol', d_uzuv(.72, .21, .16, [((0, .05, -.30), (.21, .22, .25))]), (-.4, -.4, -1.), (.4, .45, .35), .028, r_uzuv(.72)); yap('dev_onkol', d_onkol, (-.4, -.4, -1.35), (.4, .45, .3), .026, r_uzuv(.8))
    yap('dev_but', d_uzuv(.78, .27, .19, [((0, .04, -.28), (.29, .30, .34))]), (-.45, -.45, -1.1), (.45, .5, .4), .031, r_uzuv(.78)); yap('dev_baldir', d_baldir, (-.4, -.45, -1.15), (.4, .7, .3), .027, r_uzuv(.8))
    yap('vantuz', vantuz, (-.55, -.55, -.3), (.55, .55, .45), .042, r_vantuz); T.bitir()


if __name__ == '__main__': calistir(globals())
