"""Amegakure binalari (refs/koyler/amegakure.png): yagmur altinda koyu beton sanayi kuleleri; kademeli silindir / pahli blok govde, halka platform + korkuluk,
yukari tirmanan kalin borular, tepede baca + anten + kirmizi lamba, tek tuk yanan sari pencere. Catida agac yok."""
import sys, os; U = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(U), 'suna2'))
import kit; kit.TEX = os.path.join(U, 'tex')
from govde import *
B.clear(); DAM = {}
GR, GRA, GRK, GY, BOR, BORA, KIZ, DEM = h('#6d7478'), h('#7f868a'), h('#565c61'), h('#6a756f'), h('#5f676d'), h('#7b8389'), h('#7a4448'), h('#474c51')
LAMBA = KARA


def amblem(g, y, r, z, R):   # govdenin egrisine oturan yuvarlak 雨 amblemi
    uv = g.at(RUZGAR); u0, v0 = min(q[0] for q in uv), min(q[1] for q in uv); u1, v1 = max(q[0] for q in uv), max(q[1] for q in uv); n = 24
    if not g.kal(0, y - r, z): return
    nok = lambda a, k: (R * .84 * k * math.cos(a), R * k * math.sin(a)); P3 = lambda q: V((q[0], y - math.sqrt(r * r - q[0] ** 2) - .07, z + q[1])); U3 = lambda q: (u0 + (u1 - u0) * (.5 + q[0] / R * .5 * .99), v0 + (v1 - v0) * (.5 + q[1] / R * .5 * .95))
    for k0, k1 in ((0, .5), (.5, 1.)):
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; Q = [nok(a, k1), nok(b, k1), nok(b, k0), nok(a, k0)] if k0 else [nok(a, k1), nok(b, k1), (0, 0)]
            g.yuz([P3(q) for q in Q], PARCA, [U3(q) for q in Q], (1, 1, 1), V((0, -1, 0)))


def bina(ad, H, R, m, t=1):
    def d(fn):
        def k(yikik=False, tohum=0, uzak=False, kati=False):
            g = Ag(t * 19 + tohum, yikik, None, H, R, m, uzak); g.kati = kati; fn(g); moloz(g); return bitir(g, ad)
        B[ad] = k; return k
    return d


def acik(g, n, o):   # pencerelerin bir bolumu yanar; digerleri koyu panjur
    return [i for i in range(n) if (i * 7 + g.t * 3) % 10 < o * 10]


def sil(g, y, r, z, b, c, n=5, kapi=False, x=0., yv=28, o=.5, w=1., faz=0.):   # silindir kat blogu
    P = daire(r, yv, x=x, yb=y); T = uzunluk(P)[-1]; L = [((T * (i + .5) / n + faz) % T, z + b * .5, w, 1.4, 'cam') for i in acik(g, n, o)]; L = girisli(P, L, z=z) if kapi else L; duvar(g, P, z, z + b, c, L, alt=.8 if kapi else .94, ust=.9); return z + b


def blok(g, y0, w, d, pah, z, b, c, n=2, kapi=False, x=0., o=.5, faz=0):   # pahli kose blok
    P = [(x + a, y0 + e) for a, e in ((-w / 2 + pah, 0), (w / 2 - pah, 0), (w / 2, pah), (w / 2, d - pah), (w / 2 - pah, d), (-w / 2 + pah, d), (-w / 2, d - pah), (-w / 2, pah))]; U_ = uzunluk(P); L = []
    for j, i in enumerate((0, 2, 4, 6)):
        le = U_[i + 1] - U_[i]
        for k in range(n):
            if (j * 5 + k * 3 + g.t + faz) % 10 < o * 10 and not (kapi and i == 0): L.append((U_[i] + le * (k + .5) / n, z + b * .5, 1.1, 1.5, 'cam'))
    if kapi: L.append(((U_[1]) / 2, z, 1.5, 2.4, 'kapi'))
    duvar(g, P, z, z + b, c, L, alt=.8 if kapi else .95, ust=.9); return P, z + b


