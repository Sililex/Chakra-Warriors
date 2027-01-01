"""Grup 9 - adı Katon olmayan ateşler, 1 (ileri +Y, yukarı +Z; metre). Karışık doğalılarda öteki doğa kendi parçası ve kendi maddesiyle."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alev_akisi import *
TP = 2 * np.pi; LS = np.linspace
B = lambda **o: dict(dict(akis=0, eksen=(0, 0, -1), sik=(1, .6, -2, .3), yat=(0, 0, .5, 0), dil_boy=.15, katman=1), **o)


def yumru(r, orta, boy, renk, n=16, m=10):
    """katı parça: renkli yumru (üçgen ağı)"""
    V = []; F = []
    for i in range(m + 1):
        t = np.pi * i / m
        for k in range(n): a = TP * k / n; V.append((orta[0] + boy[0] * r * np.sin(t) * np.cos(a), orta[1] + boy[1] * r * np.sin(t) * np.sin(a), orta[2] + boy[2] * r * np.cos(t)))
    for i in range(m):
        for k in range(n): a, b = i * n + k, i * n + (k + 1) % n; F.append((a, a + n, b + n, b))
    return V, F, [renk] * len(V)


def topla(L):
    V, F, C = [], [], []
    for v, f, c in L: n = len(V); V += list(v); F += [tuple(i + n for i in q) for q in f]; C += list(c)
    return V, F, C


def j_bashosen_hi_no_maki():
    """Bashōsen (katon.mp4 153-162): turuncu alev nehri, içinde sarı girdap çizgileri. 22 m'lik yay biçimi kıvrılan tek burgaç dalga."""
    T = Teknik('bashosen_hi_no_maki'); S = 1.2
    def sel(al, t):
        f = t / S; x = LS(-11, 11, 64); ar = 1 - (x / 11) ** 2 * .72; y0 = 1.6 - 6.0 * (x / 11) ** 2
        for j in range(9):
            p = x * .42 + (j + f) * TP / 9; r = 1.75 * ar * (1 + .12 * np.sin(x * .9 + j * 2)); yol_damga(al, np.stack([x, y0 + r * 1.15 * np.cos(p), .35 + 1.9 * ar + r * np.sin(p)], 1), (.50 + .22 * np.sin(x * 1.3 + j * 1.9)) * ar ** 1.1 + .03, .72 + .35 * np.sin(p), np.stack([np.ones(64) * 2, -np.sin(p) * 5, np.cos(p) * 5], 1), 0, 1)
        for j in range(15):                                                                                           # geriye savrulan yele
            q = LS(0, 1, 14); u = (j + .5) / 15 * 2 - 1; X = u * 10.2; A = 1 - u * u * .7; fz = TP * ((f + j * .618) % 1); yol_damga(al, np.stack([X + .4 * np.sin(q * 5 + fz) * q + u * 1.2 * q, 1.2 - 6 * u * u - (1 + 5.2 * q) * (.8 + .25 * np.sin(fz)), (1.2 + 2.6 * A) * (1 - .25 * q) + .5 * np.sin(q * 6 - fz) * q], 1), (.62 * A * (1 - q) ** .8 + .03), .8 - .75 * q, (0, -6, 0), 0, 1)
        for j in range(20): u = (j + .5) / 20 * 2 - 1; al.damga(np.array([u * 10.6, 1.6 - 6 * u * u + .3 * np.sin(TP * f + j), .15]), .55 * (1 - u * u * .6), .9, .5, (0, 4, 0))
    T.parca('sel', 14, S, ((-12, -12, -.1), (12, 4.2, 6.6)), .235, .085, sel, dongu=True, sogu=.15, zemin=0, adapt=.5, pay=.9, boya=B(sik=(.55, .28, -2.2, .25), dil_boy=.35, katman=2))
    S1 = .42
    def yel(al, t):                                                                                                   # yelpazenin süpürdüğü yay
        u = min(1, t / .2); so = ss(.16, S1, t)
        for k in range(4): q = LS(0, 1, 34) * u; a = -1.5 + 3.0 * q; R = 1.5 + k * .42 + 1.8 * t; w = np.sin(np.pi * np.clip(LS(0.02, 1, 34), 0, 1)); yol_damga(al, np.stack([np.sin(a) * R, np.cos(a) * R, 1.25 + .35 * np.sin(a * 2 + k) - .2 * k + .5 * q], 1), (.20 - .03 * k) * w ** .7 * (1 - so) + .02, 1.1 - .2 * k - .5 * so, np.stack([np.cos(a), -np.sin(a), 0 * a], 1) * 6, 0, 1)
    T.parca('yel', 8, S1, ((-4.2, -1, -.2), (4.2, 4.6, 3.2)), .08, .028, yel, sogu=.3, adapt=.5, pay=.35, boya=B(sik=(1.6, .5, -5, .3), dil_boy=.12))
    T.kor(.05, .30, uc=.7)
    T.iz(lambda x, y, r, a, g: ss(.75, .35, abs(y) + .25 * (g(5, 3) - .5)) * ss(1., .7, abs(x)), lambda x, y, r, a, g: ss(.05, .01, abs(g(4, 9, .5, 3) - .5)), n=384)
    T.bitir()


