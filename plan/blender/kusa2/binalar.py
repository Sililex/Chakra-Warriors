"""Kusagakure binalari (refs/koyler/kusagakure.png): krem siva + ahsap dikme, kirmizi-kahve ve yesil levha catilar, saat kuleli yaprak amblemli konak, sancakli gozcu kulesi."""
import sys, os; U = os.path.dirname(os.path.abspath(__file__)); UB = os.path.dirname(U); sys.path[:0] = [os.path.join(UB, 'suna2'), os.path.join(UB, 'ortak_ev')]
import kit; kit.TEX = os.path.join(U, 'tex')
from ahsap import *
B.clear(); DAM = {}; bina = kayit(B)
KR, KRK, KIRZ, YES, DK = h('#d6c39c'), h('#c2ad85'), h('#8e4a3c'), h('#4f7057'), h('#6b4e38')
from kit import RUZGAR


def pano(g, x, y, z, w, b, n=(0, -1)): q = V((-n[1], n[0])) * w / 2; g.kal(x, y, z) and g.yuz([V((x - q.x, y - q.y, z)), V((x + q.x, y + q.y, z)), V((x + q.x, y + q.y, z + b)), V((x - q.x, y - q.y, z + b))], PARCA, g.at(RUZGAR), (1, 1, 1), V((*n, 0)))


@bina('ev_a', 10, 7, (0, 5), 2)
def _(g):   # resmin solundaki iki katli kirmizi catili ev
    kaide(g, -6, 6, .6, 9.6); z = katman(g, -6, 6, .6, 9.6, .4, 3.2, KR, (3, 2, 2, 2), True, DK); z = katman(g, -6, 6, .6, 9.6, z, 2.9, KR, (3, 2, 2, 2), False, DK); cati(g, -6, 6, .6, 9.6, z, 3.2, 1.1, KIRZ); g.kutu((3.4, 6.6, z + 2.6), (1., 1., 2.4), BETON, KRK); sundurma(g, -2.4, 2.4, .6, 1, 3.5, .7, 1.6, KIRZ)


@bina('ev_b', 8, 8, (0, 4.6), 3)
def _(g):   # tek katli uzun yesil catili ev
    kaide(g, -7.4, 7.4, .6, 8.4); z = katman(g, -7.4, 7.4, .6, 8.4, .4, 3.3, KR, (4, 2, 3, 2), True, DK, alt_ahsap=.9); cati(g, -7.4, 7.4, .6, 8.4, z, 2.9, 1.1, YES)


@bina('ev_c', 11, 8, (0, 5.4), 4)
def _(g):   # uzun kanat + iki katli kose kule
    kaide(g, -8, 8, 1., 9.); z = katman(g, -8, 2.4, 1.6, 8.6, .4, 3.4, KR, (3, 1, 3, 2), False, DK); cati(g, -8, 2.4, 1.6, 8.6, z, 2.6, 1., YES); z = katman(g, 2.4, 8., 1., 9., .4, 3.4, KR, (1, 2, 1, 0), True, DK); z = katman(g, 2.4, 8., 1., 9., z, 2.9, KR, (2, 2, 2, 2), False, DK); cati(g, 2.4, 8., 1., 9., z, 2.4, 1., KIRZ)


@bina('ev_d', 7, 5, (0, 3.8), 5)
def _(g): kaide(g, -4.4, 4.4, .5, 7.1); z = katman(g, -4.4, 4.4, .5, 7.1, .4, 3.1, KR, (2, 1, 2, 1), True, DK); cati(g, -4.4, 4.4, .5, 7.1, z, 2.7, 1., YES, 'besik')


@bina('kucuk', 6, 4.4, (0, 3.4), 6)
def _(g): kaide(g, -3.7, 3.7, .5, 6.1); z = katman(g, -3.7, 3.7, .5, 6.1, .4, 3., KRK, (2, 1, 1, 1), True, DK); cati(g, -3.7, 3.7, .5, 6.1, z, 2.3, .9, KIRZ); sundurma(g, -3.7, 3.7, .5, 1, 3.1, .5, 1.3, YES)


