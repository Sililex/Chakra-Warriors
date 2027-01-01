"""Konoha 2 sokak esyasi: duvar dibine / avluya konan hazir koseler. Binalarla ayni 4 malzeme, her kose tek ag.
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


def cuval(g, x, y, z, r=.26, b=.5, c=KUM, dolu=None):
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


def kumas(g, x0, x1, y, z, L, c, iki=True):
    if g.kati:
        return
    n = max(2, int((x1 - x0) / .25)); f = lambda i, t: V((x0 + (x1 - x0) * i / n, y + math.sin(i * 1.4 + x0 * 3) * .05 * t, z - L * t))
    for i in range(n):
        for a, b in ((0, .5), (.5, 1)):
            for q in (-1, 1):
                g.yuz([f(i, b), f(i + 1, b), f(i + 1, a), f(i, a)], PARCA, g.at(BEZ, i / n, 1 - b, (i + 1) / n, 1 - a), c, (0, q, 0))


def direk(g, x, y, b, r=.045, c=AHSK):
    g.boru([(x, y, 0), (x, y, b)], r, c, 6, AHSAP)


def semsiye(g, x, y, z, r, c):
    direk(g, x, y, z + .3, .03, BEYAZ)
    if g.kati:
        return
    for i in range(10):
        a, b = 6.283 * i / 10, 6.283 * (i + 1) / 10; P = [V((x, y, z + .32)), V((x + r * math.cos(a), y + r * math.sin(a), z)), V((x + r * math.cos(b), y + r * math.sin(b), z))]; cc = c if i % 2 else BEYAZ
        g.yuz(P, PARCA, g.at(BEZ)[:3], [kat_renk(cc, 1.05), kat_renk(cc, .9), kat_renk(cc, .9)], (0, 0, 1)); g.yuz(P, PARCA, g.at(BEZ)[:3], kat_renk(cc, .55), (0, 0, -1))


# ---------------------------------------------------------------- duvar dibi
@esya('sandik', 'duvar')
def _(g):
    sandik(g, -.55, -.45, 0, .85, .7, .62, .05); sandik(g, .4, -.42, 0, .8, .66, .55, -.06, c=h('#a27a4f')); sandik(g, -.35, -.42, .63, .6, .5, .42, .2); cuval(g, 1.1, -.4, 0); cuval(g, .95, -.82, 0, .22, .4, KUM, h('#e8ddbe'))


@esya('fici', 'duvar')
def _(g):
    fici(g, -.6, -.4); fici(g, .1, -.42, c=h('#7a5236')); fici(g, -.25, -.42, .86, .3, .78); fici(g, .85, -.4, 0, .36, .8, su=True); kova(g, .55, -.95); ahsap(g, (.85, -.4, .82), (.9, .06, .03), a=.3)


@esya('saksilar', 'duvar')
def _(g):
    for s in (-.55, .55):
        ahsap(g, (s, -.3, .2), (.06, .42, .4), AHSK)
    ahsap(g, (0, -.3, .42), (1.5, .46, .05)); ahsap(g, (0, -.12, .78), (1.5, .22, .05)); [ahsap(g, (s, -.1, .6), (.05, .05, .36), AHSK) for s in (-.65, .65)]
    for i, (x, y, z, r) in enumerate(((-.5, -.36, .45, .15), (0, -.36, .45, .17), (.48, -.36, .45, .14), (-.35, -.12, .81, .1), (.3, -.12, .81, .11), (-1., -.35, 0, .24), (1.05, -.38, 0, .28), (.75, -.8, 0, .17))):
        saksi(g, x, y, z, r, r * 1.35, g.r.choice((h('#b5653f'), h('#8f9aa0'), h('#4f7387'), h('#c98f5a'))), (i * 2 + 1) % 3)


@esya('sebze', 'duvar')
def _(g):
    for s in (-.85, .85):
        ahsap(g, (s, -.35, .3), (.07, .6, .6), AHSK)
    for i, ic in enumerate(([KIZ, h('#d9573a')], [TUR, h('#eb9a48')], [YES, YES2])):
        sandik(g, -.62 + i * .62, -.42, .6, .56, .62, .2, 0, ic)
    for i, ic in enumerate(([MOR, h('#5d3a70')], [SARI, h('#ecd071')])):
        sandik(g, -.35 + i * .75, -.8, 0, .6, .42, .26, .05, ic)
    tabela(g, 0, -.05, 1.45, 1.3, .32, BEYAZ, 3); [direk(g, s, -.08, 1.6, .03) for s in (-.6, .6)]


@esya('odun', 'duvar')
def _(g):
    for s in (-1., 1.):
        direk(g, s, -.12, 1.5); direk(g, s, -.62, 1.35)
    g.kutu((0, -.36, 1.5), (2.4, .95, .05), CATI, CATIB, R=Matrix.Rotation(.14, 3, 'X'))
    for j in range(6):
        for i in range(9 - j % 2):
            x = -.84 + i * .21 + (j % 2) * .1; r = g.r.uniform(.085, .105); g.boru([(x, -.1, .12 + j * .185), (x, -.62 + g.r.uniform(-.04, .04), .12 + j * .185)], r, kat_renk(AHS, g.r.uniform(.75, 1.05)), 6, AHSAP)
            if not g.kati:
                g.duz([(x + r * math.cos(a), -.665, .12 + j * .185 + r * math.sin(a)) for a in [k * 1.047 for k in range(6)]], SIVA, h('#d9b483'), (0, -1, 0))
    g.boru([(1.4, -.45, 0), (1.4, -.45, .42)], .2, AHS, 9, AHSAP, kapak=False); g.silindir(1.4, -.45, .40, .43, .2, h('#d9b483'), SIVA, 9); ahsap(g, (1.45, -.45, .72), (.04, .04, .62), AHSK, .3); g.kutu((1.38, -.45, .5), (.2, .05, .1), PARCA, BORU, METAL)


@esya('copler', 'duvar')
def _(g):
    for x, c in ((-.55, h('#4f7a5c')), (.05, h('#49708c'))):
        g.boru([(x, -.38, 0), (x, -.38, .78)], .23, c, 12, BOYA, PARCA, .27); g.silindir(x, -.38, .78, .84, .29, kat_renk(c, 1.15), PARCA, 12); g.kutu((x, -.38, .88), (.16, .04, .05), PARCA, BORUK, METAL)
    cuval(g, .62, -.36, 0, .25, .42, h('#3b3f45')); cuval(g, .95, -.6, 0, .2, .34, h('#46494e')); ahsap(g, (-1., -.2, .6), (.04, .04, 1.2), AHS, .1); ahsap(g, (-1., -.24, .12), (.3, .08, .22), h('#c9a45c'))


@esya('tup', 'duvar')
def _(g):
    for i, (x, b, c) in enumerate(((-.5, 1.15, h('#9aa3a6')), (-.12, 1.15, h('#9aa3a6')), (.35, .75, h('#b5533f')))):
        g.silindir(x, -.25, 0, b, .16, c, BETON, 12); g.boru([(x, -.25, b), (x, -.25, b + .1)], .16, c, 12, DUZ, BETON, .06); g.boru([(x, -.25, b + .08), (x, -.25, b + .2)], .05, BORUK, 8)
    g.boru([(-.5, -.25, 1.33), (-.5, -.1, 1.45), (.75, -.1, 1.45), (.75, -.1, .9)], .025, BORU, 6); g.kutu((.8, -.12, .75), (.34, .2, .45), PARCA, h('#c9cbc4'), IZGARA); g.kutu((-.1, -.27, .06), (1.4, .5, .08), BETON, GRI)


@esya('bank', 'duvar')
def _(g):
    for s in (-.7, .7):
        ahsap(g, (s, -.4, .2), (.08, .4, .4), AHSK)
    for i in range(3):
        ahsap(g, (0, -.26 - i * .15, .42), (1.75, .13, .05), h('#a5543f'))
    ahsap(g, (0, -.12, .75), (1.75, .04, .16), h('#a5543f')); [ahsap(g, (s, -.12, .6), (.06, .04, .4), AHSK) for s in (-.7, .7)]; saksi(g, 1.2, -.35, 0, .22, .34, h('#8f9aa0'), 2); saksi(g, -1.15, -.35, 0, .18, .28, h('#b5653f'), 1)


@esya('merdiven', 'duvar')
def _(g):
    a, b = V((-.5, -.75, 0)), V((-.5, -.08, 2.6))
    for s in (-.2, .2):
        g.boru([a + V((s, 0, 0)), b + V((s, 0, 0))], .035, AHS, 5, AHSAP)
    for i in range(1, 8):
        p = a.lerp(b, i / 8); g.boru([p + V((-.2, 0, 0)), p + V((.2, 0, 0))], .022, AHS, 5, AHSAP)
    for i in range(4):   # boya kutulari + tahtalar
        g.silindir(.25 + i % 2 * .32, -.3 - i // 2 * .3, 0, .3, .13, (BEYAZ, KIZ, BORU, CATIK)[i], PARCA, 10)
    for i in range(4):
        ahsap(g, (1.05 + i * .07, -.2 - i * .05, 1.05 - i * .1), (.04, .2, 2.1 - i * .2), kat_renk(AHS, .85 + .08 * i), .1)


@esya('tezgah', 'duvar')
def _(g):
    ahsap(g, (0, -.62, .45), (2.1, .6, .9)); ahsap(g, (0, -.62, .92), (2.3, .75, .05), h('#a27a4f')); [direk(g, s, -.95, 2.1, .04) for s in (-1.1, 1.1)]; [direk(g, s, -.08, 2.44, .04) for s in (-1.1, 1.1)]
    if not g.kati:
        n = 8
        for i in range(n):
            x0, x1 = -1.25 + 2.5 * i / n, -1.25 + 2.5 * (i + 1) / n; c = h('#b8402f') if i % 2 else BEYAZ; P = [V((x0, -1.2, 2.05)), V((x1, -1.2, 2.05)), V((x1, 0, 2.5)), V((x0, 0, 2.5))]; g.yuz(P, PARCA, g.at(BEZ), c, (0, 0, 1)); g.yuz(P, PARCA, g.at(BEZ), kat_renk(c, .55), (0, 0, -1)); g.yuz([P[0] - V((0, 0, .2)), P[1] - V((0, 0, .2)), P[1], P[0]], PARCA, g.at(BEZ), c, (0, -1, 0))
    for i, ic in enumerate(([SARI], [KIZ], [YES], [TUR])):
        sandik(g, -.8 + i * .52, -.62, .95, .44, .5, .13, 0, ic)
    fener(g, -1.1, -1.3, 1.5, .15) if not g.kati else None; fener(g, 1.1, -1.3, 1.5, .15) if not g.kati else None


# ---------------------------------------------------------------- avlu / kose
@esya('araba', 'avlu')
def _(g):
    ahsap(g, (0, 0, .72), (1.9, 1.05, .07))
    for s in (-1, 1):
        ahsap(g, (0, s * .5, .9), (1.9, .05, .3)); ahsap(g, (1.55, s * .36, .72), (1.4, .06, .07), AHSK); P = [(-.1 + .46 * math.cos(i * .524), s * .64, .46 + .46 * math.sin(i * .524)) for i in range(13)]; g.boru(P, .04, AHSK, 5, AHSAP)
        for i in range(4):
            a = i * .785; g.boru([(-.1 + .44 * math.cos(a), s * .64, .46 + .44 * math.sin(a)), (-.1 - .44 * math.cos(a), s * .64, .46 - .44 * math.sin(a))], .022, AHS, 4, AHSAP)
    ahsap(g, (2.2, 0, .72), (.06, .8, .06), AHSK); ahsap(g, (1.3, 0, .34), (.06, .06, .68), AHSK); cuval(g, -.6, .1, .76, .28, .5); cuval(g, -.05, -.15, .76, .26, .46, h('#b9a47c')); sandik(g, .55, .05, .76, .55, .6, .34, .1, [TUR, SARI])


@esya('masa', 'avlu')
def _(g):
    g.silindir(0, 0, .68, .73, .52, h('#a27a4f'), PARCA, 14); g.boru([(0, 0, 0), (0, 0, .68)], .06, AHSK, 8, AHSAP); semsiye(g, 0, 0, 2.05, 1.35, KIZ)
    for i in range(4):
        a = i * 1.571 + .5; x, y = 1.0 * math.cos(a), 1.0 * math.sin(a); g.silindir(x, y, .38, .46, .2, h('#a5543f'), PARCA, 10); [g.boru([(x + .14 * math.cos(q * 2.09), y + .14 * math.sin(q * 2.09), 0), (x, y, .4)], .02, AHSK, 4, AHSAP) for q in range(3)]
    if not g.kati:
        for x, y in ((.2, .15), (-.22, .1), (.02, -.25)):
            g.boru([(x, y, .73), (x, y, .81)], .035, BEYAZ, 8, DUZ, PARCA, .05)
        g.boru([(-.05, .02, .73), (-.05, .02, .86)], .08, h('#4f7387'), 8, DUZ, PARCA, .05)


@esya('camasir', 'avlu')
def _(g):
    for s in (-1.9, 1.9):
        direk(g, s, 0, 2.2, .05); ahsap(g, (s, 0, 2.1), (.06, .9, .06), AHSK)
    if not g.kati:
        for y in (-.4, .4):
            g.boru([(-1.9, y, 2.12), (0, y, 2.04), (1.9, y, 2.12)], .01, BEYAZ, 4)
        for x0, x1, y, L, c in ((-1.7, -1.0, -.4, .95, BEYAZ), (-.85, -.35, -.4, .7, h('#5d86a8')), (-.2, .75, -.4, 1.2, h('#e3d6b8')), (.9, 1.6, -.4, .75, h('#b8503c')), (-1.5, -.6, .4, 1.15, h('#7d9a63')), (-.3, .3, .4, .7, BEYAZ), (.5, 1.5, .4, 1.0, h('#d8a24a'))):
            kumas(g, x0, x1, y, 2.06, L, c)
    g.boru([(.2, 0, 0), (.2, 0, .26)], .26, h('#a27a4f'), 10, AHSAP, PARCA, .34)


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
    g.silindir(-.3, 1.1, 0, .5, .3, h('#5f7f8c'), PARCA, 12); cuval(g, -1., 1., 0, .27, .42, h('#c9c9c2')); cuval(g, -.75, 1.35, 0, .27, .42, h('#c9c9c2')); ahsap(g, (.35, 1., .5), (.05, .05, 1.2), AHS, .4)


@esya('tas_kuyu', 'avlu')
def _(g):
    g.silindir(0, 0, 0, .75, .72, GRI, BETON, 14); g.silindir(0, 0, .72, .84, .8, kat_renk(GRI, 1.1), BETON, 14); g.silindir(0, 0, .84, .86, .58, h('#23333b'), PARCA, 14)
    for s in (-.72, .72):
        direk(g, s, 0, 2.2, .06)
    ahsap(g, (0, 0, 2.0), (1.6, .08, .08), AHSK); g.kutu((0, -.36, 2.35), (2., .85, .05), CATI, CATIK, R=Matrix.Rotation(.5, 3, 'X')); g.kutu((0, .36, 2.35), (2., .85, .05), CATI, CATIK, R=Matrix.Rotation(-.5, 3, 'X')); g.boru([(0, 0, 2.), (0, 0, 1.15)], .012, KUM, 4); kova(g, 0, 0, .9); kova(g, 1.1, -.3); saksi(g, -1.1, -.2, 0, .22, .3, h('#8f9aa0'), 0)


@esya('bahce', 'avlu')
def _(g):
    for s, a, b in ((-1, 2.6, .12), (1, 2.6, .12)):
        ahsap(g, (0, s * .8, .13), (a, b, .26), AHSK); ahsap(g, (s * 1.3, 0, .13), (b, 1.7, .26), AHSK)
    g.kutu((0, 0, .1), (2.5, 1.5, .2), BETON, TOPR)
    for i in range(5):
        for j in range(3):
            x, y = -1. + i * .5, -.5 + j * .5
            if j == 1 and not g.kati:
                g.boru([(x, y, .2), (x, y, 1.25)], .012, AHS, 4, AHSAP); yaprak(g, x, y, .5, 6, .4, .07, YES); yaprak(g, x, y, .85, 5, .3, .06, YES2); top(g, (x + .08, y, .7), .06, KIZ); top(g, (x - .07, y + .04, .95), .05, TUR)
            else:
                yaprak(g, x, y, .2, 10, .3, .1, YES2 if i % 2 else YES, .8)
    kova(g, 1.6, -.4)


# ---------------------------------------------------------------- mekan esyasi: bina ne is yapiyorsa onun esyasi (kullanici kurali 2026-12-19)
def hedef(g, x, y, z=1.9, r=.75, ayak=True):   # halkali hedef tahtasi, -Y'ye bakar... on yuz +y isterse a=pi
    g.boru([(x, y + .06, z), (x, y - .06, z)], r, h('#c9a066'), 16, AHSAP, PARCA, None, True)
    for i, (k, c) in enumerate(((.92, BEYAZ), (.68, KIZ), (.45, BEYAZ), (.2, KIZ))):
        g.yuz([(x + r * k * math.cos(a), y - .065 - i * .006, z + r * k * math.sin(a)) for a in [q * .3927 for q in range(16)]], PARCA, [g.at(DUZ)[0]] * 16, c, (0, -1, 0))
    if ayak:
        for s in (-1, 1):
            g.boru([(x + s * .15, y + .1, z + r * .7), (x + s * .6, y + .25, 0)], .05, AHSK, 6, AHSAP)
        g.boru([(x, y + .1, z + .3), (x, y + 1.0, 0)], .05, AHSK, 6, AHSAP)


def kunai(g, o, u):
    if g.kati:
        return
    o, u = V(o), V(u).normalized(); g.boru([o, o + u * .16], .004, h('#3d4248'), 4, METAL, PARCA, .03); g.boru([o + u * .16, o + u * .28], .014, BEYAZ, 5, BEZ)


def mizrak(g, x, y, b=2.2, e=.1):
    g.boru([(x, y - e, 0), (x, y, b)], .025, AHS, 5, AHSAP); g.boru([(x, y, b), (x, y + .01, b + .28)], .05, h('#aeb6ba'), 4, METAL, PARCA, .005)


def kilic(g, o, u, c=h('#22262c')):
    o, u = V(o), V(u).normalized(); g.boru([o, o + u * .72], .028, c, 6, DUZ); g.boru([o + u * .72, o + u * .75], .055, h('#c9a55c'), 8, METAL); g.boru([o + u * .75, o + u * .98], .022, BEYAZ, 6, BEZ)


@esya('m_talim', 'mekan')
def _(g):
    hedef(g, -.9, -.45, 1.45, .6); [kunai(g, (-.9 + a, -.53, 1.45 + b), (c, -1, .1)) for a, b, c in ((.1, .05, .2), (-.2, .15, -.1), (.02, -.28, .05))]
    g.boru([(.55, -.45, 0), (.55, -.45, 1.5)], .14, AHS, 9, AHSAP, PARCA, None, True); [g.boru([(.55, -.45, z), (.55, -.45, z + .3)], .155, KUM, 9, BEZ) for z in (.55, 1.05)]
    fici(g, 1.15, -.35, 0, .22, .5); [kilic(g, (1.1 + i * .06, -.3, .25), (.15 * i - .1, -.1, 1), (h('#22262c'), h('#7a2f2a'), AHSK)[i]) for i in range(3)]


@esya('m_silah', 'mekan')
def _(g):
    for s in (-1.5, -.2):
        ahsap(g, (s, -.2, .75), (.07, .3, 1.5), AHSK)
    for i, z in enumerate((.45, .85, 1.25)):
        ahsap(g, (-.85, -.28, z - .05), (1.35, .05, .06), AHS); kilic(g, (-1.35, -.34, z), (1, 0, 0), (h('#22262c'), h('#7a2f2a'), h('#2f4a6e'))[i])
    g.boru([(.35, -.5, .45), (.47, -.5, .45)], .34, GRI, 16, DUZ, BETON, None, True); [ahsap(g, (x, -.5, .24), (.06, .5, .48), AHSK) for x in (.26, .56)]   # bileme tasi
    g.boru([(1.15, -.5, 0), (1.15, -.5, .5)], .22, AHS, 10, AHSAP, PARCA, None, True); g.kutu((1.15, -.5, .6), (.5, .2, .2), PARCA, h('#3d4248'), METAL); g.boru([(1.4, -.5, .64), (1.66, -.5, .66)], .09, h('#3d4248'), 8, METAL, PARCA, .01); ahsap(g, (1.12, -.5, .73), (.3, .05, .05), AHS); g.kutu((1.28, -.5, .74), (.1, .1, .1), PARCA, BORU, METAL)
    [mizrak(g, 1.75 + i * .12, -.12, 2. + .1 * i) for i in range(3)]


@esya('m_sedye', 'mekan')
def _(g):
    for s in (-.28, .28):
        g.boru([(-1.5, -.5 + s, .5), (.6, -.5 + s, .5)], .03, AHS, 6, AHSAP)
    for x in (-1.2, .3):
        for s in (-.28, .28):
            ahsap(g, (x, -.5 + s, .25), (.05, .05, .5), AHSK)
    g.kutu((-.45, -.5, .54), (1.6, .56, .06), PARCA, BEYAZ, BEZ); g.kutu((-1.05, -.5, .62), (.32, .46, .12), PARCA, BEYAZ, BEZ); g.kutu((-.1, -.5, .59), (.9, .6, .05), PARCA, h('#7fa6a0'), BEZ)
    for i in range(2):
        g.boru([(1.0 + i * .16, -.3, 0), (1.05 + i * .16, -.06, 2.1)], .025, AHS, 5, AHSAP)
    g.kutu((1.1, -.2, 1.05), (.12, .04, 1.5), PARCA, BEYAZ, BEZ); sandik(g, 1.6, -.4, 0, .6, .5, .4, 0, None, h('#d8d2c2')); [g.boru([(1.45 + i * .14, -.4, .4), (1.45 + i * .14, -.4, .58)], .045, (h('#7fa6a0'), KIZ, SARI)[i], 8, DUZ, PARCA, .03) for i in range(3)]


@esya('m_carsaf', 'mekan_avlu')
def _(g):
    for s in (-2.2, 2.2):
        direk(g, s, 0, 2.2, .05); ahsap(g, (s, 0, 2.1), (.06, 1.3, .06), AHSK)
    for y in (-.6, 0, .6):
        if not g.kati:
            g.boru([(-2.2, y, 2.12), (0, y, 2.04), (2.2, y, 2.12)], .01, BEYAZ, 4)
        kumas(g, -1.9, -.1, y, 2.06, 1.5, BEYAZ); kumas(g, .15, 1.9, y, 2.06, 1.5, (BEYAZ, h('#cfe0dc'), BEYAZ)[int(y / .6) + 1])
    g.boru([(0, -1.1, 0), (0, -1.1, .3)], .28, h('#a27a4f'), 10, AHSAP, PARCA, .36)


@esya('m_ot', 'mekan')
def _(g):
    for s in (-1.1, 1.1):
        ahsap(g, (s, -.15, .9), (.07, .07, 1.8), AHSK); ahsap(g, (s, -.65, .35), (.07, .07, .7), AHSK)
    R = Matrix.Rotation(.35, 3, 'X')
    for i, c in enumerate((YES, h('#b98d3e'), KIZ, YESK)):
        o = V((-.8 + i * .53, -.42, .78)); g.kutu(o, (.48, .7, .05), PARCA, KUM, BEZ, R); [top(g, o + R @ V((g.r.uniform(-.18, .18), g.r.uniform(-.28, .28), .05)), .05, kat_renk(c, g.r.uniform(.8, 1.2)), 5, .5) for _ in range(12)]
    ahsap(g, (0, -.15, 1.8), (2.4, .06, .06), AHSK)
    for i in range(7):
        x = -.95 + i * .32; g.boru([(x, -.15, 1.78), (x, -.15, 1.62)], .02, KUM, 4, BEZ) if not g.kati else None
        if not g.kati:
            g.boru([(x, -.15, 1.64), (x, -.15, 1.3)], .03, (YES, YESK, MOR)[i % 3], 6, DUZ, PARCA, .1)
    g.boru([(1.45, -.5, 0), (1.45, -.5, .28)], .13, GRI, 10, DUZ, BETON, .2); g.boru([(1.45, -.5, .2), (1.6, -.45, .6)], .04, AHS, 6, AHSAP); cuval(g, -1.45, -.4, 0, .22, .42, KUM, YES)


@esya('m_terzi', 'mekan')
def _(g):
    for x, c, k in ((-.9, h('#31577a'), KIZ), (-.1, h('#b8503c'), SARI)):
        g.boru([(x, -.45, 0), (x, -.45, .7)], .03, AHSK, 6); g.silindir(x, -.45, 0, .04, .2, AHSK, PARCA, 10)
        for (a, ra), (b, rb) in zip(((.35, .3), (.75, .2), (1.0, .17), (1.35, .24), (1.45, .08)), ((.75, .2), (1.0, .17), (1.35, .24), (1.45, .08), (1.6, .07))):
            g.boru([(x, -.45, a), (x, -.45, b)], ra, c, 10, BEZ, PARCA, rb)
        [g.boru([(x + s * .2, -.45, 1.36), (x + s * .5, -.48, 1.1)], .07, c, 7, BEZ, PARCA, .13) for s in (-1, 1)]; g.boru([(x, -.45, .95), (x, -.45, 1.08)], .19, k, 10, BEZ)
    for j in range(3):
        for i in range(4 - j):
            g.boru([(.55 + i * .2 + j * .1, -.1, .1 + j * .17), (.55 + i * .2 + j * .1, -.95, .1 + j * .17)], .095, (KIZ, h('#31577a'), SARI, YES2, MOR, BEYAZ)[(i + j * 2) % 6], 8, BEZ, PARCA, None, True)


@esya('m_ramen', 'mekan')
def _(g):
    for x in (-1.2, -.6, 0):
        g.silindir(x, -.7, .42, .5, .19, h('#a5543f'), PARCA, 10); [g.boru([(x + .15 * math.cos(q * 1.57), -.7 + .15 * math.sin(q * 1.57), 0), (x, -.7, .44)], .02, AHSK, 4, AHSAP) for q in range(4)]
    for s in (-1, 1):
        g.kutu((.8, -.55 + s * .16, .5), (.62, .04, 1.0), PARCA, AHSK, AHSAP, Matrix.Rotation(s * .28, 3, 'X'))
    g.kutu((.8, -.74, .52), (.5, .02, .72), PARCA, h('#efe6cf'), BEZ, Matrix.Rotation(-.28, 3, 'X')); [g.kutu((.62 + i * .12, -.755, .55), (.035, .01, .5 - .08 * (i % 2)), PARCA, h('#2a2420'), DUZ, Matrix.Rotation(-.28, 3, 'X')) for i in range(4)]
    g.boru([(1.5, -.45, 0), (1.5, -.45, .3)], .24, h('#5b5a58'), 10, DUZ, BETON); g.boru([(1.5, -.45, .3), (1.5, -.45, .85)], .26, BORU, 12, METAL); g.silindir(1.5, -.45, .78, .8, .24, h('#c08a4a'), SIVA, 12)
    sandik(g, -1.6, -.25, 0, .5, .4, .35); [g.boru([(-1.6, -.25, .36 + i * .06), (-1.6, -.25, .43 + i * .06)], .06, (BEYAZ, KIZ)[i % 2], 8, DUZ, PARCA, .12) for i in range(5)]


@esya('m_kitap', 'mekan')
def _(g):
    for x in (-1.1, 1.1):
        ahsap(g, (x, -.25, .9), (.06, .42, 1.8), AHSK)
    C = (h('#8c3b32'), h('#31577a'), h('#4d6b45'), h('#c9a55c'), h('#d8cbb0'), h('#5d4a6e'))
    for j, z in enumerate((.15, .7, 1.25)):
        ahsap(g, (0, -.25, z), (2.2, .42, .05)); x = -1.02
        while x < .95 and not g.kati:
            w, b = g.r.uniform(.05, .1), g.r.uniform(.26, .38)
            if j == 1:
                g.boru([(x + .05, -.1, z + .08), (x + .05, -.45, z + .08)], .045, h('#e6dcc0'), 7, BEZ, PARCA, None, True); g.boru([(x + .05, -.1, z + .165), (x + .05, -.45, z + .165)], .045, g.r.choice(C), 7, BEZ, PARCA, None, True); x += .1
            else:
                g.kutu((x + w / 2, -.27, z + .03 + b / 2), (w, .28, b), PARCA, g.r.choice(C), BEZ); x += w + .01
    g.kutu((0, -.28, 1.85), (2.5, .75, .05), CATI, CATIB, R=Matrix.Rotation(.16, 3, 'X')); sandik(g, 1.55, -.4, 0, .6, .5, .35, .1, None); g.kutu((1.55, -.4, .42), (.45, .34, .12), PARCA, C[1], BEZ)


@esya('m_han', 'mekan')
def _(g):
    for s in (-.7, .7):
        ahsap(g, (s - .4, -.4, .2), (.08, .4, .4), AHSK)
    ahsap(g, (-.4, -.4, .42), (1.75, .5, .06), h('#a5543f')); g.kutu((-.9, -.4, .6), (.5, .3, .3), PARCA, h('#7a5236'), BEZ); g.kutu((-.9, -.4, .6), (.52, .06, .32), PARCA, h('#c9a55c'), BEZ); cuval(g, .0, -.4, .45, .18, .34, h('#4d6b45'))
    sandik(g, .95, -.4, 0, .75, .5, .5, 0, None, h('#6e452c')); g.kutu((.95, -.4, .62), (.55, .36, .22), PARCA, h('#31577a'), BEZ)
    direk(g, 1.65, -.35, 2.1, .05); ahsap(g, (1.65, -.6, 2.0), (.05, .5, .05), AHSK); fener(g, 1.65, -.82, 1.65, .2) if not g.kati else None


@esya('m_nobet', 'mekan')
def _(g):
    ahsap(g, (-.9, -.55, .06), (1.2, 1.1, .12), AHSK); [ahsap(g, (-.9 + s * .55, -.55, 1.2), (.07, 1.1, 2.3)) for s in (-1, 1)]; ahsap(g, (-.9, -.04, 1.2), (1.1, .06, 2.3)); g.kutu((-.9, -.6, 2.42), (1.5, 1.5, .08), CATI, CATIK, R=Matrix.Rotation(.14, 3, 'X')); ahsap(g, (-.9, -.3, .5), (.6, .3, .06), AHS)
    for s in (.1, 1.3):
        ahsap(g, (s, -.2, .5), (.06, .3, 1.0), AHSK)
    ahsap(g, (.7, -.2, .95), (1.3, .08, .08), AHS); [mizrak(g, .3 + i * .27, -.15, 2.1, .18) for i in range(4)]
    for s in (-1, 1):   # yol engeli
        g.boru([(1.95 + s * .3, -.9, 0), (1.95 - s * .3, -.9, .9)], .04, AHSK, 5, AHSAP)
    g.boru([(1.95, -1.1, .5), (1.95, .0, .5)], .06, BEYAZ, 7, BOYA); [g.boru([(1.95, y, .5), (1.95, y + .18, .5)], .064, KIZ, 7, BOYA) for y in (-1., -.6, -.2)]


@esya('m_ilan', 'mekan')
def _(g):
    for s in (-.95, .95):
        direk(g, s, -.3, 2.0, .06)
    ahsap(g, (0, -.3, 1.3), (1.9, .07, 1.1)); g.kutu((0, -.35, 2.05), (2.4, .7, .06), CATI, CATIK, R=Matrix.Rotation(.2, 3, 'X'))
    for i in range(9):
        x, z = -.72 + (i % 5) * .36, 1.58 - i // 5 * .5; w, b = g.r.uniform(.22, .3), g.r.uniform(.3, .4)
        if not g.kati:
            g.kutu((x, -.345, z), (w, .01, b), PARCA, kat_renk(BEYAZ, g.r.uniform(.85, 1.05)), BEZ, Matrix.Rotation(g.r.uniform(-.08, .08), 3, 'Y')); [g.kutu((x, -.354, z + .08 - k * .07), (w * .7, .004, .018), PARCA, h('#2a2420'), DUZ) for k in range(3)]; g.kutu((x, -.356, z + b * .42), (.03, .02, .03), PARCA, KIZ, DUZ)
    for s in (1.4, 2.5):
        ahsap(g, (s, -.4, .2), (.07, .4, .4), AHSK)
    ahsap(g, (1.95, -.4, .42), (1.4, .45, .06), h('#a5543f'))


@esya('m_cicek', 'mekan')
def _(g):
    for j, (y, z) in enumerate(((-.8, 0), (-.5, .28), (-.2, .56))):
        if j:
            ahsap(g, (0, y, z / 2), (2.4, .32, z))
        for i in range(6):
            x = -1. + i * .4; kova(g, x, y, z, .13, .24, (BORU, h('#4f7387'), h('#b5653f'))[(i + j) % 3])
            if not g.kati:
                yaprak(g, x, y, z + .2, 6, .28, .05, YESK); c = (KIZ, SARI, MOR, BEYAZ, h('#e08a9a'), TUR)[(i * 2 + j) % 6]; [top(g, (x + .09 * math.cos(q), y + .09 * math.sin(q), z + g.r.uniform(.42, .55)), .055, c, 5, .7) for q in (0, 1.3, 2.5, 3.8, 5.)]


@esya('m_kukla', 'mekan')
def _(g):
    """Vurulabilir talim kuklasi (oyun: scripts/actors/dummy.gd): yere cakili kutuk, saman govde, ip baglari, kol kutugu, bezli bas, vurus izleri."""
    g.boru([(0, 0, z) for z in (-.4, .25, .9, 1.5, 1.85)], .17, AHSK, 10, AHSAP, PARCA, .15)
    pr = ((.62, .2), (.72, .31), (.95, .36), (1.2, .37), (1.42, .31), (1.5, .2))
    for (z, r), (z2, r2) in zip(pr, pr[1:]):
        g.boru([(0, 0, z), (0, 0, z2)], r, h('#cfa95a'), 12, BEZ, PARCA, r2)
    for i in range(16):   # etekten tasan saman
        a = i * .393; g.boru([(.27 * math.cos(a), .27 * math.sin(a), .74), (.36 * math.cos(a + .1), .36 * math.sin(a + .1), .5 + .06 * (i % 3))], .045, kat_renk(h('#cfa95a'), .85 + .1 * (i % 3)), 4, BEZ, PARCA, .008)
    for z, r in ((.8, .345), (1.07, .385), (1.36, .345)):
        g.boru([(0, 0, z - .03), (0, 0, z + .03)], r, h('#6b4a2c'), 12, BEZ)
    g.boru([(-.8, 0, 1.5), (0, 0, 1.53), (.8, 0, 1.5)], .075, AHS, 8, AHSAP, PARCA, None, True)
    for s in (-1, 1):
        g.boru([(s * .5, 0, 1.51), (s * .74, 0, 1.5)], .12, h('#cfa95a'), 9, BEZ, PARCA, None, True); [g.boru([(s * x - .02, 0, 1.51), (s * x + .02, 0, 1.51)], .13, h('#6b4a2c'), 9, BEZ) for x in (.53, .7)]
        for y in (-.2, .2):
            g.boru([(s * .2, y, 1.4), (-s * .2, y, 1.64)], .022, h('#6b4a2c'), 5, BEZ)
    pr = ((1.62, .12), (1.7, .2), (1.86, .235), (2.02, .19), (2.12, .08))
    for (z, r), (z2, r2) in zip(pr, pr[1:]):
        g.boru([(0, 0, z), (0, 0, z2)], r, h('#e3d3ac'), 12, BEZ, PARCA, r2)
    g.boru([(0, 0, 2.1), (0, 0, 2.14), (0, 0, 2.3)], .07, h('#cfa95a'), 7, BEZ, PARCA, .13); g.boru([(0, 0, 1.63), (0, 0, 1.68)], .15, h('#6b4a2c'), 10, BEZ)
    g.boru([(0, 0, 1.87), (0, 0, 1.95)], .245, h('#a8372c'), 12, BEZ)   # alin bandi + yuz (boya)
    for s in (-1, 1):
        g.kutu((s * .085, -.232, 1.81), (.075, .02, .02), PARCA, h('#2a2420'), DUZ, Matrix.Rotation(s * .25, 3, 'Y'))
    g.kutu((0, -.225, 1.73), (.09, .02, .018), PARCA, h('#2a2420'), DUZ)
    for i, (x, z, a) in enumerate(((-.1, 1.22, .5), (.08, 1.0, -.4), (.12, 1.26, .7))):   # kesik izleri + saplanmis kunai
        g.kutu((x, -.375, z), (.2, .02, .025), PARCA, h('#6b4a2c'), DUZ, Matrix.Rotation(a, 3, 'Y'))
    kunai(g, (.16, -.33, 1.12), (.25, -1, .25)); kunai(g, (-.17, -.31, .94), (-.35, -1, .1))


@esya('m_avlu', 'mekan_avlu')
def _(g):
    """AKADEMI TALIM AVLUSU 34 x 22 (orta orijin, acik yuz -Y): kum saha, 5 hedef (oyundaki atis dersiyle ayni yerler), alcak cit, silah sehpasi,
    denge kalasi, atlama kutukleri, bank, can. Gercek kuklalar (oyun) y=+0.4'te: x -15.6,-5.2,5.2,15.6; orasi ve onu bos."""
    X, Y = 17., 11.
    g.kutu((0, 0, -.06), (2 * X - 1.2, 2 * Y - 1.2, .2), BETON, h('#dcbf8c'))
    for a, b in (((-X, -Y), (-X, Y)), ((-X, Y), (X, Y)), ((X, Y), (X, -Y)), ((-X, -Y), (-5, -Y)), ((5, -Y), (X, -Y))):
        a, b = V((*a, 0)), V((*b, 0)); L = (b - a).length; u = (b - a) / L; n = max(1, round(L / 2.4)); [g.boru([a + u * L * i / n, a + u * L * i / n + V((0, 0, 1.05))], .07, AHSK, 6, AHSAP) for i in range(n + 1)]
        [g.boru([a + V((0, 0, z)), b + V((0, 0, z))], .05, AHS, 6, AHSAP) for z in (.45, .9)]
    for s in (-5, 5):
        g.boru([(s, -Y, 0), (s, -Y, 3.2)], .13, h('#a5543f'), 8, AHSAP)
    ahsap(g, (0, -Y, 3.1), (11.2, .2, .22), h('#a5543f')); ahsap(g, (0, -Y, 2.6), (10, .12, .14), h('#a5543f')); tabela(g, 0, -Y + .1, 2.85, 2.2, .5, BEYAZ, 2) if False else None
    for i, x in enumerate((-15, -7.5, 0, 7.5, 15)):
        hedef(g, x, 9.7, 1.9, .85); [kunai(g, (x + g.r.uniform(-.5, .5), 9.6, 1.9 + g.r.uniform(-.5, .5)), (g.r.uniform(-.2, .2), -1, .1)) for _ in range(2 + i % 3)]
    for i in range(6):   # kutuk basamaklari + denge kalasi
        z = .3 + .18 * i; g.boru([(-13.5 + i * 1.15, 6.4 + .5 * (i % 2), 0), (-13.5 + i * 1.15, 6.4 + .5 * (i % 2), z)], .34, AHS, 10, AHSAP, PARCA, None, True)
    [ahsap(g, (x, 6.3, .3), (.35, .7, .6), AHSK) for x in (5.6, 11.4)]; ahsap(g, (8.5, 6.3, .7), (7, .34, .2), AHS)
    for x in (-15.9, 15.9):   # silah sehpasi + bank yanlarda
        [ahsap(g, (x, y, .6), (.3, .08, 1.2), AHSK) for y in (-5, -3)]; ahsap(g, (x, -4, .9), (.12, 2.1, .08)); [g.boru([(x - .12 * (1 if x > 0 else -1), -4.8 + i * .32, .02), (x, -4.8 + i * .32, 1.5)], .03, (AHS, h('#22262c'), h('#a5543f'))[i % 3], 6, AHSAP) for i in range(6)]
        [ahsap(g, (x, y, .22), (.4, .08, .44), AHSK) for y in (-8.6, -7)]; ahsap(g, (x, -7.8, .46), (.5, 2., .07), h('#a27a4f'))
    fici(g, 13.6, -10.1, 0, .3, .7, su=True); sandik(g, -13.4, -10.1, 0, .8, .6, .5); [direk(g, x, -10.1, 2.3, .07) for x in (8.2, 9.4)]; ahsap(g, (8.8, -10.1, 2.3), (1.7, .14, .12), AHSK); g.boru([(8.8, -10.1, 2.2), (8.8, -10.1, 2.05), (8.8, -10.1, 1.65)], .1, h('#8a7434'), 10, METAL, PARCA, .22)


