"""Konohagakure sokakları (köy zaten yeşil ve sıcak; bu takım dükkân önü canlılığı): ramen arabası, dango, çiçekçi, parşömen, kırmızı fener dizisi, ahşap tabure, dilek levhası."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sokak_kit import *
AH, AHA, AHK_ = h('#97693f'), h('#bd925f'), h('#5b4230'); KIZ_, TUR, KREM, YES_, LAC, SAR = h('#b63f30'), h('#d9792f'), h('#efe6cd'), h('#5c8f49'), h('#36557c'), h('#dcae48'); KIRM = h('#c2583a'); FEN, FENK = h('#ffd28c'), h('#ff7a4a'); TAS = h('#b3ab98'); CIC = [h('#e07a8c'), h('#f0d060'), h('#f3efe2'), h('#a77cc4'), h('#e0704a')]


def cicek_kova(g, x, y, z, i, r=.16, b=.3):
    g.boru([(x, y, z), (x, y, z + b)], r * .8, (h('#8fa3a8'), AHA, KIRM)[i % 3], 9, METAL if i % 3 == 0 else AHSAP, PARCA, r)
    if g.uzak or g.kati: return
    for k in range(5): a = k * 1.26 + i; e = r * (.35 + .65 * (k % 3) / 2); p = V((x + e * math.cos(a), y + e * math.sin(a), z + b + .2 + .08 * (k % 2))); g.boru([(x, y, z + b * .8), p], .009, YES_, 3); top(g, p, .055, CIC[(i + k % 2) % 5], 4)


@parca('tz_ramen', 'tezgah', [(-.1, .3, 0, 'pisir')], True)
def _(g):      # kırmızı bezli ramen arabası, tabureler
    cati_dam(g, 2.8, -.05, -1.7, 2.8, 2.3, KIRM, 5, AHK_); g.kutu((0, -.85, .45), (2.4, .8, .8), PARCA, AH, AHSAP); [g.boru([(s * 1.22, -.85, .32), (s * 1.3, -.85, .32)], .33, AHK_, 13, AHSAP, PARCA, None, True) for s in (-1, 1)]; [kazan(g, x, -.72, .85, .26, h('#53565a'), c) for x, c in ((-.6, h('#e0b878')), (.1, h('#d8d0b0')))]; g.kutu((.8, -.72, .92), (.6, .45, .1), PARCA, AHA, AHSAP); g.kutu((0, -1.45, .98), (2.7, .42, .07), PARCA, AHA, AHSAP); [g.boru([(s * 1.2, -1.45, .1), (s * 1.2, -1.45, .95)], .045, AHK_, 5, AHSAP) for s in (-1, 1)]
    [(g.silindir(-.8 + i * .55, -1.45, 1.02, 1.12, .1, (KIZ_, KREM, LAC, KREM)[i], PARCA, 10, .15), g.silindir(-.8 + i * .55, -1.45, 1.1, 1.115, .13, h('#e0b060'), PARCA, 9)) for i in range(4)]; [bez(g, [(-1.3 + i * .53, -1.76, 2.26), (-.8 + i * .53, -1.76, 2.26)], [(-1.3 + i * .53, -1.78, 1.78), (-.8 + i * .53, -1.78, 1.78)], KIZ_, n=2, m=3, sark=0, alfa=(0, .75)) for i in range(5)]
    for x in (-.9, -.3, .3, .9): g.boru([(x, -2.1, .46), (x, -2.1, .54)], .18, KIZ_, 10, DUZ, PARCA, None, True); [g.boru([(x + .14 * math.cos(a), -2.1 + .14 * math.sin(a), 0), (x + .09 * math.cos(a), -2.1 + .09 * math.sin(a), .46)], .02, AHK_, 4) for a in (.5, 2.6, 4.7)]
    [kfener(g, x, -1.86, 2.26, .19, FENK) for x in (-1.45, 1.45)]


@parca('tz_cicek', 'tezgah', [(.1, .4, 0, 'sat')], True)
def _(g):      # çiçekçi: basamaklı raf
    cati_bez(g, 2.7, 2.7, 2.25, -.1, -1.7, YES_, sark=.14, dilim=8); [g.kutu((0, -.7 - j * .42, .62 - j * .28), (2.5, .4, .05), PARCA, AHA, AHSAP) for j in range(3)]; [g.kutu((s * 1.15, -1.1, .3), (.06, 1.2, .1), PARCA, AHK_, AHSAP) for s in (-1, 1)]; [g.kutu((s * 1.15, -.7, .3), (.07, .3, .6), PARCA, AHK_, AHSAP) for s in (-1, 1)]; [cicek_kova(g, -1.0 + i * .5 + .12 * (j % 2), -.7 - j * .42, .65 - j * .28, i + j * 2) for i in range(5) for j in range(3)]; [cicek_kova(g, s * 1.65, -1.0 - .2 * (s > 0), 0, 3 + s, .2, .36) for s in (-1, 1)]; kfener(g, 1.28, -1.8, 2.16, .18, FEN)


@parca('tz_parsomen', 'tezgah', [(0, .42, 0, 'sat')], True)
def _(g):      # parşömen, fırça, shuriken
    cati_bez(g, 2.6, 2.65, 2.2, -.1, -1.65, LAC, sark=.13, dilim=6); tezgah(g, 2.3, .72, .8, -1.12, AH, KREM); [[g.boru([(-.98 + i * .24, -1.35, .87 + j * .11), (-.98 + i * .24, -.92, .87 + j * .11)], .055, KREM, 8, BEZ, PARCA, None, True) or g.boru([(-.98 + i * .24, -1.38, .87 + j * .11), (-.98 + i * .24, -1.35, .87 + j * .11)], .065, (KIZ_, YES_, LAC)[(i + j) % 3], 8) for i in range(5 - j)] for j in range(2)]
    if not g.uzak and not g.kati: [[g.yuz([(x, -1.1, .89), (x + .12 * math.cos(a - .5), -1.1 + .12 * math.sin(a - .5) * .4, .89 + 0), (x + .16 * math.cos(a), -1.1 + .16 * math.sin(a), .89)], PARCA, g.at(METAL)[:3], h('#9aa2a8'), (0, 0, 1)) for a in (0, 1.57, 3.14, 4.71)] for x in (.45, .75, 1.0)]
    [bez(g, [(x - .2, -.14, 2.2), (x + .2, -.14, 2.2)], [(x - .2, -.14, 1.2), (x + .2, -.14, 1.2)], KREM, MUHUR, 3, 0, (.1, .5), False, (.5, 0, 1, .5), 2) for x in (-.8, 0, .8)]; kfener(g, -1.24, -1.74, 2.12, .18, FEN); kfener(g, 1.24, -1.74, 2.12, .18, FEN)


@parca('tz_dango', 'tezgah', [(.1, .35, 0, 'pisir')], True)
def _(g):      # dango ve çay
    cati_bez(g, 2.5, 2.6, 2.2, -.1, -1.55, KIZ_, sark=.12, dilim=5); tezgah(g, 2.2, .65, .85, -1.1, AHA, KREM); g.kutu((-.5, -1.12, .93), (.95, .45, .08), PARCA, h('#4a4d50'), METAL); g.kutu((-.5, -1.12, .975), (.85, .36, .02), ISI, h('#ff7a34'), MOLOZ); buhar_yeri(g, -.5, -1.12, 1.05)
    if not g.uzak and not g.kati: [(g.boru([(-.9 + i * .16, -1.42, 1.02), (-.9 + i * .16, -.92, 1.02)], .008, AHA, 3), [top(g, V((-.9 + i * .16, -1.3 + j * .11, 1.03)), .05, (h('#e8a3a0'), KREM, h('#93b25e'))[j], 6) for j in range(3)]) for i in range(6)]
    g.boru([(.6, -1.1, .9), (.6, -1.1, 1.02), (.6, -1.1, 1.14)], .13, LAC, 9, DUZ, PARCA, .06, True); [g.silindir(.85 + i * .13, -1.15, .9, .98, .045, KREM, PARCA, 7, .055) for i in range(3)]; g.kutu((0, -2.0, .42), (2.1, .36, .06), PARCA, KIZ_, BEZ); [g.kutu((s * .85, -2.0, .2), (.08, .3, .4), PARCA, AHK_, AHSAP) for s in (-1, 1)]; [kfener(g, x, -1.66, 2.14, .19, FENK) for x in (-1.18, 1.18)]


@parca('cicekler', 'duvar')
def _(g): [cicek_kova(g, -.9 + i * .42, -.38 - .12 * (i % 2), 0, i, .17, .32) for i in range(4)]; saksi(g, .95, -.42, 0, .28, .4, KIRM, 0)


@parca('fici_sandik', 'duvar')
def _(g): [g.boru([(x, y, 0), (x, y, .4), (x, y, .8)], .3, AH, 12, AHSAP, PARCA, .29, True) for x, y in ((-.8, -.42),)]; [g.boru([(-.8, -.42, z), (-.8, -.42, z + .05)], .315, h('#6a6e70'), 12, METAL) for z in (.12, .62)]; g.kutu((-.05, -.42, .28), (.75, .6, .56), PARCA, AHA, AHSAP); g.kutu((.0, -.42, .74), (.6, .5, .36), PARCA, AH, AHSAP); sepet(g, .8, -.45, 0, .28, .36, h('#b8955a'), [TUR, YES_]); [g.boru([(1.25 + i * .1, -.35, 0), (1.2 + i * .09, -.06, 1.6)], .02, AHA, 4) for i in range(2)]


@parca('bank', 'duvar', [(-.4, .5, 0, 'otur'), (.4, .5, 0, 'otur')])
def _(g): g.kutu((0, -.48, .43), (1.9, .44, .06), PARCA, AHA, AHSAP); g.kutu((0, -.48, .47), (1.5, .4, .03), PARCA, KIZ_, BEZ); [g.kutu((s * .72, -.46, .2), (.1, .38, .4), PARCA, AHK_, AHSAP) for s in (-1, 1)]; saksi(g, 1.3, -.4, 0, .22, .32, KIRM, 1)


@parca('levha', 'duvar', [(-.3, 1.2, math.pi, 'onar')])
def _(g):      # dilek levhası / ilan: asılı küçük tahta plakalar
    [g.boru([(s * .95, -.35, 0), (s * .95, -.35, 1.9)], .05, AHK_, 6, AHSAP) for s in (-1, 1)]; [g.boru([(-1.05, -.35, z), (1.05, -.35, z)], .03, AH, 5, AHSAP) for z in (.75, 1.2, 1.65)]; [g.yuz([(-1.2, -.35 + s * .3, 1.92), (1.2, -.35 + s * .3, 1.92), (1.2, -.35, 2.15), (-1.2, -.35, 2.15)], PARCA, g.at(AHSAP), KIRM, (0, s, 1)) for s in (-1, 1)]
    if not g.uzak and not g.kati: [(g.kutu((-.8 + i * .27, -.41, 1.02 + j * .45), (.2, .03, .2), PARCA, (AHA, KREM)[(i + j) % 2], AHSAP), g.kutu((-.8 + i * .27, -.44, 1.02 + j * .45), (.03, .01, .12), PARCA, h('#3a2c24'), DUZ)) for i in range(7) for j in range(2)]


@parca('sancak', 'asma')
def _(g): sancak(g, 0, 0, 0, 1.2, 2.8, YES_, 3)


@parca('fener_sira', 'asma')
def _(g): g.boru([(-1.3, -.3, 0), (1.3, -.3, 0)], .035, AHK_, 5, AHSAP); [g.boru([(s * 1.15, -.3, 0), (s * 1.15, .05, .06)], .028, AHK_, 4) for s in (-1, 1)]; [kfener(g, -1.0 + i * .5, -.3, 0, .15, FENK, 'yuvar', 3) for i in range(5)]


@parca('noren', 'asma')
def _(g):
    g.boru([(-1.2, -.18, 0), (1.2, -.18, 0)], .04, AHK_, 6, AHSAP); [g.boru([(s * 1.05, -.18, 0), (s * 1.05, .05, 0)], .03, AHK_, 4) for s in (-1, 1)]
    for i in range(4): x = -.9 + i * .6; bez(g, [(x - .28, -.19, -.02), (x + .28, -.19, -.02)], [(x - .28, -.2, -.95), (x + .28, -.2, -.95)], (KIZ_, KREM)[i % 2], n=2, m=4, sark=0, alfa=(0, .8))


@parca('fener_direk', 'direk')
def _(g): g.boru([(0, 0, 0), (0, 0, 2.95)], .07, AHK_, 7, AHSAP); g.boru([(0, .1, 2.75), (0, -.8, 2.9)], .04, AH, 6, AHSAP); kfener(g, 0, -.68, 2.85, .21, FENK, 'uzun', 3, .14, 12, AHK_, True); [cicek_kova(g, .3 * s, 0, 0, s + 2, .13, .22) for s in (-1, 1)]


@parca('yalak_bahce', 'avlu', [(.9, .9, 3.5, 'supur')])
def _(g):      # küçük bahçe köşesi: taş yalak, bambu, çiçek
    g.boru([(0, 0, 0), (0, 0, .5)], .5, TAS, 10, DUZ, PARCA, .56); g.silindir(0, 0, .44, .48, .46, h('#8fc3c4'), PARCA, 12); g.boru([(.0, .75, 1.0), (0, .1, .75)], .05, h('#9fb05a'), 7); g.boru([(0, .75, 0), (0, .75, 1.1)], .06, h('#8a9a4a'), 7); [cicek_kova(g, 1.0 * math.cos(a), .8 * math.sin(a), 0, i, .16, .26) for i, a in enumerate((3.6, 4.4, 5.3, .3, 2.7))]


@parca('masa', 'avlu', [(-.85, .5, 1.2, 'otur'), (.85, -.5, -1.9, 'otur')])
def _(g):      # sokak masası
    g.boru([(0, 0, 0), (0, 0, .62)], .08, AHK_, 7, AHSAP); g.boru([(0, 0, .62), (0, 0, .69)], .55, AHA, 14, AHSAP, PARCA, None, True); [g.kutu((s * .95, -s * .25, .42), (.5, .5, .07), PARCA, AH, AHSAP) for s in (-1, 1)]; [g.kutu((s * .95 + a * .19, -s * .25 + b * .19, .2), (.05, .05, .4), PARCA, AHK_, AHSAP) for s in (-1, 1) for a in (-1, 1) for b in (-1, 1)]; g.boru([(0, 0, .69), (0, 0, .8), (0, 0, .9)], .1, LAC, 8, DUZ, PARCA, .05, True); [g.silindir(s * .25, .1, .69, .76, .04, KREM, PARCA, 7, .05) for s in (-1, 1)]


@parca('ip', 'ip:ip')
def _(g):
    n = 12; f = lambda t: V((t, 0, -4 * t * (1 - t))); [g.boru([f(i / n), f((i + 1) / n)], .02, AHK_, 3 if g.uzak else 4) for i in range(n)]


@parca('yol_fener', 'ip:afis')
def _(g): [kfener(g, x, 0, .012 * abs(x) ** 2 * 2, .18, (FENK, FEN)[i % 2], 'yuvar', 3, iki=True) for i, x in enumerate((-2.4, -1.6, -.8, 0, .8, 1.6, 2.4))]


def yaprak_isareti():      # köyün işareti: içe dönen sarmal + yaprağın ucu + sap (birim: 1 = işaretin boyu), kalın çizgi yolları
    N = 30; sar = [((.05 + .225 * t) * math.cos(a), (.05 + .225 * t) * math.sin(a)) for t in [i / N for i in range(N + 1)] for a in [math.radians(170 - 620 * t)]]
    return [sar, [(-.02, .275), (.14, .285), (.44, .43), (.35, .2), (.268, -.05)], [(-.262, -.08), (-.45, -.31), (-.03, -.275)]]


ISARET = yaprak_isareti()


def bayrak(g, x, z, en, boy, c, ci):
    """ipten sallanan dikdörtgen bez + iki yüzünde köy işareti (kendi rengiyle)"""
    if g.kati: return
    bez(g, [(x - en / 2, 0, z), (x + en / 2, 0, z)], [(x - en / 2, 0, z - boy), (x + en / 2, 0, z - boy)], c, n=3, m=4, sark=0, alfa=(0, .8))
    if g.uzak: return
    k = en * .78; orta = z - boy * .5; U = g.at(DUZ, .4, .4, .6, .6); al = lambda zz: 1 - .8 * max(0., min(1., (z - zz) / boy))
    for y in (-.018, .018):
        for yol in ISARET:
            Q = [V((x + u * k * (1 if y < 0 else -1), y, orta + v * k)) for u, v in yol]; w = k * .042
            for a, b in zip(Q, Q[1:]):
                d = (b - a).normalized(); n = V((-d.z, 0, d.x)) * w; e = d * w * .5; P4 = [a - n - e, b - n + e, b + n + e, a + n - e]; g.yuz(P4, BEZM, U, [(*kat_renk(ci, 1.), al(p.z)) for p in P4], V((0, y, 0)))


@parca('yol_bayrak', 'ip:afis')
def _(g): [bayrak(g, x, .024 * x * x - .03, 1.25, 1.4, (SAR, KIZ_)[i % 2], (KIZ_, KREM)[i % 2]) for i, x in enumerate((-4.6, -2.76, -.92, .92, 2.76, 4.6))]


@parca('yol_fener_uzun', 'ip:afis')
def _(g): [kfener(g, x, 0, .024 * x * x, .17, h('#e8452e'), 'uzun', 3, iki=True) for x in (-4.2, -2.8, -1.4, 0, 1.4, 2.8, 4.2)]


@parca('kaldirim', 'yol:kaldirim')
def _(g):      # taş kaldırım (3 m): yola bakan bordür + iki sıra döşeme taşı; kum araları görünür
    x = -1.5; y0 = -.02
    while x < 1.45: w = min(g.r.uniform(.7, 1.0), 1.5 - x); w = w if 1.5 - x - w > .3 else 1.5 - x; g.kutu((x + w / 2, y0, -.06), (w - .02, .2, .36), BETON, kat_renk(TAS, g.r.uniform(.82, .95))); x += w
    for s_, (ya, en) in enumerate(((.42, .66), (1.1, .66))):
        x = -1.5
        while x < 1.45: w = min(g.r.uniform(.75, 1.25), 1.5 - x); w = w if 1.5 - x - w > .35 else 1.5 - x; g.kutu((x + w / 2, ya, -.1 + g.r.uniform(-.006, .006)), (w - .03, en - .03, .36), BETON, kat_renk(TAS, g.r.uniform(.9, 1.06))); x += w


if __name__ == '__main__': (onizle(sys.argv[-1]) if 'onizle' in sys.argv else cikar(.15))
