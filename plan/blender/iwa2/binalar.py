"""Iwagakure binalari (refs/koyler/iwagakure.png): kum-gri tastan kalin yuvarlak kuleler, kirmizi kiremit konik catilar, beyaz lentolu az ve kucuk pencere,
kaya kaide, ahsap asma balkon; catisiz gri basamakli bloklar (dami yesil); kubbeli Tsuchikage binasi. DAM[ad] = [y, yaricap, z] dam agaclari."""
import sys, os; U = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(U), 'suna2'))
import kit; kit.TEX = os.path.join(U, 'tex')
from govde import *
B.clear(); DAM = {}
TAS, TASA, TASK, KIRE, KIREK, LEN, KAY_, AHO = h('#b3a287'), h('#c4b59a'), h('#948870'), h('#a84a30'), h('#9c4a3c'), h('#d8d2c2'), h('#9a8d74'), h('#7c5a3c')


def bina(ad, H, R, m, t=1):
    def d(fn):
        def k(yikik=False, tohum=0, uzak=False, kati=False):
            g = Ag(t * 19 + tohum, yikik, None, H, R, m, uzak); g.kati = kati; fn(g); moloz(g); return bitir(g, ad)
        B[ad] = k; return k
    return d


def kat(g, y, r, z, b, c, n=5, kapi=False, faz=0., yv=30, w=.9, wb=1.3, x=0.):   # bir kat: az pencere, ustunde acik lento
    P = daire(r, yv, x=x, yb=y); T = uzunluk(P)[-1]; L = [((T * (i + .5) / n + faz) % T, z + b * .4, w, wb, 'cam') for i in range(n)]; L = girisli(P, L, z=z) if kapi else L; duvar(g, P, z, z + b, c, L, alt=.84 if kapi else .95, ust=.93)
    if not g.uzak:
        for u, zz, ww, bb, k in L:
            if k == 'cam': a = u / T * 2 * math.pi + math.pi / yv; X, Y = cev(a, r + .06, y, x); g.kal(X, Y, zz) and g.kutu((X, Y, zz + bb + .1), (ww + .35, .34, .2), BETON, LEN, None, Matrix.Rotation(a, 3, 'Z'))
    return z + b


def bilezik(g, y, r, z, c=TASK, t=.25, b=.5, x=0.): don(g, x, y, [(r - .02, z - b * .6), (r + t, z - b * .3), (r + t, z + b * .4), (r - .02, z + b * .5)], c, 30, BETON, 1.)


def koni(g, y, r, z, b, c=KIRE, tas=1.1, uc=0., n=34, x=0.):   # kademe kademe kiremit konik cati; uc > 0: ustu duz
    R0 = r + tas; don(g, x, y, [(r - .1, z - .5), (R0 - .15, z - .35), (R0 - .1, z - .05), (R0, z)], kat_renk(TASA, .92), n, BETON, 1.); k = 1 if g.uzak else 5; Q = []
    for i in range(k + 1): f = i / k; q = R0 + (uc - R0) * f; e = z + b * (f ** 1.08); Q.append((q, e))
    for (a, za), (d, zb) in zip(Q, Q[1:]): don(g, x, y, [(a, za), (a, za + .12), (max(d - .0, .0), zb + .12)], c, n, KAYA, .97)


def kork(g, y, r, z, c=AHO, n=0, x=0.):   # ahsap korkuluk halkasi
    if g.uzak: return
    n = n or int(r * 3)
    for i in range(n): a = 2 * math.pi * i / n; X, Y = cev(a, r, y, x); g.kal(X, Y, z) and g.kutu((X, Y, z + .45), (.1, .1, .95), PARCA, c, AHSAP)
    [don(g, x, y, [(r - .05, z + e), (r + .05, z + e), (r + .05, z + e + .1), (r - .05, z + e + .1)], c, 30, BETON, 1.) for e in (.45, .88)]


