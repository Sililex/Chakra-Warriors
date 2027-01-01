"""Tetsu no Kuni sokakları: demir ülkesi, samuraylar: kılıç rafı, zırh askısı, örs ve ocak, demir mangal, kömür arabası, çelik kafes fener."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sokak_kit import *
AH, AHA, AHK_ = h('#6a5247'), h('#8f735f'), h('#3b302c'); DEM, DEMA, CEL = h('#4b5058'), h('#767d86'), h('#c3ccd4'); LAC, KIZ_, KREM, ALT = h('#34435c'), h('#94383a'), h('#ded6c6'), h('#c79c4a'); TAS, TASK = h('#8b9098'), h('#646871'); KAR = h('#e8eff5'); KOR = h('#ff7028'); FEN = h('#ffc686')


def kilic(g, a, b, r=.02, kin=LAC):      # kınında kılıç: kın, siper, sarılı kabza
    if g.kati: return
    a, b = V(a), V(b); s = a.lerp(b, .72); g.boru([a, a.lerp(b, .36) + V((0, 0, .015)), s], r, kin, 6, DUZ)
    if g.uzak: return
    g.boru([s, s.lerp(b, .05)], r * 2.6, ALT, 8, METAL, PARCA, None, True); g.boru([s.lerp(b, .05), b], r * .95, KREM, 6, BEZ); [g.boru([a.lerp(b, t), a.lerp(b, t + .012)], r * 1.2, ALT, 6, METAL) for t in (.02, .5)]


def zirh(g, x, y, z, c=KIZ_):      # askıda göğüs zırhı, omuzluk, miğfer
    g.boru([(x, y, 0), (x, y, z + 1.5)], .035, AHK_, 5, AHSAP); g.kutu((x, y, .04), (.45, .45, .08), PARCA, AHK_, AHSAP); g.boru([(x, y, z + .55), (x, y, z + .8), (x, y, z + 1.12)], .22, DEM, 10, METAL, PARCA, .27)
    if g.uzak: return
    [g.boru([(x, y, z + .55 + j * .14), (x, y, z + .58 + j * .14)], .235 + .013 * j, c, 10, BEZ) for j in range(4)]; [[g.kutu((x + s * (.33 + .03 * j), y, z + 1.1 - j * .1), (.05, .3, .11), PARCA, (DEM, c)[j % 2], METAL, Matrix.Rotation(-s * .35, 3, 'Y')) for j in range(4)] for s in (-1, 1)]; [g.kutu((x + .24 * math.sin(a), y - .24 * math.cos(a), z + .38), (.17, .03, .34), PARCA, (DEM, c)[i % 2], METAL, Matrix.Rotation(a, 3, 'Z')) for i, a in enumerate([q * 1.047 for q in range(6)])]
    g.boru([(x, y, z + 1.32), (x, y, z + 1.42), (x, y, z + 1.58)], .17, DEM, 10, METAL, PARCA, .05); g.boru([(x, y, z + 1.27), (x, y, z + 1.34)], .24, c, 10, METAL, PARCA, .17); [g.boru([(x + s * .06, y - .16, z + 1.44), (x + s * .2, y - .2, z + 1.72)], .022, ALT, 5, METAL, PARCA, .006) for s in (-1, 1)]


@parca('tz_kilic', 'tezgah', [(0, .42, 0, 'sat')], True)
def _(g):
    cati_dam(g, 2.8, -.05, -1.7, 2.8, 2.25, DEM, 5, AHK_); tezgah(g, 2.4, .75, .78, -1.15, AH, LAC); [kilic(g, (-1.05, -1.4 + i * .17, .88 + .0), (1.0, -1.36 + i * .17, .9), .024, (LAC, KIZ_, AHK_, h('#4a5a48'))[i]) for i in range(4)]
    g.kutu((0, -.2, 1.55), (2.3, .06, 1.1), PARCA, AH, AHSAP); [kilic(g, (-.95, -.28, 1.15 + i * .26), (.95, -.28, 1.18 + i * .26), .026, (KIZ_, AHK_, LAC, KREM)[i]) for i in range(4)]; [g.kutu((s * .7, -.27, 1.55), (.05, .1, 1.0), PARCA, AHK_, AHSAP) for s in (-1, 1)]; kfener(g, -1.32, -1.8, 2.16, .19, FEN); kfener(g, 1.32, -1.8, 2.16, .19, FEN)


@parca('tz_zirh', 'tezgah', [(-.2, .42, 0, 'sat')], True)
def _(g):
    cati_bez(g, 2.8, 2.75, 2.25, -.1, -1.75, LAC, sark=.14, dilim=6); tezgah(g, 1.7, .7, .8, -1.15, AH, KIZ_) if 0 else tezgah(g, 2.4, .6, .74, -.85, AH, KIZ_); zirh(g, -1.1, -1.55, .35, KIZ_); zirh(g, 1.1, -1.55, .35, LAC)
    [(g.boru([(-.6 + i * .4, -.85, .8), (-.6 + i * .4, -.85, .9), (-.6 + i * .4, -.85, 1.02)], .15, (DEM, KIZ_, DEMA, LAC)[i], 9, METAL, PARCA, .04), g.boru([(-.6 + i * .4, -.85, .79), (-.6 + i * .4, -.85, .83)], .19, ALT, 9, METAL)) for i in range(4)]; kfener(g, 0, -1.84, 2.18, .18, FEN)


@parca('tz_eriste', 'tezgah', [(.1, .28, 0, 'pisir')], True)
def _(g):
    cati_dam(g, 2.6, -.05, -1.65, 2.75, 2.2, KIZ_, 5, AHK_); g.kutu((0, -.7, .4), (2.1, .62, .8), BETON, TASK); [kazan(g, x, -.7, .8, .28, DEM, c) for x, c in ((-.55, h('#d8b878')), (.5, h('#b07a42')))]; [g.kutu((x, -1.03, .28), (.4, .05, .26), ISI, KOR, FENER) for x in (-.55, .5)]; g.kutu((0, -1.42, .95), (2.3, .4, .08), PARCA, AHA, AHSAP); [g.kutu((s * 1.05, -1.42, .46), (.1, .34, .92), PARCA, AHK_, AHSAP) for s in (-1, 1)]
    [(g.silindir(-.75 + i * .5, -1.42, .99, 1.09, .1, (LAC, KREM)[i % 2], PARCA, 9, .14), g.boru([(-.75 + i * .5, -1.42, 1.08), (-.62 + i * .5, -1.55, 1.22)], .007, AHA, 3) if not g.uzak and not g.kati else None) for i in range(4)]; [bez(g, [(-1.15 + i * .58, -1.7, 2.16), (-.61 + i * .58, -1.7, 2.16)], [(-1.15 + i * .58, -1.72, 1.7), (-.61 + i * .58, -1.72, 1.7)], KIZ_, n=2, m=3, sark=0, alfa=(0, .75)) for i in range(4)]
    [g.kutu((x, -2.0, .22), (.34, .34, .44), PARCA, AH, AHSAP) for x in (-.7, 0, .7)]; kfener(g, -1.24, -1.72, 2.14, .2, h('#ff9d62')); kfener(g, 1.24, -1.72, 2.14, .2, h('#ff9d62'))


@parca('ocak', 'duvar', [(-.2, 1.75, math.pi, 'cekic')])
def _(g):      # demirci: ocak, örs, su teknesi, asılı alet
    g.kutu((-.75, -.55, .4), (1.0, .8, .8), BETON, TASK); g.boru([(-.75, -.55, .82), (-.75, -.55, .9)], .34, KOR, 9, FENER, ISI, .2, True); g.boru([(-.75, -.45, 1.35), (-.75, -.3, 2.0)], .48, DEM, 4, METAL, PARCA, .16); g.boru([(-.75, -.3, 2.0), (-.75, -.2, 2.9)], .15, DEM, 8, METAL); buhar_yeri(g, -.75, -.2, 3.0); g.isik.append((-.75, 1.1, .75)) if not g.uzak and not g.kati else None
    g.boru([(.15, -1.15, 0), (.15, -1.15, .45)], .24, AH, 9, AHSAP, PARCA, None, True); g.kutu((.15, -1.15, .53), (.22, .18, .16), PARCA, DEM, METAL); g.kutu((.15, -1.15, .66), (.5, .2, .12), PARCA, DEMA, METAL); g.boru([(.38, -1.15, .67), (.62, -1.15, .68)], .07, DEMA, 7, METAL, PARCA, .01); yalak(g, 1.15, -.5, .9, .55, .5, AHK_, h('#4f6a78'), AHSAP if 0 else BETON); [g.boru([(.65 + i * .18, -.08, 1.9), (.65 + i * .18, -.08, 1.35)], .018, AHK_, 4) for i in range(5)]; [g.kutu((.65 + i * .18, -.09, 1.34), (.12, .06, .1), PARCA, DEMA, METAL) for i in range(5)]; g.kutu((1.0, -.07, 1.92), (1.1, .05, .07), PARCA, AHK_, AHSAP)


@parca('mangal', 'duvar', [(-.85, 1.0, 1.9, 'onar'), (.85, 1.0, -1.9, 'onar')])
def _(g):      # üç ayaklı demir mangal, kömür
    [g.boru([(.42 * math.cos(a), -.85 + .42 * math.sin(a), 0), (.3 * math.cos(a), -.85 + .3 * math.sin(a), .6)], .035, DEM, 5, METAL) for a in (.5, 2.6, 4.7)]; g.boru([(0, -.85, .5), (0, -.85, .62), (0, -.85, .85)], .28, DEM, 10, METAL, PARCA, .46); g.boru([(0, -.85, .8), (0, -.85, .92)], .42, KOR, 10, FENER, ISI, .2, True); buhar_yeri(g, 0, -.85, 1.05); g.isik.append((0, 1.2, .85)) if not g.uzak and not g.kati else None


@parca('komur', 'duvar', [(1.45, 1.1, 1.0, 'supur')])
def _(g):      # kömür arabası, demir külçeleri
    g.kutu((-.4, -.6, .62), (1.5, .8, .45), PARCA, AH, AHSAP); [g.boru([(-.4 + e, -.6 + s * .47, .36), (-.4 + e, -.6 + s * .53, .36)], .36, AHK_, 12, AHSAP, PARCA, None, True) for s in (-1, 1) for e in (0,)]; [top(g, V((-.95 + (i % 5) * .27, -.8 + (i // 5) * .35, .88 + .06 * (i % 2))), .17, h('#26272b') if i % 3 else h('#3a3c42'), 6) for i in range(10)]; [g.boru([(.35, -.6 + s * .3, .55), (1.25, -.6 + s * .28, .3)], .03, AHA, 5) for s in (-1, 1)]; [g.kutu((1.35 + .1 * (j % 2), -.3, .07 + j * .13), (.5, .22, .11), PARCA, DEMA, METAL) for j in range(3)]


@parca('kilic_raf', 'duvar')
def _(g): [g.kutu((s * .75, -.3, .75), (.1, .3, 1.5), PARCA, AHK_, AHSAP) for s in (-1, 1)]; [g.kutu((0, -.3, z), (1.6, .1, .08), PARCA, AH, AHSAP) for z in (.35, 1.2)]; [kilic(g, (-.6 + i * .24, -.52, .05), (-.55 + i * .24, -.33, 1.55), .024, (LAC, KIZ_, AHK_, KREM, h('#4a5a48'), LAC)[i]) for i in range(6)]; [g.boru([(1.2 + i * .13, -.35, 0), (1.15 + i * .12, -.06, 2.4)], .02, AHA, 5) for i in range(3)]; [g.boru([(1.15 + i * .12, -.06, 2.38), (1.15 + i * .12, -.05, 2.75)], .035, CEL, 4, METAL, PARCA, .004) for i in range(3)]


@parca('bank', 'duvar', [(-.4, .5, 0, 'otur'), (.4, .5, 0, 'otur')])
def _(g): g.kutu((0, -.48, .43), (1.9, .46, .1), PARCA, AH, AHSAP); [g.kutu((s * .7, -.46, .2), (.2, .38, .38), BETON, TASK) for s in (-1, 1)]; [g.kutu((s * .95, -.48, .43), (.05, .48, .13), PARCA, DEM, METAL) for s in (-1, 1)]


@parca('sancak', 'asma')
def _(g): sancak(g, 0, 0, 0, 1.2, 3.3, LAC, 3)


@parca('kalkan', 'asma')
def _(g):      # duvarda çapraz kılıç + demir arma
    g.boru([(0, -.05, -.6), (0, -.12, -.6)], .5, DEM, 16, METAL, PARCA, .46, True); g.boru([(0, -.1, -.6), (0, -.15, -.6)], .32, LAC, 16, DUZ, PARCA, .3, True); k = [(-.2, -.17, -.8), (.2, -.17, -.8), (.2, -.17, -.4), (-.2, -.17, -.4)]; g.yuz(k, PARCA, g.at(MUHUR, .5, 0, 1, .5), KREM, (0, -1, 0)); kilic(g, (-.85, -.03, -1.25), (.8, -.03, .05), .028, KIZ_); kilic(g, (.85, -.03, -1.25), (-.8, -.03, .05), .028, KIZ_)


@parca('zincir_fener', 'asma')
def _(g): [g.boru([(s * .9, .05, .1), (s * .9, -.55, 0)], .035, DEM, 5, METAL) for s in (-1, 1)]; g.boru([(-1.0, -.55, 0), (1.0, -.55, 0)], .03, DEM, 5, METAL); [kfener(g, x, -.55, 0, .17, FEN, 'kutu', 3, .15 + .1 * (x == 0), 4, DEM) for x in (-.75, 0, .75)]


@parca('fener_direk', 'direk')
def _(g):      # çelik kafesli taş ayaklı fener
    g.kutu((0, 0, .2), (.5, .5, .4), BETON, TASK); g.kutu((0, 0, .44), (.4, .4, .08), BETON, TAS); g.boru([(0, 0, .45), (0, 0, 2.45)], .07, DEM, 6, METAL); g.kutu((0, 0, 2.72), (.3, .3, .46), ISI, FEN, DUZ); [g.boru([(sx * .19, sy * .19, 2.45), (sx * .19, sy * .19, 3.0)], .022, DEM, 4, METAL) for sx in (-1, 1) for sy in (-1, 1)]; g.kutu((0, 0, 2.46), (.46, .46, .06), PARCA, DEM, METAL); g.boru([(0, 0, 2.98), (0, 0, 3.25)], .4, DEM, 4, METAL, PARCA, .04); g.boru([(0, 0, 3.05), (0, 0, 3.27)], .3, KAR, 7, DUZ, PARCA, .05); g.isik.append((0, 2.72, 0)) if not g.uzak and not g.kati else None


@parca('kaldirim', 'yol:kaldirim')
def _(g):
    x = -1.5
    while x < 1.45: w = min(g.r.uniform(.7, 1.0), 1.5 - x); g.kutu((x + w / 2, 0, -.06), (w - .03, .36, .44), BETON, kat_renk(TAS, g.r.uniform(.78, .98))); g.kutu((x + w / 2, .05, .17), (w * .8, .2, .05), PARCA, KAR, DUZ) if g.r.random() < .5 else None; x += w


@parca('cit', 'yol:cit')
def _(g): [g.kutu((x, 0, .45), (.13, .13, 1.2), PARCA, AHK_, AHSAP) for x in (-1.2, 0, 1.2)]; [g.kutu((0, 0, z), (2.6, .07, .1), PARCA, AH, AHSAP) for z in (.4, .85)]; [g.kutu((-1.05 + i * .3, 0, .55), (.06, .05, .85), PARCA, AH, AHSAP) for i in range(8)] if not g.uzak else None; [g.boru([(x, 0, 1.05), (x, 0, 1.17)], .1, DEM, 4, METAL, PARCA, .02) for x in (-1.2, 0, 1.2)]


@parca('talim', 'avlu', [(.9, 1.1, 3.6, 'cekic')])
def _(g):      # talim kuklası, tahta kılıç fıçısı, hasır kesme direkleri
    g.boru([(0, 0, 0), (0, 0, 1.85)], .06, AHK_, 6, AHSAP); g.boru([(0, 0, .75), (0, 0, 1.0), (0, 0, 1.45)], .24, h('#c0a263'), 10, BEZ, PARCA, .2, True); g.boru([(-.65, 0, 1.3), (.65, 0, 1.3)], .06, AH, 6, AHSAP); top(g, V((0, 0, 1.68)), .16, h('#c0a263'), 9); g.boru([(0, 0, 1.74), (0, 0, 1.92)], .22, DEM, 9, METAL, PARCA, .04); [g.boru([(x, .55, 0), (x, .55, 1.3 - .3 * i)], .1, h('#c0a263'), 8, BEZ, PARCA, None, True) for i, x in enumerate((-1.3, -.85, 1.35))]; g.boru([(1.3, -.5, 0), (1.3, -.5, .6)], .24, AH, 10, AHSAP, PARCA, .26); [g.boru([(1.3 + .08 * math.cos(a), -.5 + .08 * math.sin(a), .2), (1.3 + .2 * math.cos(a), -.5 + .2 * math.sin(a), 1.25)], .022, AHA, 5) for a in (0, 1.5, 3, 4.5)]


@parca('orskilic', 'avlu', [(-.2, 1.1, math.pi, 'cekic'), (1.35, .8, 2.7, 'onar')])
def _(g):      # açık hava bileyi: döner taş, örs, kılıçlar
    [g.kutu((x, y, .35), (.1, .1, .7), PARCA, AHK_, AHSAP) for x in (.95, 1.75) for y in (-.25, .25)]; g.boru([(1.28, 0, .72), (1.42, 0, .72)], .38, TAS, 16, DUZ, PARCA, None, True); g.boru([(.85, 0, .72), (1.95, 0, .72)], .035, DEM, 5, METAL); g.boru([(1.95, 0, .72), (1.95, -.22, .72)], .03, DEM, 5, METAL); g.boru([(-.2, 0, 0), (-.2, 0, .45)], .28, AH, 10, AHSAP, PARCA, None, True); g.kutu((-.2, 0, .54), (.24, .2, .18), PARCA, DEM, METAL); g.kutu((-.2, 0, .69), (.6, .23, .13), PARCA, DEMA, METAL); g.kutu((-.1, -.02, .77), (.7, .05, .02), ISI, h('#ff9a4a'), FENER); sandik(g, -1.35, .1, 0, .7, .55, .45, .05, None, AH) if 0 else g.kutu((-1.35, .1, .23), (.7, .55, .45), PARCA, AH, AHSAP); [kilic(g, (-1.6 + i * .16, -.12, .3), (-1.5 + i * .16, .3, 1.35), .022, (LAC, KIZ_, AHK_)[i]) for i in range(3)]


@parca('ip', 'ip:ip')
def _(g):
    n = 12; f = lambda t: V((t, 0, -4 * t * (1 - t))); [g.boru([f(i / n), f((i + 1) / n)], .024, DEM, 3 if g.uzak else 4, METAL) for i in range(n)]


@parca('yol_flama', 'ip:afis')
def _(g): [bez(g, [(x - .2, 0, z), (x + .2, 0, z)], [(x - .2, 0, z - .85), (x + .2, 0, z - .85)], c, n=2, m=3, sark=0, alfa=(0, .9)) for x, z, c in ((-1.8, .06, LAC), (-1.0, .02, KIZ_), (1.0, .02, KIZ_), (1.8, .06, LAC))] if not g.kati else None; kfener(g, 0, 0, 0, .19, FEN, 'kutu', 3, .2, 4, DEM, True)


if __name__ == '__main__': (onizle(sys.argv[-1]) if 'onizle' in sys.argv else cikar(.3))
