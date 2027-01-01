"""Haritadaki ozel yerler: Ates Tapinagi (kanon: dev demir kapili, surlu ninja rahip tapinagi), Tanzaku kalesi, dev iskeletler (Daglar Mezarligi),
yilan basli siginak kapisi, yelpaze armali siginak kapisi, Kaplumbaga Ada. Takim: ortak_ev."""
import sys, os; U = os.path.dirname(os.path.abspath(__file__)); UB = os.path.dirname(U); sys.path[:0] = [os.path.join(UB, "suna2"), os.path.join(UB, "ortak_ev")]
import kit; kit.TEX = os.path.join(U, "tex")
from ahsap import *
B.clear(); DAM = {}; bina = kayit(B)
AK, KZ, DK, TS, TSK, CT, CY, ALT = h('#e4ddcc'), h('#9c3b2c'), h('#51382c'), h('#8d8a80'), h('#6b6a64'), h('#4b5560'), h('#3f6a62'), h('#d2a243')
KEM, KAYR = h('#e0d7c0'), h('#7d7768')


def boynuz(g, Y, R, c, n=8, dalga=0.):   # burkulmayan kivrik boru: cerceve egri boyunca tasinir
    H = []; m = len(Y); s = None
    for i in range(m):
        d = (Y[min(i + 1, m - 1)] - Y[max(i - 1, 0)]).normalized(); s = (d.cross(V((0, 0, 1))) if abs(d.z) < .95 else d.cross(V((0, 1, 0)))) if s is None else s - d * s.dot(d); s = s.normalized(); t = s.cross(d).normalized()
        H.append([Y[i] + (s * math.cos(2 * math.pi * k / n) + t * math.sin(2 * math.pi * k / n)) * R[i] * (1 + dalga * noise.noise(V((i * .9 + g.t, k * 1.7, Y[0].x * .1)))) for k in range(n)])
    for i in range(m - 1):
        for k in range(n):
            Q = [H[i][k], H[i][(k + 1) % n], H[i + 1][(k + 1) % n], H[i + 1][k]]; ce = sum(Q, V((0, 0, 0))) / 4; o = (Y[i] + Y[i + 1]) / 2; kr = lambda p: kat_renk(c, .86 + .16 * noise.noise(p * .09) + .1 * max(0, (p - o).normalized().z)); g.yuz(Q, SIVA, [(k / n * 2, i * .6), ((k + 1) / n * 2, i * .6), ((k + 1) / n * 2, i * .6 + .6), (k / n * 2, i * .6 + .6)], [kr(q) for q in Q], ce - o)
    for e, d in ((0, -1), (m - 1, 1)): g.duz(H[e], SIVA, kat_renk(c, .7), (Y[e] - Y[e - d]) if 0 <= e - d < m else V((0, 0, 1)))


def basamak(g, w, y, z, n, c=TS): [g.kutu((0, y - k * .5, (z - k * z / n) / 2 - .2), (w, .6, z - k * z / n + .4), BETON, c) for k in range(0 if g.uzak else n)]; g.uzak and g.duz([(-w / 2, y - n * .5, 0), (w / 2, y - n * .5, 0), (w / 2, y, z), (-w / 2, y, z)], BETON, c, (0, -1, 1))


def tasal(g, x0, x1, y0, y1, b, p=1.2, c=TS):
    P = lambda q, z: [(x0 - q, y0 - q, z), (x1 + q, y0 - q, z), (x1 + q, y1 + q, z), (x0 - q, y1 + q, z)]; A, C = P(p, -2.), P(.2, b); N = [(0, -1), (1, 0), (0, 1), (-1, 0)]
    for i in range(4): g.duz([A[i], A[(i + 1) % 4], C[(i + 1) % 4], C[i]], BETON, c, (*N[i], .3))
    g.duz(C, BETON, kat_renk(c, 1.12), (0, 0, 1))