def balkon(g, y, r, z, a, w=3.4, d=1.9, x=0.):   # duvardan asma ahsap balkon + capraz payanda
    M = Matrix.Rotation(a, 3, 'Z'); X, Y = cev(a, r, y, x); o = V((X, Y, z)); q = lambda e, f, k: o + M @ V((e, -f, k))
    if g.uzak or not g.kal(X, Y, z): return
    g.kutu(q(0, d / 2, 0), (w, d, .16), PARCA, AHO, AHSAP, M); [g.boru([q(s * w * .42, d * .9, -.05), q(s * w * .42, 0, -1.7)], .08, AHSK, 6, AHSAP) for s in (-1, 1)]
    for e, f in ((-w / 2, d), (0, d), (w / 2, d), (-w / 2, .2), (w / 2, .2)): g.kutu(q(e, f, .5), (.1, .1, 1.), PARCA, AHO, AHSAP, M)
    for k in (.5, .95): g.kutu(q(0, d, k), (w, .08, .1), PARCA, AHO, AHSAP, M); [g.kutu(q(s * w / 2, d / 2, k), (.08, d, .1), PARCA, AHO, AHSAP, M) for s in (-1, 1)]


def kaide(g, y, r, b=1.2, x=0.):   # dibe dogru acilan yontma kaya kaide
    don(g, x, y, [(r + 1.1, -.9), (r + .9, .0), (r + .35, b)], KAY_, 30, BETON, .8, bos=(-.28, .28) if b > .5 else None); doseme(g, daire(r + .36, 30, x=x, yb=y), .35, KAY_); temel(g, daire(r, 30, x=x, yb=y), KAY_)


def alem(g, y, z, x=0.): g.kutu((x, y, z + .1), (.9, .9, .5), BETON, TASA); g.boru([(x, y, z + .3), (x, y, z + 1.5)], .16, TASA, 8, 0, BETON); don(g, x, y, [(0, z + 1.4), (.34, z + 1.55), (.34, z + 1.8), (0, z + 2.25)], TASA, 10, BETON, 1.)   # tas tepelik (eskiden yatay kol haca benziyordu, 2026-12-21)


@bina('kule_a', 16, 8, (0, 7.6), 2)
def _(g):   # resmin onundeki: kalin govde, buyuk kirmizi koni
    y, r = 7.6, 6.2; kaide(g, y, r); z = kat(g, y, r, .35, 4.2, TAS, 5, True); z = kat(g, y, r, z, 4.2, TAS, 5, False, 3.); bilezik(g, y, r, z - .2, TASA, .5, .9); koni(g, y, r, z + .5, 5.2)


@bina('kule_b', 21, 9, (0, 8.6), 3)
def _(g):   # iki kademe: etek cati + daralan ust (resmin solundaki)
    y, r = 8.6, 7.2; kaide(g, y, r); z = kat(g, y, r, .35, 4.2, TAS, 6, True); z = kat(g, y, r, z, 3.8, TAS, 6, False, 3.4); koni(g, y, r, z + .4, 2.3, uc=5.); z = kat(g, y, 5.1, z + 2., 5., TASA, 5); koni(g, y, 5.1, z + .4, 2.2, uc=3.2, n=30); doseme(g, daire(3.3, 26, yb=y), z + 2.7, TASK); don(g, 0, y, [(3.3, z + 2.5), (3.5, z + 2.8), (3.5, z + 3.2), (3., z + 3.2), (3., z + 2.7)], TASA, 26, BETON, 1.); g.uzak or DAM.__setitem__('kule_b', [y, 2.4, round(z + 2.7, 2)])


@bina('kule_c', 23, 7, (0, 6.6), 4)
def _(g):   # uzun kule: kesik kirmizi cati, tepede ahsap gozetleme
    y, r = 6.6, 5.4; kaide(g, y, r)
    z = .35
    for k in range(4): z = kat(g, y, r - k * .12, z, 4., TAS, 5, k == 0, k * 2.6); k in (1, 3) and bilezik(g, y, r - k * .12, z)
    koni(g, y, r - .4, z + .4, 2., uc=3.); doseme(g, daire(3.1, 24, yb=y), z + 2.5, AHO); kork(g, y, 2.9, z + 2.5); balkon(g, y, r - .2, 8.6, 1.)


@bina('kule_d', 25, 7.4, (0, 7.2), 5)
def _(g):   # alemli kule
    y, r = 7.2, 5.9; kaide(g, y, r); z = .35
    for k in range(4): z = kat(g, y, r, z, 3.9, TASA, 5, k == 0, k * 3.1)
    bilezik(g, y, r, z, TAS, .45, .9); koni(g, y, r, z + .6, 2.4, uc=3.2, tas=.7); g.silindir(0, y, z + 2.9, z + 3.6, 3., TASA, BETON, 26); g.silindir(0, y, z + 3.6, z + 5., 1.1, TAS, BETON, 16); alem(g, y, z + 5.)


