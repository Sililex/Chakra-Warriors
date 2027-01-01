"""Sunagakure 2 sokak esyasi: duvar dibine / avluya konan hazir koseler. Binalarla ayni 4 malzeme, her kose tek ag.
E[ad] = (islev, yer) yer: 'duvar' (arkasi y=0 duvarda, one -Y'ye en cok ~1.1 m) / 'avlu' (ortasi orijinde).
g.kati=True: carpisma kopyasi (bitki, bez, ince parca yok)."""
from kit import *
E = {}
YES, YES2, YESK, TOPR = h('#6f9a3f'), h('#8bb14c'), h('#4d7a36'), h('#8a5b3d')
KUM, KIZ, SARI, TUR, MOR, BEYAZ = h('#cdb78c'), h('#c8452f'), h('#e0b23c'), h('#e07f2e'), h('#7a4a86'), h('#e9e4d6')


def esya(ad, yer):
    def d(fn):
        def k(kati=False):
            g = Ag(sum(map(ord, ad))); g.kati = kati; fn(g); return bitir(g, ad)
        E[ad] = (k, yer); return k
    return d


def ahsap(g, o, b, c=AHS, a=0., at=AHSAP):
    g.kutu(o, b, PARCA, c, at, Matrix.Rotation(a, 3, 'Z'))


def sandik(g, x, y, z, w, d, b, a=0., ic=None, c=AHS):
    """citali sandik; ic = [renk]: ustu acik, icinde yuvarlak urun"""
    R = Matrix.Rotation(a, 3, 'Z'); o = V((x, y, z + b / 2)); g.kutu(o, (w, d, b), PARCA, kat_renk(c, .62 if ic else .85), AHSAP, R)
    for s in (-1, 1):
        for e in (-.32, .32) if b > .35 else (0.,):
            g.kutu(o + R @ V((0, s * (d / 2 + .012), e * b)), (w + .03, .025, b * .28), PARCA, c, AHSAP, R); g.kutu(o + R @ V((s * (w / 2 + .012), 0, e * b)), (.025, d + .03, b * .28), PARCA, c, AHSAP, R)
        for t in (-1, 1):
            g.kutu(o + R @ V((s * (w / 2 - .03), t * (d / 2 + .02), 0)), (.07, .03, b + .02), PARCA, kat_renk(c, .8), AHSAP, R)
    if ic and not g.kati:
        n = max(2, int(w / .17)); m = max(2, int(d / .17))
        for i in range(n):
            for j in range(m):
                top(g, o + R @ V(((i + .5) / n * (w - .06) - w / 2 + .03, (j + .5) / m * (d - .06) - d / 2 + .03, b / 2 + g.r.uniform(-.01, .05))), .085, kat_renk(g.r.choice(ic), g.r.uniform(.85, 1.1)))


def top(g, o, r, c, n=6, yas=1.):
    if g.kati:
        return
    pr = ((-1, .35), (-.35, .95), (.4, .9), (1, .25))
    for (a, ra), (b, rb) in zip(pr, pr[1:]):
        g.boru([V(o) + V((0, 0, a * r * yas)), V(o) + V((0, 0, b * r * yas))], ra * r, c, n, DUZ, PARCA, rb * r)


def cuval(g, x, y, z=0, r=.26, b=.5, c=KUM, dolu=None):
    pr = ((0, .92), (.45, 1.08), (.85, .9), (1, .62)) if dolu else ((0, .92), (.45, 1.08), (.8, .75), (.9, .3), (1.05, .42))
    for (a, ra), (d, rd) in zip(pr, pr[1:]):
        g.boru([(x, y, z + a * b), (x + g.r.uniform(-.01, .01), y, z + d * b)], ra * r, c, 9, BEZ, PARCA, rd * r)
    if dolu:
        g.duz([(x + .72 * r * math.cos(i * .785), y + .72 * r * math.sin(i * .785), z + b * .97) for i in range(8)], PARCA, dolu, (0, 0, 1)) if False else g.silindir(x, y, z + b * .9, z + b * .97, r * .72, dolu, SIVA, 9)