@bina('tapinak', 30, 26, (0, 14), 2)
def _(g):   # ana mabet: tas sekili genis kaide, kirmizi direkli revak, iki kat kirma cati
    tasal(g, -20, 20, 2, 30, 2.4, .6); basamak(g, 9, 1.6, 2.4, 6); z = katman(g, -15, 15, 7, 26, 2.4, 6., AK, (6, 4, 5, 4), True, KZ, alt_ahsap=1.6, w=2., wb=2.6)
    for i in range(8):
        x = -17.5 + i * 5.; [g.silindir(x, y, 2.4, 8., .42, KZ, PARCA, 8) for y in (3.6, 28.6)]
    for i in range(1, 5): [g.silindir(s * 17.5, 3.6 + i * 5., 2.4, 8., .42, KZ, PARCA, 8) for s in (-1, 1)]
    g.kutu((0, 3.6, 8.1), (36, .6, .7), PARCA, KZ, AHSAP); g.kutu((0, 28.6, 8.1), (36, .6, .7), PARCA, KZ, AHSAP); [g.kutu((s * 17.5, 16, 8.1), (.6, 25.6, .7), PARCA, KZ, AHSAP) for s in (-1, 1)]
    kavis(g, -18, 18, 3.4, 28.8, 8.4, 4.6, 2.6, CT, 22., 1.5); z = katman(g, -11, 11, 9.4, 22.8, 10.4, 4.6, AK, (7, 4, 7, 4), False, KZ, w=1.6, wb=2.); kavis(g, -11, 11, 9.4, 22.8, z, 8., 3., CT, 13., 1.7)
    for s in (-1, 1): g.boru([V((s * 6.5, 16.1, z + 7.6)), V((s * 7.6, 16.1, z + 8.4)), V((s * 7.9, 16.1, z + 10.))], .34, ALT, 6, METAL)
    g.silindir(0, -6, 0, 1.1, 1.5, h('#6b5a40'), PARCA, 12); g.silindir(0, -6, 1.1, 2., 1.9, h('#7d6a48'), PARCA, 12)


@bina('tap_kapi', 20, 18, (0, 0), 3)
def _(g):   # Ates Tapinagi'nin dev demir kapisi (kanon: bes katli muhur kapi): tas burclar + aralik kanatlar + catili kopru kat
    D_ = h('#4e525a')
    for s in (-1, 1): tasal(g, s * 11 - 4, s * 11 + 4, -4, 4, 12., 1.2, TSK); z = katman(g, s * 11 - 3.6, s * 11 + 3.6, -3.6, 3.6, 12., 3., AK, (2, 2, 2, 2), False, KZ); cati(g, s * 11 - 3.6, s * 11 + 3.6, -3.6, 3.6, z, 3.2, 1.4, CT)
    g.kutu((0, 0, 12.6), (15., 5., 1.4), PARCA, KZ, AHSAP); z = katman(g, -7.4, 7.4, -2.2, 2.2, 13.3, 2.8, AK, (5, 0, 5, 0), False, KZ); kavis(g, -7.4, 7.4, -2.2, 2.2, z, 4., 1.8, CT, 9.)
    for s in (-1, 1):   # iceri acik kanatlar
        R = Matrix.Rotation(s * math.radians(74), 3, 'Z'); o = V((s * 6.6, 0, 0)); d = R @ V((-s * 3., 0, 0)); g.kutu((o.x + d.x, o.y + d.y, 5.9), (6., .6, 11.6), PARCA, D_, METAL, R)
        for k in range(0 if g.uzak else 5): g.kutu((o.x + d.x, o.y + d.y, 1.4 + k * 2.3), (6.1, .9, .5), PARCA, kat_renk(D_, .7), METAL, R)


@bina('sur', 7, 11, (0, 0), 4)
def _(g): tasal(g, -10, 10, -1., 1., 1.6, .5, TSK); z = katman(g, -10, 10, -.6, .6, 1.6, 3., AK, (0, 0, 0, 0), False, DK); cati(g, -10, 10, -.6, .6, z, .9, .6, CT, 'besik')


@bina('pagoda', 36, 9, (0, 8), 5)
def _(g):   # bes katli pagoda
    tasal(g, -7, 7, 1, 15, 1.6, .5); basamak(g, 4, .8, 1.6, 4); z = 1.6
    for k in range(5): q = k * .62; z = katman(g, -5 + q, 5 - q, 3 + q, 13 - q, z, 3.3, AK, (3, 3, 3, 3), k == 0, KZ, w=1.1, wb=1.5); (kavis(g, -5 + q, 5 - q, 3 + q, 13 - q, z, 2.6 if k < 4 else 4.2, 2.1, CY, 0., 1.6)); z += .9
    g.boru([(0, 8, z + 2.6), (0, 8, z + 8.)], .16, ALT, 6, METAL); [g.silindir(0, 8, z + 3.8 + i * .7, z + 3.95 + i * .7, .62 - i * .08, ALT, PARCA, 10) for i in range(5)]


