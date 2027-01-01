"""Shimogakure binalari (refs/koyler/shimogakure.png): koyu ahsap + tas govde, kar ortulu genis sacakli catilar, kademeli teras ustunde konak, torii, pencemsi dev buz agaci."""
import sys, os; U = os.path.dirname(os.path.abspath(__file__)); UB = os.path.dirname(U); sys.path[:0] = [os.path.join(UB, 'suna2'), os.path.join(UB, 'ortak_ev')]
import kit; kit.TEX = os.path.join(U, 'tex')
from ahsap import *
B.clear(); DAM = {}; bina = kayit(B)
AH, AHA, CT, DK, TS, KARR = h('#6c5c50'), h('#80705f'), h('#4c5058'), h('#43382f'), h('#7c7e82'), h('#d8dde6')
from kit import RUZGAR


def ev(g, x0, x1, y0, y1, n, pen, tas=1.4, cb=2., tip='kirma', sac=(), b=3., z=.5, ka=True, kapi=True, c=AH, kar=1.):
    ka and kaide(g, x0, x1, y0, y1, z, TS, .4)
    for k in range(n): z = katman(g, x0, x1, y0, y1, z, b, c, pen, k == 0 and kapi, DK, alt_ahsap=.9, ara=2.6, w=1.4, wb=1.1); k in sac and sundurma(g, x0, x1, y0, y1, z + .1, .5, 1.5, CT, (0, 1, 2, 3), 1.)
    cati(g, x0, x1, y0, y1, z, cb, tas, CT, tip, kar); return z


@bina('ev_a', 10, 7.4, (0, 4.8), 2)
def _(g): ev(g, -5.6, 5.6, .9, 8.9, 2, (3, 2, 3, 2), sac=(0,))


@bina('ev_b', 6, 7, (0, 4.2), 3)
def _(g): ev(g, -6, 6, .8, 7.8, 1, (4, 2, 3, 2), b=3.2, cb=2.2)


@bina('ev_c', 12, 8, (0, 5.4), 4)
def _(g): ev(g, -6.4, 6.4, 1., 10., 1, (4, 3, 3, 3), b=3.2, cb=.9, tas=1.8); ev(g, -4.6, 4.6, 2.2, 8.8, 2, (3, 2, 2, 2), z=4.1, ka=False, kapi=False, b=2.9, cb=2.)


@bina('uzun', 7, 10, (0, 4.6), 5)
def _(g): ev(g, -8.6, 8.6, .8, 8.4, 1, (6, 2, 5, 2), b=3.3, cb=2.3)


@bina('kucuk', 6, 4.6, (0, 3.2), 6)
def _(g): ev(g, -3.7, 3.7, .6, 5.9, 1, (2, 1, 2, 1), b=2.9, cb=1.9, tas=1.1)


@bina('kule', 16, 6, (0, 4.8), 7)
def _(g): ev(g, -4.4, 4.4, .6, 9., 4, (2, 2, 2, 2), sac=(0, 1, 2), b=2.9, cb=2.2, tas=1.4)


