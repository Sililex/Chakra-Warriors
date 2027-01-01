"""Kumogakure binalari (refs/koyler/kumogakure.png): kaya ignesi tepesinde yuvarlak govde, yukari dogru acilan PANELLI kaseler (turuncu / zeytin / yesil),
aralarinda mavi cerceveli cam kusak, beyaz sivali alt kat, dam bahcesi, ince korkuluk, tepede anten. Govde parcalari Suna kitinden."""
import sys, os; U = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(U), 'suna2'))
import kit; kit.TEX = os.path.join(U, 'tex')
from govde import *
B.clear(); DAM = {}
BEY, BEYG, TUR, TURK, ZEY, YES, SARI, MAV, KRM = h('#ddd8c8'), h('#b9b6aa'), h('#b4703f'), h('#97592f'), h('#8f7f4c'), h('#4f7d68'), h('#c0a35c'), h('#3f6288'), h('#c9b48e')


def bina(ad, H, R, m, t=1):
    def d(fn):
        def k(yikik=False, tohum=0, uzak=False, kati=False):
            g = Ag(t * 17 + tohum, yikik, None, H, R, m, uzak); g.kati = kati; fn(g); moloz(g); return bitir(g, ad)
        B[ad] = k; return k
    return d


def panel(g, y, r0, r1, z, b, c, n=30, x=0.):   # iki yaricap arasi kaplama: levha levha, aralarinda koyu derz
    if g.uzak: return don(g, x, y, [(r0, z), (r1, z + b)], c, 18, BETON, .9)
    for i in range(n):
        a0, a1, e = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n, .035 / max(r0, r1)
        P = lambda a, t: V((x + (r0 + (r1 - r0) * t) * math.sin(a), y - (r0 + (r1 - r0) * t) * math.cos(a), z + b * t)); dn = V((math.sin((a0 + a1) / 2), -math.cos((a0 + a1) / 2), 0)); N = dn * b - V((0, 0, r1 - r0))
        if not g.kal(*P((a0 + a1) / 2, .5)): continue
        k = .93 + .12 * ((i * 7 + int(z * 3)) % 5) / 4
        for t0, t1 in ((0, .5), (.5, 1)): g.yuz([P(a0 + e, t0), P(a1 - e, t0), P(a1 - e, t1), P(a0 + e, t1)], BETON, [((a0 + u * (a1 - a0)) * r1 / 4, (z + b * v) / 4) for u, v in ((0, t0), (1, t0), (1, t1), (0, t1))], [kat_renk(c, k * (.86 + .14 * q)) for q in (t0, t0, t1, t1)], N)
        g.yuz([P(a0 - e, 0), P(a0 + e, 0), P(a0 + e, 1), P(a0 - e, 1)], BETON, [(0, 0), (.01, 0), (.01, 1), (0, 1)], kat_renk(c, .48), N)


def kase(g, y, r0, r1, z, b, c, n=30, isik=8, x=0.):   # yukari acilan kase + ust agiz + altinda sari bilezik ve lambalar
    don(g, x, y, [(r0 - .35, z - .35), (r0 + .12, z - .3), (r0 + .12, z), (r0 - .05, z + .02)], SARI, n, BETON, .95); panel(g, y, r0, r1, z, b, c, n, x)
    don(g, x, y, [(r1, z + b), (r1 + .12, z + b + .08), (r1 + .12, z + b + .42), (r1 - .5, z + b + .42), (r1 - .5, z + b + .1)], KRM, n, BETON, 1.)
    if not g.uzak:
        for i in range(isik):
            a = 2 * math.pi * (i + .5) / isik; p = r0 + (r1 - r0) * .3; X, Y = cev(a, p + .16, y, x); g.kal(X, Y, z + b * .3) and g.silindir(X, Y, z + b * .3 - .3, z + b * .3 + .02, .13, h('#efe9d2'), BETON, 10)
    return z + b + .42


