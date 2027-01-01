"""Takigakure binalari (refs/taki/Takigakure_Head_Residence.png): turuncu tahta duvar, pembe-kirmizi icbukey sivri catilar, cevre balkon, direkli sundurma, yesil boru; gol ortasinda koklu dev agac."""
import sys, os; U = os.path.dirname(os.path.abspath(__file__)); UB = os.path.dirname(U); sys.path[:0] = [os.path.join(UB, "suna2"), os.path.join(UB, "ortak_ev")]
import kit; kit.TEX = os.path.join(U, "tex")
from ahsap import *
from kit import RUZGAR
B.clear(); DAM = {}; bina = kayit(B)
TH, THK, PB, PBK, DK, YB = h('#a8714a'), h('#8a5a3c'), h('#b8606a'), h('#9c4e5a'), h('#b98a5e'), h('#1f5a5c')


def ayak(g, x0, x1, y0, y1, z, en, h_, c, mahya, n=3, tas=1.2, yuk=2.9):   # yerden kalkik veranda + direkler + genis icbukey cati
    g.kutu(((x0 + x1) / 2, y0 - en / 2, z - .12), (x1 - x0, en, .24), PARCA, DK, AHSAP); korku(g, (x0, y0 - en + .1), ((x0 + x1) / 2 - 1.1, y0 - en + .1), z, DK); korku(g, ((x0 + x1) / 2 + 1.1, y0 - en + .1), (x1, y0 - en + .1), z, DK)
    for i in range(n + 1): g.kutu((x0 + .15 + (x1 - x0 - .3) * i / n, y0 - en + .1, z + yuk / 2 - .4), (.26, .26, yuk + .8), PARCA, DK, AHSAP)
    kavis(g, x0, x1, y0 - en, y1, z + yuk, h_, tas, c, mahya); [g.kutu(((x0 + x1) / 2, y0 - en - .2 - .45 * k, z - .3 - .28 * k), (1.8, .45, .12), PARCA, DK, AHSAP) for k in range(3)]


@bina('ev_a', 11, 8, (0, 5), 2)
def _(g): kaide(g, -5, 5, 2.2, 9., .7); katman(g, -5, 5, 2.2, 9., .7, 2.9, TH, (2, 2, 2, 2), True, DK, m=SIVA, alt_ahsap=2.9); ayak(g, -5, 5, 2.2, 9., .7, 1.8, 5.6, PB, 2.6)


@bina('ev_b', 14, 8, (0, 5), 3)
def _(g):   # iki katli: yanda sivri kulecik
    kaide(g, -6, 6, 2.2, 9.4, .7); katman(g, -6, 6, 2.2, 9.4, .7, 2.9, TH, (3, 2, 3, 2), True, DK, alt_ahsap=2.9); ayak(g, -6, 6, 2.2, 9.4, .7, 1.8, 5., PB, 5., 4); z = katman(g, 2.2, 6.2, 4., 8., 3.6, 4.4, TH, (1, 1, 1, 1), False, DK, zp=5.8); balkon(g, 2.2, 6.2, 4., 8., 5.4, .9, DK, (0, 1)); kavis(g, 2.2, 6.2, 4., 8., z, 5., 1.3, PBK)


@bina('ev_c', 13, 7, (0, 4.4), 4)
def _(g): kaide(g, -4, 4, 1.2, 8., .5); z = katman(g, -4, 4, 1.2, 8., .5, 3., THK, (2, 2, 2, 2), True, DK, alt_ahsap=3.); sundurma(g, -4, 4, 1.2, 8., z + .1, .6, 1.2, PBK, (0, 1, 2, 3)); z = katman(g, -3.6, 3.6, 1.6, 7.6, z, 2.8, TH, (2, 2, 2, 2), False, DK); balkon(g, -3.6, 3.6, 1.6, 7.6, z - 2.6, 1., DK, (0,)); kavis(g, -3.6, 3.6, 1.6, 7.6, z, 5.2, 1.3, PB)


@bina('kucuk', 8, 4.6, (0, 3.4), 5)
def _(g): kaide(g, -3.2, 3.2, .9, 6., .4); z = katman(g, -3.2, 3.2, .9, 6., .4, 2.8, TH, (2, 1, 1, 1), True, DK, alt_ahsap=2.8); kavis(g, -3.2, 3.2, .9, 6., z, 4.4, 1.1, PBK)


