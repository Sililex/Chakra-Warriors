"""Uzushiogakure kalintilari: kaynakta tam resim yok (kanon: adadaki yikik koy, girdap amblemi); soluk krem yuvarlak kuleler, kizil kiremit koni catilar, girdap levhalari; yaz() yikik halleri kullanir."""
import sys, os; U = os.path.dirname(os.path.abspath(__file__)); UB = os.path.dirname(U); sys.path[:0] = [os.path.join(UB, "suna2"), os.path.join(UB, "ortak_ev")]
import kit; kit.TEX = os.path.join(U, "tex")
from ahsap import *
from kit import RUZGAR
B.clear(); DAM = {}; bina = kayit(B)
KR, KRK, KI, KIK, DK, TS = h('#cfc4ae'), h('#b5a994'), h('#a84a3c'), h('#8a3c34'), h('#7a4a3a'), h('#8f9690')
pen = lambda g, y0, r, z, n, w=1.: [g.kutu((r * math.sin(a), y0 - r * math.cos(a), z), (w, .2, 1.4), PARCA, h('#2c3a44'), BOYA, Matrix.Rotation(a, 3, 'Z')) for a in [2 * math.pi * (k + .5) / n for k in range(n)] if g.kal(r * math.sin(a), y0 - r * math.cos(a), z)]


def girdap(g, x, y, z, r, c=KI):   # duvardaki girdap kabartmasi
    if not g.kal(x, y, z): return
    g.boru([V((x + r * (1 - t) * math.cos(t * 5 * math.pi), y, z + r * (1 - t) * math.sin(t * 5 * math.pi))) for t in [i / 26 for i in range(25)]], .13, c, 5, BOYA)


@bina('ev_a', 12, 6, (0, 5.4), 2)
def _(g): g.silindir(0, 5.4, -2, 8., 4.6, KR, BETON, 20); bant(g, 0, 5.4, 4., 4.6, .4, KIK); pen(g, 5.4, 4.6, 5.9, 8); don(g, 0, 5.4, [(5.8, 7.7), (5.6, 8.1), (3., 10.2), (.1, 12.)], KI, 20, KAYA, .9); g.kutu((0, .86, 1.2), (1.7, .24, 2.5), PARCA, DK, AHSAP); girdap(g, 0, .66, 3.2, .8)


@bina('ev_b', 8, 7, (0, 5), 3)
def _(g): kaide(g, -5.6, 5.6, .8, 8.8); z = katman(g, -5.6, 5.6, .8, 8.8, .4, 3.4, KR, (3, 2, 3, 2), True, DK, m=BETON); cati(g, -5.6, 5.6, .8, 8.8, z, 3.2, 1.1, KI)


@bina('ev_c', 17, 6, (0, 5), 4)
def _(g):
    z = 0.
    for r, b in ((4.4, 5.), (3.9, 4.4), (3.3, 4.)): g.silindir(0, 5, z - (2 if z == 0 else 0), z + b, r, KR, BETON, 20); pen(g, 5, r, z + b * .6, 7); z += b; don(g, 0, 5, [(r + 1.2, z - .3), (r + 1.1, z), (r - .8, z + .8)], KIK, 20, KAYA, .9)
    don(g, 0, 5, [(3.2, z + .2), (1.6, z + 2.), (.1, z + 4.)], KI, 20, KAYA, .9); g.kutu((0, .66, 1.2), (1.7, .24, 2.5), PARCA, DK, AHSAP)


@bina('kucuk', 5, 4, (0, 3.2), 5)
def _(g): kaide(g, -3, 3, .4, 5.8); z = katman(g, -3, 3, .4, 5.8, .4, 2.9, KRK, (2, 1, 1, 1), True, DK, m=BETON); cati(g, -3, 3, .4, 5.8, z, 2., .8, KIK)


@bina('kule', 24, 6, (0, 5), 6)
def _(g): don(g, 0, 5, [(5., -2), (4.4, 2.), (3.4, 12.), (3.6, 15.)], KR, 20, BETON, .85); bant(g, 0, 5, 9., 3.7, .5, KIK); halka_yol(g, 0, 5, 15., 3.4, 1.6, KRK, 20, True); g.silindir(0, 5, 15., 18.6, 2.8, KR, BETON, 20); pen(g, 5, 2.8, 16.9, 6); don(g, 0, 5, [(4., 18.3), (3.8, 18.7), (1.8, 21.), (.1, 24.)], KI, 20, KAYA, .9); girdap(g, 0, .9, 6., 1.5); g.kutu((0, .5, 1.2), (1.8, .5, 2.6), PARCA, DK, AHSAP)


