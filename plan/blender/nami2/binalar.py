"""Nami no Kuni kasabasi (refs/nami/Land_of_Waves.png, Great_Naruto_Bridge.png): bitisik alcak carsi siralari (yamali teneke / tahta cati: gri, yesil, mor, pas kirmizisi), halkali kule, sivri kubbeli kulecik, buyuk kirmizi catili ev, kiremit kapili uzun kopru."""
import sys, os; U = os.path.dirname(os.path.abspath(__file__)); UB = os.path.dirname(U); sys.path[:0] = [os.path.join(UB, "suna2"), os.path.join(UB, "ortak_ev")]
import kit; kit.TEX = os.path.join(U, "tex")
from ahsap import *
from kit import RUZGAR
B.clear(); DAM = {}; bina = kayit(B)
KR, KRK, KO, KI, YE, GR, MO, DK, TS = h('#cbb894'), h('#a89274'), h('#7a5c48'), h('#96533f'), h('#66775a'), h('#75787c'), h('#75606c'), h('#5e4636'), h('#9c968a')


@bina('ev_a', 12, 9, (0, 6), 2)
def _(g):   # resmin onundeki buyuk kirmizi besik catili ev
    kaide(g, -7, 7, .8, 11.); z = katman(g, -7, 7, .8, 11., .4, 3.4, KR, (4, 3, 3, 3), True, DK); z = katman(g, -7, 7, .8, 11., z, 2.6, KR, (5, 3, 4, 3), False, DK); cati(g, -7, 7, .8, 11., z, 4.8, 1.2, KI, 'besik')


@bina('ev_b', 9, 7, (0, 4.6), 3)
def _(g): kaide(g, -4.4, 4.4, .6, 8.4); z = katman(g, -4.4, 4.4, .6, 8.4, .4, 3., KRK, (2, 2, 2, 2), True, DK); z = katman(g, -4.4, 4.4, .6, 8.4, z, 2.5, KR, (3, 2, 2, 2), False, DK); cati(g, -4.4, 4.4, .6, 8.4, z, 2.6, .9, YE, 'besik')


def sira(ad, R_, t, n=3):   # bitisik carsi dukkanlari
    @bina(ad, 6, n * 2.6, (0, 3.2), t)
    def _(g):
        kaide(g, -n * 2.6, n * 2.6, .4, 6.2, .25, TS, .1)
        for i in range(n): x = (i - (n - 1) / 2) * 5.2; b = 2.7 + .35 * ((i * 7 + t) % 3); z = katman(g, x - 2.6, x + 2.6, .4, 6.2, .25, b, (KRK, KO, KR)[(i + t) % 3], (1, i == n - 1, 1, i == 0), True, DK, kapi_x=x + (.9 if i % 2 else -.9)); cati(g, x - 2.6, x + 2.6, .4, 6.2, z, 1.6, .35, R_[i % len(R_)], 'besik'); sundurma(g, x - 2.4, x + 2.4, .4, 6.2, z - .2, .5, 1.5, R_[(i + 1) % len(R_)], (0,))


sira('sira_a', (GR, YE, MO), 4); sira('sira_b', (KI, GR, MO), 5); sira('sira_c', (MO, YE, KI, GR), 6, 4)


@bina('kucuk', 6, 4.2, (0, 3), 7)
def _(g): kaide(g, -3, 3, .4, 5.6, .25); z = katman(g, -3, 3, .4, 5.6, .25, 2.7, KO, (2, 1, 1, 1), True, DK, alt_ahsap=2.7); cati(g, -3, 3, .4, 5.6, z, 1.9, .7, GR, 'besik')


@bina('kule', 18, 5, (0, 5), 8)
def _(g):   # sivri kubbeli kulecik
    g.silindir(0, 5, -1, 8., 3.4, KRK, SIVA, 18); don(g, 0, 5, [(4.6, 7.6), (4.4, 8.), (3., 9.4), (2.6, 9.6)], MO, 18, KAYA, .9); g.silindir(0, 5, 9.4, 12.6, 2.4, KR, SIVA, 18); don(g, 0, 5, [(3.2, 12.4), (2.9, 13.4), (2.1, 14.8), (1.1, 15.8), (.4, 16.6), (.1, 18.6)], MO, 18, KAYA, .9); g.kutu((0, 1.62, 1.2), (1.6, .2, 2.4), PARCA, DK, AHSAP)
    [g.kutu((r * math.sin(a), 5 - r * math.cos(a), z), (.8, .16, 1.3), PARCA, h('#39434a'), BOYA, Matrix.Rotation(a, 3, 'Z')) for z, r, n in ((5., 3.4, 6), (11., 2.4, 6)) for a in [2 * math.pi * i / n for i in range(n)]]