def fici(g, x, y, z=0, r=.32, b=.85, c=AHS, su=False):
    for (a, ra), (d, rd) in zip(((0, .86), (.25, .98), (.5, 1.03), (.75, .98)), ((.25, .98), (.5, 1.03), (.75, .98), (1, .86))):
        g.boru([(x, y, z + a * b), (x, y, z + d * b)], ra * r, c, 12, AHSAP, PARCA, rd * r)
    for e in (.16, .84):
        g.boru([(x, y, z + b * e - .03), (x, y, z + b * e + .03)], r * .99, h('#5d6468'), 12, METAL)
    g.silindir(x, y, z + b - .07, z + b - .04, r * .84, h('#4a7f95') if su else kat_renk(c, .8), BETON if su else PARCA, 12)


def saksi(g, x, y, z=0, r=.2, b=.3, c=h('#b5653f'), tur=0):
    g.boru([(x, y, z), (x, y, z + b)], r * .72, c, 10, DUZ, PARCA, r); g.boru([(x, y, z + b - .04), (x, y, z + b + .02)], r * 1.1, kat_renk(c, 1.1), 10, DUZ, PARCA); g.silindir(x, y, z + b - .05, z + b - .03, r * .95, TOPR, BETON, 10)
    if g.kati:
        return
    if tur == 0:
        yaprak(g, x, y, z + b, 11, .42, .075, YES)
    elif tur == 1:   # cicek
        yaprak(g, x, y, z + b, 9, .28, .06, YESK); c2 = g.r.choice((KIZ, SARI, MOR, BEYAZ))
        for i in range(6):
            a = g.r.uniform(0, 6.28); q = g.r.uniform(.03, r); top(g, (x + math.cos(a) * q, y + math.sin(a) * q, z + b + g.r.uniform(.2, .34)), .045, c2, 5, .7)
    else:   # kucuk cam / bodur agac: egri govde + igne kumeleri (yassi dallar)
        P = [V((x, y, z + b)), V((x + .05, y, z + b + .18)), V((x - .03, y + .03, z + b + .36)), V((x + .06, y, z + b + .52))]; g.boru(P, .03, AHSK, 5, AHSAP, PARCA, .015)
        for p, s in ((P[1] + V((.14, 0, .05)), .9), (P[2] + V((-.14, .02, .04)), 1.), (P[3], 1.1)):
            yaprak(g, p.x, p.y, p.z, 12, .17 * s, .05, YESK, .95)


def yaprak(g, x, y, z, n, boy, en, c, yat=.45):
    """kivrik serit yaprak demeti (kart degil: ikiser parcali serit, cift yuz)"""
    if g.kati:
        return
    for i in range(n):
        a = 6.283 * i / n + g.r.uniform(-.25, .25); u = V((math.cos(a), math.sin(a), 0)); s = V((-u.y, u.x, 0)) * en; L = boy * g.r.uniform(.7, 1.15); k = yat * g.r.uniform(.7, 1.5)
        p0 = V((x, y, z)) + u * .02; p1 = p0 + u * L * k * .5 + V((0, 0, L * .62)); p2 = p1 + u * L * k * .7 + V((0, 0, L * (.34 - k * .45))); cc = kat_renk(c, g.r.uniform(.8, 1.2)); N = V((u.x * .4, u.y * .4, 1))
        for q in (N, -N):
            g.yuz([p0 - s * .4, p0 + s * .4, p1 + s, p1 - s], PARCA, g.at(DUZ), [kat_renk(cc, .7)] * 2 + [cc] * 2, q); g.yuz([p1 - s, p1 + s, p2], PARCA, g.at(DUZ)[:3], [cc, cc, kat_renk(cc, 1.15)], q)


def kova(g, x, y, z=0, r=.15, b=.26, c=BORU):
    g.boru([(x, y, z), (x, y, z + b)], r * .78, c, 10, METAL, PARCA, r); g.silindir(x, y, z + b - .05, z + b - .04, r * .9, h('#4a7f95'), BETON, 10)
    if not g.kati:
        g.boru([(x - r, y, z + b), (x - r * .6, y, z + b + .13), (x + r * .6, y, z + b + .13), (x + r, y, z + b)], .01, kat_renk(c, .6), 4)


