"""Berber (kamiyui-doko) ici: 8 x 8.5 x 3.4 m, kapi esigi (0,0,0), derinlik +Y. Oda TEK ag, binalarla ayni 4 malzeme; her koyun kendi rengi.
Oyun noktalari (interiors.gd _berber): kesim koltugu (1.35, 5.2) aynaya (+X duvari) bakar, ikinci koltuk (1.35, 2.9), berber koltugun arkasinda,
bekleme sekisi (-3.45, 4.2), kasa (-1.9, 7.2), yikama teknesi (2.9, 7.6)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import ic_ev, esya as e
from ic_ev import ab, yazma, KOYU, KOZ, ACIK, LACI
W, D, H = 8., 8.5, 3.4
# koy: siva, doseme, ahsap, vurgu, ikinci vurgu
KOY = dict(
    konoha=('#e6dbc0', '#b98d5c', '#7a5236', '#a8372c', '#3f6b45'), suna=('#dcc190', '#c29a63', '#8a6238', '#2f7a68', '#b5653f'), kiri=('#b9c6cc', '#75838a', '#4d5a63', '#2d5f9c', '#7f9aa8'),
    kumo=('#eceae2', '#8f8d92', '#5d5a60', '#c9992a', '#33475f'), iwa=('#bda383', '#80664c', '#5d4632', '#93382a', '#66724a'), ame=('#8f959b', '#5c6066', '#3c4148', '#6b4c93', '#4f7387'),
    kusa=('#d0ccb2', '#8f7a56', '#5f5136', '#4d7a42', '#b58a3c'), taki=('#b39470', '#74563a', '#4f3a28', '#2f8080', '#c9a55c'), oto=('#9a9895', '#59565a', '#3a363d', '#6a4a86', '#a5543f'),
    shimo=('#a9b0b6', '#5f5348', '#43382f', '#47688c', '#a03f3a'), yu=('#e8dfc8', '#94714a', '#664a31', '#27406b', '#c4573c'), tani=('#c4a27a', '#7c6044', '#573f2a', '#9c5e2c', '#4f7387'),
    nami=('#cfd6cf', '#8f7f66', '#5a5044', '#2c6f86', '#c9704a'), tetsu=('#a3a5a8', '#55504c', '#35302d', '#7d2f2a', '#59636e'), uzushio=('#cdbfa6', '#80715c', '#57493a', '#a3482f', '#3f6f7a'))


def ayna(g, y, w=1.05, b=1.35, z=1.02):   # sag duvarda: koyu cerceve, gok rengi cam, pah parlakligi
    x = W / 2 - .06
    ab(g, (x, y, z + b / 2), (.07, w + .14, b + .14), KOYU); P = [(x - .04, y - w / 2, z), (x - .04, y + w / 2, z), (x - .04, y + w / 2, z + b), (x - .04, y - w / 2, z + b)]
    yazma(g, P, DUZ, [h('#7f98a4'), h('#8ea9b4'), h('#d5e4e8'), h('#b9ced6')], (-1, 0, 0))
    for a, k in ((-.18, .10), (.02, .045)):   # camdaki iki egik parilti
        q = [(x - .043, y + a * w + t * .34 * w + s * k, z + b * (.14 + .72 * (t + .5))) for t, s in ((-.5, -1), (-.5, 1), (.5, 1), (.5, -1))]; yazma(g, q, DUZ, h('#e6f0f2'), (-1, 0, 0))


def koltuk(g, x, y, c, ah):   # +X'e bakan alcak berber koltugu: demir ayak, donen govde, ayak dayama, kol
    g.silindir(x, y, 0, .05, .30, h('#4a5058'), BETON, 18); g.boru([(x, y, .05), (x, y, .34)], .06, h('#8b959b'), 12); g.kutu((x, y, .37), (.56, .56, .06), PARCA, ah, AHSAP)
    g.kutu((x, y, .44), (.52, .52, .10), PARCA, c, BEZ); g.kutu((x, y, .492), (.44, .44, .02), PARCA, kat_renk(c, 1.18), BEZ)
    R = Matrix.Rotation(-.10, 3, 'Y'); g.kutu((x - .30, y, .74), (.08, .50, .56), PARCA, c, BEZ, R); g.kutu((x - .345, y, .74), (.03, .56, .62), PARCA, ah, AHSAP, R)
    for s in (-1, 1):
        g.boru([(x - .27, y + s * .29, .44), (x - .27, y + s * .29, .68), (x + .2, y + s * .29, .68), (x + .2, y + s * .29, .40)], .022, h('#8b959b'), 7); g.kutu((x - .03, y + s * .29, .705), (.40, .07, .035), PARCA, ah, AHSAP)
    g.boru([(x + .24, y - .16, .36), (x + .52, y - .16, .13), (x + .52, y + .16, .13), (x + .24, y + .16, .36)], .018, h('#8b959b'), 6); g.kutu((x + .52, y, .14), (.16, .36, .025), PARCA, ah, AHSAP)


def sise(g, x, y, z, b, r, c):
    g.boru([(x, y, z), (x, y, z + b * .62), (x, y, z + b * .74), (x, y, z + b)], r, c, 8, DUZ, PARCA, None); g.boru([(x, y, z + b), (x, y, z + b + .035)], r * .55, KOYU, 6, DUZ, PARCA, None, True)


def tarak(g, o, a, c):
    R = Matrix.Rotation(a, 3, 'Z'); g.kutu(o, (.17, .02, .012), PARCA, c, AHSAP, R); [g.kutu(V(o) + R @ V((-.075 + i * .015, .022, 0)), (.006, .035, .008), PARCA, c, DUZ, R) for i in range(11)]


def makas(g, o, a):
    R = Matrix.Rotation(a, 3, 'Z'); o = V(o); c = h('#aeb6bb')
    for s in (-1, 1):
        g.boru([o + R @ V((-.02, s * .004, 0)), o + R @ V((.13, -s * .012, 0))], .008, c, 5, METAL, PARCA, .003); m = o + R @ V((-.055, s * .028, 0))
        g.boru([m + V((.022 * math.cos(q * .785), .022 * math.sin(q * .785), 0)) for q in range(9)], .006, KOYU, 4)


def havlu(g, x, y, z, c, n=3):
    [g.kutu((x, y, z + .03 + i * .055), (.34, .24, .05), PARCA, (c, h('#efe9dc'), kat_renk(c, 1.25))[i % 3], BEZ) for i in range(n)]


def oda(koy='konoha'):
    siv, dos, ahs, v1, v2 = (h(q) for q in KOY[koy]); g = Ag(sum(map(ord, koy)))
    ic_ev.SIVAC, ic_ev.KOZ, ic_ev.PENC = siv, ahs, (1., .95, .82)
    for i in range(16):   # tahta doseme
        for j in range(4):
            x0, y0 = -W / 2 + i * .5, j * D / 4; g.yuz([(x0, y0, 0), (x0 + .5, y0, 0), (x0 + .5, y0 + D / 4, 0), (x0, y0 + D / 4, 0)], PARCA, g.at(AHSAP, (i + j) % 3 / 3, 0, ((i + j) % 3 + 1) / 3, 1), kat_renk(dos, g.r.uniform(.92, 1.03)), (0, 0, 1))   # damar tahta boyunca (enine basiliyordu: kareli, kamera donunce oynayan zemin)
    g.kutu((0, .55, .015), (1.9, 1.1, .03), BETON, kat_renk(GRI, .75)); g.kutu((0, .62, .04), (1.2, .6, .02), PARCA, kat_renk(v2, .8), BEZ)
    ic_ev.duvar_ic(g, (-W / 2, 0), (-W / 2, D), (1, 0), [(2.2, 1.3, 1.5, 1.2), (6.2, 1.3, 1.5, 1.2)]); [ic_ev.duvar_ic(g, (W / 2, a), (W / 2, b), (-1, 0), p) for a, b, p in ((0, 1.9, [(1.0, 1.3, 1.1, 1.2)]), (1.9, 4.05, []), (4.05, 6.4, []), (6.4, D, []))]   # dikmeler aynalarin arasinda, tavan kirisiyle ayni hizada
    ic_ev.duvar_ic(g, (-W / 2, D), (W / 2, D), (0, -1), [(4.6, 1.45, 1.1, 1.0)]); ic_ev.duvar_ic(g, (-W / 2, 0), (W / 2, 0), (0, 1), [(1.95, 1.3, 1.3, 1.2), (6.3, 1.3, 1.5, 1.2)])
    yazma(g, [(-.8, .03, 0), (.8, .03, 0), (.8, .03, 2.3), (-.8, .03, 2.3)], KAPI, (1, 1, 1), (0, 1, 0)); [ab(g, (s * .87, .05, 1.2), (.14, .16, 2.4), KOYU) for s in (-1, 1)]; ab(g, (0, .05, 2.4), (1.9, .18, .16), KOYU)
    for i in range(8):   # tavan
        x0 = -W / 2 + i; t = g.r.uniform(.76, .84); [g.yuz([(x0, D * j / 4, H), (x0 + 1, D * j / 4, H), (x0 + 1, D * (j + 1) / 4, H), (x0, D * (j + 1) / 4, H)], PARCA, g.at(AHSAP, (i + j) % 2 / 2, 0, ((i + j) % 2 + 1) / 2, 1), kat_renk(ahs, t), (0, 0, -1)) for j in range(4)]
    [ab(g, (0, y, H - .13), (W, .2, .26), KOYU) for y in (1.9, 4.05, 6.4)]
    # iki kesim yeri: ayna, dar raf, gereçler, koltuk
    for y in (2.9, 5.2):
        ayna(g, y); ab(g, (W / 2 - .24, y, .90), (.44, 1.5, .06), ahs); ab(g, (W / 2 - .22, y, .60), (.36, 1.3, .54), kat_renk(ahs, .85)); [g.kutu((W / 2 - .41, y + s * .32, .62), (.02, .56, .40), PARCA, kat_renk(ACIK, .9), AHSAP) for s in (-1, 1)]; [g.kutu((W / 2 - .43, y + s * .32, .70), (.02, .12, .03), PARCA, h('#c9a55c'), METAL) for s in (-1, 1)]
        koltuk(g, 1.35, y, v1, kat_renk(ahs, .9)); z = .932
        for i, (b, r, c) in enumerate(((.20, .035, v2), (.15, .042, h('#c9a55c')), (.24, .03, v1), (.12, .045, h('#e9e4d6')))):
            sise(g, W / 2 - .13, y - .62 + i * .13, z, b, r, c)
        makas(g, (W / 2 - .34, y - .12, z + .01), 1.2); tarak(g, (W / 2 - .33, y + .16, z + .01), 1.4, h('#b98a4a')); tarak(g, (W / 2 - .24, y + .27, z + .01), 1.75, h('#3a2a22')); havlu(g, W / 2 - .22, y + .56, z, v1)
        g.boru([(W / 2 - .15, y + .02, z), (W / 2 - .15, y + .02, z + .10)], .045, h('#4f7387'), 9, DUZ, PARCA, .05); [g.boru([(W / 2 - .15, y + .02, z + .06), (W / 2 - .15 + a, y + .02 + b_, z + .24)], .007, c, 4) for a, b_, c in ((.03, .02, ahs), (-.03, .03, h('#c9a55c')), (.01, -.04, KOYU))]
        for s in (-1, 1):   # ayna yani fener kutulari
            g.kutu((W / 2 - .10, y + s * .72, 1.72), (.13, .13, .34), PARCA, (1., .93, .74), DUZ); [g.kutu((W / 2 - .10, y + s * .72, 1.72 + q * .185), (.17, .17, .03), PARCA, KOYU, AHSAP) for q in (-1, 1)]
    for x, y, r in ((1.0, 5.65, .10), (1.7, 5.55, .07), (.85, 5.0, .06), (1.15, 2.4, .08)):   # yerde kesik sac tutamlari
        for q in range(5):
            a = q * 1.3 + x * 9; g.boru([(x + r * math.cos(a), y + r * math.sin(a), .008), (x + r * .3 * math.cos(a + .9), y + r * .3 * math.sin(a + .9), .016), (x - r * .7 * math.cos(a + .4), y - r * .7 * math.sin(a + .4), .008)], .007, (h('#3a2a22'), h('#8a6238'), h('#22262c'))[q % 3], 4, DUZ, PARCA, .002)
    ab(g, (.35, 7.9, .62), (.035, .035, 1.24), ACIK); [g.boru([(.35, 7.9, .24), (.35 + .02 * i, 7.9 + .018 * (i % 2), .02)], .012, h('#c2a25a'), 4) for i in range(-5, 6)]
    # yikama teknesi (arka sag kose): tahta tekne, bambu oluk, kova, raf
    ab(g, (2.95, D - .52, .42), (1.7, .86, .84), kat_renk(ahs, .9)); g.kutu((2.95, D - .52, .87), (1.76, .92, .06), BETON, h('#8f9aa0')); g.silindir(2.95, D - .55, .885, .91, .34, h('#bcd6dc'), PARCA, 20)
    g.boru([(2.95 + .36 * math.cos(q * math.pi / 10), D - .55 + .36 * math.sin(q * math.pi / 10), .915) for q in range(21)], .035, h('#e9e4d6'), 7, DUZ); g.boru([(3.65, D - .1, 1.35), (3.0, D - .45, 1.24)], .035, h('#a8a558'), 8, DUZ); g.boru([(2.98, D - .46, 1.24), (2.96, D - .50, .92)], .011, h('#cfe6ea'), 5, DUZ)
    e.fici(g, 1.75, D - .45, 0, .24, .5); havlu(g, 3.62, D - .6, .9, h('#efe9dc'), 4)
    ab(g, (2.6, D - .17, 1.62), (1.9, .30, .045), KOYU)
    for i in range(9):
        sise(g, 1.8 + i * .2, D - .17, 1.643, g.r.uniform(.14, .26), g.r.uniform(.03, .045), g.r.choice((v1, v2, h('#c9a55c'), h('#e9e4d6'), h('#5d4a6e'))))
    # kasa: egri tezgah, defter, para kutusu, can
    ab(g, (-1.9, 6.6, .48), (1.7, .5, .96), ahs); ab(g, (-1.9, 6.56, .98), (1.84, .66, .06), ACIK); [g.kutu((-2.45 + i * .55, 6.335, .5), (.48, .03, .72), PARCA, kat_renk(ahs, 1.18), AHSAP) for i in range(3)]; g.kutu((-1.9, 6.33, .82), (1.6, .02, .12), PARCA, v1, BEZ)
    g.kutu((-2.35, 6.55, 1.02), (.36, .26, .02), PARCA, h('#f1ead6'), BEZ); g.kutu((-1.35, 6.6, 1.08), (.26, .2, .15), PARCA, KOYU, AHSAP); g.kutu((-1.35, 6.49, 1.09), (.07, .02, .06), PARCA, h('#c9a55c'), METAL); g.boru([(-1.85, 6.5, 1.01), (-1.85, 6.5, 1.05), (-1.85, 6.5, 1.09)], .055, h('#c9a55c'), 10, METAL, PARCA, .012)
    # arka duvar: ornek saclar (peruk basliklari) rafi
    for z in (1.25, 1.80):
        ab(g, (-1.95, D - .2, z), (2.7, .36, .05), KOYU)
        for i in range(4):
            x = -3.0 + i * .7; c = (h('#2a2522'), h('#a5642c'), h('#d8c48a'), h('#7c3b32'), h('#5c6a7a'), h('#e4e0d6'), h('#3f3a55'), h('#8a5a38'))[i + (4 if z > 1.5 else 0)]
            g.boru([(x, D - .2, z + .025), (x, D - .2, z + .1)], .03, KOYU, 6); e.top(g, (x, D - .2, z + .22), .10, h('#d9b48c'), 10); m = V((x, D - .2, z + .235))
            for q in range(11):   # tepeden asagi akan sivri tutamlar
                a = q * 6.283 / 11; u = V((math.cos(a), math.sin(a), 0)); b = (.11, .20, .05, .15)[(i + (z > 1.5)) % 4] * (1.0 if u.y > -.35 else .28)
                g.boru([m + V((0, 0, .095)), m + u * .085 + V((0, 0, .065)), m + u * .118 - V((0, 0, .02)), m + u * (.125 + .02 * (q % 2)) - V((0, 0, .02 + b))], .040, c, 6, DUZ, PARCA, .006)
    # bekleme sekisi + minder + okuma + cay
    ab(g, (-3.55, 4.1, .20), (.80, 2.5, .40), ahs); ab(g, (-3.55, 4.1, .42), (.86, 2.56, .05), ACIK); [g.kutu((-3.55, 3.3 + i * .8, .485), (.58, .60, .08), PARCA, (v2, v1, v2)[i], BEZ) for i in range(3)]
    ab(g, (-2.65, 4.1, .22), (.42, .42, .04), KOZ); ab(g, (-2.65, 4.1, .1), (.1, .1, .2), KOYU); g.boru([(-2.65, 4.1, .24), (-2.65, 4.1, .33)], .04, h('#e9e4d6'), 8, DUZ, PARCA, .045); g.kutu((-2.58, 4.24, .25), (.18, .13, .02), PARCA, v1, BEZ, Matrix.Rotation(.3, 3, 'Z'))
    # duvarda: makas armali bez, semsiyelik, bitki, aski
    g.kutu((-W / 2 + .05, 4.1, 2.02), (.02, .95, 1.0), PARCA, v1, BEZ); g.boru([(-W / 2 + .06, 3.55, 2.53), (-W / 2 + .06, 4.65, 2.53)], .022, KOYU, 6)
    for s in (-1, 1):
        g.boru([(-W / 2 + .07, 4.1 - s * .10, 1.72), (-W / 2 + .07, 4.1 + s * .17, 2.34)], .028, h('#efe6d2'), 5, DUZ, PARCA, .008); m = V((-W / 2 + .07, 4.1 - s * .15, 1.66)); g.boru([m + V((0, .062 * math.cos(q * .628), .062 * math.sin(q * .628))) for q in range(11)], .017, h('#efe6d2'), 5, DUZ)
    e.saksi(g, -3.55, 7.9, 0, .24, .34, v2, 2); e.saksi(g, 3.55, .5, 0, .22, .32, h('#8f9aa0'), 2); e.saksi(g, -3.55, .6, 0, .2, .3, h('#b5653f'), 1)
    for i in range(3):   # asili onlukler
        g.kutu((-3.76 + i * .31, .07, 1.62), (.28, .03, .72), PARCA, (h('#efe9dc'), v1, h('#efe9dc'))[i], BEZ); g.boru([(-3.76 + i * .31, .05, 2.02), (-3.76 + i * .31, .13, 2.0)], .012, KOYU, 5)
    return g


def katilar():
    g = Ag(1); g.kati = True; k = lambda o, b: g.kutu(o, b, BETON, GRI)
    k((0, D / 2, -.15), (W + .6, D + .6, .3)); k((0, D / 2, H + .15), (W + .6, D + .6, .3)); [k((s * (W / 2 + .15), D / 2, H / 2), (.3, D + .6, H)) for s in (-1, 1)]; [k((0, y, H / 2), (W, .3, H)) for y in (-.12, D + .15)]
    for o, b in (((W / 2 - .24, 2.9, .47), (.46, 1.5, .93)), ((W / 2 - .24, 5.2, .47), (.46, 1.5, .93)), ((1.35, 2.9, .25), (.56, .56, .50)), ((1.35, 5.2, .25), (.56, .56, .50)), ((1.02, 2.9, .72), (.12, .56, .62)), ((1.02, 5.2, .72), (.12, .56, .62)), ((2.95, D - .52, .45), (1.76, .92, .90)), ((1.75, D - .45, .27), (.5, .5, .54)),
                 ((-1.9, 6.57, .5), (1.84, .62, 1.0)), ((-3.55, 4.1, .262), (.86, 2.56, .525)), ((-2.65, 4.1, .13), (.42, .42, .26)), ((-3.55, 7.9, .3), (.5, .5, .6)), ((3.55, .5, .3), (.46, .46, .6)), ((-3.55, .6, .3), (.42, .42, .6)), ((-1.95, D - .2, 1.55), (2.7, .36, .7))):
        k(o, b)
    return g


def tabela(koy, kati=False):   # kapinin yaninda duran direk + makas armali bez + fener (on = -Y)
    siv, dos, ahs, v1, v2 = (h(q) for q in KOY[koy]); g = Ag(5); g.kati = kati
    if kati:
        g.kutu((0, 0, 1.2), (.16, .16, 2.4), BETON, GRI); g.kutu((0, 0, .09), (.52, .52, .18), BETON, GRI); return g
    g.kutu((0, 0, .09), (.52, .52, .18), BETON, h('#8f9aa0')); g.boru([(0, 0, .15), (0, 0, 2.52)], .062, kat_renk(ahs, 1.05), 8, AHSAP); g.kutu((0, 0, 2.55), (.2, .2, .07), PARCA, KOYU, AHSAP)
    g.kutu((.36, 0, 2.34), (.92, .07, .07), PARCA, KOYU, AHSAP); g.boru([(0, 0, 1.98), (.34, 0, 2.31)], .028, KOYU, 6, AHSAP); n = 7
    f = lambda x, z: V((.44 + x, .035 * math.sin(x * 9 + z * 3.1), z))   # hafif dalgali bez, iki yuzu de armali
    for i in range(6):
        for j in range(n):
            x0, x1 = -.31 + i * .62 / 6, -.31 + (i + 1) * .62 / 6; z0, z1 = 2.28 - (j + 1) * 1.14 / n, 2.28 - j * 1.14 / n
            for s in (-1, 1):
                g.yuz([f(x0, z0), f(x1, z0), f(x1, z1), f(x0, z1)], PARCA, g.at(BEZ, i / 6, 1 - (j + 1) / n, (i + 1) / 6, 1 - j / n), kat_renk(v1, .82 + .22 * (n - j) / n), (0, s, 0))
    for y in (-.05, .05):
        for s in (-1, 1):
            g.boru([V((.44 - s * .10, y, 1.52)), V((.44 + s * .02, y, 1.76)), V((.44 + s * .13, y, 2.10))], .026, h('#efe6d2'), 5, DUZ, PARCA, .008); m = V((.44 - s * .13, y, 1.44)); g.boru([m + V((.06 * math.cos(q * .628), 0, .06 * math.sin(q * .628))) for q in range(11)], .017, h('#efe6d2'), 5, DUZ)
    g.boru([(-.16, 0, 2.31), (-.16, 0, 2.2)], .008, KOYU, 4); g.boru([(-.1, 0, 2.34), (-.17, 0, 2.31)], .02, KOYU, 5); fener(g, -.16, 0, 2.02, .13, v2 if koy != 'konoha' else h('#c83a2c'))
    return g


if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['yaz']
    if A[0] == 'yaz':   # butun koyler
        os.environ['K2_BERBER'] = '1'; sys.argv = sys.argv[:1] + ['--', 'berber']; import cikti
        sys.exit(0)
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); O = A[0]; sc = bpy.context.scene
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, .92, .8, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
    for p, en in (((0, 4, 2.9), 200), ((2.6, 5.2, 2.5), 90), ((2.6, 2.9, 2.5), 90), ((-2, 7.2, 2.6), 60)):
        l = bpy.data.lights.new('l', 'POINT'); l.energy = en; l.color = (1, .88, .68); l.shadow_soft_size = .25; o = bpy.data.objects.new('l', l); o.location = p; sc.collection.objects.link(o)
    sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 16; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = 1100; sc.render.resolution_y = 660; sc.render.image_settings.file_format = 'JPEG'
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); c.data.lens = 21; sc.collection.objects.link(c); sc.camera = c; eski = None
    for koy, bak in (('konoha', (((-.4, .9, 1.9), (1.2, 6.5, .9)), ((3.6, 7.0, 2.3), (-2.5, 3.2, .6)), ((-.6, 4.4, 1.7), (3.6, 4.6, 1.1)))), ):
        if eski:
            bpy.data.objects.remove(eski)
        eski = bitir(oda(koy), 'oda'); sc.collection.objects.link(eski); print('IC', koy, eski['ucgen'])
        if koy == 'konoha':
            ts = [bitir(tabela(q), 't') for q in ('konoha', 'kiri', 'suna', 'ame')]; [setattr(o, 'location', (-9 + i * 1.7, -6, 0)) for i, o in enumerate(ts)]; [sc.collection.objects.link(o) for o in ts]
            su = bpy.data.lights.new('su', 'SUN'); su.energy = 3; so = bpy.data.objects.new('su', su); so.rotation_euler = (.7, .3, 0); so.location = (0, 0, 9); sc.collection.objects.link(so)
            c.location = (-6.6, -12.5, 1.7); c.rotation_euler = (V((-6.6, -6, 1.3)) - c.location).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = 32; sc.render.filepath = O + '/tabela.jpg'; bpy.ops.render.render(write_still=True); c.data.lens = 21
            [bpy.data.objects.remove(o) for o in ts + [so]]
        for i, (a, b) in enumerate(bak):
            c.location = a; c.rotation_euler = (V(b) - V(a)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = O + '/berber_%s_%d.jpg' % (koy, i); bpy.ops.render.render(write_still=True)
    print('IC_OK')