@bina('salon', 36, 30, (0, 22), 12)
def _(g):   # kademeli tas teras ustunde genis konak kumesi
    P = lambda w, d, y: [(-w, y), (w, y), (w, y + d), (-w, y + d)]
    for w, d, y, z0, z1 in ((30., 36., 4., -1.5, 5.), (23., 27., 9., 5., 10.)): duvar(g, P(w, d, y), z0, z1, TS, (), m=BETON, alt=.8, ust=1.); duvar(g, otele(P(w, d, y), .25), z1 - .5, z1 + .3, kat_renk(TS, 1.1), (), m=BETON, alt=1, ust=1); doseme(g, P(w, d, y), z1, KARR)
    # basamaklar yurunur (0,25 m; 2026-12-27 Discord: ikinci setin basamaklari 1 m'ydi, kapiya cikilmiyordu)
    for k in range(20): f_ = -6.9 + k * .45; g.kutu((0, (f_ + 4.3) / 2, .125 + k * .25), (8., 4.3 - f_, .25), BETON, kat_renk(TS, 1.05 + .06 * (k % 2)))
    for k in range(10): g.kutu((0, 1.2 + k * .9, 5.25 + k * .5), (7., 8.8 - .0 * k, .5), BETON, kat_renk(TS, 1.05 + .06 * (k % 2))) if False else None
    for k in range(20): f_ = 4.25 + k * .21; g.kutu((0, (f_ + 9.2) / 2, 5.125 + k * .25), (7., 9.2 - f_, .25), BETON, kat_renk(TS, 1.05 + .06 * (k % 2)))
    for y, z, w in ((3.9, 5.15, 8.), (8.95, 10.15, 7.)): g.kutu((0, y, z), (w, .7, .3), BETON, kat_renk(TS, 1.1))   # esik tasi: teras kenarindaki 30 cm'lik bordur merdivenin agzinda takiyordu
    for x in (-23., 23.): ev(g, x - 5., x + 5., 8., 16., 1, (2, 1, 2, 1), z=5.3, ka=False, kapi=False, b=3.2); ev(g, x - 4.4, x + 4.4, 26., 34., 2, (2, 2, 2, 2), z=5.3, ka=False, kapi=False, b=3.)
    for x in (-15., 15.): ev(g, x - 5.4, x + 5.4, 15., 25., 2, (2, 2, 2, 2), z=10.3, ka=False, kapi=False, sac=(0,))
    z = 10.3; z = katman(g, -10., 10., 14., 31., z, 4., AH, (5, 4, 5, 4), True, DK, alt_ahsap=1.2); sundurma(g, -10., 10., 14., 31., z + .1, .7, 2., CT, (0, 1, 2, 3), 1.); z = katman(g, -8.6, 8.6, 15.4, 29.6, z, 3.6, AH, (5, 4, 4, 4), False, DK); sundurma(g, -8.6, 8.6, 15.4, 29.6, z + .1, .7, 2., CT, (0, 1, 2, 3), 1.); z = katman(g, -6.4, 6.4, 17.4, 27.6, z, 3.4, AHA, (4, 3, 3, 3), False, DK); cati(g, -6.4, 6.4, 17.4, 27.6, z, 2.4, 1.9, CT, 'kirma', 1.); z = katman(g, -2.6, 2.6, 20., 25., z + 1.2, 3.4, AHA, (2, 2, 2, 2), False, DK, zp=z + 2.8, wb=1.); cati(g, -2.6, 2.6, 20., 25., z, 1.8, 1.3, CT, 'kirma', 1.); g.boru([(0, 22.5, z + 1.6), (0, 22.5, z + 4.4)], .1, DK, 6, AHSAP)
    g.kal(0, 14, 20) and g.yuz([V((-1.5, 12.2, 15.)), V((1.5, 12.2, 15.)), V((1.5, 12.2, 17.8)), V((-1.5, 12.2, 17.8))], PARCA, g.at(RUZGAR), (1, 1, 1), V((0, -1, 0)))


@bina('torii', 12, 8, (0, 0), 8)
def _(g):   # kar ortulu ahsap gecit kapisi
    for s in (-1, 1): g.silindir(s * 5., 0, -1., 9., .62, DK, SIVA, 12); g.silindir(s * 5., 0, -.5, .9, .85, TS, BETON, 12)
    for i in range(7): x = -6.9 + i * 2.3; e = (x / 6.9) ** 2 * .9; e2 = ((x + .1) / 6.9) ** 2; a = math.atan2(2 * x / 6.9 ** 2 * .9, 1); g.kutu((x, 0, 9.4 + e), (2.44, 1.1, .8), PARCA, DK, AHSAP, Matrix.Rotation(-a, 3, 'Y')); g.kutu((x, 0, 9.95 + e), (2.5, 1.5, .34), SIVA, KARR, None, Matrix.Rotation(-a, 3, 'Y'))
    g.kutu((0, 0, 7.2), (11.6, .7, .6), PARCA, DK, AHSAP); g.kutu((0, 0, 8.2), (1., .6, 1.5), PARCA, DK, AHSAP); g.kutu((0, -.5, 5.9), (1.8, .16, 2.2), PARCA, AHA, AHSAP)


