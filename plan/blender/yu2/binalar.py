"""Yugakure binalari (refs/koyler/yugagakure.png): krem siva, turuncu kiremit, alt kat sundurmali kaplica evleri, gozetleme kulesi, 忍 yazili dev ahsap kapi, citler."""
import sys, os; U = os.path.dirname(os.path.abspath(__file__)); UB = os.path.dirname(U); sys.path[:0] = [os.path.join(UB, 'suna2'), os.path.join(UB, 'ortak_ev')]
import kit; kit.TEX = os.path.join(U, 'tex')
from ahsap import *
B.clear(); DAM = {}; bina = kayit(B)
KR, KRK, TU, TUK, DK, TS = h('#dccaa8'), h('#c8b48e'), h('#b4583a'), h('#9a4636'), h('#75563c'), h('#a89c88')
from kit import RUZGAR


@bina('ev_a', 11, 8, (0, 5.4), 2)
def _(g):   # resmin solundaki: iki kat, onde ikinci catili kanat
    kaide(g, -7, 7, .6, 11.); z = katman(g, -7, 7, 3.4, 11., .4, 3.4, KR, (3, 2, 3, 2), False, DK); z = katman(g, -7, 7, 3.4, 11., z, 3.1, KR, (3, 2, 3, 2), False, DK); cati(g, -7, 7, 3.4, 11., z, 3., 1.2, TU, 'besik'); z = katman(g, -3.4, 6., .8, 4., .4, 3.6, KR, (2, 1, 0, 1), True, DK); cati(g, -3.4, 6., .8, 4.4, z, 1.9, 1., TUK)


@bina('ev_b', 8, 7, (0, 4.4), 3)
def _(g): kaide(g, -6, 6, .6, 8.2); z = katman(g, -6, 6, .6, 8.2, .4, 3.3, KR, (3, 2, 3, 2), True, DK); cati(g, -6, 6, .6, 8.2, z, 2.7, 1.1, TUK)


@bina('ev_c', 11, 6.6, (0, 4.6), 4)
def _(g): kaide(g, -5, 5, .7, 8.7); z = katman(g, -5, 5, .7, 8.7, .4, 3.4, KR, (2, 2, 2, 2), True, DK); sundurma(g, -5, 5, .7, 8.7, z + .1, .7, 1.4, TUK, (3, 0, 1)); z = katman(g, -5, 5, .7, 8.7, z, 3., KR, (3, 2, 3, 2), False, DK); cati(g, -5, 5, .7, 8.7, z, 2.8, 1.1, TU)


@bina('kucuk', 6, 4.4, (0, 3.2), 5)
def _(g): kaide(g, -3.8, 3.8, .5, 6.1); z = katman(g, -3.8, 3.8, .5, 6.1, .4, 3., KRK, (2, 1, 1, 1), True, DK); cati(g, -3.8, 3.8, .5, 6.1, z, 2.3, .9, TU, 'besik')


@bina('kule', 19, 5, (0, 4.2), 6)
def _(g):   # resmin sagindaki kule
    kaide(g, -3.9, 3.9, .4, 8.2); z = katman(g, -3.6, 3.6, .7, 7.9, .4, 5., KR, (1, 1, 1, 1), True, None); sundurma(g, -3.6, 3.6, .7, 7.9, z, .7, 1.1, TUK, (0, 1, 2, 3)); z = katman(g, -3.3, 3.3, 1., 7.6, z, 4.6, KR, (1, 1, 1, 1), False, None, w=1.2, wb=1.6); g.kutu((0, 4.3, z), (8., 8., .3), PARCA, DK, AHSAP); z = katman(g, -3.5, 3.5, .8, 7.8, z, 3.2, KR, (2, 2, 2, 2), False, DK, w=1.2, wb=1.5); cati(g, -3.5, 3.5, .8, 7.8, z, 2.6, 1.1, TU)


@bina('han', 14, 12, (0, 8), 7)
def _(g):   # kaplica hani: uzun uc katli, kademeli saclar, balkon
    kaide(g, -11, 11, 1.2, 14.); z = katman(g, -11, 11, 1.2, 14., .4, 3.5, KR, (6, 3, 5, 3), True, DK); sundurma(g, -11, 11, 1.2, 14., z + .1, .8, 1.6, TUK, (0, 1, 2, 3)); z = katman(g, -10.4, 10.4, 1.8, 13.4, z, 3.1, KR, (6, 3, 5, 3), False, DK); balkon(g, -10.4, 10.4, 1.8, 13.4, z + .1, 1.2, DK, (0,)); z = katman(g, -9., 9., 3., 12.2, z, 3., KR, (5, 2, 4, 2), False, DK); cati(g, -9., 9., 3., 12.2, z, 3.2, 1.4, TU)


