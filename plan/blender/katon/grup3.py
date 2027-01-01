"""Grup 3 - çoklu mermiler (ileri +Y, yukarı +Z; birim metre)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alev_akisi import *

CELIK = dict(akis=0, eksen=(0, 0, 1), sik=(3, 3, 0, 0), yat=(0, 0, 0, 0), dil_boy=0., katman=1, isi=0, boya=(.25, 1.1, 0, 0), c_beyaz=(2.4, 2.4, 2.5), c_sari=(.75, .78, .86), c_turuncu=(.24, .25, .30), c_kizil=(.07, .07, .09), c_kor=(.03, .03, .035))


def yildiz(T, ad, R, kol=4, kivrik=.25):
    """şuriken: ucu sivri kollar, ortası delik görünen göbek"""
    def f(al, t):
        for k in range(kol):
            a = k * 2 * np.pi / kol; w = np.linspace(0, 1, 26); b = a + kivrik * w ** 2; r = (.12 + .88 * w) * R
            for o in (-1, 0, 1): e = o * .13 * R * (1 - w) * (.4 + .6 * w); yol_damga(al, np.stack([np.cos(b) * r - np.sin(b) * e, np.sin(b) * r + np.cos(b) * e, 0 * w], 1), .062 * R * (1 - w) ** .6 + .0128, .55 + .25 * (o == 1), (0, 0, 0), sert=.8)
        for i in range(14): a = i * 2 * np.pi / 14; al.damga(np.array([np.cos(a), np.sin(a), 0]) * .17 * R, .07 * R, .5, .5, (0, 0, 0), 0, .8)
    T.parca(ad, 1, 1., ((-R * 1.1, -R * 1.1, -.05), (R * 1.1, R * 1.1, .05)), R * .034, .008, f, dongu=True, sogu=0, adapt=.3, pay=.02, boya=CELIK)


def j_katon_housenka():
    """Hōsenka: yassı, uzun kuyruklu alev tohumu; içinde şuriken. Çarpınca tohum kabuğu gibi beş dilime yarılır."""
    T = Teknik('katon_housenka'); S = .4
    def tohum(al, t):
        f = 2 * np.pi * t / S; w = np.linspace(0, 1, 30)
        for k in range(3):                                         # yassı gövde: yan yana üç lif, kuyrukta ayrılır
            x = (k - 1) * (.20 + .16 * w ** 2); r = .30 * np.sin(np.pi * (.06 + .94 * w) ** .55) ** 1.1 * (1 - .55 * w) + .012
            yol_damga(al, np.stack([x + .09 * w * np.sin(f - w * 6 + k * 2), .55 - (3.0 + .5 * np.cos(k * 2.6)) * w, .07 * w * np.cos(f - w * 5 + k)], 1), r, 1.2 - .7 * w, (0, -3, 0))
    T.parca('tohum', 10, S, ((-.95, -3.5, -.75), (.95, 1.0, .75)), .055, .04, tohum, dongu=True, sogu=.7, adapt=.45, pay=.4, dil=diller(.32, 3.0, 1.0, (0, -1.2, 0), -2 / S, per=2), boya=dict(akis=0, eksen=(0, 0, -1), sik=(3.4, 1.1, -5.5, 0), yat=(0, .1, 1.2, 0), dil_boy=.22, katman=8, isi=-.16, boya=(1.35, .65, .42, .34)))
    yildiz(T, 'yildiz', .30)
    S2 = .6
    def pat(al, t):
        on = 1 - np.exp(-t * 10); so = ss(.22, S2, t)
        for i in range(5):                                         # beş kabuk dilimi: dışa kıvrılarak açılır
            a = i * 2 * np.pi / 5; u = np.linspace(0, 1, 11); R = 1.7 * on * np.sin(u * 1.8); y = .3 - 1.5 * on * (1 - np.cos(u * 2.2)) * .8
            for q in (-1, 0, 1): b = a + q * .30 * np.sin(np.pi * u); yol_damga(al, np.stack([np.cos(b) * R, y, np.sin(b) * R], 1), (.20 * np.sin(np.pi * (.12 + .87 * u)) ** .8 + .015) * (1 - .7 * so), 1.25 - .5 * u - .5 * so, np.stack([np.cos(a) * 3 * np.exp(-8 * t) + 0 * u, -1 + 0 * u, np.sin(a) * 3 * np.exp(-8 * t) + 0 * u], 1))
        al.damga(np.zeros(3), .5 * (1 - so) + .03, 1.4 - so, .5, (0, 0, 0))
    T.parca('carpma', 14, S2, ((-2.3, -2.6, -2.3), (2.3, 1.0, 2.4)), .07, .03, pat, us=1.3, sogu=.5, adapt=.5, pay=.5, dil=diller_isin(.18, 5.5, .8, (0, .4, 0), lambda t: 3 * (1 - np.exp(-6 * t)) + t, yuk=.2, yir=lambda t: .6 * ss(.26, S2, t)), boya=dict(akis=1, eksen=(0, 0, 0), sik=(7, 1, 2.2, 0), yat=(0, .5, .2, 0), dil_boy=.15, katman=6, isi=.0, boya=(1.0, .9, .48, .32)))
    T.kor(.08, .22)
    T.iz(lambda x, y, r, a, g: ss(0, .14, .34 + .30 * np.abs(np.cos(a * 2.5)) ** 2 - r + .2 * (g(7, 8) - .5)), lambda x, y, r, a, g: ss(.5, .62, g(8, 3)) * ss(.6, .2, r))
    T.bitir()


def j_katon_hosenka_tsumabeni():
    """Tsumabeni: her şuriken'in çevresinden kanca gibi kıvrılıp geriye yatan üç alev tırnağı. Sıyrılınca şuriken ince alev giyer."""
    T = Teknik('katon_hosenka_tsumabeni'); S = .5
    def kanca(al, t):
        f = 2 * np.pi * t / S
        for k in range(3):
            a0 = k * 2 * np.pi / 3 + f / 3.; w = np.linspace(0, 1, 34); a = a0 + w * 2.5; R = .42 + .85 * w ** .8 * np.where(w > .72, 1 - 1.1 * (w - .72), 1)    # çevreden sarılıp dışarı kıvrılan tırnak
            yol_damga(al, np.stack([np.cos(a) * R, .25 - 1.5 * np.sin(w * 1.9) * w ** .8, np.sin(a) * R], 1), .20 * np.sin(np.pi * (.16 + .84 * w)) ** 1.1 * (1 - .55 * w) + .013, 1.25 - .6 * w, (0, -2, 0))
    T.parca('kanca', 12, S, ((-1.6, -1.9, -1.6), (1.6, .8, 1.6)), .05, .018, kanca, dongu=True, sogu=.9, adapt=.45, pay=.35, dil=diller(.27, 3.4, 1.2, (0, -1.3, 0), -1 / S * 1., per=1), boya=dict(akis=0, eksen=(0, 0, -1), sik=(3.0, 1.2, -4.5, 1.2), yat=(0, 0, .9, 0), dil_boy=.13, katman=6, isi=.0, boya=(1.1, .75, .5, .3)))
    yildiz(T, 'yildiz', .34, 4, .5)
    S1 = .35
    def giysi(al, t):
        f = 2 * np.pi * t / S1; w = np.linspace(0, 1, 22)
        for k in range(2): a = w * 7 + k * np.pi - f; e = .26 * (1 - w) ** .7; yol_damga(al, np.stack([np.cos(a) * e, .12 - 1.9 * w, np.sin(a) * e], 1), .12 * (1 - w) ** .8 + .014, 1.2 - .7 * w, (0, -3, 0))
    T.parca('giysi', 8, S1, ((-.55, -2.1, -.55), (.55, .5, .55)), .04, .025, giysi, dongu=True, sogu=.9, adapt=.45, pay=.25, dil=diller(.16, 5, 1.2, (0, -1.2, 0), -2 / S1, per=2), boya=dict(akis=0, eksen=(0, 0, -1), sik=(5, 1.2, -6, 1), yat=(0, 0, 1.1, 0), dil_boy=.10, katman=5, isi=.05, boya=(1.1, .7, .5, .3)))
    S2 = .55
    def pat(al, t):                                                 # parlak çivi gibi ince kancalar dışa savrulur
        on = 1 - np.exp(-t * 11); so = ss(.18, S2, t)
        for i in range(9):
            a = i * GA; z = .9 - 1.5 * (i + .5) / 9; q = np.sqrt(max(.05, 1 - z * z)); w = np.linspace(so * .6, 1, 12); L = (1.0 + .5 * ((i * .37) % 1)) * on; b = a + w ** 2 * 1.5
            yol_damga(al, np.stack([np.cos(b) * q * L * w, np.sin(b) * q * L * w, z * L * w + .35 * w ** 2], 1), .20 * np.sin(np.pi * np.clip(.15 + .85 * w, 0, 1)) ** .8 * (1 - .4 * so) + .014, 1.35 - .6 * w - .5 * so, (0, 0, 1))
        al.damga(np.zeros(3), .34 * (1 - so) + .02, 1.5 - so, .5, (0, 0, 0))
    T.parca('carpma', 12, S2, ((-1.9, -1.9, -1.4), (1.9, 1.9, 2.1)), .06, .036, pat, us=1.3, sogu=.7, adapt=.5, pay=.35, dil=diller_isin(.28, 5, .8, (0, 0, 0), lambda t: 3 * (1 - np.exp(-7 * t)) + t, yuk=.25, yir=lambda t: .4 * ss(.25, S2, t)), boya=dict(akis=1, eksen=(0, 0, 0), sik=(6, 1.2, 2.4, 0), yat=(0, .5, 0, 0), dil_boy=.17, katman=7, isi=.08, boya=(1.2, .65, .48, .3)))
    T.kor(.05, .35)
    T.iz(lambda x, y, r, a, g: ss(0, .1, .26 + .4 * np.abs(np.cos((a + r * 2) * 4.5)) ** 8 - r + .08 * (g(8, 8) - .5)), lambda x, y, r, a, g: ss(.4, .1, r) * ss(.5, .62, g(9, 3)))
    T.bitir()


