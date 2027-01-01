"""Taijutsu grup 5: Dankoku, Yūkōju, Suiken, Dainamikku Entorī, Hayanie.  bash bl.sh grup_5.py -- id
Oyun kodu godot/scripts/combat/fx/taijutsu_g5.gd."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from tai import *

SIS = ('FFFFFF', 'E2F0EA', '9CC0B0', '4A7262', '0A1812')          # Zabuza'nın sisli çeliği
TOZ = ('D8B888', 'A8845A', '7A5A3A', '4E3824', '1A120C')
KAYA = ('B8A088', '8A7258', '5E4A36', '3A2C20', '120C08')
SAKURA = ('FFFFFF', 'FFE0EC', 'F8A0C0', 'B85080', '30101C')
AMBER = ('FFFFFF', 'FFEFC8', 'F0B860', 'A06020', '281404')
GUY = ('FFFFFF', 'E8FFE0', '80D870', '2E7A30', '081A08')
SOK = ('FFFFFF', 'E0E0E0', '9A9A9A', '161414', '060404')


# ================================================================ Dankoku (Zabuza): sıçrayış, Kubikiribōchō ile gökten iniş, krater ve kalkan levhalar
def j_dankoku():
    T = Teknik('dankoku')
    z, s = kare(8)
    def kesik(a, i, t):
        r = RS(1)
        if i == 7: return soluk(a, r)
        kubi(a, 0, 0, 3.4, .1, 2.3, .95, u0=max(0, (i - 2) / 5) * .95, u1=max(min(1, (i + 1) / 2.5), max(0, (i - 2) / 5) * .95 + .05), ton=(0, 1, 2), kal=.06)
    T.parca('kesik', z, s, kesik, SIS)
    z, s = kare(8)
    def sicra(a, i, t):                                          # sıçrayışta dışa savrulan toz + topak
        r = RS(10)
        if i == 7: return soluk(a, r)
        for k in range(10): g = 6.283 * k / 10; q = .4 + t * 3.5; top(a, (math.cos(g) * q, math.sin(g) * q, .2 + t * .4), .3 * (1 - i / 8) + .05, r, ton=(0, 1, 2), n=3, m=6)
        savrul(a, t, (0, 0, 0), 6, 20, (2., 4.), 1.5, (.04, .1), ton=(1, 2, 3))
    T.parca('sicra', z, s, sicra, TOZ)
    Z = [0, .033, .066, .1, .15, 1.1, 1.3, 1.5]
    def levha(a, i, t):                                          # krater kenarından dışa yatan 8 levha + kılıcın açtığı yarıkta (+Y) 6 levha; sonra gömülür
        r = RS(20)
        if i == 7: return soluk(a, r)
        yuk = [-.6, -.15, .1, .08, .08, -.2, -.6][i]
        def lv(c, o, w, l, tilt):
            y = V3(-o[1], o[0], 0); P = []
            for (u, v) in ((-l / 2, -w / 2), (l / 2, -w / 2), (l / 2, w / 2), (-l / 2, w / 2)): P.append(c + o * u * math.cos(tilt) + y * v + V3(0, 0, -u * math.sin(tilt) + yuk + .3 * tilt))
            P = np.array(P); n = V3(0, 0, .25); a.kati(np.vstack([P, P - n]), [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], kon=.025, tonlar=(0, 1, 2))
        for k in range(8): rr = RS(21 + k); g = 6.283 * k / 8 + rr.uniform(-.15, .15); o = V3(math.cos(g), math.sin(g), 0); lv(o * rr.uniform(1.3, 1.8), o, rr.uniform(.9, 1.4), rr.uniform(.9, 1.3), math.radians(rr.uniform(30, 50)))
        for k in range(6): rr = RS(31 + k); lv(V3(rr.uniform(-.3, .3), (k - 1) * .8, 0), V3(1 if k % 2 else -1, 0, 0), rr.uniform(.6, .9), .7, math.radians(35))
    T.parca('levha', Z, 1.6, levha, KAYA)
    z, s = kare(14)
    def toz(a, i, t):                                            # dışa yuvarlanan büyük toz halkası + topaklar
        r = RS(40)
        if i == 13: return soluk(a, r)
        for k in range(14): g = 6.283 * k / 14; q = 1.4 + t * 6; top(a, (math.cos(g) * q, math.sin(g) * q, .4 + t * .3), .7 * (1 - i / 14) + .08, r, ton=(0, 1, 2), n=3, m=7)
        savrul(a, t, (0, 0, 0), 16, 400, (4., 8.), 3., (.06, .2), ton=(1, 2, 3))
    T.parca('toz', z, s, toz, TOZ)
    T.iz('iz', catlak(RS(50), 3.2, 9, .35, (.2, .45), .3), 3.5, ('42342A', '1E1610'), '000000', lekeler=[(0, 0, 1.1, 9)], kalin=.3)
    T.bitir()


# ================================================================ Yūkōju: yumruk-tekme-tekme, sonra hedefin altından sakura yaprakları fışkırıp sarmal yükselir
def j_yukoju():
    T = Teknik('yukoju')
    z, s = kare(12)
    def yaprak(a, i, t):                                         # 14 akış: yerden sarmal yükselen yaprak dizileri (u^2 * 5.5 m), sonra dağılır
        r = RS(10)
        if i == 11: return soluk(a, r)
        for k in range(14):
            a0 = 6.283 * k / 14; r0 = .3 + (k % 4) * .4
            for j in range(4):
                u = min(1, t / .4) - j * .08
                if u <= 0: continue
                p = V3(math.cos(a0 + u * 1.5) * r0, math.sin(a0 + u * 1.5) * r0, u * u * 5.5) + (V3(math.cos(a0) * (t - .4) * 3, math.sin(a0) * (t - .4) * 3, -(t - .4) * 2) if t > .4 else 0)
                e = birim(RS(11 + k * 4 + j).normal(0, 1, 3)); diken(a, p - e * .09, p + e * .11, .07, r, 3, (0, 1, 2), kon=.01, egri=.3)
    T.parca('yaprak', z, s, yaprak, SAKURA)
    z, s = kare(14)
    def girdap(a, i, t):                                         # 0.6 m yükseklikte dönen geniş yaprak çemberi
        r = RS(20)
        if i == 13: return soluk(a, r)
        for k in range(22):
            g = 6.283 * k / 22 + t * 7; q = 1.8 * (.6 + .4 * min(1, t * 4)); p = V3(math.cos(g) * q, math.sin(g) * q, .6 + .4 * math.sin(k + t * 5) + t * 1.2)
            e = birim(V3(-math.sin(g), math.cos(g), .3)); diken(a, p - e * .1, p + e * .12, .07, r, 3, (0, 1, 2), kon=.01, egri=.3)
    T.parca('girdap', z, s, girdap, SAKURA)
    z, s = kare(4)
    def vurus(a, i, t):
        r = RS(30)
        if i == 3: return soluk(a, r)
        yildiz(a, (0, 0, 0), .7 * [.6, 1, .5][i], 7, RS(31), .12, .25, (0, 1, 2), yassi=((0, 1, 0), .4))
    T.parca('vurus', z, s, vurus, SAKURA)
    T.bitir()


# ================================================================ Suiken (sarhoş yumruk): yalpalayan darbelerde dönen sarmal izli patlama
def j_suiken():
    T = Teknik('suiken')
    z, s = kare(6)
    def vurus(a, i, t):                                          # amber yıldız + çevresinde yalpa sarmalı (yapana bakan düzlem)
        r = RS(10)
        if i == 5: return soluk(a, r)
        b = [.6, 1, .9, .6, .3][i]
        yildiz(a, (0, 0, 0), .9 * b, 8, RS(11), .12, .25, (0, 1, 2), yassi=((0, 1, 0), .3))
        u = np.linspace(0, 1, 20); g = u * 9.4 + i * .8; R = (.3 + u * .9) * (.6 + .4 * min(1, i / 2))
        P = np.c_[np.cos(g) * R, -.05 + u * .0, np.sin(g) * R]; a.ark(P, .05 * (1 - u * .7) * b + .008, .5, oz=.5, kon=.28, kat=3, nab=0, sivri=(1, 1), yan=4)
    T.parca('vurus', z, s, vurus, AMBER)
    T.bitir()


# ================================================================ Dainamikku Entorī (Guy): uçan tekmeyle giriş
def j_dainamikku_entori():
    T = Teknik('dainamikku_entori')
    z, s = kare(8)
    def kalkis(a, i, t):                                         # sıçrama yerinden geriye (-Y) savrulan toz + taş
        r = RS(10)
        if i == 7: return soluk(a, r)
        for k in range(5): x = r.uniform(-.5, .5); q = .3 + t * 4.5; top(a, (x, -q, .3 + t * 1.2), .45 * (1 - i / 8) + .06, r, ton=(0, 1, 2), n=3, m=6)
        savrul(a, t, (0, 0, 0), 6, 20, (2., 4.), .6, (.04, .1), yon=(0, -3, 0))
    T.parca('kalkis', z, s, kalkis, TOZ)
    z, s = kare(3, 20)
    def hiz(a, i, t):                                            # uçan bedenin çevresinde, arkaya (-Y) uzanan yeşil-ak hız çizgileri
        r = RS(20 + i)
        for k in range(7): x = r.uniform(-.9, .9); h = r.uniform(.2, 1.8); y0 = -r.uniform(.5, 1.2); cizgi(a, (x, y0, h), (x, y0 - r.uniform(2.2, 3.6), h), .05)
    T.parca('hiz', z, s, hiz, GUY, dongu=True)
    z, s = kare(7)
    def darbe(a, i, t):                                          # isabet: tekmeye dik geniş yeşil-ak disk yıldızı + kara ince şok dikenleri + ileri çizgiler
        r = RS(30)
        if i == 6: return soluk(a, r)
        b = [.5, 1, 1, .8, .55, .3][i]
        yildiz(a, (0, -.3, 0), 2.0 * b, 16, RS(31), .12, .2, (0, 1, 2), yassi=((0, 1, 0), .12))
        for k in range(14): d = birim(RS(40 + k).normal(0, 1, 3)); diken(a, d * .3 * b, d * 2.4 * b, .04, r, 3, (3, 3, 3))
        for k in range(6): rr = RS(50 + k); o = V3(rr.uniform(-.6, .6), 0, rr.uniform(-.5, .6)); cizgi(a, o + V3(0, t * 6, 0), o + V3(0, t * 6 + 2.6 * b, 0), .05)
    T.parca('darbe', z, s, darbe, GUY)
    T.iz('iz', [(np.array([[x, -1.6], [x * 1.3, 1.6]]), np.array([.5, 1.])) for x in (-.2, .2)] + catlak(RS(60), 1.2, 5, .2, (.2, .4), .3), 1.6, ('6A5440', '2E2218'), '000000', kalin=.14)
    T.bitir()


# ================================================================ Hayanie: dürtüp havaya kaldırma, yere çakma
def j_hayanie():
    T = Teknik('hayanie')
    z, s = kare(5)
    def durt(a, i, t):                                           # dürtüş: dört uzun ak çubuk yıldız + kara şok dikenleri
        r = RS(10)
        if i == 4: return soluk(a, r)
        b = [.6, 1, .7, .35][i]
        for g in range(4): d = V3(math.cos(g * 1.571 + .4), 0, math.sin(g * 1.571 + .4)); diken(a, d * .02, d * .9 * b, .07 * b, r, 4, (0, 1, 2))
        for k in range(10): d = birim(RS(11 + k).normal(0, 1, 3)); diken(a, d * .25, d * 1.0 * b, .03, r, 3, (3, 3, 3))
    T.parca('durt', z, s, durt, SOK)
    z, s = kare(3, 20)
    def yukari(a, i, t):                                         # kalkan bedenin altından yukarı kara çizgiler (döngü)
        r = RS(20 + i)
        for k in range(5): d = birim(r.normal(0, 1, 3) * [1, 1, 0]) * r.uniform(.2, .55); cizgi(a, d + V3(0, 0, -.4), d + V3(0, 0, -.4 + r.uniform(1.2, 1.8)), .04, ton=3, bant=3, kt=4)
    T.parca('yukari', z, s, yukari, SOK, dongu=True)
    z, s = kare(4)
    def asagi(a, i, t):                                          # çakılırken yukarıdan inen kara çizgiler
        r = RS(30)
        if i == 3: return soluk(a, r)
        for k in range(5): d = birim(RS(31 + k).normal(0, 1, 3) * [1, 1, 0]) * RS(36 + k).uniform(.2, .6); z0 = 2.4 - t * 10; cizgi(a, d + V3(0, 0, z0), d + V3(0, 0, z0 + 2.2), .045, ton=3, bant=3, kt=4)
    T.parca('asagi', z, s, asagi, SOK)
    z, s = kare(10)
    def carpma(a, i, t):                                         # yere çakılış: yatay toprak dikenleri halkası + taş
        r = RS(40)
        if i == 9: return soluk(a, r)
        b = [.5, 1, 1, .9, .8, .6, .45, .3, .15][i]
        for k in range(14): g = 6.283 * k / 14 + RS(41 + k).uniform(-.2, .2); d = V3(math.cos(g), math.sin(g), RS(42 + k).uniform(.05, .35)); diken(a, d * .4 * b, d * 2.2 * b * RS(43 + k).uniform(.6, 1), .16 * b, r, 4, (0, 1, 2))
        savrul(a, t, (0, 0, 0), 12, 50, (2., 5.), 1.5, (.05, .14), ton=(1, 2, 3))
    T.parca('carpma', z, s, carpma, TOZ)
    T.iz('iz', catlak(RS(60), 1.5, 8, .3, (.2, .4), .3), 1.6, ('5A4632', '2A1E14'), '000000', lekeler=[(0, 0, .5, 8)], kalin=.2)
    T.bitir()


calistir(globals())
