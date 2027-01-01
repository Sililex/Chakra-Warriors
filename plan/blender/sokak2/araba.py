"""Öküz arabası (Konoha sokak takımının dokusu): bez tenteli kervan arabası + sandık / çuval / küp yüklü tüccar arabası + tekerlek (ayrı parça: yol gittikçe döner).
Orijin zeminde, dingilin ortası; önü (öküz) +Y (oyunda -Z). Tekerlek orijini göbeğinde, yarıçapı .72 m, iki yanda x = ±1.12, z = .72, y = -.15.
blender -b --python plan/blender/sokak2/araba.py -- konoha cikar|onizle <yol>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sokak_kit import *
AH, AHA, AHK_ = h('#8a6242'), h('#b18a5f'), h('#553c2b'); DEM = h('#4a4a4e'); IPR = h('#c8ab74'); TW, TZ, TY = 1.12, .72, -.15


def kasa(g, yan=.46):      # döşeme tahtaları, yan korkuluk, dingil, ok ve boyunduruğa giden iki kol
    for i in range(7): g.kutu((-.84 + i * .28, 0, 1.06), (.262, 3.3, .06), PARCA, kat_renk(AH, g.r.uniform(.86, 1.12)), AHSAP)
    for y in (-1.35, -.15, 1.15): g.kutu((0, y, .98), (1.86, .13, .11), PARCA, AHK_, AHSAP)
    [g.kutu((s * .72, 0, .91), (.11, 3.4, .12), PARCA, AHK_, AHSAP) for s in (-1, 1)]; g.boru([(-TW - .12, TY, TZ), (TW + .12, TY, TZ)], .055, DEM, 8, METAL); [g.kutu((s * .72, TY, .82), (.16, .2, .12), PARCA, DEM, METAL) for s in (-1, 1)]
    for s in (-1, 1):
        for y in (-1.6, -.82, 0, .82, 1.6): g.kutu((s * .96, y, 1.09 + yan / 2), (.07, .08, yan + .1), PARCA, AHK_, AHSAP)
        for j in range(2): g.kutu((s * .99, 0, 1.2 + j * yan * .52), (.04, 3.3, .15), PARCA, kat_renk(AHA, g.r.uniform(.85, 1.05)), AHSAP)
        g.boru([(s * .72, 1.5, .92), (s * .62, 2.6, 1.02), (s * .50, 4.55, 1.22)], .05, AH, 7, AHSAP); g.boru([(s * .66, 1.75, .98), (s * .66, 1.85, .98)], .075, IPR, 8, BEZ)
    for j in range(2): g.kutu((0, -1.63, 1.2 + j * yan * .52), (1.9, .04, .15), PARCA, kat_renk(AHA, .95), AHSAP)
    g.kutu((0, 1.62, 1.24), (1.9, .05, .30), PARCA, AH, AHSAP); g.boru([(-.62, 2.6, 1.02), (.62, 2.6, 1.02)], .035, AHK_, 6, AHSAP)
    [g.boru([(s * .8, -1.45, .96), (s * .8, -1.52, .42)], .032, AHK_, 6, AHSAP) for s in (-1, 1)]      # duruşta dayanak


@parca('araba_kervan', 'araba')
def _(g):      # kervan: kasnaklı bez tente, arkada bağlı fıçı, yanda asılı kova / tava / fener
    kasa(g); YAR, TEP, N = 1.0, 2.62, 14; f = lambda u, q=0.: V((-math.cos(u * math.pi) * (YAR + q), 0, 1.5 + (abs(math.sin(u * math.pi)) ** .82) * (TEP - 1.5 + q)))
    for y in (-1.5, -.5, .5, 1.5): g.boru([f(i / N, -.03) + V((0, y, 0)) for i in range(N + 1)], .026, AHK_, 5, AHSAP)
    B = h('#dccfae')
    if g.uzak or g.kati: g.kutu((0, 0, 2.0), (1.9, 3.1, 1.1), PARCA, B, BEZ); return
    Y = [-1.62, -1.0, -.5, 0, .5, 1.0, 1.62]; nok = lambda i, j: f(i / N, .035 - (.05 if j % 2 else 0) * math.sin(math.pi * i / N)) + V((0, Y[j], 0))
    for j in range(6):
        for i in range(N):
            c = kat_renk(B, 1. - .10 * abs(i / (N - 1) - .5) - (.05 if j in (0, 5) else 0)); q = [nok(i, j), nok(i, j + 1), nok(i + 1, j + 1), nok(i + 1, j)]; o = sum(q, V((0, 0, 0))) / 4; g.yuz(q, PARCA, g.at(BEZ, .1 + .5 * i / N, .1 + .5 * j / 6, .1 + .5 * (i + 1) / N, .1 + .5 * (j + 1) / 6), c, o - V((0, o.y, 1.4)))
    for i, j, yc in ((4, 1, h('#b7a27a')), (9, 3, h('#c4b48e')), (6, 4, h('#a9946c'))):      # yamalar
        q = [nok(i, j), nok(i, j + 1), nok(i + 2, j + 1), nok(i + 2, j)]; o = sum(q, V((0, 0, 0))) / 4; nn = V((o.x, 0, o.z - 1.5)).normalized(); q = [o + (v - o) * .72 + nn * .03 for v in q]; g.yuz(q, PARCA, g.at(BEZ, .2, .2, .5, .5), yc, nn)
    i0 = len(g.f); [bez(g, [(s * (YAR + .035), y0, 1.52), (s * (YAR + .035), y0 + .78, 1.52)], [(s * (YAR + .06), y0 + .02, 1.28), (s * (YAR + .06), y0 + .76, 1.28)], kat_renk(B, .82), n=2, m=1, sark=0, alfa=(.1, .5)) for s in (-1, 1) for y0 in (-1.58, -.78, .02, .82)]
    for y in (-1.6, 1.6): [bez(g, [(s * .95, y, 1.55), (s * .62, y, 2.36)], [(s * .72, y, 1.35), (s * .46, y, 2.2)], kat_renk(B, .74), n=2, m=2, sark=0, alfa=(.05, .35)) for s in (-1, 1)]
    for y in (-1.05, -.35, .4): sandik(g, -.5, y, 1.09, .62, .56, .5); cuval(g, .42, y, 1.09, .27, .5, h('#b79d6c'))
    fici(g, 0, -1.95, .98, .27, .62, AHA); g.boru([(-.4, -1.66, 1.4), (0, -2.24, 1.36), (.4, -1.66, 1.4)], .022, IPR, 5, BEZ); g.kutu((0, -1.95, .95), (.7, .6, .06), PARCA, AHK_, AHSAP)
    kova(g, 1.12, .95, .98, .13, .22); kfener(g, 1.02, 1.72, 1.92, .14, h('#ffb45e')); g.boru([(.95, 1.55, 1.9), (1.06, 1.78, 1.94)], .02, DEM, 5); g.boru([(-1.05, .5, 1.32), (-1.08, .5, 1.3)], .15, h('#3a3a3d'), 10, METAL, PARCA, None, True); g.boru([(-1.06, .5, 1.45), (-1.06, .5, 1.68)], .018, DEM, 5)


@parca('araba_tuccar', 'araba')
def _(g):      # tüccar: açık kasa; sandık yığını yarı örtülü, çuvallar, küpler, rulo kumaş
    kasa(g, .5); R = [h('#a63f2d'), h('#2f5f86'), h('#d29a35'), h('#5f7f45')]
    if g.uzak or g.kati: g.kutu((0, -.3, 1.5), (1.7, 2.6, .9), PARCA, AHA, AHSAP); return
    sandik(g, -.48, -1.1, 1.09, .78, .72, .6); sandik(g, .42, -1.12, 1.09, .74, .7, .5, .12); sandik(g, -.18, -1.08, 1.68, .7, .62, .44, -.2); ortu(g, -.66, .54, -1.52, -.68, 2.15, 1.72, R[1])
    for i, (x, y) in enumerate(((-.58, -.2), (-.02, -.26), (.55, -.2), (-.3, .3), (.32, .26))): cuval(g, x, y, 1.09, .28, .48, (h('#b79d6c'), h('#a58a5c'))[i % 2], (None, R[2], None, h('#e6dcc0'), None)[i])
    cuval(g, .05, .05, 1.52, .26, .42, h('#c2a878')); [kup(g, -.62 + i * .42, 1.05, 1.09, .19, (.52, .44, .56, .4)[i], (h('#b5673a'), h('#8e4f35'), h('#c98a56'), h('#6f7f8a'))[i]) for i in range(4)]
    for i in range(5): g.boru([(.62 + .13 * (i % 2), .35 + .06 * i, 1.16 + .13 * (i // 2)), (.62 + .13 * (i % 2), .98 + .03 * i, 1.2 + .13 * (i // 2))], .075, R[i % 4], 8, BEZ, PARCA, None, True)
    g.boru([(-1.0, -.62, 1.58), (0, -1.1, 2.22), (1.0, -.62, 1.58)], .02, IPR, 5, BEZ); g.boru([(-1.0, -1.55, 1.58), (0, -1.12, 2.22), (1.0, -1.55, 1.58)], .02, IPR, 5, BEZ); kfener(g, -1.04, 1.72, 1.9, .14, h('#ffb45e')); g.boru([(-.96, 1.6, 1.2), (-.96, 1.62, 1.95), (-1.06, 1.76, 1.94)], .026, AHK_, 6, AHSAP)


@parca('araba_teker', 'asma')
def _(g):      # ispitli ahşap tekerlek, demir çember; ekseni X
    r, n, k = TZ, 20 if not g.uzak else 10, .075; C = lambda q, y: V((y, q * 1., 0))
    def cember(r0, r1, w, c, at):
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; p = lambda t, q, x: V((x, math.cos(t) * q, math.sin(t) * q)); o = p((a + b) / 2, 1, 0); cc = kat_renk(c, .9 + .12 * (i % 3))
            for x in (-w, w): g.yuz([p(a, r0, x), p(b, r0, x), p(b, r1, x), p(a, r1, x)], PARCA, g.at(at, i / n * 2 % 1, 0, i / n * 2 % 1 + .1, 1), cc, (x, 0, 0))
            g.yuz([p(a, r1, -w), p(b, r1, -w), p(b, r1, w), p(a, r1, w)], PARCA, g.at(at), kat_renk(cc, .85), o); g.yuz([p(a, r0, -w), p(b, r0, -w), p(b, r0, w), p(a, r0, w)], PARCA, g.at(at), kat_renk(cc, .7), -o)
    cember(r - .13, r - .025, k * .8, AH, AHSAP); cember(r - .028, r, k * .9, DEM, METAL); g.boru([(-.15, 0, 0), (.15, 0, 0)], .12, AHK_, 10, AHSAP, PARCA, None, True); g.boru([(-.17, 0, 0), (.17, 0, 0)], .05, DEM, 8, METAL, PARCA, None, True); [g.boru([(s * .1, 0, 0), (s * .125, 0, 0)], .128, DEM, 10, METAL) for s in (-1, 1)]
    for i in range(10 if not g.uzak else 5): a = 2 * math.pi * i / (10 if not g.uzak else 5); g.boru([(0, math.cos(a) * .09, math.sin(a) * .09), (0, math.cos(a) * (r - .11), math.sin(a) * (r - .11))], .034, kat_renk(AHA, .9 + .1 * (i % 2)), 5, AHSAP, PARCA, .026)


if 'cikar' in sys.argv: cikar(.25)
elif 'onizle' in sys.argv:
    P['toplu1'] = (P['araba_kervan'][0], 'duvar'); onizle(sys.argv[-1], 3, 6.)