@bina('cardak', 5, 4, (0, 2.6), 8)
def _(g):   # meydan citir: dort direkli cati + masa
    [g.kutu((x, y, 1.5), (.26, .26, 3.), PARCA, DK, AHSAP) for x in (-2.4, 2.4) for y in (.6, 4.6)]; cati(g, -2.4, 2.4, .6, 4.6, 3., 1.4, .7, TUK); g.kutu((0, 2.6, .8), (2.4, 1.1, .12), PARCA, AHS, AHSAP); [g.kutu((s * 1., 2.6, .4), (.14, .9, .8), PARCA, DK, AHSAP) for s in (-1, 1)]; [g.kutu((0, 2.6 + s * 1.1, .44), (2.4, .4, .1), PARCA, AHS, AHSAP) for s in (-1, 1)]


@bina('kapi', 24, 16, (0, 0), 9)
def _(g):   # dev kaplica kapisi: iki kalin gogus direk, kavisli ust panel (忍), uclari kivrik kirisler, kirmizi fenerler
    W = 9.; C1, C2 = h('#8f6a48'), h('#a98760')
    for s in (-1, 1): g.silindir(s * W, 0, -1., 17.2, 1.25, C1, SIVA, 16); g.silindir(s * W, 0, -.5, 1.4, 1.6, TS, BETON, 16); [g.silindir(s * W, 0, z, z + .4, 1.36, DK, BETON, 16) for z in (5., 10.)]
    ey = lambda x: 15.4 + 2.6 * (1 - (x / 9.) ** 2)
    for i in range(12):
        x0, x1 = -9 + i * 1.5, -7.5 + i * 1.5; xm = (x0 + x1) / 2; z0, z1 = ey(xm) - 2.2, ey(xm) + 2.; a = math.atan2(ey(x1) - ey(x0), 1.5); g.kutu((xm, 0, (z0 + z1) / 2), (1.62, 1., z1 - z0), PARCA, kat_renk(C2, .94 + .08 * (i % 2)), AHSAP, Matrix.Rotation(-a, 3, 'Y') if False else None)
        g.kutu((xm, 0, z1 + .2), (1.8, 1.5, .5), PARCA, DK, AHSAP, Matrix.Rotation(-a, 3, 'Y')); g.kutu((xm, 0, z0 - .1), (1.8, 1.3, .4), PARCA, DK, AHSAP, Matrix.Rotation(-a, 3, 'Y'))
    for s in (-1, 1):
        from mathutils import geometry as _geo
        T = [V((s * x, 0, zz)) for x, zz in ((6.6, 17.2), (9.4, 16.3), (12., 16.1), (14.4, 16.9), (16., 18.6), (16.6, 21.))]; Q = []
        for i in range(5): a_, b_, c_, d_ = T[max(i - 1, 0)], T[i], T[i + 1], T[min(i + 2, 5)]; Q += [.5 * (2 * b_ + (c_ - a_) * t + (2 * a_ - 5 * b_ + 4 * c_ - d_) * t * t + (3 * b_ - a_ - 3 * c_ + d_) * t ** 3) for t in ((0, .5) if g.uzak else (0, .25, .5, .75))]
        Q.append(T[-1]); boynuz(g, Q, [1.12 * (1 - i / (len(Q) - 1)) ** .5 + .1 for i in range(len(Q))], C1, 10)
        g.boru([V((s * 6.8, 0, 13.2)), V((s * 13.6, 0, 12.2))], .6, C1, 10, AHSAP, PARCA); cati(g, min(s * 9.4, s * 14.6), max(s * 9.4, s * 14.6), -1.2, 1.2, 14.2, 1., .5, DK, 'besik') if False else None
        for x in (12.6,):
            g.boru([V((s * x, 0, 12.2)), V((s * x, 0, 10.9))], .05, DK, 5, AHSAP); don(g, s * x, 0, [(.35, 8.1), (.85, 8.6), (.95, 9.6), (.85, 10.4), (.35, 10.9)], h('#b8402f'), 14, SIVA, 1.); g.silindir(s * x, 0, 7.9, 8.15, .42, DK, BETON, 10); g.silindir(s * x, 0, 10.85, 11.1, .42, DK, BETON, 10)
    for yy in (-.56, .56): n = (0, -1) if yy < 0 else (0, 1); e = 1 if yy < 0 else -1; g.yuz([V((-1.9 * e, yy, 15.9)), V((1.9 * e, yy, 15.9)), V((1.9 * e, yy, 19.7)), V((-1.9 * e, yy, 19.7))], PARCA, g.at(RUZGAR), (1, 1, 1), V((*n, 0)))
    if not g.uzak: don(g, 0, 0, [(0, 20.2), (1.1, 20.4), (.5, 21.2), (.12, 23.)], DK, 10, BETON, 1.)


