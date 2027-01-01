"""Grup 7 - mühür ve hayalet (ileri +Y, yukarı +Z; metre)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alev_akisi import *
from grup2 import ayna_top, dis_sirasi, cene, BAS
TP = 2 * np.pi
KAN = dict(c_beyaz=(4.0, 2.6, 1.2), c_sari=(2.2, .52, .03), c_turuncu=(1.25, .095, .012), c_kizil=(.50, .016, .012), c_kor=(.13, .006, .010))


def j_katon_tenro():
    """Tenrō: avuçtan göğse basılan sivri kızıl alev çiçeği, gövdeye sarılan çapraz damga bandı, ateşlenince içten yanma."""
    T = Teknik('katon_tenro'); S = .55; R = np.random.RandomState(3); Y = [(R.uniform(0, TP), R.uniform(.15, 1.25), R.uniform(.55, 1.15)) for _ in range(34)]
    def cic(al, t):                                                                                                   # eksen +Y (avuçtan hedefe); yapraklar sivri, düzensiz boyda
        on = 1 - np.exp(-t * 16); so = ss(.18, S, t)
        for i, (a, e, L) in enumerate(Y): q = np.linspace(0, 1, 14); d = np.array([np.sin(e) * np.cos(a), -.35 * np.cos(e) + .15, np.sin(e) * np.sin(a)]); p = d * (q * L * on)[:, None]; p[:, 2] += .12 * q * q * on; yol_damga(al, p, .105 * (1 - q) ** .8 * (1 - .75 * so) + .010, 1.25 - .85 * q - .45 * so, d * 4, i * .13, i * .13)
        al.damga(np.zeros(3), .19 * (1 - .8 * so), 2.0, .5, (0, 0, 0)); al.damga(np.array([0, -.10, 0]), .14 * (1 - .8 * so), 2.0, .5, (0, 0, 0))
    T.parca('cicek', 11, S, ((-1.4, -.8, -1.4), (1.4, .5, 1.5)), .036, .011, cic, us=1.5, sogu=.9, adapt=.4, pay=.16, dil=diller_isin(.05, 8, 2, (0, 0, 0), lambda t: 3 * t, yuk=.1), boya=dict(akis=1, eksen=(0, 0, 0), sik=(9, 2.2, 5, 0), yat=(0, .15, 0, 0), dil_boy=.06, katman=5, isi=.04, boya=(1.1, .4, .5, .35), **KAN))
    S2 = .7
    def yan(al, t):                                                                                                   # içten yanma: göğüsten, omuzlardan fışkırıp bedeni saran kollar (boy 2.9)
        g = TP * t / S2
        for i in range(7): q = np.linspace(0, 1, 26); a = i * TP / 7 + 1.5 * q + .15 * np.sin(g + i); r = .40 + .34 * np.sin(q * 2.6) - .18 * q; H = 2.25 + .55 * np.sin(g + i * 2.3); yol_damga(al, yig([np.cos(a) * r, np.sin(a) * r, .05 + H * q], 1), .095 * np.sin(np.pi * np.clip(.18 + .82 * q, 0, 1)) ** .8 + .012, 1.3 - .75 * q, (0, 0, 4), 0, 1)
        for i in range(7): q = np.linspace(0, 1, 11); a = i * GA; b = .55 + .2 * np.sin(g + i * 1.9); z = .7 + .9 * ((i * .618) % 1); yol_damga(al, yig([np.cos(a) * (.2 + b * q), np.sin(a) * (.2 + b * q), z + .55 * b * q ** 1.6], 1), .10 * (1 - q) ** .7 + .012, 1.45 - .7 * q, (np.cos(a) * 3, np.sin(a) * 3, 2))
    T.parca('icyan', 12, S2, ((-1.3, -1.3, -.06), (1.3, 1.3, 3.7)), .05, .015, yan, dongu=True, sogu=.7, zemin=0, adapt=.45, pay=.3, dil=diller(.12, 3.4, 1.2, (0, 0, 1.15), 2 / S2, eks=2, per=2, ince=.4), boya=dict(akis=0, eksen=(0, 1, 0), sik=(4, 1.2, 4, .4), yat=(0, .8, 0, 0), dil_boy=.14, katman=7, isi=0, boya=(1.2, .55, .45, .3)))
    P = []                                                                                                            # damga bandı: gövde elipsine oturan iki çapraz kuşak; 8 adımda ortadan uçlara yayılır
    for k in range(8):
        V, F, C = [], [], []
        for on_ in (1, -1):
            for s in (1, -1):
                for yonu in (1, -1):
                    n = 4
                    for i in range(n):
                        u0, u1 = (k + i / n) / 8 * yonu, (k + (i + .62) / n) / 8 * yonu; kal = [(u0, u1, (.25, .035, .085), 0.), (u1, (k + (i + 1) / n) / 8 * yonu, (.50, .30, .46), .004)]
                        for a, b, rk, ek in kal:
                            o = len(V)
                            for u in (a, b):
                                th = s * u * 1.15; z = -.05 + .37 * u * 1.0; ax = .205 - .02 * (u < -.4) + ek; by = .158 + ek - .02 * abs(u); m = np.array([np.sin(th) * ax, on_ * np.cos(th) * by, z]); tg = np.array([np.cos(th) * ax * s * 1.15, -on_ * np.sin(th) * by * s * 1.15, .37]); tg /= np.linalg.norm(tg); nr = np.array([np.sin(th) / ax, on_ * np.cos(th) / by, 0]); nr /= np.linalg.norm(nr); yn = np.cross(tg, nr)
                                for w_ in (-.052, 0, .052): V.append(tuple(m + yn * w_ + nr * (.004 * (w_ == 0)))); C.append(rk)
                            F += [(o, o + 1, o + 4, o + 3), (o + 1, o + 2, o + 5, o + 4)]
        P.append((V, F, C))
    T.kati('bant', P); T.kor(.03, .16)
    T.iz(lambda x, y, r, a, g: ss(.5, .2, r + .2 * (g(4, 3) - .5)) + ss(.05, .015, abs(r - .72)) * .8 + ss(.06, .02, abs(np.sin(a * 4)) * r) * ss(.72, .6, r), lambda x, y, r, a, g: ss(.022, .004, abs(r - .72)) + ss(.025, .005, abs(np.sin(a * 4)) * r) * ss(.72, .6, r), n=384)
    T.bitir()


def j_katon_goka_tenro():
    """Gōka Tenrō: avuçta dönen kızıl girdap; temasta dev damga çemberi (dışa sivrilen alev dilleri + dönen halka), hedefi saran kızıl kefen."""
    T = Teknik('katon_goka_tenro'); S = .5
    def avuc(al, t):
        d = TP / 4 * t / S
        for k in range(4): q = np.linspace(0, 1, 26); a = d + k * TP / 4 + 3.6 * q; r = .05 + .40 * q; yol_damga(al, yig([np.cos(a) * r, .16 - .30 * q, np.sin(a) * r], 1), .065 * np.sin(np.pi * np.clip(.15 + .85 * q, 0, 1)) ** .8 + .008, 1.4 - .7 * q, yig([-np.sin(a) * 2, 0, np.cos(a) * 2], 1), 0, 1)
        al.damga(np.array([0, .14, 0]), .10, 2., .5, (0, 0, 0))
    T.parca('avuc', 8, S, ((-.6, -.3, -.6), (.6, .4, .6)), .024, .008, avuc, dongu=True, sogu=1.5, adapt=.4, pay=.08, dil=diller(.04, 8, 3, (0, -.6, .5), 2 / S, eks=2, per=2), boya=dict(akis=2, sik=(9, 1.2, 4, 0), yat=(0, .2, 0, 0), dil_boy=.04, katman=5, **KAN))
    S2 = .95
    def dam(al, t):
        on = 1 - np.exp(-t * 11); so = ss(.38, S2, t)
        for i in range(24):                                                                                           # uzun-kısa sivri ışınlar, hepsi hafif aynı yöne bükük
            L = (2.9 if i % 3 == 0 else 1.7 + .4 * np.sin(i * 2.7)) * on; q = np.linspace(0, 1, 22); a = i * TP / 24 + .42 * q; r = .55 * on + L * q; yol_damga(al, yig([np.cos(a) * r, -.5 * q * L * .3, np.sin(a) * r], 1), .17 * (1 - q) ** .85 * (1 - .7 * so) + .014, 1.25 - .8 * q - .5 * so, yig([np.cos(a) * 5, 0, np.sin(a) * 5], 1), i * .2, i * .2)
        for rr, kl, u in ((.95, .11, 1), (1.85, .075, -1)):                                                           # iki mühür halkası: kesik kesik
            for k in range(6): w = np.linspace(0, 1, 18); a = k * TP / 6 + w * TP / 6 * .80 + u * 2.2 * t; yol_damga(al, yig([np.cos(a) * rr * on, -.12, np.sin(a) * rr * on], 1), kl * np.sin(np.pi * np.clip(.08 + .86 * w, 0, 1)) ** .4 * (1 - .8 * so) + .01, 1.5 - .7 * so, (0, 0, 0))
        al.damga(np.zeros(3), .42 * (1 - .7 * so) * on + .02, 2.0, .5, (0, 0, 0))
    T.parca('damga', 15, S2, ((-4.0, -1.5, -4.0), (4.0, .9, 4.0)), .085, .022, dam, us=1.4, sogu=.5, adapt=.45, pay=.35, dil=diller_isin(.14, 7, 1.2, (0, 0, 0), lambda t: 3 * t, yuk=.1), boya=dict(akis=1, eksen=(0, 0, 0), sik=(9, 1., 5, 0), yat=(0, .2, 0, 0), dil_boy=.14, katman=6, boya=(1.1, .4, .45, .32), **KAN))
    S3 = .8
    def kef(al, t):                                                                                                   # birim kefen (yarıçap 1, boy 1): dev hedefe ölçeklenir; çapraz kuşak gibi sarılan kollar + yalayan diller
        g = TP * t / S3
        for s in (1, -1):
            for k in range(4): q = np.linspace(0, 1, 44); a = k * TP / 4 + s * 2.6 * q + s * g / 4.; r = .98 - .25 * q ** 2; yol_damga(al, yig([np.cos(a) * r, np.sin(a) * r, .02 + .95 * q], 1), .05 * np.sin(np.pi * np.clip(.12 + .85 * q, 0, 1)) ** .7 + .008, 1.15 - .45 * q, yig([-np.sin(a) * s * 2, np.cos(a) * s * 2, 1], 1), 0, 2)
        for i in range(17): a = i * GA; z = .9 * ((i * .618) % 1); b = .34 * (.75 + .35 * np.sin(g + i * 1.9)); q = np.linspace(0, 1, 10); yol_damga(al, yig([np.cos(a + .4 * q) * (.95 + .16 * np.sin(q * 2.4)), np.sin(a + .4 * q) * (.95 + .16 * np.sin(q * 2.4)), z + b * q], 1), .065 * (1 - q) ** .7 + .008, 1.1 - .65 * q, (0, 0, 2))
    T.parca('kefen', 12, S3, ((-1.45, -1.45, -.03), (1.45, 1.45, 1.6)), .045, .015, kef, dongu=True, sogu=1.0, zemin=0, adapt=.45, pay=.18, dil=diller(.10, 4, 1.6, (0, 0, 1.1), 2 / S3, eks=2, per=2), boya=dict(akis=2, sik=(5, 1.5, 5, 0), yat=(0, .8, 0, 0), dil_boy=.09, katman=6, boya=(1.15, .5, .45, .3), **KAN))
    T.kor(.05, .28)
    T.iz(lambda x, y, r, a, g: np.clip(ss(.04, .012, abs(r - .86)) + ss(.03, .01, abs(r - .52)) + ss(.3, .12, r) + ss(.05, .015, abs(np.sin(a * 6)) * r) * ss(.52, .56, r) * ss(.86, .82, r), 0, 1), lambda x, y, r, a, g: ss(.018, .004, abs(r - .86)) + ss(.014, .004, abs(r - .52)) + ss(.022, .005, abs(np.sin(a * 6)) * r) * ss(.52, .56, r) * ss(.86, .82, r), n=640)
    T.bitir()


def maske(t, S, n=96, m=150):
    """Onidōrō yüzü (refs/demon_lantern): boynuzsuz maske; üstü iki yandan yükselen alev dillerine karışır. Köşe bilgisi: kenara uzaklık, çizgi, göz, ağız"""
    f = TP * t / S; X, Z = np.meshgrid(np.linspace(-.52, .52, n), np.linspace(-.56, 1.12, m)); ax = np.abs(X)
    w = np.interp(Z, [-.52, -.47, -.40, -.28, -.12, .04, .20, .34, .46, .56], [.02, .13, .21, .27, .31, .345, .34, .27, .10, -.25]); sd = np.minimum((w - ax) * .85, Z + .51)
    for i, (x0, z0, zt, b) in enumerate([(-.25, .04, 1.04, .17), (.26, .02, .88, .16), (-.12, .18, .70, .16), (.11, .18, .78, .15), (.0, .2, .56, .16), (-.35, -.10, .30, .05), (.36, -.12, .36, .05), (-.31, -.30, -.02, .045), (.31, -.28, .02, .045), (.20, .2, .60, .07)]):
        zt = zt + .07 * np.sin(f * (1 + i % 2) + i * 2.1); q = np.clip((Z - z0) / (zt - z0), 0, 1.2); c = x0 + .07 * q ** 1.4 * np.sin(q * 5.5 - f + i * 1.7) - .05 * np.sign(x0 + 1e-6) * q * (z0 < .2) * (zt > .5); hw = b * np.clip(1 - q, 0, 1) ** .9 * (1 + .18 * np.sin(q * 11 - 2 * f + i)) - .055 * q ** 2 - .12 * (q > 1.15); sd = np.maximum(sd, np.where(Z > z0 - .05, (hw - np.abs(X - c)) * .8, -1))
    def mes(pts, n=26):
        P = egri(np.array([(a, 0, b) for a, b in pts]), n)[:, [0, 2]]; return np.sqrt(((ax[..., None] - P[:, 0]) ** 2 + (Z[..., None] - P[:, 1]) ** 2)).min(-1)
    L = np.zeros_like(X)
    for pts, kl in [([(.025, -.03), (.04, .09), (.085, .20), (.08, .30)], .009), ([(.0, .03), (.02, .12), (.03, .22)], .006), ([(.05, .015), (.14, .085), (.25, .13), (.32, .12)], .010), ([(.055, -.055), (.14, -.065), (.23, -.02), (.28, .06)], .007), ([(.035, -.04), (.04, -.12), (.085, -.165), (.07, -.20), (.02, -.195)], .008),
                    ([(.085, -.14), (.165, -.20), (.20, -.30), (.17, -.38)], .009), ([(.33, .0), (.27, -.09), (.17, -.12)], .007), ([(.0, -.262), (.06, -.245), (.13, -.265), (.19, -.315)], .009), ([(.0, -.385), (.08, -.39), (.15, -.365), (.19, -.315)], .009), ([(.0, -.455), (.08, -.445), (.13, -.42)], .007), ([(.29, -.16), (.235, -.31), (.15, -.43)], .008), ([(.13, .24), (.20, .30), (.22, .40)], .006)]:
        L = np.maximum(L, np.exp(-(mes(pts) / kl) ** 2 * .7))
    u = np.clip((ax - .065) / .195, 0, 1); dis_ = np.maximum(.065 - ax, ax - .26); goz = np.where(dis_ > 0, -dis_, (.006 + .030 * np.sin(np.pi * u) ** .8) - np.abs(Z - (-.030 + .085 * u))); u2 = np.clip(ax / .15, 0, 1); ag = np.where(ax > .155, .155 - ax, .026 * (1 - u2 ** 3) + .003 - np.abs(Z - (-.318 - .012 * u2 ** 2)))
    g = lambda x, z, sx, sz: np.exp(-((ax - x) / sx) ** 2 - ((Z - z) / sz) ** 2)
    Y = .27 * np.sqrt(np.clip(1 - (X / .47) ** 2, 0, 1)) + .075 * g(0, -.12, .055, .09) + .045 * g(.14, .10, .14, .045) - .05 * g(.16, .01, .09, .05) + .045 * g(.22, -.12, .08, .07) + .04 * g(0, -.31, .16, .09) + .035 * g(0, -.45, .10, .05) - .20 * np.clip(-.30 - Z, 0, 1) - .30 * np.clip(Z - .20, 0, 2) ** 1.25
    cols = np.stack([np.clip(.5 + sd / .4, 0, 1), np.clip(L, 0, 1), np.clip(.5 + goz / .05, 0, 1), np.clip(.5 + ag / .05, 0, 1)], -1).reshape(-1, 4); tut = (sd > -.05); I = np.arange(n * m).reshape(m, n); F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); F = F[tut.reshape(-1)[F].any(1)]
    P = np.stack([X, Y, Z], -1).reshape(-1, 3); k = np.unique(F); es = np.full(n * m, -1); es[k] = np.arange(len(k)); P, cols, F = P[k], cols[k], es[F]; at = np.zeros((len(P), 8)); at[:, 0] = cols[:, 0]; at[:, 1] = cols[:, 2]; at[:, 7] = cols[:, 3]
    gy = np.stack(np.gradient(Y), 0); N = np.stack([-gy[1] / (1.04 / (n - 1)), np.ones_like(Y), -gy[0] / (1.68 / (m - 1))], -1).reshape(-1, 3)[k]; N /= np.linalg.norm(N, axis=1)[:, None]
    return P, N, at, cols[:, 1], [tuple(int(a) for a in q) for q in F]


def j_katon_onidoro():
    """Onidōrō: havada asılı, yarı saydam kızıl hayalet yüzler; çizgileri parlak, gözleri soluk sarı, üstleri aleve karışır. Çarptığı yerde saydam kızıl alev kabarır."""
    T = Teknik('katon_onidoro'); S = .9; kl = [nesne('yuz_%02d' % f, maske(f * S / 8, S), 1.) for f in range(8)]; T.obs += kl; T.p['yuz'] = dict(kare=8, sure=S, dongu=True, zaman=[round(f * S / 8, 4) for f in range(8)], katman=0, dil_boy=0.)
    S2 = 1.0
    def sut(al, t):
        on = 1 - np.exp(-t * 9); so = ss(.42, S2, t)
        for i in range(8): q = np.linspace(0, 1, 22); a = i * TP / 8 + .9 * q; H = (3.9 if i % 2 == 0 else 2.5) * on * (1 - .2 * so); r = .30 + (1.25 * q ** .7 - .75 * q ** 3) * on; yol_damga(al, yig([np.cos(a) * r, np.sin(a) * r, .05 + H * q], 1), .40 * np.sin(np.pi * np.clip(.25 + .75 * q, 0, 1)) ** .8 * (1 - .75 * so) + .016, 1.3 - .75 * q - .55 * so, (0, 0, 7 * (1 - on) + 2), 0, 1)
        for i in range(11): a = i * GA; q = np.linspace(0, 1, 10); r = .3 + 2.0 * on * q; yol_damga(al, yig([np.cos(a) * r, np.sin(a) * r, .15 + .9 * on * np.sin(q * 2.4)], 1), .26 * (1 - q) ** .7 * (1 - .75 * so) + .014, 1.2 - .6 * q - .55 * so, (np.cos(a) * 4, np.sin(a) * 4, 2))
    T.parca('sutun', 14, S2, ((-3, -3, -.1), (3, 3, 5.4)), .115, .04, sut, us=1.35, sogu=.4, zemin=0, adapt=.5, pay=.5, dil=diller_isin(.32, 7, .6, (0, 0, -1), lambda t: 3 * t, yuk=.5, yir=lambda t: .9 * ss(.5, S2, t)), boya=dict(akis=0, eksen=(0, 1, 0), sik=(2.6, .8, 4, .3), yat=(0, .8, 0, 0), dil_boy=.22))
    T.kor(.035, .18)
    T.iz(lambda x, y, r, a, g: np.clip(ss(.8, .45, r + .35 * (g(4, 3) - .5)) * (.6 + .5 * g(7, 4)), 0, 1), lambda x, y, r, a, g: ss(.06, .01, abs(g(5, 9) - .5)) * ss(.7, .3, r), n=384)
    T.bitir()


def j_katon_karura():
    """Karura: ağızdan çıkan üç kızıl ışın birleşip dişli gagalı, geniş kanatlı alev kuşuna döner; çarpınca iki dev kanat gibi açılan patlama."""
    T = Teknik('katon_karura'); S = .75; KZ = dict(c_beyaz=(4.2, 2.5, .5), c_sari=(2.2, .46, .03), c_turuncu=(1.35, .105, .014), c_kizil=(.70, .022, .012), c_kor=(.22, .012, .012))
    def kus(al, t):
        f = TP * t / S; cr = np.sin(f)
        for y, z, r in [(.9, .10, .50), (.4, .02, .62), (-.2, 0, .66), (-.8, .02, .52), (-1.3, .08, .36)]: al.damga(np.array([0, y, z]), r, .95, .5, (0, -3, 0))
        B = np.array([0, 1.75, .42])                                                                                  # baş
        for p, r in [((0, -.45, -.15), .42), ((0, 0, 0), .42), ((0, .28, -.02), .32)]: al.damga(B + p, r, .95, .5, (0, 0, 0), 0, 1)
        ayna_top(al, tuple(B + [.24, .22, .14]), .10, 1.95); cizgi(al, [B + [.14, .48, .22], B + [.30, .22, .30], B + [.44, -.2, .46]], .10, .02, [.9, 1.1, .7], ayna=True)
        cizgi(al, [B + [0, .35, .10], B + [0, .85, .12], B + [0, 1.22, -.04], B + [0, 1.32, -.34]], .25, .03, [1.0, 1.1, 1.5])                       # üst gaga, ucu kanca
        ac = .26 + .10 * np.sin(f); cizgi(al, [B + [0, .25, -.22], B + [0, .60, -.26 - ac], B + [0, .95, -.30 - ac]], .17, .03, [1.0, 1.4]); al.damga(B + [0, .34, -.14], .17, 1.9, .5, (0, 0, 0))
        for i in range(4): cizgi(al, [B + [.15 - .022 * i, .55 + .17 * i, -.02 - .01 * i], B + [.14 - .022 * i, .58 + .17 * i, -.20 - .01 * i]], .042, .012, 1.6, ayna=True)
        for i in range(5): q = np.linspace(0, 1, 12); yol_damga(al, yig([(i - 2) * .16 * (1 + q), B[1] - .25 - 1.15 * q, B[2] + .34 + (.75 - .1 * abs(i - 2)) * q ** 1.2 + .07 * np.sin(q * 4 - f + i)], 1), .13 * (1 - q) ** .7 + .012, 1.1 - .6 * q, (0, -4, 0), sert=.3)        # ibik
        for s in (1, -1):                                                                                             # kanat: ön kol + on uzun telek
            kol = egri([(.35 * s, .55, .20), (1.35 * s, .95, .55 + .50 * cr), (2.45 * s, .75, .65 + 1.0 * cr), (3.5 * s, .05, .45 + 1.45 * cr)], 30); yol_damga(al, kol, np.linspace(.34, .13, 30), 1.05, (2 * s, -2, 0), 0, 2)
            for i in range(11):
                u = (i + .6) / 11; b = kol[int(u * 29)]; L = 1.5 + 1.55 * np.sin(u * 2.5) ** 1.2; q = np.linspace(0, 1, 20); dy = np.array([s * (.10 + .75 * u ** 1.6), -1, -.10 - .10 * cr]); dy /= np.linalg.norm(dy); p = b + dy * (L * q)[:, None]; p[:, 2] += -.35 * cr * q ** 2 * (.4 + u) + .05 * np.sin(q * 5 - f + i); yol_damga(al, p, .20 * np.sin(np.pi * np.clip(.22 + .78 * q, 0, 1)) ** .8 + .014, 1.1 - .65 * q, (0, -5, 0), 0, 2, sert=.25)
        for i in range(5): q = np.linspace(0, 1, 30); x = (i - 2) * .42; yol_damga(al, yig([x * q * 1.5 + .12 * np.sin(q * 6 - f + i), -1.35 - (3.2 - .35 * abs(i - 2)) * q, .08 + .22 * np.sin(q * 5 - f + i * .7) * q], 1), .17 * np.sin(np.pi * np.clip(.3 + .7 * q, 0, 1)) ** .7 + .014, 1.05 - .6 * q, (0, -5, 0), 0, 2, sert=.15)
    T.parca('kus', 14, S, ((-5.2, -5.4, -1.9), (5.2, 3.5, 3.0)), .085, .026, kus, dongu=True, sogu=.35, adapt=.5, pay=.4, dil=diller(.22, 2.4, .8, (0, -1.1, .15), -2 / S, per=2, maske=lambda P, t: ss(1.2, .2, P[:, 1])), boya=dict(akis=0, eksen=(0, 0, -1), sik=(2.8, .55, -6, 0), yat=(0, .2, 1.0, 0), dil_boy=.17, katman=7, isi=-.04, boya=(1.15, .55, .45, .32), **KZ))
    S1 = .4
    def jet(al, t):
        f = TP * t / S1; w = np.linspace(0, 1, 40)
        for k in range(3): a = k * TP / 3 + 2.4 * w; r = .34 * (1 - w) ** .8 * ss(0, .25, w) + .03; yol_damga(al, yig([np.cos(a) * r, 2.6 * w, np.sin(a) * r], 1), .05 + .15 * w + .02 * np.sin(w * 20 - 2 * f), 1.3 - .25 * w, (0, 8, 0), 0, 1)
    T.parca('jet', 8, S1, ((-.8, -.2, -.8), (.8, 3.1, .8)), .05, .015, jet, dongu=True, sogu=.8, adapt=.4, pay=.2, dil=diller(.10, 4, 1, (0, 1, 0), 2 / S1, per=2), boya=dict(akis=0, eksen=(0, 0, -1), sik=(5, 1, 7, 0), yat=(0, .1, -.5, 0), dil_boy=.08, katman=5, **KZ))
    S2 = 1.6
    def pat(al, t):
        on = 1 - np.exp(-t * 5.5); so = ss(.75, S2, t)
        for s in (1, -1):                                                                                             # iki dev kanat: yelpaze gibi yedişer telek
            for i in range(6): fi = .20 + .27 * i; L = (9.0 - .75 * i) * on; q = np.linspace(0, 1, 34); ph = fi * (.55 + .6 * q); yol_damga(al, yig([s * np.sin(ph) * L * q, -.9 * np.sin(q * 2.2) * (1 - i / 9.) + .35 * np.cos(i * 2), .2 + np.cos(ph) * L * q], 1), (.08 + .40 * np.sin(np.pi * np.clip(.02 + .95 * q, 0, 1)) ** 1.2) * (1 - .75 * so) * on ** .4, 1.3 - .65 * q - .6 * so, yig([s * np.sin(ph) * 8 * (1 - on), 0, np.cos(ph) * 8 * (1 - on) + 1], 1), 0, 1)
        for i in range(14): a = i * TP / 14; q = np.linspace(0, 1, 16); r = 1.0 + (5.2 + .6 * np.sin(i * 2.7)) * on * q; yol_damga(al, yig([np.cos(a + .2 * q) * r, np.sin(a + .2 * q) * r, .2 + 1.5 * on * np.sin(q * 2.5) * (.7 + .3 * np.cos(i * 1.7))], 1), .42 * (1 - q) ** .6 * (1 - .75 * so) + .02, 1.2 - .5 * q - .6 * so, (np.cos(a) * 6, np.sin(a) * 6, 1), 0, 1)
        al.damga(np.array([0, 0, 1.2]), 1.0 * on * (1 - .8 * so) + .02, 1.5 - .6 * so, .5, (0, 0, 3))
    T.parca('patla', 22, S2, ((-9, -7.6, -.15), (9, 7.6, 10.4)), .17, .04, pat, us=1.4, sogu=.22, zemin=0, adapt=.5, pay=.9, dil=diller_isin(.3, 7, .32, (0, 0, 0), lambda t: 3.5 * t, yuk=.4, yir=lambda t: .9 * ss(.9, S2, t)), boya=dict(akis=1, eksen=(0, 0, 0), sik=(9, .5, 4, 0), yat=(0, .5, 0, 0), dil_boy=.36, katman=8, boya=(1.3, .55, .42, .32), **KZ))
    T.kor(.07, .28)
    T.iz(lambda x, y, r, a, g: np.clip(ss(.3, .7, .5 + .5 * np.cos(a * 20)) * ss(.2, .4, r) * ss(1, .75, r) + ss(.4, .2, r), 0, 1), lambda x, y, r, a, g: ss(.9, .99, np.cos(a * 20)) * ss(.25, .4, r) * ss(.9, .5, r), n=640)
    T.bitir()


def j_katon_hikakure():
    """Hikakure: kullanıcının çevresinde titreyen sıcak hava (serap) kubbesi ve dipten iki yana yükselen sarı hilal; hava durulunca kullanıcı yoktur."""
    T = Teknik('katon_hikakure')
    def serap(al, on, so, t):
        for i in range(26): z = .15 + 2.15 * i / 25.; r = .95 * np.sqrt(np.clip(1 - ((z - .9) / 1.75) ** 2, 0, 1)) * on; al.damga(np.array([.06 * np.sin(z * 4 + t * 6), .06 * np.cos(z * 3 + t * 5), z * (.25 + .75 * on)]), max(.06, r) * (1 - .55 * so), .22 + .20 * (1 - z / 2.3) - .15 * so, .5, (0, 0, 2))
        for s in (0, np.pi): w = np.linspace(-1, 1, 60); a = s + w * 1.35 + 1.6 * t; R = 1.12 + .42 * np.abs(w) ** 1.4; yol_damga(al, yig([np.cos(a) * R * (.4 + .6 * on), np.sin(a) * R * (.4 + .6 * on), .14 + 2.5 * np.abs(w) ** 2.2 * on], 1), .26 * (1 - np.abs(w) ** 1.6) * (1 - .85 * so) + .010, 1.35 - .35 * np.abs(w) - .9 * so, yig([-np.sin(a) * 3, np.cos(a) * 3, 1], 1), 0, 2)
    by = dict(akis=0, eksen=(0, 1, 0), sik=(1.5, .8, 2.6, 0), yat=(0, .4, 0, 0), dil_boy=.05)
    T.parca('kapan', 14, .8, ((-2.3, -2.3, -.06), (2.3, 2.3, 3.4)), .07, .03, lambda al, t: serap(al, ss(0, .28, t), ss(.5, .8, t), t), us=1.2, sogu=.2, zemin=0, adapt=.5, pay=.25, boya=dict(by, yirt_bas=.6))
    T.parca('acil', 11, .65, ((-2.6, -2.6, -.06), (2.6, 2.6, 3.4)), .07, .03, lambda al, t: serap(al, .75 + .5 * (1 - np.exp(-t * 8)), ss(.15, .65, t), -t), us=1.35, sogu=.2, zemin=0, adapt=.5, pay=.25, boya=dict(by, yirt_bas=.5))
    T.kor(.035, .20)
    T.iz(lambda x, y, r, a, g: ss(.16, .05, abs(r - .62 - .12 * np.sin(a - 1))) * (.5 + .5 * np.abs(np.sin(a))) + .5 * ss(.5, .2, r), lambda x, y, r, a, g: ss(.04, .008, abs(r - .62 - .12 * np.sin(a - 1))) * np.abs(np.sin(a)), n=384)
    T.bitir()


if __name__ == '__main__': calistir(globals())