def j_goton_dairendan_no_jutsu():
    """Goton Dairendan (refs/auto): beş doğa beş ayrı maddeyle yan yana akar, hedefte iç içe patlar. Akışlar 10 m; oyunda mesafeye uzar."""
    T = Teknik('goton_dairendan_no_jutsu'); q = LS(0, 1, 46); S = .6
    def ates(al, t):
        f = t / S
        for j in range(7): a = j * TP / 7; w = 1.35 * q ** .55; yol_damga(al, np.stack([np.cos(a) * w * .95 + .16 * np.sin(q * 11 - TP * f + j), 10 * q, np.sin(a) * w * .62 + .5 * np.cos(a) * w + .14 * np.cos(q * 9 - TP * f + j * 2)], 1), .12 + .46 * q ** .7, 1.1 - .45 * q + .2 * np.sin(j * 2.1), (0, 12, 0), 0, 1)
        for j in range(16): u = ((j * .618 + f) % 1); a = j * GA; g = LS(0, 1, 8); R = 1.5 * u ** .55 + .15; p = np.stack([np.cos(a) * (R + .75 * g), 10 * u - .9 * g, np.sin(a) * (R + .75 * g) * .75 + .45 * np.cos(a) * R], 1); yol_damga(al, p, .30 * (1 - g) * np.sin(np.pi * u) ** .6 + .02, .7 - .6 * g, (0, 9, 0))
    T.parca('ates', 10, S, ((-3.0, -.5, -2.6), (3.0, 11.2, 2.6)), .13, .045, ates, dongu=True, sogu=.3, adapt=.5, pay=.5, boya=B(sik=(1.0, .4, -5, .4), dil_boy=.25))
    def su(al, t):
        f = t / S
        for j in range(3): p = q * 8 + j * TP / 3 - TP * f; R = .30 * np.sin(np.pi * np.clip(q * .9 + .08, 0, 1)); yol_damga(al, np.stack([np.cos(p) * R, 10 * q, np.sin(p) * R], 1), .10 + .17 * q ** .5, .5 + .4 * np.sin(p), np.stack([-np.sin(p), 10 + 0 * p, np.cos(p)], 1), 0, 1)
        for j in range(22): u = (j * .618 + f) % 1; a = j * GA; R = .5 + .25 * np.sin(j * 1.7); al.damga(np.array([np.cos(a) * R, 10 * u, np.sin(a) * R]), .05 + .05 * ((j * .37) % 1), .9, .5, (0, 10, 0))
    T.parca('su', 8, S, ((-1.1, -.4, -1.1), (1.1, 10.6, 1.1)), .060, .022, su, dongu=True, sogu=.05, adapt=.5, pay=.15, boya=B(sik=(1.6, .5, -6, .2), dil_boy=.03, katman=0))
    def ruz(al, t):
        f = t / S
        for j in range(5): p = q * 13 + j * TP / 5 - TP * f; R = .12 + .62 * q; yol_damga(al, np.stack([np.cos(p) * R, 10 * q, np.sin(p) * R], 1), .060 * np.sin(np.pi * (.08 + .9 * q)) * (.65 + .35 * np.sin(q * 9 + j)) + .014, .9, (0, 14, 0), 0, 1)
    T.parca('ruzgar', 8, S, ((-1., -.3, -1.), (1., 10.4, 1.)), .042, .014, ruz, dongu=True, sogu=.1, adapt=.5, pay=.1, boya=B(sik=(2, .4, -6, .1), dil_boy=.03, katman=0))
    def zik(rs, a, b, n, g): p = np.linspace(a, b, n); p[1:-1] += rs.normal(size=(n - 2, 3)) * g * [1, .4, 1]; return np.concatenate([np.linspace(p[i], p[i + 1], 12, endpoint=False) for i in range(n - 1)])
    def sim(al, t):
        rs = np.random.RandomState(int(t * 100) + 3)
        P = zik(rs, np.zeros(3), np.array([0, 10., 0]), 13, .34); yol_damga(al, P, .062, 1.2, (0, 1, 0))
        for _ in range(7): i = rs.randint(10, len(P) - 20); e = P[i] + rs.normal(size=3) * [.9, .5, .9] + [0, 1., 0]; y = zik(rs, P[i], e, 5, .14); yol_damga(al, y, LS(.045, .018, len(y)), .8, (0, 1, 0))
    T.parca('simsek', 6, .3, ((-2.2, -.3, -2.2), (2.2, 10.4, 2.2)), .045, .012, sim, dongu=True, sogu=0, adapt=.5, pay=.1, boya=B(sik=(2, 2, 0, 0), dil_boy=.0, katman=0))
    def kum(al, t):
        f = t / S
        for j in range(26): u = (j * .618 + f) % 1; a = j * GA; R = (.15 + .5 * ((j * .37) % 1)) * (.4 + u); al.damga(np.array([np.cos(a) * R, 10 * u, np.sin(a) * R * .7]), (.20 + .22 * u) * np.sin(np.pi * (.1 + .85 * u)), .9 - .6 * ((j * .53) % 1), .5, (0, 11, 0))
        yol_damga(al, np.stack([.1 * np.sin(q * 7 - TP * f), 10 * q, 0 * q], 1), .10 + .25 * q, .5, (0, 11, 0), 0, 1)
    T.parca('kum', 8, S, ((-1.5, -.4, -1.3), (1.5, 10.8, 1.3)), .085, .035, kum, dongu=True, sogu=.2, adapt=.5, pay=.3, boya=B(sik=(1.4, .5, -5, .4), dil_boy=.12))
    L = []; rs = np.random.RandomState(8)
    for i in range(4):                                                                                                # köşeli taşlar
        v, f, c = yumru(.34, (0, 0, 0), (1, .8, .72), (.36, .26, .17), 7, 5); v = np.array(v); nn = rs.normal(size=(4, 3)); nn /= np.linalg.norm(nn, axis=1)[:, None]
        for n in nn: d = v @ n; v = v - np.outer(np.maximum(0, d - .20), n)
        L.append((v, f, [tuple(np.array((.40, .29, .19)) * rs.uniform(.7, 1.15)) for _ in v]))
    T.kati('tas', L, aci=15); S2 = 1.1; D = []
    for i in range(22): z = 1 - (i + .5) / 22; a = i * GA; D.append((np.cos(a) * np.sqrt(1 - z * z), np.sin(a) * np.sqrt(1 - z * z), z))
    def pat(al, t):
        on = 1 - np.exp(-t * 7); so = ss(.4, S2, t)
        for i, d in enumerate(np.array(D)): g = LS(.15, 1, 12); L_ = (4.6 + 1.6 * np.sin(i * 2.3)) * on; yol_damga(al, d * (L_ * g)[:, None] + np.stack([0 * g, 0 * g, .5 * g * g * on], 1), (1.15 * np.sin(np.pi * (.12 + .88 * g)) ** 1.25 * on + .04) * (1 - .85 * so), 1.15 - .7 * g - .7 * so, d * 8, 0, 1)
        al.damga(np.array([0, 0, .6]), 2.2 * on * (1 - so) + .05, 1.2 - so, .5, (0, 0, 3))
    T.parca('patla', 14, S2, ((-7.6, -7.6, -.1), (7.6, 7.6, 7.6)), .19, .065, pat, us=1.35, sogu=.35, zemin=0, adapt=.5, pay=.7, boya=B(eksen=(0, 1, 0), sik=(.7, .6, 4, .4), yat=(0, .5, 0, 0), dil_boy=.3))
    S3 = 1.0
    def tac(al, t):                                                                                                   # su tacı: dışa açılan, uçları damlayan perde
        for k in range(26):
            a = k * TP / 26; h_ = 1 + .25 * np.sin(k * 2.7); g = LS(0, 1, 16) * min(1, t / .25); v = (3.2 + 2.6 * g) * h_; R = .9 + v * t * .9 + .7 * g; z = np.maximum(.05, 7.4 * h_ * g * t * 1.25 - 8.5 * t * t * g ** .5); yol_damga(al, np.stack([np.cos(a) * R, np.sin(a) * R, z], 1), (.30 * (1 - .75 * g) + .05) * (1 - ss(.55, S3, t) * .9), .4 + .5 * g, (np.cos(a) * 4, np.sin(a) * 4, 4 - 9 * t), 0, 1)
            al.damga(np.array([np.cos(a + .1) * (R[-1] + .5 * t), np.sin(a + .1) * (R[-1] + .5 * t), max(.1, z[-1] + .5)]), .15 * (1 - .7 * t), .9, .5, (np.cos(a) * 4, np.sin(a) * 4, 2 - 9 * t))
    T.parca('tac', 13, S3, ((-7.5, -7.5, -.05), (7.5, 7.5, 4.6)), .12, .045, tac, sogu=.05, zemin=0, adapt=.5, pay=.25, boya=B(eksen=(0, 1, 0), sik=(1, .5, 3, .2), yat=(0, 0, 0, 0), dil_boy=.04, katman=0, yirt_bas=.8))
    def dal(al, t):                                                                                                   # patlamadan kopan şimşek dalları
        rs = np.random.RandomState(int(t * 90)); so = t / .45
        for i in range(8): d = np.array(D[(i * 2) % 15]) + [0, 0, .1]; y = zik(rs, d * .8, d * (4 + 3.4 * rs.rand()), 8, .5); yol_damga(al, y, LS(.10, .03, len(y)) * (1 - .6 * so), 1.2, d)
    T.parca('dal', 6, .45, ((-8.5, -8.5, -.2), (8.5, 8.5, 8.5)), .085, .022, dal, sogu=0, adapt=.5, pay=.15, boya=B(sik=(1, 1, 0, 0), dil_boy=0, katman=0, yirt_bas=.8))
    T.kor(.12, .10, uc=.4)
    T.iz(lambda x, y, r, a, g: ss(.95, .55, r + .3 * (g(6, 3) - .5)) * (.5 + .5 * g(9, 4)), lambda x, y, r, a, g: ss(.05, .01, abs(g(6, 9) - .5)) * ss(.6, .2, r), n=512)
    T.bitir()


