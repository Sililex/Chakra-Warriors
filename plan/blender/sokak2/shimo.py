"""Shimogakure sokakları: karlı köy: ateş varilleri, kurutulan post, füme balık, kızak, kürek, kürk, buz bloğu, buğulu kazan."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sokak_kit import *
AH, AHA, AHK_ = h('#75594a'), h('#9c7c62'), h('#483830'); KAR, KARG = h('#e8f0f5'), h('#c3d3de'); LAC, KIZ_, KREM = h('#3d5878'), h('#a5413c'), h('#e6ddca'); POST = [h('#9a7656'), h('#c4b196'), h('#6d5546')]; TAS, TASK = h('#93a0a8'), h('#69757f'); BUZ = h('#a9d8ea'); FEN = h('#ffc27a'); KOR = h('#ff742c'); DEM = h('#4c545c')


def kar_ort(g, x, y, z, w, d, b=.1):      # üstte biriken kar: kenarları yuvarlak yastık
    if g.kati: return
    n = 4 if not g.uzak else 2
    for i in range(n): u = -w / 2 + w * (i + .5) / n; r = g.r.uniform(.75, 1.15); g.boru([(x + u, y, z - .02), (x + u, y, z + b * r * .6), (x + u, y, z + b * r)], max(w / n, d) * .62, KAR if i % 2 else KARG, 8, DUZ, PARCA, max(w / n, d) * .34, True)


def kar_dam(g, w, y0, y1, z0, z1, kap=.72, b=.11):      # damın üstünde yatan kar: eğimi izler, alt kenarı dalgalı ve kalın
    if g.kati: return
    W = w / 2 + .14; n = 10 if not g.uzak else 3; f = lambda t, d: (y1 + (y0 - y1) * t, z1 + (z0 - z1) * t + d); a = [kap + (.13 * math.sin(i * 1.9 + w * 7) + .05 * math.sin(i * 4.3) if not g.uzak else 0) for i in range(n + 1)]
    for i in range(n):
        x0, x1 = -W + 2 * W * i / n, -W + 2 * W * (i + 1) / n; k0, k1 = (.35 if i == 0 else 1), (.35 if i == n - 1 else 1); q = lambda x, t, d: (x, *f(t, d))
        g.yuz([q(x0, a[i] - .1, .05 + b * k0), q(x1, a[i + 1] - .1, .05 + b * k1), q(x1, 0, .05 + b * k1), q(x0, 0, .05 + b * k0)], PARCA, g.at(DUZ), KAR, (0, -.3, 1)); g.yuz([q(x0, a[i], .06), q(x1, a[i + 1], .06), q(x1, a[i + 1] - .1, .05 + b * k1), q(x0, a[i] - .1, .05 + b * k0)], PARCA, g.at(DUZ), KARG, (0, -1, .3)); g.yuz([q(x0, 0, .05 + b * k0), q(x1, 0, .05 + b * k1), q(x1, 0, 0), q(x0, 0, 0)], PARCA, g.at(DUZ), KARG, (0, 1, 0))


def post(g, x0, x1, z0, z1, y, c):      # gerili hayvan postu: dört köşeli çerçevede
    m, zt = (x0 + x1) / 2, (z0 + z1) / 2; k = [(-.36, .5), (-.12, .4), (.12, .4), (.36, .5), (.3, .12), (.32, -.12), (.4, -.46), (.13, -.36), (0, -.5), (-.13, -.36), (-.4, -.46), (-.32, -.12), (-.3, .12)]; P_ = [V((m + a * (x1 - x0), y, zt + b * (z1 - z0))) for a, b in k]; o = V((m, y - .03, zt))
    for a, b in zip(P_, P_[1:] + P_[:1]): g.yuz([o, a, b], PARCA, g.at(DUZ)[:3], kat_renk(c, g.r.uniform(.9, 1.1)), (0, -1, 0)); g.yuz([o, b, a], PARCA, g.at(DUZ)[:3], kat_renk(c, .7), (0, 1, 0))
    if not g.uzak and not g.kati: [g.boru([P_[i], (sx, y, sz)], .009, KREM, 3) for i, sx, sz in ((0, x0, z1), (3, x1, z1), (6, x1, z0), (10, x0, z0), (4, x1, zt), (12, x0, zt))]


def kor(g, x, y, z, r):      # yanan kor: ortak duman sisteminden buhar + parlayan taş
    g.boru([(x, y, z), (x, y, z + .06)], r, KOR, 9, FENER, ISI, r * .8, True)
    if not g.uzak and not g.kati: [g.boru([(x + r * .5 * math.cos(a), y + r * .5 * math.sin(a), z), (x + r * .15 * math.cos(a + 1), y + r * .15 * math.sin(a + 1), z + .22)], .035, AHK_, 5, AHSAP) for a in (0, 1.6, 3.1, 4.6)]
    buhar_yeri(g, x, y, z + .25)


@parca('tz_kurk', 'tezgah', [(.1, .42, 0, 'sat')], True)
def _(g):      # kürk, eldiven, yün
    cati_dam(g, 2.8, -.05, -1.7, 2.75, 2.2, AH, 4, AHK_); kar_dam(g, 2.8, -1.7, -.05, 2.2, 2.75); tezgah(g, 2.4, .8, .72, -1.15, AHA, LAC)
    for i in range(4): x = -.95 + i * .6; [g.boru([(x - .22, -1.3 + .3 * (j % 2), .8 + j * .09), (x + .22, -1.3 + .3 * (j % 2), .8 + j * .09)], .08, POST[(i + j) % 3], 8, BEZ, PARCA, None, True) for j in range(3 if i % 2 else 2)]
    [post(g, -1.15 + i * .8, -.45 + i * .8, 1.15, 2.2, -.12, POST[i]) for i in range(3)]; [top(g, V((1.65, -1.2 + i * .32, .16 + .22 * (i == 1))), .17, (KIZ_, KREM, LAC)[i], 8) for i in range(3)]; kfener(g, -1.32, -1.78, 2.12, .19, FEN); kfener(g, 1.32, -1.78, 2.12, .19, FEN)


@parca('tz_kazan', 'tezgah', [(-.1, .28, 0, 'pisir')], True)
def _(g):      # iki kazan sıcak çorba, önünde tabure
    cati_bez(g, 2.7, 2.65, 2.2, -.1, -1.7, KIZ_, sark=.1, dilim=6); kar_dam(g, 2.7, -1.7, -.1, 2.2, 2.65, .4, .08); g.kutu((0, -.75, .38), (2.1, .66, .76), BETON, TASK); [g.kutu((x, -1.1, .26), (.42, .06, .28), ISI, KOR, FENER) for x in (-.55, .55)]; kazan(g, -.55, -.75, .76, .32, DEM, h('#c0843e')); kazan(g, .55, -.75, .76, .32, DEM, h('#e0d4ae'))
    g.kutu((0, -1.45, .95), (2.4, .4, .08), PARCA, AHA, AHSAP); [g.boru([(s * 1.1, -1.45, 0), (s * 1.1, -1.45, .92)], .05, AHK_, 5, AHSAP) for s in (-1, 1)]; [g.silindir(-.8 + i * .4, -1.45, .99, 1.08, .1, (KREM, LAC)[i % 2], PARCA, 9, .13) for i in range(5)]
    for x in (-.7, 0, .7): g.boru([(x, -2.05, 0), (x, -2.05, .42)], .19, AH, 8, AHSAP); g.boru([(x, -2.05, .42), (x, -2.05, .5)], .21, POST[1], 9, BEZ, PARCA, None, True)
    kfener(g, -1.26, -1.8, 2.15, .2, h('#ff9d62')); kfener(g, 1.26, -1.8, 2.15, .2, h('#ff9d62'))


@parca('tz_fume', 'tezgah', [(0, .45, 0, 'sat')], True)
def _(g):      # füme balık ve peynir tekerleri
    cati_dam(g, 2.6, -.05, -1.6, 2.7, 2.2, LAC, 4, AHK_); kar_dam(g, 2.6, -1.6, -.05, 2.2, 2.7, .62); tezgah(g, 2.3, .75, .74, -1.12, AH, KREM); g.boru([(-1.2, -.5, 2.2), (1.2, -.5, 2.2)], .03, AHK_, 5)
    if not g.uzak and not g.kati:
        for i in range(8): x = -1.05 + i * .3; g.boru([(x, -.5, 2.2), (x, -.5, 2.08)], .007, KREM, 3); balik(g, (x, -.5, 1.88), .4, (h('#b0763c'), h('#8f5a34'))[i % 2], 1.57, 1.57)
    [g.boru([(-.85 + (i % 2) * .4, -1.15, .8 + (i // 2) * .15), (-.85 + (i % 2) * .4, -1.15, .94 + (i // 2) * .15)], .19 - .02 * (i // 2), (h('#dcb860'), h('#e8d49a'))[i % 2], 12, DUZ, PARCA, None, True) for i in range(4)]; [balik(g, (.3 + i * .22, -1.15, .84), .42, h('#a96c3a'), 1.4, 0.) for i in range(4)]; kfener(g, 1.28, -1.65, 2.1, .18, FEN)


@parca('ates_varil', 'duvar', [(-.75, 1.15, 2.2, 'onar'), (.8, 1.2, -2.3, 'onar')])
def _(g):      # delikli ateş varili, iki yanında kütük oturak: insanlar ellerini ısıtır
    g.boru([(0, -.85, 0), (0, -.85, .78)], .34, DEM, 12, METAL, PARCA, .36); [g.boru([(0, -.85, z), (0, -.85, z + .05)], .375, h('#6d5548'), 12, METAL) for z in (.1, .4, .72)]
    if not g.uzak and not g.kati: [g.kutu((.345 * math.sin(a), -.85 - .345 * math.cos(a), .27), (.1, .1, .16), ISI, KOR, DUZ, Matrix.Rotation(a, 3, 'Z')) for a in (-1.2, -.4, .4, 1.2)]
    kor(g, 0, -.85, .74, .3); [g.boru([(s * 1.05, -.42, 0), (s * 1.05, -.42, .4)], .2, AH, 8, AHSAP, PARCA, None, True) for s in (-1, 1)]; g.isik.append((0, 1.1, .85)) if not g.uzak and not g.kati else None


@parca('odun', 'duvar')
def _(g):      # karla örtülü odun istifi, balta kütüğü
    [g.boru([(s * .95, y, 0), (s * .95, y, 1.25)], .045, AHK_, 5, AHSAP) for s in (-1, 1) for y in (-.12, -.68)]
    for j in range(5): [g.boru([(-.8 + i * .2 + (j % 2) * .1, -.74, .1 + j * .19), (-.8 + i * .2 + (j % 2) * .1, -.06, .1 + j * .19)], .092, kat_renk(AH, g.r.uniform(.8, 1.25)), 6, AHSAP, PARCA, None, True) for i in range(8 if not g.uzak else 4)]
    kar_ort(g, 0, -.4, 1.04, 1.9, .5, .16); g.boru([(1.5, -.6, 0), (1.5, -.6, .42)], .24, AHA, 9, AHSAP, PARCA, None, True); g.boru([(1.5, -.6, .45), (1.75, -.75, .95)], .022, AHK_, 5); g.kutu((1.52, -.61, .5), (.06, .2, .16), PARCA, DEM, METAL)


@parca('kizak', 'duvar', [(1.55, 1.2, 1.1, 'supur')])
def _(g):      # yük kızağı: çuval, sandık
    [g.boru([(-1.2, y, .06), (.9, y, .06), (1.15, y, .16), (1.25, y, .42)], .04, AHA, 5, AHSAP) for y in (-.3, -.9)]; [g.boru([(x, y, .06), (x, y, .3)], .03, AHK_, 4) for x in (-.9, -.1, .7) for y in (-.3, -.9)]; g.kutu((-.1, -.6, .32), (2.1, .76, .06), PARCA, AH, AHSAP); sandik(g, -.65, -.6, .35, .7, .6, .45, .0, None, AHA) if 0 else g.kutu((-.65, -.6, .58), (.7, .6, .45), PARCA, AHA, AHSAP); cuval(g, .1, -.55, .35, .27, .5, h('#a48c62'), h('#d8c8a0')); cuval(g, .6, -.65, .35, .25, .45, h('#8f8f86'), KREM); kar_ort(g, -.65, -.6, .81, .7, .5, .09); g.boru([(1.25, -.3, .42), (1.7, -.6, .1), (1.25, -.9, .42)], .018, KREM, 4)


@parca('kar_yigin', 'duvar')
def _(g):      # kapı kenarına kürenmiş kar, kürekler, kova
    [g.boru([(x, y, -.05), (x, y, b * .55), (x, y, b)], r, c, 9, DUZ, PARCA, r * .35, True) for x, y, r, b, c in ((-.7, -.42, .62, .5, KAR), (.1, -.38, .5, .38, KARG), (-.2, -.85, .42, .26, KAR))]; [g.boru([(.85 + i * .22, -.32, 0), (.82 + i * .2, -.06, 1.35)], .022, AHA, 5) for i in range(2)]; [g.kutu((.82 + i * .2, -.08, 1.42), (.2, .04, .3), PARCA, (AH, DEM)[i], AHSAP) for i in range(2)]; kova(g, 1.35, -.45, 0, .17, .28, AH)


@parca('bank', 'duvar', [(-.4, .5, 0, 'otur'), (.4, .5, 0, 'otur')])
def _(g): g.kutu((0, -.48, .43), (1.9, .46, .08), PARCA, AHA, AHSAP); g.kutu((-.1, -.48, .49), (1.4, .42, .05), PARCA, POST[1], BEZ); [g.kutu((s * .7, -.46, .2), (.1, .4, .4), PARCA, AHK_, AHSAP) for s in (-1, 1)]; kar_ort(g, 1.3, -.4, 0, .5, .4, .2)


@parca('sancak', 'asma')
def _(g): sancak(g, 0, 0, 0, 1.3, 2.9, LAC, 3)


@parca('post_asma', 'asma')
def _(g): g.boru([(-1.25, -.16, 0), (1.25, -.16, 0)], .045, AHK_, 6, AHSAP); [g.boru([(s * 1.1, -.16, 0), (s * 1.1, .05, .03)], .03, AHK_, 4) for s in (-1, 1)]; [post(g, -1.15 + i * .8, -.45 + i * .8, -1.05, -.04, -.17, POST[i]) for i in range(3)]


@parca('sarkit', 'asma')
def _(g):      # saçaktan sarkan buz sarkıtları, üstünde kar
    g.kutu((0, -.16, .02), (2.3, .34, .07), PARCA, AHK_, AHSAP); [kar_ort(g, x, -.16, .05, .8, .3, .12) for x in (-.75, .0, .75)]
    if not g.uzak: [g.boru([(-1.05 + i * .175, -.28, 0), (-1.05 + i * .175, -.28, -g.r.uniform(.22, .75))], .045, BUZ, 5, DUZ, PARCA, .004) for i in range(13)]


@parca('fener_direk', 'direk')
def _(g):      # kalın kütük direk, kar külahlı fener
    g.boru([(0, 0, 0), (0, 0, 2.75)], .1, AHK_, 7, AHSAP); g.boru([(0, 0, 0), (0, 0, .22)], .3, KAR, 9, DUZ, PARCA, .16, True); g.kutu((0, -.35, 2.65), (.1, .9, .1), PARCA, AH, AHSAP); g.boru([(0, 0, 2.1), (0, -.55, 2.6)], .035, AHK_, 5); kar_ort(g, 0, -.3, 2.7, .3, .4, .1); kfener(g, 0, -.68, 2.6, .22, FEN, 'yuvar', 3, .1, 12, AHK_, True)


@parca('kaldirim', 'yol:kaldirim')
def _(g):      # yol kenarına kürenmiş alçak kar seti + taş
    x = -1.5
    while x < 1.45: w = min(g.r.uniform(.5, .9), 1.5 - x); b = g.r.uniform(.1, .17); g.kutu((x + w / 2, 0, b / 2 - .16), (w - .03, .34, b + .32), BETON, kat_renk(TAS, g.r.uniform(.8, 1.0))); g.boru([(x + .02, .06, b), (x + w - .02, .06, b)], .1 + .05 * g.r.random(), KAR if g.r.random() < .6 else KARG, 6, DUZ, PARCA, None, True) if g.r.random() < .8 else None; x += w


@parca('cit', 'yol:cit')
def _(g): [g.boru([(x, 0, -.2), (x, 0, 1.0)], .07, AHK_, 6, AHSAP) for x in (-1.2, 0, 1.2)]; [g.boru([(-1.35, 0, z), (1.35, 0, z + .03)], .05, AH, 6, AHSAP) for z in (.42, .8)]; [kar_ort(g, x, 0, .84, 1.1, .1, .07) for x in (-.6, .6)]; [g.boru([(x, 0, .98), (x, 0, 1.06)], .1, KAR, 7, DUZ, PARCA, .04, True) for x in (-1.2, 0, 1.2)]


@parca('post_sehpa', 'avlu', [(.2, 1.05, math.pi, 'onar')])
def _(g):      # iki büyük çerçevede gerilen post
    for x, c in ((-.95, POST[0]), (.95, POST[1])): [g.boru([(x + s * .75, 0, 0), (x + s * .75, 0, 1.9)], .05, AHK_, 5, AHSAP) for s in (-1, 1)]; [g.boru([(x - .85, 0, z), (x + .85, 0, z)], .045, AH, 5, AHSAP) for z in (.35, 1.8)]; post(g, x - .75, x + .75, .36, 1.8, 0, c)
    sepet(g, 0, -.75, 0, .28, .35, h('#a98a55'), [POST[1], POST[2]])


@parca('fume_kulube', 'avlu', [(1.25, .9, 2.5, 'pisir')])
def _(g):      # küçük füme kulübesi
    g.kutu((0, 0, .85), (1.5, 1.2, 1.7), PARCA, AHK_, AHSAP); g.kutu((0, -.62, .8), (.7, .06, 1.35), PARCA, h('#1d1714'), KARA); g.kutu((0, -.64, .2), (.5, .06, .22), ISI, KOR, FENER); [balik(g, (-.2 + i * .2, -.68, 1.12), .34, h('#a96c3a'), 1.57, 1.57) for i in range(3)] if not g.uzak and not g.kati else None
    for s in (-1, 1): g.yuz([(-.95, s * .85, 1.6), (.95, s * .85, 1.6), (.95, 0, 2.25), (-.95, 0, 2.25)], PARCA, g.at(DUZ), KAR, (0, s, 1)); g.yuz([(-.95, s * .85, 1.55), (.95, s * .85, 1.55), (.95, 0, 2.2), (-.95, 0, 2.2)], PARCA, g.at(AHSAP), AHK_, (0, -s, -1))
    g.kutu((.4, .2, 2.25), (.26, .26, .6), BETON, TASK); buhar_yeri(g, .4, .2, 2.6); buhar_yeri(g, 0, -.7, 1.5)


@parca('ip', 'ip:ip')
def _(g):
    n = 12; f = lambda t: V((t, 0, -4 * t * (1 - t))); [g.boru([f(i / n), f((i + 1) / n)], .025, AHK_, 3 if g.uzak else 4) for i in range(n)]


@parca('yol_fener', 'ip:afis')
def _(g):
    for i, x in enumerate((-2.0, -1., 0, 1., 2.0)): kfener(g, x, 0, .02 * abs(x) ** 2, .17, (FEN, KREM)[i % 2], 'yuvar', 3, iki=True) if i % 2 == 0 else bez(g, [(x - .22, 0, 0), (x + .22, 0, 0)], [(x - .02, 0, -.6), (x + .02, 0, -.6)], (LAC, KIZ_)[i // 2], n=1, m=2, sark=0, alfa=(0, .9))


if __name__ == '__main__': (onizle(sys.argv[-1]) if 'onizle' in sys.argv else cikar(.2))