def kumas(g, x0, x1, y, z, L, c, iki=True):   # asili bez: malzemenin ruzgari sallar
    bez(g, [(x0, y, z), (x1, y, z)], [(x0, y, z - L), (x1, y, z - L)], c, n=max(2, int((x1 - x0) / .3)), m=3, sark=0)


def direk(g, x, y, b, r=.045, c=AHSK):
    g.boru([(x, y, 0), (x, y, b)], r, c, 6, AHSAP)


def kup(g, x, y, z=0, r=.32, b=.75, c=h('#b9794f'), kirik=False):
    """kil kup: karinli govde, boyun, boyali kusak; kirik: ust yarisi yok, kenari tirtikli"""
    pr = [(0, .55), (.12, .72), (.42, 1.), (.66, .86), (.82, .5), (.93, .46), (1., .62)]; pr = pr[:4] if kirik else pr; n = 12
    for k, ((a, ra), (d, rd)) in enumerate(zip(pr, pr[1:])):
        g.boru([(x, y, z + a * b), (x, y, z + d * b)], ra * r, kat_renk(c, .72) if k == 2 else c, n, DUZ, PARCA, rd * r)
    g.silindir(x, y, z + (.40 if kirik else .9) * b, z + (.42 if kirik else .91) * b, r * (.95 if kirik else .44), h('#33241c'), PARCA, n)
    if kirik and not g.kati:
        for i in range(5):
            a = g.r.uniform(0, 6.28); q = r * g.r.uniform(1.2, 2.1); g.kutu((x + math.cos(a) * q, y + math.sin(a) * q, z + .12), (r * .7, r * .5, .04), PARCA, kat_renk(c, g.r.uniform(.8, 1.1)), DUZ, Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(.3, 3, 'X'))


def kilim(g, x, y, w, d, c=KIRM, a=0., z=.02):
    if g.kati:
        return
    R = Matrix.Rotation(a, 3, 'Z'); g.kutu((x, y, z), (w, d, .03), PARCA, c, BEZ, R, bos=(5,)); c2, c3 = h('#e3c98f'), h('#2f6f78')
    for s in (-1, 1):
        g.kutu(V((x, y, z + .017)) + R @ V((0, s * d * .4, 0)), (w, d * .06, .004), PARCA, c2, BEZ, R, bos=(5,)); g.kutu(V((x, y, z + .017)) + R @ V((0, s * d * .31, 0)), (w, d * .03, .004), PARCA, c3, BEZ, R, bos=(5,))
    for i in range(3):
        g.kutu(V((x, y, z + .018)) + R @ V(((i - 1) * w * .3, 0, 0)), (d * .22, d * .22, .004), PARCA, c2 if i % 2 else c3, BEZ, R @ Matrix.Rotation(.785, 3, 'Z'), bos=(5,))


def kutuk_govde(g, o, R, boy=1., c=h('#c79a62'), kafa=True, kol=True):
    """ahsap kukla: eklemli uzuvlar (talim / kukla atolyesi); ozgun sade tasarim"""
    T = lambda a, b, e: V(o) + R @ (V((a, b, e)) * boy); B = lambda P, r, r2=None: g.boru([T(*p) for p in P], r * boy, c, 8, AHSAP, PARCA, None if r2 is None else r2 * boy)
    B([(0, 0, .55), (0, 0, .78), (0, 0, 1.12)], .13, .19); g.boru([T(0, 0, 1.12), T(0, 0, 1.2)], .07 * boy, AHSK, 6, AHSAP)
    if kafa:
        B([(0, 0, 1.18), (0, 0, 1.27)], .07, .12); B([(0, 0, 1.27), (0, 0, 1.42)], .12, .11); B([(0, 0, 1.42), (0, 0, 1.47)], .11, .03)
    if kol:
        for s in (-1, 1):
            top(g, T(s * .24, 0, 1.06), .065 * boy, AHSK); B([(s * .25, 0, 1.04), (s * .34, 0, .78)], .05, .045); top(g, T(s * .35, 0, .75), .05 * boy, AHSK); B([(s * .35, 0, .73), (s * .36, -.08, .48)], .045, .035)
    for s in (-1, 1):
        B([(s * .09, 0, .55), (s * .11, 0, .3)], .06, .05); top(g, T(s * .11, 0, .28), .05 * boy, AHSK); B([(s * .11, 0, .26), (s * .11, 0, .03)], .05, .04)