@bina('yassi', 9, 7.6, (0, 7.2), 6)
def _(g):   # alcak yuvarlak ev, basik kirmizi kubbe
    y, r = 7.2, 6.; kaide(g, y, r, .5); z = kat(g, y, r, .35, 3.8, TAS, 6, True); koni(g, y, r, z + .4, 2.6, KIREK, uc=1.2); g.silindir(0, y, z + 3., z + 3.7, 1.2, TASA, BETON, 16)


@bina('ev', 10, 7, (0, 5.4), 7)
def _(g):   # dikdortgen ev, kirma kirmizi cati, yanda ahsap balkon
    P = yuvdik(12., 9.6, .5); temel(g, P, KAY_)
    for k in range(2):
        z = .35 + k * 3.3; L = cerceve(P, 9, .8, 1.1, z + 1.7, 'cikinti'); u = on_u(P); T_ = uzunluk(P)[-1]; L = [(u, z, 1.4, 2.3, 'kapi')] + [p for p in L if min(abs(p[0] - u), T_ - abs(p[0] - u)) > 1.6] if k == 0 else L; duvar(g, P, z, z + 3.3, TASA, L, alt=.84 if k == 0 else .97, ust=.93)
    z = 6.95; Q = otele(P, 1.); n = len(P); R_ = [(p[0] * .42, 4.8 + (p[1] - 4.8) * .12) for p in P]; duvar(g, Q, z - .25, z, AHSK, (), m=BETON, t=.8, alt=1, ust=1)
    for i in range(n):
        a, b, c, d = Q[i], Q[(i + 1) % n], R_[(i + 1) % n], R_[i]; W = [V((*a, z)), V((*b, z)), V((*c, z + 2.6)), V((*d, z + 2.6))]; ce = sum(W, V((0, 0, 0))) / 4
        if g.kal(*ce) and (W[1] - W[0]).length > 1e-3: N = (W[1] - W[0]).cross(W[3] - W[0]); g.duz(W, KAYA, kat_renk(KIRE, .94 + .08 * (i % 2)), N if N.z > 0 else -N)
    doseme(g, R_, z + 2.6, KIRE)
    if not g.uzak and g.kal(6, 4, 4): M = Matrix.Rotation(math.pi / 2, 3, 'Z'); g.kutu((6.9, 4.8, 3.6), (1.8, 4., .16), PARCA, AHO, AHSAP); [g.kutu((7.7, 4.8 + s, 4.1), (.1, .1, 1.), PARCA, AHO, AHSAP) for s in (-1.9, 0, 1.9)]; g.kutu((7.7, 4.8, 4.6), (.1, 4., .1), PARCA, AHO, AHSAP); [g.boru([(7.5, 4.8 + s, 3.5), (6., 4.8 + s, 1.9)], .08, AHSK, 6, AHSAP) for s in (-1.6, 1.6)]


@bina('basamak', 18, 8, (0, 7.), 8)
def _(g):   # catisiz gri basamakli blok: dam bahceli, tepede kucuk kubbe
    z = .35; temel(g, yuvdik(13.4, 13., 1.2), KAY_)
    for k, (w, b) in enumerate(((13., 4.2), (10., 4.), (7.2, 3.8))):
        P = yuvdik(w, w - .4, 1.1, y0=.2 + k * 1.5); L = cerceve(P, 8 - k, .75, 1.05, z + b * .55, 'cikinti')
        if k == 0: u = on_u([(p[0], p[1] - .2) for p in P]); T_ = uzunluk(P)[-1]; L = [(u, z, 1.4, 2.3, 'kapi')] + [p for p in L if min(abs(p[0] - u), T_ - abs(p[0] - u)) > 1.6]
        duvar(g, P, z, z + b, (TASK, TAS, TASK)[k], L, alt=.86, ust=.93); z += b; duvar(g, otele(P, .22), z - .35, z + .25, TASA, (), m=BETON, t=.5, alt=1, ust=1); doseme(g, P, z, h('#6f7c4d') if k < 2 else TASK)
    kat(g, 6.6, 2.1, z, 1.5, TASA, 4, yv=20, w=.5, wb=.7); don(g, 0, 6.6, [(2.5, z + 1.5), (2.5, z + 1.8), (1.6, z + 3.), (.2, z + 3.6), (0, z + 4.6)], TASK, 22, BETON, .95); g.uzak or DAM.__setitem__('basamak', [6.6, 5.4, 4.5])