@bina('kule', 19, 4.4, (0, 3.6), 6)
def _(g):   # resmin solundaki yuvarlak sivri catili kule
    g.silindir(0, 3.6, -1., .8, 3.3, GRI, BETON, 16); g.silindir(0, 3.6, .8, 10.4, 2.6, TH, SIVA, 16); [g.silindir(0, 3.6, z, z + .3, 2.8, DK, BETON, 16) for z in (3.6, 6.8, 10.2)]; halka_yol(g, 0, 3.6, 7.1, 2.6, 1.3, DK, 16, True); don(g, 0, 3.6, [(4.2, 10.1), (3., 11.2), (2., 13.), (1.1, 15.6), (.1, 19.)], PB, 16, KAYA, .9); g.kutu((0, 1.02, 2.), (1.5, .2, 2.4), PARCA, THK, AHSAP)
    [g.kutu((2.62 * math.sin(a), 3.6 - 2.62 * math.cos(a), z), (.9, .16, 1.), PARCA, h('#2c2624'), AHSAP, Matrix.Rotation(a, 3, 'Z')) for z in (5.2, 8.7) for a in (0., 1.57, 3.14, 4.71)]


@bina('salon', 20, 17, (0, 10), 12)
def _(g):   # konak: genis orta cati, iki yanda sivri kuleli balkon, ortada 滝 levhasi, yesil borular
    kaide(g, -9, 9, 4., 16., 1.); katman(g, -9, 9, 4., 16., 1., 3.4, TH, (4, 3, 4, 3), True, DK, alt_ahsap=3.4); ayak(g, -9.6, 9.6, 4., 16., 1., 2.6, 8.4, PB, 13., 3, 1.6, 3.4)
    for s in (-1, 1): x = s * 10.6; z = katman(g, x - 2.6, x + 2.6, 7., 12.2, -.6, 8.6, THK, (0, 0, 0, 0), False, DK, alt_ahsap=8.6); g.kutu((x, 9.6, z), (7.4, 7.4, .24), PARCA, DK, AHSAP); balkon(g, x - 3.4, x + 3.4, 6.2, 13., z + .12, .2, DK, (0, 1, 2, 3)); z2 = katman(g, x - 2., x + 2., 7.6, 11.6, z, 3.2, TH, (1, 1, 1, 1), False, DK); [g.kutu((x + a * 3.3, 9.6 + b * 3.3, z + 1.6), (.26, .26, 3.2), PARCA, DK, AHSAP) for a in (-1, 1) for b in (-1, 1)]; kavis(g, x - 3.4, x + 3.4, 6.2, 13., z2, 7., 1.3, PB)
    g.kutu((0, 1.9, 6.1), (3.6, .5, 2.4), PARCA, h('#c8952c'), AHSAP); g.yuz([V((-1.2, 1.62, 5.1)), V((1.2, 1.62, 5.1)), V((1.2, 1.62, 7.1)), V((-1.2, 1.62, 7.1))], PARCA, g.at(RUZGAR), (1, 1, 1), V((0, -1, 0)))
    for s in (-1, 1): g.boru([V((s * 1.6, 1.8, 6.1)), V((s * 5., 1.5, 5.4)), V((s * 10., 1.5, 5.2))], .16, YB, 7, BOYA); g.boru([V((s * .9, 2., 7.)), V((s * 2., 4.4, 8.4)), V((s * 3., 8.6, 12.)), V((s * 3., 10., 13.))], .16, YB, 7, BOYA)


@bina('kopru', 5, 22, (0, 0), 15)
def _(g): kopru(g, DK, THK, 30., 3.6, 8.)


@bina('arena', 17, 50, (0, 0), 14)
def _(g): arena(g, h('#b59a7a'), PBK, h('#9a744e'))


from kurum import akademi_avlu, hastane_on   # 2026-12-21: akademi + hastane (sehir planinda ev modeli yerine)

@bina('akademi', 13, 13, (0, 6), 31)
def _(g):   # akademi: turuncu tahta iki katli genis bina, pembe-kirmizi icbukey cati, cevre balkon; avlu talim sahasi
    kaide(g, -10, 10, .8, 11., .6); z = katman(g, -10, 10, .8, 11., .6, 3.3, TH, (6, 3, 5, 3), True, DK); z = katman(g, -10, 10, .8, 11., z, 3., TH, (7, 3, 6, 3), False, DK)
    balkon(g, -10, 10, .8, 11., 3.9, 1.2, DK); kavis(g, -10, 10, .8, 11., z, 4.4, 1.5, PB, 2.); levha(g, 0, .55, 5.4, 1.5, 1); [feneri(g, s * 1.5, .5, 2.7) for s in (-1, 1)]
    akademi_avlu(g, THK, PBK, tente_c=YB)


@bina('hastane', 15, 11, (0, 5.4), 32)
def _(g):   # hastane: uc katli acik tahta blok, icbukey cati; onde sedyeler, carsaflar
    kaide(g, -10, 10, .8, 10., .6); z = .6
    for k in range(3): z = katman(g, -10, 10, .8, 10., z, 3., h('#d9b996'), (7, 3, 7, 3), k == 0, DK)
    kavis(g, -10, 10, .8, 10., z, 3.8, 1.4, PB, 2.); levha(g, 0, .55, 7.8, 1.8, 0); hastane_on(g)
