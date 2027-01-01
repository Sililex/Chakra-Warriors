"""Chunin sinavi 2. asama bolgelerinin yapilari. Suna = Ma no Sabaku (Demon Desert, Shippuden 394-399): col ortasinda ince, cok yuksek kule;
cepecevre kalin, ustu yuvarlak sur; numarali kapilar; zehirli kaktusler. Takim ve dokular suna2 (yeni doku yok). On yuz -Y."""
import sys, os; U = os.path.dirname(os.path.abspath(__file__)); UB = os.path.dirname(U); sys.path[:0] = [os.path.join(UB, "suna2")]
import kit; kit.TEX = os.path.join(UB, "suna2", "tex")
from govde import *
import govde
B_ONCE = set(B); SN = {}
TASY, TASK, KUMR = h('#b7a583'), h('#8f8166'), h('#cbb488')


def yaz_(fn):   # suna2 kayit duzeni; adlari ayri tut
    return fn


def kat(g, y, r0, r1, z0, z1, c, pen=0, kapi=False, n=24):   # yukari daralan tambur: pencereli duz govde + egimli etek
    e = min(2.2, (z1 - z0) * .3)
    don(g, 0, y, [(r0 + .55, z0), (r0 + .2, z0 + e * .5), (r0, z0 + e)], kat_renk(c, .94), n)
    if kapi: tambur(g, y, r0 + .02, z0, e, c, 0, kapi=True, n=n)
    tambur(g, y, r0 if not kapi else r0 + .02, z0 + e, (z1 - z0) - e, c, pen, None, n=n) if pen else don(g, 0, y, [(r0, z0 + e), (r1, z1)], c, n)


@bina('col_kule', 74, 14, (0, 13), None, 21)
def _(g):   # orta kule: genis ayak, dort kez daralan ince govde, gozlem katlari, tepede cam odali fener
    y, c = 13., HARDAL; Z = [(0.35, 9., 11.6), (10.2, 25., 7.6), (26.2, 43., 6.1), (44.2, 57., 4.8)]
    P = daire(11.6, 32, yb=y); temel(g, P); tambur(g, y, 11.6, .35, 8.4, c, 14, 4.6, True, n=32, pb=1.); bant(g, 0, y, 8.75, 11.6, .9, kat_renk(c, .88), .55, 32)
    doseme(g, daire(11.6, 32, yb=y), 9.7, CATIZ); korkuluk(g, daire(11.6, 32, yb=y), 9.6, c, .9, .4)
    for a in range(8):   # ayagi tutan payandalar
        t = a * math.pi / 4 + math.pi / 8; d = V((math.sin(t), -math.cos(t), 0)); q = V((0, y, 0)) + d * 12.4
        if g.kal(q.x, q.y, 4): g.kutu((q.x, q.y, 3.4), (1.7, 2.6, 6.8), SIVA, kat_renk(c, .9), R=Matrix.Rotation(t, 3, 'Z')); g.kutu((q.x, q.y, 7.), (2., 2.9, .5), BETON, GRI, R=Matrix.Rotation(t, 3, 'Z'))
    for k, (z0, z1, r) in enumerate(Z[1:]):
        pn = (12, 10, 8)[k]; m = int((z1 - z0) / 3.8)
        for j in range(m):
            h0, h1 = z0 + (z1 - z0) * j / m, z0 + (z1 - z0) * (j + 1) / m; tambur(g, y, r, h0, h1 - h0, kat_renk(c, 1 + .035 * (j % 2)), pn if j % 2 == (k % 2) else 0, 1.3, n=26, pb=.85)
        halka_yol(g, 0, y, z1, r, 2.1, kat_renk(c, .86), 26, True); omuz(g, 0, y, z1, r + .1, (6.1, 4.8, 3.6)[k] + .05, 1.25, kat_renk(c, .95), 26)
        for a in range(6): X, Y = cev(a * math.pi / 3 + .3 * k, r + .15, y); g.kutu((X, Y, (z0 + z1) / 2), (.7, .7, z1 - z0 - .6), SIVA, kat_renk(c, .9), R=Matrix.Rotation(a * math.pi / 3 + .3 * k, 3, 'Z'))
    bayrakli(g, y, 6.1, -.5, 42., 3.2, 9.); bayrakli(g, y, 6.1, .55, 42., 3.2, 9., KIRMK, None); borulu(g, y, 7.6, 1.5, 10., 24.); borulu(g, y, 6.1, 1.9, 27., 42.)
    tambur(g, y, 3.6, 58.2, 3.2, c, 0, n=20); don(g, 0, y, [(3.6, 61.4), (5.2, 62.3), (5.6, 63.), (5.6, 63.9), (4.6, 64.)], kat_renk(c, .93), 24)   # sinav gozlem odasi: cepecevre cam
    tambur(g, y, 4.5, 64., 3., c, 12, 1.4, n=24, pb=1.5); don(g, 0, y, [(4.4, 67.), (6.4, 67.2), (6.4, 67.8), (4.2, 68.4), (3., 70.2), (0., 71.4)], KIRMK, 24, PARCA if False else SIVA); g.boru([(0, y, 71.2), (0, y, 72.4), (0, y, 76.5)], .22, METAL if False else GRI, 8, DUZ, BETON, .05)
    g.kutu((0, .7, 2.6), (6.4, 2.6, 5.2), SIVA, kat_renk(c, .92)); g.kutu((0, .6, 5.4), (7., 3.1, .5), BETON, GRI)
    for s_ in (-1, 1): g.kutu((s_ * 1.15, -.66, 1.95), (2.2, .18, 3.7), PARCA, h('#6a4a34'), KAPI); g.kutu((s_ * 2.62, -.72, 2.2), (.55, .5, 4.4), BETON, GRI)
    g.kutu((0, -.72, 4.15), (5.8, .5, .6), BETON, GRI); tente(g, 0, -.6, 5.6, 6.4, 2.6, KIRM, .7); feneri(g, 2.62, -1., 3.2); feneri(g, -2.62, -1., 3.2); levha(g, 0, 1.3, 7.2, 2., RUZGAR)