def cami(g, y, r, z, b, n=18, x=0., satir=3):   # mavi cerceveli cam kusak
    g.silindir(x, y, z, z + b, r - .1, h('#7fa3b5'), BETON, 18 if g.uzak else 36, kapak=False)
    if g.uzak: return
    for i in range(n):
        a = 2 * math.pi * i / n; X, Y = cev(a, r, y, x); g.kal(X, Y, z + b / 2) and g.kutu((X, Y, z + b / 2), (.16, .16, b), BETON, MAV, None, Matrix.Rotation(a, 3, 'Z'))
    for k in range(satir + 1): q = z + b * k / satir; don(g, x, y, [(r - .1, q - .06), (r + .07, q - .06), (r + .07, q + .06), (r - .1, q + .06)], MAV, 36, BETON, 1.)


def alt_kat(g, y, r, z, b, kapi=True, n=9, c=BEY, x=0.):   # beyaz sivali govde, kucuk kavisli pencereler
    P = daire(r, 30, x=x, yb=y); L = cerceve(P, n, .85, 1.15, z + b * .55, 'cam'); duvar(g, P, z, z + b, c, girisli(P, L, z=z) if kapi else L, alt=.86, ust=.95)
    don(g, x, y, [(r, z + .0), (r + .35, z), (r + .35, z + .45), (r, z + .5)], BEYG, 30, BETON, 1.) if not kapi else None


def teras(g, y, r, z, ad=None, ra=0., ray=True, x=0.):   # dam / balkon: tas taban, cim halkasi, mavi korkuluk
    doseme(g, daire(r, 30, x=x, yb=y), z, h('#8a8f62') if ad else BEYG)
    if ray and not g.uzak:
        n = int(r * 3)
        for i in range(n): a = 2 * math.pi * i / n; X, Y = cev(a, r - .25, y, x); g.kal(X, Y, z + .4) and g.kutu((X, Y, z + .42), (.07, .07, .84), BETON, MAV)
        don(g, x, y, [(r - .31, z + .8), (r - .19, z + .8), (r - .19, z + .92), (r - .31, z + .92)], MAV, 36, BETON, 1.)
    if ad and not g.uzak: DAM[ad] = [y, round(r - 1., 2), round(z, 2)]


def etek(g, y, r0, r1, z, b, c, n=30, x=0.):   # asagi acilan etek cati
    panel(g, y, r1, r0, z, b, c, n, x); don(g, x, y, [(r1 - .4, z - .12), (r1 + .05, z - .1), (r1 + .05, z + .1), (r1, z + .12)], kat_renk(c, .6), n, BETON, 1.); don(g, x, y, [(r0 - .4, z - .3), (r1, z - .1)], kat_renk(AHSK, .8), n, BETON, 1.)


def anten(g, y, z, b=3., x=0.):
    g.boru([(x, y, z), (x, y, z + b)], .07, h('#5d6468'), 6); [g.boru([(x - q, y, z + b * t), (x + q, y, z + b * t)], .04, h('#5d6468'), 5) for q, t in ((.5, .6), (.32, .8))]


def kaide(g, y, r, x=0.): temel(g, daire(r, 30, x=x, yb=y), BEYG)


@bina('kase_a', 17, 9, (0, 7.6), 2)
def _(g):   # resmin solundaki: etek cati ustunde beyaz kat, turuncu kase, cam, ikinci kase, bahce
    y, r = 7.6, 5.8; kaide(g, y, r); alt_kat(g, y, r, .35, 3.2); etek(g, y, r - .3, r + 1.7, 3.2, 1.2, YES); g.silindir(0, y, 4.2, 6.2, r - .5, BEY, SIVA, 30, kapak=False); z = kase(g, y, r - .4, r + 1.5, 6.2, 2.2, TUR); doseme(g, daire(r + 1., 30, yb=y), z - .1, BEYG)
    cami(g, y, r - .6, z - .1, 2.3); z = kase(g, y, r - .6, r + .5, z + 2.5, 1.5, TUR); teras(g, y, r, z - .1, 'kase_a')


@bina('kase_b', 23, 8, (0, 6.8), 3)
def _(g):   # uc kademeli ince kule, tepede cam odasi + anten
    y, r = 6.8, 4.9; kaide(g, y, r); alt_kat(g, y, r, .35, 4.); z = kase(g, y, r - .1, r + 1.8, 4.7, 2.1, ZEY); teras(g, y, r + 1.3, z - .1); cami(g, y, r - 1., z - .1, 2.); z = kase(g, y, r - 1., r + .4, z + 2.2, 1.5, TUR); teras(g, y, r - .1, z - .1)
    g.silindir(0, y, z - .1, z + 1.6, r - 2., BEY, SIVA, 26, kapak=False); cami(g, y, r - 2.1, z + 1.6, 1.4, 12, satir=2); z = kase(g, y, r - 2.1, r - 1.2, z + 3.2, .9, TURK, 22, 5); doseme(g, daire(r - 1.7, 24, yb=y), z - .1, YES); anten(g, y, z, 3.2)