@bina('cit', 2, 7, (0, 0), 10)
def _(g):   # 12 m ahsap korkuluk
    [g.kutu((-6 + i * 2.4, 0, .6), (.24, .24, 1.3), PARCA, DK, AHSAP) for i in range(6)]; [g.kutu((0, 0, z), (12.2, .14, .16), PARCA, C_, AHSAP) for z in (.5, 1.05)]


C_ = h('#8f6a48')


@bina('salon', 20, 15, (0, 9), 12)
def _(g):   # kaplica koyunun konagi: uc kademeli, ortasi yukselen
    kaide(g, -15, 15, 1.6, 17., 1., TS); z = katman(g, -14.4, 14.4, 2.4, 16.4, 1., 3.8, KR, (8, 4, 6, 4), True, DK); sundurma(g, -14.4, 14.4, 2.4, 16.4, z + .1, .9, 1.8, TUK, (0, 1, 2, 3)); z = katman(g, -11., 11., 4., 15., z, 3.4, KR, (6, 3, 5, 3), False, DK); balkon(g, -11., 11., 4., 15., z - 3.2, 1.3, DK, (0,)); cati(g, -11., 11., 4., 15., z, 2.6, 1.4, TU); z = katman(g, -4.4, 4.4, 5., 13., z, 5., KR, (2, 2, 2, 2), False, DK, zp=z + 2.8); cati(g, -4.4, 4.4, 5., 13., z, 2.8, 1.4, TUK)
    [g.kutu((x, .6, 2.6), (.4, .4, 4.4), PARCA, DK, AHSAP) for x in (-4, 4)]; cati(g, -4.4, 4.4, .3, 2.6, 4.6, 1.5, .8, TU); [g.kutu((0, 1. - k * .6, .75 - k * .33), (5., .7, .5), BETON, TS) for k in range(3)]


@bina('kopru', 5, 16, (0, 0), 15)
def _(g): kopru(g, h('#97704c'), DK)


@bina('arena', 17, 50, (0, 0), 14)
def _(g): arena(g, KRK, TU, h('#9a744e'))


from kurum import akademi_avlu, hastane_on   # 2026-12-21: akademi + hastane (sehir planinda ev modeli yerine)

@bina('akademi', 11, 13, (0, 6), 31)
def _(g):   # akademi: iki katli genis krem siva bina, kiremit kizili besik cati; avlu talim sahasi
    kaide(g, -10, 10, .8, 11.); z = katman(g, -10, 10, .8, 11., .4, 3.3, KR, (6, 3, 5, 3), True, DK); z = katman(g, -10, 10, .8, 11., z, 3., KR, (7, 3, 6, 3), False, DK)
    cati(g, -10, 10, .8, 11., z, 3.6, 1.2, TU, 'besik'); levha(g, 0, .55, 5.2, 1.5, 1); [feneri(g, s * 1.5, .5, 2.7) for s in (-1, 1)]
    akademi_avlu(g, KRK, TUK)


@bina('hastane', 13, 11, (0, 5.4), 32)
def _(g):   # hastane: uc katli acik siva blok; onde sedyeler, carsaflar
    kaide(g, -10, 10, .8, 10.); z = .4
    for k in range(3): z = katman(g, -10, 10, .8, 10., z, 3., h('#ece2cc'), (7, 3, 7, 3), k == 0, DK)
    cati(g, -10, 10, .8, 10., z, 3., 1.1, TU); levha(g, 0, .55, 7.6, 1.8, 0); hastane_on(g)