def j_katon_goenka():
    """Gōenka: içi parlak iri top, çevresinde kısa alev tacı; yere değen kat kat açılan dev alev çiçeği olur."""
    T = Teknik('katon_goenka'); S = .6
    def top(al, t):
        f = 2 * np.pi * t / S
        al.damga(np.zeros(3), .62, 1.15, .5, (0, 0, 0))
        for i in range(26):
            z = 1 - 2 * (i + .5) / 26; a = i * GA; q = np.sqrt(1 - z * z); al.damga(np.array([np.cos(a) * q, np.sin(a) * q, z]) * (.48 + .06 * np.sin(f + i * 2.1)), .27, .95, .5, (0, -1, 0))
        for i in range(8):
            a = i * 2 * np.pi / 8 + .2; w = np.linspace(0, 1, 12); L = 1.5 + .5 * np.cos(i * 2.2); e = .55 * (1 - w ** 1.4) + .12
            yol_damga(al, np.stack([np.cos(a) * e + .10 * w * np.sin(f - 5 * w + i), -.15 - L * w, np.sin(a) * e + .10 * w * np.cos(f - 5 * w + i)], 1), .27 * (1 - w) ** .8 + .014, .95 - .55 * w, (0, -2, 0))
    T.parca('top', 12, S, ((-1.45, -2.6, -1.45), (1.45, 1.35, 1.45)), .07, .05, top, dongu=True, sogu=.6, adapt=.45, pay=.45, dil=diller(.36, 2.4, .9, (0, -1.1, .05), -2 / S, per=2), boya=dict(akis=0, eksen=(0, 0, -1), sik=(2.8, 1., -4., .6), yat=(0, .2, 1.1, 0), dil_boy=.25, katman=8, isi=.04, boya=(1.25, .75, .46, .3)))
    S2 = 1.3
    def cicek(al, t):
        so = ss(.6, S2, t)
        for kat, (n, L, yk, gec, en) in enumerate([(7, 3.2, .8, .00, .50), (6, 2.2, 2.0, .06, .52), (5, 1.25, 3.0, .12, .46), (3, .45, 3.6, .17, .3)]):   # dıştan içe dört sıra yaprak
            on = 1 - np.exp(-max(0, t - gec) * 6.5)
            if on <= .01: continue
            for i in range(n):
                a = i * 2 * np.pi / n + kat * .45; u = np.linspace(0, 1, 12); R = (.25 + L * np.sin(u * 1.75) * on); z = yk * on * (np.sin(u * 1.9) + .25 * u) * (1 - .25 * so) + .1 - .5 * so * u
                for q in (-1, 0, 1):
                    b = a + q * en * np.sin(np.pi * u ** .85) / (1 + .35 * R); yol_damga(al, np.stack([np.cos(b) * R, np.sin(b) * R, z], 1), (.27 * np.sin(np.pi * (.16 + .83 * u)) ** .8 + .016) * (1 - .6 * so), .86 + .2 * kat - .45 * u - .6 * so, np.stack([np.cos(a) * 3 * np.exp(-6 * t) + 0 * u, np.sin(a) * 3 * np.exp(-6 * t) + 0 * u, 1 + 0 * u], 1), kat / 4., kat / 4.)
    T.parca('cicek', 22, S2, ((-4.5, -4.5, -.2), (4.5, 4.5, 5.0)), .115, .035, cicek, us=1.25, sogu=.5, zemin=0, adapt=.5, pay=.35, dil=diller_isin(.22, 5.5, .8, (0, 0, -.8), lambda t: 2.2 * (1 - np.exp(-4 * t)) + t, yuk=.55, yir=lambda t: .7 * ss(.68, S2, t)), boya=dict(akis=1, eksen=(0, -.6, 0), sik=(7, .9, 2.0, 0), yat=(0, .7, 0, 0), dil_boy=.15, katman=6, isi=-.06, boya=(.9, .95, .5, .35)))
    T.kor(.14, .20, uc=1.)
    T.iz(lambda x, y, r, a, g: np.clip(ss(0, .07, .45 + .40 * np.abs(np.cos(a * 3.5)) ** .7 - r) * (.55 + .45 * ss(.05, .16, abs(np.sin(a * 3.5)))) + ss(.35, .1, r), 0, 1), lambda x, y, r, a, g: ss(.12, .03, abs(np.sin(a * 3.5))) * ss(.8, .3, r))
    T.bitir()


