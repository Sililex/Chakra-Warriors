"""Raiton, 2. tur dili: Hayabusa Otoshi, Shunrai Konbinēshon, Chidori Eisō, Denji Hōkō (kunai rayı), Kuroi Kaminari.  bash bl.sh grup_k.py -- id
Oyun kodu raiton_g10.gd (mekanik eski RaitonFXB/C ve LightningFX ile aynı)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from canli import *
from grup_b import _isabet, MAVI, TOPRAK, kare15, ZP
from grup_e import _kopru, kunai
from grup_h import KARA
RS = lambda k: np.random.default_rng(int(k) + 39001)
KARA_S = ('FFF6D0', '9A94A8', '30303E', '16161E', '000000')
EMAG = ('FFFFFF', 'C8F0FF', '60B8E8', '205A88', '061828')


# ================================================================ Hayabusa Otoshi: yakala, göğe sür, baş aşağı yere çak
def j_hayabusa_otoshi():
    T = Teknik('hayabusa_otoshi')
    z, s = kare15(8)
    def serit(a, i, t):                                          # hedefe bağlı (ayak z 0, beden 1.8): gövde boyunca dikey uzun hız şimşekleri (düşüşün izi, yukarı uzanır)
        r = RS(i * 7 + 100)
        for k in range(5): g = r.uniform(0, 6.28); q = r.uniform(.35, .6); z0 = r.uniform(-.2, 1.2); simsek(a, (math.cos(g) * q, math.sin(g) * q, z0), (math.cos(g) * q * 1.2, math.sin(g) * q * 1.2, z0 + r.uniform(1.8, 3.2)), .03, r, 3, .1, .1, 1)
    T.parca('serit', z, s, serit, MAVI, dongu=True)
    Z = [0, .033, .07, .12, .18, .26, .35, .45]
    def cak(a, i, t):                                            # merkez yer: üstten (3 m) kalın gövde iner + yerde yıldız gibi koşan kollar + taç
        r = RS(i * 31 + 120)
        if i == 7: return soluk(a, r)
        w = [.14, .2, .16, .11, .07, .04, .02][i]
        if i < 4: govde(a, (0, 0, 3.0), (0, 0, .1), w, r, .12, .2)
        for k in range(7): g = k * .9 + r.uniform(-.2, .2); q = 3.2 * min(1, (i + 1) / 2.); simsek(a, (0, 0, .05), (math.cos(g) * q, math.sin(g) * q, .05), w * .5, r, 5, .15, .3, 1, tb=0.)
        for k in range(10 if i < 5 else 3): r2 = RS(k + 140); d = birim(V3(r2.normal(0, .8), r2.normal(0, .8), r2.uniform(.4, 1))); a.kivilcim(d * (.3 + 8 * t) - [0, 0, 5 * t * t], d, .18, .013)
    T.parca('cak', Z, .5, cak, MAVI)
    dl = lichtenberg(2.8, 7, RS(3), adim=.16, nokta=260, ic=.26, kill=.22, don=.42)
    T.parca('kaya', ZP, .533, lambda a, i, t: (parcala(a, None, dl, min(i, 4), guc=1.5), moloz(a, t, dl, 22, 160, 1.3)), TOPRAK)
    T.parca('yarik', [0], 1., lambda a, i, t: (parcala(a, None, dl, 4, guc=1.5), moloz(a, .533, dl, 22, 160, 1.3)), TOPRAK, dongu=True)
    T.iz('iz', dl, 2.8, ('8E6A44', '10181A'), 'B9DCFF', n=320, kalin=.1, kor_en=.34)
    _isabet(T, 180); T.bitir()


# ================================================================ Shunrai: Konbinēshon Taggu: iki yandan geçen iki şimşek hattı, hedefte çapraz kesik
def j_shunrai_konbineshon():
    T = Teknik('shunrai_konbineshon')
    Z = [0, .033, .07, .12, .18, .25, .33]
    def hat(a, i, t):                                            # 0..1 +Y bel hizası: düz, sert, ince-kalın hat; geride kalan kopuk parçalar
        r = RS(i * 13 + 200)
        if i == 6: return soluk(a, r)
        w = [.06, .08, .06, .04, .025, .012][i]
        for j in range(4):
            if i < 3 or r.random() < .6: simsek(a, (0, j / 4, 0), (0, (j + 1) / 4, 0), w, r, 3, .06, .1, 1, bagli=True)
    T.parca('hat', Z, .36, hat, MAVI)
    Z = [0, .033, .07, .12, .18, .26]
    def kesik(a, i, t):                                          # merkez hedef göğsü: X biçimli iki çapraz kesik (her biri ince yay + kenardan kopan kıl)
        r = RS(i * 17 + 220)
        if i == 5: return soluk(a, r)
        w = [.06, .08, .06, .035, .015][i]
        for s_ in (1, -1):
            P = [V3(s_ * (-1 + 2 * u) * .9, .15 * math.sin(np.pi * u), (1 - 2 * u) * .9) for u in np.linspace(0, 1, 5)]
            for j in range(4): simsek(a, P[j], P[j + 1], w, r, 2, .1, .15, 1, bagli=True)
        for k in range(8 if i < 3 else 2): r2 = RS(k + 240); d = birim(r2.normal(0, 1, 3)); a.kivilcim(d * (.2 + 6 * t), d, .14, .011)
    T.parca('kesik', Z, .3, kesik, MAVI)
    dl = [(np.c_[RS(k + 7).normal(0, .04, 16) + (k - .5) * .3, np.linspace(-1, 1, 16)], np.linspace(.6, .9, 16), 0) for k in range(2)]
    T.iz('iz', dl, 1.0, ('8E6A44', '10181A'), 'B9DCFF', n=384, kalin=.05, kor_en=.3)
    _isabet(T, 260); T.bitir()


# ================================================================ Chidori Eisō: avuçtaki Chidori dar, düz bir mızrağa uzar
def j_chidori_eiso():
    T = Teknik('chidori_eiso')
    z, s = kare15(10)
    def topla(a, i, t):                                          # avuçta sık cıvıltı
        r = RS(i * 11 + 300)
        for k in range(6): d = birim(r.normal(0, 1, 3)); simsek(a, d * .05, d * r.uniform(.2, .4), .02, r, 3, .3, .25, 1)
    T.parca('topla', z, s, topla, MAVI, dongu=True)
    Z = [0, .033, .066, .1, .15, .21, .28, .36]
    def mizrak(a, i, t):                                         # 0..1 +Y (oyunda boy L): ince düz öz + dişli kenar (testere), ucu sivri; yan kıllar az; sonra parçalanır
        r = RS(i * 19 + 320)
        if i == 7: return soluk(a, r)
        w = [.035, .05, .05, .045, .035, .02, .01][i]
        Y = np.linspace(0, 1, 14); P = np.c_[r.normal(0, .004, 14), Y, r.normal(0, .004, 14)]
        if i < 5: a.ark(P, np.maximum(w * np.interp(Y, [0, .1, .9, 1], [.5, 1, .8, .05]) * r.uniform(.8, 1.2, 14), .003), kop=.95, kat=4, sivri=(0, 1), yan=4, nab=0, enaz=.004)
        else:
            for j in range(5): y = r.uniform(0, .9); simsek(a, (0, y, 0), (0, y + .08, 0), w, r, 2, .2, 0, 0)
        for k in range(3): y = r.uniform(.05, .95); simsek(a, (0, y, 0), (r.normal(0, .02), y - .03, r.normal(0, .02)), w * .4, r, 2, .4, 0, 0)
    T.parca('mizrak', Z, .38, mizrak, MAVI)
    Z = [0, .033, .08, .14, .2, .28]
    def uc(a, i, t):                                             # uçta delip geçme: öne dar çatal + kıvılcım
        r = RS(i * 23 + 340)
        if i == 5: return soluk(a, r)
        w = [.05, .07, .05, .03, .015][i]
        for k in range(5): d = birim(V3(r.normal(0, .4), 1, r.normal(0, .4))); simsek(a, (0, 0, 0), d * r.uniform(.6, 1.5), w, r, 3, .2, .2, 1)
        for k in range(8 if i < 3 else 2): r2 = RS(k + 360); d = birim(V3(r2.normal(0, .6), 1, r2.normal(0, .6))); a.kivilcim(d * (.2 + 8 * t), d, .15, .011)
    T.parca('uc', Z, .3, uc, MAVI)
    dl = lichtenberg(1.0, 5, RS(5), adim=.12, nokta=160, ic=.15, kill=.15, don=.42)
    T.iz('iz', dl, 1.0, ('8E6A44', '10181A'), 'B9DCFF', n=192, kalin=.08, kor_en=.3)
    _isabet(T, 380); T.bitir()


# ================================================================ Denji Hōkō: iki elektromanyetik ray arasında hızlanan kunai, hattı delen ışın
def j_kaminarimon_denji_hoko():
    T = Teknik('kaminarimon_denji_hoko')
    z, s = kare15(8)
    def ray(a, i, t):                                            # +Y 0..2.4, x ±.25: iki paralel düz ray (kalın, düz) + aralarında atlayan kısa köprüler + çevreleyen yarım halkalar
        r = RS(i * 7 + 400)
        for x in (-.25, .25): a.ark(np.array([[x, y, 0] for y in np.linspace(0, 2.4, 6)]) + np.c_[np.zeros(6), np.zeros(6), r.normal(0, .005, 6)], .03, kop=.95, kat=3, sivri=(1, 1), yan=4, nab=0, enaz=.008)
        for k in range(3): y = r.uniform(.1, 2.3); simsek(a, (-.25, y, 0), (.25, y + r.normal(0, .05), 0), .02, r, 3, .2, 0, 0, bagli=True)
        for k in range(2):
            y = (i * .3 + k * 1.2) % 2.4; P = [V3(math.cos(g) * .42, y, math.sin(g) * .42) for g in np.linspace(.3, np.pi - .3, 5)]
            for j in range(4): simsek(a, P[j], P[j + 1], .015, r, 2, .15, 0, 0, bagli=True)
    T.parca('ray', z, s, ray, EMAG, dongu=True)
    T.parca('kunai', [0], 1., lambda a, i, t: kunai(a), ('E8EEF4', 'A8B4C2', '6E7A8A', '3E4654', '12161E'), dongu=True)
    Z = [0, .033, .07, .12, .18, .26, .35]
    def isin(a, i, t):                                           # 0..1 +Y (oyunda 40 m): kalın düz öz + çevresinde sarmal dolanan ince kol; sonra iz gibi kopar
        r = RS(i * 13 + 420)
        if i == 6: return soluk(a, r)
        w = [.08, .12, .1, .07, .04, .02][i]
        for j in range(6):
            if i < 3 or r.random() < .55: simsek(a, (0, j / 6, 0), (0, (j + 1) / 6, 0), w, r, 2, .03, 0, 0, bagli=True)
        P = [V3(math.cos(u * 60 + i) * .25, u, math.sin(u * 60 + i) * .25) for u in np.linspace(0, 1, 40)]
        for j in range(39):
            if j % 3: simsek(a, P[j], P[j + 1], w * .25, r, 1, .1, 0, 0, bagli=True)
    T.parca('isin', Z, .38, isin, EMAG)
    Z = [0, .033, .08, .14, .2]
    def cikis(a, i, t):                                          # namlu ağzında halka şok + öne kıvılcım
        r = RS(i * 7 + 440)
        if i == 4: return soluk(a, r)
        R = .4 + 1.4 * t / .2
        for q in range(6): g0 = q * 1.047 + r.uniform(0, .3); P = [V3(math.cos(g) * R, 0, math.sin(g) * R) for g in np.linspace(g0, g0 + .7, 3)]; [simsek(a, P[j], P[j + 1], .04 * (1 - i / 4), r, 1, .1, 0, 0, bagli=True) for j in range(2)]
        for k in range(10 if i < 2 else 3): r2 = RS(k + 460); d = birim(V3(r2.normal(0, .3), 1, r2.normal(0, .3))); a.kivilcim(d * (.2 + 14 * t), d, .2, .012)
    T.parca('cikis', Z, .22, cikis, EMAG)
    _isabet(T, 480); T.bitir()


# ================================================================ Kuroi Kaminari: kalın kara gövdeli şimşek, hedefte kara dallar
def j_kuroi_kaminari():
    T = Teknik('kuroi_kaminari')
    z, s = kare15(8)
    def el(a, i, t):
        r = RS(i * 7 + 500)
        for k in range(2): simsek(a, (0, 0, 0), (r.normal(0, .15), r.normal(0, .15), r.uniform(.3, .6)), .035, r, 3, .25, .2, 1)
    T.parca('el', z, s, el, KARA_S, dongu=True)
    Z = [0, .033, .07, .12, .18, .25, .33, .42]
    def isin(a, i, t):                                           # gerçek boy +Y 0..22 m (oyunda uzatılmaz): kalın kara kırık gövde + ikinci kol + dışa kıl
        r = RS(i * 31 + 520)
        if i == 7: return soluk(a, r)
        w = [.12, .18, .15, .12, .08, .05, .02][i]
        P = [V3(0, u, 0) + (V3(r.normal(0, .35), 0, r.normal(0, .3)) if 0 < u < 22 else 0) for u in np.linspace(0, 22, 15)]
        for j in range(14): simsek(a, P[j], P[j + 1], w, r, 4, .12, .1, 1, bagli=True)
        Q = [V3(0, u, 0) + V3(r.normal(0, .8), 0, r.normal(0, .7)) * math.sin(np.pi * u / 22) for u in np.linspace(0, 22, 9)]
        for j in range(8): simsek(a, Q[j], Q[j + 1], w * .45, r, 4, .15, .15, 1, bagli=True)
        for k in range(6): j = int(r.integers(1, 14)); simsek(a, P[j], P[j] + V3(r.normal(0, 1.), r.uniform(0, .8), r.normal(0, 1.)), w * .35, r, 3, .3, .2, 1)
    T.parca('isin', Z, .45, isin, KARA_S)
    Z = [0, .033, .08, .14, .2, .28, .36]
    def dal(a, i, t):                                            # merkez hedef göğsü: beş kalın kara kol dışa + yere (z -1) iniş
        r = RS(i * 17 + 540)
        if i == 6: return soluk(a, r)
        w = [.14, .18, .13, .09, .05, .02][i]
        for k in range(5): d = birim(V3(r.normal(0, 1), r.normal(0, 1), r.uniform(-.2, 1))); simsek(a, (0, 0, 0), d * r.uniform(1.5, 2.8), w, r, 4, .18, .25, 1)
        govde(a, (0, 0, 0), (r.normal(0, .3), r.normal(0, .3), -1.0), w, r, .15, .25, tb=-1.)
    T.parca('dal', Z, .4, dal, KARA_S)
    dl = lichtenberg(1.8, 6, RS(6), adim=.15, nokta=220, ic=.2, kill=.2, don=.42)
    T.iz('iz', dl, 1.8, ('5A4A3E', '08080C'), '8C8CB0', n=256, kalin=.1, kor_en=.3)
    _isabet(T, 560); T.bitir()


if __name__ == '__main__': calistir(globals())
