"""Iwagakure sokakları: taş ustalığı ve toprak: kesme taş tezgâh, kiremit dam, çömlek, maden, biber dizileri (refs/koyler/iwagakure.png havası; eşyalar bizim)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sokak_kit import *
TAS, TASA, TASK, KIR, KIRK = h('#b3a287'), h('#c9bb9f'), h('#8a7e67'), h('#b1512f'), h('#8a3f2a'); AH, AHK_ = h('#8a6444'), h('#5a412f'); TOP_ = [h('#b8683e'), h('#9a5236'), h('#c98a58'), h('#7d5a48')]; KIZ_, HAR = h('#a23b30'), h('#d0a04a'); FEN = h('#ffd08a')


@parca('tz_comlek', 'tezgah', [(-.3, .42, 0, 'sat')], True)
def _(g):
    cati_dam(g, 2.8, -.05, -1.7, 2.75, 2.2, KIR, 5, AHK_); [g.kutu((x, -1.15, .4), (.42, .7, .8), BETON, TAS) for x in (-1., 1.)]; g.kutu((0, -1.15, .84), (2.6, .82, .1), BETON, TASA)
    for i in range(5): kup(g, -1. + i * .5, -1.2, .89, .16 + .03 * (i % 2), .34 + .07 * (i % 3), TOP_[i % 4])
    for i in range(3): kup(g, 1.68 + .1 * (i == 2), -1.35 + i * .5, 0, .24, .55 + .1 * i, TOP_[(i + 1) % 4])
    g.kutu((0, -.12, 1.5), (2.4, .22, .05), PARCA, AH, AHSAP); [kup(g, -.95 + i * .38, -.14, 1.53, .1, .22, TOP_[(i * 3) % 4]) for i in range(6)]; kfener(g, -1.3, -1.8, 2.15, .17, FEN); kfener(g, 1.3, -1.8, 2.15, .17, FEN)


@parca('tz_maden', 'tezgah', [(0, .42, 0, 'sat')], True)
def _(g):      # maden ve değerli taş
    cati_bez(g, 2.6, 2.55, 2.15, -.1, -1.75, KIZ_, sark=.16, dilim=6); tezgah(g, 2.4, .75, .82, -1.15, AH, HAR); K = [h('#6fb0a4'), h('#c6623c'), h('#d8b24e'), h('#8a6fae'), h('#cfd6d2')]
    if not g.uzak and not g.kati:
        for i in range(5):
            x = -.95 + i * .475; g.kutu((x, -1.15, .87), (.4, .56, .06), PARCA, KIRK if i % 2 else AHK_, BEZ)
            for j in range(5): a = j * 1.3 + i; o = V((x + .1 * math.cos(a), -1.15 + .16 * math.sin(a), .9)); g.boru([o, o + V((.02 * math.cos(a), .02 * math.sin(a), .1 + .03 * (j % 3)))], .045, K[i], 5, DUZ, PARCA, .008)
    g.boru([(1.55, -.6, 0), (1.42, -.1, 1.2)], .025, AH, 5, AHSAP); g.boru([(1.2, -.12, 1.1), (1.42, -.12, 1.24), (1.62, -.12, 1.12)], .035, h('#6a6f72'), 5, METAL, PARCA, .01); [g.boru([(-1.55, -.9 + i * .3, 0), (-1.55, -.9 + i * .3, .2)], .24 - .05 * i, TASK, 6, DUZ, PARCA, .12) for i in range(3)]; kfener(g, 0, -1.7, 2.2, .18, FEN)


@parca('tz_manti', 'tezgah', [(-.1, .25, 0, 'pisir')], True)
def _(g):      # taş ocakta buharlı hamur sepetleri
    cati_dam(g, 2.7, -.05, -1.75, 2.8, 2.3, KIRK, 5, AHK_); g.kutu((0, -.72, .42), (2.3, .62, .84), SIVA, TAS); [g.kutu((x, -1.05, .28), (.42, .06, .3), ISI, h('#ff7a2c'), FENER) for x in (-.6, .5)]
    for x, n in ((-.6, 3), (.5, 4)): [g.boru([(x, -.72, .84 + j * .16), (x, -.72, .98 + j * .16)], .32, h('#c7a56c'), 13, BEZ) or g.boru([(x, -.72, .97 + j * .16), (x, -.72, 1.0 + j * .16)], .345, h('#9a7a48'), 13, BEZ) for j in range(n)]; buhar_yeri(g, x, -.72, .9 + n * .16)
    g.kutu((0, -1.42, .95), (2.4, .4, .08), PARCA, AH, AHSAP); [g.boru([(s * 1.1, -1.42, 0), (s * 1.1, -1.42, .92)], .05, AHK_, 5, AHSAP) for s in (-1, 1)]; [bez(g, [(-1.25 + i * .62, -1.86, 2.2), (-.67 + i * .62, -1.86, 2.2)], [(-1.25 + i * .62, -1.88, 1.72), (-.67 + i * .62, -1.88, 1.72)], HAR, n=2, m=3, sark=0, alfa=(0, .75)) for i in range(4)]
    for i in range(3): x = -.7 + i * .7; g.silindir(x, -1.42, .99, 1.07, .12, h('#e6dcc6'), PARCA, 9, .14); g.silindir(x, -2.05, 0, .44, .2, TASK, PARCA, 8)
    kfener(g, -1.28, -1.6, 2.2, .18, h('#ff9d62')); kfener(g, 1.28, -1.6, 2.2, .18, h('#ff9d62'))


@parca('firin', 'duvar', [(-.1, 1.85, math.pi, 'pisir')])
def _(g):      # çömlek fırını
    n = 12
    for (r0, z0), (r1, z1) in zip(((.95, 0), (.98, .5), (.8, 1.0), (.42, 1.35)), ((.98, .5), (.8, 1.0), (.42, 1.35), (.2, 1.5))): g.boru([(-.1, -1.0, z0), (-.1, -1.0, z1)], r0, KIRK if z0 > .4 else TASK, n, TUGLA, PARCA, r1)
    g.boru([(-.1, -1.0, 1.45), (-.1, -1.0, 2.1)], .2, TASK, 8, TUGLA); buhar_yeri(g, -.1, -1.0, 2.15); g.kutu((-.1, -1.95, .34), (.52, .1, .52), PARCA, h('#17120f'), KARA); g.kutu((-.1, -1.98, .2), (.4, .08, .16), ISI, h('#ff6a22'), FENER); [kup(g, 1.15 + (i % 2) * .4, -.4 - (i // 2) * .5, 0, .19, .42, TOP_[i % 4]) for i in range(4)]


@parca('tas_yigin', 'duvar', [(.3, 1.6, math.pi, 'cekic')])
def _(g):      # kesme taş yığını, keski, takoz
    for i, (x, z, w) in enumerate(((-.85, 0, .8), (0, 0, .82), (.85, 0, .78), (-.45, .42, .8), (.42, .42, .8), (0, .84, .72))): g.kutu((x, -.45, z + .2), (w, .66, .39), BETON, kat_renk(TASA if i % 2 else TAS, g.r.uniform(.9, 1.06)), None, Matrix.Rotation(g.r.uniform(-.05, .05), 3, 'Z'))
    g.kutu((.3, -1.0, .2), (.5, .4, .4), BETON, TASK); g.boru([(1.4, -.3, 0), (1.32, -.06, 1.1)], .025, AH, 5, AHSAP); g.kutu((1.32, -.1, 1.12), (.28, .1, .1), PARCA, h('#6a6f72'), METAL)


@parca('odun', 'duvar')
def _(g):
    [g.boru([(s * .95, y, 0), (s * .95, y, 1.35)], .045, AHK_, 5, AHSAP) for s in (-1, 1) for y in (-.12, -.7)]
    for j in range(6): [g.boru([(-.8 + i * .2 + (j % 2) * .1, -.76, .1 + j * .19), (-.8 + i * .2 + (j % 2) * .1, -.06, .1 + j * .19)], .092, kat_renk(AH, g.r.uniform(.75, 1.2)), 6, AHSAP, PARCA, None, True) for i in range(8 if not g.uzak else 4)]
    cuval(g, 1.45, -.42, 0, .3, .55, h('#a48c62'), h('#d8c8a0'))


@parca('bank', 'duvar', [(-.4, .5, 0, 'otur'), (.4, .5, 0, 'otur')])
def _(g): g.kutu((0, -.48, .42), (1.9, .46, .12), BETON, TASA); [g.kutu((s * .65, -.46, .18), (.3, .36, .36), BETON, TASK) for s in (-1, 1)]; saksi(g, 1.3, -.4, 0, .26, .36, KIRK, 1)


@parca('kupler', 'duvar')
def _(g): kup(g, -.8, -.45, 0, .38, .95, TOP_[0]); kup(g, 0, -.4, 0, .32, .8, TOP_[2]); kup(g, -.4, -1.02, 0, .26, .6, TOP_[1], True); sandik(g, .85, -.42, 0, .75, .65, .5, .08, [h('#c9a45a'), h('#b07a3e')], AH); g.kutu((.85, -.42, .56), (.5, .4, .02), PARCA, HAR, BEZ)


@parca('sancak', 'asma')
def _(g): sancak(g, 0, 0, 0, 1.3, 3.0, KIZ_, 3)


@parca('biber', 'asma')
def _(g):
    g.boru([(-1.2, -.18, 0), (1.2, -.18, 0)], .045, AHK_, 6, AHSAP); [g.boru([(s * 1., -.18, 0), (s * 1., .05, .05)], .03, AHK_, 4) for s in (-1, 1)]
    for i in range(7): demet(g, -1.02 + i * .34, -.2, 0, ([h('#b3301f'), h('#cf4a28')], [h('#e3d3a6'), h('#cbb27e')], [h('#b3301f')])[i % 3], .75 + .12 * (i % 2), 14 if i % 3 != 1 else 9, .05 if i % 3 != 1 else .06, .06, 'biber' if i % 3 != 1 else 'top')


@parca('oyma', 'asma')
def _(g):      # taş oyma dükkân nişanı: demir halkada yuvarlak levha
    [g.boru([(0, .05, z), (0, -.9, z)], .035, h('#5b5a56'), 5) for z in (.0,)]; g.boru([(-.06, -.62, -.72), (.06, -.62, -.72)], .5, TASA, 18, DUZ, PARCA, None, True); g.boru([(-.075, -.62, -.72), (.075, -.62, -.72)], .4, TASK, 18, DUZ, PARCA, None, True); [g.boru([(0, -.62 + s * .3, -.3), (0, -.62 + s * .3, 0)], .02, h('#5b5a56'), 4) for s in (-1, 1)]
    for s in (-1, 1): k = [V((s * .08, -.62 + s * e * .26, -.72 + z * .26)) for e, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; g.yuz(k, PARCA, g.at(MUHUR, .5, 0, 1, .5), h('#e6d8bc'), (s, 0, 0))


@parca('fener_direk', 'direk')
def _(g):      # yontma taş fener kulesi
    g.kutu((0, 0, .15), (.62, .62, .3), BETON, TASK); g.kutu((0, 0, 1.0), (.3, .3, 1.5), BETON, TAS, None, Matrix.Rotation(.785, 3, 'Z')); g.kutu((0, 0, 1.8), (.6, .6, .12), BETON, TASA); g.kutu((0, 0, 2.12), (.36, .36, .5), ISI, FEN, DUZ); [g.kutu((sx * .2, sy * .2, 2.12), (.09, .09, .54), BETON, TASK) for sx in (-1, 1) for sy in (-1, 1)]
    g.boru([(0, 0, 2.38), (0, 0, 2.72)], .52, KIR, 4, AHSAP, PARCA, .1); g.boru([(0, 0, 2.7), (0, 0, 2.9)], .09, TASK, 6, DUZ, PARCA, .02); g.isik.append((0, 2.12, 0)) if not g.uzak and not g.kati else None


@parca('kaldirim', 'yol:kaldirim')
def _(g):
    x = -1.5
    while x < 1.45: w = min(g.r.uniform(.35, .8), 1.5 - x); b = g.r.uniform(.12, .24); g.kutu((x + w / 2, g.r.uniform(-.03, .03), b / 2 - .16), (w - .03, g.r.uniform(.3, .4), b + .32), BETON, kat_renk(TAS, g.r.uniform(.8, 1.05)), None, Matrix.Rotation(g.r.uniform(-.06, .06), 3, 'Z')); x += w


@parca('duvarcik', 'yol:cit')
def _(g):      # alçak kuru taş duvar
    for j in range(3):
        x = -1.28 + .1 * (j % 2)
        while x < 1.2: w = min(g.r.uniform(.3, .55), 1.3 - x); g.kutu((x + w / 2, g.r.uniform(-.02, .02), .12 + j * .24), (w - .02, .36 - .04 * j, .23), BETON, kat_renk(TASK if (j + int(x * 9)) % 2 else TAS, g.r.uniform(.85, 1.08))); x += w


@parca('tasci', 'avlu', [(-.3, 1.2, math.pi, 'cekic')])
def _(g):      # yontulan heykel başı, sehpa, moloz
    g.kutu((0, 0, .35), (1.3, 1.0, .7), BETON, TASK); g.boru([(0, 0, .7), (0, 0, 1.3)], .46, TASA, 9, DUZ, PARCA, .5); g.boru([(0, 0, 1.3), (0, 0, 1.75)], .5, TASA, 9, DUZ, PARCA, .2); g.kutu((0, -.47, 1.12), (.12, .14, .26), BETON, TAS); [g.kutu((s * .17, -.47, 1.27), (.16, .06, .05), PARCA, h('#4d4638'), DUZ) for s in (-1, 1)]
    [g.kutu((g.r.uniform(-1.3, 1.3), g.r.uniform(-1., 1.), .06), (g.r.uniform(.1, .28), g.r.uniform(.1, .24), .14), BETON, TAS, None, Matrix.Rotation(g.r.uniform(0, 3), 3, 'Z')) for _ in range(9)] if not g.uzak and not g.kati else None; kova(g, 1.0, -.7, 0, .18, .28, AHK_)


@parca('kuyu', 'avlu', [(.9, .75, 3.6, 'onar')])
def _(g):      # çıkrıklı taş kuyu
    g.boru([(0, 0, 0), (0, 0, .75)], .72, TAS, 12, TUGLA); g.boru([(0, 0, .72), (0, 0, .84)], .8, TASA, 12, DUZ); g.silindir(0, 0, .76, .85, .56, h('#2a3a42'), PARCA, 12); [g.boru([(s * .85, 0, 0), (s * .85, 0, 2.1)], .06, AHK_, 6, AHSAP) for s in (-1, 1)]; g.boru([(-.95, 0, 1.7), (1.1, 0, 1.7)], .06, AH, 7, AHSAP); g.boru([(-.2, 0, 1.7), (.2, 0, 1.7)], .11, h('#a99467'), 9, BEZ); g.boru([(1.1, 0, 1.7), (1.1, -.3, 1.7), (1.25, -.3, 1.7)], .025, h('#5b5a56'), 5); g.boru([(0, -.1, 1.66), (0, -.1, 1.15)], .012, h('#a99467'), 4); kova(g, 0, -.1, .88, .15, .26, AH)
    for s in (-1, 1): g.yuz([(-1.15, s * .75, 2.0), (1.15, s * .75, 2.0), (1.15, 0, 2.5), (-1.15, 0, 2.5)][::s], PARCA, g.at(AHSAP), KIR, (0, s, 1)); g.yuz([(-1.15, s * .75, 1.98), (1.15, s * .75, 1.98), (1.15, 0, 2.47), (-1.15, 0, 2.47)][::-s], PARCA, g.at(AHSAP), KIRK, (0, -s, -1))


@parca('ip', 'ip:ip')
def _(g):      # üçgen bezli halat
    n = 12; f = lambda t: V((t, 0, -4 * t * (1 - t))); [g.boru([f(i / n), f((i + 1) / n)], .025, h('#a08a5c'), 3 if g.uzak else 5) for i in range(n)]


@parca('yol_afis', 'ip:afis')
def _(g):
    if g.kati: return
    for i in range(9): x = -1.8 + i * .45; bez(g, [(x - .17, 0, .02 * abs(i - 4) ** 1.5), (x + .17, 0, .02 * abs(i - 4) ** 1.5)], [(x - .015, 0, -.62 + .02 * abs(i - 4) ** 1.5), (x + .015, 0, -.62 + .02 * abs(i - 4) ** 1.5)], (KIZ_, HAR, h('#e6dcc6'))[i % 3], n=1, m=2, sark=0, alfa=(0, .9))


if __name__ == '__main__': (onizle(sys.argv[-1]) if 'onizle' in sys.argv else cikar(.2))