def j_kimen_no_bakuen():
    """Kimen no Bakuen (refs/auto): iki ak kil maske; birinin ağzında ateş, ötekinde ak rüzgâr halkaları; kızıl kenarlı akkor kubbe."""
    T = Teknik('kimen_no_bakuen')
    def maske(ates):
        n = 52; V = []; C = []; F = []; ix = {}
        for j in range(n):
            for i in range(n):
                x, z = (i / (n - 1) - .5) * .68, (j / (n - 1) - .5) * .80; e = (x / .33) ** 2 + (z / .39) ** 2
                if e > 1: continue
                y = .15 * np.sqrt(1 - e) ** .8; ax = abs(x); c = np.array((.90, .88, .82)) * (1 - .22 * e)
                gz = ((ax - .145) / (.085 if ates else .07)) ** 2 + ((z - .10 - (ax - .145) * (.5 if ates else -.35)) / (.042 if ates else .055)) ** 2
                ag = (x / (.135 if ates else .085)) ** 2 + ((z + .20) / (.062 if ates else .085)) ** 2; bn = np.exp(-(x / .035) ** 2 - ((z + .02) / .09) ** 2); y += .045 * bn
                y += .03 * np.exp(-((gz - 1.5) / .5) ** 2) + .03 * np.exp(-((ag - 1.5) / .5) ** 2)
                if gz < 1 or ag < 1: y -= .075 * (1 - min(gz, ag)) ** .4; c = np.array((.035, .028, .028))
                elif ates and (abs(z - .235 - ax * .35) < .016 and .05 < ax < .24 or abs(ax - .235 + (z + .05) * .3) < .012 and -.2 < z < .02 or ax < .012 and z > .22): c = np.array((.45, .06, .04))
                elif not ates and (abs(ax - .145) < .014 and (z > .17 or -.16 < z < .03) or abs(z + .31) < .010 and ax < .09): c = np.array((.07, .16, .30))
                ix[i, j] = len(V); V.append((x, y, z)); C.append(tuple(c))
        for j in range(n - 1):
            for i in range(n - 1):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                if all(k in ix for k in q): F.append(tuple(ix[k] for k in q[::-1]))
        m = len(V); V += [(v[0] * .97, v[1] - .035, v[2] * .97) for v in V]; C += [(.55, .52, .47)] * m; F += [tuple(i + m for i in q[::-1]) for q in F[:]]
        return V, F, C
    T.kati('maske', [maske(True), maske(False)], aci=50); S = .5
    q = LS(0, 1, 30); V, F, C = [], [], []; rs = np.random.RandomState(3)                                             # kara iplikler: sırttan (0) maskeye (y=1) uzanır
    for j in range(11):
        e = rs.uniform(-.28, .28, 2); b = rs.normal(size=2) * .16; y = np.stack([e[0] * q + b[0] * np.sin(q * np.pi) + .04 * np.sin(q * 14 + j), q, e[1] * q + b[1] * np.sin(q * np.pi) + .04 * np.cos(q * 11 + j)], 1); n = len(V); r = .020 * (1 - .5 * q)
        for i in range(30):
            for k in range(4): V.append((y[i, 0] + r[i] * np.cos(k * TP / 4), y[i, 1], y[i, 2] + r[i] * np.sin(k * TP / 4)))
        F += [(n + i * 4 + k, n + i * 4 + (k + 1) % 4, n + i * 4 + 4 + (k + 1) % 4, n + i * 4 + 4 + k) for i in range(29) for k in range(4)]; C += [(.03, .026, .026)] * 120
    T.kati('iplik', [(V, F, C)], aci=80)
    D = np.array([(np.cos(i * GA) * np.sqrt(1 - z * z), np.sin(i * GA) * np.sqrt(1 - z * z), z) for i, z in enumerate(LS(.95, -.95, 12))])
    def top(al, t):
        f = TP * t / S
        for i, d in enumerate(D): al.damga(d * .30 * (1 + .1 * np.sin(f + i * 2)), .24, 1.15, .5, (0, -2, 0))
        for i, d in enumerate(D): g = LS(0, 1, 12); p = d * .42 + np.stack([d[0] * .12 * g + .08 * np.sin(g * 5 - f + i), -1.35 * g * (.6 + .4 * ((i * .618) % 1)) - .05, d[2] * .12 * g + .08 * np.cos(g * 5 - f + i)], 1); yol_damga(al, p, .16 * (1 - g) ** .8 + .012, 1. - .9 * g, (0, -6, 0), 0, 1)
    T.parca('top', 8, S, ((-.95, -2.0, -.95), (.95, .9, .95)), .048, .016, top, dongu=True, sogu=.25, adapt=.4, pay=.2, boya=B(sik=(2.2, .7, -6, .4), dil_boy=.08))
    def ruz(al, t):
        f = TP * t / S
        for k in range(4): a = LS(0, 4.9, 40) + f + k * 1.5; u = np.array([np.sin(k * 1.1), np.cos(k * 1.1) * .6, np.cos(k * .9)]); u /= np.linalg.norm(u); e1 = np.cross(u, [.3, .9, .2]); e1 /= np.linalg.norm(e1); e2 = np.cross(u, e1); R = .48 + .09 * k; w = np.sin(np.pi * LS(.02, 1, 40)); yol_damga(al, np.outer(np.cos(a) * R, e1) + np.outer(np.sin(a) * R, e2), .052 * w + .0125, .9, np.outer(-np.sin(a), e1) * 5, 0, 1)
        al.damga(np.zeros(3), .12, 1.2, .5, (0, 0, 0))
    T.parca('ruzgar', 8, S, ((-1.05,) * 3, (1.05,) * 3), .036, .012, ruz, dongu=True, sogu=.1, adapt=.4, pay=.1, boya=B(sik=(2, .5, -5, .1), dil_boy=.03, katman=0))
    S2 = 1.1
    def pat(al, t):
        on = 1 - np.exp(-t * 8); so = ss(.45, S2, t)
        for i in range(34): z = (i + .5) / 34; a = i * GA; d = np.array([np.cos(a) * np.sqrt(1 - z * z), np.sin(a) * np.sqrt(1 - z * z), z]); R = 4.6 * on; al.damga(d * R * [1, 1, .88], (1.15 * on + .04) * (1 - .55 * so), 1.25 - .9 * so, .5, d * 4)
        al.damga(np.array([0, 0, 1.4]), 3.6 * on * (1 - .5 * so) + .05, 1.3 - so, .5, (0, 0, 1))
        for i in range(20): a = i * TP / 20; g = LS(0, 1, 12); L_ = (2.0 + .9 * np.sin(i * 2.4)) * on; b = a + .55 * g; r = 4.9 * on + L_ * g; yol_damga(al, yig([np.cos(b) * r, np.sin(b) * r, .35 + .9 * g * on + 1.6 * ((i * .618) % 1)], 1), (.55 * (1 - g) ** .8 * on + .03) * (1 - .8 * so), .55 - .55 * g, (np.cos(a) * 9, np.sin(a) * 9, 1), 0, 1)
    T.parca('patla', 14, S2, ((-8.2, -8.2, -.1), (8.2, 8.2, 6.6)), .20, .07, pat, us=1.35, sogu=.45, zemin=0, adapt=.5, pay=.8, boya=B(eksen=(0, 1, 0), sik=(.7, .5, 4, .4), yat=(0, .4, 0, 0), dil_boy=.32))
    S3 = .7
    def halka(al, t):                                                                                                  # kubbeyi saran ak rüzgâr halkaları
        on = 1 - np.exp(-t * 5); so = ss(.35, S3, t)
        for k in range(4): a = LS(0, 5.2, 70) + k * 1.4 + t * 9; R = (5.2 + k * .75) * on + .3; w = np.sin(np.pi * LS(.02, 1, 70)); yol_damga(al, np.stack([np.cos(a) * R, np.sin(a) * R, .5 + k * .95 * on + .55 * np.sin(a + k)], 1), .16 * w * (1 - so) + .02, .9, np.stack([-np.sin(a), np.cos(a), 0 * a], 1) * 14, 0, 1)
    T.parca('halka', 9, S3, ((-8.6, -8.6, -.4), (8.6, 8.6, 4.6)), .10, .034, halka, sogu=.1, adapt=.5, pay=.25, boya=B(sik=(1, .3, -5, .1), dil_boy=.05, katman=0, yirt_bas=.55))
    T.kor(.09, .14, uc=.6)
    T.iz(lambda x, y, r, a, g: ss(.95, .6, r * (1 + .12 * np.sin(a * 9 + r * 6)) + .2 * (g(6, 3) - .5)), lambda x, y, r, a, g: ss(.07, .02, abs(r - .66 - .06 * np.sin(a * 5))), n=512)
    T.bitir()


