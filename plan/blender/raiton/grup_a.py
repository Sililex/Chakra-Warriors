"""Raiton, 2. tur (ana oturum eleştirisi): Raigeki ve Raikyū canlı şimşekle baştan.  bash bl.sh grup_a.py -- raigeki,raikyu"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from canli import *
RS = lambda k: np.random.default_rng(int(k) + 7001)
TOPRAK = ('C79A62', '94683E', '5C3D26', '3A2619', '140D12')
ZP = [0, .033, .066, .10, .133, .20, .266, .333, .40, .466]
kare15 = lambda n: (np.arange(n) / 15., n / 15.)

# ================================================================ Raikyū: FIRLATILAN düğüm. Avuçlar arasında atlayan akım bir düğüm olur; uçarken yere kıl atar; çarpınca tek kör edici boşalma
# bütün Raiton'larda SABİT renk ailesi: beyaz öz, soğuk elektrik mavisi, koyu mavi-mor gölge, mavi-siyah kontur
MAVI = ('FFFFFF', 'A6E2FF', '2F8CFF', '2B2A9E', '070A22')
def dugum(a, r, q, w=.05, n=8):
    """canlı düğüm: merkezde birbirine kaynayan kalın kökler, dışarı düzensiz boyda kıllar; katı küre / halka yok, her karede yeni"""
    g0 = r.uniform(0, 6.28)
    for k in range(n):
        z = 1 - 2 * (k + .5) / n; g = g0 + k * 2.399 + r.uniform(-.5, .5); c = math.sqrt(1 - z * z); d = V3(c * math.cos(g), c * math.sin(g), z); simsek(a, -d * q * .16, d * q * (r.uniform(.6, .95) if k % 4 else r.uniform(1.1, 1.6)), w * r.uniform(.8, 1.5), r, 4, .26, .34, 2)
def j_raikyu():
    T = Teknik('raikyu'); z, s = kare15(12)
    def topla(a, i, t):                                          # merkez = avuçların ortası; avuçlar z +-.27
        r = RS(i * 13 + 1); son = i in (3, 8)
        if son: simsek(a, (0, 0, .25), (.02, .02, -.02), .010, r, 4, .3, .3, 1); return      # söner: tek kıl
        for k in range(1 + int(r.uniform() < .5)): p = V3(r.normal(0, .03), r.uniform(0, .05), 0); simsek(a, p + [0, 0, .27], V3(r.normal(0, .03), r.uniform(0, .05), -.27), r.uniform(.014, .026), r, 5, .22, .16, 1, bagli=True)      # avuçtan avuca atlar
        dugum(a, r, .14 + .03 * (i % 3), .028, 7)
        if i % 4 == 1: d = birim(V3(r.normal(0, .8), 1, r.normal(0, .5))); simsek(a, d * .1, d * r.uniform(.4, .7), .014, r, 4, .22, .3, 1)                                                                                                     # öne kaçan
    T.parca('topla', z, s, topla, MAVI, dongu=True)
    z, s = kare15(12)
    def ucus(a, i, t):
        r = RS(i * 17 + 200); dugum(a, r, [.42, .50, .34, .46, .54, .30][i % 6], .064, 9)
        for k in range(1 + (i % 3 == 0)): p = r.normal(0, .10, 3); simsek(a, p, p + V3(r.normal(0, .35), -r.uniform(1.2, 2.6) * (.35 if i < 2 else 1), r.normal(0, .30)), .050 * r.uniform(.6, 1.2), r, 5, .16, .30, 2)      # geriye kopan akım
        if i in (1, 2, 6, 9): simsek(a, (0, 0, -.1), (r.normal(0, .45), r.uniform(-.7, .3), -1.28), .026, r, 5, .20, .32, 2)                                      # geçerken yere atlar
    T.parca('ucus', z, s, ucus, MAVI, dongu=True)
    dl = lichtenberg(1.75, 5, RS(4), adim=.15, nokta=300, ic=.25, kill=.23, don=.42)
    Z = [0, .033, .10, .166, .233, .30, .366, .433]
    def carp(a, i, t):                                           # merkez = çarpma yeri (yer z -1.12)
        r = RS(i * 31 + 500)
        if i in (3,): return simsek(a, (0, 0, 0), (.5, .2, -1.1), .008, r, 4, .25, .3, 1)                                                                              # söndü
        if i == 0: dugum(a, r, .85, .085, 13); return              # temas: düğüm bir karede şişer
        w, l, n = {1: (.22, 1.9, 5), 2: (.125, 2.1, 5), 4: (.085, 1.7, 4), 5: (.036, 1.5, 3), 6: (.016, 1.3, 3), 7: (.009, 1.0, 2)}[i]
        yr = V3(r.normal(0, .22), r.normal(0, .22), -1.12); govde(a, (0, 0, .12), yr, w * 1.1, r, .16, .3, tb=-1.12)                             # asıl çakma: düğüm bütün yükünü toprağa boşaltır
        for k in range(n):                                       # yukarı ve yana düzensiz taç: dipte kalın, uçta kıl
            g = k * 2.399 + r.uniform(-.4, .4); el = r.uniform(-.15, 1.25); B = V3(math.cos(g) * math.cos(el), math.sin(g) * math.cos(el), math.sin(el)) * l * (r.uniform(.8, 1.1) if k % 3 == 0 else r.uniform(.35, .65)); simsek(a, -B * .04, B, w * (.42 if k == 0 else r.uniform(.14, .28)), r, 6, .20, .12, 1, tb=-1.12)
        if i < 5:
            for k in range(4): g = k * 1.571 + r.uniform(-.5, .5); simsek(a, yr + [0, 0, .03], yr + [math.cos(g) * l * .75, math.sin(g) * l * .75, .06], w * .30, r, 4, .20, .3, 1, tb=-1.10)                                                           # toprağa değen uçtan yere yayılır
        for k in range(9 if i < 5 else 4): r2 = RS(k + 640); d = birim(r2.normal(0, 1, 3) + [0, 0, .5]); a.kivilcim(d * (.35 + 5.5 * t) - [0, 0, 5 * t * t], d - [0, 0, 2 * t], .16, .012)
    T.parca('carp', Z, .50, carp, MAVI)
    z, s = kare15(15)
    def isabet(a, i, t):
        r = RS(i * 7 + 800)
        if i in (4, 5, 9, 13): return soluk(a, r, (0, 0, 1))
        for k in range([3, 2, 2, 1][i % 4]): surun(a, r, .020)
    T.parca('isabet', z, s, isabet, MAVI, dongu=True)
    z, s = kare15(20)
    def artik(a, i, t):
        r = RS(i * 5 + 900)
        if i % 5 == 4 or i in (11, 12): return soluk(a, r)
        for k in range([4, 3, 2, 3][i % 4]): yerde(a, r, dl, .017, 2.2 / 2.2)
    T.parca('artik', z, s, artik, MAVI, dongu=True)
    def patla(a, i, t): parcala(a, None, dl, min(i, 4)); moloz(a, t, dl, 22, 3000, 1.0)
    T.parca('patla', ZP, .533, patla, TOPRAK)
    T.parca('yarik', [0], 1., lambda a, i, t: (parcala(a, None, dl, 4), moloz(a, .533, dl, 22, 3000, 1.0)), TOPRAK, dongu=True)
    T.iz('iz', dl, 2.2, ('9A6A3E', '1C120E'), 'B9DCFF', n=512, kalin=.092, lekeler=[(0, 0, .26, 9)], kor_en=.34); T.bitir()


# ================================================================ Raigeki: SIFIR MESAFE. Kolda kısa kıvılcımlar -> tek darbede yumruktan hedefin içinden geçip arkasında çatallanan boşalma
def j_raigeki():
    T = Teknik('raigeki'); z, s = kare15(14); K0 = V3(0, 0, 0)
    def topla(a, i, t):                                          # merkez yumruk, ön kol geriye (-Y) .28
        r = RS(i * 11 + 3)
        if i in (2, 6, 7, 11): return simsek(a, (.05, -.05, .04), (.05, -.20, -.05), .006, r, 3, .3, .2, 1)
        for k in range(2 + int(r.integers(0, 2))):               # kola yapışık, kısa
            g = r.uniform(0, 6.28); y = r.uniform(-.12, .02); P = []
            for j in range(6): P.append([math.cos(g) * r.uniform(.055, .10), y, math.sin(g) * r.uniform(.055, .10)]); g += r.uniform(-.3, 1.1); y -= r.uniform(.01, .08)
            a.ark(np.array(P), .017 * np.linspace(1.1, .2, 6) * r.uniform(.6, 1.3, 6), kop=.5, kat=3, sivri=(0, 1), yan=3, nab=0, enaz=.006)
        d = birim(r.normal(0, 1, 3)); simsek(a, d * .05, d * r.uniform(.2, .48), .022, r, 4, .22, .34, 2)
        if i in (0, 4, 9): simsek(a, (0, -.05, -.05), (r.normal(0, .3), r.uniform(-.4, .35), -1.0), .014, r, 5, .20, .28, 2)      # yere kaçan tek kıl
    T.parca('topla', z, s, topla, MAVI, dongu=True)
    dl = lichtenberg(3.6, 4, RS(8), adim=.17, nokta=620, ic=.22, kill=.25, don=.40, etki=1.1, sekil=lambda A: (A[:, 1] > -.25) & (np.abs(A[:, 0]) < .22 + .42 * np.maximum(0, A[:, 1])))
    Z = [0, .033, .10, .15, .183, .25]; YZ = -1.15; CIK = 1.12
    def darbe(a, i, t):                                          # merkez yumruk, ileri +Y, hedef ~.9 m; tek gövde hedefin içinden düz geçer, bedenden çıkınca çatallanır
        r = RS(i * 29 + 1100)
        if i == 3: return soluk(a, r)                            # söndü
        if i == 5: return simsek(a, (.25, 1.6, YZ + .05), (.55, 2.1, YZ + .05), .014, r, 4, .25, .2, 1, tb=YZ)      # yalnız uzaktaki uç yerde söner
        if i == 4:                                               # ikinci çakma yarığın iki ucu arasında yerden yere sıçrar (yumruk çekilmiş olur; havada asılı uç kalmaz)
            T1 = V3(.05, 1.35, -.35); simsek(a, (-.05, .35, YZ), T1, .05, r, 5, .16, .14, 1, bagli=True, tb=YZ); simsek(a, T1, (.25, 2.15, YZ), .05, r, 5, .16, .14, 1, tb=YZ); return
        w, L, n, o = {0: (.105, 1.75, 0, .5), 1: (.135, 2.18, 5, .5), 2: (.10, 2.18, 4, .5)}[i]
        delen(a, L, w, r, CIK, n, YZ, o)
        if i: simsek(a, (0, .02, 0), (r.normal(0, .06), CIK + .5, r.normal(0, .10)), w * .22, r, 6, .10, 0, 0)     # gövdeye dolanan tek ince kol
        for k in range(8 if i < 4 else 3): r2 = RS(k + 1240); d = birim(V3(r2.normal(0, .45), 1, r2.normal(.15, .4))); a.kivilcim(V3(0, 1.2, 0) + d * (.2 + 7 * t * r2.uniform(.5, 1.2)) - [0, 0, 4 * t * t], d, .17, .012)
    T.parca('darbe', Z, .30, darbe, MAVI)
    z, s = kare15(15)
    def isabet(a, i, t):
        r = RS(i * 7 + 1300)
        if i in (3, 7, 8, 12): return soluk(a, r, (0, 0, 1))
        for k in range([3, 2, 1, 2][i % 4]): surun(a, r, .020)
        if i in (1, 10): simsek(a, (.1, .1, .5), (r.normal(0, .4), r.normal(0, .4), .02), .018, r, 4, .22, .3, 1)
    T.parca('isabet', z, s, isabet, MAVI, dongu=True)
    dk = [(q - [0, 1.7], w, d) for q, w, d in dl]; z, s = kare15(20)
    def artik(a, i, t):
        r = RS(i * 5 + 1400)
        if i % 6 == 5 or i in (8, 9): return soluk(a, r)
        for k in range([4, 3, 3, 2][i % 4]): yerde(a, r, dk, .017)
    T.parca('artik', z, s, artik, MAVI, dongu=True)
    def patla(a, i, t): parcala(a, None, dk, min(i, 4)); moloz(a, t, dk, 18, 4000, 0.9)
    T.parca('patla', ZP, .533, patla, TOPRAK)
    T.parca('yarik', [0], 1., lambda a, i, t: (parcala(a, None, dk, 4), moloz(a, .533, dk, 18, 4000, 0.9)), TOPRAK, dongu=True)
    T.iz('iz', dk, 2.2, ('8E6A44', '10181A'), 'B9DCFF', n=512, kalin=.092, kor_en=.34); T.bitir()


if __name__ == '__main__': calistir(globals())
