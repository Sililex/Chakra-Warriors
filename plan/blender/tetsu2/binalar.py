"""Tetsu no Kuni (refs/tetsu): samuray kalesi; koyu tas kaide, ak siva + kara kereste, karla kapli cok kademeli catilar, zirve salonu, uc kafali karli dev kayalar (Uc Kurt)."""
import sys, os; U = os.path.dirname(os.path.abspath(__file__)); UB = os.path.dirname(U); sys.path[:0] = [os.path.join(UB, "suna2"), os.path.join(UB, "ortak_ev")]
import kit; kit.TEX = os.path.join(U, "tex")
from ahsap import *
from kit import RUZGAR
B.clear(); DAM = {}; bina = kayit(B)
AK, KA, TS, TSK, CT, KAR = h('#c9c8c6'), h('#3a3536'), h('#70727a'), h('#5c5e66'), h('#3c4250'), h('#dfe6ee')


def tasal(g, x0, x1, y0, y1, b, p=1.2): P = lambda q, z: [(x0 - q, y0 - q, z), (x1 + q, y0 - q, z), (x1 + q, y1 + q, z), (x0 - q, y1 + q, z)]; A, C = P(p, -2.), P(.2, b); N = [(0, -1), (1, 0), (0, 1), (-1, 0)]; [g.duz([A[i], A[(i + 1) % 4], C[(i + 1) % 4], C[i]], BETON, TS, (*N[i], .3)) for i in range(4)]; g.duz(C, BETON, KAR, (0, 0, 1))


@bina('ev_a', 10, 8, (0, 5), 2)
def _(g): tasal(g, -5.4, 5.4, .8, 9., .7, .5); z = katman(g, -5, 5, 1., 8.8, .7, 3.3, AK, (3, 2, 3, 2), True, KA, alt_ahsap=1.1); cati(g, -5, 5, 1., 8.8, z, 3.4, 1.3, CT, 'besik', .6)


@bina('ev_b', 13, 7, (0, 5), 3)
def _(g): tasal(g, -4.6, 4.6, .8, 8.6, .7, .5); z = katman(g, -4.4, 4.4, 1., 8.4, .7, 3.2, AK, (2, 2, 2, 2), True, KA, alt_ahsap=1.1); sundurma(g, -4.4, 4.4, 1., 8.4, z + .1, .7, 1.3, CT, (0, 1, 2, 3), .6); z = katman(g, -3.8, 3.8, 1.6, 7.8, z, 2.9, AK, (2, 2, 2, 2), False, KA); cati(g, -3.8, 3.8, 1.6, 7.8, z, 3., 1.2, CT, 'kirma', .6)


@bina('uzun', 8, 11, (0, 5), 4)
def _(g): tasal(g, -10, 10, .8, 8.2, .6, .5); z = katman(g, -9.6, 9.6, 1., 8., .6, 3.2, KA, (6, 2, 6, 2), True, KA, alt_ahsap=1.2); cati(g, -9.6, 9.6, 1., 8., z, 3., 1.3, CT, 'kirma', .6)


@bina('kucuk', 7, 4.6, (0, 3.4), 5)
def _(g): tasal(g, -3.4, 3.4, .6, 6.2, .5, .4); z = katman(g, -3.2, 3.2, .8, 6., .5, 2.9, AK, (2, 1, 1, 1), True, KA, alt_ahsap=1.); cati(g, -3.2, 3.2, .8, 6., z, 2.4, 1., CT, 'besik', .6)


@bina('kule', 20, 6, (0, 5), 6)
def _(g):
    tasal(g, -3.6, 3.6, 1.4, 8.6, 5., 1.4); z = katman(g, -3.4, 3.4, 1.6, 8.4, 5., 3.4, AK, (2, 2, 2, 2), False, KA); sundurma(g, -3.4, 3.4, 1.6, 8.4, z + .1, .7, 1.3, CT, (0, 1, 2, 3), .6); z = katman(g, -2.8, 2.8, 2.2, 7.8, z, 3., KA, (2, 2, 2, 2), False, KA); cati(g, -2.8, 2.8, 2.2, 7.8, z, 3.4, 1.5, CT, 'kirma', .6)
    if not g.uzak: [g.kutu((0, .5 - k * .55, 4.6 - k * .62), (2., .6, .4), BETON, TS) for k in range(8)]