def sur_kesit(g, L, c, n=1):   # 26 m yay parcasi: egik kalin govde, ustu yuvarlak yurume yolu, iki yanda alcak siper
    pr = [(-4.6, -3.), (-3.9, 2.), (-3.3, 9.6), (-3.75, 10.), (-3.75, 11.3), (-3.05, 11.35), (-3.05, 10.5), (3.05, 10.5), (3.05, 11.35), (3.75, 11.3), (3.75, 10.), (3.3, 9.6), (3.9, 2.), (4.6, -3.)]
    m = 1 if g.uzak else 4
    for i in range(m):
        x0, x1 = -L / 2 + L * i / m, -L / 2 + L * (i + 1) / m
        for a, b in zip(pr, pr[1:]):
            N = V((0, (b[1] - a[1]), -(b[0] - a[0]))) * -1; Q = [(x0, a[0], a[1]), (x1, a[0], a[1]), (x1, b[0], b[1]), (x0, b[0], b[1])]; ce = V((0, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2)); N = N if N.dot(ce - V((0, 0, 6.))) > 0 or abs(a[1] - 10.5) < .1 else -N
            if abs(a[1] - 10.5) < .06 and abs(b[1] - 10.5) < .06: N = V((0, 0, 1))
            g.duz(Q, BETON if a[1] > 9.8 else SIVA, [kat_renk(c, (.74 if p[2] < 0 else .9 if p[2] < 6 else 1.) * (.95 + .1 * noise.noise(V((p[0] * .2 + g.t, p[1], p[2] * .3))))) for p in Q], N)


@bina('col_sur', 12, 13.5, (0, 0), None, 22)
def _(g):
    c = TASY; sur_kesit(g, 26.6, c)
    for s in (-1, 1): g.kutu((-13.3 * 0 + 0, s * 4.1, 4.), (2.6, 1.8, 9.), SIVA, kat_renk(c, .88)); g.kutu((0, s * 4.1, 8.8), (3., 2.1, .6), BETON, GRI)
    for x in (-8.8, -4.4, 4.4, 8.8): [g.kutu((x, s * 3.4, 11.7), (1.5, .8, .8), SIVA, kat_renk(c, .95)) for s in (-1, 1)]
    for x in (-6.6, 6.6): g.kutu((x, -3.75, 5.6), (.5, .3, 1.5), PARCA, h('#4a3c30'), KARA)


