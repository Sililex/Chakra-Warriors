"""Taijutsu grup 6: Hisenken, Hien, Daibyō Sogeki, Tsūtenkyaku, Tsunoori.  bash bl.sh grup_6.py -- id
Oyun kodu godot/scripts/combat/fx/taijutsu_g6.gd."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from tai import *

CELIK = ('FFFFFF', 'E8ECF2', 'B4BCC8', '5C6470', '10141C')
SAP = ('C8A870', '8A6A3A', '5A4024', '2E200E', '0E0A04')
RUZGAR = ('FFFFFF', 'E0F4FF', '8ED0F8', '3A86C8', '0A2038')      # Asuma'nın rüzgâr chakrası
LACI = ('FFFFFF', 'C8D8FF', '4C78E8', '14205A', '04081C')         # büyük kedi pençesi: lacivert-mavi
TOZ = ('D8B888', 'A8845A', '7A5A3A', '4E3824', '1A120C')
KAYA = ('B8A088', '8A7258', '5E4A36', '3A2C20', '120C08')
KEMIK = ('FFF8E8', 'E8DCC0', 'B8A47C', '6A5A40', '1A140A')        # boynuz
SOK = ('FFFFFF', 'E0E0E0', '9A9A9A', '161414', '060404')


def kutu(a, c, b, ton, kon=.01, don=None):
    c = np.asarray(c, float); b = np.asarray(b, float) / 2; V = np.array([[sx, sy, sz] for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]) * b
    if don is not None: V = dondur(V, *don)
    a.kati(V + c, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], kon=kon, tonlar=ton)


# ================================================================ Hisenken: dönerek uçan kılıç, yay çizip geri döner
def j_hisenken():
    T = Teknik('hisenken')
    z, s = kare(6, 30)
    def kilic(a, i, t):                                          # +X boyunca kılıç (2.2 m), Z ekseninde döner + iki dönüş yayı
        r = RS(1); g = -6.283 * i / 6; D = lambda V: dondur(np.asarray(V, float), (0, 0, 1), g)
        # kılıcın kendisi oyundaki nodachi modeli (kural: silahın modeli varsa o); burada yalnız dönüş yayları
        yay(a, (0, 0, 0), (0, 0, 1), (1, 0, 0), 1.6, g - 4.4, g - 1.6, .22, .03, r, 14, (0, 1, 2))
        yay(a, (0, 0, 0), (0, 0, 1), (1, 0, 0), 1.15, g - 1.2, g + 1.6, .14, .025, r, 12, (1, 1, 2))
    T.parca('kilic', z, s, kilic, CELIK, dongu=True)
    z, s = kare(5)
    def kesik(a, i, t):                                          # hedefte çapraz iki ak kesik (yapana bakan düzlem)
        r = RS(10)
        if i == 4: return soluk(a, r)
        b = [.6, 1, .7, .35][i]
        for sx in (-1, 1): cizgi(a, (-.8 * sx * .9, 0, -.8 * .45), (.8 * sx * .9, 0, .8 * .45), .09 * b)
    T.parca('kesik', z, s, kesik, CELIK)
    T.bitir()


# ================================================================ Hien (Asuma): chakra bıçağına rüzgâr akar, namlu uzar; çevresinde sarmal rüzgâr
def j_hien():
    T = Teknik('hien')
    z, s = kare(4, 20)
    def bicak(a, i, t):                                          # el kemiğinin +Z'si = Blender -Y: 0.1 -> 1.15 sivri namlu + iki sarmal rüzgâr şeridi (döner)
        r = RS(1 + i); Y = -np.linspace(.1, 1.15, 10); w = .09 * (1 - np.linspace(0, 1, 10) ** 2.2) + .006
        a.ark(np.c_[np.zeros(10), Y, np.zeros(10)], w, .5, oz=.45, kon=.25, kat=4, nab=0, sivri=(0, 1), yan=4)
        for sg in (1, -1):
            u = np.linspace(0, 1, 18); g = sg * u * 6.283 * 1.6 + i * 1.57; R = .07 + .06 * u
            a.ark(np.c_[np.cos(g) * R, -(.05 + u * 1.25), np.sin(g) * R], .018 * (1 - u * .6), .5, oz=.5, kon=.3, kat=3, nab=0, sivri=(1, 1), yan=3)
    T.parca('bicak', z, s, bicak, RUZGAR, dongu=True)
    z, s = kare(4)
    def savur(a, i, t):                                          # namlu doğarken elde kısa rüzgâr yayları
        r = RS(10 + i)
        if i == 3: return soluk(a, r)
        for k in range(2): g0 = r.uniform(0, 6.28); yay(a, (0, 0, 0), birim(r.normal(0, 1, 3)), (1, 0, 0), .35, g0, g0 + 2.2, .05 * (1 - i / 4), .015, r, 10, (0, 1, 2))
    T.parca('savur', z, s, savur, RUZGAR)
    T.bitir()


# ================================================================ Daibyō Sogeki: dev kedi pençesi — dört lacivert çizik, ak yıldız, yerde pençe izi
def j_daibyo_sogeki():
    T = Teknik('daibyo_sogeki')
    z, s = kare(4)
    def topla(a, i, t):                                          # elde toplanan küçük lacivert pençe yayları
        r = RS(10 + i)
        if i == 3: return soluk(a, r)
        for k in range(3): g0 = r.uniform(0, 6.28); yay(a, (0, 0, 0), birim(r.normal(0, 1, 3)), (1, 0, 0), .38, g0, g0 + 2.4, .06, .02, r, 10, (1, 2, 2))
    T.parca('topla', z, s, topla, LACI)
    z, s = kare(7)
    def pence(a, i, t):                                          # 52 derece yatık dört kalın pençe yayı (+Y'ye dik düzlemde) + ak-kara diken yıldızı
        r = RS(20)
        if i == 6: return soluk(a, r)
        b = [.5, 1, 1, .85, .6, .3][i]; ax = V3(math.cos(math.radians(52)), 0, math.sin(math.radians(52))); nr = birim(np.cross(ax, (0, 1, 0)))
        for k in range(4):
            o = nr * (k - 1.5) * .3; g1 = -1.2 + 2.4 * min(1, (i + 1 + k * .3) / 2)
            yay(a, o + V3(0, -.6, 0), nr, (0, 1, 0), 1.5, -1.2, g1, .2 * b, .06, r, 14, (1, 2, 2))
        if i < 3: yildiz(a, (0, 0, 0), 2.6 * [.6, 1, .8][i], 16, RS(21), .06, .3, (0, 0, 0))
    T.parca('pence', z, s, pence, LACI)
    T.iz('iz', [(np.array([[x - .5, -1.8], [x + .5, 1.8]]), np.array([.4, 1., ])) for x in (-.6, -.2, .2, .6)], 2.0, ('3A4058', '141828'), '000000', kalin=.12)
    T.bitir()


# ================================================================ Tsūtenkyaku: gökten inen topuk, yeri boyuna yarar; kenarlar dikilir, kıymıklar fışkırır
def j_tsutenkyaku():
    T = Teknik('tsutenkyaku')
    z, s = kare(5)
    def inis(a, i, t):                                           # inen bacağın dikey yayı + yukarıdan inen ak çizgiler
        r = RS(10)
        if i == 4: return soluk(a, r)
        yay(a, (0, 0, 0), (1, 0, 0), (0, 0, 1), 1.4, .5, .5 - 2.6 * min(1, (i + 1) / 2), .24 * [.7, 1, .7, .35][i], .06, r, 14, (0, 1, 2))
        for k in range(4): x = RS(11 + k).uniform(-.5, .5); z0 = 3 - t * 12; cizgi(a, (x, .4, z0), (x, .4, z0 + 2.4), .045)
    T.parca('inis', z, s, inis, ('FFFFFF', 'FFF6E8', 'D8C8A8', '6A5A40', '1A140A'))
    Z = [0, .033, .066, .1, .15, 2.6, 2.8, 3.0, 3.1]
    def dudak(a, i, t):                                          # boyuna yarığın (+Y ±5 m) iki kenarında dışa yatarak kalkan kaya dudakları; sonra gömülür
        r = RS(20)
        if i == 8: return soluk(a, r)
        yuk = [-.5, -.1, .06, .06, .06, -.2, -.5, -.8][i]
        for k in range(10):
            yy = (k - 4.5) * 1.15
            if abs(yy) < 1.4: continue
            for sx in (-1, 1):
                rr = RS(21 + k * 2 + (sx > 0)); tilt = math.radians(rr.uniform(18, 34)); c = V3(sx * .4, yy, yuk); P = []
                for (u, v) in ((-.3, -.45), (.3, -.45), (.3, .45), (-.3, .45)): P.append(c + V3(sx * u * math.cos(tilt), v, -u * math.sin(tilt) * 1))
                P = np.array(P); n = V3(0, 0, .22); a.kati(np.vstack([P, P - n]), [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], kon=.02, tonlar=(0, 1, 2))
    T.parca('dudak', Z, 3.2, dudak, KAYA)
    z, s = kare(16)
    def kiymik(a, i, t):                                         # fışkıran sivri kaya kıymıkları (9-15 m/sn) + toz halkası
        r = RS(30)
        if i == 15: return soluk(a, r)
        for k in range(14):
            rr = RS(31 + k); d = birim(rr.normal(0, 1, 3) * [1, 1, 0]); v = d * rr.uniform(1, 3.5) + V3(0, 0, rr.uniform(9, 15)); p = d * rr.uniform(0, .8) + v * t + V3(0, 0, .3 - 11 * t * t)
            if p[2] < -.2: p[2] = -.2
            e = birim(v + V3(0, 0, -22 * t)); diken(a, p - e * .3 * rr.uniform(.5, 1.1), p + e * .4 * rr.uniform(.5, 1.1), .1, r, 4, (0, 1, 2))
        for k in range(10): g = 6.283 * k / 10; q = .6 + t * 4; top(a, (math.cos(g) * q, math.sin(g) * q, .4), .6 * max(0, 1 - i / 12) + .05, r, ton=(0, 1, 2), n=3, m=6)
    T.parca('kiymik', z, s, kiymik, TOZ)
    T.iz('iz', [(np.array([[0, -1.95], [.06, -.8], [-.05, .5], [0, 1.95]]), np.array([.5, 1, 1, .5]))] + catlak(RS(40), .9, 8, .3, (.15, .3), .2), 2.0, ('5A4632', '1E140C'), '000000', kalin=.1)
    T.bitir()


# ================================================================ Tsunoori: başta beliren iki boynuzla hücum
def j_tsunoori():
    T = Teknik('tsunoori')
    def boynuz(a, i, t):                                         # kafa kemiğine bağlı iki kıvrık boynuz (kemiğin +Y'si yukarı = Blender +Z, +Z ileri = Blender -Y)
        r = RS(1)
        for sx in (-1, 1):
            diken(a, V3(sx * .1, -.12, .06), V3(sx * .22, -.42, .32), .07, r, 6, (0, 1, 2), kon=.012, egri=.25 * sx)
            top(a, V3(sx * .1, -.12, .06), .07, r, ton=(2, 3, 3), n=3, m=6, kon=.008)
    T.parca('boynuz', [0], 1., boynuz, KEMIK, dongu=True)
    z, s = kare(8)
    def kalkis(a, i, t):                                         # hücum başında geriye savrulan iri toz
        r = RS(10)
        if i == 7: return soluk(a, r)
        for k in range(6): x = RS(11 + k).uniform(-.6, .6); q = .3 + t * 4.5; top(a, (x, -q, .45 + t * .6), .55 * (1 - i / 8) + .06, r, ton=(0, 1, 2), n=3, m=6)
    T.parca('kalkis', z, s, kalkis, TOZ)
    z, s = kare(3, 20)
    def hiz(a, i, t):
        r = RS(20 + i)
        for k in range(6): x = r.uniform(-.7, .7); h = r.uniform(.3, 1.6); y0 = -r.uniform(1.6, 2.6); cizgi(a, (x, y0, h), (x, y0 + r.uniform(1.8, 2.6) * .5, h), .05)
    T.parca('hiz', z, s, hiz, ('FFFFFF', 'FFF2D8', 'D8B888', '7A5A3A', '1A120C'), dongu=True)
    z, s = kare(6)
    def gore(a, i, t):                                           # boynuz isabeti: iki dikey yay + kara diken yıldızı
        r = RS(30)
        if i == 5: return soluk(a, r)
        b = [.6, 1, .8, .5, .3][i]
        for sx in (-1, 1): yay(a, (sx * .25, -.8, 0), (1, 0, sx * .2), (0, 1, 0), 1.0, 0, 1.9 * min(1, (i + 1) / 2), .14 * b, .04, r, 12, (0, 1, 2))
        if i < 4: yildiz(a, (0, 0, 0), 1.6 * b, 11, RS(31), .07, .2, (3, 3, 3), cek=False)
    T.parca('gore', z, s, gore, SOK)
    T.iz('iz', [(np.array([[x, -1.6], [x * 1.3, 1.6]]), np.array([.5, 1.])) for x in (-.3, .3)] + catlak(RS(40), 1.3, 5, .2, (.2, .4), .3), 1.8, ('6A5440', '2E2218'), '000000', kalin=.18)
    T.bitir()


calistir(globals())
