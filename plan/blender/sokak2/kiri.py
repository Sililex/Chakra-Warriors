"""Kirigakure sokakları: ıslak taş, yağlı bez tente, balıkçılık, ağ, fıçı, demir fener (örnek refs/sokak/kirisokak.png, tarz aynı, eşyalar bizim)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sokak_kit import *
MAVI, KIZ_, YAGLI, DEMIR = h('#46586b'), h('#6f403c'), h('#5f6b5c'), h('#3c4248'); TAH, TAHK, TAHA = h('#7a5f49'), h('#4d3e34'), h('#94775a'); TAS, TASK, YOS = h('#8b9194'), h('#666c70'), h('#5d7044'); FEN = h('#ffcf8c'); BLK = (h('#9fb0ba'), h('#7f98a8'), h('#b9a99a'), h('#8a7f92'))


@parca('tz_balik', 'tezgah', [(-.2, .45, 0, 'sat')], True)
def _(g):
    cati_bez(g, 2.7, 2.65, 2.1, -.12, -1.75, MAVI, sark=.16); tezgah(g, 2.4, .8, .82, -1.15, TAH)
    for i in range(3):      # buzlu tabla: çıtalı tekne, üstünde balıklar
        x = -.78 + i * .78; sandik(g, x, -1.17, .85, .7, .72, .12, 0, c=TAHA); g.kutu((x, -1.17, .955), (.6, .62, .03), PARCA, h('#d7e6ec'), MOLOZ)
        for j in range(4): balik(g, (x - .24, -1.40 + j * .155, 1.0), .5, BLK[(i + j) % 4], .0 + g.r.uniform(-.1, .1))
    for i in range(4): balik(g, (-.9 + i * .22, -.35, 2.2), .42, BLK[i % 3], 0, -1.)
    g.boru([(-1.1, -.35, 2.24), (-.1, -.35, 2.24)], .02, TAHK, 5, AHSAP); kfener(g, -1.28, -1.86, 2.08, .19, FEN); kfener(g, 1.28, -1.86, 2.08, .15, FEN, 'yuvar', None)
    fici(g, 1.72, -1.05, 0, .34, .82, TAH, True); kova(g, -1.72, -1.3, 0, .2, .3, h('#6d6058'))


@parca('tz_sebze', 'tezgah', [(.2, .28, 0, 'sat')], True)
def _(g):
    cati_bez(g, 2.9, 2.5, 2.15, -.1, -1.9, KIZ_, sark=.2, dilim=5); tezgah(g, 2.5, .55, .55, -1.45, TAHK, raf=False); g.kutu((0, -.8, .82), (2.5, .5, .05), PARCA, TAH, AHSAP); [direk(g, s * 1.15, -.8, .82, .04, TAHK) for s in (-1, 1)]
    for i, ic in enumerate(([h('#e9e6d8')], [h('#a7c069'), h('#8fb052')], [h('#c4722f')], [h('#6b4a72')])): sandik(g, -.93 + i * .62, -1.45, .58, .56, .5, .15, g.r.uniform(-.04, .04), ic, TAHA)
    for i, ic in enumerate(([h('#8f3a2e')], [h('#d2b45a')], [h('#54703d')])): sandik(g, -.78 + i * .78, -.8, .85, .66, .42, .14, 0, ic, TAH)
    if not g.kati and not g.uzak:      # tavandan sarkan kuru yosun demetleri ve turplar
        for i in range(5):
            x = -1.0 + i * .5; i0 = len(g.f); g.boru([(x, -.45, 2.32), (x, -.45, 2.1)], .008, TAHK, 4)
            for j in range(4): a = j * 1.57 + .4; g.boru([(x, -.45, 2.12), (x + .05 * math.cos(a), -.45 + .05 * math.sin(a), 1.72 - .06 * j)], .035, (h('#3f5238'), h('#e4dfcf'))[i % 2], 5, BEZ, PARCA, .008)
            sallan(g, i0, 2.32)
    kfener(g, 1.35, -2.02, 2.12, .17, FEN); cuval(g, -1.78, -.7, 0, .28, .5, h('#a79a7e'), h('#d9cfae')); cuval(g, -1.72, -1.3, 0, .26, .42, h('#a79a7e'))


@parca('tz_corba', 'tezgah', [(.1, .3, 0, 'pisir')], True)
def _(g):      # sıcak çorba: iki kazan, noren, tabureler
    cati_bez(g, 2.6, 2.5, 2.3, -.1, -1.55, YAGLI, sark=.08, dilim=4); tezgah(g, 2.4, .55, .98, -1.35, TAH); g.kutu((0, -.62, .36), (2.0, .6, .72), SIVA, TASK)
    for i in range(5): bez(g, [(-1.2 + i * .48, -1.72, 2.26), (-.76 + i * .48, -1.72, 2.26)], [(-1.2 + i * .48, -1.74, 1.72), (-.76 + i * .48, -1.74, 1.72)], MAVI, n=2, m=3, sark=0, alfa=(0, .8))
    for x, r in ((-.5, .3), (.42, .34)):
        g.boru([(x, -.62, .72), (x, -.62, 1.02)], r * .86, DEMIR, 14, METAL, PARCA, r); g.boru([(x, -.62, 1.02), (x, -.62, 1.05)], r * 1.07, kat_renk(DEMIR, 1.3), 14, METAL); g.silindir(x, -.62, .97, .99, r * .95, h('#b98a4c'), PARCA, 14); g.kutu((x, -.94, .3), (.34, .06, .26), ISI, h('#ff7a2c'), FENER); buhar_yeri(g, x, -.62, 1.1)
    for i in range(3): x = -.75 + i * .75; g.silindir(x, -1.4, 1.0, 1.08, .1, h('#a8503c') if i % 2 else h('#e2dccb'), PARCA, 9, .13); g.silindir(x, -2.05, 0, .46, .17, TAHA, PARCA, 9); g.silindir(x, -2.05, .46, .5, .2, TAH, PARCA, 9)
    kfener(g, -1.32, -1.68, 2.28, .2, h('#ff9d62'), 'uzun', 3); kfener(g, 1.32, -1.68, 2.28, .2, h('#ff9d62'), 'uzun', 3); g.boru([(1.05, -.3, .7), (1.05, -.3, 3.1)], .09, DEMIR, 8); g.boru([(1.05, -.3, 3.1), (1.05, -.3, 3.2)], .15, DEMIR, 8, METAL, PARCA, .03)


@parca('tz_alet', 'tezgah', [(0, .45, 0, 'sat')], True)
def _(g):      # halat, kanca, zıpkın, kunai
    cati_bez(g, 2.5, 2.45, 2.0, -.1, -1.6, h('#4a4f58'), sark=.14, dilim=6); tezgah(g, 2.3, .7, .84, -1.1, TAHK, MAVI); g.kutu((0, -.12, 1.55), (2.3, .05, 1.1), PARCA, TAH, AHSAP)
    for i in range(6): x = -.95 + i * .38; g.boru([(x, -.2, 1.35), (x, -.2, 1.85)], .018, TAHA, 5, AHSAP); g.boru([(x, -.2, 1.85), (x, -.2, 2.02)], .04, h('#9aa4ab'), 4, METAL, PARCA, .004)
    for i in range(3):
        for j in range(3): g.boru([(-.75 + i * .5 + .16 * math.cos(q * .628), -1.1 + .16 * math.sin(q * .628), .9 + j * .05) for q in range(11)], .03, h('#a99467'), 5, BEZ)
    for i in range(4): g.boru([(.55 + i * .16, -.95, .89), (.55 + i * .16, -1.28, .89)], .022, h('#8d979e'), 4, METAL, PARCA, .004)
    kfener(g, 1.18, -1.72, 1.98, .15, FEN); sandik(g, -1.6, -.9, 0, .6, .6, .55, .1, c=TAH); g.boru([(1.55, -.35, 0), (1.45, -.1, 2.4)], .03, TAHA, 5, AHSAP); g.boru([(1.7, -.35, 0), (1.62, -.1, 2.2)], .03, TAH, 5, AHSAP)


@parca('fici', 'duvar')
def _(g):
    fici(g, -.75, -.45, 0, .36, .95, TAH); fici(g, .02, -.42, 0, .36, .95, TAHA, True); fici(g, -.4, -1.02, 0, .33, .8, TAHK); sandik(g, .92, -.45, 0, .8, .75, .72, .06, c=TAH); sandik(g, .86, -.42, .74, .6, .55, .42, -.2, c=TAHA); g.boru([(1.5, -.3, 0), (1.42, -.06, 1.5)], .03, TAHA, 5, AHSAP)


@parca('ag', 'duvar', [(.35, .95, math.pi, 'onar')])
def _(g):
    [g.boru([(s * 1.5, -.12, 0), (s * 1.5, -.12, 2.7)], .05, TAHK, 6, AHSAP) for s in (-1, 1)]; g.boru([(-1.7, -.14, 2.62), (1.7, -.14, 2.62)], .045, TAH, 6, AHSAP); ag_ort(g, -1.5, 1.5, .9, 2.58, -.2)
    for i, (x, r) in enumerate(((-.95, .3), (-.3, .26), (.95, .32))): g.boru([(x, -.55, 0), (x, -.55, .34)], r * .8, h('#8f7a55'), 11, BEZ, PARCA, r); g.boru([(x, -.55, .32), (x, -.55, .37)], r * 1.05, h('#77633f'), 11, BEZ); [balik(g, (x - .15, -.62 + .1 * j, .33), .36, BLK[(i + j) % 4], g.r.uniform(-.4, .4), .25) for j in range(3 if i != 1 else 0)]


@parca('ocak', 'duvar', [(-.35, 1.75, math.pi, 'pisir')])
def _(g):      # taş ocak + baca: deniz tuzu / çamaşır kaynatan kazan
    g.kutu((0, -.6, .5), (1.7, 1.1, 1.), SIVA, TAS); g.kutu((0, -.6, 1.03), (1.86, 1.24, .12), BETON, TASK); g.kutu((.42, -.42, 1.75), (.62, .6, 1.4), SIVA, TAS); g.kutu((.42, -.42, 2.5), (.76, .74, .12), BETON, TASK); g.kutu((.42, -.42, 2.9), (.3, .3, .7), BETON, TASK); buhar_yeri(g, .42, -.42, 3.3)
    g.kutu((-.32, -1.13, .42), (.52, .08, .5), PARCA, h('#17120f'), KARA); g.kutu((-.32, -1.14, .25), (.4, .08, .12), ISI, h('#ff6a22'), FENER); g.boru([(-.38, -.62, 1.08), (-.38, -.62, 1.42)], .33, DEMIR, 14, METAL, PARCA, .4); g.silindir(-.38, -.62, 1.36, 1.38, .37, h('#8fa7ae'), PARCA, 14); buhar_yeri(g, -.38, -.62, 1.45)
    for i in range(7): g.boru([(-1.25 + (i % 4) * .15 + (i // 4) * .07, -.25, .1 + (i // 4) * .14), (-1.25 + (i % 4) * .15 + (i // 4) * .07, -.95, .1 + (i // 4) * .14)], .07, TAHK, 6, AHSAP, PARCA, None, True)


@parca('ortulu_yuk', 'duvar', [(1.7, 1.2, 1.2, 'supur')])
def _(g):      # yağmurdan korunmuş yük: sandıklar + üstüne gerilmiş yağlı bez, halatla bağlı
    for x, w in ((-.62, .84), (.28, .84)): sandik(g, x, -.52, 0, w, .82, .72, 0, c=TAH)
    ortu(g, -1.06, .72, -.95, -.08, .8, .3, YAGLI); [g.boru([(x, -.03, .3), (x, -.06, .86), (x, -.95, .86), (x, -1.09, .3), (x, -1.02, .03)], .016, h('#a99467'), 4) for x in (-.6, .35)]; kova(g, 1.15, -.5, 0, .18, .3, h('#6d6058')); g.boru([(1.4, -.4, .02), (1.3, -.06, 1.6)], .018, TAHA, 5, AHSAP); g.boru([(1.43, -.5, 0), (1.4, -.4, .24)], .1, h('#8f7a45'), 6, BEZ, PARCA, .03)


@parca('sancak', 'asma')
def _(g): sancak(g, 0, 0, 0, 1.5, 3.1, MAVI, 3)


@parca('ag_asma', 'asma')
def _(g): g.boru([(-1.35, -.14, 0), (1.35, -.14, 0)], .045, TAHK, 6, AHSAP); [g.boru([(s * 1.1, -.14, 0), (s * 1.1, .05, 0)], .03, DEMIR, 4) for s in (-1, 1)]; ag_ort(g, -1.25, 1.25, -1.5, -.03, -.2, sark=.35)


@parca('dik_tabela', 'asma')
def _(g):      # duvardan çıkan demir kolda dikey tahta tabela, üstünde küçük saçak; kendi feneri
    [g.boru([(0, .05, z), (0, -1.0, z)], .035, DEMIR, 5) for z in (0, -2.35)]; g.kutu((0, -.58, -1.18), (.1, .78, 2.3), PARCA, TAHK, AHSAP); g.kutu((0, -.58, .1), (.42, 1.0, .07), PARCA, MAVI, METAL)
    for s in (-1, 1): k = [V((s * .056, -.58 + s * e * .33, z)) for e, z in ((-1, -2.25), (1, -2.25), (1, -.12), (-1, -.12))]; g.yuz(k, PARCA, g.at(ISIK, .01, .02, .24, .98), h('#e2c79a'), (s, 0, 0))
    kfener(g, 0, -1.02, -.02, .15, FEN, 'uzun', 3)


@parca('fener_direk', 'direk')
def _(g):      # demir direk: taş kaide, iki kol, yazılı fener
    g.boru([(0, 0, 0), (0, 0, .42)], .2, TASK, 8, DUZ, PARCA, .15); g.boru([(0, 0, .4), (0, 0, 3.75)], .062, DEMIR, 8); [g.boru([(0, 0, z - .05), (0, 0, z + .05)], .085, kat_renk(DEMIR, 1.3), 8) for z in (.5, 2.5, 3.7)]; g.boru([(0, 0, 3.7), (0, 0, 3.85)], .08, DEMIR, 8, METAL, PARCA, .01)
    g.boru([(0, 0, 3.45), (0, -.85, 3.5)], .034, DEMIR, 6); g.boru([(0, 0, 3.0), (0, -.32, 3.28), (0, -.7, 3.49)], .024, DEMIR, 5); kfener(g, 0, -.78, 3.48, .23, FEN, 'uzun', 3, .16, 14, DEMIR, True)


@parca('izgara', 'yol:izgara')
def _(g):      # yağmur ızgarası
    g.kutu((0, 0, .015), (1.3, .74, .03), PARCA, h('#14161a'), KARA); [g.kutu((0, s * .38, .03), (1.42, .08, .07), PARCA, DEMIR, METAL) for s in (-1, 1)]; [g.kutu((s * .68, 0, .03), (.08, .76, .07), PARCA, DEMIR, METAL) for s in (-1, 1)]; [g.kutu((-.56 + i * .14, 0, .035), (.055, .7, .05), PARCA, kat_renk(DEMIR, 1.2), METAL) for i in range(9)]


@parca('kaldirim', 'yol:kaldirim')
def _(g):      # yol kenarı taşı: 3 m, yosunlu, boyları eşit değil
    x = -1.5
    while x < 1.45: w = min(g.r.uniform(.55, .95), 1.5 - x); b = g.r.uniform(.15, .2); g.kutu((x + w / 2, 0, b / 2 - .16), (w - .025, .34, b + .32), BETON, kat_renk(TAS, g.r.uniform(.72, .95))); g.r.random() < .55 and g.kutu((x + w / 2, .14, b / 2), (w * .8, .12, b * 1.05), BETON, YOS); x += w


@parca('cit', 'yol:cit')
def _(g): [g.boru([(x, 0, -.2), (x, 0, .95)], .055, TAHK, 6, AHSAP) for x in (-1.2, 0, 1.2)]; [g.kutu((0, 0, z), (2.6, .05, .1), PARCA, TAH, AHSAP, Matrix.Rotation(e, 3, 'Y')) for z, e in ((.82, .01), (.48, -.012))]


@parca('bank', 'duvar', [(-.45, .5, 0, 'otur'), (.4, .5, 0, 'otur')])
def _(g): g.kutu((0, -.5, .44), (1.9, .42, .06), PARCA, TAHA, AHSAP); [g.kutu((s * .72, -.5, .2), (.12, .36, .42), PARCA, TAHK, AHSAP) for s in (-1, 1)]; saksi(g, 1.25, -.42, 0, .24, .34, TASK, 0)


@parca('balik_kurut', 'avlu', [(.2, 1.1, math.pi, 'onar')])
def _(g):
    for s in (-1, 1): g.boru([(s * 1.4, -.5, 0), (s * 1.4, .02, 2.1)], .05, TAHK, 6, AHSAP); g.boru([(s * 1.4, .5, 0), (s * 1.4, -.02, 2.1)], .05, TAHK, 6, AHSAP)
    for z, y in ((2.0, 0), (1.3, .22), (1.3, -.22)):
        g.boru([(-1.6, y, z), (1.6, y, z)], .032, TAH, 5, AHSAP)
        for i in range(8): i0 = len(g.f); balik(g, (-1.22 + i * .35, y, z - .04), .46, BLK[(i + int(z)) % 4], g.r.uniform(0, 3), -1.4); sallan(g, i0, z, .6)
    fici(g, 1.95, .2, 0, .32, .75, TAH)


@parca('kayik_onarim', 'avlu', [(-.4, 1.25, math.pi, 'cekic')])
def _(g):      # sehpada ters çevrilmiş kayık, zift kovası
    for x in (-.95, .95): g.kutu((x, 0, .62), (.1, 1.5, .1), PARCA, TAHK, AHSAP); [g.boru([(x, s * .62, .6), (x + e, s * .72, 0)], .04, TAHK, 5, AHSAP) for s in (-1, 1) for e in (-.2, .2)]
    n = 10; L = [(-2.0 + 4.0 * i / n, max(.02, math.sin(math.pi * min(1, .06 + .94 * i / n)) ** .55)) for i in range(n + 1)]
    for (x0, a), (x1, b) in zip(L, L[1:]):
        for s in (-1, 1):
            for j in range(4):
                t0, t1 = j / 4 * 1.571, (j + 1) / 4 * 1.571; f = lambda x, k, t: (x, s * .68 * k * math.cos(t), .7 + (.5 * math.sin(t) * (.35 + .65 * k)))
                Q = [f(x0, a, t0), f(x1, b, t0), f(x1, b, t1), f(x0, a, t1)]; g.yuz(Q, PARCA, g.at(AHSAP, j / 4, 0, (j + 1) / 4, 1), kat_renk((TAHA, MAVI)[j == 0], .85 + .1 * (j % 2)), (0, s * math.cos(t0 + .3), .4 + math.sin(t0)))
    g.boru([(x, 0, 1.22) for x in (-1.9, 0, 1.9)], .035, TAHK, 5, AHSAP); kova(g, 1.5, -1.05, 0, .19, .3, h('#2b2a2c')); kova(g, 1.05, -1.2, 0, .15, .24, DEMIR); g.kutu((-1.2, -1.15, .06), (.9, .16, .05), PARCA, TAHA, AHSAP, Matrix.Rotation(.3, 3, 'Z'))


@parca('su_teknesi', 'avlu', [(.45, 1.2, math.pi, 'onar')])
def _(g):      # tulumba + taş yalak
    g.kutu((0, 0, .3), (1.9, .9, .6), BETON, TAS); g.kutu((0, 0, .6), (1.6, .62, .05), PARCA, h('#5b7f8c'), MOLOZ); [g.kutu((0, s * .39, .66), (1.94, .14, .1), BETON, TASK) for s in (-1, 1)]; [g.kutu((s * .9, 0, .66), (.14, .9, .1), BETON, TASK) for s in (-1, 1)]
    g.boru([(-.7, .55, 0), (-.7, .55, 1.45)], .1, DEMIR, 9); g.boru([(-.7, .55, 1.2), (-.7, .2, 1.22), (-.7, .1, 1.08)], .05, DEMIR, 7); g.boru([(-.7, .55, 1.45), (-.7, .55, 1.62)], .13, DEMIR, 9, METAL, PARCA, .04); g.boru([(-.7, .6, 1.5), (-.7, 1.05, 1.28)], .025, DEMIR, 5); kova(g, .5, -.75, 0, .19, .3, TAH); g.kutu((.3, .7, .05), (1.2, .4, .1), BETON, YOS)


@parca('ip', 'ip:ip')
def _(g):      # iki uç arası gerilen kablo: boy 1 (x 0..1), sarkma 1 (oyunda ölçeklenir)
    g.uzak = False; g.boru([(i / 10, 0, -4 * (i / 10) * (1 - i / 10)) for i in range(11)], .03, h('#1d1f23'), 4)


@parca('yol_afis', 'ip:afis')
def _(g):      # sokağı aşan ipin ortasındaki bez: köyün yazısı iki yüzünde
    if g.kati: return
    bez(g, [(-1.55, 0, 0), (1.55, 0, 0)], [(-1.55, 0, -1.35), (1.55, 0, -1.35)], MAVI, n=6, m=4, sark=0, alfa=(0, .8)); [bez(g, [(-.5 * s, -.03 * s, -.17), (.5 * s, -.03 * s, -.17)], [(-.5 * s, -.03 * s, -1.17), (.5 * s, -.03 * s, -1.17)], h('#e8e6da'), MUHUR, 3, 0, (.1, .7), False, (.5, 0, 1, .5), 4) for s in (1, -1)]


if __name__ == '__main__': (onizle(sys.argv[-1]) if 'onizle' in sys.argv else cikar(.75))
