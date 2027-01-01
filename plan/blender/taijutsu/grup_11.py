"""Taijutsu grup 11: Yōjinbō, Uchiha Ryū Kenjutsu, Tsukikage, Konoha Otoshi, Sōshūga.  bash bl.sh grup_11.py -- id
Oyun kodu godot/scripts/combat/fx/taijutsu_g11.gd."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from tai import *
from grup_7 import yaprak, YAPRAK
from grup_10 import kutu

CELIK = ('FFFFFF', 'E8ECF2', 'B4BCC8', '5C6470', '10141C')
YOJIN = ('FFFFFF', 'F0E4FF', 'C09CF8', '6A3CB8', '160A30')           # Yōjinbō: mor kesik
UCHIHA = ('FFFFFF', 'E0F0FF', '78B8FF', '2058D8', '040C30')          # Sasuke'nin kılıcında akan mavi şimşek
KIZIL = ('FFFFFF', 'FF8080', 'E01010', '600000', '100000')
AY = ('FFFFFF', 'FFF8D8', 'F0E098', 'A0B4F0', '1A2040')              # Tsukikage: ay ışığı sarısı, açık mavi kenar
LEE = ('FFFFFF', 'FAFFF0', 'C8E8A8', '5A9A40', '102008')
TOZ = ('D8B888', 'A8845A', '7A5A3A', '4E3824', '1A120C')
SOPA = ('E8D0B0', 'A0704A', '6A452E', '9A9AA0', '140C08')            # nunçaku: kahve sopa, gri halka
KREM = ('FFFFFF', 'FFF8EC', 'F0DCB8', '6A452E', '1A120C')


def simsek(a, A, B, r, w=.03, n=6, sap=.25):
    A = np.asarray(A, float); B = np.asarray(B, float); P = [A + (B - A) * k / n for k in range(n + 1)]
    for k in range(1, n): P[k] = P[k] + r.normal(0, sap * np.linalg.norm(B - A) / n, 3)
    a.ark(np.array(P), w, .5, oz=.5, kon=.35, kat=2, nab=0, sivri=(1, 1), yan=3)


# ================================================================ Yōjinbō: sıra dışı açılarla beş mor kesik
def j_yojinbo():
    T = Teknik('yojinbo')
    def bicak(a, i, t):                                          # el kemiğinin +Z'si (-Y) boyunca 0.9 m bıçak
        kutu(a, (0, -.55, 0), (.025, .9, .07), (1, 1, 2), kon=.007); kutu(a, (0, .06, 0), (.05, .18, .05), (3, 3, 3), kon=.005)
    T.parca('bicak', [0], 1., bicak, CELIK, dongu=True)
    z, s = kare(5)
    def kesik(a, i, t):                                          # 1.8 m yay (−75..75), oyunda her biri başka açıya döner
        r = RS(10)
        if i == 4: return soluk(a, r)
        b = [.6, 1, .65, .3][i]; g0 = math.radians(-75); g1 = g0 + math.radians(150) * min(1, (i + 1) / 2)
        yay(a, (0, 0, 0), (0, 0, 1), (0, 1, 0), 1.8, g0 + max(0, i - 1) * .6, g1, .32 * b, .05, r, 16, (0, 1, 2))
        yay(a, (0, 0, .05), (0, 0, 1), (0, 1, 0), 1.6, g0 + .1, g1 - .1, .08 * b, .03, r, 14, (0, 0, 0))
    T.parca('kesik', z, s, kesik, YOJIN)
    T.bitir()


# ================================================================ Uchiha Ryū Kenjutsu: kılıçta mavi şimşek, iai atılışı, geride ince kesik izi, gecikmeli açılan kesik
def j_uchiha_ryu_kenjutsu():
    T = Teknik('uchiha_ryu_kenjutsu')
    def goz(a, i, t):                                            # kafa kemiğinde iki kızıl göz ışıltısı (yerel: x ±.032, y .065, z .095 → Blender (x, -z, y))
        r = RS(1)
        for sx in (-1, 1): top(a, (sx * .032, -.095, .065), .02, r, ton=(0, 1, 2), n=3, m=6, kon=.004, olc=(1.1, .5, .8))
    T.parca('goz', [0], 1., goz, KIZIL, dongu=True)
    z, s = kare(4, 20)
    def akim(a, i, t):                                           # elden kılıç boyunca (-Y, 1 m) ve çevreye çatallanan mavi şimşek (döngü)
        r = RS(10 + i)
        simsek(a, (0, 0, 0), (0, -1.05, 0), r, .035, 8, .4)
        for k in range(3): p = V3(0, -r.uniform(.1, .9), 0); simsek(a, p, p + r.normal(0, .35, 3), r, .02, 4, .5)
    T.parca('akim', z, s, akim, UCHIHA, dongu=True)
    z, s = kare(6)
    def iz_(a, i, t):                                            # +Y 0..1 boyunca (oyunda uzar) ince ak-mavi kesik çizgisi + üstünde çatallanan kıvılcım
        r = RS(20 + i)
        if i == 5: return soluk(a, r)
        w = .05 * (1 - i / 6)
        a.ark(np.array([[0, 0, 0], [0, .5, 0], [0, 1, 0]]), [.004, w, .004], .5, oz=.6, kon=.4, kat=2, nab=0, sivri=(1, 1), yan=4)
        if i < 3:
            for k in range(3): p = V3(0, r.uniform(.1, .9), 0); simsek(a, p, p + V3(r.normal(0, .1), r.normal(0, .02), r.uniform(.1, .3)), r, .015, 3, .5)
    T.parca('iz', z, s, iz_, UCHIHA)
    z, s = kare(7)
    def kesik(a, i, t):                                          # gecikmeli açılan kesik: yöne dik ak çizgi ikiye ayrılır + dört yana fırlayan şimşek
        r = RS(30 + i)
        if i == 6: return soluk(a, r)
        ay = max(0, i - 2) * .06; w = .06 * (1 - i / 7)
        for sg in ((1, -1) if ay else (0,)): a.ark(np.array([[-1.2, 0, sg * ay], [0, 0, sg * ay], [1.2, 0, sg * ay]]), [.004, w, .004], .5, oz=.6, kon=.4, kat=2, nab=0, sivri=(1, 1), yan=4)
        if i < 4:
            for k in range(4): simsek(a, (0, 0, 0), r.normal(0, 1, 3) * 1.6, r, .03, 5, .4)
    T.parca('kesik', z, s, kesik, UCHIHA)
    z, s = kare(6)
    def toz(a, i, t):
        r = RS(40)
        if i == 5: return soluk(a, r)
        for k in range(3): top(a, (RS(41 + k).uniform(-.4, .4), -t * 1.0, .25 + t * .3), .4 * (1 - i / 6) + .04, r, ton=(0, 1, 2), n=3, m=6)
    T.parca('toz', z, s, toz, TOZ)
    T.bitir()


# ================================================================ Tsukikage: ay ışığı hilali; atılış boyunca soluk ay izleri
def j_tsukikage():
    T = Teknik('tsukikage')
    def katana(a, i, t):                                         # sap ele bağlı kök düğümün +Y'si boyunca (oyunda kök X'te -90 döner): 1 m katana
        kutu(a, (0, .65, 0), (.05, 1.0, .012), (1, 1, 2), kon=.006); kutu(a, (.024, .65, 0), (.01, 1.0, .014), (0, 0, 0), kon=.004)
        kutu(a, (0, .12, 0), (.16, .03, .1), (3, 3, 3), kon=.006); kutu(a, (0, -.08, 0), (.05, .32, .05), (3, 3, 3), kon=.006)
    T.parca('katana', [0], 1., katana, CELIK, dongu=True)
    z, s = kare(5)
    def iz_(a, i, t):                                            # +Y 0..1: atılış yolunda soluk ay ışığı şeritleri (beden boyu)
        r = RS(10)
        if i == 4: return soluk(a, r)
        for k in range(5): x = (k - 2) * .14; zz = .3 + k * .32; a.ark(np.array([[x, 0, zz], [x, .5, zz + .05], [x, 1, zz]]), [.004, .1 * (1 - i / 5), .004], .5, oz=.5, kon=.3, kat=2, nab=0, sivri=(1, 1), yan=4)
    T.parca('iz', z, s, iz_, AY)
    z, s = kare(7)
    def hilal(a, i, t):                                          # eğik düzlemde ortası kalın hilal (1.9 m, ±95) + dışında ince ikinci hilal (2.25 m)
        r = RS(20)
        if i == 6: return soluk(a, r)
        b = [.6, 1, 1, .7, .45, .25][i]; nr = dondur(np.array([[0, 0, 1.]]), (0, 1, 0), math.radians(28))[0]; bas = (1, 0, 0)
        g0 = math.radians(-95); g1 = g0 + math.radians(190) * min(1, (i + 1) / 2)
        yay(a, (0, 0, 0), nr, bas, 1.9, g0 + max(0, i - 2) * .5, g1, .75 * b, .08, r, 22, (0, 1, 2))
        yay(a, (0, 0, 0), nr, bas, 2.25, g0 + .26, g1 - .26, .1 * b, .03, r, 20, (0, 0, 0))
    T.parca('hilal', z, s, hilal, AY)
    z, s = kare(4)
    def vurus(a, i, t):
        r = RS(30)
        if i == 3: return soluk(a, r)
        yildiz(a, (0, 0, 0), .9 * [.6, 1, .5][i], 8, RS(31), .08, .2, (0, 1, 2))
    T.parca('vurus', z, s, vurus, AY)
    T.bitir()


# ================================================================ Konoha Otoshi: havaya sıçrayıp topukla iner; artı biçimli çatlak, yaprak, taş
def j_konoha_otoshi():
    T = Teknik('konoha_otoshi')
    z, s = kare(6)
    def kalkis(a, i, t):
        r = RS(10)
        if i == 5: return soluk(a, r)
        for k in range(6): g = 6.283 * k / 6; q = .4 + t * 2; top(a, (math.cos(g) * q, math.sin(g) * q, .2), .3 * (1 - i / 6) + .04, r, ton=(0, 1, 2), n=3, m=6)
    T.parca('kalkis', z, s, kalkis, TOZ)
    z, s = kare(6)
    def inis(a, i, t):                                           # topuk yayı: başın arkasından öne-aşağı dikey yay (-50 → 170 derece, 1.35 m) + düşüş çizgileri
        r = RS(20)
        if i == 5: return soluk(a, r)
        b = [.6, 1, .9, .5, .3][i]; g1 = math.radians(-50) + math.radians(220) * min(1, (i + 1) / 2)
        yay(a, (0, 0, 0), (1, 0, 0), (0, 0, 1), 1.35, math.radians(-50) + max(0, i - 2) * .6, g1, .5 * b, .06, r, 18, (0, 1, 2))
        for k in range(7): rr = RS(21 + k); x = rr.uniform(-.6, .6); y = .6 + rr.uniform(-.3, .3); z0 = -.5 - t * 6; cizgi(a, (x, y, z0), (x, y, z0 + 2.0), .05 * (1 - i / 6))
    T.parca('inis', z, s, inis, LEE)
    z, s = kare(14)
    def carpma(a, i, t):                                         # yassı çift halka + yukarı koni çarpma çizgileri + yaprak + taş + toz
        r = RS(30)
        if i == 13: return soluk(a, r)
        if i < 5:
            halka(a, (0, 0, .06), (0, 0, 1), .8 + i * .8, .38 * (1 - i / 5), .04, r, 22, .1, (1, 2, 3))
            halka(a, (0, 0, .07), (0, 0, 1), .5 + i * .52, .28 * (1 - i / 5), .04, r, 18, .1, (0, 0, 1))
        if i < 4:
            for k in range(9): g = 6.283 * k / 9; d = birim(V3(math.cos(g) * .4, math.sin(g) * .4, 1)); diken(a, d * .3, d * 1.3 * [.4, 1, .8, .4][i], .07, r, 3, (0, 1, 1))
        for k in range(8): g = 6.283 * k / 8; q = .6 + t * 3; top(a, (math.cos(g) * q, math.sin(g) * q, .35 + t * .3), .45 * max(0, 1 - i / 13) + .05, r, ton=(2, 3, 3), n=3, m=6)
        savrul(a, t, (0, 0, 0), 16, 60, (3., 6.), 2., (.05, .18), ton=(2, 3, 4))
    T.parca('carpma', z, s, carpma, ('FFFFFF', 'FFF8E0', 'EAD8A8', 'A8845A', '1A120C'))
    z, s = kare(12)
    def yap(a, i, t):
        r = RS(40)
        if i == 11: return soluk(a, r)
        for k in range(10): rr = RS(41 + k); d = birim(rr.normal(0, 1, 3) * [1, 1, 0] + V3(0, 0, 1.2)); p = d * t * rr.uniform(3, 5) + V3(math.sin(t * 9 + k) * .2, 0, -3 * t * t); yaprak(a, p, rr.normal(0, 1, 3), rr)
    T.parca('yaprak', z, s, yap, YAPRAK)
    T.iz('iz', [(np.array([[0, -1.6], [0, 1.6]]), np.array([.4, .4])), (np.array([[-1.6, 0], [1.6, 0]]), np.array([.4, .4]))] + catlak(RS(50), 1.4, 6, .3, (.15, .3), .2), 1.8, ('5A4632', '1E140C'), '000000', lekeler=[(0, 0, .5, 7)], kalin=.15)
    T.bitir()


# ================================================================ Sōshūga: iki elde nunçaku; iki fırıl dönüş, bitiriş tekmesi
def j_soshuga():
    T = Teknik('soshuga')
    def nunchaku(a, i, t):                                       # el kemiğinin +Z'si (-Y) boyunca 0.46 m sopa + uçta gri halkalar + sarkan zincir halkaları
        r = RS(1)
        a.ark(np.array([[0, 0, 0], [0, -.46, 0]]), .035, .5, oz=.4, kon=.2, kat=3, nab=0, sivri=(0, 0), yan=8, kt=4)
        for y in (-.02, -.44): halka(a, (0, y, 0), (0, 1, 0), .04, .04, .01, r, 10, 0, (3, 3, 3))
        for k in range(3): top(a, (0, -.5 - k * .035, 0), .02, r, ton=(3, 3, 3), n=3, m=6, kon=.004)
    T.parca('nunchaku', [0], 1., nunchaku, SOPA, dongu=True)
    z, s = kare(4)
    def hiz(a, i, t):
        r = RS(10)
        if i == 3: return soluk(a, r)
        for k in range(9): rr = RS(11 + k); x, z_ = rr.normal(0, .4, 2); y0 = rr.uniform(-1.8, .4) - t * 6; cizgi(a, (x, y0, z_), (x, y0 + rr.uniform(1.2, 2), z_), .04)
    T.parca('hiz', z, s, hiz, KREM)
    z, s = kare(5)
    def firil(a, i, t):                                          # iki yanda eğik düzlemlerde 290 derecelik kahve-krem nunçaku yayları
        r = RS(20)
        if i == 4: return soluk(a, r)
        b = [.6, 1, .65, .3][i]
        for sg in (-1, 1):
            nr = dondur(np.array([[1., 0, 0]]), (0, 1, 0), math.radians(35 * sg))[0]; u = min(1, (i + 1) / 2)
            yay(a, (sg * .35, 0, 0), nr, (0, 0, 1), .8, -2.44, -2.44 + 5.06 * u * sg, .38 * b, .05, r, 20, (3, 2, 1))
    T.parca('firil', z, s, firil, KREM)
    z, s = kare(4)
    def tak(a, i, t):                                            # sopa çarpması: kısa sert çizgiler
        r = RS(30)
        if i == 3: return soluk(a, r)
        for k in range(7): d = birim(RS(31 + k).normal(0, 1, 3)); diken(a, d * .15, d * .8 * [.6, 1, .5][i], .05, r, 3, (0, 1, 1))
    T.parca('tak', z, s, tak, KREM)
    z, s = kare(5)
    def tekme(a, i, t):                                          # bitiriş tekmesi: yatay yay (-100 → 30) 1.3 m
        r = RS(40)
        if i == 4: return soluk(a, r)
        yay(a, (0, 0, 0), (0, 0, 1), (0, 1, 0), 1.3, math.radians(-100), math.radians(-100) + math.radians(130) * min(1, (i + 1) / 2), .45 * [.6, 1, .6, .3][i], .05, r, 14, (0, 1, 2))
    T.parca('tekme', z, s, tekme, KREM)
    z, s = kare(5)
    def son(a, i, t):                                            # hedefte dik halka + öne çizgiler
        r = RS(50)
        if i == 4: return soluk(a, r)
        b = [.6, 1, .65, .3][i]
        halka(a, (0, 0, 0), (0, 1, 0), .5 + t * 4, .22 * b, .04, r, 18, .1, (0, 1, 2))
        for k in range(10): g = 6.283 * k / 10; d = birim(V3(math.cos(g) * .5, 1, math.sin(g) * .5)); diken(a, d * .3, d * 1.8 * b, .07, r, 3, (0, 1, 1))
    T.parca('son', z, s, son, KREM)
    T.bitir()


if __name__ == '__main__': calistir(globals())