@bina('col_kapi', 22, 13, (0, 0), None, 23)
def _(g):   # numarali sinav kapisi: iki yuvarlak burc, aralarinda koprulu gecit, demir parmaklik yukari cekili
    c = TASY
    for s in (-1, 1):
        P = daire(5., 24, x=s * 9.4, yb=0); temel(g, P, c); tambur(g, 0, 5., .35, 12.4, c, 6, 7.4, x=s * 9.4); bant(g, s * 9.4, 0, 12.7, 5., .7, kat_renk(c, .86), .5, 24); tambur(g, 0, 4.7, 13.4, 3.2, c, 8, 1.3, x=s * 9.4); don(g, s * 9.4, 0, [(4.6, 16.6), (5.9, 16.8), (5.9, 17.4), (3.6, 18.6), (0., 20.4)], KIRMK, 24); g.boru([(s * 9.4, 0, 20.2), (s * 9.4, 0, 22.6)], .1, AHSK, 5)
        sancak(g, s * 9.4, -5.05, 11.6, 2.6, 6.2, KIRM, RUZGAR if s < 0 else None)
    g.kutu((0, 0, 10.4), (9.8, 5.6, 3.2), SIVA, c); g.kutu((0, 0, 12.2), (10., 6.4, .5), BETON, GRI); [g.kutu((0, s * 2.9, 12.9), (9.6, .5, 1.), SIVA, kat_renk(c, .95)) for s in (-1, 1)]
    for i in range(0 if g.uzak else 9): g.boru([(-4.2 + i * 1.05, -2., 6.9), (-4.2 + i * 1.05, -2., 9.)], .11, h('#4b4644'), 6, METAL)
    [g.boru([(-4.5, -2., z), (4.5, -2., z)], .1, h('#4b4644'), 6, METAL) for z in (7.4, 8.4)]; levha(g, 0, -2.84, 10.5, 2.3, RUZGAR); [feneri(g, s * 3.8, -2.9, 9.) for s in (-1, 1)]


def dal(g, Y, R, c, dil=10, diken=None, boy=.4):   # yivli kaktus govdesi: enine kesit yildiz, dikenler yiv sirtinda
    n = dil * 2 if not g.uzak else dil; H = []
    for i, p in enumerate(Y):
        d = (Y[min(i + 1, len(Y) - 1)] - Y[max(i - 1, 0)]).normalized(); s = d.cross(V((0, 1, .02))); s = s.normalized() if s.length > .1 else V((1, 0, 0)); t = d.cross(s)
        H.append([p + (s * math.cos(6.2832 * k / n) + t * math.sin(6.2832 * k / n)) * R[i] * (1. if k % 2 == 0 or g.uzak else .8) for k in range(n)])
    for i in range(len(Y) - 1):
        for k in range(n):
            Q = [H[i][k], H[i][(k + 1) % n], H[i + 1][(k + 1) % n], H[i + 1][k]]; ce = sum(Q, V((0, 0, 0))) / 4; o = (Y[i] + Y[i + 1]) / 2; q = [k, (k + 1) % n, (k + 1) % n, k]; v = i / (len(Y) - 1)
            g.duz(Q, PARCA if False else BETON, [kat_renk(c, (1.12 if e % 2 == 0 else .66) * (.72 + .4 * v)) for e in q], ce - o)
    g.duz(H[-1], BETON, kat_renk(c, 1.1), (Y[-1] - Y[-2]))
    if diken and not g.uzak and not g.kati:
        for i in range(1, len(Y) - 1):
            for k in range(i % 2 * 2, n, 4):
                p = H[i][k]; o = (p - Y[i]).normalized(); w = o.cross(V((0, 0, 1))) * .035; g.duz([p - w, p + w, p + o * boy + V((0, 0, boy * .25))], BETON, diken, o.cross(w).normalized()); g.duz([p + w, p - w, p + o * boy + V((0, 0, boy * .25))], BETON, diken, -o.cross(w).normalized())


def egri(P, m): return [((1 - t) ** 2 * P[0] + 2 * t * (1 - t) * P[1] + t * t * P[2]) for t in (i / m for i in range(m + 1))]


def cicek(g, p, r, c):   # zehirli cicek: iki sira sivri tac yapragi, sari gobek
    for k in range(9 if not g.uzak else 0):
        a = k * .6981; d = V((math.cos(a), math.sin(a), .75 if k % 2 else .35)); s = V((-math.sin(a), math.cos(a), 0)) * r * .3
        for z in (1, -1): g.duz([p, p + d * r * .55 + s, p + d * r, p + d * r * .55 - s], BETON, kat_renk(c, .85 + .3 * (k % 2)), V((0, 0, z)))
    g.silindir(p.x, p.y, p.z, p.z + r * .3, r * .22, h('#e8c33a'), BETON, 6)