@bina('buz', 190, 110, (0, 0), 9)
def _(g):   # ufuktaki dev buz agaci (resmin sagi): kalin govdeden uc kol; her kolun ucundan asagi kivrilan ust uste pence buzlar
    BZ, BZA = h('#aebfd2'), h('#d6dfea'); nn = 8 if g.uzak else 14; kt = 1 if g.uzak else 2
    boynuz(g, [V((0, 0, -30)), V((3, 0, 0)), V((6, 0, 26)), V((2, 0, 52)), V((0, 0, 78)), V((0, 0, 100))], [74, 56, 42, 36, 34, 22], BZ, nn * 2, .5)
    for i in range(9): a = i * .7; boynuz(g, [V((math.cos(a) * 64, math.sin(a) * 60, -16)), V((math.cos(a) * 44, math.sin(a) * 42, 14)), V((math.cos(a + .2) * 31, math.sin(a + .2) * 30, 52)), V((math.cos(a + .3) * 22, math.sin(a + .3) * 22, 92))], [17, 12, 9, 5], BZ, nn // 2 + 2, .4)   # govde damarlari
    for ax, ay, rx, top, r0 in ((-74., -6., 50., 158., 25.), (6., 8., 42., 176., 26.), (82., -4., 54., 150., 25.)):
        boynuz(g, [V((ax * .05, ay * .2, 60.)), V((ax * .3, ay * .4, 100.)), V((ax * .65, ay * .7, top - 34.)), V((ax, ay, top - 14.))], [r0, r0 * .95, r0 * .9, r0 * .6], BZ, nn, .4)
        for s in range(kt + 1):   # katman katman pence
            nk = (13, 10, 6)[s]
            for i in range(nk):
                a = 2 * math.pi * (i + s * .5) / nk + .3 * math.sin(i * 2.1); L = rx * (1., .74, .46)[s] * (1 + .14 * math.sin(i * 3.7)); z0 = top + (-8, 0, 5)[s]; w = rx * (.27, .27, .28)[s]; d = V((math.cos(a), math.sin(a) * .85, 0)); Y, R = [], []
                for k in range(7): t = k / 6; f = t * 1.85; Y.append(V((ax, ay, z0)) + d * (L * math.sin(f)) + V((0, 0, -L * .9 * (1 - math.cos(f)) - 9 * t ** 3 + 4 * math.sin(math.pi * t)))); R.append(w * ((1 - t) ** .62) * (1 - .25 * (1 - t) ** 4) + .12)
                boynuz(g, Y, R, (BZ, BZA, BZA)[s], 5 if g.uzak else 8, .35)


@bina('kopru', 5, 16, (0, 0), 15)
def _(g): kopru(g, h('#8b8d92'), DK, dip=26.)


@bina('cit', 2, 7, (0, 0), 10)
def _(g): [g.kutu((-6 + i * 2.4, 0, .6), (.24, .24, 1.3), PARCA, DK, AHSAP) for i in range(6)]; [g.kutu((0, 0, z), (12.2, .14, .16), PARCA, AH, AHSAP) for z in (.5, 1.05)]; g.kutu((0, 0, 1.18), (12.2, .22, .1), SIVA, KARR)


@bina('arena', 17, 50, (0, 0), 14)
def _(g): arena(g, TS, KARR, h('#6c5c50'))


from kurum import akademi_avlu, hastane_on   # 2026-12-21: akademi + hastane (sehir planinda ev modeli yerine)

@bina('akademi', 11, 13, (0, 6), 31)
def _(g):   # akademi: koyu ahsap + tas iki katli genis bina, kar ortulu genis sacakli kirma cati; avlu talim sahasi
    ev(g, -10, 10, .9, 11., 2, (6, 3, 5, 3), sac=(0,), b=3.2, cb=2.6, tas=1.6); levha(g, 0, .6, 5.2, 1.5, 1); [feneri(g, s * 1.5, .55, 2.7) for s in (-1, 1)]
    akademi_avlu(g, TS, CT)


@bina('hastane', 14, 11, (0, 5.4), 32)
def _(g):   # hastane: uc katli acik ahsap blok, karli cati; onde sedyeler, carsaflar
    ev(g, -10, 10, .9, 10., 3, (7, 3, 7, 3), sac=(0, 1), b=3., cb=2.4, tas=1.5, c=AHA); levha(g, 0, .6, 7.6, 1.8, 0); hastane_on(g)
