"""Kuchiyose B grubu, ikinci yarı: ÖZGÜN tasarımlar. yelpaze (demir kanat duvarı) · sirt (katmanlı demir sırt) · ari (camgöbeği kanatlı) · krali (petek zırhlı kraliçe)"""
import sys, os, math
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, B)
from kgrup2 import *


def ayna(m): v = np.array(m[0], float); v[:, 0] *= -1; return v, [f[::-1] for f in m[1]], m[2]


def j_yelpaze():
    """tek kanat: dibi dar, ucu kıvrık ağızlı dövme demir; oyunda yedi kanat iç içe açılır. Göbek ayrı parça"""
    T = Teknik('yelpaze'); K = []
    for z in np.linspace(0, 1, 15):
        g = .10 + .30 * z ** .8 * (1 - .55 * max(0, z - .82) / .18); K.append(((.05 * math.sin(z * 3), .10 * z * z, .25 + 2.9 * z), (g, 0, 0), (0, .030 * (1 - .6 * z) + .004, 0), 3.2))
    P = [renkli(sup(K, 16), '232B33', '66747F', sik=2.2)]
    for x in (-.5, 0, .5): P.append(renkli(boru([((.10 + .30 * z ** .8) * x + .05 * math.sin(z * 3), .10 * z * z + .035 * (1 - .5 * z), .25 + 2.9 * z) for z in np.linspace(.03, .86, 14)], np.linspace(.020, .006, 14)), '7A4A22', 'D9A55A'))
    for i in range(4): z = .2 + .17 * i; P.append(renkli(sup([((.05 * math.sin(z * 3), .10 * z * z + .02 + .03 * q, .25 + 2.9 * z), (.026 * (1 - .5 * q), 0, 0), (0, 0, .026 * (1 - .5 * q)), 2) for q in (0, .6, 1)], 8), '7A4A22', 'E8BE78'))
    T.kati('kanat', [birlestir(*P)], 35); T.kati('gobek', [birlestir(renkli(sup([((0, y, .16), (r, 0, 0), (0, 0, r), 2) for y, r in ((-.10, .26), (-.06, .32), (.08, .32), (.13, .22), (.16, .05))], 18), '1B2229', '55626D'), renkli(boru([(.22 * math.cos(a), .12, .16 + .22 * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 25)], .022), '7A4A22', 'E8BE78'))], 35); T.bitir()


def j_sirt():
    """yerden çıkan demir sırt: eğik yaprak yaprak levhalar, kırık uçlu; üç boy"""
    T = Teknik('sirt'); L = []
    for s, (n, boy) in enumerate(((5, 2.2), (7, 3.4), (9, 4.8))):
        g = np.random.default_rng(40 + s); P = []
        for i in range(n):
            u = (i / (n - 1) - .5) * 2; h_ = boy * (1 - .62 * abs(u) ** 1.4) * g.uniform(.86, 1.1); x0 = u * boy * .55; e = u * .38 + g.uniform(-.07, .07); y0 = g.uniform(-.22, .22); w = boy * .15; K = []
            for z in np.linspace(0, 1, 8): k_ = (1 - z) ** .62; K.append(((x0 + e * h_ * z, y0 + .18 * z * math.sin(i * 2.), h_ * z - .25), (w * k_ + .01, .05 * k_, 0), (0, .16 * k_ + .008, 0), 1.25))
            P.append(renkli(sup(K, 10), '1C2026', '78848C', tohum=i, sik=1.8))
            for z in (.3, .52): k_ = (1 - z) ** .62; c = np.array([x0 + e * h_ * z, y0 + .18 * z * math.sin(i * 2.), h_ * z - .25]); P.append(renkli(boru([c + [-w * k_ * .8, -.12 * k_, -.05], c + [0, -.17 * k_, .04], c + [w * k_ * .8, -.12 * k_, -.05]], .018, 6), '5A2C1A', 'A65C36'))   # pas damarı
        L.append(birlestir(*P))
    T.kati('sirt', L, 28); T.bitir()


def kanat(uz, en, r0, r1, egik):
    u = np.linspace(0, 1, 9); V = [(x, y, z) for q in u for x, y, z in ((uz * q, en * (.5 * math.sin(q * 2.9) ** .6 + .02) + egik * q, .10 * uz * q), (uz * q, -en * .45 * math.sin(q * 2.9) ** .8 - .004 + egik * q, .10 * uz * q))]; V = np.array(V)
    F = [[i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1] for i in range(8)]; return V, F + [f[::-1] for f in F], boya(V, r0, r1, yon=0)