@bina('kale', 46, 24, (0, 16), 6)
def _(g):   # Tanzaku kalesi: yuksek egimli tas kaide, dort kademe beyaz kale
    tasal(g, -18, 18, 3, 31, 10., 6., TS); z = 10.
    for k, (w, d, b) in enumerate(((15, 11.6, 4.6), (12, 9.2, 4.2), (9, 7., 3.9), (6, 5., 3.7))):
        z = katman(g, -w, w, 17 - d, 17 + d, z, b, AK, (7 - k, 5 - k, 7 - k, 5 - k), k == 0, DK, w=1.2, wb=1.3, ara=4.)
        g.duz([(-w, 17 - d, z), (w, 17 - d, z), (w, 17 + d, z), (-w, 17 + d, z)], BETON, CY, (0, 0, 1))
        if k < 3: sundurma(g, -w, w, 17 - d, 17 + d, z + .3, 1.5, 2.4, CY, (0, 1, 2, 3))
        if k in (0, 1): cati(g, -3.6, 3.6, 17 - d - 2.4, 17 - d + 2., z - .9, 2.8, .8, CY, 'besik')
    cati(g, -6, 6, 12, 22, z, 5., 2., CY, 'besik'); [g.boru([V((s * 7.4, 17, z + 4.6)), V((s * 7.9, 17, z + 5.8)), V((s * 7.2, 17, z + 6.8))], .3, ALT, 6, METAL) for s in (-1, 1)]
    basamak(g, 6, 2.6, 10., 24, TSK)


def kaburga(g, x, r, b, kal, yat=0., t=0.):   # omurgadan yere inen iki kaburga
    m = 6 if g.uzak else 18
    for s in (-1, 1):
        Y, R = [], []
        for i in range(m):
            f = i / (m - 1); a = math.pi * (.5 - .98 * f); Y.append(V((x + yat * f + 2.2 * math.sin(f * 3 + t), s * (r * math.cos(a * .98) ** .8 if math.cos(a * .98) > 0 else 0.), b * (.5 + .5 * math.sin(a)) * 1.08 - 5.))); R.append(kal * (1. - .55 * f) * (1 + .12 * math.sin(f * 9 + t)))
        boynuz(g, Y, R, KEM, 5 if g.uzak else 10, .12)


def omur(g, P, r):   # omurlar: govde + ust cikinti
    for i, p in enumerate(P):
        p = V(p); d = (V(P[min(i + 1, len(P) - 1)]) - V(P[max(i - 1, 0)])).normalized(); k = r * (1 - .5 * abs(i / (len(P) - 1) - .45)); boynuz(g, [p - d * k * 1., p - d * k * .5, p + d * k * .5, p + d * k * 1.], [k * .8, k * 1.02, k * 1.02, k * .8], KEM, 6 if g.uzak else 10, .1)
        if not g.uzak or i % 2 == 0: boynuz(g, [p, p + V((0, 0, k * 1.5)) + d * k * .3, p + V((0, 0, k * 2.8)) + d * k * .9], [k * .5, k * .34, k * .1], KEM, 5 if g.uzak else 7, .2)


@bina('iskelet', 52, 60, (0, 0), 7)
def _(g):   # dev yaratigin gogus kafesi: yari gomulu, altindan yurunur
    P = [(-56 + i * 7., 3 * math.sin(i * .5), 38 * math.sin(math.pi * (.12 + .72 * i / 16)) ** .8 + 2) for i in range(17)]; omur(g, P, 4.6)
    for i in range(3, 13): x, y, z = P[i]; k = math.sin(math.pi * (i - 1) / 13); kaburga(g, x, 14 + 13 * k, z + 5, 1.9, -5 + i * .6, i * 1.7)