@bina('kule_ev', 14, 5.4, (0, 4.4), 7)
def _(g):   # uc katli kule ev
    kaide(g, -4.4, 4.4, .6, 8.4); z = .4
    for k in range(3): z = katman(g, -4.4 + k * .25, 4.4 - k * .25, .6 + k * .25, 8.4 - k * .25, z, 3.2, KR, (2, 2, 2, 2), k == 0, DK); k == 1 and sundurma(g, -4.1, 4.1, .85, 8.1, z + .1, .6, 1., YES, (0, 1, 2, 3))
    cati(g, -3.9, 3.9, 1.1, 7.9, z, 2.5, 1.1, KIRZ)


@bina('salon', 22, 17, (0, 10), 12)
def _(g):   # koy konagi: ortada amblemli saat kulesi, iki kirmizi kanat, onde giris sundurmasi
    kaide(g, -17, 17, 3., 17.); z0 = .4
    for s in (-1, 1): x0, x1 = (-17, -3.4) if s < 0 else (3.4, 17); z = katman(g, x0, x1, 4., 16., z0, 4., KR, (4, 3, 4, 3), False, DK, w=1.5, wb=1.6); sundurma(g, x0, x1, 4., 16., z + .2, .8, 1.5, KIRZ, (0,)); z = katman(g, x0, x1, 4., 16., z, 3.6, KR, (4, 3, 4, 3), False, DK, w=1.5, wb=1.5); cati(g, x0, x1, 4., 16., z, 3.6, 1.2, KIRZ)
    z = katman(g, -3.6, 3.6, 3., 11., z0, 8., KR, (0, 0, 0, 0), True, DK); z = katman(g, -3.6, 3.6, 3., 11., z, 6.8, KR, (0, 1, 0, 1), False, DK); cati(g, -3.6, 3.6, 3., 11., z, 2.4, 1.1, KIRZ); pano(g, 0, 2.86, 10., 4.6, 4.6); g.boru([(0, 7, z + 2.2), (0, 7, z + 5.)], .1, DK, 6, AHSAP)
    P_ = (-6.4, 6.4, -.6, 3.); [g.kutu((x, -.2, 2.), (.4, .4, 4.), PARCA, DK, AHSAP) for x in (-6, -2.4, 2.4, 6)]; cati(g, *P_, 4., 1.8, .7, KIRZ); doseme(g, [(-6.6, -.8), (6.6, -.8), (6.6, 3), (-6.6, 3)], .35, GRI); g.kutu((0, -1.1, .12), (6, .9, .24), BETON, GRI)


@bina('gozcu', 19, 5, (0, 3.6), 8)
def _(g):   # ahsap gozcu kulesi + yesil sancak
    for x in (-2.6, 2.6):
        for y in (1., 6.2): g.kutu((x, y, 6.4), (.5, .5, 12.8), PARCA, DK, AHSAP)
    for z in (3.6, 7.4, 11.2): [g.kutu((0, y, z), (5.6, .28, .3), PARCA, DK, AHSAP) for y in (1., 6.2)]; [g.kutu((x, 3.6, z), (.28, 5.4, .3), PARCA, DK, AHSAP) for x in (-2.6, 2.6)]
    if not g.uzak: [g.boru([(s * -2.6, y, 4.), (s * 2.6, y, 11.)], .12, DK, 6, AHSAP) for s in (-1, 1) for y in (6.2,)]
    g.kutu((0, 3.6, 11.5), (7.2, 7.2, .3), PARCA, AHS, AHSAP); [korku(g, a, b, 11.6, DK) for a, b in (((-3.5, .1), (3.5, .1)), ((3.5, .1), (3.5, 7.1)), ((3.5, 7.1), (-3.5, 7.1)), ((-3.5, 7.1), (-3.5, .1)))]
    for x in (-2.6, 2.6):
        for y in (1., 6.2): g.kutu((x, y, 13.4), (.34, .34, 3.6), PARCA, DK, AHSAP)
    cati(g, -2.8, 2.8, .8, 6.4, 15.1, 2.2, 1.1, KIRZ); pano(g, 0, .68, 5.2, 3.6, 5.2); katman(g, -1.6, 1.6, 2., 5.2, 0, 3., KRK, (0, 0, 0, 0), True, DK)


