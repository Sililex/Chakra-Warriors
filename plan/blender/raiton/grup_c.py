"""Raiton, 2. tur dili: Denkō Ken, Raigyaku Suihei Choppu, Raijin no Tate, Hatake Raijū Tsuiga, Raisenshō.  bash bl.sh grup_c.py -- id
Oyun kodu raiton_g2.gd (mekanik eski RaitonFXA/B/D ile aynı)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from canli import *
from grup_b import tazi, _isabet, MAVI, TOPRAK, kare15, ZP
RS = lambda k: np.random.default_rng(int(k) + 12001)


def _yuk(T, tohum):
    """elde yük: yumruğa yapışık kısa kıvrık akımlar + dışa kaçan kıl (merkez el)"""
    z, s = kare15(10)
    def topla(a, i, t):
        r = RS(i * 11 + tohum)
        for k in range(3): d = birim(r.normal(0, 1, 3)); simsek(a, d * .05, d * r.uniform(.18, .42), .02, r, 4, .25, .3, 1)
        if i % 3 == 0: simsek(a, (0, 0, 0), (r.normal(0, .3), r.normal(0, .3), -r.uniform(.5, 1.0)), .012, r, 4, .2, .3, 1)
    T.parca('topla', z, s, topla, MAVI, dongu=True)


# ================================================================ Denkō Ken: yumruktan dar koni halinde öne fırlayan altı kalın şimşek
def j_kaminarimon_denko_ken():
    T = Teknik('kaminarimon_denko_ken'); _yuk(T, 100)
    Z = [0, .033, .08, .14, .2, .27, .34]
    def yumruk(a, i, t):                                         # merkez yumruk, +Y ileri
        r = RS(i * 17 + 120)
        if i == 6: return soluk(a, r)
        w = [.09, .14, .11, .08, .05, .025][i]; L = [1.6, 3.2, 3.4, 3.4, 3.0, 2.6][i]
        for k in range(6):
            g = k * 1.047 + r.uniform(-.3, .3); s_ = r.uniform(.1, .55); B = V3(math.cos(g) * s_ * L * .35, L * r.uniform(.75, 1.0), math.sin(g) * s_ * L * .35)
            simsek(a, (0, .05, 0), B, w * (1.2 if k == 0 else r.uniform(.5, .85)), r, 5, .18, .25, 2)
        if i < 4:                                                # yumruk eksenine dik açılan çatırtı: dört kopuk kısa ark (halka değil)
            for k in range(4): g = k * 1.571 + i * .4; A = V3(math.cos(g) * .2, .1, math.sin(g) * .2); simsek(a, A, A + V3(math.cos(g + .6), .15, math.sin(g + .6)) * (.4 + .3 * i), w * .45, r, 4, .25, .3, 1)
        for k in range(8 if i < 4 else 3): r2 = RS(k + 140); d = birim(V3(r2.normal(0, .5), 1, r2.normal(0, .5))); a.kivilcim(d * (.3 + 8 * t), d, .17, .012)
    T.parca('yumruk', Z, .38, yumruk, MAVI)
    _isabet(T, 160); T.bitir()


# ================================================================ Raigyaku Suihei Choppu: yatay el bıçağı, şimşek yayı
def j_raigyaku_suihei_choppu():
    T = Teknik('raigyaku_suihei_choppu'); _yuk(T, 200)
    Z = [0, .033, .066, .10, .15, .21, .28]
    def kesik(a, i, t):                                          # merkez göğüs, +Y ileri; sağdan sola 150° süpürür, 1.7 m yarıçap; dışa kıl çatallar
        r = RS(i * 13 + 220)
        if i == 6: return soluk(a, r)
        u = min(1, (i + 1) / 3.); w = [.07, .1, .1, .075, .045, .02][i]; a0 = -1.3; a1 = a0 + 2.6 * u; R = 1.7
        n = 7; P = [V3(math.sin(a0 + (a1 - a0) * j / (n - 1)) * R, math.cos(a0 + (a1 - a0) * j / (n - 1)) * R, .08 * math.sin(j)) for j in range(n)]
        for j in range(n - 1): simsek(a, P[j], P[j + 1], w * (.5 + .5 * j / (n - 1)), r, 3, .14, .18, 1, bagli=True)
        for k in range(4): j = int(r.integers(1, n)); d = birim(P[j] * [1, 1, 0] + r.normal(0, .3, 3)); simsek(a, P[j], P[j] + d * r.uniform(.4, 1.0), w * .4, r, 4, .22, .3, 1)
    T.parca('kesik', Z, .3, kesik, MAVI)
    dl = lichtenberg(2.6, 6, RS(3), adim=.17, nokta=380, ic=.3, kill=.25, don=.42, sekil=lambda A: A[:, 1] > -.3)
    def patla(a, i, t): parcala(a, None, dl, min(i, 4)); moloz(a, t, dl, 14, 7000, .9)
    T.parca('patla', ZP, .533, patla, TOPRAK)
    T.parca('yarik', [0], 1., lambda a, i, t: (parcala(a, None, dl, 4), moloz(a, .533, dl, 14, 7000, .9)), TOPRAK, dongu=True)
    _isabet(T, 240)
    T.iz('iz', dl, 2.6, ('8E6A44', '10181A'), 'B9DCFF', n=384, kalin=.09, kor_en=.34); T.bitir()


# ================================================================ Raijin no Tate: önde dönen altı yük düğümü, aralarında çatırdayan akım
def j_kaminarimon_raijin_tate():
    T = Teknik('kaminarimon_raijin_tate')
    z, s = kare15(12)
    def kalkan(a, i, t):                                         # dikey düzlem (XZ), yüz +Y; yarıçap 1; düğümler: kalın kısa kökler; komşular arası iki ucu tutunmuş ark
        r = RS(i * 19 + 300); D = [V3(math.cos(k * 1.047 + i * .26), 0, math.sin(k * 1.047 + i * .26)) for k in range(6)]
        for p in D:
            for m in range(4): d = birim(r.normal(0, 1, 3)); simsek(a, p - d * .03, p + d * r.uniform(.12, .22), .03, r, 3, .25, .2, 1)
        for k in range(6):
            if r.uniform() < .8: simsek(a, D[k], D[(k + 1) % 6], .022, r, 4, .18, .2, 1, bagli=True)
        if i % 3 == 0: k = int(r.integers(6)); simsek(a, D[k], D[(k + 3) % 6], .02, r, 5, .2, .25, 1, bagli=True)      # merkezden çapraz atlayan tel
    T.parca('kalkan', z, s, kalkan, MAVI, dongu=True)
    z, s = kare15(6)
    T.parca('yak', z, s, lambda a, i, t: simsek(a, (0, 0, 0), (0, 1, 0), .03, RS(i * 7 + 320), 4, .15, .25, 1, bagli=True), MAVI, dongu=True)   # düğümden mermiye: +Y 0..1, oyunda boy
    T.bitir()


# ================================================================ Hatake Raijū Tsuiga: kılıç ucundan fırlayan iri şimşek tazısı, hedefi ısırır
def j_hatake_raiju_tsuiga():
    T = Teknik('hatake_raiju_tsuiga'); _yuk(T, 400)
    T.parca('kos', np.arange(10) / 24., 10 / 24., lambda a, i, t: tazi(a, i / 10., RS(i * 11 + 420)), MAVI, dongu=True)
    Z = [0, .033, .10, .18, .27, .36, .45]
    def isir(a, i, t):                                           # çeneler hedefe kapanır, akım bedenden yere boşalır
        r = RS(i * 23 + 440)
        if i == 6: return soluk(a, r)
        w = [.16, .13, .1, .075, .045, .02][i]; b = [.7, .35, .2, .2, .2, .2][i]
        for sx in (1, -1): simsek(a, (sx * b, -.6, 1.4), (sx * .05, .3, 1.1), w, r, 4, .18, .2, 1)
        govde(a, (0, 0, 1.2), (r.normal(0, .3), r.normal(0, .3), 0), w, r, .16, .3, tb=0.)
        for k in range(5): g = k * 1.26 + r.uniform(-.3, .3); simsek(a, (0, 0, .03), V3(math.cos(g), math.sin(g), 0) * r.uniform(1.0, 2.2), w * .4, r, 4, .2, .3, 1, tb=0.)
        for k in range(10 if i < 4 else 3): r2 = RS(k + 460); d = birim(r2.normal(0, 1, 3) + [0, 0, .8]); a.kivilcim(V3(0, 0, 1) + d * (.5 + 6 * t) - [0, 0, 5 * t * t], d, .2, .014)
    T.parca('isir', Z, .52, isir, MAVI)
    _isabet(T, 480)
    dl = lichtenberg(2.4, 6, RS(5), adim=.17, nokta=300, ic=.25, kill=.22, don=.42)
    T.iz('iz', dl, 2.4, ('8E6A44', '10181A'), 'B9DCFF', n=384, kalin=.09, kor_en=.34)
    pen = [(np.array([[x, -.20], [x * 1.25, .10], [x * 1.1, .34]]), np.array([.9, .8, .1]), 0) for x in (-.22, 0, .22)]
    T.iz('pati', pen, .55, ('8E6A44', '10181A'), 'B9DCFF', n=128, kalin=.06, lekeler=[(0, -.22, .16, 5)]); T.bitir()


# ================================================================ Raisenshō: şimşek avuçla çapraz kesik, şimşek arkadakilere zincirle atlar
def j_raisensho():
    T = Teknik('raisensho'); _yuk(T, 500)
    Z = [0, .033, .07, .12, .18, .25, .32]
    def carpi(a, i, t):                                          # merkez darbe noktası, +Y ileri: iki kalın çapraz kesik (X), uçlarından kıl, ortada patlama
        r = RS(i * 29 + 520)
        if i == 6: return soluk(a, r)
        w = [.08, .12, .1, .075, .045, .02][i]; L = [.6, 1.1, 1.2, 1.2, 1.1, 1.0][i]
        for sx in (1, -1): simsek(a, (-sx * L, 0, L), (sx * L, .1, -L), w, r, 5, .12, .2, 1, bagli=True)
        for k in range(5): d = birim(r.normal(0, 1, 3) + [0, 1.2, 0]); simsek(a, (0, .05, 0), d * r.uniform(.6, 1.5), w * .5, r, 4, .2, .3, 1)
        for k in range(8 if i < 4 else 3): r2 = RS(k + 540); d = birim(r2.normal(0, 1, 3) + [0, .6, 0]); a.kivilcim(d * (.3 + 7 * t), d, .17, .012)
    T.parca('carpi', Z, .35, carpi, MAVI)
    z, s = kare15(5)
    T.parca('zincir', z, s, lambda a, i, t: simsek(a, (0, 0, 0), (0, 1, 0), .035, RS(i * 7 + 560), 5, .16, .25, 1, bagli=True), MAVI, dongu=True)   # +Y 0..1, oyunda boy
    _isabet(T, 580); T.bitir()


if __name__ == '__main__': calistir(globals())