@bina('kafatasi', 34, 26, (0, 0), 8)
def _(g):   # dev kafatasi: goz cukurlari, burun boslugu, ust disler, iki boynuz; cenesi topraga gomulu
    nu, nv = (16, 10) if g.uzak else (72, 46); GZ = [(V((s * .44, -.80, .30)).normalized(), .33, .36) for s in (-1, 1)] + [(V((0, -1., -.12)).normalized(), .17, .2)]; KR_ = {}
    def nk(i, j):
        a = 2 * math.pi * i / nu; e = -math.pi / 2 + math.pi * j / nv; d = V((math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e))); on = max(0, -d.y); r = 1. + .05 * noise.noise(d * 3.1) + .025 * noise.noise(d * 9); kr = 1.
        for c, w_, dr in GZ:
            q = (d - c).length / w_
            if q < 1.35: f = max(0, 1 - q * q); r -= dr * f * (1.6 - .6 * f) if q < 1 else 0; r += .035 * math.exp(-((q - 1.08) / .22) ** 2); kr *= 1 - .88 * (f ** .7 if q < 1 else 0)
        p = V((d.x * r * 13., d.y * r * (15. + 4. * on * (d.z < .1)), d.z * r * 12.)); p.x *= 1 - .28 * max(0, -d.z) * 1.; return p + V((0, 0, 13.)), kr
    N = {(i, j): nk(i, j) for i in range(nu + 1) for j in range(nv + 1)}
    for i in range(nu):
        for j in range(nv):
            q = [N[i, j], N[i + 1, j], N[i + 1, j + 1], N[i, j + 1]]; P = [c[0] for c in q]; ce = sum(P, V((0, 0, 0))) / 4
            if ce.z < -1.5: continue
            g.yuz(P, SIVA, [(i / nu * 9, j / nv * 5), ((i + 1) / nu * 9, j / nv * 5), ((i + 1) / nu * 9, (j + 1) / nv * 5), (i / nu * 9, (j + 1) / nv * 5)], [kat_renk(KEM, c[1] * (.84 + .16 * min(1, max(0, c[0].z / 18)) + .14 * noise.noise(c[0] * .16))) for c in q], ce - V((0, 0, 13)))
    for i in range(13):   # ust disler
        a = math.radians(-62 + i * 124 / 12); x, y = 9.2 * math.sin(a), -13.6 * math.cos(a) - 2.2; L = 4.2 + 2.4 * (i in (3, 9)); boynuz(g, [V((x, y, 5.2)), V((x * 1.02, y * 1.02, 5.2 - L * .55)), V((x, y, 5.2 - L))], [1.05, .8, .12], kat_renk(KEM, 1.06), 4 if g.uzak else 7, .05)
    for s in (-1, 1): m = 5 if g.uzak else 12; boynuz(g, [V((s * (9 + 15 * math.sin(f * 1.7)), 2 + 10 * f, 20 + 15 * f ** 1.4)) for f in [i / (m - 1) for i in range(m)]], [2.6 * (1 - i / (m - 1)) ** .7 + .12 for i in range(m)], kat_renk(KEM, .78), 6 if g.uzak else 10, .16)


@bina('kemik', 30, 34, (0, 0), 9)
def _(g):   # yere saplanmis uzuv: iki uzun kemik + pence parmaklari + devrik omurlar
    for (a, b, r) in ((V((-18, 2, -4)), V((2, -4, 26)), 2.4), (V((-13, 6, -4)), V((5, 1, 25)), 1.8)): P = [a.lerp(b, i / 7) + V((0, 0, 2.2 * math.sin(i / 7 * math.pi))) for i in range(8)]; boynuz(g, P, [r * (1.5 if i in (0, 7) else 1.2 if i in (1, 6) else .85) for i in range(8)], KEM, 6 if g.uzak else 11, .16)
    for i in range(4):
        o = V((4, -2, 25)); y = math.radians(-50 + i * 34); d = V((math.cos(y), math.sin(y), 0)); boynuz(g, [o, o + d * 8 + V((0, 0, 3)), o + d * 15 + V((0, 0, -2)), o + d * 19 + V((0, 0, -10)), o + d * 20 + V((0, 0, -17))], [1.5, 1.1, 1.25, .9, .12], KEM, 5 if g.uzak else 9, .16)
    omur(g, [(-6 + i * 4.6, -20 + 1.6 * i, .8) for i in range(6)], 2.2)