def j_katon_homuranagase():
    """Homuranagase: elden atılan, çevresi loblu iri sarı top; arkasında üç ayrı ateş teli. Düşünce loblu halka patlama."""
    T = Teknik('katon_homuranagase'); S = .5
    def top(al, t):
        f = 2 * np.pi * t / S; al.damga(np.zeros(3), .55, 1.35, .5, (0, 0, 0))
        for i in range(13):                                         # yuvarlak loblar: çekirdekten koyu, tomurcuk gibi
            z = 1 - 2 * (i + .5) / 13; a = i * GA; q = np.sqrt(1 - z * z); al.damga(np.array([np.cos(a) * q, np.sin(a) * q, z]) * (.66 + .09 * np.sin(f * (1 + i % 2) + i * 1.7)), .26, .62, .5, (0, -1, 0))
        for k in range(3):                                          # üç tel
            w = np.linspace(0, 1, 30); a = k * 2.094 + w * 3.2; e = .42 * (1 - .35 * w)
            yol_damga(al, np.stack([np.cos(a) * e + .12 * w * np.sin(f - 7 * w + k), -.3 - 3.6 * w, np.sin(a) * e + .12 * w * np.cos(f - 7 * w + k)], 1), .13 * (1 - w) ** .7 + .016, 1.1 - .7 * w, (0, -3, 0))
    T.parca('top', 10, S, ((-1.3, -4.1, -1.3), (1.3, 1.25, 1.3)), .065, .035, top, dongu=True, sogu=.7, adapt=.45, pay=.3, dil=diller(.20, 2.8, .9, (0, -1.0, 0), -2 / S, per=2), boya=dict(akis=0, eksen=(0, 0, -1), sik=(2.8, 1.1, -5., 1.), yat=(0, .1, 1.0, 0), dil_boy=.2, katman=7, isi=.04, boya=(1.1, .9, .5, .3)))
    S2 = 1.0
    def pat(al, t):
        on = 1 - np.exp(-t * 7); so = ss(.4, S2, t)
        for i in range(11):                                         # yere yayılan iri loblar
            a = i * 2 * np.pi / 11 + .2 * np.sin(i * 2.); R = (2.2 + .5 * np.sin(i * 3.1)) * on; al.damga(np.array([np.cos(a) * R, np.sin(a) * R, .35 + .5 * t]), (.62 + .12 * np.cos(i * 2.)) * (1 - .8 * so), .95 - .5 * so, .5, (np.cos(a) * 4 * np.exp(-7 * t), np.sin(a) * 4 * np.exp(-7 * t), .6))
            yol_damga(al, np.stack([np.cos(a) * R * np.linspace(.2, 1, 8), np.sin(a) * R * np.linspace(.2, 1, 8), np.full(8, .3)], 1), .42 * (1 - .8 * so), 1.05 - .5 * so, (0, 0, .5))
        for i in range(7):                                          # ortada kabaran mantar gibi başlar
            a = i * GA; h = 2.6 * on * (.6 + .4 * ((i * .618) % 1)); w = np.linspace(0, 1, 10); yol_damga(al, np.stack([np.cos(a) * .8 * w * on, np.sin(a) * .8 * w * on, h * w + .8 * t * w], 1), (.35 + .38 * w ** 2) * (1 - .8 * so), 1.3 - .45 * w - .6 * so, (0, 0, 3 * np.exp(-5 * t)))
    T.parca('carpma', 18, S2, ((-3.9, -3.9, -.2), (3.9, 3.9, 5.0)), .13, .08, pat, us=1.25, sogu=.5, zemin=0, adapt=.5, pay=.7, dil=diller_isin(.6, 4.2, .7, (0, 0, -.4), lambda t: 2.6 * (1 - np.exp(-5 * t)) + t, yuk=.6, yir=lambda t: .7 * ss(.48, S2, t)), boya=dict(akis=1, eksen=(0, -.3, 0), sik=(5.5, .9, 2.2, 0), yat=(0, .8, 0, 0), dil_boy=.32, katman=8, isi=-.05, boya=(1.3, .6, .44, .3)))
    T.kor(.13, .04, uc=.6)
    T.iz(lambda x, y, r, a, g: np.clip(ss(0, .1, .42 + .12 * np.cos(a * 11) - r) * .7 + ss(.16, .05, abs(r - .62 - .05 * np.cos(a * 11))), 0, 1) * (.6 + .4 * g(7, 8)), lambda x, y, r, a, g: ss(.06, .01, abs(r - .5)) * ss(.45, .6, g(6, 3)))
    T.bitir()


