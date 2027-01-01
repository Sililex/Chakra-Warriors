"""Kuchiyose B grubu eşyaları: ÖZGÜN tasarımlar (kendi silueti, kendi rengi). Katı parçalar, köşe renkli.
sandik (kül sandığı) · fener (demir fener kafes) · kiskac (mercan-lacivert eldiven) · kilic (yeşim damarlı) · zincir (çapa pençe)"""
import sys, os, math
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, B); sys.path.insert(0, os.path.join(B, '..', 'katon'))
import numpy as np
from kgrup1 import A, Teknik, calistir
h3 = lambda s: np.array([(int(s[i:i + 2], 16) / 255.) ** 2.2 for i in (0, 2, 4)])
RNG = np.random.default_rng(11)


def birlestir(*P):
    V, F, C, n = [], [], [], 0
    for v, f, c in P:
        v = np.asarray(v, float); V.append(v); F += [[i + n for i in q] for q in f]; C.append(np.broadcast_to(c, (len(v), 3))); n += len(v)
    return np.vstack(V), F, np.vstack(C)


def boya(v, a, b, tohum=1, sik=3., yon=2):
    """iki tonlu el boyası: alt koyu, üst açık, araya gürültülü leke"""
    g = A.gurultu(np.asarray(v, float) * sik, 0, tohum); u = np.clip((v[:, yon] - v[:, yon].min()) / (np.ptp(v[:, yon]) + 1e-6) * .6 + (g > .52) * .4, 0, 1)
    return h3(a) * (1 - u[:, None]) + h3(b) * u[:, None]


def sup(kes, n=14, kap=True):
    """kesitler boyunca gövde: kes = [(merkez, u ekseni, v ekseni, üs)]; üs 2 yuvarlak, 6 köşeli"""
    V, F = [], []
    for c, u, v, e in kes:
        for q in np.arange(n) * 2 * np.pi / n:
            a, b = math.cos(q), math.sin(q); k = (abs(a) ** e + abs(b) ** e) ** (-1 / e); V.append(np.array(c, float) + np.array(u, float) * a * k + np.array(v, float) * b * k)
    for i in range(len(kes) - 1): F += [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for j in range(n)]
    if kap: F += [list(range(n))[::-1], [(len(kes) - 1) * n + j for j in range(n)]]
    return np.array(V), F


def kutu(c, b, pah=.012, don=0.):
    c = np.array(c, float); b = np.array(b, float) / 2; s = [(c + [0, 0, z], (x, 0, 0), (0, y, 0), 9) for z, x, y in ((-b[2], b[0] - pah, b[1] - pah), (-b[2] + pah, b[0], b[1]), (b[2] - pah, b[0], b[1]), (b[2], b[0] - pah, b[1] - pah))]
    v, f = sup(s, 16); w = v - c; a, o = math.cos(don), math.sin(don); return np.stack([w[:, 0] * a - w[:, 2] * o, w[:, 1], w[:, 0] * o + w[:, 2] * a], 1) + c, f