def platform(g, y, r, z, en=1.3, c=GRA, x=0.):   # halka platform + demir korkuluk
    don(g, x, y, [(r - .05, z - .9), (r + en, z - .25), (r + en, z + .1), (r - .4, z + .12)], c, 28, BETON, .95)
    if g.uzak: return
    n = int(r * 2.6)
    for i in range(n): a = 2 * math.pi * i / n; X, Y = cev(a, r + en - .12, y, x); g.kal(X, Y, z) and g.kutu((X, Y, z + .6), (.07, .07, 1.), PARCA, DEM, DUZ)
    for e in (.6, 1.08): don(g, x, y, [(r + en - .16, z + e), (r + en - .06, z + e), (r + en - .06, z + e + .08), (r + en - .16, z + e + .08)], DEM, 28, BETON, 1.)


def kplat(g, P, z, en=1., c=GRA):   # blok cevresi silme / teras
    duvar(g, otele(P, en), z - .7, z + .1, c, (), m=BETON, t=.5, alt=.9, ust=1); doseme(g, otele(P, en), z + .1, kat_renk(c, .9))


def dam(g, y, r, z, c=GRK, x=0.): don(g, x, y, [(r - .02, z - .5), (r + .3, z - .4), (r + .3, z + .7), (r - .2, z + .7), (r - .25, z + .1)], GRA, 28, BETON, 1.); doseme(g, daire(r - .2, 28, x=x, yb=y), z + .1, c)


def anten(g, x, y, z, b):   # tepe anteni + kirmizi lamba
    if not g.kal(x, y, z): return
    g.silindir(x, y, z, z + b * .4, .42, GRK, BETON, 10); g.silindir(x, y, z + b * .4, z + b * .72, .22, GRA, BETON, 8); g.silindir(x, y, z + b * .72, z + b, .09, DEM, BETON, 6); g.kutu((x, y, z + b + .25), (.5, .5, .5), PARCA, (1, 1, 1), LAMBA)


def baca(g, x, y, z, b, r=1.2, c=GRK, lam=True):
    g.silindir(x, y, z, z + b, r, c, SIVA, 16); g.silindir(x, y, z + b - .5, z + b + .15, r + .2, GRA, BETON, 16)
    if lam: g.silindir(x + r * .7, y, z + b, z + b + 1.4, .07, DEM, BETON, 6); g.kutu((x + r * .7, y, z + b + 1.5), (.45, .45, .45), PARCA, (1, 1, 1), LAMBA)