def j_uzusenpuhi_no_jutsu():
    """Uzusenpūhi (refs/fx): önce sakin alev perdesi; yumrukla öne savrulan, ak-sarı, dümdüz çizgili fırtına, içi kızıl."""
    T = Teknik('uzusenpuhi_no_jutsu'); S = 1.0
    def perde(al, t):
        f = t / S
        for j in range(17):
            x = -3.3 + 6.6 * j / 16; b = (2.7 + .8 * np.sin(j * 2.1)) * (.86 + .16 * np.sin(TP * (f + j * .618))); g = LS(0, 1, 18); s = .22 * np.sin(g * 5 - TP * f + j * 1.3) * g; yol_damga(al, np.stack([x + s, .22 * np.sin(j * 1.9) + .12 * np.cos(g * 4 - TP * f + j), b * g], 1), .42 * (1 - g) ** .65 + .03, 1.1 - .85 * g, (0, 0, 4), 0, 1)
    T.parca('perde', 12, S, ((-4.1, -1.2, -.05), (4.1, 1.2, 4.3)), .105, .036, perde, dongu=True, sogu=.3, zemin=0, adapt=.5, pay=.4, boya=B(eksen=(0, 1, 0), sik=(1.1, .5, 2.6, .35), yat=(0, .7, 0, 0), dil_boy=.18))
    S2 = 1.15; R = np.random.RandomState(5); Y = [(R.uniform(-1, 1), R.rand(), R.rand(), R.uniform(.5, 1), R.rand()) for _ in range(92)]
    def firt(al, t):
        so = ss(.75, S2, t)
        for x, z, e, v, d in Y:
            bas = min(17.5, (t - .12 * d) / .62 * 17.5 * (.75 + .25 * v)); 
            if bas <= .3: continue
            son = max(0, bas - 4 - 7 * v) + max(0, t - .7) * 18 * d; bas += max(0, t - .7) * 3
            if son >= bas - .3: continue
            y = LS(son, bas, 26); ac = 2.6 + y * .20; w = np.sin(np.pi * np.clip(LS(.02, 1, 26) ** 1.6, 0, 1)); yol_damga(al, np.stack([x * ac + .10 * np.sin(y * .8 + e * 9), y, .25 + z * (1.7 + y * .13) + .12 * np.sin(y * .7 + d * 6)], 1), (.17 + .42 * e * e) * w ** .7 * (1 - .7 * so) + .02, (.12 if e > .62 else 1.0 + .2 * v) - .4 * so, (0, 22, 0), 0, 1)
    T.parca('firtina', 14, S2, ((-7.5, -.6, -.05), (7.5, 19.2, 5.2)), .155, .052, firt, sogu=.2, zemin=0, adapt=.5, pay=.35, boya=B(sik=(1.3, .12, -3, .1), yat=(0, 0, 1.2, 0), dil_boy=.18))
    def bas_(al, t):                                                                                                  # yumruğun önünde patlayan hava: iç içe halkalar + iğneler
        on = 1 - np.exp(-t * 9); so = ss(.15, .45, t)
        for k in range(3): a = LS(0, TP, 60); r = (.35 + k * .45) * (.4 + 1.5 * on); yol_damga(al, np.stack([np.cos(a) * r, 0 * a + (2.6 - k * .9) * on, np.sin(a) * r], 1), .055 * (1 - so) * (1 + .5 * np.sin(a * 3 + k)) + .014, .9, (0, 10, 0))
        for j in range(16): a = j * GA; g = LS(0, 1, 14); r = .3 + 1.5 * ((j * .618) % 1); yol_damga(al, np.stack([0 * g + np.cos(a) * r * (1 + .5 * g), .2 + 5.5 * on * (g * .7 + .3), 0 * g + np.sin(a) * r * (1 + .5 * g)], 1), .05 * np.sin(np.pi * g) * (1 - so) + .0135, .9, (0, 14, 0), 0, 1)
    T.parca('basinc', 7, .45, ((-3.2, -.4, -3.2), (3.2, 6.6, 3.2)), .055, .016, bas_, sogu=.1, adapt=.5, pay=.15, boya=B(sik=(1.5, .3, -8, .1), dil_boy=.03, katman=0))
    T.kor(.03, .03, uc=.8)
    T.iz(lambda x, y, r, a, g: ss(.62, .25, abs(x) * (1.3 - .35 * y) + .3 * (g(9, 3, 1, .12) - .5)) * ss(1., .7, abs(y)), lambda x, y, r, a, g: ss(.06, .01, abs(g(10, 9, 1, .10) - .5)), n=384)
    T.bitir()