@bina('kucuk', 7, 5.2, (0, 4.8), 9)
def _(g): y, r = 4.8, 3.9; kaide(g, y, r, .5); z = kat(g, y, r, .35, 3.3, TAS, 4, True, yv=24); koni(g, y, r, z + .35, 2.7, n=26, tas=.9)


@bina('kapi', 26, 24, (0, 0), 33)
def _(g):   # koy kapisi (2026-12-21 "giris cikis belli degil"): yolun iki yaninda kaya kaideli iki kalin tas kule, aralarinda ust gecitli
    # kalin tas kemer; kemerin iki yuzunde Tsuchikage binasindaki 土 amblemi; ust gecit korkuluklu. Yol y ekseni boyunca, x = 0'dan gecer.
    for s in (-1, 1):
        X = s * 16.; kaide(g, 0, 6.6, 1.8, x=X); z = kat(g, 0, 6., .6, 4.8, TAS, 4, False, s * .7, 30, x=X); bilezik(g, 0, 6., z, x=X)
        z = kat(g, 0, 6., z, 4.6, TAS, 4, False, 1.1, 30, x=X); bilezik(g, 0, 6., z, x=X); z = kat(g, 0, 5.7, z, 4.2, TAS, 3, False, .3, 30, x=X)
        don(g, X, 0, [(5.7, z - .6), (6.9, z), (6.9, z + .6), (5.4, z + .7)], TASA, 30, BETON, 1.); kork(g, 0, 6.6, z + .6, AHO, 0, x=X); koni(g, 0, 4.6, z + .6, 4.4, x=X, uc=.35)
    W, D, Z0, Z1 = 10.4, 4.6, 9.4, 15.2
    g.kutu((0, 0, (Z0 + Z1) / 2), (2 * W, D, Z1 - Z0), BETON, TAS)
    for k in range(5):   # kemer omzu: asagi dogru kademeli tas
        for s in (-1, 1): g.kutu((s * (W - 1.4 + k * .45 - (4 - k) * .45), 0, Z0 - .45 - k * .9), (2.8 - k * .5, D - .1, .9), BETON, kat_renk(TAS, .95 + .05 * (k % 2)))
    for s in (-1, 1): g.kutu((0, s * (D / 2 + .1), Z1 - .3), (2 * W + .4, .3, .6), BETON, TASA); g.kutu((0, s * (D / 2 + .1), Z0 + .25), (2 * W + .4, .3, .5), BETON, TASA)
    if not g.uzak:
        for s in (-1, 1):
            for i in range(11): g.kutu((-W + .3 + i * (2 * W - .6) / 10, s * (D / 2 - .15), Z1 + .5), (.14, .14, 1.0), PARCA, AHO, AHSAP)
            for e in (.55, .98): g.kutu((0, s * (D / 2 - .15), Z1 + e), (2 * W - .4, .1, .1), PARCA, AHO, AHSAP)
            Y = s * (D / 2 + .25); zc = (Z0 + Z1) / 2 + .2
            g.boru([(0, Y - s * .1, zc), (0, Y + s * .25, zc)], 2.3, LEN, 30, DUZ, PARCA, None, True); g.boru([(0, Y, zc), (0, Y + s * .32, zc)], 1.9, h('#59503f'), 30, DUZ, PARCA, None, True)
            for e, f, w, b in ((0, .65, 2.3, .3), (0, -.45, 2.8, .3), (0, .08, .3, 2.6), (-.8, -.95, .3, .8), (.8, -.95, .3, .8)): g.kutu((e, Y + s * .4, zc + f), (w, .1, b), BETON, LEN)


