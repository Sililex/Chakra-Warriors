"""Grup 8 - küçükler (ileri +Y, yukarı +Z; metre)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alev_akisi import *
TP = 2 * np.pi


def kure(n): i = np.arange(n) + .5; z = 1 - 2 * i / n; a = i * GA; return np.stack([np.cos(a) * np.sqrt(1 - z * z), np.sin(a) * np.sqrt(1 - z * z), z], 1)


def j_katon_enshodan():
    """Enshōdan (refs/auto): akkor hücrelere bölünmüş top, hücre araları turuncu; arkasında ağza uzanan ince boyun."""
    T = Teknik('katon_enshodan'); S = .6; D = kure(9)
    def top(al, t):
        f = TP * t / S
        for i, d in enumerate(D): b = 1 + .12 * np.sin(f + i * 2.4); al.damga(d * .26 * b, .185 * b, 1.1, .5, (0, -1, 0), 0, 0)
        al.damga(np.zeros(3), .20, .9, .5, (0, 0, 0))
        w = np.linspace(0, 1, 26); yol_damga(al, np.stack([.07 * np.sin(w * 7 - f) * w, -.34 - 1.35 * w, .07 * np.cos(w * 6 - f) * w], 1), .13 * (1 - w) ** 1.1 + .010, .35 - .3 * w, (0, -3, 0))
        for k in range(4): a = k * TP / 4 + f / 4; q = np.linspace(0, 1, 12); r = .40 + .05 * q; yol_damga(al, np.stack([np.cos(a + q) * r, .1 - .55 * q, np.sin(a + q) * r], 1), .045 * np.sin(np.pi * (.1 + .9 * q)) + .008, .25, (0, -3, 0))
    T.parca('top', 10, S, ((-.62, -1.85, -.62), (.62, .62, .62)), .036, .012, top, dongu=True, sogu=.2, adapt=.4, pay=.25, boya=dict(akis=0, eksen=(0, 0, -1), sik=(2.6, .9, -4, .4), yat=(0, 0, .8, 0), dil_boy=.08, katman=1))
    S2 = .6; D2 = kure(12)
    def pat(al, t):
        on = 1 - np.exp(-t * 9); so = ss(.2, S2, t)
        for i, d in enumerate(D2 * [1, 1, .9]):
            R = (.3 + (1.1 + .5 * ((i * .618) % 1)) * on); q = np.linspace(0, 1, 10); al.damga(d * R, (.30 - .10 * on) * (1 - .9 * so) + .014, 1.1 - .9 * so, .5, d * 3)
            yol_damga(al, d * R * (1 - .55 * q[:, None]), .13 * (1 - q) * (1 - so) + .010, .5 - .4 * so, d * 3)
        al.damga(np.zeros(3), .45 * (1 - so) * on + .02, 1.0 - so, .5, (0, 0, 1))
    T.parca('patla', 11, S2, ((-2.2,) * 3, (2.2,) * 3), .07, .022, pat, us=1.3, sogu=.3, adapt=.5, pay=.4, boya=dict(akis=0, eksen=(0, 1, 0), sik=(2.2, .8, 3, .4), yat=(0, .5, 0, 0), dil_boy=.12, katman=1))
    T.kor(.12, .05, uc=.5)
    T.iz(lambda x, y, r, a, g: ss(.8, .5, r + .3 * (g(5, 3) - .5)), lambda x, y, r, a, g: ss(.05, .01, abs(g(6, 9) - .5)) * ss(.7, .3, r), n=256)
    T.bitir()


def j_katon_enarare():
    """En'arare (refs/auto): ok biçimli alev dolusu: sivri baş, iki çengel kanat, çatal kuyruk."""
    T = Teknik('katon_enarare'); S = .4
    def ok(al, t):
        f = TP * t / S; s = np.sin(f)
        yol_damga(al, egri([(0, .62, 0), (.01, .30, 0), (.03 * s, -.1, .02), (-.05 * s, -.55, 0)], 26), np.interp(np.linspace(0, 1, 26), [0, .2, .4, .8, 1], [.014, .085, .075, .055, .03]), np.linspace(1.2, .5, 26), (0, -4, 0))
        for k in (-1, 1):
            yol_damga(al, egri([(0, .44, 0), (k * .16, .22, 0), (k * .30, .02, .02 * s), (k * .30, -.16 - .05 * s, 0)], 18), np.linspace(.075, .013, 18), np.linspace(1., .35, 18), (k, -3, 0))
            yol_damga(al, egri([(-.05 * s, -.5, 0), (k * .09, -.78, 0), (k * (.07 + .06 * s), -1.1, .03)], 16), np.linspace(.055, .012, 16), np.linspace(.6, .1, 16), (k, -3, 0))
        yol_damga(al, egri([(0, -.2, 0), (.10, -.36, .10 * s), (.16, -.6, .08)], 10), np.linspace(.04, .012, 10), .3, (0, -3, 0))
    T.parca('ok', 8, S, ((-.5, -1.3, -.3), (.5, .8, .3)), .030, .010, ok, dongu=True, sogu=.2, adapt=.45, pay=.2, boya=dict(akis=0, eksen=(0, 0, -1), sik=(3., .8, -5, .4), yat=(0, 0, .8, 0), dil_boy=.06, katman=1))
    S2 = .5
    def sac(al, t):
        on = 1 - np.exp(-t * 12); so = ss(.15, S2, t)
        for i in range(6): q = np.linspace(0, 1, 10); a = i * GA; r = .1 + .75 * on * q; yol_damga(al, yig([np.cos(a) * r, np.sin(a) * r, .05 + (.75 if i % 2 else .4) * on * np.sin(q * 2.2)], 1), .10 * (1 - q) ** .7 * (1 - .7 * so) + .012, 1.1 - .8 * q - .5 * so, (np.cos(a) * 3, np.sin(a) * 3, 2))
    T.parca('sacil', 8, S2, ((-1.2, -1.2, -.05), (1.2, 1.2, 1.2)), .045, .014, sac, us=1.3, sogu=.3, zemin=0, adapt=.5, pay=.25, boya=dict(akis=0, eksen=(0, 1, 0), sik=(2.6, .8, 4, .4), yat=(0, .6, 0, 0), dil_boy=.07, katman=1))
    T.kor(.04, .12)
    T.iz(lambda x, y, r, a, g: ss(.42, .10, r * (1 + .5 * np.sin(a * 5 + 1))), lambda x, y, r, a, g: ss(.16, .04, r), n=256)
    T.bitir()


