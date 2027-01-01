"""Kumogakure sokakları: bulut içinde yüksek teraslar: rüzgârgülü, uçurtma, bakır, camgöbeği / kiremit bez, rüzgâr torbası, telsiz direği, teras saksısı."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sokak_kit import *
AH, AHA, AHK_ = h('#8a5f3f'), h('#b08a62'), h('#57402f'); CAM_, TURN, KREM, MAV, YESM = h('#4f9a8c'), h('#c9742f'), h('#ece6d4'), h('#2f5aa0'), h('#3f7768'); BAK, BAKK = h('#b87443'), h('#7f4d30'); TAS, TASK = h('#b0ab9b'), h('#7d7a70'); DEM = h('#5d6468'); FEN = h('#ffe3a8'); SAR = h('#e2b64a'); KIZ_ = h('#b8463a')


def gul(g, x, y, z, r, C_, n=8):      # rüzgârgülü: kıvrık kanatlar (öne bakar)
    if g.kati: return
    for i in range(n if not g.uzak else 4): a, b = i * 6.283 / n, (i + .62) * 6.283 / n; Q = [(x, y - .02, z), (x + r * math.cos(a), y - .02, z + r * math.sin(a)), (x + r * .72 * math.cos(b), y - .1, z + r * .72 * math.sin(b))]; g.yuz(Q, PARCA, g.at(DUZ)[:3], C_[i % len(C_)], (0, -1, 0)); g.yuz(Q[::-1], PARCA, g.at(DUZ)[:3], kat_renk(C_[i % len(C_)], .75), (0, 1, 0))
    g.boru([(x, y - .12, z), (x, y, z)], r * .12, BAK, 7, METAL, PARCA, None, True)


def torba(g, x, y, z, L, c, yon=1):      # rüzgâr torbası
    if g.kati or g.uzak: return
    i0 = len(g.f)
    for i in range(5): t0, t1 = i / 5, (i + 1) / 5; f = lambda t: V((x + yon * L * t, y, z - .28 * L * t * t)); g.boru([f(t0), f(t1)], .12 - .06 * t0, (c, KREM)[i % 2], 8, BEZ, PARCA, .12 - .06 * t1)
    sallan(g, i0, z, .8)


@parca('tz_uzgul', 'tezgah', [(0, .45, 0, 'sat')], True)
def _(g):      # rüzgârgülü ve uçurtma
    cati_bez(g, 2.7, 2.7, 2.25, -.1, -1.7, CAM_, sark=.15, dilim=7); tezgah(g, 2.4, .65, .78, -1.1, AHA, KREM); C_ = [[KIZ_, KREM], [MAV, SAR], [CAM_, KREM], [TURN, KREM]]; [(g.boru([(-1.0 + i * .33, -1.2, .8), (-1.0 + i * .33, -1.2, 1.2 + .16 * (i % 2))], .013, AHK_, 4), gul(g, -1.0 + i * .33, -1.22, 1.22 + .16 * (i % 2), .17, C_[i % 4])) for i in range(7)]
    for x, c, d in ((-.75, KIZ_, SAR), (.1, MAV, KREM), (.9, TURN, CAM_)): K = [(x, -.16, 2.25), (x + .36, -.16, 1.85), (x, -.16, 1.2), (x - .36, -.16, 1.85)]; o = (x, -.18, 1.85); [g.yuz([o, K[i], K[(i + 1) % 4]], PARCA, g.at(BEZ)[:3], (c, d)[i % 2], (0, -1, 0)) for i in range(4)]; g.boru([(x, -.15, 1.2), (x + .06, -.15, .95), (x - .04, -.15, .7)], .014, KREM, 3)
    kfener(g, -1.28, -1.8, 2.18, .18, FEN, 'yuvar'); kfener(g, 1.28, -1.8, 2.18, .18, FEN, 'yuvar')


@parca('tz_bakir', 'tezgah', [(.1, .42, 0, 'cekic')], True)
def _(g):      # bakırcı
    cati_dam(g, 2.7, -.05, -1.65, 2.75, 2.25, TURN, 5, AHK_); tezgah(g, 2.4, .75, .78, -1.12, AH, YESM)
    for i in range(5): x = -.95 + i * .47; r = .13 + .03 * (i % 2); g.boru([(x, -1.15, .84), (x, -1.15, .84 + r * 1.2), (x, -1.15, .84 + r * 2)], r, (BAK, SAR, BAK, BAKK, BAK)[i], 11, METAL, PARCA, r * .45); g.boru([(x, -1.15, .84 + r * 2), (x, -1.15, .84 + r * 2.25)], r * .6, BAKK, 9, METAL)
    [(g.boru([(-1.0 + i * .5, -.3, 2.38), (-1.0 + i * .5, -.3, 2.12)], .008, DEM, 3), g.boru([(-1.0 + i * .5, -.3, 1.9 - .06 * (i % 2)), (-1.0 + i * .5, -.36, 1.9 - .06 * (i % 2))], .2, (BAK, BAKK)[i % 2], 13, METAL, PARCA, .15, True)) for i in range(5)] if not g.kati else None; kfener(g, 1.28, -1.62, 2.16, .19, FEN); kfener(g, -1.28, -1.62, 2.16, .19, FEN)


@parca('tz_pilav', 'tezgah', [(-.1, .3, 0, 'pisir')], True)
def _(g):      # buharlı pilav köftesi ve süt çayı
    cati_bez(g, 2.6, 2.65, 2.2, -.1, -1.6, TURN, sark=.13, dilim=6); g.kutu((0, -.8, .42), (2.1, .6, .84), PARCA, KREM, AHSAP); g.kutu((0, -1.11, .45), (1.9, .03, .5), PARCA, CAM_, BEZ); [g.boru([(-.6, -.8, .84 + j * .17), (-.6, -.8, .99 + j * .17)], .33, AHA, 13, AHSAP) for j in range(3)]; g.silindir(-.6, -.8, 1.34, 1.37, .33, KREM, PARCA, 13); buhar_yeri(g, -.6, -.8, 1.4); kazan(g, .55, -.8, .84, .26, BAK, h('#d8b48c')); g.kutu((0, -1.42, .96), (2.3, .36, .06), PARCA, AH, AHSAP); [g.boru([(s * 1.05, -1.42, 0), (s * 1.05, -1.42, .94)], .045, AHK_, 5, AHSAP) for s in (-1, 1)]
    if not g.uzak and not g.kati:
        for i in range(5): x = -.7 + i * .2; g.yuz([(x - .07, -1.5, 1.0), (x + .07, -1.5, 1.0), (x, -1.45, 1.13)], PARCA, g.at(DUZ)[:3], KREM, (0, -1, 0)); g.yuz([(x + .07, -1.38, 1.0), (x - .07, -1.38, 1.0), (x, -1.45, 1.13)], PARCA, g.at(DUZ)[:3], KREM, (0, 1, 0)); g.yuz([(x + .07, -1.5, 1.0), (x + .07, -1.38, 1.0), (x, -1.45, 1.13)], PARCA, g.at(DUZ)[:3], KREM, (1, 0, 0)); g.yuz([(x - .07, -1.38, 1.0), (x - .07, -1.5, 1.0), (x, -1.45, 1.13)], PARCA, g.at(DUZ)[:3], KREM, (-1, 0, 0)); g.kutu((x, -1.505, 1.03), (.05, .01, .06), PARCA, h('#2f4030'), DUZ)
    [g.boru([(x, -2.0, .4), (x, -2.0, .48)], .19, TURN, 10, DUZ, PARCA, None, True) or g.boru([(x, -2.0, 0), (x, -2.0, .4)], .05, DEM, 6, METAL) for x in (-.7, 0, .7)]; kfener(g, -1.24, -1.7, 2.14, .2, h('#ffbf7a'), 'yuvar'); kfener(g, 1.24, -1.7, 2.14, .2, h('#ffbf7a'), 'yuvar')


@parca('saksilik', 'duvar', [(1.3, 1.0, 1.0, 'onar')])
def _(g): g.boru([(-.75, -.5, 0), (-.75, -.5, .5)], .42, KREM, 13, DUZ, PARCA, .48); g.silindir(-.75, -.5, .46, .5, .44, h('#4a3a2c'), PARCA, 13); [yaprak(g, V((-.75, -.5, .5)), a, .5, YESM) if 0 else g.boru([(-.75, -.5, .5), (-.75 + .3 * math.cos(a), -.5 + .3 * math.sin(a), .85), (-.75 + .46 * math.cos(a), -.5 + .46 * math.sin(a), .75)], .035, (h('#5f8f4a'), h('#7fae5a'))[i % 2], 4, DUZ, PARCA, .008) for i, a in enumerate([q * .78 for q in range(8)])]; [saksi(g, .1 + i * .5, -.4, 0, .2, .3, (TURN, KREM)[i], i) for i in range(2)]


@parca('tup', 'duvar')
def _(g):      # duvar dibi: hava tankı, sandık, halat
    [(g.boru([(x, -.4, .12), (x, -.4, 1.05)], .24, c, 11, METAL), g.boru([(x, -.4, 1.05), (x, -.4, 1.22)], .24, c, 11, METAL, PARCA, .08, True), g.boru([(x, -.4, 1.2), (x, -.4, 1.34)], .05, SAR, 6, METAL)) for x, c in ((-.8, CAM_), (-.25, DEM))]; g.kutu((-.52, -.4, .06), (1.2, .55, .12), PARCA, AHK_, AHSAP); g.kutu((.6, -.45, .3), (.8, .65, .6), PARCA, AH, AHSAP); [g.kutu((.6 + s * .3, -.45, .3), (.06, .68, .62), PARCA, BAK, METAL) for s in (-1, 1)]; g.boru([(1.3, -.4, .02), (1.3, -.4, .18)], .26, AHA, 11, BEZ, PARCA, .22, True)


@parca('bank', 'duvar', [(-.4, .5, 0, 'otur'), (.4, .5, 0, 'otur')])
def _(g): g.boru([(-.95, -.45, .42), (0, -.52, .42), (.95, -.45, .42)], .05, DEM, 6, METAL); g.kutu((0, -.48, .45), (1.9, .42, .06), PARCA, TURN, AHSAP); g.kutu((0, -.2, .78), (1.9, .05, .26), PARCA, TURN, AHSAP); [g.boru([(s * .75, -.62, 0), (s * .75, -.3, .42), (s * .75, -.18, .9)], .03, DEM, 5, METAL) for s in (-1, 1)]


@parca('alet', 'duvar', [(-.2, 1.2, math.pi, 'onar')])
def _(g):      # rüzgâr ölçer tamiri: tezgâh, pervane
    g.kutu((0, -.45, .74), (1.6, .7, .07), PARCA, AHA, AHSAP); [g.kutu((sx * .7, -.45 + sy * .26, .36), (.08, .08, .72), PARCA, AHK_, AHSAP) for sx in (-1, 1) for sy in (-1, 1)]; gul(g, -.35, -.45, 1.12, .3, [BAK, BAKK], 6); g.boru([(-.35, -.4, .78), (-.35, -.4, 1.12)], .03, DEM, 5, METAL); [g.boru([(.3 + i * .18, -.45, .8), (.3 + i * .18, -.45, .92)], .07, (BAK, DEM, SAR)[i], 8, METAL, PARCA, None, True) for i in range(3)]; torba(g, 1.0, -.2, 1.5, .9, KIZ_)


@parca('sancak', 'asma')
def _(g): sancak(g, 0, 0, 0, 1.25, 3.0, MAV, 3)


@parca('gul_dizi', 'asma')
def _(g): g.boru([(-1.15, -.3, 0), (1.15, -.3, 0)], .04, DEM, 6, METAL); [g.boru([(s * 1.0, -.3, 0), (s * 1.0, .05, .05)], .03, DEM, 4) for s in (-1, 1)]; [gul(g, -.9 + i * .45, -.34, .0 if i % 2 else .1, .24, [[KIZ_, KREM], [MAV, SAR], [CAM_, KREM], [TURN, SAR], [KREM, MAV]][i]) for i in range(5)]


@parca('torba', 'asma')
def _(g): g.boru([(0, .05, -.2), (0, -.75, .35)], .035, DEM, 5, METAL); g.boru([(0, -.1, -.12), (0, -.1, .4)], .025, DEM, 4, METAL); torba(g, .05, -.75, .35, 1.5, TURN); torba(g, .05, -.5, .12, 1.1, CAM_)


@parca('anten', 'asma')
def _(g): g.kutu((0, -.12, -.2), (.5, .24, .7), PARCA, DEM, METAL); g.boru([(0, -.14, .1), (0, -.14, 1.4)], .025, DEM, 5, METAL); [g.boru([(-.35 + .05 * i, -.14, .7 + .2 * i), (.35 - .05 * i, -.14, .7 + .2 * i)], .014, DEM, 3) for i in range(4)]; [g.boru([(-.15 + .15 * i, -.14, -.55), (-.15 + .15 * i, -.02, -1.8)], .018, h('#33383a'), 4) for i in range(3)]; kfener(g, .0, -.5, -.2, .15, FEN, 'yuvar', 3, .1, 10); g.boru([(0, -.2, -.05), (0, -.52, -.18)], .02, DEM, 4)


@parca('fener_direk', 'direk')
def _(g):      # beyaz direk, üstünde rüzgârgülü, yuvarlak cam fener
    g.boru([(0, 0, 0), (0, 0, .35)], .17, TASK, 9, DUZ, PARCA, .12); g.boru([(0, 0, .3), (0, 0, 2.9)], .065, KREM, 8, METAL); [g.boru([(0, 0, z), (0, 0, z + .1)], .085, MAV, 8) for z in (.9, 2.3)]; g.boru([(0, 0, 2.55), (0, -.45, 2.8), (0, -.7, 2.72)], .03, DEM, 6, METAL); kfener(g, 0, -.68, 2.74, .21, FEN, 'yuvar', 3, .1, 12, DEM, True); gul(g, 0, -.08, 3.1, .26, [KIZ_, KREM])


@parca('kaldirim', 'yol:kaldirim')
def _(g):
    x = -1.5
    while x < 1.45: w = min(1.0, 1.5 - x); g.kutu((x + w / 2, 0, -.05), (w - .025, .34, .42), BETON, kat_renk(TAS, g.r.uniform(.88, 1.02))); x += w


@parca('korkuluk', 'yol:cit')
def _(g): [g.boru([(x, 0, -.2), (x, 0, 1.02)], .04, MAV, 7, METAL) for x in (-1.2, 0, 1.2)]; [g.boru([(-1.35, 0, z), (1.35, 0, z)], .032, MAV, 7, METAL) for z in (.35, .68, 1.02)]


@parca('ucurtma_yap', 'avlu', [(-.2, 1.1, math.pi, 'onar')])
def _(g):
    g.kutu((0, 0, .72), (1.9, .95, .06), PARCA, AHA, AHSAP); [g.kutu((sx * .82, sy * .36, .35), (.08, .08, .7), PARCA, AHK_, AHSAP) for sx in (-1, 1) for sy in (-1, 1)]; o = (-.2, 0, .8); K = [(-.2, .42, .78), (.35, 0, .78), (-.2, -.42, .78), (-1.0, 0, .78)]; [g.yuz([o, K[i], K[(i + 1) % 4]], PARCA, g.at(BEZ)[:3], (KIZ_, KREM)[i % 2], (0, 0, 1)) for i in range(4)]; [g.boru([(.6 + i * .13, -.3, .77), (.6 + i * .13, .3, .77)], .045, (MAV, SAR, CAM_)[i], 7, BEZ, PARCA, None, True) for i in range(3)]; g.boru([(1.5, .2, 0), (1.5, .2, 2.4)], .04, AHK_, 6); torba(g, 1.5, .2, 2.35, 1.3, MAV)


@parca('su_deposu', 'avlu')
def _(g):      # bakır yağmur deposu
    [g.boru([(.6 * math.cos(a), .6 * math.sin(a), 0), (.5 * math.cos(a), .5 * math.sin(a), 1.1)], .05, DEM, 6, METAL) for a in (.78, 2.35, 3.93, 5.5)]; g.boru([(0, 0, 1.05), (0, 0, 1.5), (0, 0, 2.1)], .68, BAK, 14, METAL, PARCA, .66, True); [g.boru([(0, 0, z), (0, 0, z + .06)], .7, BAKK, 14, METAL) for z in (1.1, 1.6, 2.02)]; g.boru([(0, 0, 2.1), (0, 0, 2.45)], .7, CAM_, 14, METAL, PARCA, .06); g.boru([(0, -.6, 1.15), (0, -.85, 1.15), (0, -.85, .95)], .04, SAR, 6, METAL); kova(g, 0, -.85, 0, .19, .3, AH)


@parca('ip', 'ip:ip')
def _(g):
    n = 12; f = lambda t: V((t, 0, -4 * t * (1 - t))); [g.boru([f(i / n), f((i + 1) / n)], .022, DEM, 3 if g.uzak else 4) for i in range(n)]


@parca('yol_gul', 'ip:afis')
def _(g): [gul(g, -1.9 + i * .63, 0, .012 * abs(i - 3) ** 2 - .2, .22, [[KIZ_, KREM], [MAV, SAR], [CAM_, KREM]][i % 3]) for i in range(7) if i != 3]; kfener(g, 0, 0, 0, .2, FEN, 'yuvar', 3, .15, iki=True)


if __name__ == '__main__': (onizle(sys.argv[-1]) if 'onizle' in sys.argv else cikar(.2))