@bina('tsuchikage', 62, 34, (0, 34), 12)
def _(g):   # kaya kaide ustunde halka balkonlu buyuk govde, omuzlu kubbe, tepede fener + bahce; onde genis merdiven
    y = 34.; don(g, 0, y, [(33., -1.), (31., 6.), (29.5, 13.), (28., 18.)], KAY_, 40, BETON, .75, bos=(-.16, .16)); doseme(g, daire(28., 40, yb=y), 18., TASK)
    for k in range(18): w = 9. - k * .05; g.kutu((0, 1. + k * .62 + 2.2, .5 + k), (w, 4.4 + .01 * k, 1.), BETON, kat_renk(TASA, .95 + .06 * (k % 2)))
    for s in (-1, 1): g.kutu((s * 5., 7.6, 9.), (1.2, 14., 18.6), BETON, KAY_)
    z = kat(g, y, 22., 18., 7., TAS, 13, False, 2., 48, 1.2, 1.5); P = daire(22., 48, yb=y); g.kutu((0, y - 22., 20.2), (4.2, .5, 4.4), PARCA, (.5, .42, .36), KARA); [g.kutu((s * 2.5, y - 22.2, 20.3), (.8, 1., 4.8), BETON, TASA) for s in (-1, 1)]; g.kutu((0, y - 22.2, 23.), (6.4, 1.1, .9), BETON, TASA)
    don(g, 0, y, [(22., z - .8), (25., z), (25., z + .7), (21., z + .7)], TASA, 48, BETON, 1.); kork(g, y, 24.6, z + .7, TASK, 54); z = kat(g, y, 20.5, z + .7, 10., TAS, 11, False, 0, 46, 1.1, 1.4); don(g, 0, y, [(20.5, z - .6), (21.6, z), (21.6, z + .8), (19.6, z + 1.4)], TASA, 46, BETON, 1.)
    if not g.uzak:
        for i in range(12): a = (i + .5) * math.pi / 6; X, Y = cev(a, 21.2, y); g.kutu((X, Y, z - 4.8), (1.2, 1.1, 10.), BETON, TASA, None, Matrix.Rotation(a, 3, 'Z'))
    if g.kal(0, y - 20, z - 5): g.boru([(0, y - 20.2, z - 4.6), (0, y - 21.3, z - 4.6)], 3.1, LEN, 30, DUZ, PARCA, None, True); g.boru([(0, y - 20.3, z - 4.6), (0, y - 21.4, z - 4.6)], 2.5, h('#59503f'), 30, DUZ, PARCA, None, True); [g.kutu((e, y - 21.5, z - 4.6 + f), (w, .12, b), BETON, LEN) for e, f, w, b in ((0, .9, 3.2, .42), (0, -.6, 3.8, .42), (0, .1, .42, 3.6), (-1.1, -1.3, .4, 1.1), (1.1, -1.3, .4, 1.1))]
    don(g, 0, y, [(19.6, z + 1.4), (18.6, z + 4.5), (16., z + 8.), (13.4, z + 10.), (12.4, z + 10.3)], TASA, 46, SIVA, .92); bilezik(g, y, 12.4, z + 10.4, TAS, .8, 1.2); q = kat(g, y, 11.8, z + 10.6, 3., TAS, 14, False, 0, 36, .8, 1.2); don(g, 0, y, [(12.6, q), (12.6, q + .5), (11., q + 3.), (8., q + 5.6), (5., q + 7.), (4.4, q + 7.2)], TASA, 40, SIVA, .94); doseme(g, daire(4.6, 26, yb=y), q + 7.2, h('#6f7c4d')); g.silindir(0, y, q + 7.2, q + 9.4, 2.2, TASA, BETON, 20); don(g, 0, y, [(2.8, q + 9.4), (2.4, q + 10.2), (.5, q + 11.6), (.2, q + 14.6), (0, q + 14.8)], LEN, 20, BETON, 1.)


@bina('arena', 17, 50, (0, 0), 14)
def _(g):   # yuvarlak tas talim arenasi, ustte kirmizi kiremit halka
    bo = (-.13, .13); R0 = 33.; don(g, 0, 0, [(R0 + .6, 2.6), (R0, 2.6), (R0, 0)], TASK, 60, SIVA, .9, bos=bo, kapak=False)
    for k in range(6): r = R0 + .6 + k * 2.1; z = 2.2 + k * 1.15; don(g, 0, 0, [(r + 2.1, z + 1.15), (r + 2.1, z), (r, z)], kat_renk(TAS, 1.0 + .06 * (k % 2)), 60, BETON, .96, bos=bo, kapak=False)
    z = 9.1; r = R0 + 13.2; don(g, 0, 0, [(r + 3.6, 0), (r + 3.1, z + 1.1), (r + 2.6, z + 1.1), (r + 2.6, z), (r, z)], TAS, 60, SIVA, .9, bos=bo, kapak=False)
    agiz(g, bo, tribun(R0, .6, 2.6, 2.2, 1.15, z, [(r + 2.6, 9.1), (r + 2.6, 10.2), (r + 3.1, 10.2), (r + 3.6, 0)]), TAS)
    for i in range(0 if g.uzak else 40):
        a = 2 * math.pi * (i + .5) / 40; X, Y = cev(a, r + 1.3, 0)
        if abs(((a + math.pi) % (2 * math.pi)) - math.pi) > .2 and i % 2: g.kutu((X, Y, z + 1.9), (.45, .45, 3.8), PARCA, AHO, AHSAP, Matrix.Rotation(a, 3, 'Z'))
    don(g, 0, 0, [(r - 1.6, z + 3.5), (r + 4., z + 3.2), (r + 4., z + 3.5), (r + 1.2, z + 5.)], KIRE, 60, KAYA, .95, bos=bo); don(g, 0, 0, [(r + 1.2, z + 5.), (r - 1.6, z + 3.8), (r - 1.6, z + 3.5)], KIRE, 60, KAYA, .95, bos=bo)
    for s in (-1, 1): X, Y = cev(s * .15, r + 1.5, 0); g.silindir(X, Y, 0, z + 4.6, 2.6, TASA, SIVA, 18); koni(g, Y, 2.6, z + 4.8, 2.4, tas=.8, n=18, x=X)