def talim_kuklasi(g, x, y, a=0., kirik=False):   # kuma cakili direk + hasir sarili govde + iki kol
    R = Matrix.Rotation(a, 3, 'Z')
    if kirik:
        R = R @ Matrix.Rotation(-1.2, 3, 'X')
    T = lambda p, q, e: V((x, y, 0)) + R @ V((p, q, e))
    g.boru([T(0, 0, -.1), T(0, 0, 1.0), T(0, 0, 1.9)], .1, AHSK, 8, AHSAP); c = h('#d3b06a'); g.boru([T(0, 0, .75), T(0, 0, 1.05), T(0, 0, 1.4)], .24, c, 12, BEZ, PARCA, .27)
    [g.boru([T(0, 0, e - .03), T(0, 0, e + .03)], .28, KIRMK, 12, BEZ) for e in (.85, 1.1, 1.33)]; g.boru([T(-.62, 0, 1.22), T(0, 0, 1.24), T(.62, 0, 1.22)], .055, AHS, 7, AHSAP)
    g.boru([T(0, 0, 1.5), T(0, 0, 1.66), T(0, 0, 1.9)], .19, c, 10, BEZ, PARCA, .13)


def hedef(g, x, y, z=1.3, r=.5, a=0., ayak=True, batik=True):   # ayakli yuvarlak nisan tahtasi + saplanmis kunai
    R = Matrix.Rotation(a, 3, 'Z'); T = lambda p, q, e: V((x, y, 0)) + R @ V((p, q, e))
    for k, (q, c) in enumerate(((1., h('#e3d3ac')), (.68, KIRM), (.36, h('#e3d3ac')), (.14, KIRMK))):
        d = -.05 - k * .012; g.boru([T(0, .05, z), T(0, d, z)], r * q, c, 16, DUZ, PARCA); g.yuz([T(r * q * math.cos(i * .3927), d, z + r * q * math.sin(i * .3927)) for i in range(16)], PARCA, [g.at(AHSAP, .5 + .45 * math.cos(i * .3927), .5 + .45 * math.sin(i * .3927))[0] for i in range(16)], c, R @ V((0, -1, 0)))
    if ayak:
        [g.boru([T(s * .42, .1, z + .35), T(s * .6, .25, 0)], .045, AHSK, 6, AHSAP) for s in (-1, 1)]; g.boru([T(0, .12, z + .1), T(0, .85, 0)], .04, AHSK, 6, AHSAP)
    if batik and not g.kati:
        for i in range(3):
            p, e = g.r.uniform(-.25, .25), z + g.r.uniform(-.25, .25); g.boru([T(p, -.08, e), T(p, -.26, e + .02)], .03, h('#4a5058'), 4, METAL, PARCA, .045); g.boru([T(p, -.26, e + .02), T(p, -.4, e + .03)], .014, h('#e6dcc4'), 5, BEZ)


def serit(g, x0, y0, x1, y1, c=h('#ead6a6')):   # talim sahasi: yere gomulu ahsap cerceve
    for p, q in ((V((x0, y0, 0)), V((x1, y0, 0))), (V((x0, y1, 0)), V((x1, y1, 0))), (V((x0, y0, 0)), V((x0, y1, 0))), (V((x1, y0, 0)), V((x1, y1, 0)))):
        m = (p + q) / 2; d = q - p; g.kutu(m + V((0, 0, .06)), (abs(d.x) + .18, abs(d.y) + .18, .18), PARCA, AHSK, AHSAP)
    g.duz([(x0, y0, .05), (x1, y0, .05), (x1, y1, .05), (x0, y1, .05)], SIVA, c, (0, 0, 1))