def j_katon_homura_ryusei():
    """Homura Ryūsei: gökte açılan ateş gözü, içinden inen kor çatlaklı kayalar; arkalarında uzun alev. Düşünce krater halkası."""
    T = Teknik('katon_homura_ryusei'); S = .5
    def kaya(al, t):
        R = np.random.RandomState(7); al.damga(np.zeros(3), .42, .30, .5, (0, 0, 0), 0, .8)
        for i in range(16): d = R.normal(size=3); d /= np.linalg.norm(d); al.damga(d * R.uniform(.24, .36), R.uniform(.16, .27), R.uniform(.16, .42), .5, (0, 0, 0), 0, .8)
    T.parca('kaya', 1, 1., ((-.75, -.75, -.75), (.75, .75, .75)), .04, .018, kaya, dongu=True, sogu=0, adapt=.2, pay=.02, boya=dict(akis=0, eksen=(0, 0, 1), sik=(4, 4, 0, 0), yat=(0, 0, 0, 0), dil_boy=0., katman=1, isi=-.05, boya=(.5, .35, 0, -3.4), c_kor=(.014, .010, .010), c_kizil=(.04, .025, .022), c_turuncu=(.10, .055, .04), c_sari=(1.5, .42, .01), c_beyaz=(3.2, 2.0, .15)))
    def alev(al, t):                                                # kayanın önünü yalayıp arkada uzayan kılıf (ön yüzü açık: kaya görünür)
        f = 2 * np.pi * t / S
        for i in range(11):
            a = i * 2 * np.pi / 11; w = np.linspace(0, 1, 28); L = 4.6 + 1.2 * np.sin(i * 2.4); e = np.interp(w, [0, .06, .25, 1], [.44, .62, .46, .10])
            yol_damga(al, np.stack([np.cos(a + w * .8) * e + .14 * w * np.sin(f - 6 * w + i), .28 - L * w, np.sin(a + w * .8) * e + .14 * w * np.cos(f - 6 * w + i)], 1), np.interp(w, [0, .08, .3, 1], [.07, .18, .24, .015]), 1.25 - .75 * w, (0, -4, 0))
    T.parca('alev', 10, S, ((-1.3, -6.3, -1.3), (1.3, .9, 1.3)), .085, .05, alev, dongu=True, sogu=.5, adapt=.45, pay=.5, dil=diller(.40, 2.4, .7, (0, -1.3, 0), -2 / S, per=2, maske=lambda P, t: ss(.2, -.6, P[:, 1])), boya=dict(akis=0, eksen=(0, 0, -1), sik=(2.6, .7, -6, .4), yat=(0, 0, 1.3, 0), dil_boy=.28, katman=8, isi=-.02, boya=(1.3, .6, .44, .3)))
    S3 = 1.6
    def gok(al, t):                                                 # gökte açılan göz: dışa dönen iki halka, ortası boş
        on = 1 - np.exp(-t * 5); so = ss(.9, S3, t)
        for k in range(2):
            n = 40; a = np.linspace(0, 2 * np.pi, n, False) + t * (2.5 if k else -1.8); R = (3.6 - 1.6 * k) * on * (1 + .10 * np.sin(a * 5 + t * 4)); r = (.50 - .12 * k) * (1 + .35 * np.sin(a * 7 + k)) * (1 - .85 * so)
            for i in range(n): al.damga(np.array([np.cos(a[i]) * R[i], np.sin(a[i]) * R[i], .35 * np.sin(a[i] * 3 + k * 2)]), r[i] + .02, 1.0 + .2 * k - .6 * so, .5, (-np.sin(a[i]) * 3, np.cos(a[i]) * 3, 0))
        for i in range(8):
            a = i * 2 * np.pi / 8 + t * 2.; w = np.linspace(0, 1, 12); R = (1.9 + 3.6 * w) * on; b = a + w * 1.1; yol_damga(al, np.stack([np.cos(b) * R, np.sin(b) * R, .5 * w], 1), (.40 * (1 - w) + .02) * (1 - .8 * so), 1.0 - .6 * w - .5 * so, (0, 0, 0))
    T.parca('gok', 22, S3, ((-6.6, -6.6, -1.6), (6.6, 6.6, 1.9)), .16, .09, gok, sogu=.45, adapt=.5, pay=.8, dil=diller_isin(.75, 5.5, .5, (0, 0, 0), lambda t: 2.0 * t, yuk=0.0, yir=lambda t: .8 * ss(1.1, S3, t)), boya=dict(akis=1, eksen=(0, 0, 0), sik=(6, .6, 0., .25), yat=(0, 0, 0, 0), dil_boy=.36, katman=8, isi=-.06, boya=(1.3, .5, .42, .3)))
    S2 = 1.1
    def pat(al, t):                                                 # krater halkası: dışa koşan alev dalgası + ortada kısa direk
        on = 1 - np.exp(-t * 4.5); so = ss(.42, S2, t); n = 46; a = np.linspace(0, 2 * np.pi, n, False)
        R = (.5 + 3.3 * on) * (1 + .07 * np.sin(a * 6 + 1)); h = (1.25 * np.sin(np.pi * np.clip(t / .85, 0, 1)) ** .6 + .05) * (1 + .4 * np.sin(a * 9 + 2))
        for i in range(n):
            w = np.linspace(0, 1, 6); yol_damga(al, np.stack([np.cos(a[i]) * (R[i] + .5 * h[i] * w), np.sin(a[i]) * (R[i] + .5 * h[i] * w), h[i] * w], 1), (.40 * (1 - w) + .02) * (1 - .6 * so), 1.1 - .6 * w - .5 * so, (np.cos(a[i]) * 5 * np.exp(-4 * t), np.sin(a[i]) * 5 * np.exp(-4 * t), 1))
        w = np.linspace(0, 1, 12); yol_damga(al, np.stack([.15 * np.sin(6 * w + 5 * t), .15 * np.cos(6 * w + 5 * t), 3.8 * w * on], 1), (.85 - .7 * w) * (1 - ss(.2, .75, t)) + .02, 1.4 - .5 * w - .6 * so, (0, 0, 4))
    T.parca('carpma', 18, S2, ((-5.2, -5.2, -.2), (5.2, 5.2, 5.2)), .15, .08, pat, us=1.25, sogu=.5, zemin=0, adapt=.5, pay=.8, dil=diller(.7, 1.9, .8, (0, 0, 1.2), 2.6, eks=2, ince=.4), boya=dict(akis=1, eksen=(0, -.5, 0), sik=(7, .9, 3.0, 0), yat=(0, .9, 0, 0), dil_boy=.34, katman=8, isi=-.06, boya=(1.3, .6, .44, .3)))
    T.kor(.20, .03, uc=.5)
    T.iz(lambda x, y, r, a, g: np.clip(ss(.12, .02, abs(r - .66 - .08 * (g(6, 8) - .5))) + ss(.42, .15, r) * .95 + .35 * ss(.66, .5, r), 0, 1), lambda x, y, r, a, g: (1 - ss(0, .06, abs(g(6, 9) - .5))) * ss(.7, .5, r))
    T.bitir()


if __name__ == '__main__': calistir(globals())