@bina('sundurma', 6, 13, (0, 2), 9)
def _(g):   # ustu kapali gecit 24 m
    for i in range(7): [g.kutu((-12 + i * 4, y, 1.9), (.36, .36, 3.8), PARCA, DK, AHSAP) for y in (0, 4.4)]
    for y in (0, 4.4): g.kutu((0, y, 3.7), (24.6, .3, .34), PARCA, DK, AHSAP)
    cati(g, -12, 12, 0, 4.4, 3.9, 1.7, .9, KIRZ); g.kutu((0, 2.2, .06), (25, 5.2, .14), BETON, GRI)


@bina('kopru', 5, 16, (0, 0), 15)
def _(g): kopru(g, h('#8a6544'), DK)


@bina('arena', 17, 50, (0, 0), 14)
def _(g): arena(g, KRK, YES, h('#8d6a48'))


@bina('mantar', 27, 12, (0, 0), 21)
def _(g):   # resimdeki dev kirmizi mantar: uzun krem sap, yayvan kirmizi-kahve sapka
    c = h('#d9c9a8'); s = h('#a8443a'); don(g, 0, 0, [(3.4, -1.5), (2.5, 1.), (1.9, 6.), (1.75, 12.), (2., 17.), (3., 19.4)], c, 18, SIVA, .8); don(g, 0, 0, [(10.6, 18.6), (7., 19.3), (2.6, 19.6)][::-1], kat_renk(c, .72), 26, SIVA, .9); don(g, 0, 0, [(10.6, 18.5), (10.9, 19.1), (10.4, 20.4), (8.8, 22.6), (6.2, 24.6), (3., 25.8), (.1, 26.2)], s, 26, SIVA, .86)


from kurum import akademi_avlu, hastane_on   # 2026-12-21: akademi + hastane (sehir planinda ev modeli yerine)

@bina('akademi', 11, 13, (0, 6), 31)
def _(g):   # akademi: krem siva + ahsap dikmeli iki katli genis okul, kirmizi-kahve kirma cati, onde giris sundurmasi; avlu talim sahasi
    kaide(g, -10, 10, .8, 11.); z = katman(g, -10, 10, .8, 11., .4, 3.3, KR, (6, 3, 5, 3), True, DK); z = katman(g, -10, 10, .8, 11., z, 3., KR, (7, 3, 6, 3), False, DK)
    cati(g, -10, 10, .8, 11., z, 3.4, 1.2, KIRZ); sundurma(g, -2.6, 2.6, .8, 1, 3.6, .7, 1.8, YES); levha(g, 0, .55, 5.2, 1.5, 1); [feneri(g, s * 1.5, .5, 2.7) for s in (-1, 1)]
    akademi_avlu(g, KRK, YES)


@bina('hastane', 13, 11, (0, 5.4), 32)
def _(g):   # hastane: uc katli ak siva blok, yesil cati, 医 panolu giris; onde sedyeler, carsaflar
    kaide(g, -10, 10, .8, 10.); z = .4
    for k in range(3): z = katman(g, -10, 10, .8, 10., z, 3.1, h('#e4dccb'), (7, 3, 7, 3), k == 0, DK)
    cati(g, -10, 10, .8, 10., z, 3., 1.1, YES); sundurma(g, -2.4, 2.4, .8, 1, 3.5, .7, 1.6, YES); levha(g, 0, .55, 7.6, 1.8, 0); hastane_on(g)
