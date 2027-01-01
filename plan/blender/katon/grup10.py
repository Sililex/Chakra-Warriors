"""Grup 10 - adı Katon olmayanlar 2 (birim metre, ileri = +Y, yukarı = +Z)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alev_akisi import *
TP = 2 * np.pi; LS = np.linspace; AY = np.array([1, 1, 1.]), np.array([-1, 1, 1.])
def B(**k): return dict(dict(akis=0, eksen=(0, 0, 1), sik=(1, .4, -4, .3), yat=(0, 0, 0, 0), dil_boy=.1, katman=2, isi=0.), **k)
SIV = lambda n=16: np.sin(np.pi * LS(.08, .95, n)) ** .6


def j_kumo_ryu_kaengiri():
    """Kaengiri (refs/auto): kılıçla çizilen tam çember; ak kesik izi, ardından dışa yatıp yayılan yumuşak, sapsarı alev halkası. İçi boş kalır."""
    T = Teknik('kumo_ryu_kaengiri'); S = 1.0
    def hal(al, t):                                                                                                   # -90°'den başlayan sarmal açılış; halka r 2.4 -> 5.4
        so = ss(.55, S, t); R = 2.3 + 2.7 * (1 - np.exp(-t * 4.2))
        for i in range(40):
            u = i / 40; g0 = t - .20 * u
            if g0 < 0: continue
            on = 1 - np.exp(-g0 * 9); e = (i * .618) % 1; a = -np.pi / 2 - TP * u; q = LS(0, 1, 14); H = (1.0 + 1.1 * e) * on * (1 - .55 * so); r = R - .5 + .9 * e + (1.0 * q + .5 * q * q) * on; b = a - (.16 + .28 * e) * q - .10 * np.sin(q * 5 - t * 9 + i)
            yol_damga(al, np.stack([np.cos(b) * r, np.sin(b) * r, .06 + H * np.sin(q * 1.9) / .95], 1), (.36 * (1 - q) ** .7 + .05) * on * (1 - .85 * so) + .02, 1.1 - .55 * q - .4 * so, np.stack([np.cos(b) * 4, np.sin(b) * 4, 2 * q], 1), 0, 1)
        n = 120; a = -np.pi / 2 - LS(0, min(1, t / .20), n) * TP; yol_damga(al, np.stack([np.cos(a) * R, np.sin(a) * R, .18 + .08 * np.sin(a * 5 + t * 8)], 1), (.26 + .08 * np.sin(a * 7)) * (1 - .9 * so) + .02, .95, (0, 0, 1), 0, 1)
    T.parca('halka', 16, S, ((-7.6, -7.6, -.1), (7.6, 7.6, 3.2)), .145, .055, hal, us=1.4, sogu=.2, zemin=0, adapt=.5, pay=.5, boya=B(eksen=(0, 1, 0), sik=(1.2, .6, 2.5, .3), dil_boy=.15, yirt_bas=.6))
    def kes(al, t):                                                                                                   # bıçağın çizdiği ince ak yay (göğüs hizası, r 2.4)
        n = 110; bas = min(1, t / .16); son = ss(.12, .34, t); a = -np.pi / 2 - LS(son * .98, max(bas, son * .98 + .02), n) * TP; w = np.sin(np.pi * LS(.02, 1, n)) ** .5
        for j in range(2): yol_damga(al, np.stack([np.cos(a) * (2.4 - .13 * j), np.sin(a) * (2.4 - .13 * j), .28 * np.sin(a * .5 + .8) + 0 * a], 1), (.052 - .02 * j) * w + .012, 1.3 - .5 * j, np.stack([np.sin(a) * 9, -np.cos(a) * 9, 0 * a], 1), 0, 1)
    T.parca('kesik', 10, .34, ((-2.7, -2.7, -.5), (2.7, 2.7, .5)), .038, .013, kes, sogu=0, adapt=.4, pay=.1, boya=B(sik=(2, 1, -5, 0), dil_boy=.03, katman=0))
    S2 = .5
    def kil(al, t):                                                                                                   # 1.35 m bıçağı saran sarı alev
        f = TP * t / S2; g = LS(0, 1, 40)
        for k in (-1, 1): yol_damga(al, np.stack([0 * g, 1.40 * g, k * .045 * (1 - g) + .01 * np.sin(g * 14 - f)], 1), .050 * (1 - .6 * g) + .012, 1.15 - .2 * g, (0, 3, 0), 0, 1)
        for j in range(11): u = (j + .5) / 11; h = LS(0, 1, 10); yol_damga(al, np.stack([.10 * np.sin(h * 5 - f + j * 2) * h, 1.35 * u - .35 * h * h, .05 + (.22 + .16 * np.sin(f + j * 2) ** 2) * h], 1), .060 * (1 - h) ** .8 + .012, .9 - .6 * h, (0, -1, 2), 0, 1)
    T.parca('kilic', 8, S2, ((-.3, -.15, -.25), (.3, 1.6, .6)), .022, .008, kil, dongu=True, sogu=.2, adapt=.45, pay=.08, boya=B(sik=(4, 2, -4, .2), dil_boy=.03))
    T.kor(.08, .30, uc=.5)
    T.iz(lambda x, y, r, a, g: ss(.20, .05, abs(r - .74 + .10 * (g(5, 4) - .5))) * .9, lambda x, y, r, a, g: ss(.035, .01, abs(r - .74 + .10 * (g(5, 4) - .5))), n=384)
    T.bitir()


def j_tenro_kaken():
    """Tenrō Kaken: mavi chakra girdabı avuçta döner; kökü mavi, iki ağzı kurt dişi gibi tırtıklı geniş alev kılıcına uzar; saplanınca sırttan üç pençe alev fışkırır."""
    T = Teknik('tenro_kaken'); S = .6
    def gir(al, t):                                                                                                   # r 1, yüzü +Y
        f = TP * t / S
        for k in range(5): q = LS(0, 1, 44); a = k * TP / 5 + 4.4 * q ** .7 - f; r = .10 + .92 * q; yol_damga(al, np.stack([np.cos(a) * r, .18 * (1 - q) ** 2 + .03 * np.sin(q * 9 + k), np.sin(a) * r], 1), .060 * np.sin(np.pi * LS(.1, 1, 44)) ** .7 + .012, 1.3 - .7 * q, np.stack([-np.sin(a) * 4, 0 * q, np.cos(a) * 4], 1), 0, 1)
        a = LS(0, TP, 70); yol_damga(al, np.stack([np.cos(a) * .80, 0 * a, np.sin(a) * .80], 1), .024 + .014 * np.sin(a * 3 - 2 * f), .9, (0, 0, 0), 0, 1); al.damga(np.array([0, .16, 0]), .13, 1.6, .5, (0, 0, 0))
    T.parca('girdap', 8, S, ((-1.2, -.3, -1.2), (1.2, .5, 1.2)), .036, .012, gir, dongu=True, sogu=0, adapt=.4, pay=.1, boya=B(eksen=(0, 1, 0), sik=(2, 2, 2, 0), dil_boy=.04, katman=2))
    L = 2.5
    def kil(al, t):                                                                                                   # 2.5 m: yassı, geniş; dişler öne eğik
        f = TP * t / S; g = LS(0, 1, 46); W = (.20 + .20 * np.sin(np.pi * g ** .8)) * np.clip((1 - g) * 5, 0, 1) ** .6
        for k in LS(-1, 1, 5): yol_damga(al, np.stack([.02 * np.sin(g * 11 - f + k), L * g, k * W * .62], 1), .10 * np.clip((1 - g) * 4, .12, 1) * (1 - .3 * abs(k)) + .012, 1.25 - .45 * abs(k) - .15 * g, (0, 6, 0), 0, 1)
        for s in (-1, 1):
            for j in range(8):
                u = ((j + (t / S)) / 8) % 1; gg = np.sin(np.pi * u) ** .5; h = LS(0, 1, 11); w = np.interp(u, g, W); b = (.34 + .10 * (j % 2)) * gg; yol_damga(al, np.stack([0 * h, L * u * .93 + b * 1.1 * h ** 1.5, s * (w * .8 + b * h * (1 - .25 * h))], 1), .115 * gg * (1 - h) ** .85 + .011, .75 - .6 * h, (0, 5, s * 2), 0, 1)
    T.parca('kilic', 10, S, ((-.4, -.2, -1.1), (.4, 3.2, 1.1)), .036, .012, kil, dongu=True, sogu=.15, adapt=.4, pay=.1, boya=B(sik=(2.5, 1, -5, .2), dil_boy=.05))
    def kok(al, t):                                                                                                   # kabza: mavi alev, geriye kıvrılan üç dil + kılıcın içine akan mavi damar
        f = TP * t / S
        for j in range(9): a = j * GA; h = LS(0, 1, 12); r = .12 + .26 * h; yol_damga(al, np.stack([np.cos(a + h) * r, .12 - (.45 + .2 * np.sin(f + j)) * h, np.sin(a + h) * r], 1), .075 * (1 - h) ** .8 + .012, 1.1 - .7 * h, (0, -3, 0), 0, 1)
        for s in (-1, 1): g = LS(0, 1, 26); yol_damga(al, np.stack([s * .13 * (1 - g) + s * .03, .1 + 1.1 * g, .07 * np.sin(g * 8 - f + s)], 1), .055 * (1 - g) + .012, .9 - .3 * g, (0, 5, 0), 0, 1)
    T.parca('kok', 8, S, ((-.6, -.85, -.6), (.6, 1.4, .6)), .032, .011, kok, dongu=True, sogu=.1, adapt=.4, pay=.1, boya=B(sik=(3, 2, 4, .2), dil_boy=.05))
    S2 = .75
    def sirt(al, t):                                                                                                  # üç kıvrık pençe + saçılan diller
        on = 1 - np.exp(-t * 11); so = ss(.28, S2, t)
        for k in (-1, 0, 1): g = LS(0, 1, 26); yol_damga(al, np.stack([k * (.25 + 1.0 * g) * on, 3.6 * g * on, .9 * np.sin(g * 2.4) * on + .35 * (k == 0) * g - .6 * so * g], 1), (.40 * (1 - g) ** .8) * (1 - .8 * so) + .014, 1.3 - .8 * g - .4 * so, (0, 9, 0), 0, 1)
        for j in range(12): a = j * GA; e = (j * .618) % 1; g = LS(0, 1, 12); r = (.15 + (.5 + .7 * e) * g) * on; yol_damga(al, np.stack([np.cos(a) * r, (1.0 + 1.4 * e) * g * on, np.sin(a) * r], 1), .17 * (1 - g) * (1 - .85 * so) + .013, .9 - .7 * g - .3 * so, (np.cos(a) * 3, 6, np.sin(a) * 3), 0, 1)
    T.parca('sirt', 12, S2, ((-1.9, -.4, -1.5), (1.9, 4.2, 1.9)), .060, .020, sirt, us=1.4, sogu=.3, adapt=.45, pay=.2, boya=B(sik=(1.6, .6, -5, .2), dil_boy=.08, yirt_bas=.55))
    T.kor(.06, .04, uc=.8); T.iz(lambda x, y, r, a, g: ss(.6, .2, r + .4 * (g(5, 3) - .5)), lambda x, y, r, a, g: ss(.03, .01, abs(g(6, 9) - .5)) * ss(.6, .2, r), n=256); T.bitir()


def j_sanmai_no_shinka():
    """Sanmai no Shinka (refs/auto): ak-sarı akkor içli, kızıl kıvrımlı, kat kat kabaran gerçek ateş. Bedende açık önlü manto; ardında üç tepe (üç kat)."""
    T = Teknik('sanmai_no_shinka'); S = 1.0
    def man(al, t):
        f = TP * t / S
        for k in range(3):                                                                                            # üç tepe: sırttan çıkıp ayrılan, alev dili demetleri (ucu savrulur)
            s = k - 1
            for j in range(7):
                e = (j * .618 + k * .3) % 1; v = (j - 3) / 3; g = LS(0, 1, 30); H = (2.45 if s == 0 else 1.95) * (1 - .42 * abs(v) ** 1.3) * (.92 + .08 * np.sin(f + j * 2 + k)); sal = .16 * np.sin(g * 5.5 - f + j * .9 + k * 2) * g ** 1.2
                x = s * (.20 + .80 * g ** 1.3) + v * .30 * np.sin(np.pi * (.18 + .66 * g)) + sal; y = -.36 - .34 * np.sin(np.pi * g * .8) + .12 * np.cos(j * 2.1) * g; yol_damga(al, np.stack([x, y, .40 + H * g], 1), (.165 - .03 * abs(v)) * (1 - g) ** .75 * np.clip(g * 5, .5, 1) + .013, 1.15 - .25 * abs(v) - .75 * g, (s * .5, 0, 4), 0, 1)
        for i in range(15):                                                                                           # etek: yerden dolanarak çıkan alevler; önü açık
            a0 = np.pi / 2 + .62 + (TP - 1.24) * i / 14; g = LS(0, 1, 20); H = .85 + .55 * ((i * .618) % 1) + .18 * np.sin(f + i * 1.9); a = a0 + .40 * g * (1 if i % 2 else -1) * .5; r = .66 - .10 * np.sin(np.pi * g) + .12 * g; yol_damga(al, np.stack([np.cos(a) * r, np.sin(a) * r, .02 + H * g], 1), .125 * (1 - g) ** .7 + .012, 1.05 - .85 * g, (0, 0, 3), 0, 1)
        for i in range(8): u = (t / S + i * .618) % 1; a = -np.pi / 2 + 1.9 * np.sin(i * 2.7); al.damga(np.array([np.cos(a) * .78, np.sin(a) * .70, 1.0 + 1.9 * u]), .085 * np.sin(np.pi * u) + .001, .5 - .3 * u, .5, (0, 0, 3))
    T.parca('manto', 14, S, ((-1.7, -1.35, -.05), (1.7, 1.0, 3.5)), .048, .016, man, dongu=True, sogu=.4, zemin=0, adapt=.45, pay=.2, dil=diller(.05, 3, 1.2, (0, 0, 1.5), 2 / S, eks=2, per=2, ince=.4), boya=B(eksen=(0, 1, 0), sik=(2.2, 1, 2.2, .3), yat=(0, .6, 0, 0), dil_boy=.10))
    S2 = .8
    def tut(al, t):                                                                                                   # tutuşma: ayaktan başa üç halka, biri sönerken öteki açılır
        for k in range(3):
            g0 = (t - .16 * k) / .42
            if not 0 < g0 < 1: continue
            for i in range(14): a = i * TP / 14 + k * .3 + 1.2 * g0; h = LS(0, 1, 12); r = .5 + .9 * g0 * h; yol_damga(al, np.stack([np.cos(a + .5 * h) * r, np.sin(a + .5 * h) * r, .15 + .7 * k + .8 * h * np.sin(np.pi * g0)], 1), .12 * (1 - h) * np.sin(np.pi * g0) ** .6 + .012, 1.3 - .7 * h, (0, 0, 2), 0, 1)
    T.parca('tutus', 10, S2, ((-1.7, -1.7, -.05), (1.7, 1.7, 2.8)), .056, .019, tut, sogu=.2, zemin=0, adapt=.45, pay=.2, boya=B(eksen=(0, 1, 0), sik=(2, 1, 2, .2), dil_boy=.08))
    T.kor(.05, .10, uc=.8); T.iz(lambda x, y, r, a, g: ss(.75, .3, r + .4 * (g(5, 3) - .5)), lambda x, y, r, a, g: ss(.03, .01, abs(g(6, 9) - .5)) * ss(.7, .3, r), n=256); T.bitir()


def j_genjutsu_rinka():
    """Genjutsu Rinka (refs/auto): alevden dev kurt başlı, kaslı iblis. Altın sarısı dolgun gövde, kas hatları koyu turuncu çizgiyle; ağzı açık, sivri kulaklı. Yüzü +Y, boy ~6 m."""
    T = Teknik('genjutsu_rinka'); S = 1.6
    def can(al, t):
        f = TP * t / S; ne = np.sin(f); D = lambda p, r, q=.62, s=0.: al.damga(np.array(p, float), r, q, .5, (0, 0, 0), 0, s)
        L = lambda a, b, r0, r1, q=.62, n=9: [D(np.array(a, float) * (1 - u) + np.array(b, float) * u, r0 * (1 - u) + r1 * u, q) for u in LS(0, 1, n)]
        z = .09 * ne; C = lambda *p: np.array([p[0], p[1], p[2] + z * min(1, p[2] / 3)], float)
        for p, r in [((0, 0, 1.0), .86), ((0, .05, 1.5), .80), ((0, .05, 2.0), .82), ((0, .0, 2.6), .95), ((0, -.1, 3.2), 1.0), ((0, -.15, 3.7), .80)]: D(C(*p), r)
        for m in AY:
            D(C(.62, .48, 3.20) * m, .62 + .03 * ne, .80); D(C(1.05, .35, 3.35) * m, .50, .74); D(C(.95, -.2, 2.65) * m, .60); D(C(.75, -.05, 2.1) * m, .52)          # göğüs, kanat kası
            for k in range(3): D(C(.27, .70 - .04 * k, 2.35 - .43 * k) * m, .25, .85)                                                                                  # karın
            L(C(.35, -.15, 4.05) * m, C(1.45, -.12, 3.85) * m, .46, .50); D(C(1.75, 0, 3.55) * m, .68, .70)                                                            # boyun-omuz
            sal = .12 * np.sin(f + (0 if m[0] > 0 else 1.6)); el = C(2.55, .35 + sal, 2.15) * m; bl = C(2.35, 1.35 + sal, 1.05) * m
            L(C(1.95, .05, 3.2) * m, el, .50, .42, .66); D(C(2.20, .32, 2.75) * m, .48, .75); L(el, bl, .46, .30, .70); D((el * .65 + bl * .35) + np.array([.10, .05, 0]) * m, .44, .72)
            D(bl + np.array([0, .18, -.14]) * m, .34, .8)
            for j, b in enumerate((-.5, -.15, .2, .55)):                                                                                                               # pençe
                d = np.array([np.sin(b) * .8, .80, -.45]); o = bl + np.array([b * .42, .34, -.22]) * m; yol_damga(al, np.stack([o + (d * .72 * u + np.array([0, .0, -.34 * u * u])) * m for u in LS(0, 1, 12)]), .125 * (1 - LS(0, 1, 12)) ** .55 + .02, LS(.8, 1.25, 12), (0, 0, 0))
            L(C(.55, .05, .9) * m, np.array([.85, .25, -.2]) * m, .62, .66)
        B_ = C(0, .28, 4.72); ag = .30 + .07 * np.sin(f * 2)                                                                                                           # baş: kurt
        D(B_, .50, .72); D(B_ + [0, .30, .02], .40, .78); L(B_ + [0, .42, .02], B_ + [0, .88, -.06], .27, .20, .85, 7); L(B_ + [0, .25, -.36], B_ + [0, .70, -.26 - ag * .75], .25, .14, .78, 7); D(B_ + [0, -.25, -.35], .52); D(B_ + [0, .92, .05], .13, .95)
        al.mbolge = lambda P: np.maximum.reduce([P[:, 2] - (B_[2] - .16), -(P[:, 2] - (B_[2] - .30 - ag * np.clip((P[:, 1] - B_[1] - .2) / .6, 0, 1))) - .10, B_[1] + .42 - P[:, 1], abs(P[:, 0]) - .21])
        for m in AY:
            yol_damga(al, np.stack([B_ + (np.array([.30, -.02, .34]) + np.array([.20, -.12, .68]) * u) * m for u in LS(0, 1, 12)]), .19 * (1 - LS(0, 1, 12)) ** .8 + .02, LS(.7, .45, 12), (0, 0, 0))
            D(B_ + np.array([.27, .30, .14]) * m, .12, .55); D(B_ + np.array([.36, .10, -.18]) * m, .26, .7)
            for k in range(4): h = LS(0, 1, 7); yol_damga(al, np.stack([B_ + np.array([.16 - .025 * k, .50 + .13 * k, -.19 - .15 * u * (1.6 if k == 2 else 1)]) * m for u in h]), .045 * (1 - h) + .012, 1.7, (0, 0, 0))
        for i in range(26):                                                                                                                                           # yanan sırt, omuz, baş arkası
            e = (i * .618) % 1; s = 1 if i % 2 else -1; p0 = [C(s * (.3 + 1.6 * e), -.55, 3.9 - .7 * e), C(s * (1.7 + .5 * e), -.35, 3.6 - 1.2 * e), B_ + [s * .35 * e, -.45, .1 - .5 * e]][i % 3]
            h = LS(0, 1, 14); H = .7 + .8 * ((i * .37) % 1) + .18 * np.sin(f * 2 + i); yol_damga(al, np.stack([p0[0] + s * .22 * h + .10 * np.sin(h * 6 - f * 2 + i) * h, p0[1] - .30 * h, p0[2] + H * h], 1), .20 * (1 - h) ** .9 + .025, .55 - .55 * h, (0, 0, 3), 0, 1)
        def ciz(pts, w=.045, n=20, o=.6):
            for m in AY: al.murekkep(egri([np.array(p) * m for p in pts], n), w * SIV(n), o)
        E = B_ + np.array([.25, .36, .12]); ciz([B_ + [.10, .62, .12], B_ + [.24, .52, .24], B_ + [.44, .24, .34]], .055); ciz([E + [-.09, .06, -.03], E, E + [.11, -.06, .06]], .038); ciz([B_ + [.03, .95, .10], B_ + [.12, .80, .12], B_ + [.10, .55, .18]], .022); ciz([B_ + [.0, 1.02, .02], B_ + [.10, .98, .0]], .03, 8)
        ciz([C(.05, .95, 3.50), C(.07, 1.02, 3.05), C(.12, .95, 2.74)]); ciz([C(.12, 1.0, 2.74), C(.65, .98, 2.66), C(1.25, .70, 2.95), C(1.50, .45, 3.30)], .055, 26); ciz([C(.0, .95, 2.55), C(.0, .90, 1.75), C(.0, .86, 1.2)], .035)
        for k in range(3): ciz([C(.04, .92 - .03 * k, 2.14 - .43 * k), C(.30, .92 - .03 * k, 2.10 - .43 * k), C(.55, .75, 2.18 - .43 * k)], .034, 12)
        ciz([C(.62, .72, 2.45), C(.80, .62, 2.0), C(.66, .68, 1.4)], .04); ciz([C(1.30, .48, 3.95), C(1.30, .62, 3.55), C(1.50, .55, 3.15)], .048); ciz([C(2.30, .45, 3.35), C(2.10, .70, 2.95), C(2.25, .75, 2.5)]); ciz([C(2.62, .78, 2.1), C(2.62, 1.05, 1.75), C(2.45, 1.4, 1.35)], .042); ciz([C(.30, .20, 4.25), C(.55, .25, 4.1), C(.95, .30, 4.15)], .04)
    T.parca('canavar', 10, S, ((-3.6, -1.8, -.3), (3.6, 2.6, 6.9)), .098, .042, can, dongu=True, sogu=.15, adapt=.05, pay=.35, boya=B(sik=(1.0, .5, 1.6, .15), dil_boy=.12, katman=0))
    S2 = 1.0
    def gol(al, t):                                                                                                   # yükseldiği ateş halkası (r 2.4)
        f = TP * t / S2
        for i in range(30): a = i * GA; e = (i * .618) % 1; R = 1.2 + 1.5 * e; h = LS(0, 1, 14); H = .7 + 1.1 * ((i * .37) % 1) + .25 * np.sin(f + i * 1.7); yol_damga(al, np.stack([np.cos(a + .35 * h) * (R + .3 * h), np.sin(a + .35 * h) * (R + .3 * h), H * h - .05], 1), .24 * (1 - h) ** .8 + .02, .95 - .8 * h, (0, 0, 3), 0, 1)
        for i in range(22): a = i * GA; R = 2.5 * np.sqrt((i + .5) / 22); al.damga(np.array([np.cos(a) * R, np.sin(a) * R, -.12]), .42, .5, .5, (0, 0, 0))
    T.parca('gol', 10, S2, ((-3.5, -3.5, -.05), (3.5, 3.5, 2.5)), .085, .032, gol, dongu=True, sogu=.3, zemin=0, adapt=.45, pay=.3, boya=B(eksen=(0, 1, 0), sik=(1.2, .7, 2, .3), yat=(0, .5, 0, 0), dil_boy=.15))
    S3 = .9; rs = np.random.RandomState(6); N_ = [(rs.uniform(-1, 1) * w, rs.uniform(-.6, .8), z, .30 + .55 * rs.rand()) for z, w in [(1., .8), (1.6, 1.), (2.2, 1.5), (2.8, 2.2), (3.4, 2.1), (4., 1.1), (4.8, .5)] for _ in range(6)]
    def dag(al, t):                                                                                                   # dağılış: gövde kopup yükselen alev parçalarına bölünür
        u = t / S3
        for i, (x, y, z, r) in enumerate(N_): h = LS(0, 1, 8); yol_damga(al, np.stack([x * (1 + .6 * u) + .2 * np.sin(h * 4 + i) * h, 0 * h + y, z + 2.2 * u * (.5 + r) - .9 * h * (.3 + u)], 1), r * (1 - u) ** .8 * (1 - h) ** .6 + .02, .75 - .6 * u, (0, 0, 3), 0, 1)
    T.parca('dagil', 11, S3, ((-4.2, -1.8, -.2), (4.2, 2.0, 8.0)), .11, .042, dag, sogu=.3, adapt=.45, pay=.35, boya=B(eksen=(0, 1, 0), sik=(1, .5, 2, .3), dil_boy=.2, yirt_bas=.4))
    T.kor(.12, .28, uc=.6); T.iz(lambda x, y, r, a, g: ss(.9, .5, r + .35 * (g(4, 3) - .5)), lambda x, y, r, a, g: ss(.04, .01, abs(g(5, 9) - .5)) * ss(.8, .4, r), n=384); T.bitir()


def j_byoen_hoka():
    """Byōen Hōka (refs/auto): dolu, benekli turuncu top; canavarın mavi alevi ardında kısa kuyruk olur. Patlaması basık benekli kubbe + geriye kıvrık sivri diller, yerde mavi halka. r = 1 birim."""
    T = Teknik('byoen_hoka'); S = .8
    def top(al, t):
        f = TP * t / S; al.damga(np.zeros(3), .86, .55, .5, (0, 0, 0))
        for i in range(34): z = 1 - (i + .5) / 17; a = i * GA; r = np.sqrt(1 - z * z); w = .5 + .5 * np.sin(f + i * 2.1); al.damga(np.array([np.cos(a) * r, z, np.sin(a) * r]) * (.70 + .05 * w), .27 + .05 * w, .25 + .60 * ((i * .618) % 1), .5, (0, 0, 0))
        for i in range(24): a = i * GA; e = (i * .618) % 1; h = LS(0, 1, 9); z = -.75 + 1.4 * e; r = np.sqrt(max(.1, 1 - z * z)); R = r * (.88 + .22 * h); b = a + .3 * h; yol_damga(al, np.stack([np.cos(b) * R, z - .34 * h, np.sin(b) * R], 1), .085 * (1 - h) ** .8 * (.7 + .4 * np.sin(f + i)) + .012, .5 - .3 * h, (0, -3, 0), 0, 1)
    T.parca('top', 10, S, ((-1.4, -1.5, -1.4), (1.4, 1.35, 1.4)), .042, .015, top, dongu=True, sogu=.1, adapt=.45, pay=.15, boya=B(sik=(1.8, .9, 2.2, .3), dil_boy=.08))
    def kuy(al, t):
        f = TP * t / S
        for i in range(13): a = i * TP / 13; h = LS(0, 1, 18); e = (i * .618) % 1; L_ = 1.2 + 1.1 * e + .2 * np.sin(f + i * 2); r = .84 * np.cos(h * 1.1) + .10 * np.sin(h * 6 - f + i); yol_damga(al, np.stack([np.cos(a + .4 * h) * r, -.35 - L_ * h, np.sin(a + .4 * h) * r], 1), .17 * (1 - h) ** .8 + .014, 1.0 - .75 * h, (0, -6, 0), 0, 1)
    T.parca('kuyruk', 8, S, ((-1.3, -3.1, -1.3), (1.3, .1, 1.3)), .05, .018, kuy, dongu=True, sogu=.15, adapt=.45, pay=.15, boya=B(sik=(1.8, .8, 4, .2), dil_boy=.08))
    S2 = 1.3
    def pat(al, t):                                                                                                   # yarıçap ~1.6, oyunda R ile ölçeklenir
        on = 1 - np.exp(-t * 7); so = ss(.55, S2, t)
        for i in range(30): z = (i + .5) / 30; a = i * GA; r = np.sqrt(1 - z * z); al.damga(np.array([np.cos(a) * r * 1.15, np.sin(a) * r * 1.15, z * .62 + .25 * so]) * on, (.34 + .08 * np.sin(i * 2.)) * on * (1 - .85 * so) + .002, .35 + .6 * ((i * .618) % 1) - .4 * so, .5, (np.cos(a) * 2, np.sin(a) * 2, 1))
        for k in range(26):                                                                                           # taç: kubbeden dışa açılıp ucu kıvrılan, boyları düzensiz sivri diller
            e = (k * .618) % 1; a = k * GA; rr = 1.25 * np.sqrt((k + .5) / 26); h = LS(0, 1, 22); H = (1.45 - .75 * rr + .75 * e) * on * (1 - .3 * so); o = rr * (1 + .35 * h) + (.25 + .85 * e) * h ** 1.7; b = a + .7 * h ** 1.5 * (1 if k % 2 else -1); yol_damga(al, np.stack([np.cos(b) * o * on, np.sin(b) * o * on, (.35 * (1 - rr / 1.6) + H * np.sin(h * 1.9)) * on], 1), (.30 - .10 * e) * (1 - h) ** .8 * (1 - .85 * so) * on + .014, 1.05 - .8 * h - .4 * so, (np.cos(a) * 2, np.sin(a) * 2, 3), 0, 1)
        for i in range(18): a = i * TP / 18 + .1; h = LS(0, 1, 12); L_ = (.9 + .7 * ((i * .618) % 1)) * on; yol_damga(al, np.stack([np.cos(a) * (.9 + L_ * h), np.sin(a) * (.9 + L_ * h), .06 + .26 * np.sin(h * 2.4)], 1), .15 * (1 - h) * (1 - .8 * so) + .012, .6 - .5 * h - .2 * so, (np.cos(a) * 4, np.sin(a) * 4, 0), 0, 1)
    T.parca('patla', 15, S2, ((-2.9, -2.9, -.05), (2.9, 2.9, 3.3)), .068, .025, pat, us=1.4, sogu=.3, zemin=0, adapt=.45, pay=.25, boya=B(eksen=(0, 1, 0), sik=(1.3, .7, 2, .3), dil_boy=.12, yirt_bas=.55))
    def hal(al, t):                                                                                                   # yerde dışa koşan mavi alev
        on = 1 - np.exp(-t * 4.5); so = ss(.4, .9, t)
        for i in range(34): a = i * TP / 34; e = (i * .618) % 1; h = LS(0, 1, 10); R = .5 + 2.0 * on + .25 * e; yol_damga(al, np.stack([np.cos(a + .25 * h) * (R + .25 * h), np.sin(a + .25 * h) * (R + .25 * h), (.22 + .30 * e) * h], 1), .10 * (1 - h) * (1 - .85 * so) + .012, 1. - .7 * h - .3 * so, (np.cos(a) * 3, np.sin(a) * 3, 2), 0, 1)
    T.parca('halka', 11, .9, ((-3.4, -3.4, -.05), (3.4, 3.4, .8)), .052, .018, hal, sogu=.2, zemin=0, adapt=.45, pay=.2, boya=B(eksen=(0, 1, 0), sik=(2, 1, 3, .2), dil_boy=.06, yirt_bas=.5))
    T.kor(.18, .26, uc=.6); T.iz(lambda x, y, r, a, g: ss(.9, .5, r + .4 * (g(4, 3) - .5)), lambda x, y, r, a, g: ss(.04, .01, abs(g(5, 9) - .5)) * ss(.8, .3, r), n=384); T.bitir()


def j_nezumi_kedama():
    """Nezumi Kedama (refs/auto): simsiyah, lacivert benekli, tüyleri diken kıl yumağı fare; çevresinde arkaya akan saydam mavi-mor alev kılıfı. Boy ~1 m, ileri +Y."""
    T = Teknik('nezumi_kedama'); S = .4
    def far(al, t):
        f = TP * t / S; zp = .02 * np.sin(f); D = lambda p, r, q=.2: al.damga(np.array(p, float) + [0, 0, zp], r, q, .5, (0, 0, 0))
        for p, r in [((0, -.20, .0), .20), ((0, -.04, .01), .205), ((0, .12, -.005), .175), ((0, .26, -.02), .135), ((0, .37, -.035), .095), ((0, .46, -.045), .055), ((0, .51, -.048), .030)]: D(p, r)
        for m in AY:                                                                                                  # kulak, parlayan göz
            yol_damga(al, np.stack([np.array([.075, .20, .09 + zp]) * m + np.array([.07, -.05, .13]) * m * u for u in LS(0, 1, 6)]), .052 * np.sin(np.pi * LS(.25, .9, 6)) + .01, .25, (0, 0, 0)); D(np.array([.052, .33, .025]) * m, .020, 1.6)
        for i in range(46):                                                                                           # arkaya yatık diken tüy
            z = 1 - (i + .5) / 23; a = i * GA; r = np.sqrt(1 - z * z); n = np.array([np.cos(a) * r, z, np.sin(a) * r]); p = np.array([n[0] * .17, -.04 + n[1] * .24, n[2] * .16 + zp]); d = n * [1, .6, 1] + [0, -.9, 0]; h = LS(0, 1, 6); yol_damga(al, p + np.outer(h, d) * .13, .034 * (1 - h) + .006, .15 + .5 * h, (0, -2, 0))
        for s in (-1, 1):
            for k in (0, 1): g = np.sin(f + (k + (s > 0)) * np.pi) * .10; yol_damga(al, np.array([[s * .10, (.14 if k else -.18), -.12], [s * .12, (.16 if k else -.18) + g * .5, -.20], [s * .12, (.21 if k else -.12) + g, -.25]]), np.array([.045, .030, .016]), .2, (0, 0, 0))
        h = LS(0, 1, 26); yol_damga(al, np.stack([.10 * np.sin(h * 7 - f) * h, -.38 - .62 * h, .02 + .06 * np.sin(h * 5 - f) * h], 1), .024 * (1 - h) + .008, .3, (0, -1, 0))
    T.parca('fare', 8, S, ((-.42, -1.15, -.36), (.42, .62, .42)), .0165, .006, far, dongu=True, sogu=0, adapt=.3, pay=.06, boya=B(sik=(9, 9, 9, .0), dil_boy=.0, katman=0))
    def kil(al, t):
        f = TP * t / S
        for i in range(11): a = i * TP / 11; h = LS(0, 1, 26); e = (i * .618) % 1; y = .62 - (1.75 + .55 * e) * h; R = .31 * np.sin(np.pi * np.clip(h * .95 + .05, 0, 1) ** .62) + .03 + .03 * np.sin(h * 9 - f + i * 2); yol_damga(al, np.stack([np.cos(a) * R, y, np.sin(a) * R * .92], 1), .085 * np.sin(np.pi * LS(.12, 1, 26)) ** .8 + .012, 1.0 - .75 * h, (0, -5, 0), 0, 1)
    T.parca('kilif', 8, S, ((-.6, -2.0, -.6), (.6, .85, .6)), .030, .011, kil, dongu=True, sogu=.1, adapt=.45, pay=.1, boya=B(sik=(3, 1, 5, .1), dil_boy=.05, katman=1))
    S2 = .55
    def pat(al, t):                                                                                                   # mavi çiçek
        on = 1 - np.exp(-t * 14); so = ss(.18, S2, t)
        for i in range(26): z = 1 - (i + .5) / 13; a = i * GA; r = np.sqrt(1 - z * z); d = np.array([np.cos(a) * r, np.sin(a) * r, z]); e = (i * .618) % 1; h = LS(0, 1, 10); yol_damga(al, np.outer(h, d) * (.55 + .7 * e) * on + [0, 0, .1 * so], .15 * (1 - h) ** .8 * (1 - .85 * so) + .010, 1.2 - .6 * h - .4 * so, d * 4, 0, 1)
    T.parca('patla', 10, S2, ((-1.4, -1.4, -1.4), (1.4, 1.4, 1.5)), .046, .016, pat, sogu=.2, adapt=.45, pay=.12, boya=B(akis=1, eksen=(0, 0, 0), sik=(5, 2, 3, 0), dil_boy=.05, yirt_bas=.4))
    def kilt(al, t):                                                                                                  # savrulan kara kıllar
        on = 1 - np.exp(-t * 8); so = ss(.25, S2, t)
        for i in range(34): z = 1 - (i + .5) / 17; a = i * GA * 1.7; r = np.sqrt(1 - z * z); d = np.array([np.cos(a) * r, np.sin(a) * r, z]); e = (i * .618) % 1; h = LS(0, 1, 7); yol_damga(al, d * (.25 + (1.0 + .6 * e) * on) + np.outer(h, d + [0, 0, .3 * np.sin(i)]) * .22, .022 * np.sin(np.pi * LS(.1, .95, 7)) * (1 - .8 * so) + .0065, .2, (0, 0, 0))
    T.parca('kil', 9, S2, ((-2.1, -2.1, -2.1), (2.1, 2.1, 2.1)), .022, .008, kilt, sogu=0, adapt=.3, pay=.05, boya=B(sik=(9, 9, 9, 0), dil_boy=0., katman=0))
    T.kor(.05, .05, uc=.8); T.iz(lambda x, y, r, a, g: ss(.7, .2, r + .5 * (g(6, 3) - .5)), lambda x, y, r, a, g: ss(.04, .01, abs(g(6, 9) - .5)) * ss(.7, .2, r), n=256); T.bitir()


def j_kuchiyose_sototo_kaenken():
    """Sototo Kaenken: cehennem kapısı bekçisi. Mührün çevresinden iki sıra kızıl-kara alev dişi yükselir, çene gibi kapanır ve köpeğin üstünden açılır. Mühür ve köpek oyunun kendi çağrısı."""
    T = Teknik('kuchiyose_sototo_kaenken'); S = 1.5
    def cene(al, t):                                                                                                  # r 2.6; iki yay (sağ, sol) diş dizisi: 0-.35 kapanır, sonra açılıp söner
        cik = ss(0, .22, t); kap = ss(.12, .36, t) * (1 - ss(.42, .75, t)); ac = ss(.45, .9, t); so = ss(.85, S, t)
        for s in (-1, 1):
            for i in range(9):
                b = (i - 4) / 4 * 1.22; d = np.array([s * np.cos(b), np.sin(b), 0]); H = (2.9 if i % 2 == 0 else 1.9) * (1 - .25 * abs(i - 4) / 4) * cik * (1 - .6 * so); h = LS(0, 1, 22); ice = .25 + 1.75 * kap - 1.0 * ac
                p = np.outer(2.6 - ice * h ** 1.6, d) + np.outer(H * h, [0, 0, 1]) + np.outer(.10 * np.sin(h * 5 - t * 11 + i * 2) * h, [np.sin(b), np.cos(b), 0]); yol_damga(al, p, .34 * (1 - h) ** .75 * cik * (1 - .7 * so) + .018, .95 - .75 * h - .25 * so, (0, 0, 5), 0, 1)
            b = LS(-1.35, 1.35, 40); yol_damga(al, np.stack([s * np.cos(b) * 2.6, np.sin(b) * 2.6, .10 + .08 * np.sin(b * 7 + t * 9)], 1), (.26 + .06 * np.sin(b * 9 - t * 8)) * cik * (1 - .8 * so) + .018, .8 - .3 * so, (0, 0, 2), 0, 1)
        for i in range(16): a = i * GA; e = (i * .618) % 1; u = (t * 1.1 + e) % 1; al.damga(np.array([np.cos(a) * (2.6 + .3 * e), np.sin(a) * (2.6 + .3 * e), .3 + 3.2 * u]), .14 * np.sin(np.pi * u) * cik * (1 - so) + .001, .45 - .3 * u, .5, (0, 0, 4))
    T.parca('cene', 18, S, ((-3.5, -3.5, -.05), (3.5, 3.5, 4.0)), .080, .029, cene, us=1.2, sogu=.2, zemin=0, adapt=.45, pay=.3, boya=B(eksen=(0, 1, 0), sik=(1.6, .8, 2.4, .3), yat=(0, .5, 0, 0), dil_boy=.14, yirt_bas=.62))
    S2 = 1.0
    def puf(al, t):                                                                                                   # köpeğin içinden çıktığı direk: ortadan fışkırıp iki yana yarılır
        on = 1 - np.exp(-t * 8); ya = ss(.25, .8, t); so = ss(.45, S2, t)
        for i in range(16): a = i * TP / 16; h = LS(0, 1, 20); R = .75 * (1 - .4 * h) + 1.3 * ya * h; yol_damga(al, np.stack([np.cos(a) * R, np.sin(a) * R * .8, 3.3 * h * on * (1 - .3 * so)], 1), (.36 * (1 - h) ** .7) * on * (1 - .85 * so) + .016, 1.2 - .7 * h - .4 * so, (0, 0, 6), 0, 1)
    T.parca('direk', 12, S2, ((-2.6, -2.4, -.05), (2.6, 2.4, 4.0)), .080, .029, puf, us=1.3, sogu=.3, zemin=0, adapt=.45, pay=.3, boya=B(eksen=(0, 1, 0), sik=(1.5, .8, 3, .3), dil_boy=.14, yirt_bas=.45))
    T.kor(.15, .30, uc=.7); T.iz(lambda x, y, r, a, g: ss(.16, .04, abs(r - .74 + .06 * (g(6, 4) - .5))) * .9 + .3 * ss(.7, .2, r) * ss(.45, .7, g(6, 4)), lambda x, y, r, a, g: ss(.035, .01, abs(r - .74 + .06 * (g(6, 4) - .5))), n=384); T.bitir()


if __name__ == '__main__': calistir(globals())
