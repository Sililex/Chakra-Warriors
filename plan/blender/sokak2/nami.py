"""Nami no Kuni sokakları: güneşli balıkçı kasabası (Kiri'nin karanlık ağlarından ayrı): cam şamandıra, ahtapot topu, yengeç sepeti, kuruyan yosun, istiridye, kayık yapımı."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sokak_kit import *
AH, AHA, AHK_ = h('#a3835f'), h('#c9ab82'), h('#6e553e'); MAV, TUR, MER, KREM, SAR = h('#3f86a8'), h('#4fb0a6'), h('#e0785a'), h('#f1e8d2'), h('#e6b84e'); IP = h('#bfa570'); FEN = h('#ffe0a6'); YOSN = h('#4b6b45'); CAM_ = [h('#7ec9c0'), h('#6aa9d6'), h('#a5d08a'), h('#e2a66a')]; TAS = h('#b7b1a2')


def samandira(g, x, y, z, r, c, ip=.3):      # ağ içinde cam şamandıra
    if g.kati or g.uzak: return
    i0 = len(g.f); g.boru([(x, y, z), (x, y, z - ip)], .008, IP, 3); o = V((x, y, z - ip - r)); top(g, o, r, c, 10)
    for a in (0, 1.05, 2.1): g.boru([o + V((r * 1.04 * math.cos(q) * math.cos(a), r * 1.04 * math.cos(q) * math.sin(a), r * 1.04 * math.sin(q))) for q in [i * .628 for i in range(11)]], .008, IP, 3)
    sallan(g, i0, z)


def deniz_kabugu(g, x, y, z, r, c, a=0.):
    if g.kati or g.uzak: return
    for i in range(5): q, w = a - .8 + i * .32, a - .8 + (i + 1) * .32; g.yuz([(x, y, z + .01), (x + r * math.cos(q), y + r * math.sin(q), z + r * .35), (x + r * math.cos(w), y + r * math.sin(w), z + r * .35)], PARCA, g.at(DUZ)[:3], kat_renk(c, 1.1 if i % 2 else .88), (0, -.3, 1))


def yengec(g, x, y, z, c=MER, s=.1):
    if g.kati or g.uzak: return
    g.boru([(x, y, z), (x, y, z + s * .5)], s * .9, c, 8, DUZ, PARCA, s * .6, True); [g.boru([(x + e * s * .7, y + k * s * .4, z + s * .3), (x + e * s * 1.5, y + k * s * .7, z + s * .5), (x + e * s * 1.9, y + k * s * .9, z)], s * .1, c, 3) for e in (-1, 1) for k in (-1, 0, 1)]; [g.boru([(x + e * s * .7, y - s * .7, z + s * .3), (x + e * s * 1.0, y - s * 1.5, z + s * .4)], s * .26, c, 5, DUZ, PARCA, s * .12) for e in (-1, 1)]


@parca('tz_istiridye', 'tezgah', [(-.1, .42, 0, 'sat')], True)
def _(g):
    cati_bez(g, 2.8, 2.7, 2.2, -.1, -1.75, MAV, sark=.17, dilim=8); tezgah(g, 2.4, .85, .72, -1.15, AHA, KREM)
    for i in range(3): x = -.8 + i * .8; g.kutu((x, -1.18, .8), (.72, .68, .12), PARCA, AH, AHSAP); g.kutu((x, -1.18, .855), (.66, .62, .02), PARCA, h('#d6e6ea'), MOLOZ); [(deniz_kabugu(g, x - .2 + .2 * (q % 3), -1.38 + .22 * (q // 3), .87, .1, (KREM, h('#e6b9a4'), h('#b9b0a2'))[(i + q) % 3], q) if i != 1 else yengec(g, x - .18 + .18 * (q % 3), -1.38 + .24 * (q // 3), .87, MER if q % 2 else h('#c25a44'), .062)) for q in range(9 if i != 1 else 6)]
    [samandira(g, -1.15 + i * .46, -1.62, 2.24, .085, CAM_[i % 4], .1 + .07 * (i % 2)) for i in range(6)]; sepet(g, 1.68, -1.1, 0, .27, .42, IP, [h('#b9b0a2'), KREM]); kfener(g, 1.32, -1.84, 2.12, .18, FEN); kfener(g, -1.32, -1.84, 2.12, .18, FEN)


@parca('tz_ahtapot', 'tezgah', [(0, .3, 0, 'pisir')], True)
def _(g):      # demir çukurlu tavada ahtapot topları
    cati_bez(g, 2.5, 2.6, 2.2, -.1, -1.55, MER, sark=.13, dilim=6); g.kutu((0, -.95, .42), (2.1, .7, .84), PARCA, KREM, AHSAP); g.kutu((0, -1.31, .5), (1.9, .03, .5), PARCA, MER, BEZ); g.kutu((-.45, -.95, .88), (1.05, .56, .07), PARCA, h('#3b3d40'), METAL)
    if not g.uzak and not g.kati: [top(g, V((-.86 + i * .165, -1.14 + j * .19, .93)), .06, h('#cf9348') if (i + j) % 4 else h('#a8682e'), 7) for i in range(6) for j in range(3)]; [(g.kutu((.42 + i * .3, -1.02, .87), (.24, .38, .03), PARCA, AHA, AHSAP), [top(g, V((.42 + i * .3 + (.05 if j % 2 else -.05), -1.13 + (j // 2) * .11, .92)), .05, h('#cf9348'), 6) for j in range(6)]) for i in range(2)]
    buhar_yeri(g, -.6, -.95, 1.0); buhar_yeri(g, -.1, -.95, 1.0); o = V((.0, -1.68, 2.62)); top(g, o + V((0, 0, .22)), .3, MER, 11); [g.boru([o, o + V((.36 * math.cos(a), .2 * math.sin(a), -.1)), o + V((.5 * math.cos(a), .24 * math.sin(a), .06))], .07, MER, 6, DUZ, PARCA, .025) for a in [q * 1.047 for q in range(6)]]; [top(g, o + V((s * .1, -.27, .26)), .05, KREM, 6) for s in (-1, 1)]
    [g.boru([(x, -2.0, 0), (x, -2.0, .44)], .18, AHA, 8, AHSAP, PARCA, None, True) for x in (-.7, 0, .7)]; kfener(g, -1.2, -1.66, 2.14, .2, h('#ffb27a')); kfener(g, 1.2, -1.66, 2.14, .2, h('#ffb27a'))


@parca('tz_ganimet', 'tezgah', [(.1, .42, 0, 'sat')], True)
def _(g):      # deniz malzemesi: halat, olta, pusula, fener
    cati_dam(g, 2.6, -.05, -1.65, 2.7, 2.2, AHA, 4, AHK_); tezgah(g, 2.3, .7, .8, -1.1, AH, TUR)
    [[g.boru([(-.85 + i * .5 + .17 * math.cos(q * .628), -1.1 + .17 * math.sin(q * .628), .87 + j * .06) for q in range(11)], .03, (IP, KREM, MER)[i], 4, BEZ) for j in range(2)] for i in range(3)]; [g.boru([(.6 + i * .14, -1.3, .86), (.66 + i * .14, -.85, .86)], .03, (SAR, h('#8f9aa0'))[i % 2], 7, METAL) for i in range(4)]; [g.boru([(1.55 + i * .1, -.7 - i * .1, 0), (1.4 + i * .06, -.1, 2.5)], .014, AHA, 4) for i in range(3)]; ag_ort(g, -1.2, .4, 1.3, 2.4, -.2, h('#8c8468'), .16, .12); [samandira(g, -1.0 + i * .65, -1.55, 2.2, .1, CAM_[(i + 1) % 4], .12) for i in range(4)]; kfener(g, 1.24, -1.72, 2.1, .18, FEN)


@parca('sepetler', 'duvar', [(1.4, 1.1, .9, 'onar')])
def _(g):      # yengeç tuzakları, şamandıra yığını
    for x, y, z in ((-.85, -.48, 0), (-.1, -.46, 0), (-.5, -.48, .5)):
        [g.boru([(x + sx * .33, y + sy * .26, z), (x + sx * .33, y + sy * .26, z + .44)], .025, AHK_, 4) for sx in (-1, 1) for sy in (-1, 1)]; [g.boru([(x + sx * .33, y + sy * .26, z + k), (x - sy * .33, y + sx * .26, z + k)] if 0 else [(x - .33, y + sy * .26, z + k), (x + .33, y + sy * .26, z + k)], .022, AHK_, 4) for sy in (-1, 1) for sx in (1,) for k in (.02, .23, .44)]; g.kutu((x, y, z + .23), (.62, .5, .4), PARCA, h('#6f6a55'), BEZ) if g.uzak or g.kati else [g.boru([(x + sx * .33, y - .26, z + k), (x + sx * .33, y + .26, z + k)], .022, AHK_, 4) for sx in (-1, 1) for k in (.02, .23, .44)]
        ag_ort(g, x - .33, x + .33, z, z + .44, y - .26, h('#8c8468'), .11, 0, False) if not g.uzak and not g.kati else None
    [top(g, V((.65 + (i % 3) * .26, -.35 - .2 * (i // 3), .13 + .2 * (i == 4))), .14, (MER, KREM, SAR)[i % 3], 9) for i in range(5)] if not g.uzak else None


@parca('yosun', 'duvar')
def _(g):      # duvara dayalı yosun hasırları
    for i in range(4): x = -1.0 + i * .62; g.kutu((x, -.32, .62), (.54, .03, 1.25), PARCA, IP, BEZ, Matrix.Rotation(-.28, 3, 'X')); [g.kutu((x, -.36 - .0, .3 + j * .34), (.42, .03, .27), PARCA, kat_renk(YOSN, .85 + .1 * j), BEZ, Matrix.Rotation(-.28, 3, 'X')) for j in range(3)]
    kova(g, 1.55, -.45, 0, .18, .3, AH)


@parca('bank', 'duvar', [(-.4, .5, 0, 'otur'), (.4, .5, 0, 'otur')])
def _(g): g.kutu((0, -.48, .43), (1.9, .44, .07), PARCA, AHA, AHSAP); [g.kutu((s * .7, -.46, .2), (.1, .38, .4), PARCA, AHK_, AHSAP) for s in (-1, 1)]; g.kutu((0, -.22, .75), (1.9, .05, .3), PARCA, MAV, AHSAP); saksi(g, 1.3, -.42, 0, .24, .34, TUR, 1)


@parca('kurek', 'duvar')
def _(g): [g.boru([(-.9 + i * .28, -.38 - .02 * i, 0), (-.85 + i * .27, -.06, 1.7)], .024, AHA, 5) for i in range(4)]; [g.kutu((-.85 + i * .27, -.07, 1.78), (.16, .03, .44), PARCA, (MAV, MER, TUR, KREM)[i], AHSAP) for i in range(4)]; fici(g, .55, -.45, 0, .3, .75, AH) if 0 else g.boru([(.55, -.45, 0), (.55, -.45, .38), (.55, -.45, .76)], .31, AH, 11, AHSAP, PARCA, .31, True); g.boru([(1.15, -.42, .04), (1.15, -.42, .2)], .28, IP, 11, BEZ, PARCA, .24, True)


@parca('sancak', 'asma')
def _(g): sancak(g, 0, 0, 0, 1.3, 2.8, MAV, 3)


@parca('samandira', 'asma')
def _(g): g.boru([(-1.2, -.22, 0), (1.2, -.22, 0)], .045, AHK_, 6, AHSAP); [g.boru([(s * 1.05, -.22, 0), (s * 1.05, .05, .03)], .03, AHK_, 4) for s in (-1, 1)]; [samandira(g, -1.0 + i * .4, -.22, 0, .13, CAM_[i % 4], .12 + .24 * (i % 3)) for i in range(6)]


@parca('balik_ip', 'asma')
def _(g):      # iplere mandallı küçük balıklar
    [g.boru([(s * 1.1, -.25, .0), (s * 1.1, .05, .0)], .03, AHK_, 4) for s in (-1, 1)]; [g.boru([(-1.15, -.25, z), (1.15, -.25, z)], .012, IP, 3) for z in (0, -.5)]
    if not g.uzak: i0 = len(g.f); [balik(g, (-1.0 + i * .22, -.25, -.17 - .5 * j), .27, (h('#9fb4bd'), h('#c2b28e'))[(i + j) % 2], 1.57, 1.57) for i in range(10) for j in range(2)]; sallan(g, i0, 0, .6)


@parca('fener_direk', 'direk')
def _(g):      # beyaz-mavi iskele direği, halat sargısı, cam fener
    g.boru([(0, 0, 0), (0, 0, 2.85)], .09, KREM, 8, AHSAP); [g.boru([(0, 0, z), (0, 0, z + .28)], .1, MAV, 8, AHSAP) for z in (.5, 1.3, 2.1)]; g.boru([(0, 0, .12), (0, 0, .36)], .14, IP, 9, BEZ); g.boru([(0, .1, 2.7), (0, -.75, 2.85)], .04, AHK_, 6); kfener(g, 0, -.68, 2.82, .21, FEN, 'yuvar', 3, .12, 12, AHK_, True); samandira(g, 0, -.3, 2.78, .1, CAM_[0], .12)


@parca('kaldirim', 'yol:kaldirim')
def _(g):      # iskele tahtası kenar
    x = -1.5
    while x < 1.45: w = min(g.r.uniform(.24, .34), 1.5 - x); g.kutu((x + w / 2, g.r.uniform(-.03, .03), .02), (w - .03, .7, .2), PARCA, kat_renk(AHA, g.r.uniform(.72, 1.0)), AHSAP); x += w


@parca('cit', 'yol:cit')
def _(g): [g.boru([(x, 0, -.2), (x, 0, 1.0)], .085, AH, 7, AHSAP, PARCA, None, True) for x in (-1.2, 0, 1.2)]; [g.boru([(-1.2 + 1.2 * i + 1.2 * t / 5, 0, .85 - .2 * math.sin(math.pi * t / 5)) for t in range(6)], .04, IP, 5, BEZ) for i in range(2)]; [g.boru([(x, 0, .8), (x, 0, .92)], .105, IP, 7, BEZ) for x in (-1.2, 0, 1.2)]


@parca('kayik_yapim', 'avlu', [(-.5, 1.35, math.pi, 'cekic'), (1.0, 1.35, math.pi, 'onar')])
def _(g):      # iskelesi üstünde yarım kayık: kaburgalar açıkta
    n = 9; K = [max(.05, math.sin(math.pi * i / n) ** .55) for i in range(n + 1)]; X = [-1.9 + 3.8 * i / n for i in range(n + 1)]; g.boru([(-2.0, 0, .75), (-1.6, 0, .45), (1.6, 0, .45), (2.0, 0, .8)], .06, AHK_, 5, AHSAP)
    for i in range(n + 1): k = K[i]; [g.boru([(X[i], 0, .45), (X[i], s * .42 * k, .55), (X[i], s * .62 * k, 1.05)], .028, AHK_, 4, AHSAP) for s in (-1, 1)] if not g.uzak and not g.kati else None
    for j in range(3):
        for i in range(n if j < 2 else n // 2):
            for s in (-1, 1): f = lambda q, t: (X[q], s * (.1 + .52 * t) * K[q] * 1.03, .47 + .58 * t ** 1.4); a, b = j / 3, (j + 1) / 3 - .02; Q = [f(i, a), f(i + 1, a), f(i + 1, b), f(i, b)]; g.yuz(Q, PARCA, g.at(AHSAP), kat_renk(AHA, .85 + .1 * j), (0, s, 0)); g.yuz(Q[::-1], PARCA, g.at(AHSAP), kat_renk(AH, .7), (0, -s, 0))
    [g.boru([(x, y, 0), (x, 0, .42)], .05, AHK_, 5, AHSAP) for x in (-1.1, 1.1) for y in (-.5, .5)]; [g.boru([(-.6 + i * .1, -1.2, .05 + i * .07), (1.0 + i * .1, -1.2, .05 + i * .07)], .06, AHA, 5, AHSAP) for i in range(2)]


@parca('ag_sehpa', 'avlu', [(.3, 1.05, math.pi, 'onar')])
def _(g):      # renkli şamandıralı ağ sehpası + yosun sergisi
    [g.boru([(s * 1.5, 0, 0), (s * 1.5, 0, 2.0)], .055, AHK_, 6, AHSAP) for s in (-1, 1)]; g.boru([(-1.6, 0, 1.95), (1.6, 0, 1.95)], .05, AH, 6, AHSAP); ag_ort(g, -1.45, 1.45, .35, 1.92, 0, h('#a59c78'), .2, .2); [samandira(g, -1.2 + i * .6, -.06, 1.95, .1, (CAM_[i % 4]), .05) for i in range(5)]; g.kutu((0, -.95, .04), (2.2, .8, .04), PARCA, IP, BEZ); [g.kutu((-.75 + i * .5, -.95, .07), (.4, .6, .03), PARCA, kat_renk(YOSN, .8 + .1 * (i % 3)), MOLOZ) for i in range(4)]


@parca('ip', 'ip:ip')
def _(g):
    n = 12; f = lambda t: V((t, 0, -4 * t * (1 - t))); [g.boru([f(i / n), f((i + 1) / n)], .026, IP, 3 if g.uzak else 5, BEZ) for i in range(n)]


@parca('yol_flama', 'ip:afis')
def _(g):
    if g.kati: return
    for i in range(9): x = -1.9 + i * .475; z = .02 * abs(i - 4) ** 1.5; samandira(g, x, 0, z, .11, CAM_[i % 4], .1) if i % 2 else bez(g, [(x - .17, 0, z), (x + .17, 0, z)], [(x - .17, 0, z - .42), (x + .17, 0, z - .42)], (MAV, KREM, MER, SAR, TUR)[i // 2], n=1, m=2, sark=0, alfa=(0, .9))


if __name__ == '__main__': (onizle(sys.argv[-1]) if 'onizle' in sys.argv else cikar(.2))
