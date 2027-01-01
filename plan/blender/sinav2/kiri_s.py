"""Olum Batakligi (Kiri) yapilari: siste yol gosteren fener kulesi (aday isiga gore yururu), kazikli sinir citi, su ustu tahta yol, giris kapisi. Kiri'nin tas + kubbe dili, dokular kiri2."""
import sys, os; U = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(U), 'kiri2'))
from binalar import *
B.clear(); DAM.clear(); KOYU, TAHTA, YOS = h('#4d4038'), h('#7d6a55'), h('#5f6d49')


def giris(g, c, w=5.6, b=5., y=-.2, damc=TEAL):   # tas soveli cikinti, cift kanat kapi, kiremit sundurma, iki fener
    g.kutu((0, y + 1.6, b / 2), (w, 3.4, b), SIVA, c); g.kutu((0, y + 1.5, b + .15), (w + .7, 3.9, .4), BETON, TASG)
    for s in (-1, 1): g.kutu((s * 1.05, y - .16, 1.9), (2., .18, 3.6), PARCA, h('#6b4b38'), KAPI); g.kutu((s * 2.4, y - .3, 2.1), (.5, .6, 4.2), BETON, TASG); feneri(g, s * 2.4, y - .7, 3.2)
    g.kutu((0, y - .3, 4.05), (5.4, .6, .5), BETON, TASG); [g.duz([(-w * .62, y - 1.9, b + .1), (w * .62, y - 1.9, b + .1), (w * .5, y + 1.6, b + 1.5), (-w * .5, y + 1.6, b + 1.5)][::k], KAYA, kat_renk(damc, 1 if k > 0 else .5), (0, -.35 * k, k)) for k in (1, -1)]
    [g.boru([(s * w * .55, y - 1.7, 0), (s * w * .55, y - 1.7, b + .15)], .16, KOYU, 8, AHSAP) for s in (-1, 1)]


@bina('kule', 66, 13, (0, 12), 31)
def _(g):
    y = 12.; don(g, 0, y, [(13.4, -3.5), (12.6, -.2), (12.1, .3)], kat_renk(TASG, .8), 36, BETON, .7); doseme(g, daire(12.2, 36, yb=y), .32, TASG); z = kat_kat(g, y, 10.6, .35, 3, TASK, 3.6, 13, 1.35, yv=36)
    for a in range(9): t = a * 6.2832 / 9 + .35; X, Y = cev(t, 10.9, y); g.kal(X, Y, 5) and g.kutu((X, Y, z / 2), (1.3, 1.5, z), SIVA, kat_renk(TASK, .9), R=Matrix.Rotation(t, 3, 'Z'))
    sacakli(g, y, 10.8, z + .3, TEAL, 1.8, 1.2, False, n=36); doseme(g, daire(10.4, 36, yb=y), z + 1.4, TASG); z = kat_kat(g, y, 7.6, z + 1.4, 6, TAS, 3.3, 10, 1.2, False, yv=30)
    don(g, 0, y, [(7.6, z - .2), (8., z), (8., z + .9), (7.5, z + 1.1)], kat_renk(TAS, .88), 30); sacakli(g, y, 7.7, z + 1.2, MOR, 1.4, 1., False, n=30); doseme(g, daire(7.4, 30, yb=y), z + 2.1, TASG); z = kat_kat(g, y, 5.3, z + 2.1, 4, TASP, 3.3, 8, 1.1, False, yv=26)
    halka_yol(g, 0, y, z + .3, 5.3, 2., TASG, 26, True); g.silindir(0, y, z + .3, z + 1.3, 4., TASG, BETON, 24); g.silindir(0, y, z + 1.3, z + 5., 3.5, h('#ffe2a0'), BETON, 24, kapak=False)   # fener odasi
    for i in range(12): t = i * .5236; X, Y = cev(t, 3.62, y); g.kal(X, Y, z + 3) and g.kutu((X, Y, z + 3.15), (.22, .22, 3.7), BETON, KOYU, None, Matrix.Rotation(t, 3, 'Z'))
    mkubbe(g, y, 4., z + 5.2, 3., MOR, tas=1.3, n=28); g.boru([(0, y, z + 8.5), (0, y, z + 12.)], .13, h('#5d6468'), 6); boru_(g, y, 7.6, -1.9, 13, 32); boru_(g, y, 7.6, 2.3, 13, 32)
    bayrakli(g, y, 7.6, -.42, 31., 2.5, 9., h('#3d4657')); bayrakli(g, y, 7.6, .42, 31., 2.5, 9., h('#3d4657'), None); giris(g, kat_renk(TASK, .94)); levha(g, 0, y - 10.75, 8.4, 2.2, RUZGAR)