def kaya_kutle(g, rx, ry, rz, c, kes=None, t=0., n=26, m=12, oy=0.):   # yamaca yaslanan kaya kitlesi; kes(x,z): on yuzdeki girinti
    if g.uzak: n, m = 13, 6
    def nk(i, j):
        a = 2 * math.pi * i / n; e = math.pi / 2 * j / m; d = V((math.cos(e) ** .55 * math.sin(a), -math.cos(e) ** .55 * math.cos(a), math.sin(e) ** .8)); q = V((d.x * 2.2 + t, d.y * 2.2, d.z * 2.4)); r = 1 + .2 * noise.noise(q) + .09 * noise.noise(q * 2.7); kb = .05 * round(noise.noise(q * 1.6) * 4); p = V((d.x * rx * (r + kb), d.y * ry * (r + kb) + oy, d.z * rz * (1 + .22 * noise.noise(q * 1.3)) - 1.2))
        if kes and p.y < oy: p.y = max(p.y, kes(p.x, p.z))
        return p
    N = [[nk(i % n, j) for j in range(m + 1)] for i in range(n + 1)]
    for i in range(n):
        for j in range(m):
            P = [N[i][j], N[i + 1][j], N[i + 1][j + 1], N[i][j + 1]]; ce = sum(P, V((0, 0, 0))) / 4; nn = (P[1] - P[0]).cross(P[3] - P[0]); nn = nn if nn.length > 1e-5 else (P[2] - P[1]).cross(P[3] - P[1]); nn = nn if nn.dot(ce - V((0, oy, rz * .3))) > 0 else -nn; nn = nn.normalized() if nn.length > 1e-6 else V((0, 0, 1)); k = .72 + .34 * max(0, nn.z); g.duz(P, SIVA, [kat_renk(c, k * (.92 + .22 * noise.noise(p * .13))) for p in P], nn)


def kaya_yan(g, x, y, r, b, c, t):   # dagin omuz kayasi
    n, m = (8, 5) if g.uzak else (18, 10)
    def nk(i, j): a = 2 * math.pi * (i % n) / n; e = math.pi / 2 * j / m; d = V((math.cos(e) ** .6 * math.sin(a), -math.cos(e) ** .6 * math.cos(a), math.sin(e) ** .85)); q = d * 2.1 + V((t * 3, 0, 0)); k = 1 + .24 * noise.noise(q) + .1 * noise.noise(q * 2.6) + .05 * round(noise.noise(q * 1.6) * 4); return V((x + d.x * r * k, y + d.y * r * k, d.z * b * (1 + .2 * noise.noise(q)) - 1.5))
    N = [[nk(i, j) for j in range(m + 1)] for i in range(n + 1)]
    for i in range(n):
        for j in range(m): P = [N[i][j], N[i + 1][j], N[i + 1][j + 1], N[i][j + 1]]; ce = sum(P, V((0, 0, 0))) / 4; nn = (P[1] - P[0]).cross(P[3] - P[0]); nn = nn if nn.length > 1e-5 else (P[2] - P[1]).cross(P[3] - P[1]); nn = nn if nn.dot(ce - V((x, y, b * .3))) > 0 else -nn; nn = nn.normalized() if nn.length > 1e-6 else V((0, 0, 1)); k = .72 + .34 * max(0, nn.z); g.duz(P, SIVA, [kat_renk(c, k * (.92 + .24 * noise.noise(p * .13))) for p in P], nn)


@bina('yilan_kapi', 17, 20, (0, 8), 10)
def _(g):   # yeralti siginagi: kayaya oyulmus karanlik kapi; iki yaninda agzi acik tas yilan
    kaya_kutle(g, 19, 13, 14, KAYR, lambda x, z: -2.2 if abs(x) < 8.6 and z < 10 else -99, 3., oy=9.); P = TSK
    g.duz([(-2.6, -2.35, -.2), (2.6, -2.35, -.2), (2.6, -2.35, 6.4), (-2.6, -2.35, 6.4)], PARCA, (.02, .02, .03), (0, -1, 0)); [g.kutu((s * 3.2, -2.7, 3.3), (1.3, 1.5, 7.), BETON, P) for s in (-1, 1)]; g.kutu((0, -2.8, 7.2), (9., 1.9, 1.3), BETON, P); g.kutu((0, -3., 8.2), (6.4, 1.6, .9), BETON, kat_renk(P, .9)); [g.kutu((0, -3.6 - k * 1., -.1 - k * .12), (7.4, 1.1, .5), BETON, P) for k in range(3)]
    Y_ = h('#7e8478')
    for s in (-1, 1):
        m = 8 if g.uzak else 20; F = [i / (m - 1) for i in range(m)]; boynuz(g, [V((s * (6.4 + 1.5 * math.sin(f * 7.5)), -3.4 - 2.2 * math.cos(f * 7.5) * (1 - f * .6) - 1.5 * f, -.6 + 9.2 * f)) for f in F], [1.35 - .45 * f for f in F], Y_, 6 if g.uzak else 11, .05)
        o = V((s * 8., -4.9, 8.9)); boynuz(g, [o + V((0, .8, 0)), o + V((0, -.4, .7)), o + V((0, -2.2, .9)), o + V((0, -4., .4)), o + V((0, -4.8, .1))], [1., 1.75, 1.6, .95, .3], Y_, 6 if g.uzak else 11, .04); boynuz(g, [o + V((0, .4, -.5)), o + V((0, -1.6, -1.6)), o + V((0, -3.6, -2.2))], [1., 1.05, .35], kat_renk(Y_, .85), 6 if g.uzak else 10, .04)
        if not g.uzak:
            for e in (-1, 1): boynuz(g, [o + V((e * .55, -3.9, 0)), o + V((e * .55, -4., -.9)), o + V((e * .55, -3.8, -1.7))], [.2, .15, .03], KEM, 6); g.kutu(tuple(o + V((e * 1.35, -1.6, 1.2))), (.35, .7, .4), PARCA, h('#d8b13c'), ISIK)


