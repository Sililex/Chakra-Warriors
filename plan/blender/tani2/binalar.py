"""Tani (Nehirler ulkesi, Tanigakure): resmi kaynak yok; nehir yarigina tutunan tas kaideli, dere yesili kiremitli, kat kat evler (kanon tarif: derin vadi, nehirler)."""
import sys, os; U = os.path.dirname(os.path.abspath(__file__)); UB = os.path.dirname(U); sys.path[:0] = [os.path.join(UB, "suna2"), os.path.join(UB, "ortak_ev")]
import kit; kit.TEX = os.path.join(U, "tex")
from ahsap import *
from kit import RUZGAR
B.clear(); DAM = {}; bina = kayit(B)
KR, TS, TSK, CT, CTK, DK = h('#d0bf9c'), h('#8f8676'), h('#766e62'), h('#4c7a72'), h('#3d655f'), h('#6b4c36')


def tasal(g, x0, x1, y0, y1, b): duvar(g, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], -4., b, TS, (), m=BETON, alt=.8, ust=1.); doseme(g, [(x0 - .2, y0 - .2), (x1 + .2, y0 - .2), (x1 + .2, y1 + .2), (x0 - .2, y1 + .2)], b, TSK)


@bina('ev_a', 12, 8, (0, 5), 2)
def _(g): tasal(g, -5.4, 5.4, .8, 9.4, .5); z = katman(g, -5, 5, 1., 9., .5, 3.2, TS, (2, 2, 2, 2), True, None, m=BETON); z = katman(g, -5.2, 5.2, .8, 9.2, z, 3., KR, (4, 3, 3, 3), False, DK); cati(g, -5.2, 5.2, .8, 9.2, z, 3., 1.2, CT)


@bina('ev_b', 9, 7, (0, 4.6), 3)
def _(g): tasal(g, -6.2, 6.2, .6, 8.2, .5); z = katman(g, -6, 6, .8, 8., .5, 3.2, KR, (3, 2, 3, 2), True, DK); cati(g, -6, 6, .8, 8., z, 3., 1.2, CTK)


@bina('ev_c', 15, 6, (0, 4.4), 4)
def _(g):   # uc katli ince ev, disari tasan ust kat
    tasal(g, -4, 4, .9, 8., .5); z = katman(g, -3.8, 3.8, 1., 7.8, .5, 3.2, TS, (2, 2, 1, 2), True, None, m=BETON); z = katman(g, -3.8, 3.8, 1., 7.8, z, 3., KR, (2, 2, 2, 2), False, DK); sundurma(g, -3.8, 3.8, 1., 7.8, z, .6, 1.2, CTK, (0, 1, 2, 3)); z = katman(g, -4.2, 4.2, .6, 8.2, z, 2.8, KR, (3, 2, 2, 2), False, DK); cati(g, -4.2, 4.2, .6, 8.2, z, 2.8, 1.1, CT)


@bina('kucuk', 6, 4.6, (0, 3.4), 5)
def _(g): tasal(g, -3.4, 3.4, .5, 6.2, .4); z = katman(g, -3.2, 3.2, .7, 6., .4, 2.9, KR, (2, 1, 1, 1), True, DK); cati(g, -3.2, 3.2, .7, 6., z, 2.2, 1., CTK)


@bina('kule', 20, 5, (0, 4.4), 6)
def _(g): tasal(g, -3.8, 3.8, .6, 8.2, .6); z = katman(g, -3.2, 3.2, 1.2, 7.6, .6, 9.4, TS, (1, 1, 1, 1), True, None, m=BETON, zp=6.); g.kutu((0, 4.4, z), (8.2, 8.2, .3), PARCA, DK, AHSAP); balkon(g, -3.6, 3.6, .8, 8., z + .15, .5, DK, (0, 1, 2, 3)); z = katman(g, -2.8, 2.8, 1.6, 7.2, z, 3.2, KR, (2, 2, 2, 2), False, DK); cati(g, -2.8, 2.8, 1.6, 7.2, z, 3.6, 1.8, CT)