MOR, YESIL, ZEHIR, DIKEN, CIC = h('#6d4f86'), h('#5d7d4a'), h('#8a9a3c'), h('#efe6c8'), h('#d2367a')


@bina('kaktus_a', 9, 2, (0, 0), None, 24)
def _(g):   # kollu dev kaktus: govde yesil, uclari zehir moru
    dal(g, [V((.12 * math.sin(i * .7), 0, -.6 + i * .95)) for i in range(10)], [.62, .74, .8, .82, .8, .78, .74, .66, .5, .2], YESIL, 10, DIKEN)
    for s, z0, l, b in ((1, 3.1, 1.9, 3.1), (-1, 4.2, 1.6, 2.4)):
        Y = egri([V((s * .6, 0, z0)), V((s * (l + .5), 0, z0 - .1)), V((s * l, .1, z0 + 1.3))], 4) + [V((s * l, .1, z0 + 1.3 + b * t)) for t in (.35, .7, .92, 1.)]; dal(g, Y, [.4, .44, .46, .48, .5, .5, .44, .3, .1], kat_renk(YESIL, .96), 8, DIKEN, .34); cicek(g, V((s * l, .1, z0 + 1.3 + b)), .55, CIC)
    cicek(g, V((.05, 0, 7.95)), .8, CIC); cicek(g, V((.5, -.6, 5.6)), .42, CIC)


@bina('kaktus_b', 3, 3, (0, 0), None, 25)
def _(g):   # fici kaktus obegi: sismis mor govdeler, tepede cicek tacı
    for x, y, r, c in ((0, 0, 1.25, MOR), (1.75, .5, .85, kat_renk(MOR, .9)), (-1.4, .8, .75, YESIL), (.5, -1.5, .62, kat_renk(MOR, 1.1)), (-1., -1.1, .45, YESIL)):
        dal(g, [V((x, y, -.3 + r * 1.75 * i / 7)) for i in range(8)], [r * q for q in (.6, .88, 1., 1.02, .98, .84, .56, .16)], c, 12, DIKEN, .3); cicek(g, V((x, y, -.3 + r * 1.72)), r * .55, CIC if r > .7 else ZEHIR)


@bina('kaktus_c', 5, 3, (0, 0), None, 26)
def _(g):   # yassi disk kaktus: ust uste binen etli diskler, kenarlari dikenli
    R = random.Random(7) if 'random' in globals() else g.r
    def disk(p, d, r, k, c):
        s = V((d.y, -d.x, 0)); s = s.normalized() if s.length > .05 else V((1, 0, 0)); n = d.cross(s).normalized(); m = 7 if g.uzak else 14; C = p + d * r; K = [C + (s * math.sin(6.2832 * i / m) * .78 - d * math.cos(6.2832 * i / m)) * r for i in range(m)]
        for z in (1, -1):
            o = C + n * z * r * .2
            for i in range(m): g.duz([K[i], K[(i + 1) % m], o], BETON, [kat_renk(c, .8), kat_renk(c, .8), kat_renk(c, 1.12)], n * z)
        for i in range(2, m - 1):
            if not g.uzak and not g.kati: q = (K[i] - C).normalized(); [g.duz([K[i] - n * .03 * z, K[i] + n * .03 * z, K[i] + q * .3], BETON, DIKEN, s * z) for z in (1, -1)]
        if k < 3:
            for j in range(3 if k == 0 else 2): a = (j - (1 if k == 0 else .5)) * 1.05 + g.r.uniform(-.2, .2); e = (d * math.cos(a) + s * math.sin(a) + n * g.r.uniform(-.45, .45)).normalized(); e = V((e.x, e.y, abs(e.z) + .25)).normalized(); disk(C + e * r * .85, e, r * g.r.uniform(.72, .86), k + 1, kat_renk(c, g.r.uniform(.92, 1.08)))
        elif g.r.random() < .5: cicek(g, C + d * r, r * .6, CIC)
    disk(V((0, 0, -.2)), V((.05, 0, 1)).normalized(), .95, 0, kat_renk(YESIL, 1.08)); disk(V((1.5, .7, -.2)), V((.35, .1, 1)).normalized(), .7, 1, YESIL)


B = {k: v for k, v in B.items() if k not in B_ONCE}