MEKAN = dict(weapon_shop=['m_silah'], forge=['m_silah'], hospital=['m_sedye', 'm_carsaf', 'm_ot'], pharmacy=['m_ot'], tailor=['m_terzi'], ramen=['m_ramen'], bbq=['m_ramen'], teahouse=['masa', 'm_ramen'], dango_shop=['masa', 'm_ramen'],
             inn=['m_han'], hotel=['m_han', 'm_han'], bookshop=['m_kitap'], library=['m_kitap', 'bank'], archive=['m_kitap'], scrolls=['m_kitap'], contract_hall=['m_kitap', 'm_ilan'], mission_office=['m_ilan', 'm_nobet'], admin_tower=['m_ilan', 'bank'],
             hokage_tower=['m_nobet', 'm_nobet', 'm_ilan'], anbu_hq=['m_talim', 'm_nobet'], uchiha_police=['m_nobet', 'm_talim', 'm_ilan'], florist=['m_cicek'], dojo=['m_talim', 'm_silah', 'bank'], hyuga_compound=['m_talim', 'm_nobet'], academy=['m_ilan', 'bank'],
             fish_market=['sebze', 'sandik'], orphan_shelter=['camasir', 'bank'], gate_guard_booth=['m_nobet'], farmhouse=['araba', 'bahce', 'odun'])
