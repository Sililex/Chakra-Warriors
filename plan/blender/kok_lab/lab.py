"""Kok'un terk edilmis laboratuvari (2026-12-31 kullanici: "3d guzel bisey modelle, calismasini sagla").
Kaynak: Orochimaru'nun Kok icin Shodai hucreleriyle yaptigi 60 denekli deney (cam tupler, tek kurtulan). Ozgun yerlesim: koridor, tuplu tonoz salon,
sagda ameliyathane, solda arsiv, dipte tupu catlatip tavana tirmanmis agac. x yan, y derinlik, z yukari; oyundaki noktalarla ayni."""
import sys, os, math; U = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [U, os.path.join(os.path.dirname(U), 'siginak')]
import siginak as S
from siginak import *
import bpy
DUVAR = [h(q) for q in ('#7f8580', '#8b908a', '#737a77', '#868478')]; ZEM = [h(q) for q in ('#5f6461', '#6a6f6b', '#565c5a')]
DEMIR_, DEMIRK, PAS, PASK = h('#6b7272'), h('#3f4647'), h('#8a5435'), h('#5e3a28'); ODUN, ODUNK, ODUNA = h('#6d523a'), h('#4a3728'), h('#8a6b4b'); KAGIT, KIRMIZI, PIRINC = h('#d9cda8'), h('#8f2a22'), h('#a5803f')
CAMM, SIVI = 6, 7   # kendi malzemesi olan ayri aglar
TUP = [(s * 9.7, y) for y in (18.6, 22., 31., 34.8, 38.6, 42.4) for s in (-1, 1)]; DOLU = {(-9.7, 22.), (9.7, 31.), (-9.7, 38.6), (9.7, 42.4), (9.7, 18.6)}


def hava_(X, Y, Z):
    f = lambda w, z0: np.where(Z < z0, np.abs(X) - w, np.hypot(X, Z - z0) - w)
    A = np.maximum(f(2.3, 2.3), np.abs(Y - 8.) - 8.6)                                                                   # koridor
    t = np.where(Z < 4., np.abs(X) - 13., (np.hypot(X / 13., np.maximum(Z - 4., 0) / 7.) - 1) * 7.); A = np.minimum(A, np.maximum(t, np.abs(Y - 32.) - 16.6))   # tonoz salon
    d = np.hypot(X, Y - 49.5); A = np.minimum(A, np.where(Z < 5.5, d - 8.4, np.hypot(d, (Z - 5.5) * 1.35) - 8.4))      # dip: agacin odasi
    for s in (-1, 1):
        q = K.kutu(X, Y, Z, (s * 20.5, 26.6, 1.8), (6., 5., 2.9), .3); k = np.where(Z < 2.1, np.abs(Y - 26.6) - 1.7, np.hypot(Y - 26.6, Z - 2.1) - 1.7); A = np.minimum(A, np.minimum(q, np.maximum(k, np.abs(X * s - 14.) - 2.2)))
    return A


def ic_f(X, Y, Z):
    d = -hava_(X, Y, Z); s = Z / 1.25; s = np.abs(s - np.round(s)) * 1.25; ust = np.clip((Z - .3) * 3, 0, 1); n = gur(X * .5, Y * .5, Z * .5)
    k = np.clip(n - .42, 0, .25) * 1.6   # dokulmus siva cepleri
    return np.minimum(d + (.09 * np.clip(.07 - s, 0, .07) / .07 + k) * ust, Z)


def ic_renk(P, N, G):
    x, y, z = P.T; i = np.floor(z / 1.25).astype(int); a = np.where(np.abs(N[:, 0]) > np.abs(N[:, 1]), y, x); j = np.floor(a / 2.5 + (i % 2) * .5).astype(int); T = np.array([c[:3] for c in DUVAR])
    c = T[(i * 7 + j * 3) % 4]; ak = np.clip((gur(a * 1.1, x * .1, z * .10 + 7) - .12) * 2.6, 0, 1) * np.clip(1.1 - z * .03, .3, 1); c = c * (1 - .5 * ak)[:, None] + np.array(PASK[:3]) * (.28 * ak)[:, None]
    yos = np.clip((gur(x * .3, y * .3, z * .3 + 3) - .15) * 2.4, 0, 1) * np.clip(1.6 - z * .6, 0, 1); c = c * (1 - .6 * yos)[:, None] + np.array(h('#46543a')[:3]) * (.6 * yos)[:, None]
    zem = (N[:, 2] > .7) & (z < .3); q = np.array([w[:3] for w in ZEM])[(np.floor(x / 2.2).astype(int) * 5 + np.floor(y / 2.2).astype(int) * 3) % 3]; der = np.minimum(np.abs(x / 2.2 - np.round(x / 2.2)), np.abs(y / 2.2 - np.round(y / 2.2)))
    q = q * np.where(der < .03, .55, 1.)[:, None]; g2 = np.clip((gur(x * .35, y * .35, 2.) - .1) * 2, 0, 1)[:, None]; q = q * (1 - .45 * g2); c = np.where(zem[:, None], q, c); return c * (.42 + .70 * G)[:, None]


def egri(P, n=6):   # catmull-rom
    P = [V(p) for p in P]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; o = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for k in range(n): t = k / n; o.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return o + [P[-2]]


