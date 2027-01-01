"""Otogakure sokakları: ses köyü: davul, flüt, biva, çan kuleleri, ilaç şişeleri, mor kâğıt, zincir."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sokak_kit import *
AH, AHA, AHK_ = h('#6b5548'), h('#957a62'), h('#3f332e'); MOR_, MORK, KEM, SIY = h('#5f4a78'), h('#40334f'), h('#d8cfb8'), h('#2f2d33'); TAS, TASK = h('#7f7d86'), h('#5a5862'); PIR, PIRK = h('#b08a4a'), h('#7d6234'); FEN, FENM = h('#ffc880'), h('#c79aff'); KIZ_ = h('#8a3a42')


def davul(g, o, r, b, c=KIZ_, eks='x'):
    o = V(o); d = {'x': V((1, 0, 0)), 'y': V((0, 1, 0)), 'z': V((0, 0, 1))}[eks]; g.boru([o - d * b / 2, o, o + d * b / 2], r * .88, c, 14, AHSAP); g.boru([o - d * b * .18, o + d * b * .18], r, c, 14, AHSAP)
    for s in (-1, 1): g.boru([o + d * s * b / 2, o + d * s * (b / 2 + .015)], r * .9, KEM, 14, DUZ, PARCA, None, True); g.boru([o + d * s * b * .42, o + d * s * b * .5], r * .93, SIY, 14, METAL)


def biva(g, x, y, z, s=1., c=AHA):      # telli çalgı: armut gövde, sap
    if g.kati or g.uzak: return
    g.boru([(x, y, z), (x, y, z + .18 * s), (x, y, z + .42 * s)], .13 * s, c, 10, AHSAP, PARCA, .03); g.boru([(x, y, z + .4 * s), (x, y, z + .82 * s)], .022 * s, AHK_, 5); g.boru([(x, y - .13 * s, z + .1 * s), (x, y - .02 * s, z + .8 * s)], .005, KEM, 3); g.kutu((x, y - .1 * s, z + .18 * s), (.08 * s, .03, .12 * s), PARCA, AHK_, DUZ)


@parca('tz_calgi', 'tezgah', [(.1, .45, 0, 'sat')], True)
def _(g):
    cati_bez(g, 2.8, 2.7, 2.2, -.1, -1.75, MOR_, sark=.16, dilim=6); tezgah(g, 2.4, .7, .76, -1.15, AH, MORK); g.kutu((0, -.12, 1.55), (2.4, .05, 1.2), PARCA, AH, AHSAP); [biva(g, -.95 + i * .42, -.2, 1.15, 1.05, (AHA, KIZ_, AH)[i % 3]) for i in range(5)]
    [g.boru([(-1.0 + i * .13, -1.35, .82), (-.94 + i * .13, -.95, .82)], .02, (h('#a9a35c'), AHK_)[i % 2], 6) for i in range(7)]; [davul(g, (.25 + i * .32, -1.15, .92), .13, .16, (KIZ_, SIY, MOR_)[i], 'z') for i in range(3)]; davul(g, (1.75, -.85, .42), .4, .62, KIZ_, 'y'); g.kutu((1.75, -.85, .05), (.5, .5, .1), PARCA, AHK_, AHSAP); kfener(g, -1.32, -1.86, 2.15, .19, FENM); kfener(g, 1.0, -1.86, 2.15, .15, FEN, 'yuvar')


@parca('tz_ilac', 'tezgah', [(-.1, .42, 0, 'sat')], True)
def _(g):      # iksirci: renkli şişeler, kurutulmuş kökler
    cati_dam(g, 2.6, -.05, -1.65, 2.75, 2.25, MORK, 5, AHK_); tezgah(g, 2.3, .65, .86, -1.1, AHK_, MOR_); C_ = [h('#7ab87a'), h('#a878c8'), h('#c86a5a'), h('#7aa8c8'), h('#d8c06a')]
    [g.kutu((0, -.2, z), (2.3, .28, .04), PARCA, AH, AHSAP) for z in (1.35, 1.75)]
    if not g.uzak and not g.kati: [(g.boru([(x, y, z), (x, y, z + b * .6), (x, y, z + b * .75)], .06, C_[i % 5], 8, DUZ, PARCA, .02), g.boru([(x, y, z + b * .74), (x, y, z + b)], .022, KEM, 6, DUZ, PARCA, None, True)) for i, (x, y, z, b) in enumerate([(-1. + j * .22, -.2, 1.37, .2 + .06 * (j % 3)) for j in range(10)] + [(-1. + j * .25, -.2, 1.77, .24 + .05 * (j % 2)) for j in range(9)] + [(-.9 + j * .3, -1.15 - .1 * (j % 2), .89, .22) for j in range(5)])]
    kazan(g, .85, -1.1, .89, .2, SIY, h('#7ab87a')); [demet(g, -.9 + i * .36, -1.5, 2.2, [[AHA, AH], [h('#7d8a5a')]][i % 2], .3, 6, .035, .05, 'ot') for i in range(6)]; kfener(g, 1.25, -1.6, 2.16, .18, FENM); kfener(g, -1.25, -1.6, 2.16, .18, FENM)


@parca('tz_sis', 'tezgah', [(0, .3, 0, 'pisir')], True)
def _(g):      # ızgarada şiş
    cati_bez(g, 2.5, 2.5, 2.2, -.1, -1.55, KIZ_, sark=.12, dilim=5); g.kutu((0, -1.05, .4), (2.1, .55, .8), PARCA, SIY, METAL); g.kutu((0, -1.05, .82), (1.9, .4, .04), ISI, h('#ff6f2a'), MOLOZ)
    if not g.uzak and not g.kati: [(g.boru([(-.85 + i * .19, -1.4, .9), (-.85 + i * .19, -.85, .9)], .008, AHA, 3), [g.kutu((-.85 + i * .19, -1.18 + j * .1, .9), (.07, .075, .06), PARCA, (h('#8a4a30'), h('#b8863e'))[j % 2], DUZ) for j in range(4)]) for i in range(10)]
    buhar_yeri(g, -.4, -1.05, .95); buhar_yeri(g, .5, -1.05, .95); g.kutu((0, -1.45, .98), (2.3, .3, .05), PARCA, AH, AHSAP); [g.boru([(x, -2.0, 0), (x, -2.0, .46)], .17, AHK_, 8, AHSAP, PARCA, None, True) for x in (-.7, 0, .7)]; kfener(g, -1.2, -1.66, 2.16, .2, h('#ff9d62')); kfener(g, 1.2, -1.66, 2.16, .2, h('#ff9d62'))


@parca('buyuk_davul', 'duvar', [(1.35, .75, -.6, 'cekic')])
def _(g):      # ayaklı büyük davul
    davul(g, (0, -.62, 1.05), .62, .8, KIZ_, 'y'); [g.boru([(s * .75, y, 0), (-s * .35, y, .95)], .06, AHK_, 6, AHSAP) for s in (-1, 1) for y in (-.35, -.9)]; [g.boru([(-.85, y, .12), (.85, y, .12)], .05, AH, 5, AHSAP) for y in (-.35, -.9)]; [g.boru([(1.1 + i * .1, -.25, 0), (1.06 + i * .1, -.06, .8)], .025, AHA, 5) for i in range(2)]


@parca('kafes', 'duvar')
def _(g):      # demir bağlı sandıklar, zincir
    for x, y, z, w in ((-.75, -.48, 0, .85), (.15, -.45, 0, .8), (-.35, -.46, .72, .7)): g.kutu((x, y, z + .35), (w, .7, .7), PARCA, AH, AHSAP); [g.kutu((x + s * w * .32, y, z + .35), (.07, .73, .73), PARCA, SIY, METAL) for s in (-1, 1)]
    if not g.uzak: [g.boru([(1. + .16 * math.cos(q * .7) * (1 - q * .04), -.5 + .16 * math.sin(q * .7) * (1 - q * .04), .04 + q * .01), (1. + .16 * math.cos((q + 1) * .7) * (1 - q * .04), -.5 + .16 * math.sin((q + 1) * .7) * (1 - q * .04), .05 + q * .01)], .035, h('#6a6d75'), 5, METAL) for q in range(18)]


@parca('kavanoz', 'duvar', [(1.35, 1.0, .8, 'supur')])
def _(g): [kup(g, x, y, 0, r, b, c) for x, y, r, b, c in ((-.8, -.42, .34, .9, h('#5f5568')), (-.05, -.4, .3, .75, h('#7a6a5a')), (-.42, -.98, .24, .55, h('#6a4f58')))]; [g.boru([(x, y, b), (x, y, b + .05)], r, KEM, 10, BEZ, PARCA, None, True) for x, y, r, b in ((-.8, -.42, .25, .9), (-.05, -.4, .22, .75))]; g.kutu((.85, -.3, .55), (.75, .3, 1.1), PARCA, AHK_, AHSAP); [g.kutu((.85, -.46, .25 + j * .3), (.62, .04, .2), PARCA, AH, AHSAP) for j in range(3)]


@parca('bank', 'duvar', [(-.4, .5, 0, 'otur'), (.4, .5, 0, 'otur')])
def _(g): g.kutu((0, -.48, .44), (1.9, .44, .1), BETON, TAS); [g.kutu((s * .7, -.46, .2), (.22, .34, .4), BETON, TASK) for s in (-1, 1)]; biva(g, 1.25, -.2, .02, 1.1, KIZ_)


@parca('sancak', 'asma')
def _(g): sancak(g, 0, 0, 0, 1.2, 3.2, MORK, 3)


@parca('can_dizi', 'asma')
def _(g):      # iki kademeli çan sırası
    [g.boru([(s * 1.1, -.2, 0), (s * 1.1, .05, .02)], .03, SIY, 4) for s in (-1, 1)]; g.boru([(-1.25, -.2, 0), (1.25, -.2, 0)], .05, AHK_, 6, AHSAP); [demet(g, -1.0 + i * .33, -.2, 0, [PIR, PIRK], .2 + .22 * (i % 3), 2 + i % 3, .085, .06, 'can') for i in range(7)]


@parca('boru_calgi', 'asma')
def _(g):      # rüzgârda öten boru dizisi
    g.kutu((0, -.25, .0), (1.8, .16, .09), PARCA, AHK_, AHSAP); [g.boru([(s * .75, -.25, 0), (s * .75, .05, .1)], .03, SIY, 4) for s in (-1, 1)]; i0 = len(g.f); [g.boru([(-.75 + i * .19, -.25, -.12), (-.75 + i * .19, -.25, -.55 - .1 * i)], .05, kat_renk(PIR, .8 + .05 * (i % 4)), 7, METAL) for i in range(9)]; sallan(g, i0, 0, .7)


@parca('fener_direk', 'direk')
def _(g):      # demir kıvrımlı direk, mor fener + küçük çan
    g.boru([(0, 0, 0), (0, 0, .3)], .19, TASK, 8, DUZ, PARCA, .13); g.boru([(0, 0, .25), (0, 0, 3.1), (0, -.15, 3.45), (0, -.45, 3.55), (0, -.75, 3.4)], .055, SIY, 7); [g.boru([(0, 0, z), (0, 0, z + .07)], .085, SIY, 7) for z in (.8, 2.2, 3.0)]; kfener(g, 0, -.74, 3.42, .21, FENM, 'uzun', 3, .16, 12, SIY, True); demet(g, 0, .02, 2.95, [PIR], .01, 1, .07, .1, 'can') if 0 else None


@parca('kaldirim', 'yol:kaldirim')
def _(g):
    x = -1.5
    while x < 1.45: w = min(g.r.uniform(.6, 1.05), 1.5 - x); b = g.r.uniform(.14, .2); g.kutu((x + w / 2, 0, b / 2 - .16), (w - .03, .32, b + .32), BETON, kat_renk(TAS, g.r.uniform(.72, .95))); x += w


@parca('zincir_cit', 'yol:cit')
def _(g): [(g.kutu((x, 0, .35), (.18, .18, 1.0), BETON, TASK), g.boru([(x, 0, .85), (x, 0, .98)], .13, TAS, 4, DUZ, PARCA, .02)) for x in (-1.2, 0, 1.2)]; [g.boru([(-1.2 + 1.2 * i + 1.2 * t / 6, 0, .68 - .2 * math.sin(math.pi * t / 6)) for t in range(7)], .03, SIY, 4, METAL) for i in range(2)]


@parca('can_kulesi', 'avlu')
def _(g):      # avluda çan sehpası
    [g.boru([(s * .95, y, 0), (s * .75, 0, 2.3)], .08, AHK_, 6, AHSAP) for s in (-1, 1) for y in (-.5, .5)]; g.kutu((0, 0, 2.3), (2.1, .18, .18), PARCA, AH, AHSAP); i0 = len(g.f); g.boru([(0, 0, 2.2), (0, 0, 1.95)], .04, SIY, 5); g.boru([(0, 0, .85), (0, 0, 1.0), (0, 0, 1.6)], .46, PIR, 14, METAL, PARCA, .36); g.boru([(0, 0, 1.6), (0, 0, 1.85), (0, 0, 1.95)], .36, PIR, 14, METAL, PARCA, .08); [g.boru([(0, 0, z), (0, 0, z + .05)], r, PIRK, 14, METAL) for z, r in ((.86, .48), (1.5, .39))]; sallan(g, i0, 2.2, .25)
    for s in (-1, 1): g.yuz([(-1.25, s * .7, 2.35), (1.25, s * .7, 2.35), (1.25, 0, 2.8), (-1.25, 0, 2.8)], PARCA, g.at(AHSAP), MORK, (0, s, 1)); g.yuz([(-1.25, s * .7, 2.32), (1.25, s * .7, 2.32), (1.25, 0, 2.77), (-1.25, 0, 2.77)], PARCA, g.at(AHSAP), AHK_, (0, -s, -1))


@parca('davulcu', 'avlu', [(-.2, 1.05, math.pi, 'cekic')])
def _(g):      # davul yapımı: gerilen deri, kasnaklar
    g.kutu((0, 0, .55), (1.9, .8, .08), PARCA, AHA, AHSAP); [g.kutu((sx * .8, sy * .3, .27), (.1, .1, .54), PARCA, AHK_, AHSAP) for sx in (-1, 1) for sy in (-1, 1)]; davul(g, (-.35, 0, .8), .32, .4, AHA, 'z'); [g.boru([(.35 + .22 * math.cos(q * .628), .22 * math.sin(q * .628), .63 + j * .06) for q in range(11)], .03, AH, 4) for j in range(3)]; davul(g, (1.45, -.2, .35), .33, .55, KIZ_, 'z'); g.boru([(-1.5, .4, 0), (-1.5, .4, 1.6)], .05, AHK_, 5); g.boru([(-1.5, .36, 1.1), (-1.5, .34, 1.1)], .45, KEM, 14, DUZ, PARCA, None, True)


@parca('ip', 'ip:ip')
def _(g):
    n = 12; f = lambda t: V((t, 0, -4 * t * (1 - t))); [g.boru([f(i / n), f((i + 1) / n)], .025, SIY, 3 if g.uzak else 4) for i in range(n)]


@parca('yol_can', 'ip:afis')
def _(g): [demet(g, -1.7 + i * .48, 0, .012 * abs(i - 3.5) ** 2, [PIR, PIRK], .15 + .15 * (i % 2), 2 + i % 2, .1, .06, 'can') for i in range(8)]


if __name__ == '__main__': (onizle(sys.argv[-1]) if 'onizle' in sys.argv else cikar(.35))
