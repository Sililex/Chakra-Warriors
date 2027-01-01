"""Otogakure binalari (refs/koyler/otogakure.png): koyu ahsap + beyaz siva, mavi-yesil gri kiremit, kayaya yaslanan cok katli balkonlu evler, sivri kuleli fener."""
import sys, os; U = os.path.dirname(os.path.abspath(__file__)); UB = os.path.dirname(U); sys.path[:0] = [os.path.join(UB, 'suna2'), os.path.join(UB, 'ortak_ev')]
import kit; kit.TEX = os.path.join(U, 'tex')
from ahsap import *
B.clear(); DAM = {}; bina = kayit(B)
BY, BYK, CT, CTK, DK, OT, TS = h('#c9c8bd'), h('#a9a89d'), h('#4d6468'), h('#4a5058'), h('#5a4436'), h('#56684a'), h('#85857e')
from kit import RUZGAR


def kat_ev(g, x0, x1, y0, y1, n, pen, c=CT, balk=(), sac=(), b=3., cb=2.6, tas=1.2, ic=.0):
    kaide(g, x0, x1, y0, y1, .5, TS); z = .5
    for k in range(n):
        q = ic * k; z = katman(g, x0 + q, x1 - q, y0 + q, y1 - q, z, b, BY, pen, k == 0, DK, alt_ahsap=1. if k else 1.5, ara=2.4, w=1.5, wb=1.1)
        if k in balk: balkon(g, x0 + q, x1 - q, y0 + q, y1 - q, z + .1, 1.2, DK, (3, 0, 1))
        if k in sac: sundurma(g, x0 + q, x1 - q, y0 + q, y1 - q, z + .15, .65, 1.3, c, (0, 1, 2, 3))
    cati(g, x0 + q, x1 - q, y0 + q, y1 - q, z, cb, tas, c); return z


@bina('ev_a', 10, 7, (0, 4.6), 2)
def _(g): kat_ev(g, -6, 6, .8, 8.8, 2, (4, 2, 3, 2), CT, (), (0,))


@bina('ev_b', 13, 7.4, (0, 5), 3)
def _(g): kat_ev(g, -6.4, 6.4, 1.4, 9.6, 3, (4, 2, 3, 2), CT, (0, 1))


@bina('ev_c', 19, 6, (0, 5), 4)
def _(g): kat_ev(g, -4.6, 4.6, 1.4, 9., 5, (3, 2, 2, 2), CTK, (1, 3), (2,), 2.9, 2.6, 1.3, .12)


@bina('ev_d', 8, 6, (0, 4), 5)
def _(g): kat_ev(g, -4.6, 4.6, .7, 7.4, 1, (3, 1, 2, 1), CTK, (), (), 3.3, 2.6)


@bina('uzun', 7, 9, (0, 4.4), 6)
def _(g):   # cim catili uzun alcak ev
    kaide(g, -8, 8, .8, 8.2, .5, TS); z = katman(g, -8, 8, .8, 8.2, .5, 3.1, h('#8d7a64'), (5, 2, 4, 2), True, DK, alt_ahsap=1.4, ara=2.); cati(g, -8, 8, .8, 8.2, z, 2., 1.2, OT); balkon(g, -8, 8, .8, 8.2, .52, 1.2, DK, (3, 0, 1)) if False else None


@bina('kucuk', 6, 4.2, (0, 3.2), 7)
def _(g): kat_ev(g, -3.5, 3.5, .6, 5.8, 1, (2, 1, 1, 1), CT, (), (), 2.9, 2.1, .9)


