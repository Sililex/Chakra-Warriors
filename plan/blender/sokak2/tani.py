"""Tanigakure sokakları: dar vadi köyü: makara ve sepet asansörü, çömlekçi çarkı, kilim, tahıl eleği, kuru ot, ip merdiven, uçurtma."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sokak_kit import *
AH, AHA, AHK_ = h('#86664a'), h('#ab8a66'), h('#533f30'); TOP_ = [h('#b9764a'), h('#d09a68'), h('#8d5840'), h('#c9b084')]; TUR, KIZ_, SAR, KREM, YES = h('#c06f38'), h('#9a3f38'), h('#d3a24a'), h('#ebdfc2'), h('#6f8150'); TAS, TASK = h('#a89a82'), h('#7c705e'); IP = h('#b89a62'); FEN = h('#ffd18c'); DEM = h('#5d5b58')


def kilim(g, ust, alt, r, sal=.85):      # şeritli dokuma
    (ax, ay, az), (bx, by, bz) = ust; (cx, cy, cz), (dx, dy, dz) = alt; n = 7 if not g.uzak else 3
    for i in range(n): t0, t1 = i / n, (i + 1) / n; L = lambda a, b, t: tuple(p + (q - p) * t for p, q in zip(a, b)); bez(g, [L(ust[0], alt[0], t0), L(ust[1], alt[1], t0)], [L(ust[0], alt[0], t1), L(ust[1], alt[1], t1)], r[i % len(r)], n=1, m=1, sark=0, alfa=(t0 * sal, t1 * sal))


def makara(g, x, y, z, r=.16):
    g.boru([(x - .05, y, z), (x + .05, y, z)], r, AHA, 12, AHSAP, PARCA, None, True); [g.boru([(x + s * .055, y, z), (x + s * .07, y, z)], r * 1.15, AHK_, 12, AHSAP, PARCA, None, True) for s in (-1, 1)]; g.boru([(x - .12, y, z), (x + .12, y, z)], .025, DEM, 5)


@parca('tz_kilim', 'tezgah', [(.1, .45, 0, 'sat')], True)
def _(g):
    cati_bez(g, 2.8, 2.7, 2.2, -.1, -1.75, TUR, sark=.18, dilim=6); tezgah(g, 2.4, .75, .7, -1.15, AH, None); kilim(g, [(-.75, -1.56, .74), (.75, -1.56, .74)], [(-.75, -1.6, .12), (.75, -1.6, .12)], [KIZ_, SAR, KREM, TUR, YES])
    for i in range(5): x = -.95 + i * .47; [g.boru([(x, -1.42, .8 + j * .15), (x, -.88, .8 + j * .15)], .075, [KIZ_, SAR, YES, TUR, KREM][(i + j) % 5], 8, BEZ, PARCA, None, True) for j in range(2 - i % 2)]
    [kilim(g, [(-1.2 + i * .85, -.14, 2.35), (-.5 + i * .85, -.14, 2.35)], [(-1.2 + i * .85, -.12, 1.0), (-.5 + i * .85, -.12, 1.0)], [[KIZ_, KREM, SAR], [YES, KREM, TUR], [SAR, KIZ_, KREM]][i], .5) for i in range(3)]; kfener(g, -1.32, -1.86, 2.14, .18, FEN); kfener(g, 1.32, -1.86, 2.14, .18, FEN)


@parca('tz_tahil', 'tezgah', [(-.1, .4, 0, 'sat')], True)
def _(g):      # çuval çuval tahıl, terazi
    cati_dam(g, 2.7, -.05, -1.65, 2.7, 2.2, h('#b39a5e'), 4, AHK_, BEZ, .24); tezgah(g, 2.4, .6, .8, -.95, AHA, None); [cuval(g, -.95 + i * .48, -1.55, 0, .23, .46, h('#a48c62'), (h('#d8b45c'), h('#c9764a'), h('#e8dcb8'), h('#8a5a3c'), h('#a9a35c'))[i]) for i in range(5)]
    g.boru([(.55, -.95, .85), (.55, -.95, 1.45)], .022, DEM, 5); g.boru([(.2, -.95, 1.42), (.9, -.95, 1.42)], .018, DEM, 4); [(g.boru([(.55 + s * .35, -.95, 1.42), (.55 + s * .35, -.95, 1.12)], .006, DEM, 3), g.silindir(.55 + s * .35, -.95, 1.06, 1.12, .08, SAR, PARCA, 9, .15)) for s in (-1, 1)] if not g.uzak and not g.kati else None
    [sepet(g, -.85 + i * .42, -.95, .84, .18, .14, IP, [(h('#c9764a'), h('#d8b45c'), h('#8a5a3c'))[i]]) for i in range(3)]; [demet(g, -1.0 + i * .5, -.3, 2.4, [h('#d0b05a'), h('#b8954a')], .45, 8, .04, .05, 'ot') for i in range(5)]; kfener(g, 1.28, -1.6, 2.1, .18, FEN)


@parca('tz_gozleme', 'tezgah', [(0, .3, 0, 'pisir')], True)
def _(g):      # sac üstünde yassı ekmek
    cati_bez(g, 2.5, 2.6, 2.2, -.1, -1.55, SAR, sark=.13, dilim=5); g.boru([(-.45, -.85, 0), (-.45, -.85, .72)], .42, TOP_[0], 12, SIVA, PARCA, .38); g.kutu((-.45, -1.25, .25), (.3, .08, .24), ISI, h('#ff7a2c'), FENER); g.boru([(-.45, -.85, .72), (-.45, -.85, .8)], .46, DEM, 14, METAL, PARCA, .3, True); g.silindir(-.45, -.85, .8, .82, .27, h('#e2c07c'), PARCA, 12); buhar_yeri(g, -.45, -.85, .9)
    g.kutu((.6, -.95, .8), (1.1, .7, .08), PARCA, AHA, AHSAP); [g.kutu((.6 + sx * .48, -.95 + sy * .28, .38), (.07, .07, .78), PARCA, AHK_, AHSAP) for sx in (-1, 1) for sy in (-1, 1)]; [g.silindir(.4, -.95, .84 + i * .025, .862 + i * .025, .2 - .01 * (i % 2), (h('#e2c07c'), h('#cfa45c'))[i % 2], PARCA, 11) for i in range(6)]; g.boru([(.72, -.85, .88), (1.02, -1.05, .88)], .03, AH, 6); [top(g, V((.85 + .1 * i, -.75, .88)), .06, KREM, 6) for i in range(2)]; [g.boru([(x, -1.85, 0), (x, -1.85, .44)], .18, AH, 8, AHSAP, PARCA, None, True) for x in (-.6, .1, .8)]; kfener(g, -1.2, -1.66, 2.16, .2, h('#ff9d62')); kfener(g, 1.2, -1.66, 2.16, .2, h('#ff9d62'))


@parca('comlekci', 'duvar', [(-.15, 1.5, math.pi, 'onar')])
def _(g):      # çömlekçi çarkı, kuruma rafı
    g.boru([(-.15, -.85, 0), (-.15, -.85, .1)], .42, AHK_, 14, AHSAP, PARCA, None, True); g.boru([(-.15, -.85, .1), (-.15, -.85, .55)], .06, AH, 6); g.boru([(-.15, -.85, .55), (-.15, -.85, .62)], .26, AHA, 14, AHSAP, PARCA, None, True); kup(g, -.15, -.85, .62, .15, .34, TOP_[1])
    [g.kutu((1.05, -.25, z), (1.1, .34, .04), PARCA, AHA, AHSAP) for z in (.35, .85, 1.35)]; [g.kutu((1.05 + s * .55, -.25, .75), (.05, .34, 1.5), PARCA, AHK_, AHSAP) for s in (-1, 1)]; [kup(g, .68 + i * .26, -.25, .37 + j * .5, .1, .24, TOP_[(i + j) % 4]) for i in range(4) for j in range(3)] if not g.uzak else None; g.boru([(-1.0, -.45, 0), (-1.0, -.45, .35)], .28, TOP_[2], 9, DUZ, PARCA, .2, True)


@parca('yuk_cikrik', 'duvar', [(-1.0, 1.1, 2.6, 'onar')])
def _(g):      # duvara bağlı ayaklı çıkrık: üst kata sepet çeker
    [g.boru([(s * .5, -.9, 0), (s * .35, -.15, 2.9)], .055, AHK_, 6, AHSAP) for s in (-1, 1)]; g.boru([(-.6, -.55, 1.0), (.6, -.55, 1.0)], .045, AH, 6, AHSAP); g.boru([(-.3, -.55, 1.0), (.3, -.55, 1.0)], .11, IP, 10, BEZ); g.boru([(.62, -.55, 1.0), (.62, -.85, 1.0), (.75, -.85, 1.0)], .024, DEM, 5); g.kutu((0, -.35, 2.9), (.95, .9, .1), PARCA, AH, AHSAP); makara(g, 0, -.95, 2.78); g.boru([(0, -.62, 1.08), (0, -.82, 2.78)], .014, IP, 4); i0 = len(g.f); g.boru([(0, -1.1, 2.78), (0, -1.1, 1.95)], .014, IP, 4); [g.boru([(0, -1.1, 1.95), (.2 * math.cos(a), -1.1 + .2 * math.sin(a), 1.72)], .01, IP, 3) for a in (0.5, 2.1, 3.6, 5.2)]; sepet(g, 0, -1.1, 1.42, .25, .3, IP, [h('#c9764a'), YES]); sallan(g, i0, 2.78, .4)


@parca('kupler', 'duvar')
def _(g): kup(g, -.75, -.42, 0, .36, .95, TOP_[0]); kup(g, .02, -.4, 0, .3, .78, TOP_[3]); kup(g, -.35, -.98, 0, .24, .5, TOP_[2]); [g.boru([(.7 + i * .1, -.42, 0), (.65 + i * .09, -.06, 1.8 - i * .1)], .025, AHA, 5) for i in range(3)]; sepet(g, 1.25, -.45, 0, .28, .42, IP, [h('#d8b45c')])


@parca('bank', 'duvar', [(-.4, .5, 0, 'otur'), (.4, .5, 0, 'otur')])
def _(g): g.kutu((0, -.48, .4), (1.9, .46, .12), BETON, TAS); [g.kutu((s * .65, -.46, .17), (.32, .36, .34), BETON, TASK) for s in (-1, 1)]; kilim(g, [(-.6, -.27, .465), (.6, -.27, .465)], [(-.6, -.72, .465), (.6, -.72, .465)], [KIZ_, SAR, KREM], 0); saksi(g, 1.3, -.4, 0, .24, .34, TOP_[0], 1)


@parca('sancak', 'asma')
def _(g): sancak(g, 0, 0, 0, 1.25, 3.0, TUR, 3)


@parca('kilim_asma', 'asma')
def _(g): g.boru([(-1.25, -.2, 0), (1.25, -.2, 0)], .045, AHK_, 6, AHSAP); [g.boru([(s * 1.1, -.2, 0), (s * 1.1, .05, .03)], .03, AHK_, 4) for s in (-1, 1)]; [kilim(g, [(-1.12 + i * .78, -.21, -.02), (-.44 + i * .78, -.21, -.02)], [(-1.12 + i * .78, -.22, -1.3 + .2 * (i % 2)), (-.44 + i * .78, -.22, -1.3 + .2 * (i % 2))], [[KIZ_, KREM, SAR, KREM], [YES, SAR, KREM], [TUR, KIZ_, KREM]][i]) for i in range(3)]


@parca('misir', 'asma')
def _(g): g.boru([(-1.2, -.18, 0), (1.2, -.18, 0)], .045, AHK_, 6, AHSAP); [g.boru([(s * 1., -.18, 0), (s * 1., .05, .05)], .03, AHK_, 4) for s in (-1, 1)]; [demet(g, -1.02 + i * .34, -.2, 0, [[h('#e0b23e'), h('#cf9a34')], [h('#c9b48a'), KREM], [h('#c9642e'), h('#a84a28')]][i % 3], .7 + .1 * (i % 2), 11, .055, .06, 'top') for i in range(7)]


@parca('fener_direk', 'direk')
def _(g):      # taş yığını dibinde eğri direk, makaralı fener
    [g.boru([(.2 * math.cos(a), .2 * math.sin(a), 0), (.16 * math.cos(a), .16 * math.sin(a), .28)], .15, kat_renk(TAS, .85 + .06 * i), 6, DUZ, PARCA, .09, True) for i, a in enumerate((0, 1.3, 2.6, 3.9, 5.2))]; g.boru([(0, 0, 0), (0, .03, 1.6), (0, -.02, 3.0)], .07, AHK_, 7, AHSAP); g.boru([(0, .15, 2.85), (0, -.85, 3.0)], .045, AH, 6, AHSAP); g.boru([(0, 0, 2.3), (0, -.5, 2.93)], .03, AHK_, 5); kfener(g, 0, -.78, 2.96, .21, FEN, 'uzun', 3, .18, 12, AHK_, True)


@parca('kaldirim', 'yol:kaldirim')
def _(g):
    x = -1.5
    while x < 1.45: w = min(g.r.uniform(.3, .7), 1.5 - x); b = g.r.uniform(.1, .22); g.boru([(x + .02, g.r.uniform(-.04, .04), b * .25), (x + w - .02, g.r.uniform(-.04, .04), b * .25)], .15 + b * .3, kat_renk(TAS, g.r.uniform(.78, 1.05)), 6, DUZ, PARCA, .13 + b * .3, True); x += w


@parca('halat_cit', 'yol:cit')
def _(g): [g.boru([(x, 0, -.2), (x + .03, 0, .95)], .06, AHK_, 6, AHSAP) for x in (-1.2, 0, 1.2)]; [g.boru([(-1.2 + 1.2 * i + 1.2 * t / 5, 0, z - .1 * math.sin(math.pi * t / 5)) for t in range(6)], .028, IP, 4, BEZ) for i in range(2) for z in (.45, .82)]; [g.boru([(x, 0, z), (x, 0, z + .08)], .075, IP, 6, BEZ) for x in (-1.2, 0, 1.2) for z in (.42, .8)]


@parca('elek', 'avlu', [(-.4, 1.05, math.pi, 'onar'), (1.4, .9, 2.4, 'supur')])
def _(g):      # tahıl eleği, yığın, sergi
    [g.boru([(a, b, 0), (0, 0, 1.75)], .045, AHK_, 5, AHSAP) for a, b in ((-.75, -.5), (.75, -.5), (0, .75))]; i0 = len(g.f); [g.boru([(0, 0, 1.7), (.32 * math.cos(a), .32 * math.sin(a), 1.02)], .012, IP, 3) for a in (.5, 2.6, 4.7)]; g.boru([(0, 0, .95), (0, 0, 1.06)], .42, AHA, 14, AHSAP); g.silindir(0, 0, .97, .99, .4, h('#d8b45c'), PARCA, 13); sallan(g, i0, 1.7, .5); g.boru([(0, 0, 0), (0, 0, .42)], .5, h('#d8b45c'), 11, MOLOZ, PARCA, .05); kilim(g, [(.75, -.9, .02), (2.0, -.9, .02)], [(.75, .4, .02), (2.0, .4, .02)], [IP, KREM], 0); cuval(g, -1.35, -.35, 0, .27, .55, h('#a48c62'), h('#d8b45c'))


@parca('tezgah_dokuma', 'avlu', [(0, 1.15, math.pi, 'onar')])
def _(g):      # dik dokuma tezgâhı, yün yumakları
    [g.boru([(s * .95, 0, 0), (s * .95, 0, 2.0)], .06, AHK_, 6, AHSAP) for s in (-1, 1)]; [g.boru([(-1.05, 0, z), (1.05, 0, z)], .055, AH, 7, AHSAP) for z in (.35, 1.9)]; kilim(g, [(-.75, -.02, 1.15), (.75, -.02, 1.15)], [(-.75, -.02, .4), (.75, -.02, .4)], [KIZ_, SAR, KREM, YES, TUR], 0)
    if not g.uzak and not g.kati: [g.boru([(-.75 + i * .1, 0, 1.15), (-.75 + i * .1, 0, 1.88)], .008, KREM, 3) for i in range(16)]
    sepet(g, 1.35, -.4, 0, .28, .3, IP, [KIZ_, SAR, YES, KREM]); [top(g, V((-1.35, -.3 + i * .3, .12)), .13, (TUR, KREM)[i], 8) for i in range(2)]


@parca('ip', 'ip:ip')
def _(g):
    n = 12; f = lambda t: V((t, 0, -4 * t * (1 - t))); [g.boru([f(i / n), f((i + 1) / n)], .028, IP, 3 if g.uzak else 5, BEZ) for i in range(n)]


@parca('yol_ucurtma', 'ip:afis')
def _(g):      # ipten sarkan bez kareler, ortada fener
    if not g.kati: [kilim(g, [(x - .24, 0, z), (x + .24, 0, z)], [(x - .24, 0, z - .62), (x + .24, 0, z - .62)], r) for x, z, r in ((-1.9, .06, [KIZ_, SAR]), (-1.05, .02, [YES, KREM]), (1.05, .02, [TUR, KREM]), (1.9, .06, [SAR, KIZ_]))]
    kfener(g, 0, 0, 0, .2, FEN, 'uzun', 3, .2, iki=True)


if __name__ == '__main__': (onizle(sys.argv[-1]) if 'onizle' in sys.argv else cikar(.2))
