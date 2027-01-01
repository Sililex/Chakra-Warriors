"""Suiton grup 11 - Kirigakure no Jutsu. Birim metre, ileri = +Y, yukarı = +Z.
blender -b --python grup11.py -- [id...]   (kaynak kareleri: _tmp/vs2/k_kiri.jpg; suiton.mp4 15:04 "Hidden Mist Jutsu")"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from su_akisi import *

BK = dict(akis=0, eksen=(0, 0, 1), sik=(1.0, .4, 1.4, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0)
BS = dict(akis=0, eksen=(0, 0, 1), sik=(.6, .3, 1.0, 0), yat=(0, 0, 0, 0), dil_boy=.0, katman=0)
fr = lambda x: x - np.floor(x)


# ================================================================ Kirigakure
def j_kirigakure_no_jutsu():
    """Kirigakure (suiton.mp4 15:04-15:12, Mei Terumī): mühürle birlikte yapanın çevresinden kalın, beyazımsı gri sis kabarır ve alanı
    tamamen doldurur; kişiler sisin içinde birkaç adımdan ötesini göremez, siluet bile kaybolur. Sis yere yakın daha koyu, tepede beyaz.
    Anime çiziminde sis düz renkli, kenarı belirgin yumru kümeler (saydam pus değil). Oyunda: 'kume' alanın her yanına dizilir, kendi
    döngüsüyle yavaş kabarır; 'dogus' mühürde yapanın ayağından dışa taşar."""
    T = Teknik('kirigakure_no_jutsu')
    rng = np.random.default_rng(21)
    K = 4.0
    LUMP = []
    for i in range(44):                                                                                      # sis yığını: tabanda geniş, 6-7 m'ye kabaran düzensiz yumrular
        a = rng.uniform(0, TP); r = np.sqrt(rng.uniform(0, 1)) * 3.2
        z = rng.uniform(.3, 1.2) + (3.3 - r) * 1.25 * rng.uniform(.4, 1.0)
        LUMP.append((a, r, z, rng.uniform(.7, 1.25) * (1.2 - .07 * z), rng.uniform(0, TP)))
    SER = [(rng.uniform(0, TP), rng.uniform(.5, 2.8), rng.uniform(3.5, 6.2), rng.uniform(1.6, 3.2), rng.uniform(0, TP)) for _ in range(9)]
    def kume(al, t):
        f = TP * t / K
        for a, r, z, s, o in LUMP:                                                                            # her yumru yerinde döner (yuvarlanan sis), soluk alır
            b = a + .18 * np.sin(f + o)
            p = np.array([np.cos(b) * r + .25 * np.cos(f + o), np.sin(b) * r + .25 * np.sin(f + o * 1.3), z + .2 * np.sin(f * 2 + o)])
            al.damga(p, s * (1 + .08 * np.sin(f + o * 2)), float(np.clip((z - 3.6) / 2.0, 0, 1)) * 1.1, .5, (0, 0, 0))
        for a, r, z, L, o in SER:                                                                             # tepeden yatay sızan sis şeritleri (kenarları incelir)
            b = a + f * .15; c0 = np.array([np.cos(b) * r, np.sin(b) * r, z + .2 * np.sin(f + o)])
            d = np.array([-np.sin(b), np.cos(b), 0]); w = np.linspace(-1, 1, 9)
            yol_damga(al, c0 + np.outer(w * L, d) + np.outer(np.sin(w * 3 + f + o) * .15, [0, 0, 1]), .32 * (1 - w ** 2) + .06, .9, (0, 0, 0))
    T.parca('kume', 12, K, ((-5.2, -5.2, -.5), (5.2, 5.2, 7.6)), .1, .16, kume, dongu=True, adapt=.35, pay=.05, boya=BS)
    D = 1.4
    DL = [(i * GA, rng.uniform(.8, 1.2), rng.uniform(0, TP), rng.uniform(.5, 1.0)) for i in range(26)]
    def dogus(al, t):                                                                                         # ayak dibinden dışa taşan, kabararak yükselen sis halkası
        u = ss(0, D, t)
        for a, k, o, h in DL:
            r = .5 + 4.0 * u * k
            p = np.array([np.cos(a) * r, np.sin(a) * r, .2 + h * 2.2 * u + .1 * np.sin(o + t * 4)])
            al.damga(p, (.35 + .85 * u) * k, float(np.clip(u * h * 1.3 - .2, 0, 1)), .5, (np.cos(a) * 3, np.sin(a) * 3, 1))
    T.parca('dogus', 14, D, ((-6.2, -6.2, -.5), (6.2, 6.2, 4.4)), .1, .16, dogus, adapt=.35, pay=.05, boya=BS)
    T.bitir()


# ================================================================ Mizu Bunshin
def j_mizu_bunshin_no_jutsu():
    """Mizu Bunshin (suiton.mp4 8:09-8:21, Kisame): yerden / su yüzeyinden burgulu bir su sütunu insan boyunda yükselir, çevresinde taç
    gibi sıçrayan dilli köpük; sütun kopyanın bedenine dönüşür. Kopya vurulunca bütün beden bir anda suya döner, aşağı yığılıp
    yere taç halinde sıçrar ve gölcük olur. 'yuksel' kopya doğarken, 'cozul' kopya dağılırken."""
    T = Teknik('mizu_bunshin_no_jutsu')
    Y = .7
    def yuksel(al, t):
        u = ss(0, Y * .6, t); geri = ss(Y * .55, Y, t); z = np.linspace(0, 1, 26)
        H = 2.0 * u
        for k in range(3):                                                                                     # üç burgulu su teli yükselir
            a = z * 7 + k * TP / 3 + t * 9
            r = (.38 - .14 * z) * (1 - .7 * geri)
            P3 = np.stack([np.cos(a) * r, np.sin(a) * r, z * H], 1)
            yol_damga(al, P3, (.17 - .06 * z) * (1 - .8 * geri) + .02, .15 + .8 * (z > .88), (0, 0, 3))
        for i in range(16):                                                                                    # tabanda taç sıçraması
            a = i * TP / 16 + .2 * fr(i * .618); w = np.linspace(0, 1, 5); R = .45 + .55 * u
            P3 = np.stack([np.cos(a) * (R + w * .35 * u), np.sin(a) * (R + w * .35 * u), w * (.25 + .35 * fr(i * .37)) * u * (1 - geri * .7)], 1)
            yol_damga(al, P3, .07 * (1 - w) + .02, .4 + .6 * w, (np.cos(a), np.sin(a), 2))
        al.damga(np.array([0, 0, -.02]), .5 + .5 * u, .2, .5, (0, 0, 0))
    T.parca('yuksel', 12, Y, ((-1.6, -1.6, -.3), (1.6, 1.6, 2.4)), .035, .03, yuksel, adapt=.35, pay=.05,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(1.0, .4, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0))
    C = .9
    rng = np.random.default_rng(31)
    GOV = [(rng.uniform(-.25, .25), rng.uniform(-.15, .15), rng.uniform(.1, 1.8), rng.uniform(.14, .24)) for _ in range(34)]
    def cozul(al, t):
        u = ss(0, C * .55, t); yay = ss(C * .25, C, t)
        for x, y, z, r in GOV:                                                                                 # beden aşağı yığılır (yukarıdakiler sonra düşer)
            zz = max(.05, z * (1 - u) - 4.9 * (t * (1 - z / 3)) ** 2 * .3)
            ac = 1 + 1.8 * yay * (1 - zz / 2)
            al.damga(np.array([x * ac, y * ac, zz]), r * (1 - .4 * yay), .25, .5, (0, 0, -3))
        for i in range(20):                                                                                    # yere çarpınca dışa taç
            a = i * TP / 20 + .3 * fr(i * .618); w = np.linspace(0, 1, 5); R = .3 + 1.3 * yay
            hh = (.5 + .4 * fr(i * .41)) * np.sin(np.pi * min(1, yay * 1.1))
            P3 = np.stack([np.cos(a) * (R + w * .4), np.sin(a) * (R + w * .4), w * hh], 1)
            yol_damga(al, P3, .07 * (1 - w) + .02, .5 + .5 * w, (np.cos(a), np.sin(a), 2))
        al.damga(np.array([0, 0, -.03]), .4 + 1.2 * yay, .2, .5, (0, 0, 0))
    T.parca('cozul', 14, C, ((-2.2, -2.2, -.3), (2.2, 2.2, 2.2)), .04, .035, cozul, adapt=.35, pay=.05,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(1.0, .4, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0))
    T.damla(.1, .0, 5, .6)
    T.bitir()


# ================================================================ Gōsuiwan
def j_suiton_gosuiwan_no_jutsu():
    """Gōsuiwan (suiton.mp4 4:07-4:14, Suigetsu): bedendeki su kola pompalanır, kol kasları bir anda kat kat şişer (kemik büyümesi oyunda);
    şişen yumruk vurduğunda önünde suyun dışa saçıldığı sert bir darbe. 'emme': çevreden / bedenden ele akan su telleri (kökü elde);
    'darbe': yumruğun önünde ileri açılan su tacı + şok halkası."""
    T = Teknik('suiton_gosuiwan_no_jutsu')
    rng = np.random.default_rng(41)
    E = .35
    TEL = [(rng.uniform(0, TP), rng.uniform(-.9, .4), rng.uniform(.6, 1.0), rng.uniform(0, 1)) for _ in range(9)]
    def emme(al, t):
        u = ss(0, E, t)
        for a, z, L, g in TEL:                                                                                 # dıştan ele kıvrılarak akan teller
            w = np.linspace(0, 1, 10); bas = 1 - u                                                              # tel kökü ele yaklaşır
            R = L * (w * (1 - u) + .05); aa = a + w * 2.0
            P3 = np.stack([np.cos(aa) * R, np.sin(aa) * R * .6, z * w * (1 - u)], 1)
            yol_damga(al, P3, .05 * (1 - .5 * w) * (.4 + .6 * bas) + .015, .3 + .6 * (w < .15), (0, 0, 0))
        al.damga(np.array([0, 0, 0]), .12 + .1 * u, .5, .5, (0, 0, 0))
    T.parca('emme', 8, E, ((-1.2, -1.2, -1.1), (1.2, 1.2, .6)), .025, .02, emme, adapt=.35, pay=.04,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(1.0, .4, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0))
    D = .5
    def darbe(al, t):
        u = ss(0, D * .55, t); son = ss(D * .5, D, t)
        for i in range(22):                                                                                    # ileri açılan taç dilleri
            a = i * TP / 22 + .15 * fr(i * .618); w = np.linspace(0, 1, 6)
            yon = np.array([np.cos(a) * .9, .55 + .25 * fr(i * .37), np.sin(a) * .9]); yon /= np.linalg.norm(yon)
            L = (1.0 + .8 * fr(i * .29)) * u
            P3 = np.outer(.3 + w * L, yon) - np.outer(w ** 2 * son * .6, [0, 0, 1])
            yol_damga(al, P3, (.09 * (1 - w) + .02) * (1 - .6 * son), .4 + .6 * w, yon * 4)
        R = .4 + 1.5 * u; n = 40; a = np.linspace(0, TP, n + 1)                                               # şok halkası (yumruğa dik)
        P3 = np.stack([np.cos(a) * R, .25 + .6 * u + 0 * a, np.sin(a) * R], 1)
        yol_damga(al, P3, .07 * (1 - son) + .015, .95, (0, 0, 0))
    T.parca('darbe', 10, D, ((-2.6, -.4, -2.6), (2.6, 2.4, 2.6)), .04, .035, darbe, adapt=.35, pay=.05,
            boya=dict(akis=0, eksen=(0, 1, 0), sik=(1.2, .4, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0))
    T.damla(.09, .0, 5, .6)
    T.bitir()


# ================================================================ Tenkyū
def j_tenkyu():
    """Tenkyū (suiton.mp4 4:53-4:59): chakra suya döner, suyun ucu iğne biçiminde sivrilir; tek damla ağızdan sessizce ve çok hızlı
    tükürülür, ardında uzun ince beyaz iz. 'igne': ucu sivri, arkası incelen su iğnesi + uzun iz (döngü, titrer);
    'agiz': dudak önünde açılan küçük su halkası; 'del': deldiği yerde dar delinme halkası + iki yana savrulan damla dilleri."""
    T = Teknik('tenkyu')
    I = .2
    def igne(al, t):
        f = TP * t / I; w = np.linspace(0, 1, 30)
        P3 = np.stack([.012 * np.sin(w * 9 + f) * w, -w * 3.2, .012 * np.cos(w * 7 + f) * w], 1)                 # ileri = +Y: iz arkaya (-Y)
        yol_damga(al, P3, .055 * (1 - w) ** 1.5 + .008, .2 + .75 * (w > .2), (0, -20, 0))
        P4 = np.stack([0 * w[:8], .32 * (1 - w[:8] / w[7]), 0 * w[:8]], 1)                                    # sivri uç
        yol_damga(al, P4, .055 * (w[:8] / w[7]) + .006, .1, (0, 20, 0))
    T.parca('igne', 4, I, ((-.15, -3.4, -.15), (.15, .45, .15)), .01, .008, igne, dongu=True, adapt=.3, pay=.02,
            boya=dict(akis=0, eksen=(0, 1, 0), sik=(1.2, .4, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.0, katman=0))
    A = .25
    def agiz(al, t):
        u = ss(0, A, t); R = .06 + .28 * u; a = np.linspace(0, TP, 33)
        yol_damga(al, np.stack([np.cos(a) * R, .1 + .3 * u + 0 * a, np.sin(a) * R], 1), .025 * (1 - u) + .006, .8, (0, 2, 0))
    T.parca('agiz', 6, A, ((-.45, -.1, -.45), (.45, .55, .45)), .01, .008, agiz, adapt=.3, pay=.02,
            boya=dict(akis=0, eksen=(0, 1, 0), sik=(1.2, .4, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.0, katman=0))
    D = .35
    def dele(al, t):
        u = ss(0, D * .6, t); son = ss(D * .5, D, t); R = .05 + .35 * u; a = np.linspace(0, TP, 33)
        yol_damga(al, np.stack([np.cos(a) * R, 0 * a, np.sin(a) * R], 1), .03 * (1 - son) + .006, .85, (0, 0, 0))
        for i in range(10):
            b = i * TP / 10; w = np.linspace(0, 1, 5); yn = np.array([np.cos(b) * .5, -.8 if i % 2 else .8, np.sin(b) * .5])
            yol_damga(al, np.outer(w * (.3 + .5 * u), yn) - np.outer(w ** 2 * son * .3, [0, 0, 1]), (.035 * (1 - w) + .008) * (1 - .6 * son), .5 + .5 * w, yn * 4)
    T.parca('del', 7, D, ((-.9, -.9, -.9), (.9, .9, .9)), .015, .012, dele, adapt=.3, pay=.02,
            boya=dict(akis=0, eksen=(0, 1, 0), sik=(1.2, .4, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.0, katman=0))
    T.damla(.05, .0, 5, .6)
    T.bitir()


# ================================================================ Obore Awa
def j_obore_awa():
    """Obore Awa (suiton.mp4 7:23-7:35, Utakata): borudan üflenen kabarcıklar hedefi sarıp birleşir, hedef dev bir kabarcığın içinde
    kalır; kabarcığın içi suyla dolar, hedefin ağzından hava kabarcıkları kaçar. Zar dıştan vurulunca patlar, su aşağı boşalır.
    'zar': hedefi saran dev zar (yamulup solur, döngü); 'su': zarın içindeki su gövdesi (üstü dalgalı; oyunda boyu yükselir);
    'hava': ağızdan kaçan küçük kabarcık zinciri (döngü); 'patla': zar patlar, su taç gibi aşağı boşalır."""
    T = Teknik('obore_awa')
    K = 1.2
    def zar(al, t):
        f = TP * t / K
        al.damga(np.zeros(3), 1.25, .0, .5, (0, 0, 0))
        for d, w in (((1, 0, 0), np.sin(f)), ((-1, 0, 0), np.sin(f + 1)), ((0, 1, 0), -np.sin(f)), ((0, -1, 0), -np.sin(f + 1)), ((0, 0, 1), np.cos(f)), ((0, 0, -1), np.cos(f))):
            al.damga(np.array(d, float) * .2 * (1 + .5 * w), 1.12, .0, .5, (0, 0, 0))
    T.parca('zar', 8, K, ((-1.7, -1.7, -1.7), (1.7, 1.7, 1.7)), .04, .03, zar, dongu=True, adapt=.45, pay=.03, boya=dict(BK, yirt_bas=.99))
    S = 1.0
    def su(al, t):                                                                                             # birim yükseklikte su (alt yarımküre dolu, üstü dalgalı)
        f = TP * t / S
        for i in range(60):
            a = i * GA; r = 1.15 * np.sqrt((i + .5) / 60)
            zt = .05 * np.sin(a * 3 + f) + .04 * np.sin(r * 6 - f * 2)
            zb = -np.sqrt(max(0, 1.2 ** 2 - r ** 2)) * .9
            for z in np.linspace(zb + .15, zt - .05, 4):
                al.damga(np.array([np.cos(a) * r * .95, np.sin(a) * r * .95, z]), .2, .15 + .7 * (z > zt - .12), .5, (0, 0, 0))
    T.parca('su', 8, S, ((-1.45, -1.45, -1.3), (1.45, 1.45, .3)), .035, .03, su, dongu=True, adapt=.4, pay=.03,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(1.0, .4, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0))
    H = .8
    def hava(al, t):
        for k in range(5):
            ph = fr(t / H + k / 5.); z = ph * 1.1; x = .05 * np.sin(ph * 12 + k)
            al.damga(np.array([x, .02 * k, z]), .035 + .05 * ph, .0, .5, (0, 0, 1))
    T.parca('hava', 8, H, ((-.25, -.25, -.1), (.25, .35, 1.3)), .012, .01, hava, dongu=True, adapt=.4, pay=.02, boya=dict(BK, yirt_bas=.99))
    P = .7
    rng = np.random.default_rng(51)
    PD = [rng.normal(size=3) for _ in range(40)]
    def patla(al, t):
        u = ss(0, P * .6, t); dus = ss(0, P, t)
        al.damga(np.array([0, 0, -1.0 * dus]), 1.0 * (1 - u) + .05, .5, .5, (0, 0, -2))
        for d in PD:
            d = d / np.linalg.norm(d); p = d * (1.2 + 1.4 * u) + np.array([0, 0, -2.0 * dus * dus])
            yol_damga(al, np.stack([p, p - d * .35 * (1 - u)]), np.array([.08, .03]) * (1 - .5 * u) + .015, .3 + .6 * (d[2] > .3), (0, 0, -1))
        for i in range(18):                                                                                    # yerde taç
            a = i * TP / 18; w = np.linspace(0, 1, 5); R = .6 + 1.6 * dus
            yol_damga(al, np.stack([np.cos(a) * (R + w * .3), np.sin(a) * (R + w * .3), -1.5 + w * .5 * np.sin(np.pi * dus)], 1), .06 * (1 - w) + .02, .5 + .5 * w, (0, 0, 1))
    T.parca('patla', 10, P, ((-3.2, -3.2, -1.8), (3.2, 3.2, 3.0)), .045, .035, patla, adapt=.4, pay=.03, boya=dict(BK, yirt_bas=.6))
    T.damla(.12, .0, 4, .5)
    T.bitir()


if __name__ == '__main__':
    calistir(globals())