@bina('salon', 34, 10, (0, 10), 12)
def _(g):   # kasabanin ortasindaki halkali kule (belediye)
    Y0 = 10.; g.silindir(0, Y0, -2, 1.2, 9., TS, BETON, 28); z = 1.2
    for i, (r, b) in enumerate(((7.4, 4.2), (6.8, 4.), (6.2, 3.8), (5.2, 3.4), (4., 5.), (3.4, 4.2))):
        g.silindir(0, Y0, z, z + b, r, kat_renk(KO, 1.15 - .05 * (i % 2)), SIVA, 24); n = 10 if i < 4 else 6; [g.kutu((r * math.sin(a), Y0 - r * math.cos(a), z + b * .5), (1., .18, 1.3), PARCA, h('#2f3538'), BOYA, Matrix.Rotation(a, 3, 'Z')) for a in [2 * math.pi * (k + .5) / n for k in range(n)]]; z += b; don(g, 0, Y0, [(r + 1.3, z - .3), (r + 1.2, z), (r - .9, z + .9)], GR if i % 2 else MO, 24, KAYA, .9)
    don(g, 0, Y0, [(4., z), (3.6, z + 1.6), (2.2, z + 3.2), (.6, z + 4.), (.14, z + 6.)], GR, 24, KAYA, .9); g.kutu((0, Y0 - 7.5, 2.5), (2.2, .4, 2.8), PARCA, DK, AHSAP)
    for a in range(4): q = math.pi / 4 + a * math.pi / 2; g.boru([V((9.4 * math.sin(q), Y0 - 9.4 * math.cos(q), .6)), V((7.2 * math.sin(q), Y0 - 7.2 * math.cos(q), 6.))], .3, DK, 6, AHSAP)


@bina('buyuk_kopru', 12, 30, (0, 0), 13)
def _(g):   # Buyuk Kopru'nun 30 m'lik parcasi (beton doseme, ayak, korkuluk)
    g.kutu((0, 0, -.5), (30., 12., 1.), BETON, TS); [g.kutu((0, s * 5.8, .55), (30., .4, 1.1), BETON, KR) for s in (-1, 1)]; [g.kutu((x, 0, -8.5), (3., 9., 15.), BETON, kat_renk(TS, .85)) for x in (0,)]
    if not g.uzak: [g.kutu((-13.5 + i * 9, s * 5.8, .9), (.7, .7, 1.8), BETON, TS) for i in range(4) for s in (-1, 1)]


@bina('kopru_kapi', 14, 9, (0, 0), 14)
def _(g): [g.kutu((0, s * 6.2, 4.), (1.2, 1.2, 10.), PARCA, KI, AHSAP) for s in (-1, 1)]; g.kutu((0, 0, 8.2), (1., 14.6, .8), PARCA, KI, AHSAP); cati(g, -2., 2., -7.4, 7.4, 9., 2.4, 1.2, h('#b0623a'), 'kirma'); g.kutu((0, 0, 7.), (.3, 3.4, 1.4), PARCA, KR, BOYA)


@bina('kopru', 5, 16, (0, 0), 15)
def _(g): kopru(g, h('#8a6c50'), DK, 30., 4.6, 6.)


@bina('iskele', 3, 14, (0, 0), 16)
def _(g): g.kutu((0, 0, 0), (26., 3.4, .24), PARCA, h('#8a6c50'), AHSAP); [g.silindir(-12 + i * 4, s * 1.5, -5., .7, .18, DK, BETON, 7) for i in range(7) for s in (-1, 1)]


@bina('arena', 17, 50, (0, 0), 14)
def _(g): arena(g, KR, KI, h('#8a6c50'))


from kurum import akademi_avlu, hastane_on   # 2026-12-21: akademi + hastane (sehir planinda ev modeli yerine)

@bina('akademi', 11, 13, (0, 6), 31)
def _(g):   # akademi (kasaba okulu): iki katli genis tahta-siva bina, pas kirmizisi besik cati; avlu talim sahasi
    kaide(g, -10, 10, .8, 11.); z = katman(g, -10, 10, .8, 11., .4, 3.3, KR, (6, 3, 5, 3), True, DK); z = katman(g, -10, 10, .8, 11., z, 2.8, KR, (7, 3, 6, 3), False, DK)
    cati(g, -10, 10, .8, 11., z, 4.2, 1.2, KI, 'besik'); levha(g, 0, .55, 5., 1.5, 1); [feneri(g, s * 1.5, .5, 2.7) for s in (-1, 1)]
    akademi_avlu(g, TS, KO)


@bina('hastane', 13, 11, (0, 5.4), 32)
def _(g):   # hastane: uc katli acik siva blok, gri teneke cati; onde sedyeler, carsaflar
    kaide(g, -10, 10, .8, 10.); z = .4
    for k in range(3): z = katman(g, -10, 10, .8, 10., z, 3., h('#e2d9c6'), (7, 3, 7, 3), k == 0, DK)
    cati(g, -10, 10, .8, 10., z, 2.8, 1.1, GR); levha(g, 0, .55, 7.4, 1.8, 0); hastane_on(g)