@bina('cark', 11, 8, (0, 5), 7)
def _(g):   # su carkli degirmen
    tasal(g, -5, 4, 1., 9., .5); z = katman(g, -5, 4, 1.2, 8.8, .5, 3.4, KR, (3, 0, 3, 2), True, DK); cati(g, -5, 4, 1.2, 8.8, z, 3., 1., CT); n = 16; C = V((5.6, 5., 2.6)); R_ = 4.
    for s in (-.7, .7): g.boru([C + V((s, R_ * math.cos(2 * math.pi * i / n), R_ * math.sin(2 * math.pi * i / n))) for i in range(n + 1)], .16, DK, 5, AHSAP)
    for i in range(n): a = 2 * math.pi * i / n; g.kutu(tuple(C + V((0, (R_ + .1) * math.cos(a), (R_ + .1) * math.sin(a)))), (1.7, .12, .9), PARCA, DK, AHSAP, Matrix.Rotation(a - math.pi / 2, 3, 'X')); i % 2 or g.boru([C, C + V((0, R_ * math.cos(a), R_ * math.sin(a)))], .1, DK, 5, AHSAP)
    g.boru([C - V((1.8, 0, 0)), C + V((1.4, 0, 0))], .24, DK, 8, AHSAP)


@bina('salon', 26, 17, (0, 10), 12)
def _(g):   # kademeli vadi konagi: tas kaide, uc kademe, ortada kule
    tasal(g, -15, 15, 2., 18., 2.); z = katman(g, -14, 14, 3., 17., 2., 4., TS, (6, 4, 6, 4), True, None, m=BETON); g.duz([(-14, 3.0, z - .04), (14, 3.0, z - .04), (14, 17.0, z - .04), (-14, 17.0, z - .04)], BETON, TSK, (0, 0, 1)); sundurma(g, -14, 14, 3., 17., z + .1, .9, 1.8, CTK, (0, 1, 2, 3)); z = katman(g, -11, 11, 4.4, 15.6, z, 3.4, KR, (6, 3, 5, 3), False, DK); balkon(g, -11, 11, 4.4, 15.6, z - 3.2, 1.2, DK, (0,)); cati(g, -11, 11, 4.4, 15.6, z, 3., 1.5, CT); z = katman(g, -4.4, 4.4, 5.6, 14.4, z, 5.4, KR, (2, 2, 2, 2), False, DK, zp=z + 3.); cati(g, -4.4, 4.4, 5.6, 14.4, z, 4.4, 1.8, CT); [g.kutu((0, 1.6 - k * .7, 1.7 - k * .42), (6., .8, .6), BETON, TS) for k in range(5)]
    g.kutu((0, 2.6, 6.8), (3., .3, 2.), PARCA, DK, AHSAP); g.yuz([V((-.9, 2.42, 5.9)), V((.9, 2.42, 5.9)), V((.9, 2.42, 7.7)), V((-.9, 2.42, 7.7))], PARCA, g.at(RUZGAR), (1, 1, 1), V((0, -1, 0)))


@bina('kopru', 5, 24, (0, 0), 15)
def _(g): kopru(g, h('#8a6a4a'), DK, 30., 5., 8.)


@bina('arena', 17, 50, (0, 0), 14)
def _(g): arena(g, TS, CT, h('#8a6a4a'))


from kurum import akademi_avlu, hastane_on   # 2026-12-21: akademi + hastane (sehir planinda ev modeli yerine)

@bina('akademi', 13, 13, (0, 6), 31)
def _(g):   # akademi: tas kaide + siva ust kat, dere yesili kiremit; avlu talim sahasi
    tasal(g, -10.4, 10.4, .6, 11.4, .5); z = katman(g, -10, 10, .8, 11., .5, 3.3, TS, (6, 3, 5, 3), True, None, m=BETON); z = katman(g, -10.2, 10.2, .6, 11.2, z, 3., KR, (7, 3, 6, 3), False, DK)
    cati(g, -10.2, 10.2, .6, 11.2, z, 3.2, 1.2, CT); levha(g, 0, .45, 5.2, 1.5, 1); [feneri(g, s * 1.5, .4, 2.7) for s in (-1, 1)]
    akademi_avlu(g, TS, CTK)


@bina('hastane', 14, 11, (0, 5.4), 32)
def _(g):   # hastane: tas alt kat + iki siva kat, yesil cati; onde sedyeler, carsaflar
    tasal(g, -10.4, 10.4, .6, 10.4, .5); z = katman(g, -10, 10, .8, 10., .5, 3.2, TS, (7, 3, 7, 3), True, None, m=BETON)
    for k in range(2): z = katman(g, -10, 10, .8, 10., z, 3., h('#e0d6c0'), (7, 3, 7, 3), False, DK)
    cati(g, -10, 10, .8, 10., z, 3., 1.1, CT); levha(g, 0, .55, 7.6, 1.8, 0); hastane_on(g)