def j_futon_gamayu_endan():
    """Fūton: Gamayu Endan: ağır esmer yağ topağı; ardından ak rüzgârın burarak sıktığı, kahverengi yağı içinde görünen dev alev."""
    T = Teknik('futon_gamayu_endan'); S = .5
    def yag(al, t):
        f = TP * t / S
        for i in range(7): a = i * GA; al.damga(np.array([np.cos(a) * .16, .25 * np.cos(i * 1.7), np.sin(a) * .16]), .27 + .03 * np.sin(f + i), .8, .5, (0, -1, 0))
        for k in range(3): g = LS(0, 1, 26); yol_damga(al, np.stack([.16 * np.sin(g * 7 - f + k * 2) * (.4 + g), -.2 - 2.4 * g * (1 - .18 * k), .14 * np.cos(g * 6 - f + k * 2) * (.4 + g) - .25 * g * g], 1), .17 * (1 - g) ** .9 * (1 + .45 * np.sin(g * 15 - f)) + .014, .6 - .3 * g, (0, -3, 0), 0, 1)
    T.parca('yag', 8, S, ((-.8, -2.9, -.9), (.8, .8, .8)), .042, .018, yag, dongu=True, sogu=.05, adapt=.45, pay=.12, boya=B(sik=(1.6, .7, -3, .2), dil_boy=.02, katman=0))
    S2 = 1.6; L = 33.
    def sel(al, t):
        on = min(1, t / .42); so = ss(1.0, S2, t); y0 = L * ss(1.0, S2 * 1.1, t) * .75
        for j in range(8):
            n = 58; q = LS(y0 / L, on, n); y = L * q
            if on * L <= y0 + .5: continue
            W = .25 + 3.6 * q ** .8; p = q * 7.5 + j * TP / 8 - t * 8; r = W * (.86 + .14 * np.sin(q * 17 - t * 14 + j)); kl = .16 + 1.45 * q ** .8 * (1 + .25 * np.sin(q * 23 - t * 18 + j * 2)); kp = np.sqrt(np.clip((on - q) * 9, 0, 1)); yol_damga(al, np.stack([np.cos(p) * r, y, 1.5 * (1 - q) + (2.6 + .8 * W * .4) * q + np.sin(p) * r * .72], 1), np.maximum(.03, kl * kp * (1 - .75 * so)), (.15 if j % 4 == 0 else .95) - .25 * q - .4 * so + .2 * np.sin(q * 11 + j), (0, 24, 0), 0, 1)
    T.parca('sel', 18, S2, ((-6.6, -.4, -.05), (6.6, 36, 7.4)), .29, .10, sel, us=1.15, sogu=.2, zemin=0, adapt=.5, pay=1.0, boya=B(sik=(.45, .22, -8, .4), yat=(0, .3, 1.0, 0), dil_boy=.45, katman=2))
    def ruz(al, t):
        on = min(1, t / .34); so = ss(.8, 1.3, t)
        for j in range(4): n = 90; q = LS(0, on, n); W = .5 + 4.7 * q ** .8; p = q * 12 + j * TP / 4 - t * 9; w = np.sin(np.pi * LS(.02, 1, n)) ** .5; yol_damga(al, np.stack([np.cos(p) * W, L * 1.02 * q, 1.5 + 1.6 * q + np.sin(p) * W * .74], 1), (.05 + .24 * q) * w * (1 - so) + .02, .9, (0, 30, 0), 0, 1)
    T.parca('ruzgar', 12, 1.3, ((-6.4, -.4, -2.2), (6.4, 35, 8.2)), .14, .05, ruz, sogu=.1, zemin=0, adapt=.5, pay=.3, boya=B(sik=(.8, .15, -8, .1), dil_boy=.08, katman=0, yirt_bas=.6))
    S3 = 1.6; rs = np.random.RandomState(4); N_ = [(np.cos(i * GA) * np.sqrt((i + .5) / 17) * .86, np.sin(i * GA) * np.sqrt((i + .5) / 17) * .86, rs.rand()) for i in range(17)]
    def gol(al, t):                                                                                                   # yanan esmer yağ birikintisi (r 1; oyunda 3,5)
        f = t / S3
        for x, y, e in N_: al.damga(np.array([x, y, -.10]), .20 + .05 * e, .1, .5, (0, 0, 0))
        for i, (x, y, e) in enumerate(N_):
            if i % 3 == 2: continue
            g = LS(0, 1, 8); b = (.16 + .34 * e * e) * (.8 + .3 * np.sin(TP * (f + e))); yol_damga(al, np.stack([x + .06 * np.sin(g * 5 - TP * f + i) * g, y + .05 * np.cos(g * 4 - TP * f + i) * g, .02 + b * g], 1), .070 * (1 - g) ** 1.1 + .0125, 1.1 - .9 * g, (0, 0, 1.2), 0, 1)
        for i in range(7): u = (f + i * .618) % 1; x, y, e = N_[(i * 5 + 2) % 17]; al.damga(np.array([x * .9, y * .9, .02 + .05 * u]), .075 * np.sin(np.pi * u) ** .7 + .001, .25, .5, (0, 0, .2))
    T.parca('gol', 14, S3, ((-1.15, -1.15, -.03), (1.15, 1.15, .78)), .036, .013, gol, dongu=True, sogu=.2, zemin=0, adapt=.5, pay=.12, boya=B(eksen=(0, 1, 0), sik=(2.5, 1, 1.2, .2), yat=(0, .5, 0, 0), dil_boy=.05))
    T.kor(.10, .20, uc=.5)
    T.iz(lambda x, y, r, a, g: ss(.85, .5, r + .35 * (g(4, 3) - .5)), lambda x, y, r, a, g: ss(.05, .01, abs(g(5, 9) - .5)) * ss(.8, .4, r), n=384)
    T.bitir()