@bina('yelpaze_kapi', 18, 22, (0, 8), 11)
def _(g):   # yelpaze armali eski klan siginagi: kaya icinde tas yapi, basamak, ustte buyuk arma
    kaya_kutle(g, 23, 14, 15, h('#86796a'), lambda x, z: -3. if abs(x) < 11 else -99, 8., oy=10.); C_ = h('#78746c'); g.kutu((0, -2.6, 5.6), (21., 2., 12.4), BETON, C_); [g.kutu((s * 9.6, -4., 6.4), (2.4, 2.2, 14.), BETON, kat_renk(C_, .86)) for s in (-1, 1)]; g.kutu((0, -4., 12.6), (23., 2.8, 1.6), BETON, kat_renk(C_, .8))
    g.kutu((0, -3.7, 3.), (4.2, .3, 6.2), PARCA, (.03, .03, .04)); [g.kutu((s * 2.6, -4., 3.2), (1., .9, 6.8), BETON, kat_renk(C_, .74)) for s in (-1, 1)]; g.kutu((0, -4., 6.9), (6.6, 1., .9), BETON, kat_renk(C_, .74)); [g.kutu((0, -4.6 - k * .9, -.1 - k * .1), (8., 1., .5), BETON, C_) for k in range(4)]
    n = 24; R_ = 1.7; o = V((0, -5.5, 10.))
    for i in range(n):   # arma: ust yari kirmizi, alt yari beyaz, sap
        a, b = math.pi * 2 * i / n, math.pi * 2 * (i + 1) / n; m = math.sin((a + b) / 2); g.yuz([o, o + V((math.cos(a) * R_, 0, math.sin(a) * R_)), o + V((math.cos(b) * R_, 0, math.sin(b) * R_))], PARCA, g.at(DUZ, 0, 0, 1, 1)[:3], h('#b4342c') if m > 0 else h('#e8e2d4'), V((0, -1, 0)))
    g.kutu((0, -5.48, 7.9), (.5, .14, 1.2), PARCA, h('#e8e2d4'), DUZ); [(g.silindir(s * 6.6, -5.6, 0, 1.6, .5, kat_renk(C_, .8), BETON, 8), g.kutu((s * 6.6, -5.6, 2.1), (.6, .6, .9), PARCA, h('#f0a840'), ISIK)) for s in (-1, 1)]


@bina('aka_dag', 62, 60, (0, 20), 13)
def _(g):   # muhurlu magaranin dagi: kapi modeli onundeki oyuga oturur (kapi 33 m en, 17 m boy)
    C_ = h('#7d5a52'); kaya_kutle(g, 58, 36, 50, C_, lambda x, z: 4.5 if abs(x) < 16.5 and z < 17.5 else -99, 5., 40 if not g.uzak else 13, 20, oy=26.)
    for x, y, rx, rz, t in ((-27, 2, 15, 25, 1.), (29, 1, 16, 21, 2.), (-44, 14, 17, 33, 3.), (46, 15, 18, 30, 4.), (-20, -9, 5.5, 6, 6.), (22, -10, 6, 5, 7.)):
        kaya_yan(g, x, y, rx, rz, kat_renk(C_, .92 + .05 * math.sin(t * 5)), t)


# Kaplumbağa Ada burada değil: ada_govde.py -> ada_doku.py -> ada.py (2026-12-23)