@bina('kule', 38, 6, (0, 4.8), 8)
def _(g):   # sivri catili fener kulesi (resmin sagi)
    kaide(g, -4.4, 4.4, .4, 9.2, .5, TS); P = [(-4, .8), (4, .8), (4, 8.8), (-4, 8.8)]; duvar(g, P, .5, 9., TS, [(4., .5, 1.7, 2.4, 'kapi')], m=BETON, alt=.8, ust=.95); z = katman(g, -3.6, 3.6, 1.2, 8.4, 9., 5., BY, (1, 1, 1, 1), False, None, w=1.2, wb=2.); balkon(g, -3.6, 3.6, 1.2, 8.4, z + .1, 1.1, DK, (0, 1, 2, 3)); z = katman(g, -3.2, 3.2, 1.6, 8., z, 3.2, BY, (2, 2, 2, 2), False, DK, w=1.1, wb=1.5); sundurma(g, -3.2, 3.2, 1.6, 8., z + .1, .5, 1.1, CT, (0, 1, 2, 3)); z = katman(g, -2.8, 2.8, 2., 7.6, z, 2.4, BY, (2, 2, 2, 2), False, DK, w=.9, wb=1.1)
    don(g, 0, 4.8, [(4.6, z - .4), (3.2, z + 1.4), (1.9, z + 5.5), (.9, z + 10.), (.12, z + 14.4), (0, z + 14.6)], CTK, 8, KAYA, 1.); g.boru([(0, 4.8, z + 14.2), (0, 4.8, z + 16.4)], .09, DK, 6, AHSAP)


@bina('salon', 26, 14, (0, 8), 12)
def _(g):   # kayaya yaslanan ikiz kule konak: iki cok katli govde + aralarinda merdiven / kopru
    kaide(g, -14, 14, 1., 15., 1., TS)
    for x0, x1, n, c in ((-12.6, -3.2, 5, CT), (2.4, 11.8, 6, CTK)):
        z = 1.
        for k in range(n): z = katman(g, x0, x1, 4.6, 13.6, z, 3., BY, (3, 2, 2, 2), k == 0, DK, alt_ahsap=1.2, ara=2.35, w=1.5, wb=1.2); k in (0, 2) and sundurma(g, x0, x1, 4.6, 13.6, z + .15, .7, 1.4, CT, (3, 0, 1)); k in (1, 3) and balkon(g, x0, x1, 4.6, 13.6, z + .1, 1.4, DK, (3, 0, 1))
        cati(g, x0, x1, 4.6, 13.6, z, 3., 1.5, c)
    g.kutu((-.4, 7., 10.1), (5.8, 2.2, .25), PARCA, DK, AHSAP); [korku(g, (-3.2, y), (2.4, y), 10.2, DK) for y in (6., 8.)]; z = katman(g, -3.2, 2.4, 7.6, 13., 1., 6.2, BY, (1, 0, 1, 0), False, DK); cati(g, -3.2, 2.4, 7.6, 13., z, 1.6, .4, CT); q = [(-2.6, .86), (2.6, .86), (2.6, .86), (-2.6, .86)]
    z = katman(g, -4.2, 4.2, 1., 4.6, 1., 3.2, h('#8d7a64'), (0, 1, 0, 1), True, DK); cati(g, -4.2, 4.2, 1., 4.6, z, 1.6, 1., CT); g.kal(0, 1, 6) and g.yuz([V((-1.3, .5, 5.)), V((1.3, .5, 5.)), V((1.3, .5, 7.4)), V((-1.3, .5, 7.4))], PARCA, g.at(RUZGAR), (1, 1, 1), V((0, -1, 0)))
    for k in range(3): g.kutu((0, .7 - k * .5, .7 - k * .33), (4., .6, .5), BETON, TS)


@bina('kopru', 5, 16, (0, 0), 15)
def _(g): kopru(g, h('#77604a'), DK)


@bina('arena', 17, 50, (0, 0), 14)
def _(g): arena(g, TS, CT, h('#7a6450'))


