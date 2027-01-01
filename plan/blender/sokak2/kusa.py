"""Kusagakure sokakları: çayır ve mantar ülkesi: kütükte mantar, şifalı ot, hasır örgü, arı kovanı, çay kurutma."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sokak_kit import *
AH, AHA, AHK_ = h('#8b6b45'), h('#b08d5c'), h('#594530'); YE, YEA, YEK = h('#5e8a4a'), h('#8db35f'), h('#3f6238'); SAM, SAMK = h('#c9ae68'), h('#9b8248'); KREM, MOR_ = h('#ece3c6'), h('#7d5f8a'); BAM, BAMK = h('#8fa24f'), h('#66783a'); FEN = h('#ffe0a0'); MAN = [h('#b8563a'), h('#c9a26a'), h('#8a6a50'), h('#d8c9a0')]


def mantar(g, x, y, z, r, c, b=.12):
    if g.kati: return
    g.boru([(x, y, z), (x, y, z + b)], r * .32, KREM, 6, DUZ, PARCA, r * .25); g.boru([(x, y, z + b * .8), (x, y, z + b * .95), (x, y, z + b * .95 + r * .5)], r, c, 8, DUZ, PARCA, r * .3)


def saz_dam(g, w, y0, y1, z0, z1):      # saz çatı: kalın, uçları dökük
    cati_dam(g, w, y0, y1, z0, z1, SAM, 3, AHK_, BEZ, .22)
    if not g.uzak and not g.kati: [g.boru([(x, y1 + .02, z1 + .05), (x + g.r.uniform(-.03, .03), y1 - .05, z1 - g.r.uniform(.12, .24))], .035, kat_renk(SAMK, g.r.uniform(.85, 1.2)), 4, BEZ, PARCA, .01) for x in [(-w / 2 - .15) + i * .12 for i in range(int((w + .3) / .12))]]


@parca('tz_mantar', 'tezgah', [(0, .4, 0, 'sat')], True)
def _(g):
    saz_dam(g, 2.7, -.05, -1.65, 2.7, 2.2); tezgah(g, 2.4, .8, .7, -1.15, AH, YE)
    for i in range(4): sepet(g, -.9 + i * .6, -1.2, .74, .25, .14, h('#a98a55')); [mantar(g, -.9 + i * .6 + .12 * math.cos(j * 1.6), -1.2 + .11 * math.sin(j * 1.6), .85, .085 + .02 * (j % 2), MAN[(i + j % 2) % 4]) for j in range(4)] if not g.uzak else None
    mantar(g, 1.7, -1.0, 0, .36, MAN[0], .62); mantar(g, 1.45, -1.5, 0, .22, MAN[1], .36); [demet(g, -.8 + i * .4, -.4, 2.36, [YEK, YE], .4, 6, .035, .08, 'ot') for i in range(5)]; kfener(g, -1.28, -1.55, 2.08, .19, FEN, 'yuvar')


@parca('tz_sifali', 'tezgah', [(.1, .4, 0, 'sat')], True)
def _(g):      # otacı: çekmeceli dolap, kavanozlar, havan
    cati_bez(g, 2.6, 2.6, 2.2, -.1, -1.7, YE, sark=.15, dilim=6); tezgah(g, 2.3, .7, .82, -1.15, AH, KREM); g.kutu((0, -.18, 1.35), (2.2, .3, 1.3), PARCA, AH, AHSAP)
    if not g.uzak and not g.kati: [(g.kutu((-.88 + i * .35, -.34, .95 + j * .3), (.3, .03, .25), PARCA, AHA, AHSAP), g.kutu((-.88 + i * .35, -.37, .95 + j * .3), (.05, .03, .04), PARCA, AHK_, DUZ)) for i in range(6) for j in range(4)]
    for i in range(5): x = -.9 + i * .36; g.boru([(x, -1.05, .86), (x, -1.05, 1.08)], .09, (h('#9cc0b0'), h('#c8b27a'), h('#a98ab0'))[i % 3], 9, DUZ); g.boru([(x, -1.05, 1.08), (x, -1.05, 1.12)], .095, AHK_, 9)
    g.boru([(.95, -1.2, .86), (.95, -1.2, 1.0)], .1, h('#8f8c84'), 9, DUZ, PARCA, .15); g.boru([(.95, -1.2, .95), (1.05, -1.28, 1.2)], .028, h('#a5a29a'), 6); [demet(g, -1.1 + i * .44, -1.6, 2.2, [[YEA, YE], [MOR_, YE], [SAM, YEK]][i % 3], .36, 7, .035, .05, 'ot') for i in range(6)]; kfener(g, 1.3, -1.78, 2.14, .16, FEN)


@parca('tz_cay', 'tezgah', [(-.1, .3, 0, 'pisir')], True)
def _(g):
    saz_dam(g, 2.5, -.05, -1.5, 2.65, 2.2); tezgah(g, 2.2, .55, .92, -1.15, AHA); g.kutu((-.45, -.5, .36), (.7, .5, .72), SIVA, h('#8d897a')); kazan(g, -.45, -.5, .72, .24, h('#4c4f4a'), h('#8a9a4a')); g.kutu((-.45, -.77, .26), (.34, .05, .22), ISI, h('#ff7a2c'), FENER)
    [sepet(g, .3 + i * .42, -1.15, .95, .17, .1, h('#a98a55'), [YEK, YE]) for i in range(2)]; [g.boru([(-.85 + i * .2, -1.2, .95), (-.85 + i * .2, -1.2, 1.04)], .055, h('#d8e0c0'), 8, DUZ, PARCA, .065) for i in range(4)]; [g.boru([(x, -1.9, 0), (x, -1.9, .42)], .19, AH, 8, AHSAP) for x in (-.7, 0, .7)]; kfener(g, 1.2, -1.42, 2.08, .2, h('#ffbf7a'), 'yuvar')


@parca('kutuk', 'duvar', [(.1, 1.35, math.pi, 'onar')])
def _(g):      # duvara yaslı mantar kütükleri
    for i in range(6): x = -1.1 + i * .42; g.boru([(x, -.75, 0), (x + .04, -.1, 1.3 + .1 * (i % 2))], .11, kat_renk(AHK_, g.r.uniform(.9, 1.3)), 7, AHSAP, PARCA, .1, True); [mantar(g, x + .05 * (-1) ** j, -.78 + .5 * t, 1.25 * t + .03, .075, MAN[(i + j) % 4], .05) for j, t in enumerate((.2, .42, .6, .82))] if not g.uzak else None
    kova(g, 1.5, -.5, 0, .19, .3, AH)


@parca('sepetler', 'duvar', [(1.35, 1.1, .9, 'onar')])
def _(g): sepet(g, -.8, -.42, 0, .36, .6, h('#a98a55')); sepet(g, -.05, -.38, 0, .3, .42, h('#bfa066'), [YEA, h('#c4722f')]); sepet(g, -.45, -.95, 0, .24, .3, h('#a98a55'), [MAN[1]]); [g.boru([(.6 + i * .09, -.3 - .03 * i, 0), (.55 + i * .09, -.05, 1.7 - .06 * i)], .025, BAM, 5, DUZ) for i in range(5)]


@parca('saksilar', 'duvar')
def _(g): [saksi(g, x, y, 0, r, b, h('#a86a48'), t) for x, y, r, b, t in ((-.9, -.4, .28, .4, 0), (-.25, -.36, .24, .34, 1), (.35, -.42, .3, .44, 0), (-.55, -.9, .2, .28, 1), (.9, -.38, .22, .3, 1))]; g.kutu((0, -.18, .75), (1.9, .26, .05), PARCA, AHA, AHSAP); [saksi(g, -.7 + i * .47, -.18, .78, .12, .18, KREM, i % 2) for i in range(4)]; [g.kutu((s * .85, -.18, .37), (.06, .22, .74), PARCA, AHK_, AHSAP) for s in (-1, 1)]


@parca('bank', 'duvar', [(-.4, .5, 0, 'otur'), (.4, .5, 0, 'otur')])
def _(g): g.boru([(-.95, -.48, .36), (.95, -.48, .36)], .2, AH, 9, AHSAP, PARCA, None, True); g.kutu((0, -.48, .52), (1.8, .36, .05), PARCA, AHA, AHSAP); [g.boru([(s * .65, -.68, .1), (s * .65, -.28, .1)], .12, AHK_, 7, AHSAP, PARCA, None, True) for s in (-1, 1)]; mantar(g, 1.25, -.4, 0, .16, MAN[0], .22)


@parca('sancak', 'asma')
def _(g): sancak(g, 0, 0, 0, 1.3, 2.9, YEK, 3)


@parca('ot_dizi', 'asma')
def _(g): g.boru([(-1.2, -.2, 0), (1.2, -.2, 0)], .045, BAM, 6); [g.boru([(s * 1., -.2, 0), (s * 1., .05, .04)], .03, AHK_, 4) for s in (-1, 1)]; [demet(g, -1.0 + i * .33, -.2, 0, [[YE, YEA], [MOR_, YE], [SAM, SAMK], [YEK, YE]][i % 4], .55 + .1 * (i % 2), 8, .045, .06, 'ot') for i in range(7)]


@parca('asma_saksi', 'asma')
def _(g):      # duvarda sarkan bitkili raf
    g.kutu((0, -.22, -.02), (1.7, .4, .06), PARCA, AH, AHSAP); [g.boru([(s * .7, -.38, -.05), (s * .7, .03, -.4)], .03, AHK_, 5, AHSAP) for s in (-1, 1)]; [saksi(g, -.55 + i * .55, -.22, .01, .16, .22, h('#a86a48'), i % 2) for i in range(3)]
    if not g.uzak: [g.boru([(x, -.42, .1), (x + .05, -.5, -.3), (x - .03, -.46, -.3 - L)], .02, YE, 4, DUZ) or [g.yuz([(x + e * .02, -.5, -z), (x + e * .14, -.52, -z - .04), (x + e * .1, -.5, -z - .13)], PARCA, g.at(DUZ)[:3], (YE, YEA)[int(z * 10) % 2], (0, -1, 0)) for z in (.2, .34, .48, .62) for e in (-1, 1)] for x, L in ((-.6, .5), (-.1, .7), (.5, .4))]


@parca('fener_direk', 'direk')
def _(g):      # bambu direk, mantar şapkalı fener
    g.boru([(0, 0, 0), (0, 0, 2.9)], .07, BAM, 7, DUZ); [g.boru([(0, 0, z), (0, 0, z + .04)], .085, BAMK, 7) for z in (.5, 1.2, 1.9, 2.6)] if not g.uzak else None; g.boru([(0, 0, 2.75), (0, -.65, 2.95)], .035, BAM, 6); g.boru([(0, -.6, 2.78), (0, -.6, 3.05)], .36, MAN[0], 10, DUZ, PARCA, .08); kfener(g, 0, -.6, 2.9, .2, FEN, 'yuvar', 3, .1, 12, AHK_, True)


@parca('kenar', 'yol:kaldirim')
def _(g):      # yol kenarı: yatık kütük + ot tutamları
    g.boru([(-1.5, 0, .05), (1.5, 0, .05)], .12, AH, 7, AHSAP, PARCA, None, True)
    if not g.uzak: [[g.boru([(x, y, 0), (x + .1 * math.cos(a), y + .1 * math.sin(a), .3)], .022, (YE, YEA)[int(a) % 2], 3, DUZ, PARCA, .003) for a in (0, 1.3, 2.6, 3.9, 5.2)] for x, y in ((-1.2, .16), (-.3, -.15), (.5, .17), (1.25, -.14))]


@parca('cit', 'yol:cit')
def _(g):      # örme dal çit
    [g.boru([(-1.25 + i * .5, 0, -.15), (-1.25 + i * .5, 0, 1.0)], .045, AHK_, 5, AHSAP) for i in range(6)]
    for j in range(6 if not g.uzak else 3): z = .18 + j * (.13 if not g.uzak else .28); g.boru([(-1.32 + i * .25, .05 * (-1) ** ((i // 2) + j), z) for i in range(11)], .038 if not g.uzak else .1, kat_renk(SAMK, g.r.uniform(.85, 1.15)), 4, AHSAP)


@parca('cay_kurut', 'avlu', [(.3, 1.1, math.pi, 'onar')])
def _(g):      # hasır üstünde kuruyan çay ve mantar
    for x, z, c in ((-.95, .62, YEK), (.95, .62, MAN[1])): g.kutu((x, 0, z), (1.6, 1.2, .05), PARCA, SAM, BEZ, Matrix.Rotation(.12, 3, 'X')); [g.boru([(x + sx * .7, sy * .5, 0), (x + sx * .7, sy * .5, z)], .035, AHK_, 5, AHSAP) for sx in (-1, 1) for sy in (-1, 1)]; g.kutu((x, 0, z + .04), (1.4, 1.0, .04), PARCA, c, MOLOZ, Matrix.Rotation(.12, 3, 'X'))
    sepet(g, 0, -.85, 0, .28, .35, h('#a98a55'), [YEK, YE])


@parca('kovan', 'avlu', [(0, 1.35, math.pi, 'onar')])
def _(g):      # saz arı kovanları
    g.kutu((0, 0, .5), (2.3, .7, .07), PARCA, AH, AHSAP); [g.kutu((sx * 1., sy * .28, .24), (.09, .09, .5), PARCA, AHK_, AHSAP) for sx in (-1, 1) for sy in (-1, 1)]
    for i in range(3):
        x = -.75 + i * .75
        for (z0, r0), (z1, r1) in zip(((0, .27), (.14, .3), (.3, .27), (.44, .18)), ((.14, .3), (.3, .27), (.44, .18), (.54, .05))): g.boru([(x, 0, .54 + z0), (x, 0, .54 + z1)], r0, kat_renk(SAM, 1 - .08 * (int(z0 * 10) % 2)), 11, BEZ, PARCA, r1)
        g.kutu((x, -.29, .6), (.1, .04, .07), PARCA, h('#2a221a'), KARA)


@parca('ip', 'ip:ip')
def _(g):
    n = 12; f = lambda t: V((t, 0, -4 * t * (1 - t))); [g.boru([f(i / n), f((i + 1) / n)], .022, YEK, 3 if g.uzak else 4) for i in range(n)]


@parca('yol_cicek', 'ip:afis')
def _(g):      # sokağı aşan ot ve çiçek demetleri, arasında fener
    [demet(g, -2. + i * .5, 0, .008 * abs(i - 4) ** 2, [[YE, YEA], [MOR_, YEA], [h('#d8b24e'), YE]][i % 3], .42, 9, .05, .03, 'ot') for i in range(9)]; kfener(g, -.25, 0, 0, .17, FEN, 'yuvar', 3, .3, iki=True)


if __name__ == '__main__': (onizle(sys.argv[-1]) if 'onizle' in sys.argv else cikar(.2))
