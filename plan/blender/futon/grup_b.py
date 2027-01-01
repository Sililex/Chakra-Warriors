"""Fūton grup B (Storm tarzı): Shinkū Gyoku, Toppa, Reppūshō, Kazekiri, Renkūdan. Her birinin biçimi ayrı; ortak olan yalnız boya dili (grup_a).
bash plan/blender/futon/bl.sh grup_b.py -- id"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from canli import *
from grup_a import serit, hiz, RS, fr, TP, RUZGAR, TOPRAK
SOGUK = ('FFFFFF', 'E2F6FF', 'A6D6F2', '5E9CC8', '1C3A5A')      # Shinkū: buz mavisi sıkışmış hava
NANE = ('FFFFFF', 'DFFCEB', '9CEBC0', '52B48C', '154A3A')       # Renkūdan: yeşilimsi
KESIK = ('FFFFFF', 'F0FFFA', 'B8F2E4', '6CC4B4', '173E44')      # Kazekiri: ince, açık


def halka(a, c, ek, R, a0, a1, w, n=14, kop=.5, kat=4, sap=0.):
    """eksene dik yay (hilal): c merkez, ek eksen, a0..a1 açı; sap: yay boyunca eksen yönünde kayma"""
    ek = birim(np.ravel(ek)); x = birim(np.cross(ek, [0, 0, 1.] if abs(ek[2]) < .9 else [1., 0, 0])); y = np.cross(ek, x); g = np.linspace(a0, a1, n)
    P = c + np.outer(np.cos(g), x) * R + np.outer(np.sin(g), y) * R + np.outer(np.linspace(0, sap, n), ek); serit(a, P, w, kop, kat)


def top(a, R, don, w, n=5, kop=.4, r=None):
    """sıkışmış hava topu: farklı eksenlerde dönen hilal yaylar küre gibi sarar"""
    for k in range(n):
        ek = dondur(V3(0, 1, 0), (math.cos(k * 2.4), math.sin(k * 2.4), .3), .5 + k * .7); a0 = don * (1 + .2 * k) + k * 1.9
        halka(a, V3(0, 0, 0), ek, R * (.85 + .15 * fr(k * .37)), a0, a0 + 3.4, w, 14, kop=fr(k * .61) * .8 + .1)


def patla(a, t, R, w, n=10, r=None, kat=4):
    """dışa savrulan hilal parçalar: her biri kendi yönünde yay"""
    u = ss(0, .6, t) ** .6; son = ss(.35, .75, t)
    for k in range(n):
        d = birim(V3(math.cos(k * 2.4) * math.sin(k * 1.3 + .7), math.sin(k * 2.4) * math.sin(k * 1.3 + .7), math.cos(k * 1.3 + .7))); q = birim(np.cross(d, [.3, .2, .9]))
        g = np.linspace(-.9, .9, 10); Rr = R * (.3 + u)
        P = np.array([d * Rr * math.cos(x) + q * Rr * math.sin(x) for x in g])
        serit(a, P, w * (1 - son), kop=fr(k * .7), kat=kat)


def toz_hilal(a, t, n, R, w, tohum, yay=(.15, .6)):
    """yere yapışık, dışa kıvrılan toz hilalleri (çember boyunca)"""
    u = ss(0, .4, t); son = ss(.5, 1., t)
    if son > .97: return
    for k in range(n):
        g0 = k * TP / n + fr(k * .618 + tohum) * .5; g = np.linspace(0, .9, 10); Rr = R * (.4 + .8 * u) + 1.2 * u * g
        P = np.stack([np.cos(g0 + g * .6) * Rr, np.sin(g0 + g * .6) * Rr, yay[0] + yay[1] * u * np.sin(np.pi * g * .8)], 1)
        serit(a, P, w * (1 - son), kop=fr(k * .61), kat=3)


# ================================================================ Shinkū Gyoku: körük nefesiyle dört sıkışmış hava mermisi (buz mavisi dönen top + iki kuyruk)
def j_fuuton_shinkuu():
    T = Teknik('fuuton_shinkuu')
    def mermi(a, i, t):
        top(a, .42, i * .8, .07, 4)
        for k in range(2):                                           # arkaya uzanan burgulu kuyruk (−Y)
            y = np.linspace(.2, 2.6, 12); g = k * math.pi + y * 2.2 + i * .8
            serit(a, np.stack([np.cos(g) * .35 * (1 - y / 3), -y, np.sin(g) * .35 * (1 - y / 3)], 1), .06, kop=.5)
    T.parca('mermi', [i / 15 for i in range(8)], 8 / 15, mermi, SOGUK, dongu=True)
    T.parca('patla', [0, .04, .09, .15, .22, .3, .4], .45, lambda a, i, t: patla(a, t, 1.4, .1, 9), SOGUK)
    def agiz(a, i, t):                                               # ağız önünde bir an açılan körük halkası
        u = ss(0, .2, t); son = ss(.12, .3, t)
        for k in range(3): halka(a, V3(0, .3 + .5 * u, 0), (0, 1, 0), .25 + .6 * u, k * 2.1 + t * 9, k * 2.1 + t * 9 + 1.6, .05 * (1 - son) + .005)
    T.parca('agiz', [0, .05, .1, .16, .24], .3, agiz, SOGUK)
    T.bitir()


# ================================================================ Toppa: küt basınç duvarı + ardında üç kalın ana akım + ince hız çizgileri; yerde tek parça yırtık
def j_futon_toppa():
    T = Teknik('futon_toppa')
    Z = [0, .04, .08, .13, .19, .26, .34, .43, .53, .64]
    def akim(a, i, t):
        r = RS(i * 17 + 40); F = 2 + 18 * ss(0, .3, t); son = ss(.42, .7, t)
        for j in range(5):                                           # basınç duvarı: önde üst üste yatay hilaller (4 m en, 3 m boy)
            z = .3 + j * .62; g = np.linspace(-1, 1, 14); y = F - 1.4 * g ** 2 - .8 * ((z - 1.5) / 1.5) ** 2
            P = np.stack([g * (2.4 + .3 * math.sin(j)), np.maximum(.2, y), np.full(14, z) + .25 * np.sin(g * 3 + j)], 1)
            serit(a, P, (.3 - .02 * j) * (1 - son), kop=.2 + .12 * j)
        for k in range(3):                                           # üç ana akım (dalgalı kalın şerit)
            y = np.linspace(max(.4, F - 9 - 8 * son), F - .8, 16); x = (k - 1) * 1.1 + .25 * np.sin(y * .7 + k * 2 + t * 12); z = 1.5 + (k - 1) * .25 + .2 * np.cos(y * .6 + k)
            if y[-1] - y[0] > .6: serit(a, np.stack([x, y, z], 1), .14 * (1 - .6 * son), kop=.3 + .2 * k)
        for k in range(10):
            b = F * r.uniform(.45, .95); l = r.uniform(2.5, 5); x = r.uniform(-2.2, 2.2); z = r.uniform(.3, 2.8)
            if b - l > .4 and son < .9: hiz(a, V3(x, b - l, z), V3(x * 1.05, b, z), .03, kop=r.uniform(.1, .9))
        if a.n == 0: soluk(a, r)
    T.parca('akim', Z, .75, akim, RUZGAR)
    T.parca('uc', [0, .06, .13, .21, .3, .42, .56], .6, lambda a, i, t: toz_hilal(a, t, 7, 2.2, .14, 3, (.2, 1.2)), RUZGAR)
    r = RS(9); q = np.stack([r.normal(0, .08, 12), np.linspace(-8, 8, 12)], 1)
    T.iz('iz', [(q, np.sin(np.linspace(.3, 2.8, 12)) * 3.5)] + [(np.stack([np.full(8, x) + r.normal(0, .05, 8), np.linspace(-6, 7, 8)], 1), np.sin(np.linspace(.3, 2.8, 8)) * .9) for x in (-1.6, 1.6)], 9, TOPRAK, '000000', n=384, kalin=.08, kor_en=0.)
    T.bitir()


# ================================================================ Reppūshō: çırpıştan çıkan kat kat basınç dilimleri (iç içe ")))" yaylar), çarpınca dilimler açılır
def j_futon_reppusho():
    T = Teknik('futon_reppusho')
    def mermi(a, i, t):
        for j in range(4):                                           # öne bombeli, arkaya doğru büyüyen dilimler
            R = .45 + .28 * j; y = -.45 * j; a0 = i * .5 + j * .8
            for s in (0, math.pi):
                halka(a, V3(0, y, 0), (0, 1, 0), R, a0 + s, a0 + s + 2.4, .07 - .01 * j, 12, kop=.2 + .2 * j, sap=-.25)
    T.parca('mermi', [i / 15 for i in range(6)], .4, mermi, RUZGAR, dongu=True)
    def acil(a, i, t):
        u = ss(0, .35, t) ** .7; son = ss(.25, .55, t)
        for j in range(4):
            R = (.6 + .3 * j) * (1 + 2.2 * u); a0 = j * 1.2 + t * 4
            for s in (0, 2.1, 4.2): halka(a, V3(0, .3 * j * u, 0), (0, 1, 0), R, a0 + s, a0 + s + 1.5, (.08 - .012 * j) * (1 - son) + .004, 10, kop=.2 + .2 * j)
    T.parca('acil', [0, .04, .08, .13, .19, .26, .34], .4, acil, RUZGAR)
    def cirp(a, i, t):                                               # el çırpışı: avuçtan dışa sıçrayan kısa hilaller
        u = ss(0, .15, t); son = ss(.1, .25, t)
        for k in range(6): g = k * TP / 6 + .3; halka(a, V3(0, .1, 0), (math.cos(g), .4, math.sin(g)), .2 + .5 * u, g, g + 1.3, .04 * (1 - son) + .004, 8)
    T.parca('cirp', [0, .04, .09, .15], .25, cirp, RUZGAR)
    T.bitir()


# ================================================================ Kazekiri: tek uzun ince yatay kesik (geniş hilal bıçak), ardında iki ince iz; çarpınca yatay yarık açılır
def j_futon_kazekiri_no_jutsu():
    T = Teknik('futon_kazekiri_no_jutsu')
    def bicak(a, i, t):
        g = np.linspace(-1, 1, 18); x = g * 1.7; y = -.55 * g ** 2 + .05 * math.sin(i * 2); z = .04 * np.sin(g * 4 + i)
        serit(a, np.stack([x, y, z], 1), .22, kop=.4)
        serit(a, np.stack([x * .8, y - .35, z], 1), .08, kop=.6, kat=3)
        for s in (-1, 1): hiz(a, V3(s * 1.55, -.6, 0), V3(s * 1.4, -3.2, 0), .03)
    T.parca('bicak', [i / 15 for i in range(4)], 4 / 15, bicak, KESIK, dongu=True)
    def savur(a, i, t):                                              # el savuruşu: gövde önünde yatay yay
        u = ss(0, .14, t); son = ss(.1, .26, t); a0 = -1.6; a1 = a0 + 2.8 * u + .05
        halka(a, V3(0, 0, 0), (0, 0, 1), 1.1, a0, a1, .09 * (1 - son) + .004, 14)
    T.parca('savur', [0, .03, .07, .12, .18, .25], .3, savur, KESIK)
    def yarik(a, i, t):
        u = ss(0, .12, t); son = ss(.2, .45, t); L = 1.2 + 2.2 * u
        serit(a, np.array([[-L, 0, 0], [-L * .3, .05, .02], [L * .3, .05, -.02], [L, 0, 0]]), .16 * (1 - son) + .004, kat=4)
        for k in range(5): g = (k - 2) * .5; hiz(a, V3(g * L * .5, 0, 0), V3(g * L * .7, .6 + .5 * u, (k - 2) * .25), .03 * (1 - son) + .003)
    T.parca('yarik', [0, .03, .06, .1, .16, .24, .34], .45, yarik, KESIK)
    T.bitir()


# ================================================================ Renkūdan: ağza çekilen hava düğümlenir; düğüm top (iri, yeşilimsi) uçar, çarpınca üç kırbaca çözülür
def j_futon_renkudan():
    T = Teknik('futon_renkudan')
    def cek(a, i, t):                                                # dışarıdan ağıza kıvrılarak çekilen hilaller (yerel 0 = ağız)
        u = ss(0, .4, t)
        for k in range(8):
            g0 = k * TP / 8; R0 = 3 * (1 - u) + .2; g = np.linspace(0, 1, 10); R = R0 + 1.2 * g * (1 - u)
            P = np.stack([np.cos(g0 + g * 1.2) * R, .6 + R * .3 + g * .3, np.sin(g0 + g * 1.2) * R * .6], 1)
            serit(a, P, .07 * (1 - ss(.3, .45, t)) + .004, kop=fr(k * .61))
    T.parca('cek', [0, .05, .1, .16, .22, .29, .36, .44], .45, cek, NANE)
    def topp(a, i, t):
        top(a, 1.25, i * .7, .14, 7)
        for k in range(3): halka(a, V3(0, -.6 - .5 * k, 0), (0, 1, 0), 1.1 - .25 * k, i * .9 + k * 2, i * .9 + k * 2 + 2.6, .07, 12, kop=.5)
    T.parca('top', [i / 15 for i in range(8)], 8 / 15, topp, NANE, dongu=True)
    def coz(a, i, t):                                                # üç kırbaç: dışa savrulan uzun kıvrık şeritler + açılan halka
        u = ss(0, .3, t) ** .7; son = ss(.4, .8, t)
        for k in range(3):
            g0 = k * TP / 3 + .4; s = np.linspace(0, 1, 16); R = .5 + 5.5 * u * s
            P = np.stack([np.cos(g0 + s * 2.2 * (1 - .4 * u)) * R, np.sin(g0 + s * 2.2 * (1 - .4 * u)) * R * .7, .3 + 1.6 * np.sin(np.pi * s) * u], 1)
            serit(a, P, .22 * (1 - son) + .004, kop=.3 + .2 * k)
        patla(a, t, 2.4, .13, 8)
    T.parca('coz', [0, .04, .09, .15, .22, .3, .4, .52, .66], .75, coz, NANE)
    T.parca('yer', [0, .06, .13, .21, .3, .42, .56], .6, lambda a, i, t: toz_hilal(a, t, 8, 2.6, .13, 5), NANE)
    T.bitir()


if __name__ == '__main__': calistir(globals())
