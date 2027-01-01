"""Raiton, 2. tur dili: Doroppu Kikku, Iwa Nadare, Raido Hashiri, Sorei no Kane, Chidori Senbon.  bash bl.sh grup_i.py -- id
Oyun kodu raiton_g8.gd (mekanik eski RaitonFXB/D ile aynı)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from canli import *
from grup_b import _isabet, MAVI, TOPRAK, kare15, ZP
from grup_e import _kopru
RS = lambda k: np.random.default_rng(int(k) + 31001)
KARA = ('F4F4FF', '8C8CA8', '30303E', '16161E', '000000')


# ================================================================ Doroppu Kikku: zırhlı topuk havadan iner, yere çakılır
def j_doroppu_kikku():
    T = Teknik('doroppu_kikku')
    z, s = kare15(8)
    def topuk(a, i, t):                                          # ayağa bağlı: bacak boyunca (z 0 -> -.9) geri savrulan kıl kuyruk
        r = RS(i * 7 + 100)
        for k in range(3): simsek(a, (r.normal(0, .06), 0, 0), (r.normal(0, .15), -r.uniform(.5, 1.), r.uniform(-.2, .4)), .03, r, 4, .2, .2, 1)
    T.parca('topuk', z, s, topuk, MAVI, dongu=True)
    Z = [0, .033, .07, .12, .18, .25, .33, .42]
    def cakil(a, i, t):                                          # merkez çarpma (yer z -1): aşağı kalın yelpaze, yere yayılan kollar, öne kıvılcım
        r = RS(i * 29 + 120)
        if i == 7: return soluk(a, r)
        w = [.12, .18, .14, .1, .07, .04, .02][i]
        for k in range(5): g = k * 1.26 + r.uniform(-.2, .2); simsek(a, (0, 0, 0), (math.cos(g) * 1.2, math.sin(g) * 1.2 + .4, -1.0), w, r, 4, .15, .2, 1, tb=-1.)
        for k in range(6): g = r.uniform(0, 6.28); q = r.uniform(1.4, 2.8) * min(1, (i + 1) / 2.); simsek(a, (0, 0, -.98), (math.cos(g) * q, math.sin(g) * q, -.98), w * .5, r, 4, .2, .3, 1, tb=-1.)
        for k in range(10 if i < 4 else 2): r2 = RS(k + 140); d = birim(V3(r2.normal(0, .7), r2.uniform(.2, 1), r2.uniform(.1, .8))); a.kivilcim(d * (.3 + 7 * t) - [0, 0, 4 * t * t], d, .16, .012)
    T.parca('cakil', Z, .45, cakil, MAVI)
    dl = lichtenberg(1.6, 6, RS(3), adim=.14, nokta=220, ic=.2, kill=.18, don=.42)
    T.parca('kaya', ZP, .533, lambda a, i, t: (parcala(a, None, dl, min(i, 4)), moloz(a, t, dl, 14, 160, .9)), TOPRAK)
    T.iz('iz', dl, 1.6, ('8E6A44', '10181A'), 'B9DCFF', n=256, kalin=.09, kor_en=.3)
    _isabet(T, 180); T.bitir()


# ================================================================ Iwa Nadare: yamaca giden şimşek kayayı koparır, kaya çığı aşağı yuvarlanır
def kaya_iri(a, r):
    """yuvarlanan iri kaya: 6 katlı, 8 köşeli, düzensiz (çapı ~1 m; oyunda boyutlanır)"""
    n, K = 8, 6; V = []
    for k in range(K):
        u = k / (K - 1); z = -.5 + u; q = math.sin(np.pi * (.08 + .84 * u)) * .5
        for m in range(n): g = m * 2 * np.pi / n + r.uniform(-.15, .15); V.append(V3(math.cos(g) * q * r.uniform(.75, 1.15), math.sin(g) * q * r.uniform(.75, 1.15), z + r.normal(0, .05)))
    V += [V3(0, 0, -.55), V3(0, 0, .55)]; b, t_ = K * n, K * n + 1
    F = [g for k in range(K - 1) for m in range(n) for g in ((k * n + m, k * n + (m + 1) % n, (k + 1) * n + (m + 1) % n), (k * n + m, (k + 1) * n + (m + 1) % n, (k + 1) * n + m))]
    F += [(m, b, (m + 1) % n) for m in range(n)][::1] + [((K - 1) * n + m, (K - 1) * n + (m + 1) % n, t_) for m in range(n)]
    a.kati(np.array(V), F, kon=.02, tonlar=(0, 1, 2), kop=.98)


def j_iwa_nadare():
    T = Teknik('iwa_nadare')
    _kopru(T, 'dalga', 200, .06, 0, False, [0, .04, .09, .15, .22, .3], .35, 5)
    for k in range(3): T.parca('kaya%d' % k, [0], 1., lambda a, i, t, k=k: kaya_iri(a, RS(220 + k)), TOPRAK, dongu=True)
    z, s = kare15(8)
    def tel(a, i, t):                                            # kayalar arası / kaya üstü ince tel (kaya merkezli, r ~.6)
        r = RS(i * 11 + 240)
        for k in range(2): d = birim(r.normal(0, 1, 3)); e = birim(r.normal(0, 1, 3)); simsek(a, d * .5, e * .7, .02, r, 3, .25, .2, 1)
    T.parca('tel', z, s, tel, MAVI, dongu=True)
    dl = lichtenberg(3.0, 7, RS(4), adim=.18, nokta=300, ic=.3, kill=.22, don=.42)
    T.parca('kopus', ZP, .533, lambda a, i, t: (parcala(a, None, dl, min(i, 4), guc=1.4), moloz(a, t, dl, 24, 260, 1.4)), TOPRAK)
    Z = [0, .04, .09, .15, .22]
    T.parca('kirik', Z, .3, lambda a, i, t: moloz(a, t * 1.8, [(np.array([[.5, 0], [0, .5], [-.5, 0], [0, -.5]]), np.ones(4), 0)], 10, 280 + i * 0, .9), TOPRAK)
    T.iz('iz', dl, 3.0, ('8E6A44', '10181A'), 'B9DCFF', n=320, kalin=.08, kor_en=.3); T.bitir()


# ================================================================ Raido Hashiri: yerde koşan kara şimşek oluğu, hedefin altından göğe dört diş
def j_raido_hashiri():
    T = Teknik('raido_hashiri')
    Z = [0, .033, .08, .14, .22, .3]
    def oluk(a, i, t):                                           # 0..1 +Y yerde (z 0): yere yapışık kırık gövde + yana kıl
        r = RS(i * 13 + 300)
        if i == 5: return soluk(a, r)
        w = [.06, .08, .06, .04, .02][i]
        simsek(a, (0, 0, .05), (0, 1, .05), w, r, 5, .12, .1, 1, bagli=True, tb=0.)
        for k in range(2): y = r.uniform(.1, .9); simsek(a, (0, y, .05), (r.choice([-1, 1]) * .25, y + .1, .3), w * .4, r, 2, .3, 0, 0)
    T.parca('oluk', Z, .33, oluk, KARA)
    Z = [0, .033, .07, .12, .18, .26, .34]
    def dis(a, i, t):                                            # merkez yer: dört kalın diş göğe (7-10 m), tabanda dışa kol
        r = RS(i * 31 + 320)
        if i == 6: return soluk(a, r)
        w = [.12, .2, .16, .11, .07, .03][i]; h = min(1, (i + 1) / 2.)
        for k in range(4): r2 = RS(k + 330); b = V3(r2.uniform(-.5, .5), r2.uniform(-.5, .5), 0); govde(a, b, b + [r2.uniform(-.6, .6), r2.uniform(-.6, .6), (7 + k) * h], w, r, .1, .2)
        for k in range(5): g = r.uniform(0, 6.28); simsek(a, (0, 0, .05), (math.cos(g) * 1.6, math.sin(g) * 1.6, .05), w * .4, r, 4, .2, .3, 1, tb=0.)
    T.parca('dis', Z, .36, dis, KARA)
    dl = lichtenberg(1.8, 6, RS(5), adim=.15, nokta=200, ic=.2, kill=.2, don=.42)
    T.parca('kaya', ZP, .533, lambda a, i, t: (parcala(a, None, dl, min(i, 4)), moloz(a, t, dl, 14, 340, 1.)), TOPRAK)
    dl2 = [(np.c_[RS(k + 10).normal(0, .06, 18) + (k - .5) * .25, np.linspace(-1, 1, 18)], np.linspace(.9, .5, 18), 0) for k in range(2)]
    T.iz('oluk_iz', dl2, 1.0, ('5A4A3E', '08080C'), '8C8CB0', n=384, kalin=.06, kor_en=.3)
    T.iz('iz', dl, 1.8, ('5A4A3E', '08080C'), '8C8CB0', n=256, kalin=.08, kor_en=.3)
    _isabet(T, 360); T.bitir()


# ================================================================ Sorei no Kane: gökten çan çakması, yerde üç kez dışa koşan kırık halka
def j_sorei_no_kane():
    T = Teknik('sorei_no_kane')
    Z = [0, .033, .07, .12, .18, .25]
    def vurus(a, i, t):                                          # 3.5 m yukarıdan merkeze dikey çakma
        r = RS(i * 7 + 400)
        if i == 5: return soluk(a, r)
        govde(a, (r.normal(0, .1), r.normal(0, .1), 3.5), (0, 0, .05), [.08, .13, .1, .06, .03][i], r, .12, .2)
    T.parca('vurus', Z, .28, vurus, MAVI)
    Z = [0, .033, .066, .1, .14, .19, .25, .32, .4]
    def halka(a, i, t):                                          # yer z 0: yarıçap .8 -> 5 büyüyen kırık halka (9 yay, aralar boş) + içe uzanan kıl
        r = RS(i * 17 + 420)
        if i == 8: return soluk(a, r)
        R = .8 + 4.2 * min(1, t / .3); w = [.05, .08, .09, .08, .06, .04, .025, .012][i]
        for q in range(9):
            a0 = 2 * np.pi * q / 9 + r.uniform(0, .15); a1 = a0 + 2 * np.pi / 9 * r.uniform(.55, .8)
            P = [V3(math.cos(g) * R, math.sin(g) * R, .06) for g in np.linspace(a0, a1, 4)]
            for j in range(3): simsek(a, P[j], P[j + 1], w, r, 2, .1, .1, 1, bagli=True, tb=0.)
            if r.random() < .5: g = (a0 + a1) / 2; simsek(a, (math.cos(g) * R, math.sin(g) * R, .06), (math.cos(g) * R * .8, math.sin(g) * R * .8, .5), w * .5, r, 2, .3, 0, 0)
    T.parca('halka', Z, .42, halka, MAVI)
    dl = [(np.array([[math.cos(g) * q, math.sin(g) * q] for g in np.linspace(a0, a0 + .5, 6)]), np.full(6, .7), 0) for q in (.55, .8, 1.) for a0 in np.linspace(0, 2 * np.pi, 9, endpoint=False)]
    T.iz('iz', dl, 5.0, ('8E6A44', '10181A'), 'B9DCFF', n=512, kalin=.04, kor_en=.3)
    _isabet(T, 440); T.bitir()


# ================================================================ Chidori Senbon: avuçtaki akım on altı şimşek iğnesine bölünür
def j_chidori_senbon():
    T = Teknik('chidori_senbon')
    z, s = kare15(10)
    def topla(a, i, t):                                          # avuçta kısa, sık, dışa iğne gibi kıllar
        r = RS(i * 11 + 500)
        for k in range(5): d = birim(r.normal(0, 1, 3)); simsek(a, d * .04, d * r.uniform(.2, .45), .015, r, 2, .2, .2, 1)
    T.parca('topla', z, s, topla, MAVI, dongu=True)
    z, s = kare15(6)
    def igne(a, i, t):                                           # +Y uçuş: 0.9 m düz sivri gövde (kenarı hafif dişli) + çevresinde iki kıl, arkada kısa kuyruk
        r = RS(i * 7 + 520); Y = np.linspace(-.5, .4, 7); P = np.c_[r.normal(0, .01, 7), Y, r.normal(0, .01, 7)]
        a.ark(P, np.maximum(.03 * np.interp(Y, [-.5, .25, .4], [.2, 1, .05]), .004), kop=.95, kat=4, sivri=(1, 1), yan=4, nab=0, enaz=.006)
        for k in range(2): simsek(a, (0, r.uniform(-.3, .2), 0), (r.normal(0, .06), r.uniform(-.7, -.4), r.normal(0, .06)), .01, r, 3, .25, 0, 0)
    T.parca('igne', z, s, igne, MAVI, dongu=True)
    Z = [0, .033, .08, .14, .2]
    def vur(a, i, t):                                            # saplandığı yerde küçük yıldız
        r = RS(i * 13 + 540)
        if i == 4: return soluk(a, r)
        for k in range(5): d = birim(r.normal(0, 1, 3)); simsek(a, (0, 0, 0), d * r.uniform(.25, .5), [.03, .04, .025, .012][i], r, 3, .25, .2, 1)
    T.parca('vur', Z, .22, vur, MAVI)
    T.bitir()


if __name__ == '__main__': calistir(globals())
