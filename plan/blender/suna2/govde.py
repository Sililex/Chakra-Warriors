"""Sunagakure 2: bina tariflerinin ortak parcalari (tambur, dam, kerpic kat, avlu esyasi)."""
from kit import *
import esya as e
B = {}; KOPRU = {}
ACIKK, HARDAL, PEMBE, KUMK, KUM_ = h('#ddc79c'), h('#d0ac6c'), h('#cf9f80'), h('#c7aa78'), h('#d8c79c')


def bina(ad, H, R, m, yon=None, t=1):
    def d(fn):
        def k(yikik=False, tohum=0, uzak=False, kati=False):
            g = Ag(t * 13 + tohum, yikik, yon if tohum == 0 or yon is None else yon + 2.1, H, R, m, uzak); g.kati = kati; fn(g); moloz(g); return bitir(g, ad + ('_yikik' if yikik else '') + ('_%d' % tohum if tohum else ''))
        B[ad] = k; return k
    return d


def cev(a, r, y, x=0.):   # tambur ustunde nokta
    return x + r * math.sin(a), y - r * math.cos(a)


def temel(g, P, c=GRI, b=.35):
    duvar(g, otele(P, .14), -.9, b, kat_renk(c, .84), m=BETON, alt=.9, ust=1); doseme(g, otele(P, .14), b, c)


def girisli(P, pen, en=1.3, bosluk=1.5, z=.35):
    L = uzunluk(P)[-1]; n = len(P); u = L * (n - .5) / n
    return [(u, z, en, 2.25, 'kapi')] + [p for p in pen if min(abs(p[0] - u), L - abs(p[0] - u)) > bosluk + p[2] / 2]


def sira(P, n, z, b=.8, tur='cam'):   # kucuk kare pencere sirasi
    return cerceve(P, n, b, b, z, tur)


def tambur(g, y, r, z, b, c, pen=0, zp=None, kapi=False, x=0., n=24, pb=.8, ek=()):
    P = daire(r, n, x=x, yb=y); L = sira(P, pen, z + (b * .55 if zp is None else zp), pb, 'cikinti' if g.t % 3 == 0 else 'cam') if pen else []
    duvar(g, P, z, z + b, c, (girisli(P, L) if kapi else L) + list(ek), ust=.9); return P


def dam(g, y, r, z, c, x=0., b=.55, n=24):   # duz tambur dami + kalin korkuluk
    P = daire(r, n, x=x, yb=y); doseme(g, P, z + .02, CATIZ); korkuluk(g, P, z, c, b, .34)


def dam_esya(g, y, r, z, n=3, x=0.):   # dam ustu: golgelik, kup, havalandirma, kulube, sandik
    for i in range(n):
        a = g.r.uniform(0, 6.28); q = r * g.r.uniform(.3, .62); X, Y = x + math.cos(a) * q, y + math.sin(a) * q; k = (i + g.t) % 5
        if not g.kal(X, Y, z + .6):
            continue
        if k == 0:
            T = [V((X + sx * 1.1, Y + sy * .9, z + 2.1 + .12 * sx)) for sx, sy in ((-1, 1), (1, 1), (-1, -1), (1, -1))]; [g.boru([V((p.x, p.y, z)), p], .05, AHSK, 5, AHSAP) for p in T]; bez(g, T[:2], T[2:], KIRM, sark=.22, alfa=(0, 0))
        elif k == 1:
            e.kup(g, X, Y, z, .34, .8); e.kup(g, X + .75, Y + .1, z, .26, .55, h('#a5654a'))
        elif k == 2:
            g.kutu((X, Y, z + .45), (1.1, .7, .9), PARCA, h('#b4aea6'), IZGARA); g.boru([(X + .3, Y, z + .8), (X + .3, Y, z + 1.5), (X + .65, Y, z + 1.6)], .12, BORU, 8)
        elif k == 3:
            g.kutu((X, Y, z + .75), (1.7, 1.5, 1.5), SIVA, KIR2); g.kutu((X, Y, z + 1.54), (1.95, 1.75, .12), BETON, GRI)
        else:
            e.sandik(g, X, Y, z, .8, .6, .5); e.cuval(g, X + .8, Y, z)


def borulu(g, y, r, a, z0, z1, q=.16, c=BORU, x=0.):
    X, Y = cev(a, r, y, x); yuruyen_boru(g, X, Y, z0, z1, q, c, (math.sin(a), -math.cos(a)))


def borulu_(g, x, y, z0, z1, q=.13):
    yuruyen_boru(g, x, y, z0, z1, q, BORU, (1, 0) if x > 0 else (-1, 0))


def bayrakli(g, y, r, a, z, w, b, c=KIRM, yazi=RUZGAR, x=0.):
    X, Y = cev(a, r, y, x); sancak(g, X, Y, z, w, b, c, yazi, a)


