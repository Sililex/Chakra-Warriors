"""Taijutsu grup 2: Ansatsu Jutsu, Chōdan Bakugeki, Nekozume, Chakura-tō: Maichimonji, Ōkashō.  bash bl.sh grup_2.py -- id
Oyun kodu godot/scripts/combat/fx/taijutsu_g2.gd (mekanik eski kayıtla aynı)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from tai import *

GECE = ('FFFFFF', 'E6EEFF', '9CB0E0', '4A5A8C', '0C1020')        # suikast hilali: soğuk beyaz-mavi
SOK = ('FFFFFF', 'F0D0D0', 'B02030', '121216', '2A0608')
TOZ = ('D8B888', 'A8845A', '7A5A3A', '4E3824', '1A120C')
KELEBEK = ('FFFFFF', 'B8ECFF', '5AB8F0', '1E5AA8', '081A3A')     # Chō Mōdo chakrası
KEDI = ('FFFFFF', 'D8F4FF', '80C8F0', '2A6A9A', '08182A')
ASUMA = ('FFFFFF', 'E0F0FF', '8CC4FF', '2F6AC0', '081838')       # Asuma'nın rüzgâr akıtılmış chakra bıçağı
PEMBE = ('FFFFFF', 'FFD0E0', 'F080A8', '8A2850', '200814')       # Sakura'nın chakrası
CIM = ('9CC050', '6E9A3C', '8A6A48', '4E3A26', '140E08')          # sökülen zemin levhası: çimli üst, toprak yan


# ================================================================ Ansatsu Jutsu: yerden dikine silinip hedefin arkasında belirir, geniş ince hilalle biçer
def j_ansatsu_jutsu():
    T = Teknik('ansatsu_jutsu')
    z, s = kare(6)
    def kaybol(a, i, t):                                         # kaybolduğu yerde yukarı fırlayan ince dikey çizgiler + kısa toz
        r = RS(10)
        if i == 5: return soluk(a, r)
        for k in range(8):
            g = r.uniform(0, 6.28); q = r.uniform(.15, .55); z0 = r.uniform(0, .8) + t * 6 * r.uniform(.7, 1.3); L = r.uniform(.9, 1.7) * (1 - i / 6)
            cizgi(a, (math.cos(g) * q, math.sin(g) * q, z0), (math.cos(g) * q, math.sin(g) * q, z0 + L), .03)
        for k in range(3): g = 6.283 * k / 3; top(a, (math.cos(g) * (.3 + t * 2), math.sin(g) * (.3 + t * 2), .2), .3 * (1 - i / 6) + .04, r, ton=(1, 2, 3), n=3, m=6)
    T.parca('kaybol', z, s, kaybol, GECE)
    z, s = kare(6)
    def belir(a, i, t):                                          # belirdiği yere çöken toz
        r = RS(20)
        if i == 5: return soluk(a, r)
        for k in range(5): g = 6.283 * k / 5 + .4; q = .35 + t * 2.6; top(a, (math.cos(g) * q, math.sin(g) * q, .18), .32 * (1 - i / 6) + .05, r, ton=(1, 2, 3), n=3, m=6)
    T.parca('belir', z, s, belir, TOZ)
    z, s = kare(7)
    def hilal(a, i, t):                                          # yatay geniş ince hilal (-110..+60 derece, 1.7 m) + içinde ikinci ince yay
        r = RS(30 + i)
        if i == 6: return soluk(a, r)
        g0 = math.radians(-110); g1 = g0 + math.radians(170) * min(1, (i + 1) / 2.5); b = [.6, 1, 1, .8, .5, .3][i]
        yay(a, (0, 0, 0), (0, 0, 1), (1, 0, 0), 1.7, g0 + max(0, i - 3) * .5, g1, .26 * b, .03, r, 16, (0, 1, 2))
        if i < 5: yay(a, (0, 0, .08), (0, .1, 1), (1, 0, 0), 1.3, g0 + .3, g1 - .1, .08 * b, .02, r, 12, (0, 0, 1))
    T.parca('hilal', z, s, hilal, GECE)
    z, s = kare(6)
    def sok(a, i, t):                                            # isabette kara ince şok dikenleri + kızıl kıymıklar
        r = RS(40)
        if i == 5: return soluk(a, r)
        yildiz(a, (0, 0, 0), .7 + .15 * i, 10, RS(41), .06, .1, (3, 3, 3), cek=False)
        for k in range(7): d = birim(RS(50 + k).normal(0, 1, 3)); p = d * (.3 + t * 3); diken(a, p, p + d * .18, .04, r, 3, (2, 2, 2))
    T.parca('sok', z, s, sok, SOK)
    T.bitir()


# ================================================================ Chōdan Bakugeki: kelebek kanatları, gökten inen dev yumruk, mavi chakra dilleri patlar
def j_chodan_bakugeki():
    T = Teknik('chodan_bakugeki')
    z, s = kare(8)
    def kanat(a, i, t):                                          # sırttan iki uzun sivri üst kanat + iki ince alt kuyruk (+Y = sırt arkası); çırpar
        r = RS(3); ac = .45 + .2 * math.sin(6.283 * i / 8)
        for sx in (-1, 1):
            for (boy, en, yuk, uz) in ((1.6, .55, .9, .25), (1.05, .22, -.5, .2)):
                g = sx * (ac + (.15 if yuk < 0 else 0)); u = V3(math.sin(g) * boy, math.cos(abs(g)) * .3 + uz, yuk * boy * .9)
                kok = V3(sx * .05, 0, 0); orta = kok + u * .55 + V3(0, 0, en * .5)
                for (A, B, C, ton) in ((kok, orta, kok + u, (1, 2, 3)), (kok, kok + u, kok + u * .5 - V3(0, 0, en * .5), (1, 2, 3))):
                    q = np.array([A, B, C]); n = birim(np.cross(B - A, C - A)) * .03; a.kati(np.vstack([q - n, q + n]), [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], kon=.02, tonlar=ton)
                for k in range(2): m = kok + u * (.35 + .25 * k) + V3(0, 0, en * .1); top(a, m, en * .16, r, ton=(3, 3, 3), n=3, m=6, kon=.01)   # kanattaki koyu leke
    T.parca('kanat', z, s, kanat, KELEBEK, dongu=True)
    z, s = kare(6, 20)
    def yumruk(a, i, t):                                         # yumruğu saran mavi chakra alevi: kısa sivri diller
        r = RS(10 + i)
        for k in range(9): d = birim(r.normal(0, 1, 3) + V3(0, 0, .6)); diken(a, d * .06, d * r.uniform(.2, .38) + V3(0, 0, .1), .06, r, 4, (0, 1, 2), egri=r.uniform(-.3, .3))
    T.parca('yumruk', z, s, yumruk, KELEBEK, dongu=True)
    z, s = kare(5)
    def cizgi_(a, i, t):                                         # inişte gökten aşağı hız çizgileri (0..9 m yukarıda)
        r = RS(20)
        if i == 4: return soluk(a, r)
        for k in range(9): g = r.uniform(0, 6.28); q = r.uniform(1, 2.6); z0 = r.uniform(5, 8) - i * 1.5; cizgi(a, (math.cos(g) * q, math.sin(g) * q, z0), (math.cos(g) * q, math.sin(g) * q, z0 + r.uniform(2.5, 4.5)), .06)
    T.parca('cizgi', z, s, cizgi_, KELEBEK)
    z, s = kare(11)
    def patla(a, i, t):                                          # merkezden 5 m dikilen chakra sütunu + dışa eğik 12 dil, sonra yere sinip söner
        r = RS(30)
        if i == 10: return soluk(a, r)
        b = [.4, .85, 1, 1, .95, .85, .7, .5, .3, .15][i]
        diken(a, (0, 0, 0), (0, 0, 5.2 * b), 1.0 * b + .1, r, 6, (0, 1, 2), kon=.04)
        for k in range(12):
            g = 6.283 * k / 12 + RS(31 + k).uniform(0, .3); q = RS(31 + k).uniform(2, 4); d = birim(V3(math.cos(g), math.sin(g), 1.6))
            p = V3(math.cos(g) * q, math.sin(g) * q, 0); diken(a, p, p + d * RS(32 + k).uniform(3, 4.6) * b, .45 * b + .05, r, 4, (0, 1, 2), egri=.15)
        if i < 4: yildiz(a, (0, 0, 1.2), 3. * [.5, 1, .9, .6][i], 10, RS(33), .1, .2, (0, 0, 1))
    T.parca('patla', z, s, patla, KELEBEK)
    z, s = kare(14)
    def moloz(a, i, t):                                          # dışa fırlayan kaya + yere yayılan toz halkası
        r = RS(40)
        if i == 13: return soluk(a, r)
        savrul(a, t, (0, 0, 0), 18, 400, (4., 8.), 4., (.1, .4), ton=(1, 2, 3))
        for k in range(14): g = 6.283 * k / 14; q = 2 + t * 9; top(a, (math.cos(g) * q, math.sin(g) * q, .6), 1.2 * (1 - i / 14) + .1, r, ton=(1, 2, 3), n=3, m=7)
    T.parca('moloz', z, s, moloz, TOZ)
    r = RS(60); T.iz('iz', catlak(r, 5.5, 10, .45, (.25, .5), .35) + [(np.array([[0, 0], [.01, 0]]), np.array([1., 1.]))], 6.0, ('5A4632', '2A1E14'), '5AB8F0', lekeler=[(0, 0, 2.2, 9)], kalin=.4)
    T.bitir()


# ================================================================ Nekozume: kedi pençesi — her vuruşta üç paralel kıvrık çizik
def j_nekozume():
    T = Teknik('nekozume')
    z, s = kare(6)
    def pence(a, i, t):                                          # yapana bakan düzlemde (+Y normal) çapraz üç çizik, yukarıdan aşağı çekilir
        r = RS(10 + i)
        if i == 5: return soluk(a, r)
        b = [.5, 1, 1, .7, .4][i]; uz = min(1, (i + 1) / 2)
        for j in range(3):
            o = V3((j - 1) * .2, 0, 0); g0 = 1.0; g1 = g0 - 1.6 * uz
            yay(a, o + V3(-.9, 0, 0), (0, 1, 0), (1, 0, .0), 1.1 - j * .05, g0, g1, .07 * b, .03, r, 10, (0, 1, 2))
    T.parca('pence', z, s, pence, KEDI)
    T.bitir()


# ================================================================ Chakura-tō: Maichimonji — rüzgâr akıtılmış chakra bıçağı 15 m'lik tek düz hatta uzanır
def j_chakura_to_maichimonji():
    T = Teknik('chakura_to_maichimonji')
    z, s = kare(3, 25)
    def bicak(a, i, t):                                          # elde (-Y = kemiğin +Z) titreşen ince yaprak bıçak: beyaz öz, mavi bant
        r = RS(1 + i); w = [.05, .065, .045][i]
        a.ark(np.array([[0, .02, 0], [0, -.25, 0], [0, -.7, 0], [0, -.95, 0]]), [.01, w, w * .8, .004], .5, oz=.45, kon=.3, kat=4, nab=0, sivri=(1, 1), yan=6)
        for k in range(3): y = -r.uniform(.2, .8); cizgi(a, (r.normal(0, .03), y, w * 1.3), (r.normal(0, .03), y - .25, w * 1.6), .012)
    T.parca('bicak', z, s, bicak, ASUMA, dongu=True)
    Z = [0, .035, .07, .12, .19, .26, .33, .4, .46]
    def hat(a, i, t):                                            # +Y 0..15: 0.07 sn'de uzanır, tutulur, incelip söner; iki yanında rüzgâr çizikleri, ucunda hilal
        r = RS(20 + i)
        if i == 8: return soluk(a, r)
        L = 15 * [.4, 1, 1, 1, 1, 1, 1, 1][i]; w = [.12, .14, .13, .12, .08, .05, .03, .015][i]
        a.ark(np.array([[0, 0, 0], [0, L * .1, 0], [0, L * .85, 0], [0, L, 0]]), [.01, w, w, .004], .5, oz=.45, kon=.25, kat=4, nab=0, sivri=(1, 1), yan=4)
        for k in range(4):
            sx = (.25 + .2 * k) * (1 if k % 2 == 0 else -1); zz = RS(k).uniform(-.2, .2); y0 = L * (.05 + .1 * k + .1 * max(0, i - 3))
            if y0 < L * .9: cizgi(a, (sx, y0, zz), (sx * 1.1, L * .95, zz), .035 * (1 - i / 9))
        if 1 <= i <= 6: yay(a, (0, L - .6, 0), (0, 0, 1), (0, 1, 0), 1.4, -1.2, 1.2, .16 * (1 - i / 8), .05, r, 12, (0, 1, 2))
    T.parca('hat', Z, .5, hat, ASUMA)
    T.iz('iz', [(np.array([[0, -1.95], [0, 1.95]]), np.array([1., .3]))], 2.0, ('3A4452', '141820'), '000000', kalin=.06)
    T.bitir()


# ================================================================ Ōkashō: havadan inen yumruk; göçük, dikilen çimli levhalar, kaya ve toz
def j_okasho():
    T = Teknik('okasho')
    z, s = kare(4, 20)
    def topla(a, i, t):                                          # yumruğa doğru çekilen pembe chakra çizgileri
        r = RS(10 + i)
        for k in range(6): d = birim(r.normal(0, 1, 3)); q = r.uniform(.45, .85); cizgi(a, d * q, d * q * .25, .025)
    T.parca('topla', z, s, topla, PEMBE, dongu=True)
    z, s = kare(7)
    def darbe(a, i, t):                                          # beyaz kara konturlu büyük yıldız + içinde pembe yıldız
        r = RS(20)
        if i == 6: return soluk(a, r)
        b = [.5, 1, .95, .8, .55, .3][i]
        yildiz(a, (0, 0, .7), 3.4 * b, 14, RS(21), .1, .14, (0, 0, 1))
        yildiz(a, (0, 0, .7), 2.2 * b, 9, RS(22), .14, .2, (2, 2, 3))
    T.parca('darbe', z, s, darbe, PEMBE)
    Z = [0, .033, .066, .1, .15, 3.0, 3.2, 3.4, 3.6]
    def levha(a, i, t):                                          # göçüğün çevresinde dikilip içe yatan çimli zemin levhaları; 3 sn sonra geri gömülür
        r = RS(30)
        for k in range(12):
            rr = RS(31 + k); g = 6.283 * (k + rr.uniform(-.3, .3)) / 12; q = rr.uniform(2.2, 5.8); w = rr.uniform(1.2, 2.2); l = rr.uniform(1.4, 2.6); tilt = math.radians(rr.uniform(28, 58))
            yuk = [-.9, -.3, .15, .1, .1, .1, -.3, -.8, -1.4][i] + .3 * tilt
            o = V3(math.cos(g), math.sin(g), 0); y = V3(-math.sin(g), math.cos(g), 0); c = o * q + V3(0, 0, yuk)
            P = []                                              # ref refs/okasho/0: levhalar sivri, kırık uçlu dikilir (iç kenarda tepe)
            uc = rr.uniform(.6, 1.3) * l
            for (u, v) in ((l / 2, -w / 2), (l / 2, w / 2), (-l / 2, w * .35), (-l / 2 - uc, rr.uniform(-.2, .2) * w), (-l / 2, -w * .35)):
                h = -u * math.sin(tilt)                         # iç kenar (merkeze yakın) yukarıda
                P.append(c + o * u * math.cos(tilt) + y * v + V3(0, 0, h))
            P = np.array(P); n = V3(0, 0, .34); a.kati(np.vstack([P, P - n]), [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (0, 5, 6, 1), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 9, 4), (4, 9, 5, 0)], kon=.03, tonlar=(0, 2, 3), esik=(.5, .05))
    T.parca('levha', Z, 3.7, levha, CIM)
    z, s = kare(14)
    def moloz(a, i, t):
        r = RS(40)
        if i == 13: return soluk(a, r)
        savrul(a, t, (0, 0, 0), 22, 500, (5., 10.), 3., (.1, .5), ton=(1, 2, 3))
        for k in range(16): g = 6.283 * k / 16; q = 1.5 + t * 8; top(a, (math.cos(g) * q, math.sin(g) * q, .5), .8 * (1 - i / 14) + .08, r, ton=(1, 2, 3), n=3, m=7)
    T.parca('moloz', z, s, moloz, TOZ)
    r = RS(60); T.iz('iz', catlak(r, 4.4, 11, .45, (.25, .5), .4), 4.5, ('5A4632', '2A1E14'), '000000', lekeler=[(0, 0, 1.6, 11)], kalin=.35)
    T.bitir()


calistir(globals())