@bina('salon', 40, 26, (0, 16), 12)
def _(g):   # zirve salonu: tas yamac kaide, dort kademeli kale
    tasal(g, -22, 22, 3., 33., 7., 4.); z = katman(g, -20, 20, 5., 31., 7., 5., AK, (9, 6, 9, 6), True, KA, alt_ahsap=1.6); g.duz([(-20, 5.0, z - .04), (20, 5.0, z - .04), (20, 31.0, z - .04), (-20, 31.0, z - .04)], BETON, KAR, (0, 0, 1)); sundurma(g, -20, 20, 5., 31., z + .2, 1.4, 2.6, CT, (0, 1, 2, 3), .6); z = katman(g, -15, 15, 8., 28., z, 4.6, AK, (7, 5, 7, 5), False, KA); cati(g, -15, 15, 8., 28., z, 3., 2.2, CT, 'kirma', .6); z = katman(g, -9, 9, 11., 25., z + .4, 4.8, AK, (5, 4, 5, 4), False, KA, zp=z + 2.8); g.duz([(-9, 11.0, z - .04), (9, 11.0, z - .04), (9, 25.0, z - .04), (-9, 25.0, z - .04)], BETON, KAR, (0, 0, 1)); sundurma(g, -9, 9, 11., 25., z + .2, 1.2, 2., CT, (0, 1, 2, 3), .6); z = katman(g, -6, 6, 13., 23., z, 4., KA, (4, 3, 4, 3), False, KA); cati(g, -6, 6, 13., 23., z, 5., 2.2, CT, 'besik', .6)
    for s in (-1, 1): g.kutu((s * 4.6, 2.9, 10.), (.6, .6, 6.), PARCA, KA, AHSAP)
    cati(g, -5., 5., 2.6, 5.4, 13., 2.2, 1.2, CT, 'besik', .6); [g.kutu((0, 2.6 - k * .31, 6.65 - k * .25), (8., .8, .5), BETON, TS) for k in range(30)]


@bina('kapi', 18, 14, (0, 0), 9)
def _(g):   # kale kapisi: iki tas burc, ustte kopru kat
    for s in (-1, 1): tasal(g, s * 9 - 3.4, s * 9 + 3.4, -3.4, 3.4, 8., 1.); z = katman(g, s * 9 - 3., s * 9 + 3., -3., 3., 8., 3., AK, (2, 1, 2, 1), False, KA); cati(g, s * 9 - 3., s * 9 + 3., -3., 3., z, 2.6, 1.2, CT, 'kirma', .6)
    g.kutu((0, 0, 8.4), (12., 4.4, .8), PARCA, KA, AHSAP); z = katman(g, -6, 6, -2., 2., 8.8, 2.8, KA, (4, 0, 4, 0), False, KA); cati(g, -6, 6, -2., 2., z, 2.2, 1.2, CT, 'besik', .6)


@bina('sur', 7, 11, (0, 0), 10)
def _(g): tasal(g, -10, 10, -1.2, 1.2, 4.6, .6); z = katman(g, -10, 10, -.5, .5, 4.6, 1.4, AK, (0, 0, 0, 0), False, KA); cati(g, -10, 10, -.5, .5, z, .9, .6, CT, 'besik', .6)