def kok(g, P, r0, r1=.03, c=None, n=8, buk=.12, dal=2):   # kurumus Mokuton koku: incelen, yumrulu, ucundan catallanan
    if g.kati and r0 < .3: return
    Q = egri(P); r = g.r; f = r.uniform(0, 9); c = c or r.choice([ODUN, ODUNK, ODUNA, ODUN]); m = len(Q) - 1
    Q = [q + V((noise.noise(q * .9 + V((f, 0, 0))), noise.noise(q * .9 + V((0, f, 0))), .5 * noise.noise(q * .9 + V((0, 0, f))))) * buk * min(1, i / 2) for i, q in enumerate(Q)]
    R = [(r0 + (r1 - r0) * (i / m) ** .85) * (1 + .16 * noise.noise(Q[i] * 1.7)) for i in range(m + 1)]
    for i in range(m): g.boru([Q[i], Q[i + 1]], R[i], kat_renk(c, r.uniform(.82, 1.1)), n, AHSAP, PARCA, R[i + 1])
    if g.kati: return
    for k in range(dal):
        i = r.randint(m // 3, m - 1); d = (Q[i + 1] - Q[i]).normalized(); y = V((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.3, .4))); L = r.uniform(.6, 1.6) * (1 + r0 * 2); p = Q[i]
        kok(g, [p, p + d * L * .5 + y * L * .3, p + d * L * .8 + y * L * .9], R[i] * .55, .015, c, 5, .06, 0)


def yakin(P, r=.25): return P


def yaprak(g, p, n=5, b=.16):   # hala canli tek tuk filiz
    if g.kati: return
    for _ in range(n):
        a = g.r.uniform(0, math.tau); d = V((math.cos(a), math.sin(a), g.r.uniform(.1, .9))).normalized(); s = V((-d.y, d.x, 0)).normalized() * b * .45; q = V(p); c = kat_renk(h('#6f9a45'), g.r.uniform(.7, 1.25)); L = b * g.r.uniform(1.1, 1.9)
        for y in (1, -1): g.duz([q, q + d * L * .5 + s, q + d * L, q + d * L * .5 - s], BETON, c, (0, 0, y))


def tup(G, x, y, dolu, no=0, k=1., yon=0., dis=False):   # deney tupu: kademeli taban, cam govde, kapak, borular
    g, cm, sv = G; r = 1.02 * k; H = 3.5 * k; z0 = .62 * k
    g.boru([(x, y, 0), (x, y, .3 * k)], r * 1.42, DEMIRK, 20, METAL, PARCA, r * 1.36, True); g.boru([(x, y, .3 * k), (x, y, z0)], r * 1.2, DEMIR_, 20, METAL, PARCA, r * 1.12, True)
    g.boru([(x, y, z0 + H), (x, y, z0 + H + .34 * k)], r * 1.12, DEMIR_, 20, METAL, PARCA, r * 1.2, True); g.boru([(x, y, z0 + H + .34 * k), (x, y, z0 + H + .8 * k)], r * .95, DEMIRK, 16, METAL, PARCA, r * .5, True)
    if g.kati: g.boru([(x, y, z0), (x, y, z0 + H)], r, DEMIR_, 12, METAL); return
    for i in range(12): a = i * math.tau / 12; g.kutu((x + r * 1.3 * math.cos(a), y + r * 1.3 * math.sin(a), .34 * k), (.11, .11, .1), PARCA, PAS, METAL, Matrix.Rotation(a, 3, 'Z'))
    for i in range(4): a = i * math.tau / 4 + .78; g.boru([(x + r * 1.1 * math.cos(a), y + r * 1.1 * math.sin(a), z0), (x + r * 1.1 * math.cos(a), y + r * 1.1 * math.sin(a), z0 + H)], .055 * k, PAS, 7, METAL)   # dikmeler
    s = 1 if x > 0 else -1; U_ = [(x, y, z0 + H + .7 * k), (x, y, z0 + H + 1.3 * k), (x + s * 1.2, y, z0 + H + 1.6 * k), (x + s * 3., y, z0 + H + 1.5 * k)]
    g.boru(egri([U_[0], U_[1], (x + s * .35, y, z0 + H + 1.5 * k)] if dis else U_, 5), .17 * k, PAS, 9, METAL)   # disaridakinin borusu kopmus
    a = math.pi if x > 0 else 0; g.kutu((x + (r * 1.24) * math.cos(a), y, .5 * k), (.05, .62, .26), PARCA, PIRINC, METAL)   # denek levhasi
    n = 28; C = lambda i, z, q=r: (x + q * math.cos(math.tau * i / n), y + q * math.sin(math.tau * i / n), z); cc = (.55, .78, .72, 1)
    if dolu:
        for i in range(n): cm.yuz([C(i, z0), C(i + 1, z0), C(i + 1, z0 + H), C(i, z0 + H)], PARCA, cm.at(DUZ), cc, C(i + .5, 0, 1) and (math.cos(math.tau * (i + .5) / n), math.sin(math.tau * (i + .5) / n), 0))
        sv.boru([(x, y, z0 + .02), (x, y, z0 + H * .86)], r * .93, (.30, .85, .55), 24, DUZ, PARCA, None, True)
        for i in range(16): t = g.r.random(); a = g.r.uniform(0, 6.28); q = r * .985; sv.kutu((x + q * math.cos(a), y + q * math.sin(a), z0 + .1 + t * H * .75), (.05, .05, .05 + .05 * g.r.random()), PARCA, (.7, 1., .85), DUZ, Matrix.Rotation(a, 3, 'Z'))
        for i in range(5): a = i * 1.256; kok(sv, [(x + .1 * math.cos(a), y + .1 * math.sin(a), z0 + H * .84), (x + r * .955 * math.cos(a + .4), y + r * .955 * math.sin(a + .4), z0 + H * .5), (x + r * .955 * math.cos(a + 1.), y + r * .955 * math.sin(a + 1.), z0 + .3)], .07 * k, .03, (.05, .16, .09), 5, .0, 0)
    else:
        f = g.r.uniform(0, 50); hh = [max(.18, .95 + 1.0 * noise.noise(V((i * .55 + f, 0, 0))) + (.55 if i % 2 else -.15)) * k for i in range(n)]; hh.append(hh[0]); ust = [max(.08, .45 + .7 * noise.noise(V((i * .7 + f, 3, 0))) + (.3 if i % 2 else 0)) * k for i in range(n)]; ust.append(ust[0])
        for i in range(n):
            N_ = (math.cos(math.tau * (i + .5) / n), math.sin(math.tau * (i + .5) / n), 0); cm.yuz([C(i, z0), C(i + 1, z0), C(i + 1, z0 + hh[i + 1]), C(i, z0 + hh[i])], PARCA, cm.at(DUZ), cc, N_); cm.yuz([C(i, z0 + H - ust[i]), C(i + 1, z0 + H - ust[i + 1]), C(i + 1, z0 + H), C(i, z0 + H)], PARCA, cm.at(DUZ), cc, N_)
        for i in range(16):   # yere sacilmis cam
            a = yon + g.r.uniform(-1.2, 1.2); q = g.r.uniform(1.5, 3.2) * k; p = V((x + q * math.cos(a), y + q * math.sin(a), .03)); b = g.r.uniform(.1, .34); t = [p + V((b * math.cos(w), b * math.sin(w), .02 + .05 * g.r.random())) for w in (g.r.uniform(0, 2), g.r.uniform(2.2, 4), g.r.uniform(4.2, 6))]; cm.yuz(t, PARCA, cm.at(DUZ)[:3], cc, (0, 0, 1))
        for i in range(4):
            a = yon + g.r.uniform(-1.3, 1.3); L = g.r.uniform(1.6, 3.4); kok(g, [(x, y, z0 + .1), (x + r * .8 * math.cos(a), y + r * .8 * math.sin(a), z0 + g.r.uniform(.5, 1.5) * k), (x + r * 1.6 * math.cos(a), y + r * 1.6 * math.sin(a), .35), (x + (r + L) * math.cos(a + .3), y + (r + L) * math.sin(a + .3), .04)], .2 * k, .03, None, 7, .12, 1)


def yazi(g, s, p, b, c, R=None, kal=.02):   # duvara boyali / kabartma kanji: on yuz -Y'ye bakar
    if g.kati: return
    cu = bpy.data.curves.new('y', 'FONT'); cu.body = s; cu.font = bpy.data.fonts.load('C:/Windows/Fonts/YuGothB.ttc' if os.path.exists('C:/Windows/Fonts/YuGothB.ttc') else 'C:/Windows/Fonts/msgothic.ttc', check_existing=True); cu.size = b; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.resolution_u = 4
    o = bpy.data.objects.new('y', cu); me = bpy.data.meshes.new_from_object(o); R = R or Matrix.Identity(3)
    for q in me.polygons: P = [V(p) + R @ V((me.vertices[i].co.x, -kal, me.vertices[i].co.y)) for i in q.vertices]; g.duz(P, BETON, c, R @ V((0, -1, 0)))
    bpy.data.objects.remove(o)


def lamba(g, x, y, z, ip_=1.2):   # tel kafesli tavan lambasi (sari cam isikli)
    if g.kati: return
    g.boru([(x, y, z + .3), (x, y, z + .3 + ip_)], .03, DEMIRK, 5, METAL); g.boru([(x, y, z + .12), (x, y, z + .34)], .42, DEMIRK, 14, METAL, PARCA, .1, True); S.isik(g, [(x, y, z - .16), (x, y, z + .13)], .13, 10, .17); [g.boru([(x + .24 * math.cos(a), y + .24 * math.sin(a), z + .14), (x + .2 * math.cos(a), y + .2 * math.sin(a), z - .16), (x, y, z - .25)], .014, DEMIRK, 4, METAL) for a in (0, 1.57, 3.14, 4.71)]


def masa(g, x, y, a, w=2.4, d=1., c=None):
    R = Matrix.Rotation(a, 3, 'Z'); T = lambda p, q, z: tuple(V((x, y, 0)) + R @ V((p, q, z))); g.kutu(T(0, 0, .86), (w, d, .09), PARCA, c or ODUN, AHSAP, R); [g.kutu(T(s * (w / 2 - .12), 0, .42), (.1, d * .9, .82), PARCA, ODUNK, AHSAP, R) for s in (-1, 1)]
    return T, R


def kagitlar(g, T, R, z, n, w, d):
    for i in range(0 if g.kati else n): a = g.r.uniform(-.6, .6); g.kutu(T(g.r.uniform(-w, w), g.r.uniform(-d, d), z + .012 + .004 * i), (.3, .4, .008), PARCA, kat_renk(KAGIT, g.r.uniform(.75, 1.05)), DUZ, R @ Matrix.Rotation(a, 3, 'Z'))


def agac(G):   # dipteki buyuk tup ve onu parcalayip tavana tirmanan govde
    g, cm, sv = G; x, y = 0., 51.2; r = g.r
    g.boru([(x, y, 0), (x, y, .34)], 3.5, DEMIRK, 32, METAL, PARCA, 3.4, True); g.boru([(x, y, .34), (x, y, .75)], 3.05, DEMIR_, 32, METAL, PARCA, 2.95, True); g.kati or [g.kutu((x + 3.3 * math.cos(a), y + 3.3 * math.sin(a), .38), (.2, .2, .16), PARCA, PAS, METAL, Matrix.Rotation(a, 3, 'Z')) for a in np.linspace(0, math.tau, 25)[:-1]]
    if g.kati: g.boru([(x, y, .7), (x, y, 11.)], 2.3, ODUN, 12, AHSAP); return
    n = 44; hh = [max(.3, 1.5 + 1.5 * noise.noise(V((i * .4, 9, 0))) + (.6 if i % 2 else -.2)) for i in range(n)]; hh.append(hh[0]); C = lambda i, z: (x + 2.85 * math.cos(math.tau * i / n), y + 2.85 * math.sin(math.tau * i / n), z)
    [cm.yuz([C(i, .75), C(i + 1, .75), C(i + 1, .75 + hh[i + 1]), C(i, .75 + hh[i])], PARCA, cm.at(DUZ), (.55, .78, .72, 1), (math.cos(math.tau * (i + .5) / n), math.sin(math.tau * (i + .5) / n), 0)) for i in range(n)]
    sv.boru([(x, y, .76), (x, y, 1.02)], 2.78, (.30, .85, .55), 32, DUZ, PARCA, None, True)
    for i in range(17):   # burulmus govde: ic ice sarilan kalin kollar
        a = i * math.tau / 17; b = 1.25 + .35 * (i % 3); P = [(x + b * 1.35 * math.cos(a), y + b * 1.35 * math.sin(a), .7)] + [(x + (b * (1 - .22 * math.sin(z / 9 * 3.14))) * math.cos(a + z * .24), y + (b * (1 - .22 * math.sin(z / 9 * 3.14))) * math.sin(a + z * .24), z) for z in (2.2, 4.2, 6.2, 8.)] + [(x + 3. * math.cos(a + 2.1), y + min(3. * math.sin(a + 2.1), 4.5), 9.8), (x + 6.2 * math.cos(a + 2.3), y - 1.5 + 5.2 * math.sin(a + 2.3), 10.4)]
        kok(g, P, r.uniform(.42, .66), .12, None, 10, .22, 2)
    for i in range(15):   # zemine tasan kokler
        a = -math.pi / 2 + (i - 7) * .3; L = r.uniform(3.6, 9.) if abs(i - 7) > 1 else r.uniform(2., 3.); c, s = math.cos(a), math.sin(a); e = r.uniform(-.35, .35); P = [(x + 1.6 * c, y + 1.6 * s, 2.3), (x + 2.9 * c, y + 2.9 * s, 2.1 + r.uniform(-.3, .5)), (x + 4. * c, y + 4. * s, .35), (x + (4 + L * .5) * math.cos(a + e * .5), y + (4 + L * .5) * math.sin(a + e * .5), .14), (x + (4 + L) * math.cos(a + e), y + (4 + L) * math.sin(a + e), .02)]
        P = [(max(-12, min(12, p[0])), p[1], p[2]) if p[1] < 47 else p for p in P]; kok(g, P, r.uniform(.24, .4), .04, None, 9, .16, 2)
    for i in range(12):   # tonozda ilerleyen kokler
        s = -1 if i % 2 else 1; a0 = r.uniform(.2, 1.35); f = lambda t, yy: (s * 12.7 * math.cos(t), yy, 4 + 6.75 * math.sin(t)); y1 = r.uniform(24, 40); kok(g, [(s * 1.4, 50, 9.2), f(a0 + .2, 46.8), f(a0, 43), f(a0 + r.uniform(-.18, .18), (43 + y1) / 2), f(max(.1, a0 - r.uniform(0, .35)), y1)], r.uniform(.2, .36), .04, None, 8, .10, 3)
    for i in range(14): a = r.uniform(3.4, 6.); yaprak(g, (x + r.uniform(1.7, 2.6) * math.cos(a), y + r.uniform(1.7, 2.6) * math.sin(a), r.uniform(2.4, 5.5)), 6, .2)


def esyalar(G):
    g, cm, sv = G; r = g.r
    # kaburgalar
    for y in (15.9, 20.3, 24.0, 29.2, 33., 36.8, 40.6, 45.): g.boru([(12.75 * math.cos(t), y, 4 + 6.75 * math.sin(t)) for t in np.linspace(0, math.pi, 23)], .26, kat_renk(DUVAR[0], .72), 8, BETON, PARCA) if not g.kati else None; [g.kutu((s * 12.75, y, 2.), (.7, .7, 4.1), BETON, kat_renk(DUVAR[2], .8)) for s in (-1, 1)]
    for y in (1.2, 5., 8.8, 12.6): g.kati or g.boru([(2.25, y, 0)] + [(2.25 * math.cos(t), y, 2.3 + 2.25 * math.sin(t)) for t in np.linspace(0, math.pi, 13)] + [(-2.25, y, 0)], .13, PASK, 7, METAL)
    # agacin odasinin agzi: beton kemer + Kok isareti
    if not g.kati:
        for q, rr, c in ((0, .5, DUVAR[1]), (-.45, .16, PASK)): g.boru([(7.4, 48.2 + q, 0), (7.4, 48.2 + q, 4)] + [(7.4 * math.cos(t), 48.2 + q, 4 + 4.8 * math.sin(t)) for t in np.linspace(0, math.pi, 19)] + [(-7.4, 48.2 + q, 0)], rr, kat_renk(c, .85), 9, BETON if q == 0 else METAL, PARCA)
        yazi(g, '根', (0, 2.42 + 12.7, 7.0), 3.2, KIRMIZI, Matrix.Rotation(math.pi, 3, 'Z'), .1)   # giriste arkada kalan duvar: cikarken gorulur
    # koridor: borular, kapi, eskimis tabela
    for x, z, q in ((-1.75, 3.35, .12), (-1.5, 3.62, .09), (1.72, 3.4, .15)): g.boru([(x, .2, z), (x, 15.6, z)], q, PAS if q > .1 else DEMIR_, 8, METAL)
    g.kutu((0, .1, 1.5), (2.7, .16, 3.), PARCA, PASK, KAPI); [g.kutu((0, .22, z), (2.7, .07, .16), PARCA, DEMIRK, METAL) for z in (.4, 1.5, 2.6)]
    for s, y0, z0 in ((-1, 3, 2.6), (1, 6, 3.4), (-1, 9.5, .4)): kok(g, [(s * 2.3, y0, z0), (s * 2.1, y0 + 1.6, z0 + .5 - z0 * .25), (s * 2.12, y0 + 3.2, .9), (s * 1.7, y0 + 4.6, .06)], .17, .03, None, 7, .08, 3)
    T, R = masa(g, 1.55, 10.2, math.pi / 2, 1.8, .8); kagitlar(g, T, R, .905, 7, .6, .25)   # KAYIT 1
    # tupler
    for i, (x, y) in enumerate(TUP): tup(G, x, y, (x, y) in DOLU, i, 1.12, math.pi if x > 0 else 0)
    # zemin: iki yanda izgara oluk
    if not g.kati:
        for s in (-1, 1):
            for i in range(27): y = 17. + i * 1.1; g.kutu((s * 6.9, y, .02), (.7, 1.02, .03), PARCA, DEMIRK, IZGARA)
        for i in range(26): a = r.uniform(0, 6.28); g.kutu((r.uniform(-11, 11), r.uniform(17, 45), .03), (.3, .4, .01), PARCA, kat_renk(KAGIT, r.uniform(.55, .9)), DUZ, Matrix.Rotation(a, 3, 'Z'))
        for i in range(34): s = r.choice((-1, 1)); b = r.uniform(.12, .42); g.kutu((s * r.uniform(10.8, 12.4), r.uniform(16.5, 46), b * .3), (b, b * 1.3, b * .8), BETON, kat_renk(DUVAR[i % 4], .8), None, Matrix.Rotation(r.uniform(0, 3), 3, 'Z') @ Matrix.Rotation(.4, 3, 'X'))
    [lamba(g, x, y, z, u) for x, y, z, u in ((0, 6.6, 3.5, .7), (0, 22., 7.4, 3.2), (0, 31., 7.4, 3.2), (0, 40., 7.4, 3.2), (-20.5, 26.6, 3.5, .9), (0, 13.6, 3.5, .7))]
    # solda arsiv: raflar, tomar yiginlari, yazi masasi
    for x, y, a in ((-20.5, 30.95, 0), (-23.6, 30.95, 0), (-17.4, 30.95, 0), (-25.9, 27.6, math.pi / 2), (-25.9, 24.4, math.pi / 2), (-20.5, 22.2, math.pi), (-23.6, 22.2, math.pi)):
        R = Matrix.Rotation(a, 3, 'Z'); T = lambda p, q, z, R=R, x=x, y=y: tuple(V((x, y, 0)) + R @ V((p, q, z)))
        if g.kati: g.kutu(T(0, 0, 1.3), (2.7, .6, 2.6), PARCA, ODUN, AHSAP, R); continue
        [g.kutu(T(s * 1.32, 0, 1.3), (.09, .55, 2.6), PARCA, ODUNK, AHSAP, R) for s in (-1, 1)]; [g.kutu(T(0, 0, z), (2.7, .55, .07), PARCA, ODUN, AHSAP, R) for z in (.12, .75, 1.38, 2.0, 2.6)]
        for z in (.16, .79, 1.42, 2.04):
            p = -1.2
            while p < 1.15:
                k = r.random(); w = r.uniform(.07, .1)
                if k < .16: p += .3; continue
                if k < .6:
                    for q in range(r.randint(1, 3)): c = kat_renk(r.choice([KAGIT, h('#b7a274'), h('#c7b893')]), r.uniform(.7, 1)); g.boru([T(p, -.24, z + w + q * w * 1.8), T(p, .2, z + w + q * w * 1.8)], w, c, 7, DUZ, PARCA, None, True); g.boru([T(p, -.1, z + w + q * w * 1.8), T(p, -.06, z + w + q * w * 1.8)], w * 1.07, KIRMIZI, 7, DUZ)
                    p += w * 2.1
                else: b = r.uniform(.3, .46); g.kutu(T(p, -.03, z + b / 2), (.075, .34, b), PARCA, kat_renk(r.choice([h('#3f4f45'), h('#5b3a33'), h('#47505a'), h('#6d6046')]), r.uniform(.8, 1.1)), DUZ, R); p += .085
    T, R = masa(g, -20.5, 26.6, 0, 2.8, 1.3); kagitlar(g, T, R, .905, 12, 1.1, .4)   # KAYIT 2
    if not g.kati: g.boru([T(1.1, .3, .9), T(1.1, .3, .98)], .1, PIRINC, 10, METAL, PARCA, None, True); S.mum(g, *T(1.1, .3, .98)); g.kutu(T(-.2, -1.15, .45), (.5, .5, .06), PARCA, ODUNK, AHSAP); [g.boru([T(-.2 + a * .2, -1.15 + b * .2, 0), T(-.2 + a * .2, -1.15 + b * .2, .45)], .03, ODUNK, 5, AHSAP) for a in (-1, 1) for b in (-1, 1)]
    # sagda ameliyathane: kayisli masa, cok kollu lamba, alet arabasi, ecza dolabi, lavabo
    x, y = 20.5, 26.6; g.boru([(x, y, 0), (x, y, .75)], .3, DEMIR_, 12, METAL, PARCA, .22, True); g.boru([(x, y, 0), (x, y, .08)], .7, DEMIRK, 16, METAL, PARCA, None, True); g.kutu((x, y, .84), (1.05, 2.5, .16), PARCA, DEMIR_, METAL); g.kutu((x, y, .95), (.92, 2.35, .09), PARCA, h('#5e4a3b'), BEZ)
    if not g.kati:
        for q in (-.85, -.2, .55): g.kutu((x, y + q, 1.005), (1.1, .13, .03), PARCA, h('#3b2a20'), BEZ); g.kutu((x - .3, y + q, 1.03), (.12, .16, .03), PARCA, PIRINC, METAL)
        g.boru([(x, y, 4.6), (x, y, 3.3)], .07, DEMIRK, 8, METAL)
        for i in range(5): a = i * 1.2566; p = (x + .62 * math.cos(a), y + .62 * math.sin(a), 2.95); g.boru([(x, y, 3.35), (x + .5 * math.cos(a), y + .5 * math.sin(a), 3.3), p], .04, DEMIR_, 6, METAL); g.boru([(p[0], p[1], 2.8), (p[0], p[1], 3.02)], .3, DEMIR_, 14, METAL, PARCA, .12, True); S.isik(g, [(p[0], p[1], 2.77), (p[0], p[1], 2.81)], .24, 12)
        for q in range(7): b = r.uniform(.2, .34); g.boru([(x + 1.35 + .09 * q, y + .2, .985), (x + 1.35 + .09 * q, y + .2 + b, .985)], .012, h('#c4cccc'), 5, METAL)
        for i, c in enumerate(('#7fb08a', '#b06a52', '#5f86a0', '#c0a45a')): g.boru([(x + 1.3 + i * .2, y - .3, .97), (x + 1.3 + i * .2, y - .3, 1.17)], .065, h(c), 8, DUZ, PARCA, .05, True)
        g.boru([(x - .1, y - 1.7, .02), (x + .8, y - 2.4, .02)], .9, h('#3d2320'), 14, DUZ) if 0 else None
    g.kutu((x + 1.62, y, .9), (.8, 1.3, .06), PARCA, DEMIR_, METAL); [g.boru([(x + 1.62 + a * .34, y + b * .58, .08), (x + 1.62 + a * .34, y + b * .58, .9)], .03, DEMIRK, 6, METAL) for a in (-1, 1) for b in (-1, 1)]
    for y1 in (24.2, 29.): g.kutu((26.1, y1, 1.15), (.6, 2., 2.3), PARCA, h('#77877f'), METAL); g.kati or [g.kutu((25.78, y1 + s * .49, 1.15), (.04, .92, 2.1), PARCA, h('#8d9c92'), METAL) for s in (-1, 1)]; g.kati or [g.kutu((25.74, y1 + s * .08, 1.2), (.05, .04, .3), PARCA, PIRINC, METAL) for s in (-1, 1)]
    T, R = masa(g, 20.5, 31.0, 0, 3.4, .8, h('#7f8a86')); kagitlar(g, T, R, .905, 5, .6, .2)   # KAYIT 3
    if not g.kati:
        for i in range(8): z = r.uniform(.25, .5); p = T(-1.5 + i * .16 if i < 4 else 1. + (i - 4) * .18, .1, .905); cm.boru([p, (p[0], p[1], p[2] + z)], .07, (.6, .8, .75, 1), 9, DUZ, PARCA, .07, True); sv.boru([p, (p[0], p[1], p[2] + z * .6)], .058, (.35, .85, .5) if i % 3 else (.8, .55, .25), 8, DUZ, PARCA, None, True)
    # kumanda masasi + KAYIT 5 ve hucre kabi kaidesi
    g.kutu((-4.4, 45.6, .55), (2.4, .9, 1.1), PARCA, DEMIR_, METAL, Matrix.Rotation(.35, 3, 'Z')); R = Matrix.Rotation(.35, 3, 'Z'); T = lambda p, q, z: tuple(V((-4.4, 45.6, 0)) + R @ V((p, q, z)))
    if not g.kati:
        g.kutu(T(0, .1, 1.22), (2.4, .8, .06), PARCA, DEMIRK, METAL, R @ Matrix.Rotation(.3, 3, 'X')); [g.boru([T(-.9 + i * .3, -.05, 1.2), T(-.9 + i * .3, -.12, 1.42)], .025, PIRINC, 6, METAL) for i in range(4)]; [g.boru([T(.4 + i * .32, .14, 1.26), T(.4 + i * .32, .1, 1.32)], .12, KAGIT, 12, DUZ, PARCA, None, True) for i in range(3)]; kagitlar(g, T, R, 1.14, 3, .5, .02)
    x, y = 0, 44.8; g.boru([(x, y, 0), (x, y, .2)], .85, DEMIRK, 18, METAL, PARCA, .75, True); g.boru([(x, y, .2), (x, y, 1.05)], .38, DEMIR_, 14, METAL, PARCA, .5, True); g.boru([(x, y, 1.05), (x, y, 1.13)], .6, DEMIRK, 18, METAL, PARCA, None, True)
    agac(G)
    if not g.kati: [kok(g, [(s * 12.9, y0, 6.5), (s * 12.6, y0 + 1.2, 4.2), (s * 12.5, y0 + .4, 2.), (s * 11.6, y0 + 1.6, .1)], .2, .04, None, 8, .1, 3) for s, y0 in ((-1, 16.8), (1, 24.5), (-1, 32.), (1, 35.8), (1, 16.6), (-1, 41.))]


def ic(kati=False):
    a = [Ag(5, False, None, 12, 40, (0, 30), kati) for _ in range(3)]
    for q in a: q.kati = kati
    g = a[0]; kaya_ekle(g, ic_f, (-28.5, -1.4, -1.), (28.5, 60., 12.6), .8 if kati else .36, ic_renk); esyalar(a); return [bitir(q, n) for q, n in zip(a, ('ic', 'cam', 'sivi')) if q.f]


def kap(kati=False):   # Shodai'nin son hucre kabi
    a = [Ag(2) for _ in range(3)]; g, cm, sv = a
    for q in a: q.kati = False
    for z, z1 in ((0, .1), (.62, .74)): g.boru([(0, 0, z), (0, 0, z1)], .25, PIRINC, 18, METAL, PARCA, .23, True)
    g.boru([(0, 0, .74), (0, 0, .82)], .1, DEMIRK, 10, METAL, PARCA, .06, True); [g.boru([(.22 * math.cos(t), .22 * math.sin(t), .08), (.22 * math.cos(t), .22 * math.sin(t), .64)], .014, PIRINC, 5, METAL) for t in (0, 1.57, 3.14, 4.71)]
    cm.boru([(0, 0, .1), (0, 0, .62)], .2, (.6, .85, .78, 1), 20, DUZ, PARCA); sv.boru([(0, 0, .11), (0, 0, .52)], .15, (.35, .95, .5), 16, DUZ, PARCA, None, True); return [bitir(q, n) for q, n in zip(a, ('ic', 'cam', 'sivi'))]


# ------------------------------------------------------------------ DIS
def dis_f(X, Y, Z):   # agzi beton kapiyla kesilmis alcak kaya tepe
    r = np.hypot(X / 13.5, (Y - 12.) / 11.); d = np.maximum((np.sqrt(np.maximum(r, 1e-6) ** 2 + (np.maximum(Z, -1.5) / 8.6) ** 2) - 1) * 8.6, -4. - Z)
    d = birles(d, elips(X, Y, Z, (-9.5, 5., 0), (5., 5.4, 4.6)), 1.5); d = birles(d, elips(X, Y, Z, (9.8, 6., 0), (5.2, 5., 5.8)), 1.5); q = Z / 1.9 + .8 * gur(X * .1, Y * .1, 4.); q = q - np.floor(q)
    d = d - 1.0 * gur(X * .16, Y * .16, Z * .12 + 3) - .4 * gur(X * .45, Y * .45, Z * .3) - .4 * (q - .45); oy = K.kutu(X, Y, Z, (0, -3.2, 2.), (4.3, 5.6, 4.5), .4); return cikar(oy, d, .4)


def dis_renk(P, N, G):
    c = tabaka(P) * np.array([.86, .93, .9]) * (.36 + .72 * G)[:, None]; u = np.clip((N[:, 2] - .42 + .3 * gur(*(P * .35).T)) * 3, 0, 1)[:, None]; return c * (1 - u) + np.array(YOSUN[:3]) * (.65 + .5 * G)[:, None] * u


def dis(kati=False):
    a = [Ag(8, False, None, 10, 14, (0, 8), kati) for _ in range(3)]
    for q in a: q.kati = kati
    g, cm, sv = a; r = g.r; kaya_ekle(g, dis_f, (-18, -3.5, -4.5), (18, 26, 11.), 1. if kati else .42, dis_renk); B = lambda k: kat_renk(DUVAR[k % 4], r.uniform(.85, 1.05))
    # beton cephe: iki payanda, kademeli lento, kapi boslugu
    for s in (-1, 1): g.kutu((s * 2.9, 2., .6), (2.2, 2.4, 9.), BETON, B(0)); g.kutu((s * 4.1, 1.1, .2), (.9, 3.4, 7.2), BETON, B(1), None, Matrix.Rotation(-.1, 3, 'X')); g.kutu((s * 1.72, .72, 1.6), (.28, .3, 3.6), PARCA, PASK, METAL)
    g.kutu((0, 1.9, 4.35), (8.8, 2.8, 1.5), BETON, B(1)); g.kutu((0, 1.6, 5.3), (9.8, 3.6, .45), BETON, B(2)); g.kutu((0, .72, 3.42), (3.7, .3, .28), PARCA, PASK, METAL)
    g.kutu((0, 1.75, 1.7), (3.8, .2, 3.8), BETON, h('#0a0c0b'))   # ici karanlik
    for s, a_ in ((-1, 0.), (1, .95)):   # paslı cift kanat: sagdaki aralik kalmis
        R = Matrix.Rotation(a_, 3, 'Z'); o = V((s * 1.6, .85, 0)); T = lambda p, q, z: tuple(o + R @ V((-s * p, q, z))); g.kutu(T(.79, 0, 1.62), (1.58, .13, 3.3), PARCA, PAS, KAPI, R)
        if g.kati: continue
        for z in (.35, 1.65, 2.95): g.kutu(T(.79, -.09, z), (1.58, .06, .2), PARCA, DEMIRK, METAL, R); [g.boru([T(.15 + i * .32, -.1, z), T(.15 + i * .32, -.16, z)], .045, PASK, 7, METAL, PARCA, .02, True) for i in range(5)]
        g.boru([T(1.35, -.1, 1.5), T(1.35, -.26, 1.5), T(1.35, -.26, 2.), T(1.35, -.1, 2.)], .035, DEMIR_, 6, METAL)
    g.kutu((0, .44, 4.4), (2.1, .12, 1.3), PARCA, DEMIRK, METAL); yazi(g, '根', (0, .37, 4.4), 1.15, h('#c9b48a')); g.kati or [g.boru([(s * .9, .36, z), (s * .9, .3, z)], .06, PAS, 7, METAL, PARCA, .03, True) for s in (-1, 1) for z in (3.95, 4.85)]
    if not g.kati: g.kutu((.1, .33, 4.4), (1.9, .03, .09), PARCA, KIRMIZI, DUZ, Matrix.Rotation(.45, 3, 'Y'))   # sonradan cizilmis
    for i in range(6): z = .16 - i * .16; g.kati or g.kutu((0, -.2 - i * .62, z - .6), (5.4 + .25 * i, .66, 1.3), BETON, B(i))
    if g.kati: g.duz([(-2.7, .2, .22), (2.7, .2, .22), (3.4, -4., -.72), (-3.4, -4., -.72)], BETON, DUVAR[0], (0, 0, 1)); g.kutu((0, 1.4, -.4), (5.4, 2.6, 1.2), BETON, DUVAR[0])
    else: g.kutu((0, 1.4, -.4), (5.4, 2.6, 1.2), BETON, B(0))
    # kapidan ve tepeden tasan kokler
    if not g.kati:
        for P, q in (([(.35, 1.9, 2.5), (.3, .5, 2.5), (-.2, -.1, 1.5), (-1.9, -.9, .35), (-4.6, -2.6, -.3)], .24), ([(.5, 1.9, .5), (.6, .3, .5), (1.4, -1.2, .3), (3.4, -3.2, -.3)], .26), ([(-6.5, 7., 3.), (-5.6, 3.2, 5.2), (-4.6, 1.2, 5.75), (-3.5, -.35, 5.1), (-3.6, -.4, 2.), (-4.8, -1.6, -.2)], .42),
                     ([(1.5, 7., 5.), (.6, 3.4, 6.6), (-.8, .8, 5.85), (-1.6, -.4, 5.5), (-1.75, -.05, 4.), (-1.95, .3, 2.2), (-2.4, -.4, .2)], .3), ([(6., 7., 3.4), (5.6, 3., 5.6), (4.8, .9, 5.8), (4.6, -.6, 4.6), (4.9, -1.2, 1.6), (6.4, -2.8, -.3)], .38), ([(-9.5, 6., 1.5), (-8.6, 1.6, 3.8), (-8.2, -.6, 1.8), (-9., -2.6, -.3)], .34), ([(9.6, 7., 2.), (9.2, 1.9, 4.4), (9.2, .1, 2.2), (10.6, -1.9, -.3)], .32)): kok(g, P, q, .05, None, 9, .14, 3)
        [yaprak(g, p, 8, .26) for p in ((-3.5, -.2, 4.6), (4.6, -.6, 4.4), (-1.6, -.2, 5.6), (2., .2, 4.1), (-4.5, .9, 5.8), (5., .7, 5.8), (-8.5, .2, 3.), (9.2, .7, 3.2))]
    # onunde: devrilmis tup, saglam bos tup, hava bacasi, levha, fenerler
    tup(a, -7.2, -2.6, False, 0, .85, -.8, True); tup(a, 7.4, -2.2, False, 1, .85, -2.2, True)
    for x, y, z in ((-3.5, 9., 8.), (4.5, 12., 8.2)): g.boru(egri([(x, y, z - 1.5), (x, y, z + 1.2), (x, y - .5, z + 1.75), (x, y - 1.3, z + 1.6)], 4), .38, PAS, 12, METAL)
    for s in (-1, 1): g.boru([(s * 3.9, -2.4, -.8), (s * 3.9, -2.4, 2.3)], .09, DEMIRK, 8, METAL); g.kati or (g.boru([(s * 3.9, -2.4, 2.25), (s * 3.5, -2.4, 2.45)], .05, DEMIRK, 6, METAL), S.fener_(g, s * 3.45, -2.4, 1.95, .2, .22))
    return [bitir(q, n) for q, n in zip(a, ('ic', 'cam', 'sivi')) if q.f]
