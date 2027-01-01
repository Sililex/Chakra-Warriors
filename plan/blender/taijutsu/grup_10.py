"""Taijutsu grup 10: Chōharite, Kumogakure Ōkami Ringu, Gamadosuzan, Aian Kurō, Issen.  bash bl.sh grup_10.py -- id
Oyun kodu godot/scripts/combat/fx/taijutsu_g10.gd."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from tai import *

AKI = ('FFFFFF', 'D8F0FF', '8CCAF8', '3A7CD0', '0A1A3A')            # Akimichi büyüme chakrası: açık mavi
TOZ = ('D8B888', 'A8845A', '7A5A3A', '4E3824', '1A120C')
KUMO = ('FFFFFF', 'E4EEFF', 'A8C0F0', '4A64A8', '0E1630')           # Kumo kılıç çemberi: çelik mavi
CELIK = ('FFFFFF', 'E8ECF2', 'B4BCC8', '5C6470', '10141C')
KURBAGA = ('FFFFFF', 'DCE2EA', 'A8B2C0', '58606C', '12161C')
SAP = ('E0B048', 'B02A1E', '701410', '3A0806', '0C0202')             # kurbağa kılıcı: kızıl sap, altın balçak
MUHUR = ('FFB040', 'F07818', '1A1210', '0C0806', '000000')
POF = ('FFFFFF', 'EEF0F6', 'C4C8D6', '8288A0', '1A1C28')
KAN = ('FFF0E8', 'E8C8B8', '6A1010', '300404', '0C0000')
AK = ('FFFFFF', 'F6F2EA', 'D8D0C0', '8A8070', '1A1610')
ISSEN = ('FFFFFF', 'D8E8FF', '5A9CFF', '1E4CB0', '040E2A')


def kutu(a, c, b, ton=(0, 1, 2), kon=.01, don=None):
    c = np.asarray(c, float); b = np.asarray(b, float) / 2; V = np.array([[sx, sy, sz] for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]) * b
    if don is not None: V = dondur(V, *don)
    a.kati(V + c, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], kon=kon, tonlar=ton)


def toz_yelpaze(a, t, i, n, g0, g1, q0, q1, R, tohum, son):
    for k in range(n):
        rr = RS(tohum + k); g = math.radians(rr.uniform(g0, g1)); q = rr.uniform(q0, q1) + t * rr.uniform(3, 6)
        top(a, (math.sin(g) * q, math.cos(g) * q, .5 + t * .6), R * max(0, 1 - i / son) * (1 - math.exp(-t * 14)) + .05, RS(tohum), ton=(0, 1, 2), n=3, m=7)


# ================================================================ Chōharite: dev avuç tokadı — yarım daire basınç yayı, önüne savrulan toz
def j_choharite():
    T = Teknik('choharite')
    z, s = kare(4, 20)
    def buhar(a, i, t):                                          # büyüyen elde kabaran mavi chakra tutamları (el kemiğine bağlı; ölçekle büyür)
        r = RS(1 + i)
        for k in range(6): d = birim(RS(2 + k).normal(0, 1, 3)); c = d * .08 + V3(0, 0, .03 * ((i + k) % 4)); top(a, c, .035 + .015 * ((i + k) % 3), r, ton=(0, 1, 2), n=3, m=6, kon=.006)
    T.parca('buhar', z, s, buhar, AKI, dongu=True)
    z, s = kare(6)
    def yay_(a, i, t):                                           # el yüksekliğinde ±100 derece, 4 m yarıçaplı kalın hava yayı
        r = RS(10)
        if i == 5: return soluk(a, r)
        b = [.6, 1, .9, .55, .3][i]; g0 = math.radians(-100); g1 = g0 + math.radians(200) * min(1, (i + 1) / 2)
        yay(a, (0, 0, 0), (0, 0, 1), (0, 1, 0), 4.0, g0, g1, 1.1 * b, .08, r, 24, (0, 1, 2))
        yay(a, (0, 0, .15), (0, 0, 1), (0, 1, 0), 3.4, g0 + .15, g1 - .15, .3 * b, .05, r, 20, (0, 0, 1))
    T.parca('yay', z, s, yay_, AKI)
    z, s = kare(14)
    def toz(a, i, t):
        r = RS(20)
        if i == 13: return soluk(a, r)
        toz_yelpaze(a, t, i, 12, -80, 80, 1.5, 3.0, 1.2, 21, 13)
    T.parca('toz', z, s, toz, TOZ)
    z, s = kare(5)
    def halka_(a, i, t):                                         # avuç önünde ileri itilen basınç halkası
        r = RS(30)
        if i == 4: return soluk(a, r)
        halka(a, (0, t * 6, 0), (0, 1, 0), .8 + t * 4, .2 * (1 - i / 5), .05, r, 22, .1, (0, 1, 2))
    T.parca('halka', z, s, halka_, AKI)
    T.iz('iz', [(np.array([[math.sin(g) * q, math.cos(g) * q] for g in np.linspace(-1.4, 1.4, 9)]), np.full(9, .7)) for q in (1.4, 2.2)] + catlak(RS(40), 2.6, 4, .3, (.2, .4), .3), 3.0, ('6A5440', '2E2218'), '000000', kalin=.2)
    T.bitir()


# ================================================================ Ōkami Ringu: kılıç dönerek iki tam çember çizer
def j_kumogakure_taijutsu_okami_ringu():
    T = Teknik('kumogakure_taijutsu_okami_ringu')
    z, s = kare(7)
    def cember(a, i, t):                                         # 2.4 ve 2.8 m yarıçaplı iki tam yatay kesik çemberi (ikincisi 0.3 m yukarıda, 20 derece geriden)
        r = RS(10)
        if i == 6: return soluk(a, r)
        b = [.6, 1, 1, .7, .45, .25][i]; u = min(1, (i + 1) / 2.5)
        yay(a, (0, 0, 0), (0, 0, 1), (0, 1, 0), 2.4, 0 + max(0, i - 2) * 1.2, 6.2 * u, .35 * b, .05, r, 30, (0, 1, 2))
        yay(a, (0, 0, .3), (0, .05, 1), (0, 1, 0), 2.8, .35 + max(0, i - 2) * 1.2, .35 + 6.2 * u, .22 * b, .04, r, 32, (0, 0, 1))
        if 1 <= i <= 3:
            for k in range(8): g = 6.283 * k / 8 + i; d = V3(math.cos(g), math.sin(g), 0); diken(a, d * 2.4, d * (2.4 + .7 * b), .05, r, 3, (0, 0, 1))
    T.parca('cember', z, s, cember, KUMO)
    T.bitir()


# ================================================================ Gamadosuzan: yerde çağrı mührü, elde dev kurbağa kılıcı belirir, yarım daire biçer
def j_gamadosuzan():
    T = Teknik('gamadosuzan')
    def kilic(a, i, t):                                          # +Y boyunca 6.5 m geniş düz kılıç: gövde, ak ağız, koyu sırt, sivri uç; kızıl sargılı sap, altın balçak
        r = RS(1)
        kutu(a, (0, 3.4, 0), (.12, 5.8, .52), (1, 1, 2), kon=.02)
        kutu(a, (0, 3.4, -.24), (.13, 5.8, .08), (0, 0, 0), kon=.01)
        kutu(a, (0, 3.4, .25), (.14, 5.8, .06), (3, 3, 3), kon=.01)
        a.kati(np.array([[-.06, 6.3, -.28], [.06, 6.3, -.28], [.06, 6.3, .28], [-.06, 6.3, .28], [0, 6.95, -.1]]), [(0, 1, 2, 3), (0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0)], kon=.02, tonlar=(1, 1, 2))
    T.parca('kilic', [0], 1., kilic, KURBAGA, dongu=True)
    def sap(a, i, t):
        r = RS(2)
        a.ark(np.array([[0, -.9, 0], [0, .3, 0]]), .1, .5, oz=.4, kon=.2, kat=3, nab=0, sivri=(0, 0), yan=8, kt=4)
        for k in range(4): kutu(a, (0, -.75 + k * .28, 0), (.13, .05, .19), (3, 3, 3), kon=.006, don=((0, 1, 0), .785))
        halka(a, (0, .38, 0), (0, 1, 0), .34, .2, .08, r, 14, 0, (0, 0, 2))
    T.parca('sap', [0], 1., sap, SAP, dongu=True)
    z, s = kare(8)
    def pof(a, i, t):                                            # çağrı patlaması: opak top kümesi
        r = RS(10)
        if i == 7: return soluk(a, r)
        b = [.5, .9, 1, 1, .8, .5, .25][i]
        for k in range(9): d = birim(RS(11 + k).normal(0, 1, 3) + V3(0, 0, .2)); top(a, d * (.3 + t * 1.6), .5 * b, r, ton=(0, 1, 2), n=3, m=7, kon=.025)
    T.parca('pof', z, s, pof, POF)
    z, s = kare(7)
    def yay_(a, i, t):                                           # dev yatay biçme yayı (6.3 m, +95 → -95 derece) + dışında ince ak ikinci kesik
        r = RS(20)
        if i == 6: return soluk(a, r)
        b = [.6, 1, 1, .7, .45, .25][i]; g1 = math.radians(95); g0 = g1 - math.radians(190) * min(1, (i + 1) / 2)
        yay(a, (0, 0, 0), (0, 0, 1), (0, 1, 0), 6.3, g0, g1 - max(0, i - 2) * .6, 1.7 * b, .1, r, 30, (0, 1, 2))
        yay(a, (0, 0, .15), (0, 0, 1), (0, 1, 0), 6.75, g0 + .05, g1 - .05, .14 * b, .04, r, 30, (0, 0, 0))
    T.parca('yay', z, s, yay_, KURBAGA)
    z, s = kare(14)
    def toz(a, i, t):                                            # yay boyunca sırayla fışkıran toz + taş (5.6 m)
        r = RS(30)
        if i == 13: return soluk(a, r)
        for k in range(7):
            g = math.radians(85 - 170 * k / 6); tk = t - k * .025
            if tk <= 0: continue
            c = V3(math.sin(g) * 5.6, math.cos(g) * 5.6, 0); d = V3(math.sin(g), math.cos(g), 0)
            for m in range(3): top(a, c + d * tk * 2 + V3(0, 0, .4 + tk * .8 + m * .25), .45 * max(0, 1 - i / 13) + .05, r, ton=(0, 1, 2), n=3, m=6)
        savrul(a, t, (0, 4, 0), 10, 50, (3., 5.), 3., (.05, .15), ton=(1, 2, 3))
    T.parca('toz', z, s, toz, TOZ)
    T.iz('muhur', [(np.array([[math.cos(g) * .15, math.sin(g) * .15], [math.cos(g) * 1.9, math.sin(g) * 1.9]]), np.array([.7, .2])) for g in np.linspace(0, 6.283, 9)[:-1]]
         + [(np.array([[math.cos(g) * 1.55, math.sin(g) * 1.55] for g in np.linspace(0, 6.283, 33)]), np.full(33, .5))], 2.0, ('F07818', '1A1210'), 'FFB040', kalin=.12)
    T.iz('oluk', [(np.array([[math.sin(g) * 5.8, math.cos(g) * 5.8] for g in np.linspace(-1.6, 1.6, 17)]), np.full(17, .35))], 6.2, ('3A2C20', '1A120C'), '000000', kalin=.3)
    T.bitir()


# ================================================================ Aian Kurō: kafayı kavrar, havada üç kez sıkar, yere çakar
def j_aian_kuro():
    T = Teknik('aian_kuro')
    z, s = kare(6)
    def kaldir(a, i, t):                                         # yukarı çekilen ak çizgiler + ayak dibinde toz
        r = RS(10)
        if i == 5: return soluk(a, r)
        for k in range(7): rr = RS(11 + k); x, y = rr.normal(0, .35, 2); cizgi(a, (x, y, .6 + t * 5), (x, y, .6 + t * 5 + 1.6), .04 * (1 - i / 6))
        for k in range(5): g = 6.283 * k / 5; q = .4 + t * 1.6; top(a, (math.cos(g) * q, math.sin(g) * q, .2), .3 * (1 - i / 6) + .04, r, ton=(3, 3, 3), n=3, m=6)
    T.parca('kaldir', z, s, kaldir, ('FFFFFF', 'EEF2FA', 'C8D0E0', 'A8845A', '1A1610'))
    z, s = kare(4)
    def sik(a, i, t):                                            # sıkış: içe çöken koyu kızıl çizgiler + yatay ak halka
        r = RS(20)
        if i == 3: return soluk(a, r)
        for k in range(10): d = birim(RS(21 + k).normal(0, 1, 3)); q = 1.1 * (1 - t / .2) + .15; cizgi(a, d * q, d * q * .45, .05)
        halka(a, (0, 0, 0), (0, 0, 1), 1.0 - t * 2.5, .16, .04, r, 18, .1, (0, 0, 1))
    T.parca('sik', z, s, sik, KAN)
    z, s = kare(14)
    def carpma(a, i, t):                                         # yere çakılış: yassı halka + koyu yukarı çarpma dikenleri + toz + taş
        r = RS(30)
        if i == 13: return soluk(a, r)
        if i < 5: halka(a, (0, 0, .06), (0, 0, 1), .6 + i * .75, .32 * (1 - i / 5), .04, r, 22, .12, (0, 1, 2))
        if i < 4:
            for k in range(12): g = 6.283 * k / 12; d = birim(V3(math.cos(g) * .6, math.sin(g) * .6, 1)); diken(a, d * .6, d * 2.0 * [.4, 1, .8, .4][i], .08, r, 3, (3, 3, 3))
        for k in range(8): g = 6.283 * k / 8; q = .6 + t * 3; top(a, (math.cos(g) * q, math.sin(g) * q, .4 + t * .4), .55 * max(0, 1 - i / 13) + .06, r, ton=(0, 1, 2), n=3, m=6)
        savrul(a, t, (0, 0, 0), 8, 60, (3., 6.), 2., (.05, .18), ton=(1, 2, 3))
    T.parca('carpma', z, s, carpma, TOZ)
    T.iz('iz', catlak(RS(40), 1.8, 7, .35, (.2, .4), .3), 2.0, ('4A3A2A', '1E1610'), '000000', lekeler=[(0, 0, 1.3, 9)], kalin=.4)
    T.bitir()


# ================================================================ Issen: göz açıp kapayana dek tek hamle; geride mavi iğ şeritleri, hedefte üç tırtıklı kesik
def j_issen():
    T = Teknik('issen')
    z, s = kare(6)
    def serit(a, i, t):                                          # +Y 0..1 (oyunda boyca uzar): ortada ak öz, çevresinde dört mavi iğ; incelir
        r = RS(10)
        if i == 5: return soluk(a, r)
        k_ = 1 - i / 5
        for k in range(5):
            rr = RS(11 + k); o = V3(rr.uniform(-.25, .25), 0, rr.uniform(-.25, .25)) if k else V3(0, 0, 0); w = (.08 if k == 0 else rr.uniform(.18, .32)) * k_
            a.ark(np.array([o, o + V3(0, .5, 0), o + V3(0, 1, 0)]), [.003, w, .003], .5, oz=.6, kon=.3, kat=3, nab=0, sivri=(1, 1), yan=5, kt=(0 if k == 0 else 1))
    T.parca('serit', z, s, serit, ISSEN)
    z, s = kare(5)
    def varis(a, i, t):                                          # varışta dikey mavi halka (yöne dik)
        r = RS(20)
        if i == 4: return soluk(a, r)
        halka(a, (0, 0, 0), (0, 1, 0), .5 + t * 4, .18 * (1 - i / 5), .04, r, 18, .1, (1, 2, 2))
    T.parca('varis', z, s, varis, ISSEN)
    def bicak(a, i, t):                                          # elde 0.9 m düz bıçak (kemiğin +Z'si = -Y)
        kutu(a, (0, -.5, 0), (.025, .9, .07), (1, 1, 2), kon=.007)
        kutu(a, (0, -.5, -.03), (.027, .9, .015), (0, 0, 0), kon=.004)
        kutu(a, (0, .06, 0), (.05, .18, .05), (3, 3, 3), kon=.005)
    T.parca('bicak', [0], 1., bicak, CELIK, dongu=True)
    z, s = kare(9)
    def kesik(a, i, t):                                          # hedef üstünde üç tırtıklı gri kesik: çizilir, bekler, ikiye ayrılıp söner (düzlem yapana dik)
        r = RS(30)
        if i == 8: return soluk(a, r)
        for k in range(3):
            g = math.radians(-35 + k * 30 + RS(31 + k).uniform(-8, 8)); zc = (k - 1) * .25; u = min(1, max(0, (i - k * .5) / 1.2))
            if u <= 0: continue
            d = V3(math.cos(g), 0, math.sin(g)); P = [d * (-1.2 + 2.4 * j / 8) + V3(0, 0, zc) + V3(0, 0, (.06 if j % 2 else -.06)) for j in range(9)]
            P = np.array(P)[:max(2, int(9 * u))]; ay = max(0, i - 5) * .07
            for sg in ((1, -1) if ay else (0,)): a.ark(P + V3(0, 0, sg * ay), .05 * (1 if not ay else .6), .5, oz=.5, kon=.4, kat=2, nab=0, sivri=(1, 1), yan=4)
    T.parca('kesik', z, s, kesik, CELIK)
    T.bitir()


if __name__ == '__main__': calistir(globals())
