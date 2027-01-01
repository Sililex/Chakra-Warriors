"""Raiton, 2. tur dili: Gian, Jibashi, Shiden, Jūrokuchū Shibari, Chidori Nagashi.  bash bl.sh grup_l.py -- id
Oyun kodu raiton_g11.gd (mekanik eski RaitonFXB/C ile aynı). Uzun kırıklı ışınlar gerçek boyda üretilir (boyuna uzatılınca yassılaşır)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from canli import *
from grup_b import _isabet, MAVI, TOPRAK, kare15, ZP
RS = lambda k: np.random.default_rng(int(k) + 43001)
GIAN = ('E8F0FF', '6A8CF0', '2E4AB0', '14205A', '04081E')      # derin mavi
MOR = ('FBF0FF', 'D8A8FF', '9A5AE0', '4A2280', '160830')


def _isin(a, r, L, w, n, sap, kol=0, kol_boy=(1, 2.5)):
    """gerçek boyda kırık ışın +Y 0..L: n düğüm, yan sapma sap metre; kol: dışa çatallar"""
    P = [V3(0, u, 0) + (V3(r.normal(0, sap), 0, r.normal(0, sap)) if 0 < u < L else 0) for u in np.linspace(0, L, n)]
    for j in range(n - 1): simsek(a, P[j], P[j + 1], w, r, 3, .12, .1, 1, bagli=True)
    for k in range(kol):
        j = int(r.integers(1, n - 1)); d = birim(V3(r.normal(0, 1), r.uniform(.2, 1.), r.normal(0, 1)))
        simsek(a, P[j], P[j] + d * r.uniform(*kol_boy), w * .4, r, 4, .25, .25, 1)
    return P


# ================================================================ Gian: ağızdan fışkıran kalın mızrak ışın, yolunda dallanır
def j_raiton_gian():
    T = Teknik('raiton_gian')
    z, s = kare15(8)
    def agiz(a, i, t):
        r = RS(i * 7 + 100)
        for k in range(4): d = birim(r.normal(0, 1, 3)); simsek(a, d * .04, d * r.uniform(.15, .3), .015, r, 2, .3, 0, 0)
    T.parca('agiz', z, s, agiz, GIAN, dongu=True)
    Z = [0, .033, .07, .12, .18, .25, .33, .42, .5]
    def mizrak(a, i, t):                                         # +Y 0..32: önce uç ilerler (ilk iki kare), kalın gövde + seyrek dallar, sonra kopar
        r = RS(i * 31 + 120)
        if i == 8: return soluk(a, r)
        w = [.16, .24, .22, .18, .14, .09, .05, .02][i]; L = 32 * min(1, (i + 1) / 2.5)
        _isin(a, r, L, w, 12, .35, 8 if i < 6 else 3, (1.5, 3.5))
        if i < 5: _isin(a, RS(i * 31 + 121), L, w * .35, 10, .6)
    T.parca('mizrak', Z, .55, mizrak, GIAN)
    Z = [0, .033, .08, .14, .2, .28, .36]
    def uc(a, i, t):                                             # uçta delip çatallanma (öne)
        r = RS(i * 17 + 140)
        if i == 6: return soluk(a, r)
        w = [.1, .14, .1, .07, .04, .02][i]
        for k in range(6): d = birim(V3(r.normal(0, .6), 1, r.normal(0, .6))); simsek(a, (0, 0, 0), d * r.uniform(1.5, 3.5), w, r, 4, .2, .25, 1)
        for k in range(10 if i < 4 else 2): r2 = RS(k + 160); d = birim(V3(r2.normal(0, .6), 1, r2.normal(0, .6))); a.kivilcim(d * (.3 + 10 * t), d, .2, .013)
    T.parca('uc', Z, .4, uc, GIAN)
    dl = lichtenberg(2.0, 6, RS(3), adim=.15, nokta=220, ic=.2, kill=.2, don=.42)
    T.iz('iz', dl, 2.0, ('8E6A44', '10181A'), '9AB4FF', n=256, kalin=.09, kor_en=.3)
    _isabet(T, 180); T.bitir()


# ================================================================ Jibashi: elden 20 m'lik, gittikçe açılan yoğun mor şimşek kütlesi (sürekli)
def j_raiton_jibashi():
    T = Teknik('raiton_jibashi')
    z, s = kare15(8)
    def topla(a, i, t):
        r = RS(i * 7 + 200)
        for k in range(5): d = birim(r.normal(0, 1, 3)); simsek(a, d * .05, d * r.uniform(.2, .4), .02, r, 3, .3, .2, 1)
    T.parca('topla', z, s, topla, MOR, dongu=True)
    z, s = kare15(10)
    def kutle(a, i, t):                                          # +Y 0..20: 8 kesit, her kesitte 3 düğüm (yarıçap .25 -> 2.6), ardışık kesitler çapraz kollarla bağlı: koni gibi açılan ağ
        r = RS(i * 13 + 220); prev = [V3(0, 0, 0)]
        for s_ in range(1, 9):
            f = s_ / 8.; rad = .25 + f * 2.6; cur = []
            for q in range(3): g = r.uniform(0, 6.28); q_ = rad * math.sqrt(r.random()); cur.append(V3(math.cos(g) * q_, 20 * f + r.uniform(-.8, .8), math.sin(g) * q_ * .75))
            for p0 in prev:
                p1 = cur[int(r.integers(0, 3))]; simsek(a, p0, p1, .1 * (1 - .5 * f) + .03, r, 4, .15, .15, 1, bagli=True)
            prev = cur
        for k in range(6): s_ = r.uniform(2, 19); d = birim(r.normal(0, 1, 3)); simsek(a, (0, s_, 0), V3(0, s_, 0) + d * r.uniform(1, 2.5), .03, r, 3, .3, .2, 1)
    T.parca('kutle', z, s, kutle, MOR, dongu=True)
    dl = lichtenberg(1.4, 6, RS(4), adim=.13, nokta=180, ic=.18, kill=.18, don=.42)
    T.iz('iz', dl, 1.4, ('8E6A44', '10181A'), 'C8A0FF', n=192, kalin=.09, kor_en=.3)
    _isabet(T, 240); T.bitir()


# ================================================================ Shiden: elden hedefe kalın mor akım (28 m gerçek boy, oyunda eşit ölçek)
def j_raiton_shiden():
    T = Teknik('raiton_shiden')
    z, s = kare15(10)
    def topla(a, i, t):
        r = RS(i * 7 + 300)
        for k in range(6): d = birim(r.normal(0, 1, 3)); simsek(a, d * .05, d * r.uniform(.25, .5), .025, r, 3, .3, .2, 1)
    T.parca('topla', z, s, topla, MOR, dongu=True)
    z, s = kare15(8)
    def yer(a, i, t):                                            # ayak dibinde yere kaçan mor kollar (merkez ayak)
        r = RS(i * 11 + 320)
        for k in range(3): g = r.uniform(0, 6.28); simsek(a, (math.cos(g) * .2, math.sin(g) * .2, .05), (math.cos(g) * 1.2, math.sin(g) * 1.2, .05), .025, r, 4, .25, .3, 1, tb=0.)
    T.parca('yer', z, s, yer, MOR, dongu=True)
    Z = [0, .033, .07, .12, .18, .25, .33, .42]
    def akim(a, i, t):                                           # +Y 0..28: kalın mor gövde + ortasında ince beyaz öz + yana altı kol
        r = RS(i * 31 + 340)
        if i == 7: return soluk(a, r)
        w = [.14, .2, .17, .13, .09, .05, .02][i]
        P = _isin(a, r, 28, w, 14, .4, 6 if i < 5 else 2, (1, 2.2))
        if i < 5:
            for j in range(13): simsek(a, P[j], P[j + 1], w * .3, RS(i + j), 1, 0, 0, 0, bagli=True)
    T.parca('akim', Z, .45, akim, MOR)
    Z = [0, .033, .08, .14, .2, .28, .36]
    def uc(a, i, t):                                             # hedefte mor patlama + yere (z -1) kollar
        r = RS(i * 17 + 360)
        if i == 6: return soluk(a, r)
        w = [.1, .14, .1, .07, .04, .02][i]
        for k in range(6): d = birim(r.normal(0, 1, 3)); simsek(a, (0, 0, 0), d * r.uniform(1, 2.2), w, r, 4, .2, .25, 1)
        for k in range(3): g = r.uniform(0, 6.28); simsek(a, (0, 0, 0), (math.cos(g) * 1.4, math.sin(g) * 1.4, -1), w * .5, r, 4, .2, .2, 1, tb=-1.)
    T.parca('uc', Z, .4, uc, MOR)
    dl = lichtenberg(1.4, 6, RS(5), adim=.13, nokta=180, ic=.18, kill=.18, don=.42)
    T.iz('iz', dl, 1.4, ('8E6A44', '10181A'), 'C8A0FF', n=192, kalin=.09, kor_en=.3)
    _isabet(T, 380); T.bitir()


# ================================================================ Jūrokuchū Shibari: hedefin çevresinde on altı şimşek sütunu ve aralarında ağ
def j_raiton_jurokuchu_shibari():
    T = Teknik('raiton_jurokuchu_shibari')
    R = 4.5; S = [V3(math.cos(2 * np.pi * k / 16) * R, math.sin(2 * np.pi * k / 16) * R, 0) for k in range(16)]
    Z = [0, .04, .09, .15, .22]
    def cik(a, i, t):                                            # sütunlar yerden fışkırır (yükseklik 0 -> 4)
        r = RS(i * 7 + 400)
        h = 4.2 * min(1, (i + 1) / 4.)
        for p in S: simsek(a, p, p + [r.normal(0, .05), r.normal(0, .05), h], .07, r, 4, .08, .1, 1, bagli=True, tb=0.)
    T.parca('cik', Z, .28, cik, MAVI)
    z, s = kare15(12)
    def kafes(a, i, t):                                          # 16 dikey sütun (kalın, az kırık) + her karede kayan çapraz ağ (j -> j+5) iki yükseklikte; tepede küçük çatırtı
        r = RS(i * 13 + 420)
        for p in S: simsek(a, p, p + [r.normal(0, .05), r.normal(0, .05), 4.2], .06, r, 4, .08, .1, 1, bagli=True, tb=0.)
        for k in range(5):
            j = (i * 3 + k * 3) % 16; h0, h1 = r.uniform(1, 3.5), r.uniform(1, 3.5)
            simsek(a, S[j] + [0, 0, h0], S[(j + 5) % 16] + [0, 0, h1], .025, r, 6, .12, .1, 1, bagli=True)
        for k in range(4): j = int(r.integers(0, 16)); d = birim(r.normal(0, 1, 3) + [0, 0, .8]); simsek(a, S[j] + [0, 0, 4.2], S[j] + [0, 0, 4.2] + d * .5, .025, r, 2, .3, 0, 0)
    T.parca('kafes', z, s, kafes, MAVI, dongu=True)
    dl = [(np.array([[math.cos(g) * .92, math.sin(g) * .92] for g in np.linspace(a0, a0 + .35, 4)]), np.full(4, .8), 0) for a0 in np.linspace(0, 2 * np.pi, 16, endpoint=False)]
    T.iz('iz', dl, R + .4, ('8E6A44', '10181A'), 'B9DCFF', n=384, kalin=.05, kor_en=.3)
    _isabet(T, 440); T.bitir()


# ================================================================ Chidori Nagashi: bedenden her yöne boşalan akım, yerde yıldız gibi koşan kollar
def j_chidori_nagashi():
    T = Teknik('chidori_nagashi')
    z, s = kare15(10)
    def bosal(a, i, t):                                          # merkez ayak: bedenden (z .4-1.6) 5.5 m'ye üç kalın kol + bedende sürünen akım
        r = RS(i * 7 + 500)
        for k in range(3): g = r.uniform(0, 6.28); simsek(a, (r.normal(0, .15), r.normal(0, .15), r.uniform(.4, 1.6)), (math.cos(g) * 5.5, math.sin(g) * 5.5, r.uniform(.2, 2.8)), .07, r, 6, .12, .15, 1)
        for k in range(4): g = r.uniform(0, 6.28); z0 = r.uniform(.2, 1.6); simsek(a, (math.cos(g) * .3, math.sin(g) * .3, z0), (math.cos(g + 1) * .3, math.sin(g + 1) * .3, z0 + r.uniform(-.3, .3)), .03, r, 2, .25, 0, 0)
    T.parca('bosal', z, s, bosal, MAVI, dongu=True)
    Z = [0, .033, .07, .12, .18, .26, .35]
    def yildiz(a, i, t):                                         # merkez ayak: 14 kol yerde dışa koşar (4.5 m)
        r = RS(i * 13 + 520)
        if i == 6: return soluk(a, r)
        w = [.06, .08, .07, .05, .03, .015][i]; q = 4.5 * min(1, (i + 1) / 2.5)
        for k in range(14): g = 2 * np.pi * k / 14 + r.uniform(-.1, .1); simsek(a, (math.cos(g) * .3, math.sin(g) * .3, .05), (math.cos(g) * q, math.sin(g) * q, .05), w, r, 4, .15, .2, 1, tb=0.)
    T.parca('yildiz', Z, .38, yildiz, MAVI)
    dl = lichtenberg(2.2, 14, RS(6), adim=.15, nokta=260, ic=.18, kill=.2, don=.42)
    T.iz('iz', dl, 2.2, ('8E6A44', '10181A'), 'B9DCFF', n=320, kalin=.09, kor_en=.3)
    _isabet(T, 540); T.bitir()


if __name__ == '__main__': calistir(globals())