def j_senpo_goemon():
    """Senpō: Goemon (meta_v9 153-168): kaynar amber yağın kalın bej sırtlı dalgası; üstünde ince ateş mızrağı ile rüzgâr. Omuzlardaki iki yaşlı kurbağa ayrı model (plan/blender/yasli_kurbaga)."""
    T = Teknik('senpo_goemon'); S = 1.0
    X_ = 5.6; AR = lambda x: 1 - .55 * (x / X_) ** 2; GER = lambda x: -1.8 * (x / X_) ** 2
    def sirt(x, p, f, ek=0.): ar = AR(x); R = 1.5 * ar + ek + .16 * np.sin(x * 1.9 + TP * f) + .10 * np.sin(x * 4.1 - TP * f); return np.stack([x, .4 + GER(x) + R * 1.1 * np.cos(p), .35 + 2.3 * ar + R * np.sin(p)], 1)
    def dalga(al, t):                                                                                                 # esmer, ağır gövde; üstünde kalın köpüklü bej sırt
        f = t / S; x = LS(-X_, X_, 46); ar = AR(x)
        for j in range(7): z = .1 + .42 * j; yol_damga(al, np.stack([x, GER(x) + .3 + .55 * np.sin(j * .5) + .15 * np.sin(x * 2.3 + j + TP * f), z * ar], 1), .62 * ar ** .5, .12 + .10 * np.sin(x * 2.1 + j * 2 + TP * f), (0, 4, 0))
        for j in range(5): p = 2.7 - .75 * j; yol_damga(al, sirt(x, p, f), .60 * ar + .04, .16, (0, 4, 0))
        for k in range(30): u = k / 29; X = -5.3 + 10.6 * u; xx = np.array([X]); p = .62 + .30 * np.sin(k * 2.4 + TP * f); c = sirt(xx, p, f, .20)[0]; al.damga(c, (.50 + .24 * np.sin(k * 1.7 + TP * f * (1 + k % 2)) ** 2) * AR(X) ** .6, 1.0, .5, (0, 3, 0))
        for k in range(22): u = k / 21; X = -5 + 10 * u; xx = np.array([X]); c = sirt(xx, 1.55 + .2 * np.sin(k * 1.9 - TP * f), f, .05)[0]; al.damga(c, (.36 + .12 * np.sin(k * 2.9 + TP * f)) * AR(X) ** .6, .80, .5, (0, 3, 0))
        for j in range(9): y = -1.2 - j * .9; yol_damga(al, np.stack([x, y + GER(x), (2.3 * np.exp(-j * .45) + .10) * ar + .16 * np.sin(x * 1.5 + j * 1.2 + TP * f) * np.exp(-j * .12)], 1), .72 * np.exp(-j * .10) * ar ** .5 + .05, .20 + .20 * np.sin(x * 1.8 + j * 2.2 + TP * f), (0, 5, 0))
        for j in range(15): u = (f + j * .618) % 1; X = -5 + 10 * ((j * .37) % 1); al.damga(np.array([X, 1.9 * AR(X) + 1.6 * u + GER(X), 3.6 * AR(X) + 1.0 * u - 3.6 * u * u]), .19 * (1 - .4 * u) * (.5 + (j * .53) % 1), .9, .5, (0, 3, 1 - 6 * u))
    T.parca('dalga', 12, S, ((-6.6, -10.6, -.1), (6.6, 4.0, 5.4)), .16, .07, dalga, dongu=True, sogu=.05, zemin=0, adapt=.5, pay=.45, boya=B(sik=(.6, .4, -1.6, .2), dil_boy=.03, katman=0))
    def damar(al, t):                                                                                                 # tutuşan yağ: sırtta çatallı sarı alev dilleri, gövdede incecik akkor damarlar
        n_ = int(round(t / S * 12)); f = t / S
        for k in range(11):
            rs = np.random.RandomState(k * 7 + (n_ // 3) * 131 % 997); X = -4.9 + 9.8 * k / 10 + rs.uniform(-.4, .4); m = 9; xs = X + np.cumsum(rs.uniform(-.1, .42, m)) * (1 if k % 2 else -1); ps = 1.2 + np.cumsum(rs.uniform(-.28, .28, m)); P = sirt(np.clip(xs, -5.4, 5.4), np.clip(ps, .4, 2.2), f, .50); P[:, 2] += np.abs(rs.uniform(0, .30, m)); yol_damga(al, P, .115 * np.sin(np.pi * LS(.06, 1, m)) ** .8 + .03, .95, (0, 2, 2), 0, 1)
            for i in (2, 4, 6): g = LS(0, 1, 7); b = rs.uniform(.5, 1.2) * AR(X); yol_damga(al, P[i] + np.stack([.25 * np.sin(g * 4 + k) * g, -.5 * g, b * g], 1), .13 * (1 - g) ** 1.1 + .025, .8 - .5 * g, (0, 1, 3), 0, 1)
        for k in range(9):                                                                                            # ön yüzde aşağı inen damarlar
            rs = np.random.RandomState(k + 50); X = -4.8 + 9.6 * k / 8 + rs.uniform(-.5, .5); g = LS(0, .5 + .5 * rs.rand(), 16); ar = AR(X); z = (3.7 - 3.5 * g) * ar; yol_damga(al, np.stack([X + (.55 * np.sin(g * 4 + k * 2.3) + .16 * np.sin(g * 13 + k + TP * f)) * g, GER(X) + .95 + (1.05 * np.sin(np.pi * np.clip(z / 3.6, 0, 1)) + .55) * ar, z], 1), .029 + .016 * np.sin(np.pi * ((g * 2 + f + k * .37) % 1)), .75, (0, 0, -3), 0, 1)
    T.parca('damar', 12, S, ((-6.4, -2.6, -.1), (6.4, 4.6, 6.4)), .075, .028, damar, dongu=True, sogu=.1, zemin=0, adapt=.5, pay=.2, boya=B(sik=(.8, .6, -1.6, .2), dil_boy=.05, katman=0))
    S2 = .5; q = LS(0, 1, 60)
    def miz(al, t):                                                                                                    # 10 m; oyunda uzar
        f = TP * t / S2
        for j in range(2): yol_damga(al, np.stack([.10 * np.sin(q * 16 - f + j * np.pi), 10 * q, .10 * np.cos(q * 16 - f + j * np.pi)], 1), .045 + .13 * q + .03 * np.sin(q * 30 - 2 * f), 1.2 - .4 * q, (0, 18, 0), 0, 1)
        for j in range(12): u = (j * .618 + t / S2) % 1; a = j * GA; g = LS(0, 1, 8); R = .1 + .2 * u; yol_damga(al, np.stack([np.cos(a) * (R + .28 * g), 10 * u - .8 * g, np.sin(a) * (R + .28 * g)], 1), .075 * (1 - g) * np.sin(np.pi * u) + .0135, .5 - .4 * g, (0, 14, 0))
    T.parca('mizrak', 8, S2, ((-.85, -.3, -.85), (.85, 10.6, .85)), .048, .016, miz, dongu=True, sogu=.2, adapt=.5, pay=.15, boya=B(sik=(2, .4, -8, .2), dil_boy=.06))
    def ruz(al, t):
        f = TP * t / S2
        for j in range(3): p = q * 15 + j * TP / 3 - f; R = .22 + .75 * q; yol_damga(al, np.stack([np.cos(p) * R, 10 * q, np.sin(p) * R], 1), (.03 + .055 * q) * (.7 + .3 * np.sin(q * 8 + j)) + .012, .9, (0, 18, 0), 0, 1)
    T.parca('ruzgar', 8, S2, ((-1.2, -.3, -1.2), (1.2, 10.4, 1.2)), .042, .014, ruz, dongu=True, sogu=.1, adapt=.5, pay=.1, boya=B(sik=(2, .3, -8, .1), dil_boy=.03, katman=0))
    def yagk(al, t):                                                                                                  # çağıranın ağzından çıkan yassı, ağır yağ örtüsü (10 m): delik deşik, kenarı loplu
        f = TP * t / S2
        for j in range(9): e = (j - 4) / 4; W = .10 + 1.05 * q ** .8; w = np.sin(q * 11 - f * 1 + j * 1.9); yol_damga(al, np.stack([e * W * (1 + .12 * np.sin(q * 9 - f + j)), 10 * q - .3 * abs(e), -.55 * q * q - .16 * W * e * e + .10 * np.sin(q * 8 - f + j * .8)], 1), (.07 + .16 * q) * (1 + .40 * w) * (1 - .25 * abs(e)) + .012, .30 + .30 * np.sin(q * 13 - f + j * 2.3) + .25 * (abs(e) < .3), (0, 16, -1), 0, 1)
        for j in range(9): u = (j * .618 + t / S2) % 1; e = np.sin(j * 5.1); al.damga(np.array([e * (.2 + 1.2 * u), 10 * u, -.45 * u * u - .25 * np.sin(np.pi * u)]), .11 * np.sin(np.pi * u) + .001, .7, .5, (0, 16, -2))
    T.parca('yag', 8, S2, ((-1.7, -.3, -1.5), (1.7, 10.6, .9)), .062, .024, yagk, dongu=True, sogu=.05, adapt=.5, pay=.18, boya=B(sik=(1.6, .5, -8, .2), dil_boy=.03, katman=0))
    S3 = 1.8; rs = np.random.RandomState(9); N_ = [(np.cos(i * GA) * np.sqrt((i + .5) / 34) * .9, np.sin(i * GA) * np.sqrt((i + .5) / 34) * .9, rs.rand()) for i in range(34)]
    def gol(al, t):                                                                                                   # kaynayan yağ (r 1; oyunda 7): kabarıp sönen baloncuklar
        f = t / S3
        for x, y, e in N_: al.damga(np.array([x, y, -.165]), .222 + .03 * e + .008 * np.sin(TP * f + e * 9), .35 + .2 * e, .5, (0, 0, 0))
        for i in range(20): u = (f + i * .618) % 1; x, y, e = N_[(i * 7 + 3) % 34]; al.damga(np.array([x * .93, y * .93, .012]), (.030 + .045 * e) * np.sin(np.pi * u) ** .6 + .001, .85, .5, (0, 0, .2))
    T.parca('gol', 14, S3, ((-1.12, -1.12, -.02), (1.12, 1.12, .16)), .020, .008, gol, dongu=True, sogu=0, zemin=0, adapt=.55, pay=.06, boya=B(eksen=(0, 1, 0), sik=(2.5, 1, .4, .1), dil_boy=.0, katman=0))
    T.kor(.12, .14, uc=.5)
    T.iz(lambda x, y, r, a, g: ss(.9, .55, r + .35 * (g(4, 3) - .5)), lambda x, y, r, a, g: ss(.06, .01, abs(g(5, 9) - .5)) * ss(.8, .4, r), n=384, ton=(.10, .055, .022))
    T.bitir()


def j_senpo_gokashin_ensen():
    """Gokashin'ensen (katon.mp4 423-435; meta_v9 126-143): beş ateş tanrısının yelpazesi: öne açılan, uçları yukarı kıvrılan beş dev ak-sarı taç yaprağı."""
    T = Teknik('senpo_gokashin_ensen'); S = 1.6
    def yap(al, t):
        on = ss(0, .42, t) ; so = ss(.95, S, t)
        for j in range(9):                                                                                            # yaprak: yan yana liflerden, ortası damarlı geniş yassı gövde
            u = (j - 4) / 4.; n = 44; q = LS(0, 1, n) * on; e = np.sin(np.pi * np.clip(q * .92 + .03, 0, 1)) ** .75; y = 16.2 * q ** .92 * (1 - .10 * u * u); z = .10 + 7.6 * np.clip(q - .30, 0, 1) ** 1.7 * (1.9) * (1 - .16 * u * u); X = u * 1.75 * e + .12 * np.sin(q * 9 - t * 7 + j)
            y = y - 2.9 * np.clip(q - .72, 0, 1) ** 1.3 * 2.6; yol_damga(al, np.stack([X, y, z + .42 * abs(u) * e], 1), ((.16 + .40 * e) * (1 - .25 * abs(u)) * (1 - ss(.85, 1, q) * .85)) * (1 - .8 * so) + .03, 1.2 - .55 * q - .25 * abs(u) - .5 * so, np.stack([0 * q, 9 * (1 - q), 8 * q], 1), 0, 1)
        for j in range(10): b = (.35 + .06 * j) * on; a = LS(0, 1, 12); s = (-1) ** j; e = np.sin(np.pi * b) ** .75; yol_damga(al, np.stack([s * (1.6 * e + .9 * a * on), 16 * b ** .92 + 1.2 * a, .5 + 14.4 * max(0, b - .30) ** 1.7 + 1.5 * a * a * on + .25 * np.sin(a * 5 - t * 9)], 1), (.34 * (1 - a) ** .8 * on) * (1 - .85 * so) + .03, .6 - .5 * a, (s * 2, 4, 5), 0, 1)
    T.parca('yaprak', 17, S, ((-4.2, -.5, -.05), (4.2, 17.2, 11.4)), .185, .065, yap, us=1.2, sogu=.15, zemin=0, adapt=.5, pay=.5, boya=B(sik=(.7, .16, -4, .25), yat=(0, .9, .5, 0), dil_boy=.28, katman=2))
    T.kor(.16, .26, uc=.6)
    T.iz(lambda x, y, r, a, g: ss(.5, .2, abs(x) / (.25 + .75 * np.clip(.5 - y * .5, 0, 1)) + .3 * (g(5, 3) - .5)) * ss(1, .8, abs(y)), lambda x, y, r, a, g: ss(.04, .01, abs(x + .06 * np.sin(y * 9))) + .6 * ss(.04, .01, abs(g(6, 9) - .5)), n=384)
    T.bitir()


def j_uchiha_kaenjin():
    """Uchiha Kaenjin (refs/auto): kare çizen, göğe dümdüz yükselen, arkası görünen kan kızılı perde. Parça = tek kenar (9,2 x 13 m)."""
    T = Teknik('uchiha_kaenjin'); S = 1.8
    def perde(al, t):
        f = t / S; n = 60
        for j in range(24): x = -4.6 + 9.2 * j / 23; H = 11.8 + 1.0 * np.sin(j * 2.3) + .5 * np.sin(TP * f + j); g = LS(0, 1, n); yol_damga(al, np.stack([x + .10 * np.sin(g * 9 - 2 * TP * f + j) * g, .12 * np.sin(g * 14 - 2 * TP * f + j * .55), H * g], 1), (.20 + .06 * np.sin(j * 1.7 + g * 7 - TP * f)) * (1 - ss(.86, 1, g)) ** .7 + .02, .55 + .35 * np.sin(j * .9 + g * 5 - 2 * TP * f) - .35 * g, (0, 0, 7), 0, 1)
    T.parca('perde', 12, S, ((-4.95, -.8, -.05), (4.95, .8, 13.8)), .115, .06, perde, dongu=True, sogu=.1, zemin=0, adapt=.55, pay=.3, boya=B(eksen=(0, 1, 0), sik=(.9, .14, 5, .15), yat=(0, 1, 0, 0), dil_boy=.22, katman=1))
    def dip(al, t):                                                                                                   # yerdeki köşeli yanma çizgisi
        f = t / S
        for j in range(26): x = -4.6 + 9.2 * j / 25; b = (.55 + .45 * ((j * .618) % 1)) * (.8 + .25 * np.sin(TP * (f + j * .37))); g = LS(0, 1, 10); yol_damga(al, np.stack([x + .18 * np.sin(g * 4 - TP * f + j) * g, .14 * np.cos(j * 2) * (1 - g) + .1 * np.sin(g * 5 - TP * f + j) * g, b * g], 1), .20 * (1 - g) ** .7 + .0185, .9 - .8 * g, (0, 0, 2), 0, 1)
    T.parca('dip', 10, S / 2, ((-5., -.6, -.05), (5., .6, 1.7)), .058, .02, dip, dongu=True, sogu=.3, zemin=0, adapt=.5, pay=.2, boya=B(eksen=(0, 1, 0), sik=(1.8, .9, 2.2, .3), yat=(0, .7, 0, 0), dil_boy=.10))
    def yan(al, t):                                                                                                   # perdeye değen yanınca: dışa tekmelenen kızıl yaprak (r ~1.6)
        on = 1 - np.exp(-t * 10); so = ss(.15, .5, t)
        for i in range(9): a = -1.3 + 2.6 * i / 8; g = LS(0, 1, 14); r = 1.9 * on * g * (1 - .25 * abs(a)); yol_damga(al, np.stack([np.sin(a) * r, np.cos(a) * r * 1.1, .2 + .7 * np.sin(g * 2.2) * on * ((i * .618) % 1 + .5)], 1), .17 * np.sin(np.pi * (.15 + .85 * g)) * (1 - so) + .016, 1 - .8 * g, (np.sin(a) * 5, np.cos(a) * 5, 1), 0, 1)
    T.parca('yan', 7, .5, ((-2.4, -.5, -.3), (2.4, 2.6, 1.8)), .05, .016, yan, sogu=.2, adapt=.5, pay=.2, boya=B(sik=(1.6, .6, -5, .3), dil_boy=.08))
    T.kor(.05, .08, uc=.5)
    def kare(x, y): return np.maximum(abs(x), abs(y))
    T.iz(lambda x, y, r, a, g: ss(.10, .03, abs(kare(x, y) - .80 + .05 * (g(9, 3) - .5))) + .35 * ss(.80, .2, kare(x, y)) * ss(.4, .7, g(6, 4)), lambda x, y, r, a, g: ss(.035, .01, abs(kare(x, y) - .80)) + ss(.03, .008, abs(g(5, 9) - .5)) * ss(.78, .5, kare(x, y)) * .5, n=512)
    T.bitir()


def j_uchiha_ryu_higasa_no_mai():
    """Higasa no Mai (refs/auto): kılıcın savurduğu, dışında ince hâle taşıyan turuncu güneş yayı; keskin dış kenar, arkaya akan diller. Model yarıçapı 4 m."""
    T = Teknik('uchiha_ryu_higasa_no_mai'); S = .5
    def yay(al, t):
        f = TP * t / S; n = 84; a = LS(-1.45, 1.45, n); w = np.cos(a / 1.45 * np.pi / 2) ** .6; C = lambda R, z: np.stack([np.sin(a) * R, np.cos(a) * R * .62, z], 1)
        for j in range(5): yol_damga(al, C(4 - .24 * j * w, .03 * np.sin(a * 6 + f)), (.06 + .085 * j) * w + .012, 1.25 - .2 * j, np.stack([np.cos(a) * 9, -np.sin(a) * 6, 0 * a], 1), 0, 1)
        yol_damga(al, C(4.5 + .04 * np.sin(a * 9 - f), .0 * a), .050 * w + .012, 1.2, np.stack([np.cos(a) * 12, -np.sin(a) * 8, 0 * a], 1), 0, 1)                         # dış hâle
        for j in range(22):
            b = -1.3 + 2.6 * j / 21; g = LS(0, 1, 12); L_ = (1.3 + 1.1 * ((j * .618) % 1)) * np.cos(b) ** .5 * (.85 + .2 * np.sin(f + j)); c = b - .30 * g; R = 3.35 - L_ * g; yol_damga(al, np.stack([np.sin(c) * R, np.cos(c) * R * .62, (.30 * np.sin(j * 2.3) + .15 * np.sin(g * 4 - f + j)) * g], 1), .27 * (1 - g) ** .9 + .014, .75 - .7 * g, (-np.cos(b) * 2, -6, 0), 0, 1)
    T.parca('yay', 8, S, ((-5., -1.9, -.9), (5., 3.4, .9)), .062, .022, yay, dongu=True, sogu=.2, adapt=.5, pay=.2, boya=B(sik=(1.4, .6, -5, .3), dil_boy=.10))
    def kil(al, t):                                                                                                   # bıçağa sarılan alev: 1.35 m
        f = TP * t / S; g = LS(0, 1, 40)
        for k in range(2): p = g * 9 + k * np.pi - f; yol_damga(al, np.stack([np.cos(p) * .075, 1.35 * g, np.sin(p) * .075], 1), .048 * (1 - .5 * g) + .012, 1.1 - .3 * g, (0, 3, 0), 0, 1)
        for j in range(8): u = (j + .5) / 8; h_ = LS(0, 1, 9); yol_damga(al, np.stack([.06 * np.sin(h_ * 5 - f + j) * h_, 1.35 * u - .18 * h_, .04 + (.25 + .12 * np.sin(f + j * 2)) * h_], 1), .055 * (1 - h_) + .012, .8 - .7 * h_, (0, -1, 2), 0, 1)
    T.parca('kilic', 8, S, ((-.3, -.15, -.25), (.3, 1.6, .6)), .022, .008, kil, dongu=True, sogu=.2, adapt=.45, pay=.08, boya=B(sik=(4, 2, -4, .2), dil_boy=.03))
    T.kor(.06, .22, uc=.7)
    T.iz(lambda x, y, r, a, g: ss(.16, .04, abs(r - .7)) * ss(-.3, .2, -y), lambda x, y, r, a, g: ss(.03, .01, abs(r - .7)) * ss(-.2, .3, -y), n=256)
    T.bitir()


if __name__ == '__main__': calistir(globals())
