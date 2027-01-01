"""Sunagakure sokakları (hedef havası refs/sokak/suna_sokak.png + suna_sokak2.png): duvardan direğe inen hardal / kırmızı bez sundurma, sandık tezgâh, küp, tabure, kırmızı fener, kuru ot, kum birikintisi, balkon bezi, hatıl uçları."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sokak_kit import *
AH, AHA, AHK_ = h('#7b573c'), h('#a47c55'), h('#4c362a'); HAR, KIZ_, KREM, MAV, YES_ = h('#d29a35'), h('#a63f2d'), h('#e3d2ab'), h('#3f7f92'), h('#77804a'); TOP_ = [h('#b5673a'), h('#c98a56'), h('#8e4f35'), h('#d0b081')]; KUM, KUMK = h('#cfa86d'), h('#b08a55'); OT, OTK = h('#c2a253'), h('#94783c'); FEN, FENK = h('#ffb45e'), h('#ff6b3a')


def kuru_ot(g, x, y, n=9, b=.42, r=.16):
    if g.uzak or g.kati: return
    for i in range(n): a = i * 2.4 + g.r.random(); L = b * g.r.uniform(.6, 1.1); e = r * g.r.uniform(.5, 1.6); p, q = V((x + .04 * math.cos(a), y + .04 * math.sin(a), 0)), V((x + e * math.cos(a), y + e * math.sin(a), L)); w = V((-math.sin(a), math.cos(a), 0)) * .017; c = (OT, OTK)[i % 2]; g.yuz([p - w, p + w, q], PARCA, g.at(DUZ)[:3], c, (math.cos(a), math.sin(a), .4)); g.yuz([p + w, p - w, q], PARCA, g.at(DUZ)[:3], kat_renk(c, .8), (-math.cos(a), -math.sin(a), -.4))


def tas(g, x, y, r, c=KUMK): g.boru([(x, y, -.04), (x, y, r * .5), (x + r * .1, y, r * .85)], r, kat_renk(c, g.r.uniform(.8, 1.1)), 6, DUZ, PARCA, r * .45, True)


def kum_yigin(g, x, y, rx, b=.12):
    if g.kati: return
    n = 9; o = V((x, y, b)); R = [V((x + rx * math.cos(q * 6.283 / n) * (1 + .16 * math.sin(q * 2.3)), y + rx * .45 * math.sin(q * 6.283 / n), .0)) for q in range(n)]; [g.yuz([o, R[q], R[(q + 1) % n]], PARCA, g.at(DUZ)[:3], kat_renk(KUM, .92 + .05 * (q % 3)), (0, 0, 1)) for q in range(n)]


def sundurma(g, w, c, z0=2.95, z1=2.2, y1=-2.25, sark=.16):      # arkası duvarda hatıla bağlı, önü iki direkte: referanstaki gibi derin
    cati_bez(g, w, z0, z1, -.06, y1, c, sark=sark, dilim=6, sacak=.16, on=False) if 0 else cati_bez(g, w, z0, z1, -.06, y1, c, sark=sark, dilim=6, sacak=.16); g.boru([(-w / 2 - .12, -.08, z0 + .02), (w / 2 + .12, -.08, z0 + .02)], .045, AHK_, 6, AHSAP); [g.boru([(s * w / 2, y1 + .02, z1 - .32), (s * (w / 2 - .34), y1 + .02, z1 - .02)], .028, AHK_, 5, AHSAP) for s in (-1, 1)]


def sandik_t(g, x, y, z, w, d, b, ic=None):
    g.kutu((x, y, z + b / 2), (w, d, b), PARCA, AH, AHSAP)
    if g.uzak or g.kati: return
    [g.kutu((x + s * (w / 2 - .04), y - d / 2 - .012, z + b / 2), (.07, .03, b * .98), PARCA, AHK_, AHSAP) for s in (-1, 1)]; [g.kutu((x, y - d / 2 - .012, z + b * t), (w * .96, .03, .06), PARCA, AHA, AHSAP) for t in (.12, .88)]
    if ic: [top(g, V((x - w * .34 + w * .68 * (i % 4) / 3, y - d * .28 + d * .56 * (i // 4) / 2, z + b + .02)), min(w, d) * .13, ic[i % len(ic)], 6) for i in range(12)]


@parca('tz_sandik', 'tezgah', [(-.1, .55, 0, 'sat')], True)
def _(g):      # hardal sundurma, sandıklardan tezgâh, küpler
    sundurma(g, 3.0, HAR); [sandik_t(g, -.95 + i * .64, -1.35, 0, .6, .6, .74) for i in range(4)]; g.kutu((0, -1.35, .77), (2.7, .72, .06), PARCA, AHA, AHSAP)
    for i in range(3): kup(g, -1.05 + i * .34, -1.35, .8, .12, .28, TOP_[i])
    g.kutu((.35, -1.38, .9), (.5, .4, .2), PARCA, AH, AHSAP); g.kutu((.35, -1.38, 1.0), (.42, .32, .03), PARCA, KIZ_, BEZ); sepet(g, 1.0, -1.35, .8, .2, .14, KUMK, [TOP_[1], HAR]); kup(g, 1.75, -1.55, 0, .3, .74, TOP_[1]); kup(g, 1.72, -.85, 0, .22, .5, TOP_[2]); sandik_t(g, -1.75, -1.0, 0, .5, .6, .5); kuru_ot(g, 1.95, -2.0); kuru_ot(g, -1.85, -1.6); kfener(g, -1.46, -2.3, 2.14, .19, FENK); kfener(g, 1.46, -2.3, 2.14, .19, FENK)


@parca('tz_meyve', 'tezgah', [(.1, .5, 0, 'sat')], True)
def _(g):      # kırmızı sundurma, eğik sergi: kavun, hurma, nar
    sundurma(g, 2.9, KIZ_); M = [[h('#d8b24e'), h('#c99a3a')], [h('#8a4a2c'), h('#6f3a24')], [h('#b4392f'), h('#c9543a')], [h('#8fa04e'), h('#b0b565')]]
    for j in range(2): g.kutu((0, -1.2 - j * .5, .68 - j * .26), (2.6, .52, .08), PARCA, AH, AHSAP, Matrix.Rotation(.3, 3, 'X')); [g.kutu((s * 1.2, -1.2 - j * .5, .32 - j * .13), (.08, .4, .64 - j * .26), PARCA, AHK_, AHSAP) for s in (-1, 1)]
    if not g.uzak and not g.kati: [top(g, V((-1.1 + i * .21 + .1 * (k % 2), -1.36 - j * .5 + k * .15, .7 - j * .26 + k * .045)), .085, M[(i // 3 + j) % 4][k % 2], 6) for j in range(2) for i in range(11) for k in range(3)]
    [cuval(g, 1.75, -.9 - i * .55, 0, .24, .44, KUMK, (KREM, TOP_[0])[i]) for i in range(2)]; kuru_ot(g, -1.75, -1.9); tas(g, -1.7, -1.2, .16); kfener(g, 0, -2.3, 2.16, .2, FENK)


@parca('tz_ocak', 'tezgah', [(-.1, .38, 0, 'pisir')], True)
def _(g):      # aşçı: toprak ocak, uzun tahta, dört tabure, kırmızı fenerler
    sundurma(g, 3.0, h('#b9622f')); g.kutu((0, -.85, .4), (2.3, .62, .8), SIVA, KUMK); [kazan(g, x, -.85, .8, .27, h('#4b4038'), c) for x, c in ((-.6, h('#c07a34')), (.45, h('#d8c08a')))]; [g.kutu((x, -1.18, .26), (.38, .05, .24), ISI, h('#ff7028'), FENER) for x in (-.6, .45)]; g.kutu((0, -1.55, .92), (2.7, .4, .07), PARCA, AHA, AHSAP); [g.kutu((s * 1.2, -1.55, .45), (.09, .32, .9), PARCA, AHK_, AHSAP) for s in (-1, 1)]; [g.silindir(-.9 + i * .45, -1.55, .96, 1.05, .1, (KREM, TOP_[1])[i % 2], PARCA, 9, .14) for i in range(5)]
    for i in range(4): x = -1.05 + i * .7; g.boru([(x, -2.1, .4), (x, -2.1, .48)], .19, AHA, 9, AHSAP, PARCA, None, True); [g.boru([(x + .15 * math.cos(a), -2.1 + .15 * math.sin(a), 0), (x + .1 * math.cos(a), -2.1 + .1 * math.sin(a), .4)], .022, AHK_, 4) for a in (.5, 2.6, 4.7)]
    kup(g, 1.75, -1.0, 0, .28, .7, TOP_[0]); [kfener(g, x, -2.3, 2.14, .2, FENK) for x in (-1.45, 0, 1.45)]


@parca('kupler', 'duvar')
def _(g): kup(g, -.8, -.45, 0, .36, .92, TOP_[0]); kup(g, -.05, -.4, 0, .28, .66, TOP_[3]); kup(g, -.4, -1.0, 0, .22, .42, TOP_[2]); sandik_t(g, .8, -.45, 0, .7, .6, .5, [TOP_[1], HAR]); kuru_ot(g, -1.25, -.35); kuru_ot(g, .35, -.95, 7, .3); kuru_ot(g, 1.35, -.6); kum_yigin(g, -.5, -.6, 1.0, .07)


@parca('sandiklar', 'duvar', [(1.35, 1.15, .9, 'supur')])
def _(g): sandik_t(g, -.7, -.45, 0, .8, .7, .62); sandik_t(g, .15, -.42, 0, .7, .62, .55); sandik_t(g, -.45, -.42, .62, .65, .55, .48); g.kutu((-.1, -.48, .58), (.9, .75, .04), PARCA, KREM, BEZ) if 0 else None; cuval(g, .85, -.45, 0, .26, .5, KUMK, KREM); kuru_ot(g, 1.3, -.4); kuru_ot(g, -1.25, -.7, 8); tas(g, -1.35, -.35, .14); kum_yigin(g, .3, -.7, 1.1, .08)


@parca('kapi_kanat', 'duvar')
def _(g):      # duvara dayanmış eski çerçeve, merdiven, kum
    R = Matrix.Rotation(-.17, 3, 'X'); [g.kutu((x, -.24, .95), (.09, .07, 1.95), PARCA, AH, AHSAP, R) for x in (-.95, -.2)]; [g.kutu((-.575, -.24 + (.95 - z) * .17, z), (.8, .07, .09), PARCA, AH, AHSAP, R) for z in (.1, .95, 1.8)]; [g.boru([(x, -.75, 0), (x, -.07, 2.7)], .035, AHA, 5, AHSAP) for x in (.35, .75)]; [g.boru([(.35, -.75 + .68 * t, 2.7 * t), (.75, -.75 + .68 * t, 2.7 * t)], .025, AHK_, 4) for t in (.12, .27, .42, .57, .72, .87)]; kuru_ot(g, 1.1, -.35); kuru_ot(g, -1.2, -.3); kum_yigin(g, -.3, -.4, 1.1, .09); tas(g, 1.25, -.75, .13)


@parca('cay_kosesi', 'duvar', [(-.75, .5, .35, 'otur'), (.75, .5, -.35, 'otur')])
def _(g):      # alçak masa, iki bank, çaydanlık
    [g.kutu((s * .75, -.48, .4), (.75, .42, .07), PARCA, AHA, AHSAP) for s in (-1, 1)]; [g.kutu((s * .75 + e * .28, -.48, .19), (.07, .34, .38), PARCA, AHK_, AHSAP) for s in (-1, 1) for e in (-1, 1)]; g.boru([(0, -.95, 0), (0, -.95, .42)], .08, AHK_, 6, AHSAP); g.boru([(0, -.95, .42), (0, -.95, .48)], .36, AH, 12, AHSAP, PARCA, None, True); g.boru([(0, -.95, .48), (0, -.95, .56), (0, -.95, .66)], .1, h('#5a4a40'), 8, METAL, PARCA, .05, True); [g.silindir(s * .2, -1.02, .48, .55, .04, KREM, PARCA, 7, .05) for s in (-1, 1)]; kup(g, 1.5, -.4, 0, .22, .5, TOP_[1]); kuru_ot(g, -1.4, -.35)


@parca('hali', 'duvar', [(.2, 1.35, math.pi, 'onar')])
def _(g):      # duvar dibinde rulo halılar + serili kilim
    [g.boru([(-.95 + i * .27, -.35 - .05 * (i % 2), 0), (-.92 + i * .27, -.12, 1.5 - .12 * (i % 3))], .115, (KIZ_, HAR, MAV, KREM, h('#8a5a3c'))[i], 8, BEZ, PARCA, None, True) for i in range(5)]; [g.kutu((1.0, -.35 - i * .16, .03), (1.3, .16, .03), PARCA, (KIZ_, KREM, HAR, KREM, MAV, KREM, KIZ_)[i], BEZ) for i in range(7)]; kuru_ot(g, -1.35, -.3)


@parca('ot_tas', 'duvar')
def _(g): [kuru_ot(g, x, y, n, b) for x, y, n, b in ((-1.0, -.25, 11, .5), (-.45, -.45, 8, .35), (.5, -.28, 12, .55), (1.05, -.5, 8, .32))]; [tas(g, x, y, r) for x, y, r in ((-.7, -.6, .2), (.1, -.4, .27), (.75, -.75, .14))]; kum_yigin(g, 0, -.35, 1.4, .13); g.boru([(-.2, -.5, .02), (.35, -.7, .1)], .05, AH, 5, AHSAP) if not g.uzak else None


@parca('sancak', 'asma')
def _(g): sancak(g, 0, 0, 0, 1.15, 3.4, KIZ_, 3)


@parca('hatil', 'asma')
def _(g):      # duvardan çıkan hatıl uçları, birinde kırmızı fener
    [g.kutu((-1.2 + i * .4, -.22 - .06 * (i % 2), 0), (.16, .56, .16), PARCA, AHK_ if i % 2 else AH, AHSAP) for i in range(7)]; kfener(g, 0, -.42, -.06, .2, FENK); bez(g, [(-1.3, -.44, -.08), (-.7, -.44, -.08)], [(-1.28, -.42, -.95), (-.72, -.42, -.8)], MAV, n=3, m=4, sark=.03, alfa=(0, .8))


@parca('balkon', 'asma')
def _(g):      # küçük ahşap balkon, üstünde bez
    g.kutu((0, -.45, -1.2), (2.1, .95, .1), PARCA, AH, AHSAP); [g.boru([(s * .85, -.8, -1.25), (s * .85, .04, -1.85)], .045, AHK_, 5, AHSAP) for s in (-1, 1)]; [g.boru([(x, -.88, -1.15), (x, -.88, -.35)], .035, AHK_, 5, AHSAP) for x in (-1.0, -.5, 0, .5, 1.0)]; g.boru([(-1.05, -.88, -.35), (1.05, -.88, -.35)], .045, AHK_, 6, AHSAP); [g.boru([(s * 1.0, -.88, -.35), (s * 1.0, .02, -.35)], .04, AHK_, 5, AHSAP) for s in (-1, 1)]; [bez(g, [(x - .28, -.94, -.32), (x + .28, -.94, -.32)], [(x - .27, -.95, -1.15 - e), (x + .27, -.95, -1.1 - e)], c, n=3, m=4, sark=.02, alfa=(0, .75)) for x, c, e in ((-.6, MAV, .15), (.45, KREM, 0))]; kup(g, .1, -.35, -1.15, .16, .36, TOP_[0])


@parca('fener_direk', 'direk')
def _(g):      # eğri ahşap direk, dibinde küp + ot, kırmızı fener
    g.boru([(0, 0, 0), (.03, 0, 1.6), (0, 0, 3.0)], .075, AHK_, 7, AHSAP); g.boru([(0, .2, 2.8), (0, -.8, 2.95)], .045, AH, 6, AHSAP); g.boru([(0, 0, 2.2), (0, -.45, 2.85)], .03, AHK_, 5); kfener(g, 0, -.72, 2.9, .21, FENK, 'uzun', 3, .16, 12, AHK_, True); [tas(g, .22 * math.cos(a), .22 * math.sin(a), .13) for a in (.4, 2.5, 4.4)]; kuru_ot(g, .28, .1, 7, .3)


@parca('kum_kenar', 'yol:kaldirim')
def _(g):      # yol kenarında biriken kum, ot, taş
    if g.kati: return
    kum_yigin(g, g.r.uniform(-.4, .4), .1, 1.35, .1); [kuru_ot(g, x, g.r.uniform(-.1, .25), 7, .34) for x in (-1.0, .75)]; [tas(g, g.r.uniform(-1.4, 1.4), g.r.uniform(-.35, .2), g.r.uniform(.07, .15)) for _ in range(3 if not g.uzak else 0)]


@parca('yol_tas', 'yol:izgara')
def _(g): [tas(g, x, y, r) for x, y, r in ((-.35, .1, .13), (.05, -.12, .2), (.4, .15, .1))]; kuru_ot(g, .25, -.35, 6, .26)


@parca('kerpic', 'yol:cit')
def _(g):      # yıkık alçak kerpiç duvar
    for j in range(4):
        x = -1.28 + .14 * (j % 2); son = 1.28 - (0, .15, .7, 1.5)[j]
        while x < son: w = min(g.r.uniform(.34, .46), 1.3 - x); g.kutu((x + w / 2, g.r.uniform(-.015, .015), .11 + j * .22), (w - .015, .3, .215), PARCA, kat_renk((KUM, KUMK, h('#c08a5a'))[(j + int(x * 7)) % 3], g.r.uniform(.88, 1.05)), DUZ); x += w


@parca('tandir', 'avlu', [(-.1, 1.3, math.pi, 'pisir')])
def _(g):      # toprak tandır, hamur tahtası, odun
    g.boru([(0, 0, 0), (0, 0, .5), (0, 0, .95)], .62, TOP_[1], 13, DUZ, PARCA, .4); g.boru([(0, 0, .93), (0, 0, 1.0)], .42, TOP_[2], 13, DUZ); g.silindir(0, 0, .86, .9, .36, h('#ff7a30'), ISI, 11); g.kutu((0, -.6, .2), (.32, .1, .28), PARCA, h('#1c1512'), KARA); buhar_yeri(g, 0, 0, 1.1); g.kutu((1.25, 0, .6), (.95, .6, .06), PARCA, AHA, AHSAP); [g.kutu((1.25 + sx * .4, sy * .22, .3), (.07, .07, .6), PARCA, AHK_, AHSAP) for sx in (-1, 1) for sy in (-1, 1)]; [top(g, V((1.0 + i * .24, .02, .66)), .08, KREM, 7) for i in range(3)]; [g.boru([(-1.5, -.3 + i * .16, .08 + (i % 2) * .13), (-.8, -.3 + i * .16, .08 + (i % 2) * .13)], .075, AHK_, 5, AHSAP, PARCA, None, True) for i in range(5)]


@parca('yuk', 'avlu', [(1.4, .8, 2.6, 'onar')])
def _(g):      # kervan yükü: örtülü balyalar, testiler, su tulumu sehpası
    [g.kutu((x, y, z + .3), (.95, .7, .6), PARCA, c, BEZ) for x, y, z, c in ((-.6, 0, 0, KREM), (.4, .05, 0, h('#b98a5a')), (-.15, 0, .6, HAR))]; [g.boru([(x, y - .37, z), (x, y - .37, z + .6)], .02, AHK_, 4) for x, y, z in ((-.85, 0, 0), (-.35, 0, 0), (.2, .05, 0), (.65, .05, 0), (-.35, 0, .6), (.1, 0, .6))]; [g.boru([(1.35, s * .45, 0), (1.35, 0, 1.3)], .035, AHK_, 5) for s in (-1, 1)]; g.boru([(1.35, 0, 1.2), (1.35, 0, .85), (1.35, 0, .5)], .1, h('#7a4f34'), 8, BEZ, PARCA, .17, True); kup(g, -1.4, -.2, 0, .26, .6, TOP_[0]); kuru_ot(g, -1.2, .5); kuru_ot(g, .9, -.5)


@parca('ip', 'ip:ip')
def _(g):
    n = 12; f = lambda t: V((t, 0, -4 * t * (1 - t))); [g.boru([f(i / n), f((i + 1) / n)], .024, h('#2f2824'), 3 if g.uzak else 4) for i in range(n)]


@parca('yol_bez', 'ip:afis')
def _(g):      # ipten sarkan solgun bezler + kırmızı fener
    [bez(g, [(x - .26, 0, z), (x + .26, 0, z)], [(x - .24, 0, z - L), (x + .24, 0, z - L + .08)], c, n=3, m=4, sark=.02, alfa=(0, .85)) for x, z, L, c in ((-1.9, .06, .8, KIZ_), (-1.0, .02, .65, KREM), (1.0, .02, .7, HAR), (1.9, .06, .85, MAV))] if not g.kati else None; kfener(g, 0, 0, 0, .2, FENK, 'uzun', 3, .2, iki=True)


if __name__ == '__main__': (onizle(sys.argv[-1]) if 'onizle' in sys.argv else cikar(.3))
