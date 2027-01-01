"""Taijutsu grup 16: Tetsuzankō, Kassokuken: Isshiki, Daburu Nikudan Sensha.
bash bl.sh grup_16.py -- id   Oyun kodu godot/scripts/combat/fx/taijutsu_g16.gd. Kaynaklar refs/<id>/0.png.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from tai import *

SOK = ('FFFFFF', 'FFF8EC', 'E8DCC4', '9A8A70', '1C1810')           # tetsuzankō: ak-krem omuz şoku
TAS = ('C8C0B4', '9A9288', '6E665E', '44403A', '141210')            # ref kassokuken: Jūgo'nun gri taşsı jet kolu
JET = ('FFFFFF', 'E4F4FF', '88C8F8', '3A84D0', '0A2040')            # ref: deliklerden fışkıran açık mavi jet
KARA = ('9A9AA6', '5A5A66', '34343E', '1C1C24', '08080C')           # ref daburu: kara top (parlak kenar)
KIZIL = ('D08070', '9A4038', '6E2620', '421410', '140604')          # ref daburu: koyu kızıl top
TOZ = ('D8B888', 'A8845A', '7A5A3A', '4E3824', '1A120C')


# ================================================================ Tetsuzankō: ayak basışında çatlak + toz, omuzdan öne basık oval şoklar ve koni çizgiler
def j_tetsuzanko():
    T = Teknik('tetsuzanko')
    z, s = kare(7, 20)
    def omuz(a, i, t):                                           # öne (+Y) basık iki oval şok (yatay 1.6/2.6, düşey %62) + koni çizgiler
        r = RS(10)
        if i == 6: return soluk(a, r)
        b = [.6, 1, .9, .6, .35, .2][i]
        for k, (R_, y0, en) in enumerate(((1.0 + i * .25, 0, .26), (1.5 + i * .4, .5, .34))):
            if k == 1 and i == 0: continue
            P = []
            for g in np.linspace(0, 6.283, 22): P.append(V3(math.cos(g) * R_, y0 + t * 3 * k, math.sin(g) * R_ * .62))
            P = np.array(P); a.ark(P, en * b * .4 + .01, .5, oz=.5, kon=.2, kat=2, nab=0, sivri=(0, 0), yan=4, ton=k)
        for k in range(12): rr = RS(20 + k); g = rr.uniform(0, 6.283); d = birim(V3(math.cos(g) * .5, 1, math.sin(g) * .35)); diken(a, d * .4, d * (1.4 + 1.6 * b), .06 * b + .01, rr, 3, (0, 1, 1))
    T.parca('omuz', z, s, omuz, SOK)
    z, s = kare(12)
    def basis(a, i, t):                                          # basan ayağın altında küçük çukur kenarı + geri savrulan toz + taş
        r = RS(30)
        if i == 11: return soluk(a, r)
        if i < 4: halka(a, (0, 0, .04), (0, 0, 1), .6 + i * .35, .25 * (1 - i / 4), .05, r, 14, .1, (1, 2, 3), egim=.5)
        for k in range(7): rr = RS(31 + k); top(a, (rr.normal(0, .5), -.4 - t * 3 * rr.uniform(.6, 1.2), .25 + t * .5), .32 * (1 - i / 12) + .04, r, ton=(1, 2, 3), n=3, m=6)
        savrul(a, t, (0, 0, 0), 8, 40, (2.5, 4.5), 1.2, (.05, .13), ton=(2, 3, 4), yon=(0, -1, 0))
    T.parca('basis', z, s, basis, TOZ)
    T.iz('iz', catlak(RS(50), 2.0, 6, .3, (.2, .4), .35), 2.2, ('4A3A2A', '1A120C'), '000000', lekeler=[(0, 0, .55, 7)], kalin=.12)
    T.bitir()


# ================================================================ Kassokuken: Isshiki: kol gri taş jet motoruna döner (ref), deliklerden açık mavi jet, pistonlu iki yumruk
def j_kassokuken_isshiki():
    T = Teknik('kassokuken_isshiki')
    def kol(a, i, t):                                            # önkol kemiğine bağlı (kemik ekseni Blender −Y): kalın katmanlı taş kabuk + sırtta dört egzoz deliği
        r = RS(1)
        for k in range(5):                                       # üst üste binen taş levhalar (ref: katmanlı gri kabuk)
            y = -.05 - k * .09; w = .2 + k * .02
            P = [V3(math.cos(g) * w * (1 + .15 * r.normal()), y + r.uniform(-.02, .04), math.sin(g) * w * .85) for g in np.linspace(0, 6.283, 9)[:-1]]
            P2 = [V3(p[0] * .8, p[1] - .16, p[2] * .8) for p in P]; V = np.array(P + P2)
            F = [tuple(range(8))[::-1], tuple(range(8, 16))] + [(j, (j + 1) % 8, 8 + (j + 1) % 8, 8 + j) for j in range(8)]
            a.kati(V, F, kon=.008, tonlar=(1, 2, 3))
        for k in range(4):                                       # egzoz: arkaya bakan koyu ağızlı kısa borular
            g = math.pi * .6 + (k - 1.5) * .45; c = V3(math.cos(g) * .2, -.2 - k * .06, math.sin(g) * .2); d = birim(V3(math.cos(g) * .3, 1, math.sin(g) * .3))
            a.ark(np.array([c, c + d * .12, c + d * .22]), .06, .5, oz=.3, kon=.12, kat=3, nab=0, sivri=(0, 0), yan=6, ton=2)
            halka(a, c + d * .22, d, .05, .03, .015, r, 8, 0, (4, 4, 4))
    T.parca('kol', [0], 1., kol, TAS, dongu=True)
    z, s = kare(6, 20)
    def jet(a, i, t):                                            # egzozdan geriye (−Y) fışkıran uzun açık mavi jet çizgileri (ref, 4 m)
        r = RS(10 + i)
        if i == 5: return soluk(a, r)
        b = [.7, 1, .9, .6, .3][i]
        for k in range(4):
            rr = RS(20 + k); x0, z0 = (k - 1.5) * .12, rr.normal(0, .08); L = (3 + rr.uniform(0, 1.5)) * b
            a.ark(np.array([[x0, 0, z0], [x0 * 1.8, -L * .5, z0 * 2], [x0 * 3, -L, z0 * 3]]), [.09 * b, .07 * b, .004], .5, oz=.55, kon=.2, kat=3, nab=0, sivri=(0, 1), yan=5, ton=0)
    T.parca('jet', z, s, jet, JET)
    z, s = kare(7, 20)
    def yumruk(a, i, t):                                         # pistonlu yumruk: iç içe sıkışma halkaları + öne koni çizgiler
        r = RS(30)
        if i == 6: return soluk(a, r)
        b = [.6, 1, .9, .6, .35, .2][i]
        halka(a, (0, 0, 0), (0, 1, 0), .6 + i * .3, .2 * b, .04, r, 18, .12, (0, 1, 2))
        halka(a, (0, .5, 0), (0, 1, 0), 1.0 + i * .45, .26 * b, .04, r, 20, .15, (1, 2, 3))
        for k in range(12): rr = RS(31 + k); g = rr.uniform(0, 6.283); d = birim(V3(math.cos(g) * .4, 1, math.sin(g) * .4)); diken(a, d * .3, d * (1.2 + 1.8 * b), .06 * b + .01, rr, 3, (0, 1, 1))
    T.parca('yumruk', z, s, yumruk, ('FFFFFF', 'F4FAFF', 'D4E4F0', '7890A8', '141C24'))
    z, s = kare(10)
    def toz(a, i, t):
        r = RS(40)
        if i == 9: return soluk(a, r)
        for k in range(7): g = 6.283 * k / 7; q = .5 + t * 3; top(a, (math.cos(g) * q, math.sin(g) * q, .25 + t * .4), .38 * (1 - i / 10) + .04, r, ton=(1, 2, 3), n=3, m=6)
    T.parca('toz', z, s, toz, TOZ)
    T.iz('iz', catlak(RS(50), 2.6, 6, .3, (.2, .4), .35), 2.8, ('4A3A2A', '1A120C'), '000000', kalin=.12)
    T.bitir()


def _top(a, i, R, r):
    """Akimichi topu (ref daburu): koyu küre + ileri dönen kalın tüy taraması (koyu çizgiler) + parlak kenar"""
    th = -6.283 * i / 8
    top(a, (0, 0, 0), R, r, ton=(1, 2, 2), n=10, m=20, kon=.04, boz=.006)
    for k in range(28):
        rr = RS(100 + k); u = birim(rr.normal(0, 1, 3)); x = birim(np.cross(u, [1, 0, 0])); P = np.array([u * R * 1.005 + x * q for q in (-.25, 0, .25)])
        P = dondur(P / np.linalg.norm(P, axis=1, keepdims=True) * R * 1.01, (1, 0, 0), th)
        a.ark(P, .035, .5, oz=.3, kon=.1, kat=2, nab=0, sivri=(1, 1), yan=3, ton=3)


# ================================================================ Daburu Nikudan Sensha: ikisi yan yana yuvarlanan dev top — biri kara, biri koyu kızıl (ref), hendek, yan dönen hız yayları
def j_daburu_nikudan_sensha():
    T = Teknik('daburu_nikudan_sensha'); R = 1.6
    z, s = kare(8, 30)
    T.parca('top_kara', z, s, lambda a, i, t: _top(a, i, R, RS(5)), KARA, dongu=True)
    T.parca('top_kizil', z, s, lambda a, i, t: _top(a, i, R, RS(6)), KIZIL, dongu=True)
    z, s = kare(4, 30)
    def hiz(a, i, t):                                            # topun iki yanında dönen ak yaylar + arkada ince hız çizgileri (döngü)
        r = RS(10 + i)
        for sx in (-1, 1): yay(a, (sx * 1.2, 0, 0), (1, 0, 0), (0, 0, 1), 1.9, i * 1.6, i * 1.6 + 1.8, .18, .04, r, 12, (0, 0, 1))
        for k in range(6): rr = RS(20 + k); x, zz = rr.normal(0, 1.1), rr.uniform(-1.2, 1.2); cizgi(a, (x, -1.6, zz), (x, -3.4 - rr.uniform(0, 1), zz), .05)
    T.parca('hiz', z, s, hiz, ('FFFFFF', 'F6F6F2', 'D8D8D0', '8A8A80', '1A1A16'), dongu=True)
    z, s = kare(12)
    def patla(a, i, t):                                          # ref: topun önünde/altında kırık dişli toprak patlaması + kesek
        r = RS(30)
        if i == 11: return soluk(a, r)
        b = min(1, (i + 1) / 2) * (1 - max(0, i - 6) / 5)
        for k in range(11): rr = RS(31 + k); g = (k / 10 - .5) * 2.6; d = birim(V3(math.sin(g), .5, 1)); diken(a, V3(math.sin(g) * 1.2, .3, 0), V3(math.sin(g) * 1.2, .3, 0) + d * (1 + rr.uniform(0, 1.2)) * b, .22 * b + .01, rr, 4, (1, 2, 3), kon=.012)
        savrul(a, t, (0, .4, 0), 10, 80, (3., 5.), 1.4, (.06, .18), ton=(2, 3, 4), yon=(0, 1, 0))
    T.parca('patla', z, s, patla, TOZ)
    T.iz('hendek', [(np.array([[0, -1.9], [0, 1.9]]), np.array([1.5, 1.5]))] + [(np.array([[sx * .9, -1.9], [sx * .9, 1.9]]), np.array([.35, .35])) for sx in (-1, 1)], 2.0, ('5A4632', '241A10'), '000000', kalin=.35)
    T.bitir()


if __name__ == '__main__': calistir(globals())