# ---------------------------------------------------------------- duvar dibi
@esya('kupler', 'duvar')
def _(g):
    kup(g, -.7, -.4, 0, .38, .95); kup(g, .05, -.45, 0, .34, .8, h('#c98f5f')); kup(g, .68, -.38, 0, .3, .62, h('#a5654a')); kup(g, -.25, -.95, 0, .2, .4, h('#d2a878')); kup(g, 1.15, -.5, 0, .22, .5); [g.silindir(x, y, z, z + .05, r, AHS, PARCA, 10) for x, y, z, r in ((-.7, -.4, .95, .27), (.05, -.45, .8, .24))]


@esya('sandik', 'duvar')
def _(g):
    sandik(g, -.55, -.45, 0, .85, .7, .62, .05); sandik(g, .4, -.42, 0, .8, .66, .55, -.06, c=h('#a88a60')); sandik(g, -.35, -.42, .63, .6, .5, .42, .2); cuval(g, 1.1, -.4, 0); cuval(g, .95, -.82, 0, .22, .4, KUM, h('#e8ddbe'))


@esya('baharat', 'duvar')
def _(g):
    for i, c in enumerate((h('#c8602c'), h('#d8a730'), h('#8c3b2a'), h('#7f8a3c'))):
        cuval(g, -.84 + i * .56, -.36, 0, .25, .42, KUM, c)
    for i, c in enumerate((h('#e2c46a'), h('#a54c30'), h('#efe4c8'))):
        cuval(g, -.56 + i * .56, -.82, 0, .24, .36, h('#c2a878'), c)
    tabela(g, 0, -.05, 1.5, 1.4, .34, KREM, 1); [direk(g, s, -.08, 1.7, .03) for s in (-.6, .6)]


@esya('tezgah', 'duvar')
def _(g):
    ahsap(g, (0, -.62, .45), (2.1, .6, .9)); ahsap(g, (0, -.62, .92), (2.3, .75, .05), h('#a88a60')); [direk(g, s, -.08, 2.5, .045) for s in (-1.15, 1.15)]; tente(g, 0, -.05, 2.45, 2.5, 1.5, KIRM, .45)
    for i, ic in enumerate(([SARI], [h('#b5533f')], [h('#7f8a3c')], [TUR])):
        sandik(g, -.8 + i * .52, -.62, .95, .44, .5, .13, 0, ic)


@esya('kilimci', 'duvar')
def _(g):
    [direk(g, s, -.3, 1.9, .05) for s in (-1.1, 1.1)]; g.boru([(-1.2, -.3, 1.85), (1.2, -.3, 1.85)], .045, AHSK, 6, AHSAP)
    for i, (x, c) in enumerate(((-.7, KIRM), (0, h('#2f6f78')), (.7, h('#c98a3a')))):
        bez(g, [(x - .3, -.3, 1.88), (x + .3, -.3, 1.88)], [(x - .3, -.34, .5), (x + .3, -.34, .5)], c, n=2, m=4, sark=0, alfa=(0, .5)); bez(g, [(x - .3, -.345, 1.3), (x + .3, -.345, 1.3)], [(x - .3, -.36, 1.05), (x + .3, -.36, 1.05)], h('#e3c98f'), n=2, m=1, sark=0, alfa=(.2, .3), iki=False)
    for i in range(4):
        g.boru([(-.75 + i * .4, -.75 - (i % 2) * .15, .14), (-.45 + i * .4, -1.05 - (i % 2) * .1, .14)], .13, (KIRMK, h('#c98a3a'), h('#2f6f78'), h('#d9c39a'))[i], 9, BEZ, PARCA, None, True)


@esya('odun', 'duvar')
def _(g):
    for j in range(4):
        for i in range(8 - j):
            x = -.8 + i * .22 + j * .11; r = g.r.uniform(.07, .1); g.boru([(x, -.1, .1 + j * .18), (x + g.r.uniform(-.04, .04), -.85, .1 + j * .18)], r, kat_renk(h('#a88a68'), g.r.uniform(.75, 1.05)), 6, AHSAP, PARCA, None, True)
    kup(g, 1.2, -.4, 0, .26, .55)