def boru(yol, r, n=8):
    yol = np.asarray(yol, float); r = np.broadcast_to(r, (len(yol),)); t = np.gradient(yol, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9; K = []
    for p, d, q in zip(yol, t, r):
        u = np.cross(d, [.31, .2, .93]); u /= np.linalg.norm(u); K.append((p, u * q, np.cross(d, u) * q, 2))
    return sup(K, n)


def renkli(m, a, b, **q): return m[0], m[1], boya(m[0], a, b, **q)


def j_sandik():
    """dar tabanlı, omuzları dışa taşan ceviz sandık; kemer sırtlı, bakır dikişli. Ön yüz ayrı parça: yana kayar"""
    T = Teknik('sandik'); en = lambda z: .40 + .13 * math.sin(min(1., z / 1.5) * 1.5); P = []
    for i in range(9):                                      # arka ve yanlar: tek tek, boyu az farklı tahtalar
        a = -1.25 + 2.5 * i / 8; t = []
        for z in np.linspace(0, 1.92 + .05 * math.cos(a * 2) + RNG.uniform(-.02, .02), 9):
            e = en(z); t.append(((e * math.sin(a * 1.25), -.30 * math.cos(a * 1.25) - .02, z), (.075 * e / .45 * math.cos(a * 1.25), .075 * math.sin(a * 1.25), 0), (.024 * math.sin(a * 1.25), -.024 * math.cos(a * 1.25), 0), 7))
        P.append(renkli(sup(t, 12), '2E1C14', '6B4630', tohum=i, sik=5.))
    for z in (.22, .98, 1.66): e = en(z); P.append(renkli(boru([(e * 1.05 * math.sin(a), -.335 * math.cos(a) - .02, z) for a in np.linspace(-1.6, 1.6, 22)], .020), '5E2E1C', 'C07A4A'))
    P.append(renkli(kutu((0, 0, .03), (.86, .62, .06)), '241610', '4E3222'))
    T.kati('govde', [birlestir(*P)], 30); Q = []
    for i in range(4): x = -.315 + .21 * i; Q.append(renkli(sup([((x * en(z) / .5, .02 * math.cos(x * 3), z), (.10 * en(z) / .5, 0, 0), (0, .022, 0), 8) for z in np.linspace(.07, 1.90 - .10 * abs(x), 9)], 12), '3A2418', '7C5338', tohum=20 + i, sik=5.))
    for z in (.45, 1.45): Q.append(renkli(kutu((0, .03, z), (.84 * en(z) / .5, .03, .07)), '5E2E1C', 'C07A4A'))
    T.kati('kapak', [birlestir(*Q)], 30); T.bitir()


def j_fener():
    """sekiz köşeli dövme demir fener: iki yarım ayrı kapanır; çatı soğan biçimli, tabanı basamaklı, içinde kor rengi tel"""
    T = Teknik('fener'); Y = []
    for s in (-1, 1):
        P = []
        for i in range(5):
            a = s * (np.pi * (.06 + .22 * i)); p = [(1.02 * g * math.sin(a), 1.02 * g * math.cos(a), z) for z, g in ((.30, .92), (.8, 1.06), (1.5, 1.12), (2.2, 1.04), (2.62, .90))]
            P.append(renkli(boru(A.egri(p, 16), .050), '1E2530', '53606E', tohum=i))
        yay = lambda z, r, k, q='1E2530', w='6A7784': P.append(renkli(boru([(r * math.sin(s * a), r * math.cos(a), z) for a in np.linspace(.03, np.pi - .03, 26)], k), q, w))
        yay(.28, .97, .085); yay(1.06, 1.12, .045); yay(1.90, 1.12, .045); yay(2.64, .95, .075)
        for z, r, d in ((.02, 1.12, .12), (.15, 1.02, .12)):  # taban basamağı
            n = 14; V = [(q * math.sin(s * a), q * math.cos(a), z + y) for a in np.linspace(0, np.pi, n) for q, y in ((.0, 0), (r, 0), (r, d), (0., d))]; F = [[i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j] for i in range(n - 1) for j in range(4)]; V = np.array(V); P.append((V, F if s > 0 else [f[::-1] for f in F], boya(V, '161B24', '46525F')))
        n, pr = 14, [(1.16, 2.68), (1.02, 2.86), (.66, 3.02), (.46, 3.26), (.30, 3.42), (.10, 3.56), (.05, 3.86), (.0, 3.92)]
        V = np.array([(r * math.sin(s * a), r * math.cos(a), z) for a in np.linspace(0, np.pi, n) for r, z in pr]); m = len(pr); F = [[i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j] for i in range(n - 1) for j in range(m - 1)]; P.append((V, F + [f[::-1] for f in F], boya(V, '1B2634', '5B7486', sik=2.)))
        for i in range(3): a = s * np.pi * (.17 + .22 * i); P.append(renkli(boru([(.94 * math.sin(a + .1 * math.sin(z * 5)), .94 * math.cos(a + .1 * math.sin(z * 5)), z) for z in np.linspace(.4, 2.5, 20)], .020), 'B04418', 'F2A24A'))
        Y.append(birlestir(*P))
    T.kati('yari', Y, 32); T.bitir()


def j_kiskac():
    """kol üstüne geçen kabuklu eldiven: alt çene kısa ve kalın (lacivert), üst çene uzun ve orak gibi (mercan), ağzı fildişi dişli"""
    T = Teknik('kiskac'); o = lambda y, x, z, g, h_, e=2.4: ((x, y, z), (g, 0, 0), (0, 0, h_), e)
    bil = birlestir(renkli(sup([o(-.34, 0, 0, .095, .085), o(-.20, 0, 0, .12, .11), o(-.02, 0, .01, .165, .14), o(.10, 0, .02, .17, .15), o(.17, 0, .02, .12, .11)], 18), '14233F', '3F6390'), *[renkli(sup([o(y, 0, .09 + .012 * i, .13 - .012 * i, .05), o(y + .10, 0, .13 + .012 * i, .10 - .012 * i, .03), o(y + .15, 0, .14 + .012 * i, .02, .01)], 12), '7A2A24', 'F08A6C', tohum=i) for i, y in enumerate((-.28, -.16, -.04))])
    def cene(uz, yon, egik, g0, a, b, ds):
        u = np.linspace(0, 1, 13); yol = np.stack([.0 * u, .10 + uz * u, yon * (.05 + egik * np.sin(u * 2.3) * (1 - .28 * u))], 1); K = [(p, (g0 * (1 - q) ** .55 * .55 + .004, 0, 0), (0, 0, g0 * (1 - q) ** .6 + .004), 2.2) for p, q in zip(yol, u)]; P = [renkli(sup(K, 14), a, b)]
        for i in range(ds): q = .22 + .62 * i / ds; p = np.array([np.interp(q, u, yol[:, k]) for k in range(3)]); g = g0 * (1 - q) ** .6; P.append(renkli(boru([p - [0, 0, yon * g * .8], p - [0, -.02, yon * (g + .035)]], [.020, .002], 6), 'B9AE93', 'F4ECD6'))
        return birlestir(*P)
    T.kati('bilek', [bil], 40); T.kati('cene', [cene(.78, 1, .17, .105, '8A2A22', 'FF9A78', 7), cene(.56, -1, .12, .12, '162A4C', '5580B4', 5)], 40); T.bitir()


def j_kilic():
    """düz, ince, tek kan oluklu; sırtında yeşim damarı, balçağı iki yaprak"""
    T = Teknik('kilic'); n = 18; V, C = [], []
    for i, u in enumerate(np.linspace(0, 1, n)):
        g = .026 * (1 - ((u - .86) / .14 if u > .86 else 0) ** 1.6) + .0008; y = .10 + .92 * u; d = .006 * (1 - .5 * u) + .0008
        for x, z in ((-g, 0), (-g * .35, d), (g * .35, d), (g, 0), (g * .35, -d), (-g * .35, -d)): V.append((x, y, z)); dam = abs(x) < g * .5 and math.sin(u * 46 + x * 160) > .15; C.append(h3('3FA98A') if dam else h3('E6EEF2') if abs(x) > g * .6 else h3('93A6B4'))
    F = [[i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j] for i in range(n - 1) for j in range(6)]; P = [(np.array(V), F, np.array(C))]
    for s in (-1, 1): P.append(renkli(sup([((s * .02, .09, 0), (.02, 0, 0), (0, 0, .016), 2), ((s * .06, .105, 0), (.016, .016, 0), (0, 0, .011), 2), ((s * .10, .15, 0), (.003, .003, 0), (0, 0, .002), 2)], 10), '1F5C4C', '7FD6B4'))
    P.append(renkli(sup([((0, y, 0), (.015 + .002 * (i % 2), 0, 0), (0, 0, .012 + .002 * (i % 2)), 2.6) for i, y in enumerate(np.linspace(-.17, .09, 15))], 10), '1A1F2A', '46506A')); P.append(renkli(boru([(0, -.20, 0), (0, -.165, 0)], [.010, .020]), '1F5C4C', '7FD6B4'))
    B = (P[0][0] - np.array([0, .10, 0]), P[0][1], P[0][2])          # yalnız namlu, kökü 0'da: Kusanagi uzarken kabza uzamasın
    T.kati('kilic', [birlestir(*P)], 25); T.kati('bicak', [birlestir(B)], 25); T.bitir()


def j_zincir():
    """tek bakla (oyunda dizilir) + üç kollu çapa pençe"""
    T = Teknik('zincir'); a = np.linspace(0, 2 * np.pi, 17); b = np.stack([.045 * np.cos(a), .085 * np.sin(a), 0 * a], 1)
    T.kati('bakla', [renkli(boru(b, .015, 7), '2B3A48', '7E97A6', sik=14.)], 50); P = [renkli(boru([(0, 0, 0), (0, .10, 0), (0, .30, 0)], [.022, .034, .026]), '2B3A48', '7E97A6')]
    for i in range(3): q = i * 2.0944; e = np.array([math.cos(q), 0, math.sin(q)]); r = A.egri([np.array([0, .28, 0]) + e * x + np.array([0, y, 0]) for x, y in ((.0, 0), (.10, .07), (.19, .02), (.21, -.10))], 12); P.append(renkli(boru(r, np.linspace(.030, .003, 12) + .008 * np.sin(np.linspace(0, 3.1, 12))), '6A3A28', 'C98A5E', tohum=i))
    T.kati('pence', [birlestir(*P)], 40); T.bitir()


if __name__ == '__main__':
    calistir({k: v for k, v in globals().items() if k in ('j_sandik', 'j_fener', 'j_kiskac', 'j_kilic', 'j_zincir')})