@bina('kapi', 13, 9, (0, 0), 32)
def _(g):   # batakligin agzi: suya oturan iki tas ayak, aralarinda kutuk kiris + halat, muhur seritleri
    for s in (-1, 1):
        don(g, s * 6.2, 0, [(2.6, -4.), (2.2, .4), (1.9, 1.)], kat_renk(TASG, .72), 20, BETON, .8); tambur(g, 0, 1.85, 1., 7., TASK, 0, x=s * 6.2, n=20); [don(g, s * 6.2, 0, [(1.84, q - .15), (2.05, q), (2.05, q + .3), (1.84, q + .45)], kat_renk(TASK, .82), 20, BETON, 1.) for q in (3.2, 5.6)]
        mkubbe(g, 0, 1.9, 8.2, 1.6, MOR, x=s * 6.2, tas=.7, n=20); sancak(g, s * 6.2, -1.9, 7.4, 1.7, 4.6, h('#3d4657'), RUZGAR if s < 0 else None); feneri(g, s * 4.1, -.3, 5.6)
    g.boru([(-7.4, 0, 7.2), (0, 0, 7.45), (7.4, 0, 7.2)], .38, KOYU, 10, AHSAP); g.boru([(-6.4, 0, 6.), (0, 0, 6.05), (6.4, 0, 6.)], .24, KOYU, 9, AHSAP); g.boru([(-4.4 + i * .8, -.4, 6.9 - .55 * math.sin(3.1416 * i / 11)) for i in range(12)], .11, h('#cbb98c'), 6)
    for i in range(1, 11): x = -4.4 + i * .8; zz = 6.85 - .55 * math.sin(3.1416 * i / 11); i % 2 and bez(g, [(x - .22, -.42, zz), (x + .22, -.42, zz)], [(x - .22, -.42, zz - 1.1), (x + .22, -.42, zz - 1.1)], h('#ece4cf'), sark=0)
    levha(g, 0, -.45, 8.7, 1.9, RUZGAR); g.kutu((0, 0, 7.7), (.4, .4, 1.2), PARCA, KOYU, AHSAP)


@bina('kazik', 5, 6, (0, 0), 33)
def _(g):   # 12 m sinir citi: suya cakili sivri kutukler, iki sira halat, muhur kagitlari
    R = random.Random(5); m = 7 if g.uzak else 15
    for i in range(m): x = -6 + 12 * (i + .5) / m; b = 3.4 + R.uniform(-.5, .7); q = R.uniform(-.18, .18); r = (.2 + R.uniform(0, .07)) * (1.7 if g.uzak else 1); g.boru([(x, 0, -3.5), (x + q * .4, q * .3, .5)], r * 1.05, kat_renk(YOS, .7), 6, AHSAP); g.boru([(x + q * .4, q * .3, .5), (x + q, q, b)], r, kat_renk(TAHTA, R.uniform(.75, 1.05)), 6, AHSAP); g.boru([(x + q, q, b), (x + q * 1.1, q, b + .7)], r, h('#a08a6c'), 6, AHSAP, PARCA, .02)
    if not g.uzak:
        for z in (1.5, 2.7): [g.boru([(-6, -.32 * s, z), (-2, -.34 * s, z - .12), (2, -.32 * s, z + .06), (6, -.32 * s, z)], .07, h('#b7a57c'), 5) for s in (-1, 1)]
        for x in (-4.4, -1.1, 2.6, 4.9): bez(g, [(x - .2, -.42, 2.7), (x + .2, -.42, 2.7)], [(x - .2, -.42, 1.7), (x + .2, -.42, 1.7)], h('#ece4cf'), sark=0)


@bina('yol', 3, 6, (0, 0), 34)
def _(g):   # 12 m tahta yol parcasi (x boyunca, 3.4 m en; ust kot 0): suya inen capraz bagli ayaklar
    R = random.Random(8); m = 6 if g.uzak else 30
    for i in range(m): x = -6 + 12 * (i + .5) / m; (R.random() > .05 or g.kati or g.uzak) and g.kutu((x, R.uniform(-.1, .1) * (not g.kati), -.07 + R.uniform(-.02, .02) * (not g.kati)), (12 / m * (.9 if not g.kati else 1), 3.4, .13), PARCA, kat_renk(TAHTA, R.uniform(.72, 1.08)), AHSAP)
    [g.kutu((0, s * 1.35, -.27), (12, .24, .28), PARCA, KOYU, AHSAP) for s in (-1, 1)]
    for x in (-4.5, 0, 4.5):
        for s in (-1, 1): g.boru([(x, s * 1.5, -5.), (x, s * 1.45, .9 if x else .1)], .17, KOYU, 7, AHSAP); g.boru([(x, s * 1.5, -5.), (x, s * 1.5, -.9)], .2, kat_renk(YOS, .75), 7, AHSAP)
        g.boru([(x, -1.5, -.5), (x, 1.5, -1.7)], .08, KOYU, 5, AHSAP)
    if not g.uzak and not g.kati: [g.boru([(-6, s * 1.45, .7), (-4.5, s * 1.45, .78), (0, s * 1.45, .55), (4.5, s * 1.45, .78), (6, s * 1.45, .7)], .045, h('#b7a57c'), 5) for s in (-1, 1)]