def j_katon_kibaku_enjin():
    """Kibaku Enjin (refs/auto): yere halka halka dizilen patlayıcı kâğıtlar; sırayla patlar, ortada isli kara dumanı yaran kor sütun."""
    T = Teknik('katon_kibaku_enjin'); V, F, C = [], [], []
    def kutu(x0, x1, y0, y1, z0, z1, c):
        n = len(V); V.extend([(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]); F.extend([tuple(n + i for i in q) for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]); C.extend([c] * 8)
    P = (.82, .76, .58); K = (.45, .02, .015); kutu(-.085, .085, -.21, .21, 0, .006, P); kutu(-.012, .012, -.13, .13, .0065, .009, K); kutu(-.07, .07, .165, .18, .0065, .009, K); kutu(-.07, .07, -.18, -.165, .0065, .009, K)
    for y in (-.09, -.02, .05, .11): kutu(-.05, .05, y - .008, y + .008, .0065, .0095, K)
    T.kati('etiket', [(V, F, C)], aci=10); S1 = .5
    def pop(al, t):
        on = 1 - np.exp(-t * 14); so = ss(.15, S1, t)
        for i, d in enumerate(kure(11) * [1, 1, .8] + [0, 0, .75]): al.damga(d * (.15 + .75 * on) + [0, 0, .1 + .8 * t], (.34 * on + .05) * (1 - .6 * so), 1.1 - 1.3 * so - .2 * (i % 3), .5, d * 3 + [0, 0, 1])
    T.parca('pat', 9, S1, ((-1.8, -1.8, -.05), (1.8, 1.8, 3.2)), .085, .03, pop, us=1.3, sogu=.5, zemin=0, adapt=.5, pay=.4, boya=dict(akis=0, eksen=(0, 1, 0), sik=(1.6, .9, 2.4, .3), yat=(0, .4, 0, 0), dil_boy=.12, katman=1))
    S2 = 1.7; R = np.random.RandomState(4); B = [(R.uniform(0, TP), R.uniform(0, 1), R.uniform(0, 1)) for _ in range(46)]
    def sut(al, t):
        on = 1 - np.exp(-t * 5); so = ss(.75, S2, t)
        for i, (a, u, w) in enumerate(B):                                                                              # isli yumrular: dipte geniş etek, tepede mantar
            z = (.3 + 8.2 * u) * on; r = (2.9 * np.exp(-u * 7) + .75 + 2.1 * ss(.55, .95, u)) * on * (.6 + .4 * w); a = a + .5 * t; al.damga(np.array([np.cos(a) * r, np.sin(a) * r, z + .6 * t]), (.75 + .45 * w + .3 * ss(.6, 1, u)) * on * (1 - .55 * so) + .05, 1.0 - .35 * u - .9 * so - .5 * t * .4, .5, (np.cos(a) * 2, np.sin(a) * 2, 5 * (1 - on) + 1.5))
        for i in range(12): q = np.linspace(0, 1, 14); a = i * TP / 12 + .2; r = .8 + 5.2 * on * q; yol_damga(al, yig([np.cos(a) * r, np.sin(a) * r, .25 + .5 * q + 1.0 * np.sin(q * 3) * on], 1), (.42 * np.sin(np.pi * (.2 + .8 * q)) + .02) * (1 - .8 * so), .9 - .5 * q - .8 * so, (np.cos(a) * 5, np.sin(a) * 5, 1), 0, 1)
    T.parca('sutun', 20, S2, ((-6.8, -6.8, -.1), (6.8, 6.8, 11.5)), .22, .07, sut, us=1.35, sogu=.5, zemin=0, adapt=.5, pay=.9, boya=dict(akis=0, eksen=(0, 1, 0), sik=(.75, .8, 2.2, .25), yat=(0, .5, 0, 0), dil_boy=.28, katman=2))
    T.kor(.16, .05, uc=.35)
    T.iz(lambda x, y, r, a, g: np.clip(ss(.95, .6, r + .25 * (g(6, 3) - .5)) * (.55 + .6 * g(8, 4)) + .6 * ss(.06, .02, abs(r - .62)), 0, 1), lambda x, y, r, a, g: ss(.05, .01, abs(g(7, 9) - .5)) * ss(.6, .2, r), n=512)
    T.bitir()


def j_katon_tenka():
    """Tenka (kaynak görsel yok, kendi yorumumuz): mermisiz tutuşma; ayak dibinden gövdeye sarılıp yükselen saydam, mavi köklü mum alevi."""
    T = Teknik('katon_tenka'); S = 1.15
    def alev(al, t):
        on = ss(0, .28, t); so = ss(.7, S, t); H = 2.5 * on * (1 - .35 * so)
        for k in range(2): w = np.linspace(0, 1, 46); a = k * np.pi + w * 7.5 + t * 5; r = (.62 * (1 - w) ** .5 + .05) * (1 - .4 * so); yol_damga(al, yig([np.cos(a) * r, np.sin(a) * r, .04 + H * .72 * w], 1), (.075 * np.sin(np.pi * (.1 + .9 * w)) + .012) * (1 - .6 * so), 1.0 - .5 * w, (0, 0, 2), 0, .7)
        w = np.linspace(0, 1, 24); yol_damga(al, yig([.07 * np.sin(w * 5 - t * 9) * w, .07 * np.cos(w * 4 - t * 8) * w, .08 + H * w], 1), (.40 * np.sin(np.pi * np.clip(.12 + .88 * w ** .75, 0, 1)) ** .9 * (1 - .75 * so)) * on + .012, 1.1 - .6 * w - .4 * so, (0, 0, 3), 0, 1)
    T.parca('alev', 18, S, ((-1.1, -1.1, -.05), (1.1, 1.1, 3.1)), .050, .016, alev, sogu=.3, zemin=0, adapt=.5, pay=.3, boya=dict(akis=0, eksen=(0, 1, 0), sik=(1.8, .6, 3.4, .2), yat=(0, .9, 0, 0), dil_boy=.08, katman=1, yirt_bas=.7))
    def nokta(al, t):
        q = t / .25; g = np.sin(np.pi * np.clip(q, .04, .96))
        for d in np.array([(1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0)], float): w = np.linspace(0, 1, 12); yol_damga(al, d * (.42 * g * w)[:, None], .055 * g * (1 - w) + .0125, 1.3, d)
    T.parca('nokta', 6, .25, ((-.6,) * 3, (.6,) * 3), .026, .008, nokta, sogu=0, adapt=.4, pay=.15, boya=dict(akis=0, eksen=(0, 1, 0), sik=(3, 1, 3, 0), yat=(0, 0, 0, 0), dil_boy=.02, katman=1, yirt_bas=.95))
    T.kor(.03, .14)
    T.iz(lambda x, y, r, a, g: ss(.10, .03, abs(r - .55 - .06 * np.sin(a * 3))) + .5 * ss(.5, .1, r), lambda x, y, r, a, g: ss(.05, .01, abs(r - .55 - .06 * np.sin(a * 3))), n=256)
    T.bitir()


if __name__ == '__main__': calistir(globals())