def govde(g, P, z, b, c, pen, ust=True):   # kerpic kat: kalin duvar + ustte kucuk tas hatil
    duvar(g, P, z, z + b, c, pen, ust=.92)
    if ust:
        Q = otele(P, .1); duvar(g, Q, z + b - .16, z + b + .1, kat_renk(GRI, .95), m=BETON, t=.12, alt=1, ust=1)
        if not g.yikik:
            doseme(g, Q, z + b + .1, CATIZ)
    if g.yikik:
        doseme(g, otele(P, -.2), z + b)


def kdam(g, P, z, c, b=.6):
    doseme(g, P, z + .12, CATIZ); korkuluk(g, P, z + .05, c, b, .3)


def kiris(g, P, z, n=6, yuz=0):   # disari tasan yuvarlak tavan kirisleri
    if g.uzak:
        return
    a, b = V((*P[yuz], z)), V((*P[yuz + 1], z)); d = (b - a).normalized(); no = V((d.y, -d.x, 0))
    for i in range(n):
        q = a.lerp(b, (i + .5) / n); g.boru([q - no * .1, q + no * .42], .085, AHSK, 7, AHSAP, PARCA, None, True)


def feneri(g, x, y, z):   # asili yag feneri: konsol + sicak cam
    if g.uzak or not g.kal(x, y, z):
        return
    g.boru([(x, y + .35, z + .55), (x, y - .05, z + .55)], .025, AHSK, 5); fener(g, x, y, z, .17, h('#e9b45a'))


def ikapi(P, x, pen=()):   # dikdortgen govdede on yuzde kapi: x mutlak
    u = x - P[0][0]; return [(u, .35, 1.3, 2.25, 'kapi')] + [p for p in pen if abs(p[0] - u) > .7 + p[2] / 2]


def on_u(P):   # yuvarlak koseli govdede on yuzun orta cevre konumu
    i = [i for i in range(len(P)) if abs(P[i][1]) < .01 and abs(P[(i + 1) % len(P)][1]) < .01][0]; L = uzunluk(P); a, b = P[i][0], P[(i + 1) % len(P)][0]; return L[i] + (L[i + 1] - L[i]) * (-a / (b - a))


# ---------------------------------------------------------------- avlu esyasi (binanin isleviyle gelir, yikilinca kirigi gorunur)
def yerel(x, y, a):
    R = Matrix.Rotation(a, 3, 'Z'); return R, lambda p, q, z: V((x, y, 0)) + R @ V((p, q, z))