@bina('yayvan', 11, 10, (0, 8.6), 4)
def _(g):   # genis alcak: beyaz govde, yesil etek + sarkan bahce
    y, r = 8.6, 7.8; kaide(g, y, r); alt_kat(g, y, r, .35, 3.6, n=13); don(g, 0, y, [(r, 4.), (r + .5, 4.1), (r + .5, 4.6), (r, 4.7)], SARI, 34, BETON, 1.); cami(g, y, r - .4, 4.6, 1.8, 24, satir=2); etek(g, y, r - 1., r + .9, 6.4, 1.1, YES, 36); teras(g, y, r - 1.1, 7.5, 'yayvan')


@bina('yuvar', 9, 6.4, (0, 5.4), 5)
def _(g):   # kucuk ev: tek kase
    y, r = 5.4, 4.; kaide(g, y, r); alt_kat(g, y, r, .35, 3., n=7); z = kase(g, y, r, r + 1.2, 3.6, 1.6, TUR, 24, 6); teras(g, y, r + .8, z - .1, 'yuvar'); g.silindir(0, y, z - .1, z + 1.6, 1.5, BEY, SIVA, 18); g.silindir(0, y, z + 1.6, z + 1.85, 1.9, YES, BETON, 18)


@bina('etekli', 10, 6.6, (0, 5.8), 6)
def _(g):   # kucuk ev: yesil etek catili iki kademe
    y, r = 5.8, 4.4; kaide(g, y, r); alt_kat(g, y, r, .35, 3., n=8); etek(g, y, r - .7, r + 1.3, 3.2, 1.1, YES, 26); g.silindir(0, y, 4.2, 4.8, r - .8, BEY, SIVA, 26, kapak=False); cami(g, y, r - .9, 4.8, 1.5, 14, satir=2); etek(g, y, 1.6, r + .1, 6.3, 1.3, ZEY, 24); g.silindir(0, y, 7.5, 8.2, 1.7, BEY, SIVA, 18); g.silindir(0, y, 8.2, 8.5, 2., TURK, BETON, 18); anten(g, y, 8.5, 1.6)


@bina('ikili', 14, 8.6, (0, 7.2), 7)
def _(g):   # iki kase ust uste, ortasi camli (orta boy ev)
    y, r = 7.2, 5.2; kaide(g, y, r); alt_kat(g, y, r, .35, 3.4, n=9); z = kase(g, y, r, r + 1.8, 4.1, 1.8, ZEY); teras(g, y, r + 1.3, z - .1, 'ikili'); cami(g, y, r - .7, z - .1, 2.1); etek(g, y, r - 1.9, r + .4, z + 2., 1.2, TUR); doseme(g, daire(r - 1.9, 26, yb=y), z + 3.2, BEYG); g.silindir(0, y, z + 3.2, z + 4.3, 1.6, BEY, SIVA, 18); g.silindir(0, y, z + 4.3, z + 4.6, 2., YES, BETON, 18)


@bina('kuleli', 19, 7, (0, 6.), 8)
def _(g):   # beyaz uzun silindir + genis tabak dam (resmin altindaki yuvarlak blok)
    y, r = 6., 4.9; kaide(g, y, r)
    for k in range(3): alt_kat(g, y, r, .35 + k * 3.6, 3.6, k == 0, 9); k and don(g, 0, y, [(r, .2 + k * 3.6), (r + .3, .25 + k * 3.6), (r + .3, .6 + k * 3.6), (r, .7 + k * 3.6)], SARI, 30, BETON, 1.)
    z = kase(g, y, r, r + 1.1, 11.4, 1.2, TURK); teras(g, y, r + .7, z - .1); g.silindir(-1.2, y, z - .1, z + 1.8, 1.7, BEY, SIVA, 20); g.silindir(-1.2, y, z + 1.8, z + 2.1, 2.1, TUR, BETON, 20); anten(g, y + 1.8, z, 3., 1.6)
