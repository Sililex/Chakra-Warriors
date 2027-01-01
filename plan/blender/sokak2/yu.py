"""Yugakure sokakları: kaplıca kasabası: ayak banyosu, tahta kova, yukata, kaynar yumurta, bambu oluk, kâğıt fener dizisi."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sokak_kit import *
CED, CEDA, CEDK = h('#a5764a'), h('#c39a68'), h('#6b4a31'); LAC, KIZ_, KREM = h('#3b5470'), h('#a8443a'), h('#efe6cf'); TAS, TASK = h('#9b968a'), h('#756f64'); BAM, BAMK = h('#a9a35c'), h('#7f7d45'); SU = h('#8fc3c4'); FEN = h('#ffd08a')
YUK = [h('#4f6f94'), h('#c46a5a'), h('#e8dcc0'), h('#6d8a63'), h('#8a6a94')]


def tahta_kova(g, x, y, z=0, r=.16, b=.2, su=False):
    g.boru([(x, y, z), (x, y, z + b)], r * .9, CEDA, 11, AHSAP, PARCA, r); [g.boru([(x, y, z + b * t), (x, y, z + b * t + .018)], r * 1.03, h('#c9a24e'), 11, METAL) for t in (.2, .7)] if not g.uzak else None; g.silindir(x, y, z + b * .8, z + b * .86, r * .9, SU if su else CEDK, PARCA, 11)


def bambu(g, P, r=.05): g.boru(P, r, BAM, 7, DUZ); [g.boru([V(P[0]).lerp(V(P[-1]), t), V(P[0]).lerp(V(P[-1]), t + .012)], r * 1.18, BAMK, 7) for t in (.2, .45, .7, .95)] if not g.uzak and not g.kati and len(P) == 2 else None


@parca('tz_yumurta', 'tezgah', [(.1, .35, 0, 'pisir')], True)
def _(g):      # sıcak kaynakta haşlanan yumurta: taş yalak, sepetler
    cati_dam(g, 2.7, -.05, -1.65, 2.7, 2.2, CED, 5, CEDK); yalak(g, -.35, -.8, 1.5, .7, .82, TAS, SU, buh=True); g.kutu((.92, -.85, .42), (.8, .7, .84), PARCA, CED, AHSAP); buhar_yeri(g, -.7, -.8, .8)
    for i in range(3): sepet(g, -.8 + i * .45, -.8, .66, .17, .16, h('#b8955a'), [KREM, h('#e2cfa8')])
    sepet(g, .75, -.95, .84, .2, .12, h('#b8955a'), [h('#8a6a4a'), h('#a07a52')]); sepet(g, 1.12, -.75, .84, .18, .12, h('#b8955a'), [KREM]); g.kutu((0, -1.35, .9), (2.3, .3, .06), PARCA, CEDA, AHSAP); [g.kutu((s * 1.05, -1.35, .44), (.08, .24, .88), PARCA, CEDK, AHSAP) for s in (-1, 1)]
    [bez(g, [(-1.2 + i * .6, -1.72, 2.12), (-.64 + i * .6, -1.72, 2.12)], [(-1.2 + i * .6, -1.74, 1.66), (-.64 + i * .6, -1.74, 1.66)], LAC, n=2, m=3, sark=0, alfa=(0, .75)) for i in range(4)]; kfener(g, -1.3, -1.6, 2.1, .18, FEN); kfener(g, 1.3, -1.6, 2.1, .18, FEN)


@parca('tz_yukata', 'tezgah', [(0, .45, 0, 'sat')], True)
def _(g):      # yukata, havlu, geta
    cati_bez(g, 2.8, 2.65, 2.2, -.1, -1.7, KREM, sark=.14, dilim=7); tezgah(g, 2.4, .75, .72, -1.15, CED, KIZ_); g.boru([(-1.3, -.35, 2.3), (1.3, -.35, 2.3)], .035, CEDK, 6, AHSAP)
    for i in range(4): x = -.96 + i * .64; bez(g, [(x - .24, -.36, 2.28), (x + .24, -.36, 2.28)], [(x - .22, -.36, 1.25), (x + .22, -.36, 1.25)], YUK[i], n=3, m=3, sark=0, alfa=(0, .5)); [bez(g, [(x + s * .24, -.36, 2.27), (x + s * .42, -.36, 2.24)][::s], [(x + s * .24, -.36, 1.85), (x + s * .41, -.36, 1.85)][::s], kat_renk(YUK[i], .9), n=1, m=2, sark=0, alfa=(.1, .4)) for s in (-1, 1)]
    for i in range(6): [g.boru([(-1. + i * .2, -1.38, .79 + j * .1), (-1. + i * .2, -.95, .79 + j * .1)], .055, YUK[(i + j) % 5], 7, BEZ, PARCA, None, True) for j in range(2)]
    if not g.uzak and not g.kati: [(g.kutu((.45 + i * .26, -1.15 + .05 * s, .8), (.09, .26, .035), PARCA, CEDK, AHSAP), [g.kutu((.45 + i * .26, -1.15 + .05 * s + e, .765), (.09, .04, .05), PARCA, CEDK, AHSAP) for e in (-.07, .07)]) for i in range(3) for s in (0,)]
    kfener(g, 1.35, -1.82, 2.16, .19, FEN)


@parca('tz_cay', 'tezgah', [(-.2, .3, 0, 'pisir')], True)
def _(g):      # çay ve dango
    cati_dam(g, 2.6, -.05, -1.6, 2.7, 2.25, BAMK, 5, CEDK, BEZ); tezgah(g, 2.3, .6, .9, -1.2, CED, LAC); kazan(g, -.6, -.55, .7, .24, h('#4a4a4c'), h('#8a9a4a')); g.kutu((-.6, -.55, .35), (.6, .55, .7), SIVA, TASK); g.kutu((-.6, -.84, .25), (.3, .05, .22), ISI, h('#ff7a2c'), FENER)
    for i in range(5): x = -.2 + i * .2; g.boru([(x, -1.38, .97), (x, -1.02, .97)], .01, CEDA, 4); [top(g, V((x, -1.36 + j * .09, .985)), .042, (h('#e8a7a0'), KREM, h('#8faf5c'))[j], 6) for j in range(3)] if not g.uzak and not g.kati else None
    [g.boru([(-.95 + i * .2, -1.2, .93), (-.95 + i * .2, -1.2, 1.02)], .055, h('#7a9a8c'), 8, DUZ, PARCA, .065) for i in range(3)]; g.kutu((0, -2.0, .4), (2.1, .36, .06), PARCA, KIZ_, BEZ); [g.kutu((s * .85, -2.0, .19), (.08, .3, .38), PARCA, CEDK, AHSAP) for s in (-1, 1)]; kfener(g, 1.2, -1.5, 2.16, .2, h('#ff9d62')); kfener(g, -1.2, -1.5, 2.16, .2, h('#ff9d62'))


@parca('ayak_banyosu', 'duvar', [(-.45, .42, 0, 'otur'), (.45, .42, 0, 'otur')])
def _(g):      # duvar dibi ayak banyosu: önde sıcak su, arkada bank
    g.kutu((0, -.4, .4), (2.1, .42, .08), PARCA, CEDA, AHSAP); g.kutu((0, -.3, .18), (2.0, .2, .36), PARCA, CEDK, AHSAP); yalak(g, 0, -1.0, 2.3, .85, .3, TAS, SU); buhar_yeri(g, -.6, -1.0, .3); buhar_yeri(g, .6, -1.0, .3); bambu(g, [(1.35, -.1, .95), (1.02, -.9, .55)]); bambu(g, [(1.35, -.1, 0), (1.35, -.1, 1.05)], .06)


@parca('kovalar', 'duvar')
def _(g):      # üst üste tahta kovalar, geta rafı
    for x, z in ((-1.0, 0), (-.62, 0), (-.24, 0), (-.81, .21), (-.43, .21), (-.62, .42)): tahta_kova(g, x, -.32, z, .185, .2)
    [g.kutu((.65, -.24, z), (1.0, .3, .035), PARCA, CEDA, AHSAP) for z in (.12, .5, .88)]; [g.kutu((.65 + s * .5, -.24, .5), (.04, .3, 1.0), PARCA, CEDK, AHSAP) for s in (-1, 1)]; [g.kutu((.3 + i * .23, -.24, .17 + j * .38), (.09, .24, .05), PARCA, (CEDK, KIZ_)[(i + j) % 2], AHSAP) for i in range(4) for j in range(3)] if not g.uzak else None


@parca('bambu_oluk', 'duvar', [(.9, 1.2, 2.6, 'supur')])
def _(g):      # taş tekneye akan bambu oluk, kepçe, yosunlu taşlar
    g.boru([(0, -.62, 0), (0, -.62, .55)], .4, TASK, 9, DUZ, PARCA, .46); g.silindir(0, -.62, .48, .52, .38, SU, PARCA, 12); bambu(g, [(0, -.06, 1.1), (0, -.5, .85)]); bambu(g, [(0, -.08, 0), (0, -.08, 1.2)], .07); g.boru([(0, -.5, .85), (0, -.54, .52)], .025, SU, 5, DUZ); bambu(g, [(-.45, -.62, .6), (.45, -.66, .6)], .02); [top(g, V((x, y, .06)), r, h('#7c8a5e'), 6) for x, y, r in ((-.6, -.6, .18), (.58, -.8, .15), (-.4, -1.0, .12))]; saksi(g, 1.0, -.35, 0, .2, .3, TASK, 0)


@parca('noren', 'asma')
def _(g):      # geniş perde: hamam girişi yazısı
    g.boru([(-1.3, -.16, 0), (1.3, -.16, 0)], .04, CEDK, 6, AHSAP); [g.boru([(s * 1.15, -.16, 0), (s * 1.15, .05, 0)], .03, CEDK, 4) for s in (-1, 1)]
    for i in range(3): x = -.8 + i * .8; bez(g, [(x - .38, -.17, -.02), (x + .38, -.17, -.02)], [(x - .38, -.18, -1.25), (x + .38, -.18, -1.25)], LAC, n=3, m=4, sark=0, alfa=(0, .8)); bez(g, [(x - .27, -.2, -.35), (x + .27, -.2, -.35)], [(x - .27, -.21, -.9), (x + .27, -.21, -.9)], KREM, MUHUR, 3, 0, (.2, .55), False, (.5, 0, 1, .5), 2)


@parca('fener_sira', 'asma')
def _(g): g.boru([(-1.25, -.3, 0), (1.25, -.3, 0)], .03, CEDK, 5, AHSAP); [g.boru([(s * 1.1, -.3, 0), (s * 1.1, .05, .06)], .025, CEDK, 4) for s in (-1, 1)]; [kfener(g, -.9 + i * .6, -.3, 0, .14, (FEN, h('#ff9d62'))[i % 2], 'yuvar' if i % 2 else 'uzun', 3) for i in range(4)]


@parca('havlu', 'asma')
def _(g): g.boru([(-1.2, -.2, 0), (1.2, -.2, 0)], .03, BAM, 6); [g.boru([(s * 1.1, -.2, 0), (s * 1.1, .05, 0)], .025, CEDK, 4) for s in (-1, 1)]; [bez(g, [(-1.0 + i * .5, -.21, -.01), (-.62 + i * .5, -.21, -.01)], [(-1.0 + i * .5, -.21, -.7 - .15 * (i % 2)), (-.62 + i * .5, -.21, -.7 - .15 * (i % 2))], (KREM, YUK[0], KREM, YUK[1], KREM)[i], n=2, m=3, sark=0, alfa=(0, .8)) for i in range(5)]


@parca('fener_direk', 'direk')
def _(g):      # sedir direk, küçük dam, kare kâğıt fener
    g.boru([(0, 0, 0), (0, 0, .25)], .2, TASK, 7, DUZ, PARCA, .15); g.kutu((0, 0, 1.5), (.13, .13, 2.7), PARCA, CEDK, AHSAP); g.kutu((0, -.02, 2.35), (.36, .36, .55), ISI, FEN, DUZ); [g.kutu((sx * .18, -.02 + sy * .18, 2.35), (.035, .035, .6), PARCA, CEDK, AHSAP) for sx in (-1, 1) for sy in (-1, 1)]; g.isik.append((0, 2.35, .02)) if not g.uzak and not g.kati else None
    for s in (-1, 1): g.yuz([(-.42, s * .4, 2.72), (.42, s * .4, 2.72), (.42, 0, 2.98), (-.42, 0, 2.98)], PARCA, g.at(AHSAP), CED, (0, s, 1)); g.yuz([(-.42, s * .4, 2.7), (.42, s * .4, 2.7), (.42, 0, 2.95), (-.42, 0, 2.95)], PARCA, g.at(AHSAP), CEDK, (0, -s, -1))


@parca('kaldirim', 'yol:kaldirim')
def _(g):      # yuvarlak dere taşları
    for i in range(9 if not g.uzak else 5): x = -1.34 + i * (.335 if not g.uzak else .67); r = g.r.uniform(.15, .21) * (1.6 if g.uzak else 1); g.boru([(x, g.r.uniform(-.05, .05), -.1), (x, 0, .06), (x, 0, .13)], r, kat_renk(TAS, g.r.uniform(.8, 1.08)), 7, DUZ, PARCA, r * .55, True)


@parca('bambu_cit', 'yol:cit')
def _(g): [g.boru([(-1.25 + i * .14, 0, -.15), (-1.25 + i * .14, 0, 1.15 + .04 * (i % 2))], .055, kat_renk(BAM, g.r.uniform(.82, 1.1)), 5 if not g.uzak else 3, DUZ) for i in range(19)]; [g.boru([(-1.32, s * .07, z), (1.32, s * .07, z)], .035, BAMK, 5) for z in (.35, .9) for s in (-1, 1)]


@parca('yukata_kurut', 'avlu', [(.5, 1.0, math.pi, 'onar')])
def _(g):
    [g.boru([(s * 1.6, 0, 0), (s * 1.6, 0, 2.05)], .05, CEDK, 6, AHSAP) for s in (-1, 1)]; bambu(g, [(-1.75, 0, 1.95), (1.75, 0, 1.95)], .04)
    for i in range(4): x = -1.2 + i * .8; c = YUK[(i * 2) % 5]; bez(g, [(x - .28, 0, 1.94), (x + .28, 0, 1.94)], [(x - .26, 0, .7), (x + .26, 0, .7)], c, n=3, m=4, sark=0, alfa=(0, .85)); [bez(g, [(x + s * .28, 0, 1.93), (x + s * .38, 0, 1.92)][::s], [(x + s * .28, 0, 1.45), (x + s * .38, 0, 1.45)][::s], kat_renk(c, .85), n=1, m=2, sark=0, alfa=(.1, .5)) for s in (-1, 1)]
    sepet(g, -1.0, -.7, 0, .28, .3, h('#b8955a'), [KREM, YUK[0]])


@parca('sicak_havuz', 'avlu', [(1.35, .2, -1.57, 'onar')])
def _(g):      # küçük taş havuz, buhar
    n = 12
    for i in range(n): a = i * 6.283 / n; r = g.r.uniform(.24, .34); g.boru([(1.1 * math.cos(a), .85 * math.sin(a), -.1), (1.1 * math.cos(a), .85 * math.sin(a), .3 + .1 * (i % 3))], r, kat_renk(TAS, g.r.uniform(.78, 1.05)), 7, DUZ, PARCA, r * .6, True)
    g.boru([(0, 0, 0), (0, 0, .2)], 1.05, SU, 14, MOLOZ, PARCA, .98, True); buhar_yeri(g, -.35, .1, .25); buhar_yeri(g, .4, -.2, .25); tahta_kova(g, 1.5, -.75, 0, .17, .2, True); bambu(g, [(-1.3, .6, .95), (-.7, .3, .6)])


@parca('ip', 'ip:ip')
def _(g):
    n = 12; f = lambda t: V((t, 0, -4 * t * (1 - t))); [g.boru([f(i / n), f((i + 1) / n)], .02, CEDK, 3 if g.uzak else 4) for i in range(n)]


@parca('yol_fener', 'ip:afis')
def _(g): [kfener(g, x, 0, .012 * abs(x) ** 2.2 * 2, .19, (FEN, h('#ff9d62'))[i % 2], 'yuvar' if i % 2 else 'uzun', 3, iki=True) for i, x in enumerate((-2.4, -1.2, 0, 1.2, 2.4))]


if __name__ == '__main__': (onizle(sys.argv[-1]) if 'onizle' in sys.argv else cikar(.25))