@esya('saksilar', 'duvar')
def _(g):
    for i, (x, y, r, t) in enumerate(((-.9, -.35, .28, 0), (-.3, -.4, .2, 1), (.25, -.36, .3, 0), (.85, -.42, .22, 1), (.1, -.85, .17, 0))):
        saksi(g, x, y, 0, r, r * 1.3, g.r.choice((h('#b9794f'), h('#c98f5f'), h('#8f6a4c'))), 0)
        if t and not g.kati:   # kaktus
            g.boru([(x, y, r * 1.3), (x, y, r * 1.3 + .3), (x, y, r * 1.3 + .55)], .1, h('#6f8a52'), 8, DUZ, PARCA, .07); top(g, (x, y, r * 1.3 + .57), .07, h('#d8708a'), 6, .8)


@esya('bank', 'duvar')
def _(g):
    g.kutu((0, -.38, .22), (2., .5, .44), SIVA, KIR); g.kutu((0, -.38, .46), (2.1, .58, .06), BETON, GRI); kilim(g, 0, -.4, 1.5, .5, KIRM, 0, .5); kup(g, 1.35, -.4, 0, .28, .7); g.boru([(-.7, -.28, .56), (-.35, -.28, .56)], .11, h('#c98a3a'), 8, BEZ, PARCA, None, True)


@esya('tup', 'duvar')
def _(g):
    g.boru([(-.8, -.2, 0), (-.8, -.2, 1.9), (-.8, -.05, 2.1)], .14, BORU, 9); g.boru([(-.8, -.22, .9), (.5, -.22, .9), (.5, -.22, 0)], .1, BORUK, 8); [g.boru([(x, -.22, .78), (x, -.22, 1.02)], .14, BORUK, 8) for x in (-.1, .5)]; g.kutu((.05, -.3, .42), (.5, .3, .6), PARCA, h('#b4aea6'), IZGARA); g.boru([(-.8, -.36, 1.3), (-.8, -.44, 1.3)], .16, KIRMK, 10, METAL, PARCA, None, True)


@esya('merdiven', 'duvar')
def _(g):
    cubuk_merdiven(g, -.4, -.12, 0, 2.6); [ahsap(g, (.5 + i * .08, -.2 - i * .05, 1.0 - i * .1), (.05, .2, 2. - i * .2), kat_renk(AHS, .85 + .08 * i), .1) for i in range(4)]; cuval(g, 1.1, -.5); kova(g, .15, -.6)


# ---------------------------------------------------------------- avlu / kose
@esya('araba', 'avlu')
def _(g):
    ahsap(g, (0, 0, .72), (1.9, 1.05, .07))
    for s in (-1, 1):
        ahsap(g, (0, s * .5, .9), (1.9, .05, .3)); ahsap(g, (1.55, s * .36, .72), (1.4, .06, .07), AHSK); g.boru([(-.1 + .46 * math.cos(i * .524), s * .64, .46 + .46 * math.sin(i * .524)) for i in range(13)], .04, AHSK, 5, AHSAP)
        for i in range(4):
            a = i * .785; g.boru([(-.1 + .44 * math.cos(a), s * .64, .46 + .44 * math.sin(a)), (-.1 - .44 * math.cos(a), s * .64, .46 - .44 * math.sin(a))], .022, AHS, 4, AHSAP)
    ahsap(g, (2.2, 0, .72), (.06, .8, .06), AHSK); ahsap(g, (1.3, 0, .34), (.06, .06, .68), AHSK); kup(g, -.6, .1, .76, .27, .62); kup(g, -.05, -.15, .76, .25, .55, h('#a5654a')); cuval(g, .55, .05, .76, .26, .46)


@esya('kuyu', 'avlu')
def _(g):
    g.silindir(0, 0, 0, .7, .78, GRI, BETON, 14); g.silindir(0, 0, .7, .84, .88, kat_renk(GRI, 1.1), BETON, 14); g.silindir(0, 0, .84, .86, .6, h('#23333b'), PARCA, 14); [direk(g, s, 0, 2.3, .07) for s in (-.8, .8)]; ahsap(g, (0, 0, 2.2), (1.9, .1, .1), AHSK); g.boru([(0, 0, 2.2), (0, 0, 1.15)], .014, KUM, 4); kova(g, 0, 0, .9); kova(g, 1.2, -.3); kup(g, -1.3, .1, 0, .3, .7)