def sutun(g, x, y, R_, H_, t, c=h('#a9b0b8')):   # resimdeki yuvarlak omuzlu granit sutun
    n = 9 if g.uzak else 16; VL = [0, .4, .72, .88, .97, 1.] if g.uzak else [0, .12, .26, .4, .54, .66, .76, .84, .9, .945, .975, .993, 1.]; m = len(VL) - 1; HL = []
    for j in range(m + 1):
        v = VL[j]; pr = (1.24 - .34 * v + (.07 if int(v * 9 + t) % 2 else -.04)) if v < .66 else (1.01 - .0) * max(0, 1 - ((v - .66) / .34) ** 1.7) ** .62 + .01; HL.append([V((x + math.cos(a) * R_ * pr * k, y + math.sin(a) * R_ * pr * k, -6 + (H_ + 6) * v + (1.6 * noise.noise(V((i * 1.3, t, 3.))) if 0 < j < m else 0))) for i, a, k in [(i, 2 * math.pi * i / n, 1 + .46 * noise.noise(V((math.cos(2 * math.pi * i / n) * 1.7 + t, math.sin(2 * math.pi * i / n) * 1.7, v * .8))) + .2 * noise.noise(V((math.cos(2 * math.pi * i / n) * 4 + t, math.sin(2 * math.pi * i / n) * 4, v * 2.2)))) for i in range(n)]])
    def r(p): k = .8 + .24 * min(1, max(0, p.z / H_)) + .34 * noise.noise(V((p.x * .11, p.y * .11, p.z * .02 + t))); return kat_renk(c, k)
    for j in range(m):
        for i in range(n): e = (i + 1) % n; Q = [HL[j][i], HL[j][e], HL[j + 1][e], HL[j + 1][i]]; ce = sum(Q, V((0, 0, 0))) / 4; g.yuz(Q, SIVA, [(i / n * R_ / 2.4, Q[0].z / 14), ((i + 1) / n * R_ / 2.4, Q[1].z / 14), ((i + 1) / n * R_ / 2.4, Q[2].z / 14), (i / n * R_ / 2.4, Q[3].z / 14)], [r(q) for q in Q], V((ce.x - x, ce.y - y, R_ * .4 if j >= m * .75 else R_ * .08)))


def kume(ad, L, t, H_, R_):
    @bina(ad, H_, R_, (0, 0), t)
    def _(g): [sutun(g, x, y, r, b, t * 3.1 + i * 7.7) for i, (x, y, r, b) in enumerate(L)]


kume('dag_a', [(0, 0, 17, 78), (-19, -5, 13, 60), (17, -7, 14, 66), (5, -16, 12, 44), (-10, -17, 10, 34), (27, 3, 11, 46), (-29, 4, 10, 40), (19, -19, 8, 24)], 31, 80, 40)
kume('dag_b', [(0, 0, 15, 62), (15, 4, 12, 76), (-14, 2, 11, 46), (7, -13, 10, 38), (-6, -14, 8, 26)], 32, 78, 30)
kume('dag_c', [(0, 0, 8, 17), (9, 3, 7, 13), (-9, 2, 6.5, 11), (3, -7, 5, 8), (-14, 6, 5, 7)], 33, 18, 20)


from kurum import akademi_avlu, hastane_on   # 2026-12-21: akademi + hastane (sehir planinda ev modeli yerine)

@bina('akademi', 11, 13, (0, 6), 31)
def _(g):   # akademi: koyu ahsap + beyaz siva iki katli genis bina, mavi-yesil kiremit; avlu talim sahasi
    kat_ev(g, -10, 10, .8, 11., 2, (6, 3, 5, 3), CT, (), (0,)); levha(g, 0, .55, 5., 1.5, 1); [feneri(g, s * 1.5, .5, 2.7) for s in (-1, 1)]
    akademi_avlu(g, TS, CT)


@bina('hastane', 14, 11, (0, 5.4), 32)
def _(g):   # hastane: uc katli beyaz siva blok, koyu kiremit; onde sedyeler, carsaflar
    kat_ev(g, -10, 10, .8, 10., 3, (7, 3, 7, 3), CTK, (), (0, 1)); levha(g, 0, .55, 7.4, 1.8, 0); hastane_on(g)