def boru3(g, Y, r, c=BORA, hal=True):   # kalin boru: dirsekleri yuvarlatilmis hat, halka flanslar
    Q = [V(Y[0])]
    for a, b, d in zip(Y, Y[1:], Y[2:]):
        a, b, d = V(a), V(b), V(d); u, w = (a - b).normalized(), (d - b).normalized(); k = min(r * 1.9, (a - b).length * .48, (d - b).length * .48)
        for t in (0, .25, .5, .75, 1.) if not g.uzak else (0, 1.): p, q = b + u * k, b + w * k; Q.append(p.lerp(b, t).lerp(b.lerp(q, t), t))
    Q.append(V(Y[-1])); orta = Q[len(Q) // 2]
    if not g.kal(*orta): return
    g.boru(Q, r, c, 8 if g.uzak else 14, 0, BETON)
    if hal and not g.uzak:
        for a, b in zip(Y, Y[1:]):
            a, b = V(a), V(b); l = (b - a).length; d = (b - a).normalized(); n = max(1, int(l / 6.5))
            for i in range(n): m = a + d * l * (i + .5) / n; g.boru([m - d * .22, m + d * .22], r * 1.16, kat_renk(c, .86), 14, 0, BETON, None, True)


def lento(g, y0, z, x=0., w=3.): g.kutu((x, y0 - .7, z), (w, 1.5, .18), BETON, GRA); g.uzak or g.kutu((x, y0 - .2, z + .45), (.9, .25, .3), PARCA, (1, 1, 1), CAM)   # kapi sacagi + isik


@bina('kule_a', 46, 8.6, (0, 8), 2)
def _(g):   # kademeli silindir, iki platform, tirmanan boru
    y = 8.; temel(g, daire(7.4, 28, yb=y), GRK); z = sil(g, y, 7.4, .35, 7., GR, 6, True); z = sil(g, y, 7.4, z, 8., GR, 6, False, o=.4, faz=3); platform(g, y, 7.4, z); z = sil(g, y, 6., z, 9., GRA, 5, o=.4); z = sil(g, y, 6., z, 8., GRA, 5, o=.3, faz=4); dam(g, y, 6., z); sil(g, y, 3.4, z, 5., GR, 3, o=.4); dam(g, y, 3.4, z + 5.); baca(g, -3.6, y + 2, z, 8., 1.1); anten(g, .8, y, z + 5., 11.); anten(g, -1.6, y + 1, z + 5., 6.)
    for a, r in ((1.9, .75), (2.25, .5)): X, Y = cev(a, 8.1, y); X2, Y2 = cev(a, 5.4, y); boru3(g, [(X, Y, 0), (X, Y, 19.4), (X2, Y2, 19.4)], r)
    lento(g, .6, 3.2)


@bina('kule_b', 58, 8.4, (0, 7.6), 3)
def _(g):   # resmin ortasi: pahli blok gokdelen, baca + iki anten
    P, z = blok(g, .6, 14., 14., 2.4, .35, 10., GR, 2, True, o=.6); temel(g, P, GRK); P, z = blok(g, .6, 14., 14., 2.4, z, 12., GR, 2, o=.4, faz=3); kplat(g, P, z); P, z = blok(g, 1.8, 11.4, 11.6, 2., z, 13., GRA, 2, o=.4, faz=5); P, z = blok(g, 1.8, 11.4, 11.6, 2., z, 8., GRA, 2, o=.3, faz=1); duvar(g, otele(P, .3), z - .6, z + .8, GRA, (), m=BETON, t=.6, alt=1, ust=1); doseme(g, P, z + .1, GRK); baca(g, -2.8, 9, z, 8., 2., GR); baca(g, 2.2, 10, z, 5., 1.2, GRK, False); anten(g, 3., 6., z, 13.); anten(g, 0, 5., z, 7.)
    boru3(g, [(7.9, 9.5, 0), (7.9, 9.5, 23.5), (5.4, 9.5, 23.5)], .8); boru3(g, [(-6.6, 13.2, 22.), (-6.6, 13.2, 36.), (-5., 11., 36.)], .55, KIZ); lento(g, .6, 3.2)


@bina('kule_c', 36, 7.6, (0, 7), 4)
def _(g):   # govdesi daralan, tepesi kazan: on yuzde yanan ucluler
    y = 7.; temel(g, daire(6.4, 28, yb=y), GRK); z = sil(g, y, 6.4, .35, 6., GY, 5, True, o=.6); don(g, 0, y, [(6.4, z), (6.9, z + .4), (6.9, z + 1.1), (6., z + 1.3)], GRA, 28, BETON, 1.); z = sil(g, y, 5.7, z + 1., 9., GR, 5, o=.6, w=1.6); platform(g, y, 5.7, z, 1.5); z = sil(g, y, 5.7, z, 6., GY, 5, o=.4, faz=3); dam(g, y, 5.7, z); g.silindir(0, y, z, z + 6., 3., GRK, SIVA, 22); don(g, 0, y, [(3.2, z + 6.), (3.2, z + 6.4), (2.2, z + 7.4), (0, z + 7.8)], GRA, 22, BETON, 1.); anten(g, 0, y, z + 7.6, 6.); anten(g, -4., y, z, 5.); boru3(g, [(6.6, 5.4, 0), (6.6, 5.4, 11.), (5., 6., 11.)], .6, KIZ); lento(g, .7, 3.2)


@bina('kule_d', 74, 8.2, (0, 7.8), 5)
def _(g):   # en uzun: silindir cekirdek, dort yani dikey kaburga, tepede siri
    y = 7.8; temel(g, daire(7., 28, yb=y), GRK); z = .35
    for k in range(5): z = sil(g, y, 7. - .35 * k, z, 10., (GR, GY)[k % 2], 5, k == 0, o=.35, faz=k * 4.); k in (1, 3) and platform(g, y, 7. - .35 * k, z, 1.4)
    for i in range(6):
        a = i * math.pi / 3 + .52; X, Y = cev(a, 6.9, y); g.kutu((X, Y, 25.), (1.2, 1., 50.), BETON, GRK, None, Matrix.Rotation(a, 3, 'Z'))
    dam(g, y, 5.6, z); z = sil(g, y, 4., z, 7., GRA, 4, o=.5); platform(g, y, 4., z, 1.1); sil(g, y, 2.6, z, 4., GR, 3, o=.3); dam(g, y, 2.6, z + 4.); anten(g, 0, y, z + 4., 13.); anten(g, 2., y + 3, z, 7.); anten(g, -3., y, z - 7., 8.); lento(g, .8, 3.2)


@bina('kule_e', 118, 7.6, (0, 7.6), 17)
def _(g):   # siluet kulesi (2026-12-24, sisin ustunde kalan yuksek tepeler): giderek incelen govde, yaninda ikiz baca-kule, boydan boya tesisat, sivri uc demeti
    y = 7.6; temel(g, daire(6.8, 26, yb=y), GRK); z = .35
    for k in range(7): r = 6.4 - .3 * k; z = sil(g, y, r, z, 10.6, (GR, GRA, GRK, GY)[k % 4], 4, k == 0, yv=22, o=(.45, .3)[k % 2], faz=k * 3.4); k in (1, 4, 6) and platform(g, y, r, z, 1.2)
    for a, zu in ((.6, 58.), (2.5, 44.), (4.3, 66.)): X, Y = cev(a, 6.35, y); g.kutu((X, Y, zu / 2), (1.05, 1., zu), BETON, GRK, None, Matrix.Rotation(a, 3, 'Z'))
    X, Y = cev(1.55, 5.6, y); g.silindir(X, Y, 0, 62., 1.7, GRK, SIVA, 14); g.silindir(X, Y, 62., 88., 1.25, GRA, SIVA, 12); don(g, X, Y, [(1.7, 61.4), (2.2, 61.8), (2.2, 62.2), (1.3, 62.5)], GRA, 14, BETON, 1.); g.kutu((X, Y, 88.5), (.7, .7, .9), PARCA, (1, 1, 1), LAMBA)
    for a, r, zt in ((5.3, .55, 39.), (5.62, .38, 52.)): X, Y = cev(a, 7.0, y); X2, Y2 = cev(a, 4.2, y); boru3(g, [(X, Y, 0), (X, Y, zt), (X2, Y2, zt)], r, (BOR, KIZ)[r < .5])
    dam(g, y, 4.6, z); z1 = sil(g, y, 3.5, z, 9., GRA, 3, yv=18, o=.4); platform(g, y, 3.5, z1, .9); z2 = sil(g, y, 2.3, z1, 7.5, GR, 2, yv=14, o=.3); dam(g, y, 2.3, z2)
    g.silindir(0, y, z2, z2 + 9., 1.1, GRK, BETON, 10, .5); anten(g, 0, y, z2 + 8.6, 13.); anten(g, 2.6, y + 1.2, z, 15.); anten(g, -2.9, y - .6, z, 10.); anten(g, 1.4, y - 1., z1, 9.); lento(g, 1.2, 3.2)


@bina('depo', 17, 9, (0, 8.6), 6)
def _(g):   # 雨 amblemli genis su deposu
    y = 8.6; temel(g, daire(8., 32, yb=y), GRK); z = sil(g, y, 8., .35, 13., GY, 5, True, yv=32, o=.4); platform(g, y, 8., z, 1.2); dam(g, y, 8., z + .1)
    amblem(g, y, 8., 7.6, 3.)
    for a, r, c in ((1.3, 1.1, BOR), (1.75, .8, KIZ)): X, Y = cev(a, 9.2, y); X2, Y2 = cev(a, 5., y); boru3(g, [(X, Y, 0), (X, Y, z + 2.6), (X2, Y2, z + 2.6), (X2, Y2, z - .2)], r, c)
    baca(g, 2., y + 3, z, 4.5, 1.4); lento(g, .6, 3.2)


@bina('ev_a', 15, 6, (0, 5.4), 7)
def _(g):   # dort katli pahli apartman, damda su kazani
    P, z = blok(g, .5, 11., 10., 1.4, .35, 3.6, GR, 3, True, o=.6); temel(g, P, GRK); kplat(g, P, z, .4)
    for k in range(3): P, z = blok(g, .5, 11., 10., 1.4, z, 3.2, (GRA, GR)[k % 2], 3, o=.5, faz=k * 3)
    kplat(g, P, z, .4); g.silindir(2.4, 6.5, z + .8, z + 3.4, 1.5, BORA, SIVA, 16); [g.kutu((2.4 + a, 6.5 + b, z + .4), (.14, .14, .9), PARCA, DEM, DUZ) for a in (-1, 1) for b in (-1, 1)]; anten(g, -3., 6., z, 5.); boru3(g, [(-5.9, 3.5, 0), (-5.9, 3.5, 9.), (-5.9, 7.6, 9.), (-5.9, 7.6, 14.)], .42); lento(g, .5, 3.1)


@bina('ev_b', 11, 5.4, (0, 5.2), 8)
def _(g):   # alcak yuvarlak konut, kubbemsi metal dam
    y = 5.2; temel(g, daire(4.7, 26, yb=y), GRK); z = sil(g, y, 4.7, .35, 3.6, GY, 5, True, yv=26, o=.6); don(g, 0, y, [(4.7, z - .3), (5.1, z), (5.1, z + .4), (4.5, z + .5)], GRA, 26, BETON, 1.); z = sil(g, y, 4.4, z + .3, 3.2, GR, 5, yv=26, o=.5, faz=2); don(g, 0, y, [(4.9, z - .1), (4.9, z + .25), (3.2, z + 1.4), (1.2, z + 1.9)], DEM, 26, KAYA, 1.); baca(g, 0, y, z + 1.6, 2.4, .9, GRK); boru3(g, [(4.9, 4., 0), (4.9, 4., 5.4), (3.6, 4.6, 5.4)], .4, KIZ); lento(g, .5, 3.1)


@bina('ev_c', 22, 6, (0, 5.6), 9)
def _(g):   # ince uzun blok + yan silindir merdiven kulesi
    z = .35; P, z = blok(g, .5, 9., 9.4, 1.2, z, 4., GR, 2, True, o=.5); temel(g, P, GRK)
    for k in range(4): P, z = blok(g, .5, 9., 9.4, 1.2, z, 3.6, GR if k % 2 else GRA, 2, o=.45, faz=k * 4); k == 1 and kplat(g, P, z, .6)
    kplat(g, P, z, .4); sil(g, 5.4, 2., .35, z + 2., GY, 2, x=5.2, yv=16, o=.4); g.silindir(5.2, 5.4, z + 2.3, z + 2.8, 2.3, GRA, BETON, 16); anten(g, -2.4, 5., z, 8.); baca(g, 1.4, 7., z, 3.6, .9); lento(g, .5, 3.4)


@bina('kucuk', 8, 4.2, (0, 4), 10)
def _(g):   # alcak dukkan / konut
    P, z = blok(g, .4, 8., 7.2, .9, .35, 4., GRA, 2, True, o=.6); temel(g, P, GRK); kplat(g, P, z, .5, DEM); g.silindir(1.8, 4.6, z, z + 1.9, 1.1, BORA, SIVA, 14); boru3(g, [(-4.3, 3., 0), (-4.3, 3., 5.), (-1.6, 3., 5.), (-1.6, 3., 4.1)], .3, KIZ); lento(g, .4, 3.1)


@bina('lider', 112, 17, (0, 17), 12)
def _(g):   # Pain'in kulesi: koyun en yuksek yapisi; kademeli govde, kalin borular, dort uc anten
    y = 17.; temel(g, daire(15., 40, yb=y), GRK); z = sil(g, y, 15., .35, 12., GR, 8, True, yv=40, o=.5, w=1.4); platform(g, y, 15., z, 2.); z = sil(g, y, 13., z, 16., GY, 8, yv=36, o=.4, w=1.4, faz=3); platform(g, y, 13., z, 1.8)
    for i in range(8): a = i * math.pi / 4 + .52; X, Y = cev(a, 12.2, y); g.kutu((X, Y, 38.), (1.8, 1.6, 52.), BETON, GRK, None, Matrix.Rotation(a, 3, 'Z'))
    z = sil(g, y, 11.4, z, 18., GR, 7, yv=34, o=.35, w=1.3); z = sil(g, y, 11., z, 14., GRA, 7, yv=34, o=.35, w=1.3, faz=4); platform(g, y, 11., z, 2.2); z = sil(g, y, 8.6, z, 12., GR, 6, o=.4, w=1.3); platform(g, y, 8.6, z, 1.6); z = sil(g, y, 6., z, 9., GRA, 5, o=.5); dam(g, y, 6., z); baca(g, -2.6, y + 2, z, 7., 1.6); anten(g, 1.4, y, z, 22.); anten(g, 3.8, y + 2, z, 12.); anten(g, 0, y - 3.4, z, 9.); anten(g, -7.2, y, z - 9., 10.)
    amblem(g, y, 13., 20.4, 4.6)
    for a, r, c, t in ((1.5, 1.5, BORA, 46.), (1.95, 1.1, KIZ, 32.), (-1.5, 1.5, BOR, 58.), (-2.1, 1., BORA, 30.), (2.9, 1.3, BOR, 50.)): X, Y = cev(a, 16.6, y); X2, Y2 = cev(a, 10., y); boru3(g, [(X, Y, 0), (X, Y, t), (X2, Y2, t)], r, c)
    g.kutu((0, 1., 4.4), (6., 3., .4), BETON, GRA); [g.kutu((s * 2.6, 0, 2.2), (.5, .5, 4.2), BETON, GRK) for s in (-1, 1)]


@bina('gecit', 6, 16, (0, 0), 15)
def _(g):   # kuleler arasi celik yaya gecidi: 30 m
    g.kutu((0, 0, 0), (30., 2.6, .3), BETON, GRK); [g.kutu((0, s * 1.2, -.5), (30., .3, .9), BETON, DEM) for s in (-1, 1)]
    if g.uzak: [g.kutu((0, s * 1.25, .6), (30., .06, 1.), PARCA, DEM, IZGARA) for s in (-1, 1)]; return
    for i in range(13): [g.kutu((-14.8 + i * 2.467, s * 1.25, .65), (.08, .08, 1.1), PARCA, DEM, DUZ) for s in (-1, 1)]
    for s in (-1, 1): [g.kutu((0, s * 1.25, e), (30., .07, .07), PARCA, DEM, DUZ) for e in (.68, 1.18)]
    for i in range(7): g.kutu((-13.2 + i * 4.4, 0, -.75), (.2, 2.5, .2), PARCA, DEM, DUZ)


@bina('boru', 5, 16, (0, 0), 16)
def _(g): boru3(g, [(-15., 0, 0), (15., 0, 0)], 1.3, KIZ)   # 30 m boru hatti


@bina('boru_g', 5, 16, (0, 0), 17)
def _(g): boru3(g, [(-15., 0, 0), (15., 0, 0)], 1.6, BORA)


@bina('arena', 17, 50, (0, 0), 14)
def _(g):   # beton talim arenasi, ustte boru halka
    bo = (-.13, .13); R0 = 33.; don(g, 0, 0, [(R0 + .6, 2.6), (R0, 2.6), (R0, 0)], GRK, 60, SIVA, .9, bos=bo, kapak=False)
    for k in range(6): r = R0 + .6 + k * 2.1; z = 2.2 + k * 1.15; don(g, 0, 0, [(r + 2.1, z + 1.15), (r + 2.1, z), (r, z)], kat_renk(GR, 1.0 + .08 * (k % 2)), 60, BETON, .96, bos=bo, kapak=False)
    z = 9.1; r = R0 + 13.2; don(g, 0, 0, [(r + 3.6, 0), (r + 3.1, z + 1.1), (r + 2.6, z + 1.1), (r + 2.6, z), (r, z)], GR, 60, SIVA, .9, bos=bo, kapak=False)
    agiz(g, bo, tribun(R0, .6, 2.6, 2.2, 1.15, z, [(r + 2.6, 9.1), (r + 2.6, 10.2), (r + 3.1, 10.2), (r + 3.6, 0)]), GR)
    for i in range(0 if g.uzak else 40):
        a = 2 * math.pi * (i + .5) / 40; X, Y = cev(a, r + 1.3, 0)
        if abs(((a + math.pi) % (2 * math.pi)) - math.pi) > .2 and i % 5 == 0: anten(g, X, Y, z, 8.)
    for s in (-1, 1): X, Y = cev(s * .15, r + 1.5, 0); g.silindir(X, Y, 0, z + 6., 2.4, GRA, SIVA, 18); g.silindir(X, Y, z + 6., z + 6.6, 2.8, GRK, BETON, 18); anten(g, X, Y, z + 6.6, 6.)


from kurum import akademi_avlu, hastane_on   # 2026-12-21: akademi + hastane (sehir planinda ev modeli yerine)

@bina('akademi', 18, 13, (0, 8), 31)
def _(g):   # akademi: yagmur altinda uc katli genis beton silindir, halka platform, damda baca; 雨 amblemi; onde (yagmur) talim avlusu
    y = 9.; temel(g, daire(9., 32, yb=y), GRK); z = sil(g, y, 9., .35, 11., GR, 7, True, yv=32, o=.45); platform(g, y, 9., z, 1.2); dam(g, y, 9., z + .1)
    amblem(g, y, 9., 8.4, 2.6); levha(g, *cev(0, 9.05, y), 4.6, 1.8, 1, KREM); baca(g, 3., y + 3, z, 4., 1.2); lento(g, .5, 3.1)
    akademi_avlu(g, GRA, GRK, tente_c=KIZ)


@bina('hastane', 18, 12, (0, 6), 32)
def _(g):   # hastane: dort katli pahli beton blok, acik pencereler; damda su kazani; onde sedyeler, carsaflar
    P, z = blok(g, .5, 18., 11., 1.4, .35, 3.6, GRA, 5, True, o=.7); temel(g, P, GRK); kplat(g, P, z, .4)
    for k in range(3): P, z = blok(g, .5, 18., 11., 1.4, z, 3.2, (GR, GRA)[k % 2], 5, o=.7, faz=k * 3)
    kplat(g, P, z, .4); levha(g, 0, .3, 7.8, 1.8, 0, KREM); anten(g, -4., 6., z, 4.); lento(g, .5, 3.1); hastane_on(g)