@esya('golgelik', 'avlu')
def _(g):
    P = [(-1.6, -1.3, 2.3), (1.6, -1.3, 2.5), (1.6, 1.3, 2.2), (-1.6, 1.3, 2.5)]; [direk(g, p[0], p[1], p[2] + .1, .055) for p in P]; bez(g, [P[3], P[2]], [P[0], P[1]], KIRM, n=5, m=5, sark=.35, alfa=(0, .0)); kilim(g, 0, 0, 2.4, 1.7, h('#2f6f78')); g.silindir(0, 0, .04, .34, .42, h('#a88a60'), PARCA, 12); [g.boru([(x, y, .05), (x, y, .2)], .24, c, 9, BEZ, PARCA, None, True) for x, y, c in ((.85, .2, KIRMK), (-.85, .1, h('#c98a3a')), (.05, -.8, KIRMK))]
    if not g.kati:
        g.boru([(0, 0, .34), (0, 0, .5)], .09, h('#b4aea6'), 8, METAL, PARCA, .05); [g.boru([(x, y, .34), (x, y, .41)], .03, KREM, 7, DUZ, PARCA, .04) for x, y in ((.2, .1), (-.2, .05))]


@esya('camasir', 'avlu')
def _(g):
    for s in (-1.9, 1.9):
        direk(g, s, 0, 2.3, .06); ahsap(g, (s, 0, 2.2), (.06, .9, .06), AHSK)
    for y in (-.4, .4):
        g.boru([(-1.9, y, 2.22), (0, y, 2.14), (1.9, y, 2.22)], .01, BEYAZ, 4)
    for x0, x1, y, L, c in ((-1.7, -1.0, -.4, .95, BEYAZ), (-.85, -.35, -.4, .7, h('#2f6f78')), (-.2, .75, -.4, 1.2, KUM), (.9, 1.6, -.4, .75, KIRM), (-1.5, -.6, .4, 1.15, h('#c98a3a')), (-.3, .3, .4, .7, BEYAZ), (.5, 1.5, .4, 1.0, KIRMK)):
        kumas(g, x0, x1, y, 2.16, L, c)


@esya('insaat', 'avlu')
def _(g):
    for j in range(5):
        for i in range(5):
            for k in range(2):
                if j == 4 and i > 2:
                    continue
                g.kutu((-1. + i * .24, -.25 + k * .5, .07 + j * .13), (.22, .46, .12), PARCA, kat_renk((1, 1, 1), g.r.uniform(.8, 1.1)), TUGLA)
    for i in range(7):
        ahsap(g, (.95 + (i % 4) * .2, 0, .08 + i // 4 * .09), (.18, 2.3, .07), kat_renk(AHS, g.r.uniform(.8, 1.15)), g.r.uniform(-.04, .04))
    cuval(g, -1., 1., 0, .27, .42); cuval(g, -.75, 1.35, 0, .27, .42); kup(g, -.1, 1.1, 0, .3, .6)


@esya('ot_sergi', 'avlu')
def _(g):   # kurutulan sifali otlar
    for i in range(2):
        y = -.6 + i * 1.2; [direk(g, s, y, 1.5, .045) for s in (-1.2, 1.2)]; g.boru([(-1.25, y, 1.45), (1.25, y, 1.45)], .035, AHSK, 5, AHSAP)
        if not g.kati:
            for k in range(8):
                x = -1.05 + k * .3; c = (h('#7f8a3c'), h('#a39a4a'), h('#8c6a3a'))[(k + i) % 3]; g.boru([(x, y, 1.44), (x, y, 1.25)], .03, c, 5, BEZ); yaprak(g, x, y, 1.28, 6, .32, .05, c, -1.6)
    kilim(g, 0, 0, 2., .7, h('#d9c39a')); [top(g, (-.8 + i * .2, g.r.uniform(-.2, .2), .06), .07, g.r.choice((h('#7f8a3c'), h('#b5533f'), SARI)), 5, .5) for i in range(9)]