def ilan(g, x, y, a=0.):   # ilan panosu
    R, T = yerel(x, y, a); [g.boru([T(s * 1.1, 0, 0), T(s * 1.1, 0, 2.5)], .07, AHSK, 6, AHSAP) for s in (-1, 1)]; g.kutu(T(0, 0, 1.55), (2.1, .08, 1.3), PARCA, AHS, AHSAP, R); g.kutu(T(0, -.12, 2.5), (2.7, .8, .08), PARCA, AHSK, AHSAP, R @ Matrix.Rotation(.18, 3, 'X'))
    for i in range(6):
        g.kutu(T(-.7 + (i % 3) * .68 + g.r.uniform(-.05, .05), -.055, 1.86 - (i // 3) * .58), (.46, .02, .46 - .08 * (i % 2)), PARCA, h('#efe3c2'), BEZ, R @ Matrix.Rotation(g.r.uniform(-.06, .06), 3, 'Y'))


def nobet(g, x, y, a=0.):   # nobet yeri: dort dikme, bez dam, bank, mizraklar
    R, T = yerel(x, y, a); [g.boru([T(p, q, 0), T(p, q, 2.6 + q * .2)], .07, AHSK, 6, AHSAP) for p, q in ((-.9, .8), (.9, .8), (-.9, -.8), (.9, -.8))]; g.kutu(T(0, .8, .6), (1.9, .08, 1.2), PARCA, AHS, AHSAP, R); bez(g, [T(-1.1, 1., 2.8), T(1.1, 1., 2.8)], [T(-1.1, -1.1, 2.4), T(1.1, -1.1, 2.4)], KIRM, sark=.15, alfa=(0, .1)); g.kutu(T(0, .45, .42), (1.3, .4, .08), PARCA, AHS, AHSAP, R)
    for s in (-.5, .5):
        g.boru([T(s, .72, 0), T(s, .78, 2.2)], .03, AHS, 5, AHSAP); g.boru([T(s, .78, 2.2), T(s, .78, 2.5)], .07, h('#8f9296'), 4, METAL, PARCA, .01)


def silah_sehpa(g, x, y, a=0.):   # kilic / mizrak sehpasi
    R, T = yerel(x, y, a); [g.boru([T(s, 0, 0), T(s, 0, 1.15)], .06, AHSK, 6, AHSAP) for s in (-.9, .9)]; [g.boru([T(-.95, 0, z), T(.95, 0, z)], .045, AHSK, 5, AHSAP) for z in (.45, 1.05)]
    for i in range(5):
        p = -.7 + i * .35; L = 1.5 + .35 * (i % 2); g.boru([T(p, -.28, .03), T(p, .05, L * .75)], .022, AHS, 5, AHSAP); g.boru([T(p, .05, L * .75), T(p, .12, L)], .045, h('#9ba0a4'), 4, METAL, PARCA, .012)


def ors(g, x, y):
    g.silindir(x, y, 0, .5, .3, AHS, PARCA, 10); g.kutu((x, y, .58), (.34, .2, .16), PARCA, h('#565b60'), METAL); g.kutu((x, y, .72), (.62, .24, .13), PARCA, h('#6b7177'), METAL); g.boru([(x + .31, y, .73), (x + .55, y, .75)], .08, h('#6b7177'), 7, METAL, PARCA, .015); g.boru([(x - .1, y, .82), (x + .2, y - .1, .84)], .02, AHS, 5, AHSAP); g.kutu((x - .12, y + .02, .84), (.1, .18, .1), PARCA, h('#4a4f55'), METAL)


def bileme(g, x, y):   # ayakli bileme tasi + oturak
    [g.boru([(x + sx * .28, y + sy * .3, 0), (x + sx * .12, y, .75)], .045, AHSK, 5, AHSAP) for sx in (-1, 1) for sy in (-1, 1)]; g.boru([(x - .09, y, .78), (x + .09, y, .78)], .36, h('#9a948a'), 16, DUZ, PARCA, None, True); g.boru([(x - .3, y, .78), (x + .3, y, .78), (x + .3, y, .6)], .022, h('#4a4f55'), 5); g.silindir(x, y - .95, 0, .42, .2, AHS, PARCA, 9)


def sedye(g, x, y, a=0.):
    R, T = yerel(x, y, a); [g.boru([T(s * .32, -1.15, .5), T(s * .32, 1.15, .5)], .035, AHS, 6, AHSAP) for s in (-1, 1)]; g.kutu(T(0, 0, .48), (.62, 1.8, .05), PARCA, h('#e9e4d6'), BEZ, R); g.kutu(T(0, .7, .55), (.44, .3, .1), PARCA, h('#f3eee2'), BEZ, R); [g.boru([T(s * .3, q, 0), T(s * .3, q, .48)], .03, AHSK, 5, AHSAP) for s in (-1, 1) for q in (-.8, .8)]


def carsaf(g, x, y, L=4., a=0., renk=None):
    R, T = yerel(x, y, a); renk = renk or (h('#efe9dc'), h('#e6ddc6')); [g.boru([T(s * L / 2, 0, 0), T(s * L / 2, 0, 2.4)], .06, AHSK, 6, AHSAP) for s in (-1, 1)]; g.boru([T(-L / 2, 0, 2.32), T(0, 0, 2.2), T(L / 2, 0, 2.32)], .014, h('#e9e4d6'), 4, BEZ); n = int(L / 1.15)
    for i in range(n):
        p = -L / 2 + .35 + i * (L - .4) / n; w = (L - .4) / n - .25; bez(g, [T(p, 0, 2.24), T(p + w, 0, 2.24)], [T(p, 0, .75), T(p + w, 0, .75)], renk[i % len(renk)], sark=0)


def bayrak_direk(g, x, y, b=5.2, c=KIRM, yazi=RUZGAR):   # yerde dikili sancak
    g.silindir(x, y, 0, .35, .34, GRI, BETON, 10); g.boru([(x, y, .2), (x, y, b)], .07, AHSK, 7, AHSAP); sancak(g, x, y + .08, b - .25, 1.3, b * .56, c, yazi)


def ot_raf(g, x, y):   # kuruyan ot tepsileri
    [g.kutu((x + s * 1.6, y, .7), (.07, .4, 1.4), PARCA, AHSK, AHSAP) for s in (-1, 1)]
    for i in range(2):
        g.kutu((x, y, .5 + i * .7), (3.4, .5, .05), PARCA, AHS, AHSAP)
        for j in range(5):
            g.boru([(x - 1.3 + j * .65, y, .53 + i * .7), (x - 1.3 + j * .65, y, .62 + i * .7)], .2, KUM_, 10, BEZ, PARCA, .25); e.top(g, (x - 1.3 + j * .65, y, .64 + i * .7), .17, (h('#7f8a3c'), h('#b5533f'), h('#a39a4a'), h('#6f8a52'), h('#d8a730'))[(j + i) % 5], 7, .4)


def hedef_(g, x, y):
    if g.yikik and g.r.random() < .5:
        R = Matrix.Rotation(.2, 3, 'X'); g.kutu((x, y, .15), (1., .9, .1), PARCA, h('#e3d3ac'), AHSAP, R); g.kutu((x + .2, y, .22), (.5, .5, .06), PARCA, KIRM, AHSAP, R); return
    e.hedef(g, x, y)


def avlu_duvar(g, c, L, b=.95, en=.35):   # alcak kerpic avlu duvari parcalari
    for a, d in L:
        m = (V(a) + V(d)) / 2; q = V(d) - V(a); g.kutu((m.x, m.y, b / 2 - .17), (abs(q.x) + en, abs(q.y) + en, b + .34), SIVA, kat_renk(c, .95)); g.kutu((m.x, m.y, b + .05), (abs(q.x) + en + .15, abs(q.y) + en + .15, .12), BETON, GRI)