@bina('kemer', 12, 9, (0, 0), 7)
def _(g):   # girdapli koy kapisi
    [g.kutu((s * 7., 0, 3.8), (2.6, 2.6, 9.6), BETON, KR) for s in (-1, 1)]; [g.kal(x, 0, 9.4) and g.kutu((x, 0, 9.4), (2.05, 2., 1.8), BETON, KRK) for x in range(-8, 9, 2)]; [cati(g, s * 7. - 1.4, s * 7. + 1.4, -1.4, 1.4, 10.3, 1.8, .7, KI) for s in (-1, 1)]; girdap(g, 0, -1.15, 9.4, .85)


@bina('salon', 34, 18, (0, 13), 12)
def _(g):   # Uzukage konagi: girdap gibi daralan halkali buyuk kule + iki yan kanat
    Y0 = 13.; z = 0.; g.silindir(0, Y0, -3, 1., 13., TS, BETON, 32)
    for i, (r, b) in enumerate(((11., 6.), (9.2, 5.4), (7.4, 5.), (5.4, 4.6))): g.silindir(0, Y0, z, z + b + 1, r, kat_renk(KR, 1.04 - .04 * (i % 2)), BETON, 32); pen(g, Y0, r, z + 1 + b * .55, 14 - 2 * i, 1.2); z += b; don(g, 0, Y0, [(r + 1.8, z + .6), (r + 1.7, z + 1.), (r - 1.8, z + 2.2)], KI if i % 2 else KIK, 32, KAYA, .9)
    don(g, 0, Y0, [(5.4, z + 1.8), (3.4, z + 4.6), (1.2, z + 7.), (.1, z + 11.)], KI, 32, KAYA, .9); g.kutu((0, Y0 - 11.1, 2.7), (3., .6, 3.6), PARCA, DK, AHSAP); girdap(g, 0, Y0 - 11.4, 6.1, 1.3); [g.kutu((0, Y0 - 13. - k * .6, .7 - k * .3), (5., .7, .5), BETON, TS) for k in range(3)]


@bina('kopru', 5, 24, (0, 0), 15)
def _(g): g.kutu((0, 0, -.5), (30., 5., 1.), BETON, KRK); [g.kutu((0, s * 2.4, .4), (30., .35, .9), BETON, KR) for s in (-1, 1)]; [g.kutu((x, 0, -6), (2.4, 4., 11.), BETON, KRK) for x in (-9, 9)]


@bina('arena', 17, 50, (0, 0), 14)
def _(g): arena(g, KRK, KIK, TS)


for _a in ('ev_a', 'ev_b', 'ev_c', 'kucuk', 'kule', 'kemer', 'salon'):   # kalinti halleri (oyunda cogunlukla bunlar konur)
    for _t in ((1, 2) if _a not in ('kemer', 'salon') else (1,)): B[f'y{_t}_{_a}'] = (lambda f, t: lambda yikik=False, tohum=0, uzak=False, kati=False: f(True, t * 5, uzak, kati))(B[_a], _t)


from kurum import akademi_avlu, hastane_on   # 2026-12-21: akademi + hastane (sehir planinda ev modeli yerine)

@bina('akademi', 11, 13, (0, 6), 31)
def _(g):   # akademi: acik siva iki katli genis bina, kirmizi kiremit, girdap amblemi; avlu talim sahasi
    kaide(g, -10, 10, .8, 11.); z = katman(g, -10, 10, .8, 11., .4, 3.3, KR, (6, 3, 5, 3), True, DK); z = katman(g, -10, 10, .8, 11., z, 3., KR, (7, 3, 6, 3), False, DK)
    cati(g, -10, 10, .8, 11., z, 3.4, 1.2, KI); girdap(g, -5., .66, 4.6, .9); levha(g, 0, .55, 5.2, 1.5, 1); [feneri(g, s * 1.5, .5, 2.7) for s in (-1, 1)]
    akademi_avlu(g, KRK, KIK)


@bina('hastane', 13, 11, (0, 5.4), 32)
def _(g):   # hastane: uc katli ak siva blok, kirmizi cati; onde sedyeler, carsaflar
    kaide(g, -10, 10, .8, 10.); z = .4
    for k in range(3): z = katman(g, -10, 10, .8, 10., z, 3., h('#e6dfd0'), (7, 3, 7, 3), k == 0, DK)
    cati(g, -10, 10, .8, 10., z, 3., 1.1, KI); levha(g, 0, .55, 7.6, 1.8, 0); hastane_on(g)