def bocek(P, b, g1, g2, ton, kan):
    """ortak beden kurgusu değil ölçü: b = karın boğum sayısı, ton = (koyu, açık) çiftleri"""
    P.append(renkli(sup([((0, y, z), (r, 0, 0), (0, 0, r * .92), 2) for y, r, z in ((.16, .02, .0), (.20, .075, .0), (.28, .085, -.005), (.34, .04, -.02))], 12), *ton[0]))
    P.append(renkli(sup([((0, y, .01), (r, 0, 0), (0, 0, r), 2) for y, r in ((-.06, .03), (-.02, .095), (.07, .115), (.14, .08), (.17, .03))], 12), *ton[1]))
    for i in range(b): u = i / b; y = -.08 - g2 * u; r = g1 * math.sin(.75 + 2.2 * u) ; z = -.04 * u - .10 * u * u; P.append(renkli(sup([((0, y, z), (r * .72, 0, 0), (0, 0, r * .70), 2), ((0, y - g2 / b * .35, z), (r, 0, 0), (0, 0, r * .96), 2), ((0, y - g2 / b * 1.05, z - .01), (r * .80, 0, 0), (0, 0, r * .78), 2)], 12), *ton[2 + i % 2]))
    P.append(renkli(boru([(0, -.08 - g2, -.14), (0, -.16 - g2, -.17)], [.018, .001], 6), '1A1420', '6A5A78'))
    for s in (-1, 1):
        P.append(renkli(sup([((s * .062, y, .025), (r, 0, 0), (0, 0, r * 1.4), 2) for y, r in ((.21, .006), (.25, .034), (.30, .030), (.325, .006))], 8), *ton[4])); P.append(renkli(boru([(s * .03, .30, .05), (s * .07, .38, .12), (s * .10, .46, .10)], [.010, .006, .009], 5), *ton[0]))
        for j in range(3): y = .10 - .07 * j; P.append(renkli(boru([(s * .07, y, -.05), (s * .19, y + .03 - .05 * j, -.04), (s * .23, y + .05 - .09 * j, -.20)], [.014, .012, .004], 5), *ton[0]))


def j_ari():
    T = Teknik('ari'); P = []; bocek(P, 4, .10, .26, (('2A1C12', '5E4226'), ('8A4E12', 'F2B044'), ('A86414', 'FFC65A'), ('3A2414', '7A5026'), ('0A3A40', '4FD0D0')), 0)
    T.kati('beden', [birlestir(*P)], 45); T.kati('kanat', [kanat(.34, .13, '2E9C9C', 'C8FFF6', -.06)], 60); T.bitir()


def j_krali():
    """kraliçe: sırtında altıgen petek levhalar, uzun mor karın, taç gibi üç boynuz"""
    T = Teknik('krali'); P = []; bocek(P, 7, .155, .62, (('241430', '573672'), ('3A2050', '8A58AC'), ('4A2A66', '9C68C0'), ('8A5A14', 'F6C65C'), ('5A3A06', 'FFD970')), 0)
    for i, (x, y) in enumerate(((0, .02), (-.085, .07), (.085, .07), (-.085, -.03), (.085, -.03), (0, .12))):
        n = np.array([x * 1.6, 0, 1.]); n /= np.linalg.norm(n); c = np.array([x, y, .105 - abs(x) * .55]); u = np.array([0, 1., 0]); v = np.cross(n, u)
        V = np.array([c + n * d + (u * math.cos(a) + v * math.sin(a)) * r for d, r in ((-.02, .052), (.016, .052), (.026, .038), (.010, .030)) for a in np.arange(6) * np.pi / 3]); F = [[j * 6 + k_, j * 6 + (k_ + 1) % 6, j * 6 + 6 + (k_ + 1) % 6, j * 6 + 6 + k_] for j in range(3) for k_ in range(6)] + [[18 + k_ for k_ in range(6)]]; P.append((V, F, boya(V, '9A6410', 'FFE08A', tohum=i, sik=9.)))
    for x in (-.045, 0, .045): P.append(renkli(boru([(x, .24, .07), (x * 1.6, .235, .13), (x * 2.1, .20, .19 - abs(x))], [.016, .011, .002], 6), '9A6410', 'FFE08A'))
    T.kati('beden', [birlestir(*P)], 40); T.kati('kanat', [kanat(.62, .20, '6A3A96', 'F0D8FF', -.10)], 60); T.bitir()


if __name__ == '__main__':
    calistir({q: v for q, v in globals().items() if q in ('j_yelpaze', 'j_sirt', 'j_ari', 'j_krali')})
