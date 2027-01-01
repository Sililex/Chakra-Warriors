"""Fūton grup A (Storm tarzı): katı, bantlı, konturlu rüzgâr. Rüzgâr = eksen çevresinde dönen hilal şeritler (beyaz öz, nane bant, camgöbeği koyu bant, koyu petrol kontur),
önde dönen burgu halkaları, ince düz hız çizgileri; yerden kalkan az ve küçük toz + taş. Yarı saydam sis yok.
bash plan/blender/futon/bl.sh grup_a.py -- fuuton_daitoppa"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from canli import *
RS = lambda k: np.random.default_rng(int(k) + 9101)
fr = lambda x: x - math.floor(x)
TP = 2 * math.pi
RUZGAR = ('FFFFFF', 'D6FAF0', '8EE3D2', '4AA9A6', '1A4650')      # öz, bant, koyu bant, gölge, kontur
TOZ = ('FFF4E0', 'E6D2AC', 'BF9F74', '8A6C4C', '3A2A1C')
TOPRAK = ('A07E58', '6A503A')


def serit(a, P, w, kop=.5, kat=4):
    """iki ucu sivri hilal rüzgâr şeridi: ortası kalın"""
    P = np.asarray(P, float); u = np.linspace(0, 1, len(P)); W = w * np.sin(np.pi * u) ** .75 + .004
    a.ark(P, W, kop=kop, kat=kat, sivri=(1, 1), yan=6, nab=0, oz=.5, kon=.2, enaz=.012)


def hiz(a, A, B, w, kop=.5):
    """düz, ince hız çizgisi"""
    a.ark(np.array([A, (np.asarray(A) + B) / 2, B]), [.003, w, .003], kop=kop, kat=2, sivri=(1, 1), yan=4, nab=0, oz=.55, kon=.3, enaz=.008, kt=4)


def yumru(a, c, R, r, olc=(1, 1, .7), tonlar=(1, 2, 3), n=4, m=8):
    """küçük opak toz öbeği: bozulmuş küre, üç keskin ton + kontur"""
    V = [V3(0, 0, -1)]
    for i in range(1, n): f = np.pi * i / n - np.pi / 2; V += [V3(math.cos(f) * math.cos(g), math.cos(f) * math.sin(g), math.sin(f)) for g in np.linspace(0, TP, m, endpoint=False)]
    V.append(V3(0, 0, 1)); V = np.array(V) * (1 + r.normal(0, .1, (len(V), 1))) * R * olc + c
    F = [(0, 1 + (j + 1) % m, 1 + j) for j in range(m)]
    for i in range(n - 2):
        for j in range(m): q = 1 + i * m; F.append((q + j, q + (j + 1) % m, q + m + (j + 1) % m, q + m + j))
    t = len(V) - 1; q = 1 + (n - 2) * m; F += [(q + j, q + (j + 1) % m, t) for j in range(m)]
    a.kati(V, F, kon=.03, tonlar=tonlar, kop=.98)


# ================================================================ Fūton: Daitoppa — ağızdan patlayan dev fırtına: dönen hilal şeritlerden koni, önde burgu, yerden toz
def j_fuuton_daitoppa():
    T = Teknik('fuuton_daitoppa')
    Z = [0, .04, .08, .13, .19, .26, .34, .43, .53, .64, .76]
    AG = V3(0, .4, 1.5)

    def firtina(a, i, t):
        r = RS(i * 13)
        F = 3 + 12 * ss(0, .34, t); son = ss(.5, .8, t); don = t * 7.
        rad = lambda y: .3 + .3 * y
        for k in range(8):                                            # sekiz sarmal hat; her hat boyunca aralıklı hilal parçalar ileri akar
            ph = k * TP / 8 + .3 * fr(k * .618); Rk = .75 + .3 * fr(k * .29); y0 = .3 + 2.2 * fr(k * .41) - t * 9
            while y0 < F:
                L = 2.2 + 1.6 * fr(y0 * .37 + k); a0 = max(.3 + 7 * son, y0); b0 = min(F * (.85 + .15 * fr(k * .37)), y0 + L); y0 += L + .5
                if b0 - a0 < .7: continue
                y = np.linspace(a0, b0, 14); ang = ph + y * .42 + don
                R = rad(y) * Rk
                P = np.stack([np.cos(ang) * R, AG[1] + y, AG[2] + np.sin(ang) * R * .8], 1); P[:, 2] = np.maximum(P[:, 2], .12)
                serit(a, P, (.06 + .016 * y.mean()) * (1 - .6 * son), kop=fr(k * .71 + y0 * .13) * .9 + .05, kat=4 if k % 3 else 3)
        for j in range(3):                                            # ön burgu: eksene dik dönen yarım halkalar
            yc = F - .4 - j * 1.6
            if yc < 1.5: continue
            Rr = rad(yc) * (1.05 + .1 * j); g = np.linspace(0, 3.6, 16) + don * 1.4 + j * 2.1
            P = np.stack([np.cos(g) * Rr, AG[1] + yc + .5 * np.sin(g * .5), AG[2] + np.sin(g) * Rr * .8], 1); P[:, 2] = np.maximum(P[:, 2], .12)
            serit(a, P, (.11 + .02 * yc) * (1 - .7 * son), kop=.3 + .2 * j)
        for k in range(12):                                           # düz hız çizgileri
            g = r.uniform(0, TP); q = r.uniform(.2, 1.1); b = F * r.uniform(.6, 1.05); l = r.uniform(2, 4)
            if b - l < .3 or son > .9: continue
            A = V3(math.cos(g) * rad(b - l) * q, AG[1] + b - l, max(.15, AG[2] + math.sin(g) * rad(b - l) * q * .8)); B = V3(math.cos(g) * rad(b) * q, AG[1] + b, max(.15, AG[2] + math.sin(g) * rad(b) * q * .8))
            hiz(a, A, B, .03, kop=r.uniform(.1, .9))
        if a.n == 0: soluk(a, r)
    T.parca('firtina', Z, .85, firtina, RUZGAR)

    Zt = [0, .08, .17, .27, .38, .5, .63, .77, .92, 1.08, 1.25]
    def toz(a, i, t):
        """yeri süpüren rüzgârın kaldırdığı alçak toz öbekleri (kenarlarda ve önde) + uçan taşlar"""
        r = RS(500)
        for k in range(10):                                           # yere yapışık toz kıvrımları: alçak, dışa kıvrılan krem hilaller
            y0 = 1.5 + k * 1.3; u = ss(y0 / 30, y0 / 30 + .2, t); son = ss(.7, 1.25, t)
            if u <= 0 or son > .97: continue
            sd = 1 if k % 2 else -1; x0 = sd * (.5 + .3 * y0); g = np.linspace(0, 1, 12)
            P = np.stack([x0 + sd * (1.2 + 1.6 * u) * g ** 1.5, y0 + 1.5 * g + 2.5 * u, .1 + (.35 + .5 * u) * np.sin(np.pi * g * .8)], 1)
            serit(a, P, (.08 + .05 * u) * (1 - son), kop=fr(k * .61), kat=3)
        for k in range(14):
            p0 = V3((fr(k * .618) - .5) * 3, 2 + fr(k * .41) * 8, .1); v = V3((fr(k * .27) - .5) * 4, 7 + 5 * fr(k * .73), 3 + 3 * fr(k * .19))
            tt = max(0, t - .05 - .02 * k); p = p0 + v * tt + V3(0, 0, -7 * tt * tt)
            if p[2] < .05: continue
            V, Fc = tas(r, .12 + .08 * fr(k * .5)); a.kati(dondur(V, (1, .3, .2), tt * 9) + p, Fc, kon=.012, tonlar=(2, 3, 3), kop=.98)
        if a.n == 0: soluk(a, r)
    T.parca('toz', Zt, 1.35, toz, TOZ)

    r = RS(77); dl = []
    for k in range(9):                                                # yerde dar, aralıklı sıyrık izleri (merkez = 8 m ileri)
        x0 = (k - 4) * .55 + r.uniform(-.15, .15); y = np.linspace(-6.5 + r.uniform(0, 2), 6.5 - r.uniform(0, 2), 8)
        q = np.stack([x0 * (1 + (y + 7) / 10) + r.normal(0, .05, 8), y], 1); dl.append((q, np.sin(np.linspace(.2, 2.9, 8)) * (.8 + .4 * r.uniform())))
    T.iz('iz', dl, 7.5, TOPRAK, '000000', n=384, kalin=.06, kor_en=0.)
    T.bitir()


if __name__ == '__main__': calistir(globals())
