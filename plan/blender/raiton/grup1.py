"""Grup 1 - temel raitonlar (birim metre, ileri +Y, yukarı +Z)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
RS = np.random.RandomState
cev = lambda a, q, z=0.: np.array([np.cos(a) * q, np.sin(a) * q, z])


# ================================================================ 1  raiton_nagashi -> "Raiton: Hōden" (boşalma)
# Fikir: yapan bir topraklama direğidir. Akım bedenden dışarı ışımaz; yumruklardan çıkıp kemer gibi atlar, yere saplanır, ayak bastığı
# yerden toprağın içinde dallanarak koşar ve yerden kısa dikenler fırlatır. Sonra kum camlaşır, dal deseni yerde kalır.
MAVI = ('FFFFFF', '8FE4FF', '2F8BFF', '2436B8', '0B1040')
def j_raiton_nagashi():
    T = Teknik('raiton_nagashi'); N = 8
    # basılı tutarken: ayaktan göğse tırmanan üç kopuk halka (akım toplanıyor), her karede bir basamak yukarı
    def topla(a, i, t):
        for k in range(3):
            u = ((i / 8.) + k / 3.) % 1; r = RS(i * 7 + k); z = .10 + 1.25 * u; q = .62 - .20 * math.sin(math.pi * u); f0 = u * 5 + k * 2.1; w = .034 * math.sin(math.pi * min(1, u * 1.15 + .12)) + .008
            for m in range(2):
                n = 7; g = f0 + m * np.pi + np.linspace(0, 2.1, n); P = np.array([cev(x, q * (1 + .13 * (-1) ** j), z + .10 * (-1) ** j + .02 * j) for j, x in enumerate(g)]); a.ark(P, w, kop=.2 + .25 * k)
        for k in range(5):                                       # yerden ayağa çekilen kısa akımlar
            r = RS(i * 13 + k + 50); an = k * 1.2566 + i * .5; a.ark(kirik(cev(an, 1.15 - .1 * (i % 3), .03), cev(an + .25, .35, .12), 3, .09, r), .020, kop=.7, kat=2)
    T.parca('topla', np.arange(8) / 15., 8 / 15., topla, MAVI, dongu=True, nabiz=(1.5, 2., .25, 1))

    ayak = [(2 * np.pi * (k + .5) / N + RS(k).uniform(-.12, .12), 2.45 + .75 * RS(k + 90).uniform()) for k in range(N)]
    dalK = lichtenberg(4.0, N, RS(4), adim=.24, nokta=560, ic=.5, kill=.34)
    # patlama: 0 öncü çizgi, 1 tam atlama (kalın), 2 tutulan kare, 3 yer kolu, 4-5 kopma
    Z = [0, .033, .10, .167, .25, .333, .42]
    def bosal(a, i, t):
        kal = [.030, .115, .095, .070, .045, .028, .015][i]; uz = [.55, 1, 1, 1, 1, 1, 1][i]
        for k, (an, q) in enumerate(ayak):
            r = RS(k * 5 + (0 if i < 3 else i)); s = 1 if math.cos(an) >= 0 else -1; bas = V3(.42 * s, .08, .80); son = cev(an, q); tepe = (bas + son) / 2 + [0, 0, 1.15 + .35 * math.sin(k * 2.3)]
            w = np.linspace(0, 1, 25)[:, None]; yol = (1 - w) ** 2 * bas + 2 * w * (1 - w) * tepe + w ** 2 * son; P = boyunca(yol, 5, .40, r)
            if i < 1: P = kes(P, 0, uz)
            if i >= 4: P = kes(P, .30 + .16 * (i - 4) + .05 * (k % 3), 1)                          # üstten kopar, akım toprağa çekilir
            n = len(P); W = kal * np.linspace(.75, 1.25, n)
            a.dal(P, W, RS(k * 9 + i // 2), sans=.6 if 0 < i < 4 else 0, boy=.36, kop=.25 + .08 * k, sivri=(1, 1), kat=4 if kal > .05 else 3, sis=.12)
            if 1 <= i <= 3: a.ark(boyunca(yol, 11, .20, RS(k * 31 + i)), kal * .26, kop=.2, kat=3)      # ana kolu saran ince tel
            if 1 <= i <= 4:                                       # saplandığı yerde yerden sıçrayan sivri taç
                for m in range(6): g = m * 1.047 + k; b = [.30, .52, .44, .26][i - 1] * (1 + .4 * math.sin(m * 2.7 + k)); a.ark(np.array([son, son + cev(g, b * .45, b * .35), son + cev(g + .25, b * .80, b * 1.05)]), [.055, .045, .004], kop=.9)
        yaz_ = [0, .35, .75, 1, 1, 1, 1][i]                      # toprağın içinden koşan dallar + dikenler
        for j, (q, w, dg) in enumerate(dalK):
            if dg > yaz_ or i == 0: continue
            L = kes(q, 0, 1) if yaz_ >= 1 else kes(q, 0, min(1, max(.15, (yaz_ - dg) * 2.2))); m = max(2, int(len(L) * .8)); L = L[np.linspace(0, len(L) - 1, m).astype(int)]; r = RS(j)
            P = np.c_[L + r.normal(0, .035, L.shape), .05 + .05 * r.uniform(size=len(L))]; W = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(w)), w) * [0, .105, .095, .080, .060, .040, .022][i] + .010
            if i >= 5 and j % 3 == i % 3: continue
            a.ark(P, W, kop=.95 - .6 * dg, kat=4 if w.max() > .45 and i < 4 else 3, sivri=(dg > .01, 1))
            if i in (2, 3) and w.max() > .2:
                for m2 in range(1, len(P), 2): h = (.20 + .42 * r.uniform()) * (1 if i == 2 else .75); d = birim(np.r_[P[m2][:2], 0]); a.ark(np.array([P[m2], P[m2] + d * h * .35 + [.05 * (-1) ** m2, 0, h * .5], P[m2] + d * h * .6 + [0, 0, h]]), [.040, .032, .004], kop=.4)
        if i in (1, 2, 3):
            for m in range(14): r = RS(m + 300); d = birim(r.normal(0, 1, 3) * [1, 1, .6] + [0, 0, .55]); a.kivilcim(V3(0, .05, .7) + d * (1.0 + r.uniform(0, 1.3)) * [0, .8, 1.25, 1.6][i], d, .34 - .06 * i, .030)
    T.parca('bosal', Z, .50, bosal, MAVI, nabiz=(1.2, 3., .18, 1))

    # çarpılan: akım gövdeden ayağa iner; bileklerde kelepçe gibi kapanan iki kırık halka + topuklardan toprağa kaçan çatallar
    def isabet(a, i, t):
        for k in range(2):
            u = ((i / 6.) + k * .5) % 1; z = 1.55 - 1.45 * u; q = .34 + .12 * math.sin(math.pi * u); g = i * 1.1 + k * 2 + np.linspace(0, 5.2, 10); P = np.array([cev(x, q * (1 + .16 * (-1) ** j), z + .085 * (-1) ** j) for j, x in enumerate(g)]); a.ark(P, .030, kop=.3 + .3 * k)
        for k in range(3): r = RS(i * 3 + k); an = k * 2.094 + i * .7; a.dal(kirik(cev(an, .16, .35), cev(an + .3, .75, .03), 3, .10, r), .026, r, sans=.5, kop=.85, kat=2)
    T.parca('isabet', np.arange(6) / 12., .5, isabet, MAVI, dongu=True)

    # artık: yarıklarda gezinen kısa kıvılcım kurtçukları (5 sn bölge) + camlaşmış kum boncukları
    ana = sorted(dalK, key=lambda q: -len(q[0]))[:9]
    def artik(a, i, t):
        for j, (q, w, dg) in enumerate(ana):
            u = (i / 10. + j * .37) % 1
            if u > .8: continue
            P = kes(np.c_[q, 0 * q[:, 0]], u * .85, min(1, u * .85 + .16)); P = boyunca(P, 3, .07, RS(i * 5 + j)); P[:, 2] = .04 + abs(P[:, 2]) * .5; P[1:-1, 2] += .10; a.ark(P, .024, kop=.1 + .09 * j, kat=2)
    T.parca('artik', np.arange(10) / 12., 10 / 12., artik, MAVI, dongu=True)
    def cam(a, i, t):
        r = RS(8)
        for j, (q, w, dg) in enumerate(ana):
            for m in range(2, len(q), 3):
                V, F = tas(r, .055 + .06 * r.uniform(), .8); a.kati(dondur(V, (0, 0, 1), r.uniform(0, 6)) + [q[m][0] + r.normal(0, .05), q[m][1] + r.normal(0, .05), .02], F, kon=.010, kop=r.uniform(.1, .95), tonlar=(0, 1, 2))
    T.parca('cam', [0], 1., cam, ('FFE9B0', 'FFA338', 'A8552A', '5C2E22', '1C0F12'), dongu=True)
    T.iz('iz', dalK, 4.4, ('1D1718', '3A2A26'), 'FFB347', kalin=.13, lekeler=[(0, 0, .42, 9)] + [(math.cos(a) * q, math.sin(a) * q, .20, 7) for a, q in ayak])
    T.bitir()

# ================================================================ 2  raikyu: iki plaka arasında yüklenen kristal çekirdek, çevresinde üç kırık halka
KEHR = ('FFFFFF', 'FFF08A', 'FFAE1C', 'B04E0C', '2A1008')
IKO = (lambda f: (np.array([(-1, f, 0), (1, f, 0), (-1, -f, 0), (1, -f, 0), (0, -1, f), (0, 1, f), (0, -1, -f), (0, 1, -f), (f, 0, -1), (f, 0, 1), (-f, 0, -1), (-f, 0, 1)], float) / math.hypot(1, f),
    [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]))(1.618)
def halka3(a, m, q, w, ek, faz, n=9, dis=.22, kop=.4, **o):
    """m merkezli, ek eksenli kapanan dişli halka"""
    P = np.array([cev(faz + 2 * np.pi * j / (2 * n), q * (1 + dis * (.5 if j % 2 else -.5)), .10 * q * (-1) ** (j // 2)) for j in range(2 * n + 1)]); e = birim(V3(*ek)); x = birim(np.cross(e, [.3, .9, .2])); y = np.cross(e, x); a.ark(P @ np.stack([x, y, e]) + m, w, kop=kop, sivri=(0, 0), **dict(dict(bant=2, oz=.42), **o))
def j_raikyu():
    T = Teknik('raikyu')
    def topla(a, i, t):                                          # üst avuçtan alt avuca atlayan sütun; ortada çekirdek (merkez = iki avucun ortası, plaka arası .58)
        for k in range(3):
            an = k * 2.094 + i * .8; r = RS(i * 3 + k); w = np.linspace(0, 1, 9); y = np.stack([.17 * np.sin(np.pi * w) * np.cos(an), .17 * np.sin(np.pi * w) * np.sin(an), .27 - .54 * w], 1); a.ark(boyunca(y, 5, .05, r), .016, kop=.3 + .2 * k, bant=2)
        V, F = IKO; a.kati(dondur(V, (.2, .4, 1), i * .6) * (.105 + .012 * (i % 2)), F, kon=.010, tonlar=(0, 1, 2), kop=.95)
        for k in range(4): d = birim(RS(i * 11 + k).normal(0, 1, 3)); a.kivilcim(d * (.36 - .05 * (i % 3)), d, .10, .012)
    T.parca('topla', np.arange(8) / 15., 8 / 15., topla, KEHR, dongu=True)
    def ucus(a, i, t):
        V, F = IKO; a.kati(dondur(V, (.3, 1, .2), i * .7) * .20, F, kon=.018, tonlar=(0, 1, 2), kop=.95); f = i * 2 * np.pi / 8
        for k, (ek, q) in enumerate((((1, .3, .2), .40), ((-.4, .3, 1), .46), ((.5, 1, -.6), .36))): halka3(a, V3(0, 0, 0), q, .030, dondur(np.array([ek]), (.2, 1, .3), f / (1 + k % 2))[0], f * (1 if k % 2 else -1), n=6, dis=.30, kop=.3 + .15 * k)
        for k in range(3):                                       # arkada sarmal yapan kesik kuyruk
            an = k * 2.094 + f; w = np.linspace(0, 1, 6); g = .34 * (1 - w); P = np.stack([np.cos(an + w * 3.5) * g, -.25 - 1.5 * w, np.sin(an + w * 3.5) * g], 1); P[1::2, 0] += .09; P[1::2, 2] -= .07; a.ark(kes(P, .02 + .22 * ((i + k) % 3), .55 + .22 * ((i + k) % 3)), .036, kop=.15 + .1 * k)
    T.parca('ucus', np.arange(8) / 24., 8 / 24., ucus, KEHR, dongu=True)
    # çarpma: çekirdek yarılır, halkalar açılıp altı kancalı kafes gibi yere kapanır
    Z = [0, .033, .10, .18, .27, .36]
    def carp(a, i, t):
        r0 = [.5, 1.15, 1.45, 1.55, 1.6, 1.62][i]; kal = [.10, .115, .085, .06, .036, .018][i]
        if i < 2:
            for k in range(10): d = birim(np.array([math.cos(k * 2.4) * math.sqrt(1 - (1 - (k + .5) / 5) ** 2), math.sin(k * 2.4) * math.sqrt(1 - (1 - (k + .5) / 5) ** 2), 1 - (k + .5) / 5])); a.ark(np.array([d * .1, d * r0 * .55 + V3(.06, -.04, .05) * (-1) ** k, d * r0 * (1.1 if k % 2 else .75)]), [.13, .09, .004], kop=.2, kat=4)
        for k in range(3 if i < 5 else 2):                       # üç dişli halka ayakta açılır, her karede bir diş döner; sonda dişleri kopa kopa söner
            g = k * 1.0472 + .3 + .10 * i; q = r0 * (.92 + .07 * k); n = 11; an = np.linspace(0, 2 * np.pi, 2 * n + 1) + i * .29 * (-1) ** k; d = q * (1 + .14 * np.where(np.arange(2 * n + 1) % 2, 1, -1)); P = np.stack([np.cos(an) * d * math.cos(g), np.cos(an) * d * math.sin(g), np.sin(an) * d], 1); w = kal * (.5 + .5 * np.abs(np.sin(an * 1.5 + k)))
            if i < 4: a.ark(P, w, kop=.2 + .2 * k, kat=4 if kal > .05 else 3, sivri=(0, 0), bant=2)
            else:
                for m in range(5): j = m * 4 + (k + i) % 3; a.ark(P[j:j + (4 if i == 4 else 3)], w[j:j + (4 if i == 4 else 3)] * 1.2, kop=.1 + .15 * m, bant=2)
        if i in (1, 2, 3):                                       # halkaların kesiştiği yerden yere atlayan kısa dallar
            for k in range(5): an = k * 1.2566 + i; m = cev(an, r0 * .8, .1); a.dal(kirik(m, cev(an + .25, r0 * 1.1, -1.05), 3, .16, RS(i * 5 + k)), kal * .45, RS(k + i), sans=.5, boy=.4, kop=.3, bant=2)
        r = RS(3); V, F = IKO
        for k in range(12):                                      # çekirdeğin kehribar kırıkları: savrulur, düşer
            d = birim(r.normal(0, 1, 3) + [0, 0, .6]); s_ = .10 * r.uniform(.6, 1.2); q = tas(r, s_)[0]; p = d * (.2 + 4.2 * t) + [0, 0, -4.5 * t * t]; a.kati(dondur(q, d, t * 14 + k) * (1 - .5 * t / .45) + p, tas(RS(1), 1)[1], kon=.012, tonlar=(0, 1, 2), kop=r.uniform(.1, .9))
    T.parca('carp', Z, .45, carp, KEHR)
    def isabet(a, i, t):                                         # çarpılanı kafes gibi saran iki dikey halka: her karede yana döner, daralır
        for k in range(2): halka3(a, V3(0, 0, .95), .62 - .05 * (i % 3), .030, (math.cos(i * .52 + k * 1.57), math.sin(i * .52 + k * 1.57), .15), i * .4, n=8, dis=.24, kop=.3 + .4 * k)
    T.parca('isabet', np.arange(6) / 12., .5, isabet, KEHR, dongu=True)
    x = np.linspace(0, 2 * np.pi, 49); dl = [(np.stack([np.cos(x) * q, np.sin(x) * q], 1) * (1 + .07 * np.where(np.arange(49) // 2 % 2, 1, -1))[:, None], .75 + .35 * np.sin(x * 3 + q * 5), 0) for q in (.85, 1.55)] + [(np.array([[math.cos(k * 1.2566) * q, math.sin(k * 1.2566) * q] for q in (.35, .9, 1.4, 1.95)]) + RS(k).normal(0, .07, (4, 2)), np.array([.8, .6, .5, .1]), 0) for k in range(5)]
    T.iz('iz', dl, 2.2, ('241812', '4A2C18'), 'FFC860', n=384, kalin=.10, lekeler=[(0, 0, .42, 12)])
    T.bitir()


# ================================================================ 3  raigeki: "raylı darbe" - iki paralel akım rayı, aralarında basamaklar, önünde keski
MOR = ('FFFFFF', 'DCC8FF', '9560FF', '4A22B4', '160A38')
def j_raigeki():
    T = Teknik('raigeki')
    def kur_(a, i, t):                                           # yumruğun (merkez) önünden dirseğe kayan üç kare bobin
        for k in range(3):
            u = (i / 9. + k / 3.) % 1; y = .20 - .62 * u; q = .16 + .07 * math.sin(math.pi * u); P = np.array([[q * math.cos(.785 + m * 1.5708) * (1.14 if m % 2 else .9), y + .03 * (-1) ** m, q * math.sin(.785 + m * 1.5708)] for m in range(5)]); P[4] = P[0]; a.ark(P, .020 * math.sin(math.pi * (.15 + .8 * u)) + .006, kop=.3 + .2 * k, sivri=(0, 0), nab=0, bant=2, oz=.36)
        for k in range(3): r = RS(i * 5 + k); d = birim(r.normal(0, 1, 3)); a.ark(kirik(V3(0, .1, 0) + d * .10, V3(0, .1, 0) + d * .42, 2, .07, r), .012, kop=.8, kat=2)
    T.parca('topla', np.arange(9) / 18., .5, kur_, MOR, dongu=True)
    Z = [0, .033, .10, .167, .25, .333, .42]; L = 3.6
    def darbe(a, i, t):                                          # merkez = darbe noktası, ileri +Y
        uz = [.45, 1, 1.06, 1.06, 1.06, 1.06, 1.06][i]; kal = [.09, .125, .10, .075, .05, .032, .018][i]; r = RS(i)
        for s_ in (1, -1):                                       # raylar: köşeli, ucu birbirine kapanan
            P = np.array([[s_ * .10, -.5, 0], [s_ * .34, .2, .03], [s_ * .30, 1.0, -.03], [s_ * .36, 1.7, .03], [s_ * .28, 2.4, -.02], [s_ * .33, 2.9, .02], [0, L, 0]]) * [1, uz, 1]; P[1:-1] += r.normal(0, .03, (5, 3))
            if i >= 4: P = kes(P, .22 * (i - 3), 1)
            a.dal(P, kal * np.array([.5, 1, 1, 1, 1, .9, .3]), RS(i * 3 + s_ + 1), sans=.4 if 0 < i < 4 else 0, boy=.22, kop=.35, kat=4 if kal > .045 else 3)
        if i < 5:
            for k in range(6):                                   # basamaklar: her kare bir sıra öne kayar
                y = (.35 + (k + .5 * (i % 2)) * .48) * uz; q = birim(V3(1, .35 * (-1) ** k, .3 * (-1) ** (k + i))) * .42; a.ark(np.array([V3(0, y, 0) - q, V3(.05, y + .08, .06), V3(0, y, 0) + q]), kal * .5, kop=.1 + .13 * k)
        if i < 4:                                                # keski uç: yassı iki yüzlü kama
            y = L * uz; b = [.35, .72, .62, .45][i]; V = np.array([[0, y + b * 1.1, 0], [b * .55, y, 0], [-b * .55, y, 0], [0, y - b * .2, b * .30], [0, y - b * .2, -b * .30], [0, y - b * .75, 0]]); a.kati(V, [(0, 1, 3), (0, 3, 2), (0, 4, 1), (0, 2, 4), (5, 3, 1), (5, 2, 3), (5, 1, 4), (5, 4, 2)], kon=.035, tonlar=(0, 1, 2), kop=.95)
        if 1 <= i <= 3:                                          # yumruğun dibinde geri tepen kare şok çerçevesi
            q = [0, .38, .56, .66][i]; P = np.array([[q * math.cos(.785 + m * .7854) * (1 if m % 2 == 0 else .62), -.35 - .12 * i, q * math.sin(.785 + m * .7854) * (1 if m % 2 == 0 else .62)] for m in range(9)]); a.ark(P, kal * .42, kop=.6, sivri=(0, 0), bant=2)
        for k in range(10): r2 = RS(k + 40); d = birim(V3(r2.normal(0, .5), 1, r2.normal(0, .5))); a.kivilcim(V3(0, .3, 0) + d * (r2.uniform(.4, 2.6) + 6 * t), d, .30, .024 * (1 - t))
    T.parca('darbe', Z, .5, darbe, MOR)
    def isabet(a, i, t):                                         # hedefin sırtından çıkan yedi sivri dal (akım içinden geçti); titreyerek kısalır
        for k in range(7): an = k * .8976 + .3 * (i % 2); d = birim(V3(math.cos(an) * .75, 1, math.sin(an) * .75)); l = (.85 - .06 * i) * (1 if k % 2 else .65); a.ark(kirik(V3(0, .12, 1.15) + d * .12, V3(0, .12, 1.15) + d * l, 3, .09, RS(i * 7 + k), uc=(0, 0)), [.045, .038, .03, .004], kop=.12 * k)
        for k in range(2): halka3(a, V3(0, 0, .45 + .5 * k), .36, .022, (.1 * (-1) ** i, 0, 1), i * .8 + k, n=6, dis=.3, kop=.5)
    T.parca('isabet', np.arange(6) / 12., .5, isabet, MOR, dongu=True)
    ray = [(np.array([[s_ * .34, -1.6], [s_ * .30, -.7], [s_ * .37, .1], [s_ * .31, .9], [s_ * .05, 1.75]]), np.array([.35, .9, 1, .9, .3]), 0) for s_ in (1, -1)] + [(np.array([[-.36, y], [.02, y + .07], [.36, y - .03]]), np.array([.55, .7, .55]), 0) for y in np.arange(-1.3, 1.2, .42)]
    T.iz('iz', ray, 1.9, ('1A1620', '35283C'), 'E08CFF', n=384, kalin=.085, lekeler=[(0, 1.72, .22, 8)])
    T.bitir()


# ================================================================ 4  raiton_ikazuchi_unagi: ok ok dizilmiş kement
YES = ('FFFFFF', 'E4FF8C', '86E01E', '2F7C14', '0C260C')
def ok(a, y, b, w, faz, kop, kat=3, tab=None):
    """bir halkası: ileri bakan V (iki kol), gövde ekseni çevresinde faz kadar dönük"""
    c, s_ = math.cos(faz), math.sin(faz); X = V3(c, 0, s_); P = np.array([V3(0, y - b * .85, 0) + X * b, V3(0, y, 0), V3(0, y - b * .85, 0) - X * b]); a.ark(P, [w * .55, w * 1.25, w * .55], kop=kop, kat=kat, nab=0, sivri=(1, 1), bant=2, oz=.38)
def j_raiton_ikazuchi_unagi():
    T = Teknik('raiton_ikazuchi_unagi'); LL = 8.0
    def topla(a, i, t):                                          # savrulan elin çevresinde ip gibi toplanan kement (merkez el)
        f = i * 2 * np.pi / 10; P = np.array([[.34 * math.cos(f + x) * (1 + .10 * (-1) ** j), .34 * math.sin(f + x) * (1 + .10 * (-1) ** j), .06 * math.sin(2 * x)] for j, x in enumerate(np.linspace(0, 5.2, 15))]); a.ark(P, np.linspace(.012, .040, 15), kop=.4, bant=2); a.ark(np.array([[0, 0, 0], P[0] * .5 + [.03, 0, .03], P[0]]), .016, kop=.7)
    T.parca('topla', np.arange(10) / 20., .5, topla, YES, dongu=True)
    def kement(a, i, t):                                         # düz gövde: oyunda el -> hedef yoluna bükülür (yol_boy 8). Oklar her karede bir adım ileri
        n = 22; kay = i / 6.; y0 = np.linspace(0, LL, 25); P = np.stack([.045 * np.where(np.arange(25) % 2, 1, -1), y0, .035 * np.where((np.arange(25) // 2) % 2, 1, -1)], 1); a.ark(P, .036, kop=.98, nab=0, bant=2)
        for k in range(n): y = (k + kay) / n * LL; ok(a, max(.05, y), .15 + .03 * math.sin(k * 1.3), .036, k * .55, kop=.05 + .9 * k / n)
    T.parca('kement', np.arange(6) / 18., 6 / 18., kement, YES, dongu=True, yol_boy=LL)
    def uc(a, i, t):                                             # kementin başı: iki çeneli kıskaç, açılır kapanır
        b = [.30, .42, .50, .42][i]
        for s_ in (1, -1): a.ark(np.array([[0, -.15, 0], [s_ * b * .8, .10, .02], [s_ * b, .42, 0], [s_ * b * .35, .72, 0]]), [.05, .075, .06, .004], kop=.5, kat=4)
        ok(a, .12, .22, .05, 1.57, .5)
    T.parca('uc', np.arange(4) / 16., .25, uc, YES, dongu=True)
    def sarma(a, i, t):                                          # hedefi saran dört tur; nabızla bir daralır bir gevşer, üstünden oklar yürür
        sik = [1, .93, .82, .80, .86, .94][i]; n = 40; u = np.linspace(0, 1, n); an = u * 2 * np.pi * 3.5; q = (.50 - .08 * np.sin(np.pi * u)) * sik * (1 + .07 * np.where(np.arange(n) % 2, 1, -1)); P = np.stack([np.cos(an) * q, np.sin(an) * q, .18 + 1.30 * u], 1); a.ark(P, .034, kop=.6, bant=2)
        for k in range(12):
            v = ((k + i / 6.) / 12.) ; g = v * 2 * np.pi * 3.5; q = (.50 - .08 * math.sin(math.pi * v)) * sik * 1.10; m = V3(math.cos(g) * q, math.sin(g) * q, .18 + 1.30 * v); d = V3(-math.sin(g), math.cos(g), .06); z = V3(0, 0, 1); a.ark(np.array([m - d * .12 + z * .12, m + d * .06, m - d * .12 - z * .12]), [.016, .036, .016], kop=.08 * k, nab=0, bant=2)
        if i in (2, 3):                                          # sıkışma anında dışa kaçan akım
            for k in range(6): r = RS(k + i * 7); an2 = k * 1.047; m = cev(an2, .5, .5 + .16 * k); a.ark(kirik(m, m + cev(an2, .42, .1), 2, .10, r), .026, kop=.3)
    T.parca('sarma', np.arange(6) / 15., .4, sarma, YES, dongu=True)
    def kopma(a, i, t):                                          # süre bitince sarmal parça parça açılıp dışa fırlar
        for k in range(14): an = k * 2.4; m = cev(an, .45 + 2.6 * t, .25 + .09 * k - 3.0 * t * t); d = V3(-math.sin(an), math.cos(an), .4 * (-1) ** k); d = dondur(np.array([d]), (0, 0, 1), t * 6)[0]; l = .22 * (1 - t / .45); a.ark(np.array([m - d * l, m + [0, 0, .06], m + d * l]), .034 * (1 - t / .5), kop=.5, bant=2)
    T.parca('kopma', [0, .05, .12, .20, .29, .37], .42, kopma, YES)
    spi = [(np.array([[math.cos(x) * (.45 + .055 * x), math.sin(x) * (.45 + .055 * x)] for x in np.linspace(0, 11, 26)]) * (1 + .05 * np.where(np.arange(26) % 2, 1, -1))[:, None], np.linspace(1, .4, 26), 0)]
    T.iz('iz', spi, 1.3, ('171C12', '2C3A1C'), 'D8FF70', n=320, kalin=.055)
    T.bitir()

# ================================================================ 5  raiton_raiju_tsuiga: iz süren şimşek gelinciği - alçak, uzun gövde dalga dalga sıçrar
CAMG = ('FFFFFF', 'A8F4FF', '3CC4E8', '14609C', '07203E')
def gelincik(a, f, kop0=0.):
    """f: koşu evresi 0..1. Gövde: omurga boyunca altıgen katı halkalar; yelesi ve bacakları şimşek. Baş önde (+Y), yer z=0"""
    n = 9; u = np.linspace(0, 1, n); y = .95 - 1.75 * u; z = .42 + .20 * np.sin(2 * np.pi * (f + u * .85)) * (1 - .35 * u); C = np.stack([0 * u, y, z], 1); q = np.array([.10, .15, .17, .19, .18, .185, .19, .15, .08]); V = []; F = []
    for i in range(n):
        t = birim(C[min(n - 1, i + 1)] - C[max(0, i - 1)]); d = np.cross([1., 0, 0], t)
        for k in range(6): g = math.pi / 6 + k * math.pi / 3; V.append(C[i] + V3(1, 0, 0) * math.cos(g) * q[i] * .85 + d * math.sin(g) * q[i] * 1.1)
    for i in range(n - 1):
        for k in range(6): F.append((i * 6 + k, i * 6 + (k + 1) % 6, (i + 1) * 6 + (k + 1) % 6, (i + 1) * 6 + k))
    F += [tuple(range(6)), tuple((n - 1) * 6 + k for k in range(6))]
    for i in range(n - 1): a.kati(V[i * 6:(i + 2) * 6], [tuple(x - i * 6 for x in g) for g in F[i * 6:(i + 1) * 6]] + [tuple(range(6)), tuple(range(6, 12))], kon=.0, kontur=False, tonlar=(0, 1, 2), kop=.1 + .1 * i, esik=(.55, -.25))
    s_ = [np.array(V)]; W = s_[0] + birim(s_[0] - np.repeat(C, 6, 0)) * .024; W[:6] += [0, .02, 0]; W[-6:] -= [0, .02, 0]; m = W.mean(0); a.ekle(W, [g if np.cross(W[g[1]] - W[g[0]], W[g[2]] - W[g[0]]).dot(W[list(g)].mean(0) - C[min(n - 1, g[0] // 6)]) > 0 else g[::-1] for g in F], 4, .5, 1)
    b = C[0] + [0, .16, .10]; k_ = np.array([[0, .34, -.05], [.12, .02, .09], [-.12, .02, .09], [.13, -.16, .02], [-.13, -.16, .02], [0, -.10, -.11], [0, -.16, .15]]) + b      # baş: kama
    a.kati(k_, [(0, 1, 2), (0, 3, 1), (0, 2, 4), (0, 5, 3), (0, 4, 5), (1, 6, 2), (1, 3, 6), (2, 6, 4), (3, 5, 4), (3, 4, 6)], kon=.02, tonlar=(0, 1, 2), kop=.95, esik=(.5, -.2))
    for x in (1, -1):
        a.kati(np.array([[x * .055, -.04, .10], [x * .135, -.08, .10], [x * .10, -.15, .07], [x * .19, -.24, .33]]) + b, [(0, 1, 3), (1, 2, 3), (2, 0, 3), (0, 2, 1)], kon=.014, tonlar=(0, 1, 2), kop=.9)                  # geriye yatık sivri kulak
        a.kati(np.array([[x * .072, .13, .045], [x * .105, .02, .085], [x * .118, .04, .03]]) + b + [[0, 0, 0], [0, 0, 0], [0, 0, 0]], [(0, 1, 2)], kon=0, kontur=False, tonlar=(4, 4, 4), kop=.95)      # göz: koyu çizik
    for x, i, e in ((1, 1, 0.), (-1, 1, .12), (1, 6, .5), (-1, 6, .62)):      # bacaklar: tek kırıklı kalın şimşek
        g = 2 * np.pi * (f + e); p = C[i] + [x * .13, 0, -.08]; ay = V3(x * .17, p[1] + .42 * math.sin(g), max(.02, .02 + .24 * math.cos(g))); a.ark(np.array([p, (p + ay) / 2 + [x * .05, (-.13 if i < 3 else .13), .04], ay, ay + [0, .10, 0]]), [.05, .058, .035, .004], kop=.6, sivri=(0, 1))
    for i in range(1, n - 1): d = birim(V3(.0, -.75, .8)); l = .30 + .14 * math.sin(i * 2.2 + f * 12.566); p = C[i] + [0, 0, q[i] * .8]; a.ark(np.array([p, p + d * l * .5 + [.05 * (-1) ** i, 0, .05], p + d * l + [0, -.06, 0]]), [.055, .042, .004], kop=.15 + .08 * i, sivri=(0, 1))      # yele
    for k in range(3): w = np.linspace(0, 1, 6); P = np.stack([(.07 * k - .07) * w * 3 + .07 * (-1) ** np.arange(6) * w, C[-1][1] - 1.15 * w, C[-1][2] + .22 * np.sin(2 * np.pi * (f + .85 + w * .5)) * w + .10 * k * w], 1); a.ark(P, np.linspace(.07, .015, 6), kop=.2, sivri=(0, 1), kat=4 if k == 1 else 3)      # üç çatallı kuyruk
def j_raiton_raiju_tsuiga():
    T = Teknik('raiton_raiju_tsuiga')
    def topla(a, i, t):                                          # avucun altından yere yayılan pençe izi gibi kısa yarıklar + yerden çıkan sırt
        for k in range(7): an = -.9 + k * .3; r = RS(k + i // 2); L = .55 + .35 * ((i + k) % 3) / 2; P = kirik(cev(an + 1.57, .14, .03), cev(an + 1.57, .14 + L, .03), 4, .08, r); a.ark(P, .028, kop=.1 * k)
        for k in range(4): u = (i / 8. + k * .25) % 1; h = .30 * math.sin(math.pi * u); y = .25 + .8 * u; a.ark(np.array([[-.10, y - .08, .02], [0, y, h + .04], [.10, y + .08, .02]]), .034, kop=.8)
    T.parca('topla', np.arange(8) / 15., 8 / 15., topla, CAMG, dongu=True)
    T.parca('kos', np.arange(10) / 24., 10 / 24., lambda a, i, t: gelincik(a, i / 10.), CAMG, dongu=True)
    def dogus(a, i, t):                                          # yerden sıçrayıp çıkış: toprak yarılır, üç dal öne savrulur
        for k in range(5): an = 1.57 + (k - 2) * .38; h = [.35, .85, .7, .3][i]; P = np.array([cev(an, .1, .0), cev(an, .5, h), cev(an, 1.0, h * .7), cev(an, 1.5, .03)]); a.dal(kes(P, .25 * max(0, i - 1), 1), [.05, .09, .065, .03][i], RS(k + i), sans=.4, boy=.3, kop=.2 * k)
    T.parca('dogus', [0, .04, .11, .18], .25, dogus, CAMG)
    Z = [0, .033, .10, .18, .27, .36, .45]
    def carp(a, i, t):                                           # hayvan hedefin çevresinde bir tur dolanıp kendini boşaltır: dönen kuyruk kamçıları + dışa pençeler
        kal = [.09, .13, .11, .085, .055, .032, .016][i]; R_ = [.8, 1.7, 2.3, 2.6, 2.75, 2.85, 2.9][i]
        for k in range(3):
            f0 = k * 2.094 + i * .55; n = 9; x = np.linspace(0, 1, n); q = .35 + (R_ - .35) * x; g = f0 + 2.3 * x; P = np.stack([np.cos(g) * q, np.sin(g) * q, 1.0 + .9 * np.sin(np.pi * x) - .95 * x + .16 * (-1) ** np.arange(n)], 1)
            if i >= 4: P = kes(P, .28 * (i - 3), 1)
            a.dal(P, kal * np.linspace(1.15, .55, n), RS(k + i // 2), sans=.6 if i < 5 else 0, boy=.22, kop=.2 + .25 * k, kat=4 if kal > .05 else 3)
        for k in range(9 if i < 5 else 0): an = k * .698 + .2; b = R_ * (.55 + .12 * (k % 3)); a.ark(np.array([cev(an, b * .6, .05), cev(an + .06, b * .85, .30 * (1 - i / 7.)), cev(an, b * 1.25, .03)]), kal * .55, kop=.1 * k)
        for k in range(12): r = RS(k + 9); d = birim(r.normal(0, 1, 3) + [0, 0, .8]); a.kivilcim(V3(0, 0, .8) + d * (.5 + 6 * t) - [0, 0, 5 * t * t], d, .34 * (1 - t), .030 * (1 - t))
    T.parca('carp', Z, .52, carp, CAMG)
    def isabet(a, i, t):                                         # hedefin bacağından boynuna dolanan minik gelincik izi: tek sarmal, başı kalın
        u0 = i / 8.; n = 12; x = u0 + np.linspace(0, .62, n); g = x * 2 * np.pi * 1.5; z = .15 + 1.45 * (.5 - .5 * np.cos(np.pi * (x % 2))); a.ark(np.stack([np.cos(g) * .42, np.sin(g) * .42, z + .05 * (-1) ** np.arange(n)], 1), np.linspace(.010, .046, n), kop=.5, kat=3)
    T.parca('isabet', np.arange(8) / 12., 8 / 12., isabet, CAMG, dongu=True)
    kiv = [(np.stack([np.cos(k * 2.094 + 2.3 * x) * (.3 + 2.3 * x), np.sin(k * 2.094 + 2.3 * x) * (.3 + 2.3 * x)], 1) + RS(k).normal(0, .05, (14, 2)), np.linspace(1.1, .25, 14), 0) for k in range(3) for x in [np.linspace(0, 1, 14)]]
    T.iz('iz', kiv + [(q * .55, w * .6, 0) for q, w, _ in lichtenberg(4.2, 6, RS(2), adim=.35, nokta=160, ic=.6, kill=.6)], 2.9, ('141A20', '20313C'), '8CEBFF', n=384, kalin=.10, lekeler=[(0, 0, .40, 8)])
    pen = [(np.array([[x, -.20], [x * 1.25, .10], [x * 1.1, .34]]), np.array([.9, .8, .1]), 0) for x in (-.22, 0, .22)]; T.iz('pati', pen, .55, ('141A20', '20313C'), '8CEBFF', n=128, kalin=.06, lekeler=[(0, -.22, .16, 5)])
    T.bitir()


# ================================================================ 6  raisen: akım yüklü çelik yıldızlar, saplandıkları yerde birbirine bağlanır
CEL = ('FFFFFF', '9CD8FF', '4C86F0', '2A3C98', '0C1234')
def yildiz(a, R_, faz, kop=.98):
    V = []; F = []
    for k in range(4):                                           # dört kanca bıçak
        g = faz + k * np.pi / 2; c, s_ = math.cos(g), math.sin(g); q = lambda x, y, z: V3(x * c - y * s_, x * s_ + y * c, z); b = len(V); V = [q(.16 * R_, -.20 * R_, 0), q(R_, .10 * R_, 0), q(.55 * R_, .24 * R_, 0), q(.16 * R_, .20 * R_, 0), q(.36 * R_, .03 * R_, .075 * R_), q(.36 * R_, .03 * R_, -.075 * R_)]
        a.kati(np.array(V), [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], kon=.012, tonlar=(2, 3, 3), esik=(.80, .0), kop=kop)
    P = np.array([[.22 * R_ * math.cos(x), .22 * R_ * math.sin(x), z] for z in (.09 * R_, -.09 * R_) for x in np.arange(6) * np.pi / 3]); a.kati(P, [tuple(range(6)), tuple(range(6, 12))[::-1]] + [(k, (k + 1) % 6, 6 + (k + 1) % 6, 6 + k) for k in range(6)], kon=.01, tonlar=(1, 2, 3), kop=kop)
def j_raisen():
    T = Teknik('raisen')
    def topla(a, i, t):                                          # parmak aralarındaki dört yıldız (yelpaze), aralarında sıçrayan akım; merkez el, yıldızlar yatay
        m = [V3((k - 1.5) * .075, .16 - .02 * abs(k - 1.5), (k - 1.5) * .035) for k in range(4)]
        for k in range(4): b = Ag(); yildiz(b, .115, .4 * k); [a.ekle(v + m[k], f, c[:, 0] * 8, c[:, 1], c[:, 2], c[:, 3], u[:, 0], u[0, 1]) for v, f, c, u in [(np.vstack(b.V), b.F, np.vstack(b.C), np.vstack(b.U))]]
        for k in range(3): a.ark(kirik(m[k] + [0, .10, 0], m[k + 1] + [0, .10, 0], 3, .07, RS(i * 3 + k)), .011, kop=.3 * k)
        for k in range(2): a.ark(kirik(m[(i + k * 2) % 4] + [0, .08, 0], m[(i + k * 2) % 4] + [.05 * (-1) ** i, .30, .10 * (-1) ** k], 3, .05, RS(i + 40 * k)), .012, kop=.8)
    T.parca('topla', np.arange(8) / 16., .5, topla, CEL, dongu=True)
    def ucus(a, i, t):                                           # dönen yıldız; dört ucundan geriye savrulan testere dişi yay (disk değil, dört ayrı yay)
        f = -i * np.pi / 2 / 4 * 1.0; yildiz(a, .40, f)
        for k in (0, 2): g = f + k * np.pi / 2 + .10 + np.linspace(0, 1.15, 8); q = (.45 + .08 * np.linspace(0, 1, 8)) * (1 + .13 * np.where(np.arange(8) % 2, 1, -1)); a.ark(np.stack([np.cos(g) * q, np.sin(g) * q, .03 * (-1) ** np.arange(8)], 1), np.linspace(.030, .008, 8), kop=.2 + .2 * k, sivri=(0, 1), bant=2)
        for k in range(2): w = np.linspace(0, 1, 5); P = np.stack([(.26 * (-1) ** k) * (1 - w) + .06 * (-1) ** (np.arange(5) + i), -.45 - .75 * w, .05 * (-1) ** np.arange(5)], 1); a.ark(P, np.linspace(.024, .006, 5), kop=.1, bant=2)
    T.parca('ucus', np.arange(4) / 24., 4 / 24., ucus, CEL, dongu=True)
    def carp(a, i, t):                                           # küçük, sert: dört köşe çakma + saplanan yıldız
        yildiz(a, .34, .3, .9); q = [.35, .75, .62, .40, .22][i]; kal = [.05, .075, .05, .03, .016][i]
        for k in range(4): d = cev(.3 + .785 + k * 1.5708, 1); a.ark(np.array([d * .12, d * q * .55 + [0, 0, .10 * (-1) ** k], d * q * 1.35]), [kal * 1.3, kal, .004], kop=.2 * k, kat=4 if i < 2 else 3)
        for k in range(8): r = RS(k); d = birim(r.normal(0, 1, 3)); a.kivilcim(d * (.25 + 4 * t), d, .20, .020 * (1 - t / .3))
    T.parca('carp', [0, .033, .09, .16, .23], .3, carp, CEL)
    def bag(a, i, t):                                            # saplanan yıldızlar arasında gerilen köprü (birim boy 1, +Y); oyunda iki isabet arası uzunluğa ölçeklenir
        for k in range(2): P = kirik(V3(0, 0, 0), V3(0, 1, 0), 6, .10, RS(i * 2 + k), uc=(0, 0)); P[:, 2] += .10 * np.sin(np.pi * P[:, 1]) * (1 - 2 * k); a.ark(P, .018 - .006 * k, kop=.3 + .4 * k, bant=2)
    T.parca('bag', np.arange(6) / 15., .4, bag, CEL, dongu=True)
    def isabet(a, i, t):                                         # çelik çektiği akımı gövdede kısa köprülerle dolaştırır (dört köşe)
        n = [V3(.24, .20, 1.30), V3(-.24, .20, 1.05), V3(.20, -.22, .80), V3(-.22, -.18, 1.35)]
        for k in range(3): p, q = n[(i + k) % 4], n[(i + k + 1) % 4]; m = (p + q) / 2; m = m + birim(m * [1, 1, 0]) * .28; a.ark(boyunca(np.array([p, m, q]), 4, .07, RS(i * 5 + k)), .026, kop=.3 * k)
    T.parca('isabet', np.arange(6) / 12., .5, isabet, CEL, dongu=True)
    T.iz('iz', [(np.array([[math.cos(.3 + k * 1.5708) * q, math.sin(.3 + k * 1.5708) * q] for q in (0, .35, .75)]) + RS(k).normal(0, .03, (3, 2)), np.array([1., .7, .1]), 0) for k in range(4)], .95, ('15171F', '262C3C'), '9CD8FF', n=192, kalin=.08, lekeler=[(0, 0, .16, 8)])
    T.bitir()


# ================================================================ 7  thunderbolt: gökten çekilen yıldırım; vurduğu yerde kum eriyip dallı cam dikit (fulgurit) olur
GOK = ('FFFFFF', 'CFE2FF', '6E95FF', '3340BC', '0B1038')
def j_thunderbolt():
    T = Teknik('thunderbolt'); Hg = 16.
    def topla(a, i, t):                                          # iki elden göğe tırmanan basamaklı ip (merkez iki elin ortası)
        for k in range(2):
            n = 9; z = np.linspace(0, 2.6, n); f = i / 8.; P = np.stack([(.10 if k else -.10) + .13 * np.where((np.arange(n) + k) % 2, 1, -1) * np.linspace(.3, 1.3, n), .05 * np.cos(np.arange(n) * 2 + k), z], 1); a.ark(kes(P, 0, .55 + .45 * ((i + 4 * k) % 8) / 7.), np.linspace(.034, .010, n), kop=.3 + .4 * k, sivri=(0, 1), bant=2)
        for k in range(3): u = (i / 8. + k / 3.) % 1; z = 2.5 * (1 - u); q = .10 + .20 * (1 - u); halka3(a, V3(0, 0, z), q, .016, (.1, .1, 1), i * .7 + k, n=5, dis=.4, kop=.8)
    T.parca('topla', np.arange(8) / 15., 8 / 15., topla, GOK, dongu=True)
    def ip(a, i, t):                                             # asılınca elden göğe kopan çizgi
        P = kirik(V3(0, 0, 0), V3(0, 2.0, 11), 7, .7, RS(3)); a.dal(kes(P, .3 * max(0, i - 1), 1), [.05, .08, .05, .025][i], RS(i), sans=.5, boy=.16, kop=.4)
    T.parca('ip', [0, .04, .11, .18], .25, ip, GOK)
    Z = [0, .05, .083, .15, .22, .30, .38]
    def yil(a, i, t):
        g = kirik(V3(.9, .5, Hg), V3(0, 0, 0), 8, .95, RS(21)); kal = [.035, .30, .24, .17, .10, .055, .025][i]
        if i == 0:                                               # öncü: kopuk basamaklar yere iner
            for k in range(6): a.ark(kes(g, k / 6. + .02, k / 6. + .125), .10, kop=.5, bant=2)
            return
        P = g if i < 4 else kes(g, .18 * (i - 3), 1)
        a.dal(P, kal * np.linspace(.75, 1.2, len(P)), RS(5 + i // 2), sans=.75 if i < 5 else 0, boy=.20, kop=.3, kat=4 if kal > .05 else 3)
        if i < 5: a.ark(boyunca(g, 15, .42, RS(i)), kal * .22, kop=.1)                                   # ana gövdeyi saran ince tel
        yz = [0, 1.15, 1.6, 1.75, 1.5, 1.2, .9][i]                                                    # yere çarpan taç: köşeli yapraklar
        for k in range(9):                                       # taç: dışa yatık, alçalan kamalar (dik yaprak; bacak değil)
            an = k * .698 + .2; u = cev(an, 1); v = V3(-math.sin(an), math.cos(an), 0); l = yz * (.95 if k % 2 else .6); en = kal * (.62 if i < 4 else .8); m = u * (.22 + .22 * yz); uc_ = u * (.35 + .62 * yz) + [0, 0, l * (1 if i < 4 else .55)]
            a.kati(np.array([m + v * en, m - v * en, m + u * en * .9, m - u * en * .5, uc_]), [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (0, 3, 1, 2)], kon=.022, tonlar=(0, 1, 2), kop=.1 + .09 * k)
        for k in range(12):                                      # kopan toprak parçaları
            r = RS(k + 70); an = r.uniform(0, 6.28); v = r.uniform(1.6, 4.2); tt = max(0, t - .05); q, F = tas(r, .09 + .08 * r.uniform()); a.kati(dondur(q, (1, .4, .2), tt * 12 + k) + cev(an, .3 + v * tt, .1 + 5.5 * r.uniform(.6, 1.2) * tt - 9 * tt * tt), F, kon=.012, tonlar=(3, 4, 4), kop=.5)
    T.parca('yildirim', Z, .46, yil, GOK)
    def cam(a, i, t):                                            # fulgurit: yıldırımın kum içinde bıraktığı dallı cam boru, yerden çıkar (kızgın -> soğuk: iz dokusuyla birlikte)
        b = [.45, 1.08, 1.][i]
        def boru(p, d, l, w, der):
            r = RS(int(abs(p.sum() * 1000)) % 9999 + der); d = birim(d + r.normal(0, .22, 3)); q = p + d * l; x = birim(np.cross(d, [.3, .9, .1])); y = np.cross(d, x); V = [p + (x * math.cos(k * 1.257) + y * math.sin(k * 1.257)) * w for k in range(5)] + [q + (x * math.cos(k * 1.257 + .4) + y * math.sin(k * 1.257 + .4)) * w * .62 for k in range(5)]
            a.kati(np.array(V), [tuple(range(5)), tuple(range(5, 10))] + [(k, (k + 1) % 5, 5 + (k + 1) % 5, 5 + k) for k in range(5)], kon=.014, tonlar=(0, 1, 2), kop=r.uniform(.05, .9))
            if der < 3:
                for m in range(2 if der else 3): boru(q, d + birim(r.normal(0, 1, 3) * [1, 1, .4]) * .75, l * .72, w * .62, der + 1)
        boru(V3(0, 0, -.1), V3(.1, .1, 1), .42 * b, .105, 0)
    T.parca('cam', [0, .06, .12], .2, cam, ('FFF6DC', 'E8C48C', 'A87C58', '5E4238', '1E1418'), dongu=True)
    def isabet(a, i, t):                                         # başın üstünden iki yana inen omuz yayları: her karede yer değiştirir
        for k in range(3): an = k * 2.094 + i * 1.1; P = np.array([cev(an, .04, 1.95), cev(an, .30, 1.72), cev(an + .3, .42, 1.15), cev(an + .1, .30, .62), cev(an + .3, .55, .04)]); a.dal(P + RS(i * 3 + k).normal(0, .03, (5, 3)), .032, RS(i + k), sans=.4, boy=.22, kop=.3 * k)
    T.parca('isabet', np.arange(6) / 12., .5, isabet, GOK, dongu=True)
    ld = lichtenberg(1.9, 8, RS(9), adim=.17, nokta=260, ic=.35, kill=.24); T.iz('iz', ld, 2.1, ('17151C', '3A2A26'), 'FFC67A', n=384, kalin=.10, lekeler=[(0, 0, .46, 11)])
    T.bitir()


if __name__ == '__main__': calistir(globals())