@bina('kopru', 5, 16, (0, 0), 15)
def _(g):   # ahsap gecit: 30 m, x boyunca; alttan capraz payandali, iki yani korkuluklu (yarigin ustunden platodan platoya)
    g.kutu((0, 0, -.12), (30., 3., .24), PARCA, AHO, AHSAP)
    for s in (-1, 1): g.kutu((0, s * 1.2, -.5), (30., .34, .55), PARCA, AHSK, AHSAP)
    if g.uzak:
        for s in (-1, 1): g.kutu((0, s * 1.5, .55), (30., .1, 1.1), PARCA, AHO, AHSAP)
        return
    for i in range(16):
        x = -14.6 + i * 29.2 / 15
        for s in (-1, 1): g.kutu((x, s * 1.45, .5), (.16, .16, 1.25), PARCA, AHSK, AHSAP)
    for s in (-1, 1):
        for z in (.5, 1.02): g.kutu((0, s * 1.45, z), (29.6, .1, .13), PARCA, AHO, AHSAP)
        for e in (-1, 1): g.boru([(e * 7., s * 1.2, -.6), (e * 14.6, s * 1.2, -6.5)], .2, AHSK, 6, AHSAP)
    for i in range(10): g.kutu((-13.5 + i * 3., 0, .02), (.12, 2.9, .05), PARCA, AHSK, AHSAP)


from kurum import akademi_avlu, hastane_on   # 2026-12-21: akademi + hastane (sehir planinda ev modeli yerine)

@bina('akademi', 15, 15, (0, 9), 31)
def _(g):   # akademi: Iwa tasindan iki katli genis yuvarlak ders binasi, kirmizi kiremit konik cati; iki yanda alcak kule; onde talim avlusu
    y, r = 9., 8.4; kaide(g, y, r); z = kat(g, y, r, .35, 3.8, TAS, 9, True, yv=34); z = kat(g, y, r, z, 3.4, TAS, 9, False, 2., yv=34); bilezik(g, y, r, z - .2, TASA, .5, .9); koni(g, y, r, z + .5, 3.6, uc=2.)
    for s in (-1, 1): x = s * 11.2; kaide(g, y + 1.5, 4., x=x); zz = kat(g, y + 1.5, 4., .35, 3.6, TASA, 4, False, x=x, yv=22); koni(g, y + 1.5, 4., zz + .3, 3., KIREK, x=x, n=24)
    levha(g, *cev(0, r + .05, y), 4.6, 1.9, 1, KREM); [feneri(g, s * 1.6, -.25, 2.7) for s in (-1, 1)]
    akademi_avlu(g, TASK, KIRE)


@bina('hastane', 15, 13, (0, 7), 32)
def _(g):   # hastane: genis uc katli yuvarlak tas govde, basik kirmizi kubbe + acik renk lentolar; onde sedyeler, carsaflar
    y, r = 7.4, 7.; kaide(g, y, r); z = .35
    for k in range(3): z = kat(g, y, r, z, 3.4, (LEN, TASA, TASA)[k] if k else TASA, 8, k == 0, k * 1.3, yv=32)
    bilezik(g, y, r, z - .2, TASK, .5, .9); koni(g, y, r, z + .4, 2.6, KIREK, uc=1.4); levha(g, *cev(0, r + .05, y), 7.8, 1.9, 0, KREM); hastane_on(g)
