"""Uzushiogakure (yıkılmış köy): seyrek ve hüzünlü: yırtık girdap sancağı, adak mumları, maskeler, çökmüş tezgâh, yosunlu moloz; geri dönmüş birkaç kişinin hurda tezgâhı ve ocağı."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sokak_kit import *
AH, AHA, AHK_ = h('#7a6a5c'), h('#9b8a78'), h('#4d423a'); KIZ_, KIZK, KREM, MAV = h('#a8483c'), h('#743029'), h('#ddd3bd'), h('#4f7484'); TAS, TASK, YOS, YOSA = h('#9a9c94'), h('#70736d'), h('#5f7d47'), h('#86a05c'); FEN, MUM = h('#ffbf76'), h('#ffd27a'); IP = h('#a89468')


def moloz(g, x, y, r, n=6):
    for i in range(n if not g.uzak else 2): a = i * 2.4; e = r * (.3 + .7 * (i % 3) / 2); b = g.r.uniform(.16, .4) * (1.4 if g.uzak else 1); g.kutu((x + e * math.cos(a), y + e * .6 * math.sin(a), b * .35), (b, b * .8, b * .8), BETON if i % 2 else PARCA, kat_renk((TAS, TASK, YOS)[i % 3], g.r.uniform(.85, 1.1)), DUZ if i % 2 == 0 else None, Matrix.Rotation(g.r.uniform(0, 3), 3, 'Z') @ Matrix.Rotation(g.r.uniform(-.4, .4), 3, 'X'))


def otlar(g, x, y, n=8, b=.4):
    if g.uzak or g.kati: return
    for i in range(n): a = i * 2.4 + g.r.random(); L = b * g.r.uniform(.6, 1.1); p, q = V((x + .05 * math.cos(a), y + .05 * math.sin(a), 0)), V((x + .2 * math.cos(a), y + .2 * math.sin(a), L)); w = V((-math.sin(a), math.cos(a), 0)) * .02; c = (YOS, YOSA)[i % 2]; g.yuz([p - w, p + w, q], PARCA, g.at(DUZ)[:3], c, (math.cos(a), math.sin(a), .4)); g.yuz([p + w, p - w, q], PARCA, g.at(DUZ)[:3], kat_renk(c, .8), (-math.cos(a), -math.sin(a), -.4))


def girdap(g, x, y, z, r, c=KIZ_, w=.035):      # Uzumaki girdabı: spiral boru
    if g.kati: return
    n = 26 if not g.uzak else 10; g.boru([(x + r * (i / n) * math.cos(i / n * 13.5), y, z + r * (i / n) * math.sin(i / n * 13.5)) for i in range(n + 1)], w, c, 4, DUZ)


def mum(g, x, y, z=0, b=.16):
    g.boru([(x, y, z), (x, y, z + b)], .045, KREM, 7, DUZ, PARCA, None, True)
    if not g.uzak and not g.kati: g.boru([(x, y, z + b), (x, y, z + b + .035), (x, y, z + b + .1)], .024, MUM, 5, FENER, ISI, .003)


@parca('tz_hurda', 'tezgah', [(.1, .42, 0, 'sat')], True)
def _(g):      # yamalı bez, hurda ve kurtarılmış eşya
    cati_bez(g, 2.6, 2.5, 2.05, -.1, -1.6, h('#8a7f6c'), sark=.22, dilim=5); tezgah(g, 2.2, .7, .72, -1.1, AH, KIZK); kup(g, -.8, -1.15, .76, .14, .32, MAV); kup(g, -.45, -1.05, .76, .11, .22, h('#8d6a50')); [g.kutu((.0 + i * .3, -1.12, .79 + .02 * i), (.24, .36, .05), PARCA, (KIZK, KREM, MAV)[i], BEZ) for i in range(3)]; girdap(g, .85, -1.1, .98, .17); g.boru([(1.5, -.6, 0), (1.35, -.1, 1.7)], .03, AHA, 5); moloz(g, -1.7, -.9, .4, 4); kfener(g, 1.2, -1.68, 1.98, .17, FEN)


@parca('tz_ocak', 'tezgah', [(0, .4, 0, 'pisir')], True)
def _(g):      # taş üstünde tek kazan
    cati_dam(g, 2.3, -.05, -1.4, 2.5, 2.05, AH, 3, AHK_); [g.kutu((x, -.9, .3), (.3, .6, .6), BETON, TASK) for x in (-.55, .15)]; g.boru([(-.2, -.9, .02), (-.2, -.9, .16)], .22, h('#ff7a34'), 7, FENER, ISI, .05, True); kazan(g, -.2, -.9, .6, .34, h('#4e5052'), h('#a8804c')); [g.kutu((x, -1.75, .2), (.4, .36, .4), BETON, TAS, None, Matrix.Rotation(x, 3, 'Z')) for x in (-.7, .1, .8)]; sepet(g, 1.0, -.7, 0, .25, .34, IP, [h('#8fa7ae'), YOSA]); kfener(g, -1.1, -1.48, 2.0, .17, FEN)


@parca('adak', 'duvar')
def _(g):      # duvar dibi adak köşesi: taş girdap, mumlar, çiçek
    g.kutu((0, -.35, .2), (1.3, .5, .4), BETON, TASK); g.boru([(0, -.15, .75), (0, -.28, .75)], .42, TAS, 16, DUZ, PARCA, None, True); girdap(g, 0, -.31, .75, .34); [mum(g, -.95 + i * .38, -.75 - .1 * (i % 2), 0, .12 + .05 * (i % 3)) for i in range(6)]; [mum(g, x, -.5, .4, .12) for x in (-.5, .5)]; g.isik.append((0, .5, .75)) if not g.uzak and not g.kati else None; otlar(g, -1.2, -.3); otlar(g, 1.1, -.4)


@parca('maskeler', 'duvar')
def _(g):      # maske rafı: kırık, tozlu
    [g.kutu((s * .85, -.18, .85), (.08, .12, 1.7), PARCA, AHK_, AHSAP, Matrix.Rotation(s * .03, 3, 'Y')) for s in (-1, 1)]; [g.kutu((0, -.2, z), (1.75, .1, .06), PARCA, AH, AHSAP) for z in (.7, 1.25)]
    for i, (x, z) in enumerate(((-.6, 1.5), (0, 1.52), (.6, 1.48), (-.55, .95), (.05, .97))):
        g.boru([(x, -.2, z), (x, -.27, z), (x, -.34, z)], .17, (KREM, KIZ_, h('#8f8a80'))[i % 3], 11, DUZ, PARCA, .08, True)
        if not g.uzak and not g.kati: [g.kutu((x + s * .065, -.33, z + .03), (.05, .03, .025), PARCA, h('#231c1a'), DUZ, Matrix.Rotation(s * .4, 3, 'Y')) for s in (-1, 1)]; [g.boru([(x + s * .09, -.24, z + .13), (x + s * .15, -.24, z + .27)], .03, (KIZK, KREM)[i % 2], 5, DUZ, PARCA, .004) for s in (-1, 1)]
    moloz(g, .9, -.6, .4, 4); otlar(g, -1.0, -.5)


@parca('moloz', 'duvar')
def _(g): moloz(g, -.3, -.55, .95, 10); g.boru([(-1.0, -.7, .1), (.8, -.35, .75)], .07, AHK_, 5, AHSAP); g.boru([(-.2, -.9, .05), (1.2, -.6, .35)], .06, AH, 5, AHSAP); otlar(g, -1.1, -.45); otlar(g, .5, -1.0); otlar(g, 1.2, -.3)


@parca('bank', 'duvar', [(-.35, .5, 0, 'otur')])
def _(g): g.kutu((0, -.48, .4), (1.7, .42, .1), BETON, TAS, None, Matrix.Rotation(.03, 3, 'Y')); [g.kutu((s * .6, -.46, .17), (.24, .34, .34), BETON, TASK) for s in (-1, 1)]; otlar(g, 1.1, -.4); mum(g, .6, -.5, .45)


@parca('coken', 'duvar')
def _(g):      # çökmüş tezgâh: yatık direk, yırtık bez
    g.boru([(-1.1, -.15, 0), (-1.0, -.1, 2.1)], .05, AHK_, 5, AHSAP); g.boru([(-1.0, -.1, 2.05), (1.1, -.9, .1)], .05, AHK_, 5, AHSAP); bez(g, [(-1.0, -.12, 2.0), (.7, -.7, .5)], [(-1.0, -1.1, .35), (.4, -1.25, .05)], KIZK, n=5, m=4, sark=.12, sal=False) if 0 else [g.yuz(Q, PARCA, g.at(BEZ), KIZK, n) for Q in ([(-1.0, -.12, 2.0), (.7, -.72, .48), (.35, -1.3, .04), (-1.0, -1.05, .5)],) for n in ((0, -1, 1),)]; [g.yuz([(-1.0, -.1, 1.98), (.7, -.7, .46), (.35, -1.28, .02), (-1.0, -1.03, .48)], PARCA, g.at(BEZ), kat_renk(KIZK, .6), (0, 1, -1))]; g.kutu((.2, -.6, .12), (1.3, .6, .07), PARCA, AH, AHSAP, Matrix.Rotation(.12, 3, 'Y')); moloz(g, .9, -.4, .4, 4); otlar(g, -.5, -1.2)


@parca('yirtik', 'asma')
def _(g):      # yırtık girdap sancağı
    g.boru([(-.85, -.14, 0), (.85, -.14, .12)], .045, AHK_, 6, AHSAP); [g.boru([(s * .65, -.14, .06), (s * .65, .05, .08)], .03, AHK_, 4) for s in (-1, 1)]; L = [2.5, 1.7, 2.3, 1.2]; [bez(g, [(-.7 + i * .36, -.16, 0 + .03 * i), (-.35 + i * .36, -.16, .02 + .03 * i)], [(-.68 + i * .36, -.18, -L[i]), (-.42 + i * .36, -.18, -L[i] + .35)], KIZ_ if i % 2 else KIZK, n=2, m=5, sark=0, alfa=(0, .9)) for i in range(4)]; girdap(g, .0, -.23, -.62, .32, KREM, .03)


@parca('sarmasik', 'asma')
def _(g):
    if g.kati: return
    g.boru([(-1.0, -.04, .1), (.2, -.07, .0), (1.0, -.04, .15)], .04, AHK_, 4)
    if not g.uzak: [g.boru([(x, -.06, .05), (x + .08, -.09, -L * .5), (x - .05, -.06, -L)], .018, YOS, 4, DUZ) or [g.yuz([(x + e * .02, -.09, -z), (x + e * .17, -.12, -z - .05), (x + e * .09, -.1, -z - .17)], PARCA, g.at(DUZ)[:3], (YOS, YOSA)[int(z * 20) % 2], (0, -1, 0)) for z in [q * .14 for q in range(int(L / .14))] for e in (-1, 1)] for x, L in ((-.9, 1.3), (-.5, 1.9), (-.1, 1.0), (.35, 2.2), (.75, 1.5))]
    else: g.yuz([(-1.0, -.08, .1), (1.0, -.08, .1), (.6, -.08, -1.7), (-.7, -.08, -1.4)], PARCA, g.at(DUZ), YOS, (0, -1, 0))


@parca('fener_direk', 'direk')
def _(g):      # eğilmiş direk, zayıf fener, dibinde mum
    g.boru([(0, 0, 0), (.12, .02, 1.5), (.3, 0, 2.7)], .075, AHK_, 7, AHSAP); g.boru([(.28, .05, 2.6), (.3, -.65, 2.62)], .035, AH, 5, AHSAP); kfener(g, .3, -.58, 2.6, .18, FEN, 'uzun', 3, .14, 12, AHK_, True); moloz(g, 0, 0, .3, 4); mum(g, -.3, -.2)


@parca('kirik_kaldirim', 'yol:kaldirim')
def _(g): [g.kutu((-1.2 + i * .62 + g.r.uniform(-.06, .06), g.r.uniform(-.12, .12), -.04), (g.r.uniform(.35, .55), .32, .3), BETON, kat_renk((TAS, YOS)[i == 2], g.r.uniform(.8, 1.)), None, Matrix.Rotation(g.r.uniform(-.25, .25), 3, 'Z') @ Matrix.Rotation(g.r.uniform(-.1, .1), 3, 'X')) for i in range(5) if g.r.random() < .8]; otlar(g, .4, .2, 6, .3)


@parca('cit', 'yol:cit')
def _(g): [g.boru([(x, 0, -.2), (x + e, 0, b)], .06, AHK_, 6, AHSAP) for x, e, b in ((-1.2, .08, .9), (0, -.12, .6), (1.2, .2, .95))]; g.boru([(-1.25, 0, .65), (.05, 0, .4)], .035, AH, 5, AHSAP); g.boru([(.5, .1, .05), (1.35, 0, .7)], .035, AH, 5, AHSAP); otlar(g, -.6, 0); otlar(g, .7, .1)


@parca('kuyu', 'avlu', [(.9, .7, 3.7, 'onar')])
def _(g):      # yarı yıkık girdap kuyusu
    [g.boru([(.75 * math.cos(a), .75 * math.sin(a), 0), (.75 * math.cos(a), .75 * math.sin(a), b)], .24, kat_renk((TAS, TASK, YOS)[i % 3], .95), 6, DUZ, PARCA, .2, True) for i, (a, b) in enumerate([(q * .628, .75 if q not in (3, 4) else .3) for q in range(10)])]; g.silindir(0, 0, .3, .35, .62, h('#35535f'), PARCA, 12); g.boru([(-.8, .3, 0), (-.8, .3, 1.9)], .06, AHK_, 5, AHSAP); girdap(g, 0, -1.02, .5, .2, KIZ_, .025); otlar(g, .8, .6); otlar(g, -.6, -1.0); kova(g, 1.15, -.2, 0, .17, .26, AH)


@parca('kamp', 'avlu', [(-1.0, .3, 1.4, 'otur'), (1.0, -.2, -1.8, 'otur')])
def _(g):      # geri dönenlerin ateşi
    [g.boru([(.42 * math.cos(a), .42 * math.sin(a), 0), (.42 * math.cos(a), .42 * math.sin(a), .16)], .13, TASK, 6, DUZ, PARCA, .09, True) for a in [q * .785 for q in range(8)]]; g.boru([(0, 0, .02), (0, 0, .12)], .3, h('#ff7a34'), 8, FENER, ISI, .1, True); [g.boru([(.3 * math.cos(a), .3 * math.sin(a), .05), (0, 0, .5)], .04, AHK_, 5, AHSAP) for a in (.3, 1.9, 3.4, 5)]; buhar_yeri(g, 0, 0, .55); g.isik.append((0, .8, 0)) if not g.uzak and not g.kati else None; [g.boru([(s * 1.05, -.45 + .3 * s, .2), (s * 1.05, .45 + .3 * s, .2)], .2, AH, 7, AHSAP, PARCA, None, True) for s in (-1, 1)]


@parca('ip', 'ip:ip')
def _(g):
    n = 12; f = lambda t: V((t, 0, -4 * t * (1 - t))); [g.boru([f(i / n), f((i + 1) / n)], .024, IP, 3 if g.uzak else 4, BEZ) for i in range(n)]


@parca('yol_dilek', 'ip:afis')
def _(g): [bez(g, [(x - .09, 0, z), (x + .09, 0, z)], [(x - .08, 0, z - L), (x + .08, 0, z - L)], c, n=1, m=3, sark=0, alfa=(0, .95)) for x, z, L, c in [(-1.9 + i * .38, .012 * abs(i - 5) ** 2, .35 + .2 * (i % 3), (KREM, KIZ_, KREM, MAV)[i % 4]) for i in range(11)]] if not g.kati else None


if __name__ == '__main__': (onizle(sys.argv[-1]) if 'onizle' in sys.argv else cikar(.35))
