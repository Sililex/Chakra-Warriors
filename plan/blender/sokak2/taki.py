"""Takigakure sokakları: göl ve dev ağaç köyü: su kabağı, nilüfer, cam çan, hasır balık tuzağı, bambu su yolu, kano."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sokak_kit import *
AH, AHA, AHK_ = h('#7d5f42'), h('#a88760'), h('#4f3c2c'); TUR, TURK, KREM, SAR = h('#2f7f7a'), h('#235a5c'), h('#e9e4cc'), h('#d9b45a'); BAM, BAMK = h('#93a65a'), h('#6a7c3e'); TAS, TASK, YOS = h('#8f9a90'), h('#69736b'), h('#5f8a4c'); SU = h('#7cc0bd'); FEN = h('#ffe2a4'); PEM = h('#e39ab0')


def nilufer(g, x, y, z, r=.1, c=PEM):
    if g.kati or g.uzak: return
    g.boru([(x, y, z), (x, y, z + .012)], r * 1.5, YOS, 9, DUZ, PARCA, r * 1.45, True)
    for k, e, u in ((7, .9, .5), (5, .5, .8)): [g.yuz([(x + .2 * r * math.cos(a), y + .2 * r * math.sin(a), z + .02), (x + r * e * math.cos(a - .32), y + r * e * math.sin(a - .32), z + r * u), (x + r * e * 1.25 * math.cos(a), y + r * e * 1.25 * math.sin(a), z + r * u * 1.5), (x + r * e * math.cos(a + .32), y + r * e * math.sin(a + .32), z + r * u)], PARCA, g.at(DUZ), kat_renk(c, 1.1 if k == 5 else .95), (math.cos(a), math.sin(a), .6)) for a in [q * 6.283 / k for q in range(k)]]


def cam_can(g, x, y, z, c, L=.16):      # cam rüzgâr çanı + kâğıt kuyruk
    if g.kati or g.uzak: return
    i0 = len(g.f); g.boru([(x, y, z), (x, y, z - .1)], .006, AHK_, 3); g.boru([(x, y, z - .1), (x, y, z - .15), (x, y, z - .15 - L * .8)], .03, c, 8, DUZ, PARCA, .085); g.boru([(x, y, z - .2), (x, y, z - .5)], .005, AHK_, 3); g.kutu((x, y, z - .6), (.07, .01, .24), PARCA, KREM, BEZ); sallan(g, i0, z, 1.3)


@parca('tz_golbalik', 'tezgah', [(0, .4, 0, 'pisir')], True)
def _(g):      # közde şişe dizili göl balığı
    cati_bez(g, 2.7, 2.65, 2.15, -.1, -1.75, TUR, sark=.18, dilim=7); g.kutu((0, -1.05, .32), (2.2, .75, .64), SIVA, TAS); g.kutu((0, -1.05, .66), (2.0, .55, .05), ISI, h('#ff6f2a'), MOLOZ); [g.kutu((0, -1.05 + s * .34, .7), (2.3, .1, .14), BETON, TASK) for s in (-1, 1)]
    for i in range(8): x = -.9 + i * .26; balik(g, (x, -1.22, .82), .36, (h('#c9a878'), h('#a88e6c'))[i % 2], 1.57, .55); g.boru([(x, -1.32, .68), (x, -.92, .95)], .009, AHA, 3) if not g.uzak and not g.kati else None
    buhar_yeri(g, -.5, -1.05, .9); buhar_yeri(g, .55, -1.05, .9); sepet(g, 1.6, -1.0, 0, .28, .4, h('#a98a55'), [h('#8fa7ae')]); kfener(g, -1.28, -1.86, 2.12, .18, FEN); kfener(g, 1.28, -1.86, 2.12, .18, FEN)


@parca('tz_meyve', 'tezgah', [(.1, .4, 0, 'sat')], True)
def _(g):      # karpuz, su kabağı, nilüfer tekneleri
    cati_dam(g, 2.7, -.05, -1.65, 2.7, 2.2, BAMK, 5, AHK_, BEZ); tezgah(g, 2.4, .8, .66, -1.15, AH, TUR)
    if not g.uzak and not g.kati:
        for i in range(6): top(g, V((-.95 + (i % 3) * .3, -1.3 + (i // 3) * .32, .84)), .15, (h('#3f7a45'), h('#57954f'))[i % 2], 9)
        g.boru([(-.05, -1.3, .72), (-.05, -1.3, .86)], .15, h('#3f7a45'), 10, DUZ, PARCA, .19); g.silindir(-.05, -1.3, .855, .865, .17, h('#d9584e'), PARCA, 10)
    for i in range(2): yalak(g, .45 + i * .52, -1.12, .46, .6, .0, AHK_) if 0 else g.kutu((.45 + i * .52, -1.12, .73), (.46, .62, .12), PARCA, AHK_, AHSAP); g.kutu((.45 + i * .52, -1.12, .785), (.4, .56, .02), PARCA, SU, MOLOZ); [nilufer(g, .36 + i * .52 + .16 * (j % 2), -1.3 + j * .18, .8, .075, (PEM, KREM)[(i + j) % 2]) for j in range(3)]
    for i in range(6):      # asılı su kabakları
        if g.uzak or g.kati: break
        x = -1.05 + i * .42; i0 = len(g.f); g.boru([(x, -.35, 2.42), (x, -.35, 2.2)], .008, AHK_, 3); g.boru([(x, -.35, 2.2), (x, -.35, 2.12), (x, -.35, 2.05)], .03, h('#d2a95a'), 8, DUZ, PARCA, .06); g.boru([(x, -.35, 2.05), (x, -.35, 1.9), (x, -.35, 1.76)], .1, h('#d2a95a'), 9, DUZ, PARCA, .05, True); sallan(g, i0, 2.42)
    kfener(g, 1.3, -1.55, 2.1, .18, FEN)


@parca('tz_can', 'tezgah', [(0, .45, 0, 'sat')], True)
def _(g):      # cam rüzgâr çanları ve muska
    g_ = [h('#8fd0cc'), h('#f0b8c4'), h('#f0dc9a'), h('#a9c8ec')]; cati_bez(g, 2.6, 2.7, 2.35, -.1, -1.6, KREM, sark=.1, dilim=8); tezgah(g, 2.3, .7, .84, -1.1, AHA, TURK)
    [[g.boru([(-1.25, y, z), (1.25, y, z)], .028, AHK_, 5) for y, z in ((-.5, 2.42), (-1.05, 2.36))]]; [[cam_can(g, -1.05 + i * .35 + .15 * j, (-.5, -1.05)[j], (2.42, 2.36)[j], g_[(i + j) % 4]) for i in range(6)] for j in range(2)]
    [g.kutu((-.9 + i * .26, -1.15, .89), (.17, .3, .03), PARCA, (h('#b8463c'), SAR, TUR)[i % 3], BEZ) for i in range(8)]; kfener(g, 1.25, -1.72, 2.3, .16, FEN)


@parca('su_yolu', 'duvar', [(1.2, 1.2, 2.5, 'onar')])
def _(g):      # yosunlu taş tekneye akan üç kademeli bambu
    yalak(g, .2, -.7, 1.3, .8, .5, TAS, SU); [g.boru([a, b], .06, BAM, 7, DUZ) for a, b in (((-1.3, -.12, 1.75), (-.5, -.2, 1.5)), ((-.6, -.14, 1.35), (.25, -.28, 1.12)))]; [g.boru([(x, -.08, 0), (x, -.08, z)], .05, BAMK, 6, DUZ) for x, z in ((-1.25, 1.75), (-.55, 1.48), (.2, 1.1))]; g.boru([(.25, -.3, 1.1), (.28, -.42, .48)], .03, SU, 5, DUZ); g.boru([(-.5, -.2, 1.5), (-.52, -.2, 1.38)], .03, SU, 5, DUZ); [top(g, V((x, y, .08)), r, YOS, 6) for x, y, r in ((-.65, -.9, .2), (1.05, -.95, .17), (-.6, -.4, .15))]; nilufer(g, .0, -.75, .47, .08); nilufer(g, .5, -.6, .47, .07, KREM)


@parca('kano', 'duvar', [(-.2, 1.35, math.pi, 'cekic')])
def _(g):      # duvara yaslı kano, kürekler
    n = 8; L = [(i / n, max(.04, math.sin(math.pi * i / n) ** .6)) for i in range(n + 1)]
    for (t0, a), (t1, b) in zip(L, L[1:]):
        for s in (-1, 1):
            for j in range(3): u0, u1 = j / 3 * 1.57, (j + 1) / 3 * 1.57; f = lambda t, k, u: (-1.5 + 3 * t, -.22 - .36 * k * math.sin(u) * 1., .5 + s * .38 * k * math.cos(u)); g.yuz([f(t0, a, u0), f(t1, b, u0), f(t1, b, u1), f(t0, a, u1)], PARCA, g.at(AHSAP, j / 3, 0, (j + 1) / 3, 1), kat_renk((AH, TUR)[j == 0], .9), (0, -math.sin(u0 + .3), s * math.cos(u0 + .3)))
    [g.boru([(1.7 + i * .16, -.35, 0), (1.64 + i * .14, -.06, 1.7)], .022, AHA, 5, AHSAP) for i in range(2)]; [g.kutu((1.64 + i * .14, -.07, 1.75), (.14, .03, .42), PARCA, TURK, AHSAP) for i in range(2)]; [g.kutu((x, -.2, .06), (.14, .5, .12), PARCA, AHK_, AHSAP) for x in (-.9, .9)]


@parca('tuzaklar', 'duvar')
def _(g):      # hasır balık tuzakları, küpler
    for x, y, z, b in ((-.8, -.4, 0, 1.0), (-.25, -.4, 0, .9), (-.55, -.45, .5, .8)):
        [g.boru([(x + .22 * math.cos(a), y + .22 * math.sin(a), z), (x + .19 * math.cos(a), y + .19 * math.sin(a), z + b * .6), (x + .05 * math.cos(a), y + .05 * math.sin(a), z + b * .9)], .014, h('#b0935a'), 3) for a in [q * .785 for q in range(8)]] if not g.uzak and not g.kati else g.boru([(x, y, z), (x, y, z + b * .9)], .22, h('#a98a55'), 7, BEZ, PARCA, .05); [g.boru([(x, y, z + b * t), (x, y, z + b * t + .03)], .225 - .04 * t, h('#8d7442'), 9, BEZ) for t in (.0, .25, .5)]
    kup(g, .5, -.4, 0, .3, .75, h('#7d8f86')); kup(g, 1.05, -.42, 0, .25, .6, h('#a08a6a'))


@parca('bank', 'duvar', [(-.4, .5, 0, 'otur'), (.4, .5, 0, 'otur')])
def _(g): g.kutu((0, -.48, .45), (1.9, .44, .07), PARCA, AHA, AHSAP); [g.boru([(s * .65, -.48, 0), (s * .65, -.48, .42)], .2, AHK_, 7, AHSAP, PARCA, .16) for s in (-1, 1)]; saksi(g, 1.3, -.4, 0, .24, .32, TASK, 0)


@parca('sancak', 'asma')
def _(g): sancak(g, 0, 0, 0, 1.3, 3.0, TUR, 3)


@parca('can_dizi', 'asma')
def _(g): g.boru([(-1.2, -.22, 0), (1.2, -.22, 0)], .04, BAM, 6); [g.boru([(s * 1.05, -.22, 0), (s * 1.05, .05, .03)], .028, AHK_, 4) for s in (-1, 1)]; [cam_can(g, -1.0 + i * .33, -.22, 0, (h('#8fd0cc'), h('#f0b8c4'), h('#f0dc9a'), h('#a9c8ec'))[i % 4], .2) for i in range(7)]


@parca('sarmasik', 'asma')
def _(g):      # duvardan taşan yosun ve sarmaşık, üstünde bambu raf
    g.boru([(-1.1, -.12, 0), (1.1, -.12, 0)], .06, BAMK, 6, DUZ); [saksi(g, x, -.2, .05, .15, .2, TASK, 0) for x in (-.7, .1, .8)]
    if not g.uzak: [g.boru([(x, -.16, 0), (x + .06, -.2, -L * .5), (x - .04, -.14, -L)], .018, YOS, 4, DUZ) or [g.yuz([(x + e * .02, -.19, -z), (x + e * .15, -.22, -z - .05), (x + e * .08, -.2, -z - .15)], PARCA, g.at(DUZ)[:3], (YOS, h('#7fa85a'))[int(z * 20) % 2], (0, -1, 0)) for z in [q * .13 for q in range(1, int(L / .13))] for e in (-1, 1)] for x, L in ((-.95, .8), (-.45, 1.2), (.0, .7), (.45, 1.35), (.95, .9))]


@parca('fener_direk', 'direk')
def _(g):      # kök kıvrımlı direk, asılı cam fener
    g.boru([(0, 0, 0), (.05, .03, .8), (-.03, .02, 1.7), (.0, -.05, 2.6), (0, -.4, 3.0), (0, -.75, 2.95)], .085, AHK_, 7, AHSAP); [g.boru([(0, 0, .25), (.35 * math.cos(a), .35 * math.sin(a), 0)], .06, AHK_, 5, AHSAP, PARCA, .03) for a in (.5, 2.6, 4.6)]; kfener(g, 0, -.72, 2.94, .21, FEN, 'uzun', 3, .14, 12, TURK, True)


@parca('kaldirim', 'yol:kaldirim')
def _(g):
    x = -1.5
    while x < 1.45: w = min(g.r.uniform(.45, .85), 1.5 - x); b = g.r.uniform(.13, .19); g.kutu((x + w / 2, 0, b / 2 - .16), (w - .03, .36, b + .32), BETON, kat_renk(TAS, g.r.uniform(.8, 1.02))); g.r.random() < .75 and g.kutu((x + w / 2, g.r.choice((-.13, .13)), b / 2), (w * .85, .14, b * 1.08), BETON, YOS); x += w


@parca('cit', 'yol:cit')
def _(g): [g.boru([(x, 0, -.2), (x, 0, .85)], .06, AHK_, 6, AHSAP) for x in (-1.2, 0, 1.2)]; [g.boru([(-1.2 + 1.2 * i + 1.2 * t / 5, 0, .72 - .22 * math.sin(math.pi * t / 5)) for t in range(6)], .035, h('#b0935a'), 5, BEZ) for i in range(2)]


@parca('su_carki', 'avlu', [(1.15, 1.0, 2.6, 'onar')])
def _(g):      # küçük su çarkı, değirmen taşı
    n = 10; R0 = .85; [g.kutu((s * .32, 0, .5), (.12, .3, 1.0), PARCA, AHK_, AHSAP) for s in (-1, 1)]; g.boru([(-.5, 0, 1.0), (.75, 0, 1.0)], .07, AH, 7, AHSAP)
    for i in range(n):
        a, b = i * 6.283 / n, (i + 1) * 6.283 / n; p = lambda q, r, x: (x, r * math.cos(q), 1.0 + r * math.sin(q)); [g.boru([p(a, R0, x), p(b, R0, x)], .035, AH, 5, AHSAP) for x in (-.17, .17)]; g.boru([p(a, 0, 0), p(a, R0, 0)], .03, AHA, 4, AHSAP); g.yuz([p(a, R0 + .1, -.2), p(a, R0 + .1, .2), p(a, R0 - .16, .2), p(a, R0 - .16, -.2)], PARCA, g.at(AHSAP), AHA, None); g.yuz([p(a, R0 + .1, -.2), p(a, R0 + .1, .2), p(a, R0 - .16, .2), p(a, R0 - .16, -.2)][::-1], PARCA, g.at(AHSAP), AHA, None)
    yalak(g, 0, 0, .7, 2.1, .32, TAS, SU); g.boru([(1.05, 0, .3), (1.05, 0, .5)], .5, TASK, 14, DUZ, PARCA, None, True); g.boru([(1.05, 0, .5), (1.05, 0, .72)], .42, TAS, 14, DUZ, PARCA, None, True); g.boru([(1.05, 0, 0), (1.05, 0, .3)], .3, AHK_, 9, AHSAP)


@parca('halat', 'avlu', [(-.5, .95, math.pi, 'onar')])
def _(g):      # halat bükme sehpası
    for x in (-1.6, 1.6): g.boru([(x, -.35, 0), (x, 0, 1.05)], .05, AHK_, 5, AHSAP); g.boru([(x, .35, 0), (x, 0, 1.05)], .05, AHK_, 5, AHSAP); g.boru([(x, -.25, .95), (x, .25, .95)], .06, AH, 6, AHSAP)
    [g.boru([(-1.6, y, .98), (0, y * .4, .92), (1.6, y, .98)], .025, h('#c0a468'), 5, BEZ) for y in (-.18, 0, .18)]; [g.boru([(.2 + .24 * math.cos(q * .628), .75 + .24 * math.sin(q * .628), .05 + j * .07) for q in range(11)], .04, h('#b0935a'), 5, BEZ) for j in range(4)]; sepet(g, -1.1, .75, 0, .25, .35, h('#a98a55'), [h('#c0a468')])


@parca('ip', 'ip:ip')
def _(g):
    n = 12; f = lambda t: V((t, 0, -4 * t * (1 - t))); [g.boru([f(i / n), f((i + 1) / n)], .03, YOS if 0 else h('#7c6a48'), 3 if g.uzak else 5) for i in range(n)]


@parca('yol_can', 'ip:afis')
def _(g): [cam_can(g, -1.9 + i * .42, 0, .01 * abs(i - 4.5) ** 2, (h('#8fd0cc'), h('#f0b8c4'), h('#f0dc9a'), h('#a9c8ec'))[i % 4], .2) for i in range(10)]; kfener(g, 0, 0, 0, .2, FEN, 'uzun', 3, .3, iki=True)


if __name__ == '__main__': (onizle(sys.argv[-1]) if 'onizle' in sys.argv else cikar(.25))