@bina('kurt', 150, 100, (0, 0), 11)
def _(g):   # Uc Kurt (refs/tetsu/LandofIron.png): govde yerden yukselir, tepede genis bir dalga gibi one kivrilir; altinda sivri buz pencesi sacagi, ici karanlik
    BUZ, IC = (.70, .77, .84), (.13, .16, .20); up = V((0, 0, 1)); dg = lambda p, k: noise.noise(V((p.x * .045 + g.t, p.y * .045, p.z * .045))) * k
    for k, (x, y, s, yon) in enumerate(((-62, -6, .96, -1.02), (0, 4, 1.1, -.08), (64, 8, 1., 1.05))):
        d = V((math.sin(yon), -math.cos(yon), 0)); S = V((-d.y, d.x, 0)); o = V((x * .3, y + 18, -16)); nt = 11 if g.uzak else 30; nu = 10 if g.uzak else 30; H, IC_ = [], []
        K = [(0, 0), (6, 34), (8, 66), (20, 96), (46, 112), (76, 104), (96, 78)]   # (one, yukari)
        W = [30, 21, 18, 24, 36, 37, 22]; A = [180, 180, 172, 140, 112, 104, 100]
        def ara(L, t): q = t * (len(L) - 1); i = min(int(q), len(L) - 2); f = q - i; f = f * f * (3 - 2 * f) if isinstance(L[0], (int, float)) else f; return L[i] * (1 - f) + L[i + 1] * f if not isinstance(L[0], tuple) else tuple(a * (1 - f) + c * f for a, c in zip(L[i], L[i + 1]))
        def mer(t):
            q = t * (len(K) - 1); i = min(int(q), len(K) - 2); f = q - i; a, c, e, h_ = K[max(i - 1, 0)], K[i], K[i + 1], K[min(i + 2, len(K) - 1)]
            r = [.5 * (2 * c[m] + (e[m] - a[m]) * f + (2 * a[m] - 5 * c[m] + 4 * e[m] - h_[m]) * f * f + (3 * c[m] - a[m] - 3 * e[m] + h_[m]) * f ** 3) for m in (0, 1)]; return o + V((x * .7 * min(1, t * 1.4), 0, 0)) + (d * r[0] + up * r[1]) * s
        for i in range(nt + 1):
            t = i / nt; c = mer(t); T = (mer(min(1, t + .02)) - mer(max(0, t - .02))).normalized(); N = S.cross(T); N = N if N.dot(up - d * .6) > 0 else -N; w = ara(W, t) * s; am = math.radians(ara(A, t)); r1, r2 = [], []
            for j in range(nu + 1):
                f = -1 + 2 * j / nu; a = f * am; q = c + S * w * math.sin(a) + N * w * .8 * math.cos(a); q = q + (q - c).normalized() * (dg(q, 5. * s) + dg(q * 2.7, 2. * s)); r1.append(q); r2.append(c + (q - c) * .84)
            H.append(r1); IC_.append(r2)
        uc = H[-1]; pc = sum(uc, V((0, 0, 0))) / len(uc)
        for i in range(nt):
            for j in range(nu):
                Q = [H[i][j], H[i][j + 1], H[i + 1][j + 1], H[i + 1][j]]; m = sum(Q, V((0, 0, 0))) / 4; c = mer((i + .5) / nt); n_ = (m - c).normalized(); kr = lambda p: kat_renk(BUZ, .84 + .22 * max(0, (p - c).normalized().z) + .16 * noise.noise(p * .09))
                g.duz(Q, SIVA, [kr(v) for v in Q], n_)
                if i / nt > .42: g.duz([IC_[i][j], IC_[i][j + 1], IC_[i + 1][j + 1], IC_[i + 1][j]], SIVA, IC, -n_)
        kn = [(H[i][e], H[i + 1][e], IC_[i][e]) for e in (0, nu) for i in range(int(nt * .46), nt)] + [(uc[j], uc[j + 1], IC_[-1][j]) for j in range(nu)]
        for q, (a, c, ic) in enumerate(kn):   # sacak: kenar boyunca sivri buzlar (uzun / kisa)
            L = s * (10 + 24 * abs(math.sin(q * 2.4 + k)) ** 1.4); m = (a + c) / 2; uz = (c - a); ucu = m + V((0, 0, -L)) - (m - ic) * .25; ar = m - (m - ic).normalized() * 5 * s; kr = lambda p: kat_renk(BUZ, .30 + .40 * max(0, min(1, (p.z - ucu.z) / L)))
            ce = (a + c + ar + ucu) / 4
            for t3 in ((a, c, ucu), (c, ar, ucu), (ar, a, ucu)): nn = (t3[1] - t3[0]).cross(t3[2] - t3[0]); ms = sum(t3, V((0, 0, 0))) / 3; g.duz(list(t3), SIVA, [kr(v) for v in t3], nn if nn.dot(ms - ce) > 0 else -nn)


@bina('kopru', 5, 24, (0, 0), 15)
def _(g): g.kutu((0, 0, -.5), (30., 6., 1.), BETON, TS); [g.kutu((0, s * 2.9, .4), (30., .4, 1.), BETON, TSK) for s in (-1, 1)]; [g.kutu((x, 0, -6), (2.4, 4.6, 11.), BETON, TSK) for x in (-9, 9)]


@bina('arena', 17, 50, (0, 0), 14)
def _(g): arena(g, TS, CT, TSK)


from kurum import akademi_avlu, hastane_on   # 2026-12-21: akademi + hastane (sehir planinda ev modeli yerine)

@bina('akademi', 13, 13, (0, 6), 31)
def _(g):   # samuray dojo-okulu: koyu tas kaide, ak siva + kara kereste iki kat, karli besik cati; onde talim avlusu
    tasal(g, -10.4, 10.4, .6, 11.4, .7, .5); z = katman(g, -10, 10, .8, 11., .7, 3.3, AK, (6, 3, 5, 3), True, KA, alt_ahsap=1.1); z = katman(g, -10, 10, .8, 11., z, 3., AK, (7, 3, 6, 3), False, KA)
    cati(g, -10, 10, .8, 11., z, 3.6, 1.4, CT, 'besik', .6); levha(g, 0, .55, 5.4, 1.5, 1); [feneri(g, s * 1.5, .5, 2.7) for s in (-1, 1)]
    akademi_avlu(g, TS, CT)


@bina('hastane', 14, 11, (0, 5.4), 32)
def _(g):   # hastane: tas kaide, uc kat ak siva, karli cati; onde sedyeler, carsaflar
    tasal(g, -10.4, 10.4, .6, 10.4, .7, .5); z = .7
    for k in range(3): z = katman(g, -10, 10, .8, 10., z, 3., AK, (7, 3, 7, 3), k == 0, KA)
    cati(g, -10, 10, .8, 10., z, 3., 1.3, CT, 'kirma', .6); levha(g, 0, .55, 7.8, 1.8, 0); hastane_on(g)
