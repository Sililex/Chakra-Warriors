"""Akatsuki ini (kullanici 2026-12-25: "akatsuki inini de duzelt gedosuyla falan blenderda yaparsin komple").
Kaynak: refs/gedo_mazo (Gedo_Mazo_Akatsuki_Rings, Phantom_Dragons_Nine_Consuming_Seals, Statue_sumoned): dik damarli karanlik magara; agac govdesi gibi
damarli heykel, bandli kubbe kafa, dokuz goz, acik agiz, yanlardan yukselen kirik kutukler, ahsap prangali iki el, parmak uclari yukari.
Oda olcusu oyundakiyle ayni: x sag, y derinlik (giris 0, heykel 96), z yukari. Kaya yuzeyi uzaklik alanindan (siginak/kaya.py)."""
import sys, os, math, random; U = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [U, os.path.join(os.path.dirname(U), 'iwa2'), os.path.join(os.path.dirname(U), 'suna2'), os.path.join(os.path.dirname(U), 'siginak')]
from binalar import *
import numpy as np, kaya as K
from kaya import gur, birles, cubuk, elips
cikar = lambda a, b, k=.4: -birles(-a, b, k)   # a'dan b'yi oy
KY, ZM, DM, PR, KOR, AY, GZ = 0, 1, 2, 3, 5, 6, 7   # dokular: kaya, zemin, damar, parca; kendinden isikli: kor, ay isigi, goz
UV = {KY: 21., ZM: 11., DM: 10.}; SY = 96.; HZ = 6.   # HZ: kafa kac metre asagi oturur
KAYR = np.array([h(q)[:3] for q in ('#5d5364', '#6e6272', '#4f4658', '#746a70', '#625a6c')]); GOV = np.array([h(q)[:3] for q in ('#6f5e66', '#7f6d74', '#5c4d57', '#8b777b')]); TAHTA, TAHTAK, DEMIR, TAS_ = h('#7a5a3e'), h('#4d392a'), h('#4e4b52'), h('#7b7280')


def ekle(g, f, lo, hi, v, renk, doku):
    P, F, N, G = K.ag(f, lo, hi, v); C = renk(P, N, G); P = [V(p) for p in P]
    for q in F:
        n = sum((V(N[i]) for i in q), V((0, 0, 0))); ax = max(range(3), key=lambda i: abs(n[i])); m = doku(sum((P[i] for i in q), V((0, 0, 0))) / 4, n); k = [(1, 2), (0, 2), (0, 1)][ax]; u = UV[m]
        g.yuz([P[i] for i in q], m, [(P[i][k[0]] / u, P[i][k[1]] / u) for i in q], [tuple(C[i]) for i in q])


ton = lambda T, k: (lambda i, t: T[i % len(T)] * (1 - t) + T[(i + 1) % len(T)] * t)(np.floor(k).astype(int), np.clip((k - np.floor(k)) * 3 - 1, 0, 1)[:, None])


# ------------------------------------------------------------------ magara
R_ = random.Random(12); SARK = []
def kubbe_z(x, y): q = 1 - (x / 53) ** 2 - ((y - 66) / 64) ** 2; return 8 + 54 * math.sqrt(q) if q > 0 else 0
while len(SARK) < 46:
    x, y = R_.uniform(-46, 46), R_.uniform(12, 124); z = kubbe_z(x, y)
    if z > 24 and not (abs(x) < 26 and y > 76) and all((x - a[0]) ** 2 + (y - a[1]) ** 2 > 26 for a in SARK): SARK.append((x, y, z, R_.uniform(5, 15), R_.uniform(1.1, 2.4)))
SUTUN = [(-36, 40, 4.2), (37, 46, 4.8), (-43, 74, 4.4), (44, 78, 4.0), (-27, 19, 3.2), (28, 22, 3.0)]
DIKIT = [(-33, 60, 7, 2.6), (-30, 63, 4, 1.8), (32, 33, 6, 2.4), (35, 62, 8, 2.8), (39, 60, 4.5, 2.), (-39, 54, 5, 2.2), (-22, 28, 3.2, 1.5), (24, 88, 5, 2.), (-34, 90, 8, 2.6), (37, 96, 9, 3.)]


def magara_f(X, Y, Z):
    ic = birles(elips(X, Y, Z, (0, 66, 8), (53, 64, 54)), cubuk(X, Y, Z, (0, -5, 3.6), (0, 18, 5.2), 6.2, 8.2), 5.)
    ic = ic + 3.4 * gur(X * .036, Y * .036, Z * .017) + 2.2 * np.abs(gur(X * .095 + 7, Y * .095, Z * .022)) - .8 + .7 * gur(X * .26, Y * .26, Z * .09)
    d = -ic
    for x, y, r in SUTUN: d = birles(d, birles(cubuk(X, Y, Z, (x, y, -3), (x + 1.5, y + 1, 22), r * 1.5, r * .62), cubuk(X, Y, Z, (x + 1.5, y + 1, 22), (x + 2, y + 2, 62), r * .62, r * 1.9), 3.) + .8 * gur(X * .3, Y * .3, Z * .05), 4.)
    for x, y, z, L, r in SARK: d = birles(d, cubuk(X, Y, Z, (x, y, z + 3), (x + .3, y, z - L), r, .12), 1.6)
    for x, y, L, r in DIKIT: d = birles(d, cubuk(X, Y, Z, (x, y, -1), (x, y, L), r, .25), 1.4)
    orta = np.clip((np.hypot(X, (Y - 50) * .8) - 24) / 14, 0, 1); yer = Z - orta * (1.1 * gur(X * .09, Y * .09, 3.3) + .5 * gur(X * .3, Y * .3, 1.)) + .05
    r = np.hypot(X / 1.45, Y - SY); a = np.arctan2(Y - SY, X / 1.45); yer = yer - 2.2 * np.exp(-((r - 19.5) / 3.2) ** 2) * (.35 + np.abs(gur(np.cos(a) * 3.1, np.sin(a) * 3.1, 5.)) * 1.7)   # heykelin yardigi zemin kabarigi
    return birles(d, yer, 3.5)


def magara_renk(P, N, G):
    x, y, z = P.T; C = ton(KAYR, 50 + 2.2 * gur(x * .05, y * .05, z * .03) + .5 * gur(x * .3, y * .3, z * .06) * 1.); yer = np.clip((N[:, 2] - .6) * 4, 0, 1)[:, None] * np.clip(1.4 - z / 3, 0, 1)[:, None]
    C = C * (1 - yer) + np.array(h('#6b6268')[:3]) * yer; C = C * (.30 + .70 * G[:, None] ** 1.1) * (1.06 - .24 * np.clip(z / 50, 0, 1))[:, None]
    nem = np.clip(gur(x * .06, y * .06, 9.) * 3 - .7, 0, 1)[:, None] * yer; return np.clip(C * (1 - .38 * nem), 0, 1)


def magara(g): ekle(g, magara_f, (-62, -14, -3.2), (62, 136, 66), 1.55, magara_renk, lambda p, n: ZM if n.z > 0 and n.normalized().z > .72 and p.z < 2.4 else KY)


# ------------------------------------------------------------------ heykel
def damar(X, Y, Z, s=.40, der=.8): b = np.abs(gur(X * s + .35 * np.sin(Z * .13), Y * s + 3, Z * .040)); return der * np.exp(-(b / .085) ** 2) - .5 * b + .35 * gur(X * .1, Y * .1, Z * .05)


KUTUK = [((0, 95, 28), (0, 93.5, 60), 7.8, 3.2)]
for s in (-1, 1): KUTUK += [((s * 7.2, 96, 30), (s * 10.5, 95, 54), 4.9, 3.1), ((s * 11.5, 95, 26), (s * 18.5, 94.5, 48), 4.7, 2.9), ((s * 14.5, 94, 21), (s * 26, 93, 40), 4.4, 2.5), ((s * 15.5, 92, 15), (s * 30.5, 90, 28), 4., 2.3), ((s * 11.5, 88, 14), (s * 16.5, 84.5, 36), 3.7, 2.2), ((s * 9.2, 89, 10), (s * 10.2, 87.5, 43), 4.6, 2.6), ((s * 19, 97, 8), (s * 24, 98, 17), 3.4, 2.)]


def govde_f(X, Y, Z):
    d = cubuk(X, SY + (Y - SY) * 1.22, Z, (0, 97, -5), (0, 96, 27), 15.8, 12.2); d = birles(d, cubuk(X, Y, Z, (-13, 95.5, 19), (13, 95.5, 19), 8.6, 8.6), 4.)
    for i in range(15):
        a = 2 * math.pi * i / 15 + .13 * math.sin(i * 5.1); q = 1 + .18 * math.sin(i * 3.7); d = birles(d, cubuk(X, Y, Z, (13.5 * math.cos(a), SY + 9.5 * math.sin(a), 9), (25 * q * math.cos(a), SY + 18 * q * math.sin(a), -2.4), 3.6, 1.5), 2.6)
    for s in (-1, 1): d = birles(d, cubuk(X, Y, Z, (s * 16.5, 92, 20), (s * 15., 82.5, -2), 5.2, 4.4), 3.); d = birles(d, cubuk(X, Y, Z, (s * 13.6, 80.4, -3), (s * 13.3, 79.8, 12), 4.0, 3.1), 1.6)
    for a, b, r0, r1 in KUTUK:
        a_, b_ = np.array(a, float), np.array(b, float); e = (b_ - a_) / np.linalg.norm(b_ - a_); k = cubuk(X, Y, Z, a, b, r0, r1); kes = (X - b_[0]) * e[0] + (Y - b_[1]) * e[1] + (Z - b_[2]) * e[2] + 1.1 * gur(X * .55, Y * .55, Z * .55 + a_[0]); d = birles(d, np.maximum(k, kes), 1.9)
    d = d + damar(X, Y, Z); return cikar(d, elips(X, Y, Z, (0, 79.5, 31 - HZ), (4.6, 6.5, 8.5)), 1.)   # agiz boslugu


def govde_renk(P, N, G):
    x, y, z = P.T; C = ton(GOV, 40 + 1.9 * gur(x * .16, y * .16, z * .03) + .8 * gur(x * .5, y * .5, z * .05)); C = C * (.26 + .74 * G[:, None]) * (.74 + .34 * np.clip(z / 34, 0, 1))[:, None]
    kes = np.zeros(len(P))
    for a, b, r0, r1 in KUTUK: b_ = np.array(b); e = b_ - np.array(a); e = e / np.linalg.norm(e); q = P - b_; t = q @ e; kes = np.maximum(kes, np.clip((np.abs(N @ e) - .55) * 4, 0, 1) * (np.abs(t) < 1.6) * (np.linalg.norm(q - t[:, None] * e, axis=1) < r1 * 1.15))
    return np.clip(C * (1 - kes[:, None]) + np.array(h('#c3aa98')[:3]) * kes[:, None] * (.55 + .45 * G[:, None]), 0, 1)


GOZ = [(a, 43.1) for a in (-60, -30, 0, 30, 60)] + [(a, 39.6) for a in (-45, -15, 15, 45)]; KX, KYY = 7.0, 7.7
def goz_yer(a, z, dis=0.): a = math.radians(a); k = math.sqrt(max(.05, 1 - ((z - 41.5) / 9.8) ** 2)); return V((math.sin(a) * (KX * k + .45 + dis), 84.5 - math.cos(a) * (KYY * k + .45 + dis), z)), V((math.sin(a) / KX, -math.cos(a) / KYY, 0)).normalized()


def yuz_f(X, Y, Z):   # kubbe + uzun yuz (agiz ve cene ayri)
    Z = Z + HZ
    a = np.arctan2(X, 84.5 - Y); d = elips(X, Y, Z, (0, 84.5, 41.5), (KX, KYY, 9.8)); t = np.clip((Z - 22.6) / 15, 0, 1); w = 3.3 + 3.1 * t ** .8; on = 6.0 + .9 * t
    yz = ((np.abs(X) / w) ** 3.4 + (np.abs(Y - 84.5) / on) ** 3.4) ** (1 / 3.4); yz = np.maximum((yz - 1) * w, np.maximum(22.6 - Z, Z - 40)); d = birles(d, yz, 1.2)
    d = d - .85 * np.exp(-((Z - 45.6) / .62) ** 2) - .85 * np.exp(-((Z - 36.9) / .62) ** 2) - .25 * ((Z > 37.2) & (Z < 45.4)); ust = np.clip((Z - 46) / 1.2, 0, 1); d = d + ust * .34 * np.clip(np.cos(a * 11) * 1.4 - .9, 0, 1) * 1.6
    alt = np.clip((36.6 - Z) / 1.2, 0, 1); d = d + alt * (.26 * np.exp(-(gur(X * .75, Y * .3, Z * .09) / .1) ** 2)); d = d - alt * .35 * np.exp(-((np.abs(X) - 5.1) / .5) ** 2)
    for b, z in GOZ:
        p, n = goz_yer(b, z); ox, oy = -n.y, n.x; u = (X - p.x) * ox + (Y - p.y) * oy; q = (X - p.x) * n.x + (Y - p.y) * n.y; e = (np.sqrt((u / 1.45) ** 2 + ((Z - p.z) / 1.0) ** 2 + (q / .75) ** 2) - 1) * .75; d = birles(d, e, .35); d = d + .45 * np.exp(-((Z - p.z - .12 * np.cos(u * 1.2)) / .20) ** 2) * (np.abs(u) < 1.35) * (np.abs(q) < 1.3)
    return d + .10 * gur(X * .8, Y * .8, Z * .25)


def goz_golge(x, y, z):   # goz cukurunun koyu cevresi + kapak cizgisi
    m = np.ones(len(x))
    for b, zz in GOZ: p, n = goz_yer(b, zz); u = (x - p.x) * -n.y + (y - p.y) * n.x; q = np.abs((x - p.x) * n.x + (y - p.y) * n.y) < 2.2; r = np.sqrt((u / 1.45) ** 2 + ((z - zz) / 1.0) ** 2); m = np.where(q, m * (1 - .62 * np.exp(-((r - 1.12) / .17) ** 2)) * (1 - .75 * np.exp(-((z - zz - .12 * np.cos(u * 1.2)) / .15) ** 2) * (np.abs(u) < 1.35)) * (1 + .30 * (r < .95)), m)
    return m * (1 - .5 * np.exp(-((z - 44.6) / .22) ** 2)) * (1 - .5 * np.exp(-((z - 37.9) / .22) ** 2)) * (1 - .45 * np.exp(-((z - 35.9) / .25) ** 2))




def kafa_f(X, Y, Z): d = cikar(yuz_f(X, Y, Z), K.kutu(X, Y, Z, (0, 76.6, 31.0 - HZ), (3.9, 6.0, 4.1), 1.3), .35); return np.maximum(d, -np.maximum(np.maximum(np.abs(X) - 4.3, Y - 83.), Z + HZ - 30.4))
def cene_f(X, Y, Z):
    Z = Z + HZ
    t = np.clip((Z - 21.8) / 15, 0, 1); w = 2.9 + 2.6 * t ** .8; on = 6.1 + .6 * t; d = ((np.abs(X) / w) ** 3 + (np.abs(Y - 84.5) / on) ** 3) ** (1 / 3) - 1; d = np.maximum(d * w, np.maximum(21.9 - Z + .10 * X * X, Z - 28.9)); d = d + .22 * np.exp(-(gur(X * .75, Y * .3, Z * .1 + 4) / .1) ** 2) - .3 * np.exp(-((Z - 28.4) / .5) ** 2) - .35 * np.exp(-(X / .55) ** 2) * (Z < 25.4)
    return np.maximum(d, -K.kutu(X, Y, Z, (0, 82.6, 29.6), (3.3, 3.6, 2.6), .8))


def kafa_renk(P, N, G):
    x, y, z = P.T; z = z + HZ; C = ton(GOV, 60 + 1.3 * gur(x * .3, y * .3, z * .05)) * 1.04; band = ((z > 37.2) & (z < 45.4))[:, None]; C = np.where(band, C * .92 + .07, C * 1.06) * (.30 + .70 * G[:, None]) * goz_golge(x, y, z)[:, None]; ic = ((np.abs(x) < 4.4) & (y > 79.6) & (y < 86) & (z > 24) & (z < 35.6))[:, None]; return np.clip(np.where(ic, np.array(h('#2c1018')[:3]), C), 0, 1)


EL = {-1: 0, 1: 0}   # viewer solu = heykelin sag eli
PARM = [((-2.9, -.2, 15.4), (-6.3, -1.4, 18.6), (-7.5, -2.0, 23.2), 1.25), ((-2.7, .3, 18.4), (-4.2, -1.0, 23.4), (-4.5, -2.1, 28.0), 1.12), ((-.5, .5, 19.), (-.9, -.9, 24.8), (-1., -2.2, 30.0), 1.18), ((1.7, .3, 18.6), (2.5, -.9, 23.8), (2.7, -2.1, 28.4), 1.1), ((3.5, -.1, 17.6), (5.3, -1.1, 21.6), (5.7, -2.1, 25.4), .98)]   # basparmak .. serce (viewer solundaki el, bilege gore)


def el_f(s):
    def f(X, Y, Z):
        X = -s * (X - s * 13.3) if s > 0 else X + 13.3; Y = Y - 79.8; d = birles(cubuk(X, Y, Z, (0, .1, 9), (0, .1, 14.2), 2.9, 3.0), K.kutu(X, Y, Z, (.3, .2, 16.4), (3.6, 1.7, 2.7), 1.5), 1.4); d = cikar(d, elips(X, Y, Z, (.3, -2.6, 17.), (2.6, 1.6, 2.4)), .8)
        for a, b, c, r in PARM: k = birles(cubuk(X, Y, Z, a, b, r * 1.1, r * .92), cubuk(X, Y, Z, b, c, r * .98, r * .62), .3); d = birles(d, k, .55); d = birles(d, elips(X, Y, Z, b, (r * 1.12, r * 1.15, r * 1.0)), .5)
        return d + .5 * damar(X, Y, Z, .85, .30)
    return f


def heykel(g):
    ekle(g, govde_f, (-36, 70, -3), (36, 116, 64), .72, govde_renk, lambda p, n: DM); ekle(g, kafa_f, (-9, 74, 21 - HZ), (9, 94, 53 - HZ), .33, kafa_renk, lambda p, n: DM)
    for s in (-1, 1): ekle(g, el_f(s), (s * 13.3 - 9.6, 74, 8.5), (s * 13.3 + 9.6, 84.5, 32), .33, govde_renk, lambda p, n: DM)
    DIS = h('#a89a80')
    for i in range(9):   # ust disler
        x = (i - 4) * .84; b = 1.0 + .35 * (i % 2) + (.75 if i in (1, 7) else 0); y = 78.3 + .05 * x * x; q = 35.3 - HZ; g.boru([(x, y, q), (x, y, q - .6), (x, y + .1, q - b), (x, y + .15, q - .6 - b)], .43, kat_renk(DIS, g.r.uniform(.85, 1.1)), 8, DUZ, PR, .16)
    for s in (-1, 1):   # yanlardan sarkan dugumlu ipler
        TZ = 44 - HZ
        for k, L in ((0, 13.), (1, 9.5)): x, y = s * (6.9 + .35 * k), 80.4 + 1.5 * k; g.boru([(x, y, TZ), (x + s * .3, y - .2, TZ - L * .5), (x + s * .35, y - .2, TZ - L)], .17, h('#4a4048'), 6, BEZ); [g.boru([(x + s * .3, y - .2, TZ - L * q - .42), (x + s * .3, y - .2, TZ - L * q), (x + s * .3, y - .2, TZ - L * q + .42)], .40, h('#8d8078'), 8, DUZ, PR, .2, True) for q in (.4, .62, .84, 1.)]
    for s in (-1, 1):   # ahsap pranga: tahtalar + iki demir cember + zincir halkasi
        c = V((s * 13.35, 79.9, 0)); n = 16
        for i in range(n): a = 2 * math.pi * i / n; M = Matrix.Rotation(a, 3, 'Z'); g.kutu(c + M @ V((0, -4.25, 9.7)), (1.62, .8, 4.6), PARCA, kat_renk(TAHTA, g.r.uniform(.82, 1.12)), AHSAP, M)
        for z in (8.2, 11.3): g.boru([c + V((4.78 * math.cos(q * math.pi / 14), 4.78 * math.sin(q * math.pi / 14), z)) for q in range(29)], .34, DEMIR, 7, METAL)
        for i in range(8): a = math.pi * i / 4 + .2; [g.kutu(c + V((5.1 * math.cos(a), 5.1 * math.sin(a), z)), (.34, .34, .34), PARCA, kat_renk(DEMIR, 1.35), METAL, Matrix.Rotation(a, 3, 'Z')) for z in (8.2, 11.3)]
    a, b, n = V((-8.4, 78.4, 9.7)), V((8.4, 78.4, 9.7)), 13
    for i in range(n):   # zincir: iki pranga arasinda sarkar
        f = lambda t: a.lerp(b, t) - V((0, 0, 5.4 * 4 * t * (1 - t))); p, q = f(i / n), f((i + 1) / n); e = (q - p).normalized(); w = e.cross(V((0, 1, 0))).normalized() if i % 2 else V((0, 1, 0)); o = (p + q) / 2; g.boru([o + e * (.98 * math.cos(t * math.pi / 6)) + w * (.52 * math.sin(t * math.pi / 6)) for t in range(13)], .20, DEMIR, 6, METAL)


def cene(g):
    ekle(g, cene_f, (-7, 76, 20.5 - HZ), (7, 93, 31 - HZ), .33, kafa_renk, lambda p, n: DM); DIS = h('#a09278')
    for i in range(8): x = (i - 3.5) * .80; b = .9 + .35 * (i % 2) + (.6 if i in (0, 7) else 0); y = 79.1 + .05 * x * x; q = 28.2 - HZ; g.boru([(x, y, q), (x, y, q + .6), (x, y + .1, q + .3 + b), (x, y + .1, q + .7 + b)], .40, kat_renk(DIS, g.r.uniform(.85, 1.1)), 8, DUZ, PR, .15)


def goz(g, i):   # acilan goz: kapagin onune gecen kure, ic ice halkalar (dogrudan kose boyasi, kendinden hafif isikli)
    b, z = GOZ[i]; p, n = goz_yer(b, z, -.05); p = p - V((0, 0, HZ)); ox = V((-n.y, n.x, 0)); R = [(1.0, '#c9b8e6'), (.80, '#4b3a66'), (.72, '#b9a5de'), (.52, '#4b3a66'), (.45, '#b9a5de'), (.24, '#4b3a66'), (.17, '#d8c9f0'), (.07, '#1a1024')]; k = 22
    for j, (r, c) in enumerate(R):
        r2 = R[j + 1][0] if j + 1 < len(R) else 0; f = lambda q, t: p + ox * (1.42 * q * math.cos(t)) + V((0, 0, (.98 if math.sin(t) > 0 else .86) * q * math.sin(t))) + n * (1.12 * math.sqrt(max(0, 1 - q * q)))
        for e in range(k):
            t0, t1 = 2 * math.pi * e / k, 2 * math.pi * (e + 1) / k; Q = [f(r, t0), f(r, t1), f(r2, t1), f(r2, t0)] if r2 else [f(r, t0), f(r, t1), f(0, 0)]; g.yuz(Q, GZ, [(0, 0)] * len(Q), h(c), n)
    g.boru([f(1.02, 2 * math.pi * e / k) + n * .10 for e in range(k + 1)], .17, kat_renk(DEMIR, .55), 6, DUZ)   # goz kapaginin kenari


# ------------------------------------------------------------------ salonun esyasi
MANGAL = [(-13, 14), (13, 14), (-17, 31), (17, 31), (-23, 50), (23, 50), (-26, 70), (26, 70)]
def kaya_tasi(g, x, y, z, r, sd, yass=.7):
    R = random.Random(sd); D = [np.array([R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, .8)]) for _ in range(9)]; D = [q / np.linalg.norm(q) for q in D]; L = [R.uniform(.62, .95) for _ in D]
    def f(X, Y, Z):
        a, b, c = X / r, Y / r, Z / (r * yass); d = np.sqrt(a * a + b * b + c * c) - 1
        for e, l in zip(D, L): d = np.maximum(d, a * e[0] + b * e[1] + c * e[2] - l)
        return d * r * yass
    b = len(g.m); P, F, N, G = K.ag(f, (-r * 1.1,) * 3, (r * 1.1,) * 3, r * .26); t = KAYR[sd % 5] * 1.08; P = [V(p) + V((x, y, z)) for p in P]
    for q in F:
        n = sum((V(N[i]) for i in q), V((0, 0, 0))); ax = max(range(3), key=lambda i: abs(n[i])); k = [(1, 2), (0, 2), (0, 1)][ax]; g.yuz([P[i] for i in q], KY, [(P[i][k[0]] / 9, P[i][k[1]] / 9) for i in q], [tuple(np.clip(t * (.55 + .45 * N[i][2]) * (.7 + .3 * min(1, (P[i].z + .2) / r)), 0, 1)) for i in q])


def isikli(g, m, fn): b = len(g.m); fn(); g.m[b:] = [m] * (len(g.m) - b)


def esya(g, kati=False):
    R = random.Random(4)
    for i in range(26):   # heykelin yardigi levhalar: disa devrik kirik kaya halkasi
        a = 2 * math.pi * i / 26 + R.uniform(-.06, .06); r = R.uniform(19.5, 23.5); x, y = r * 1.42 * math.cos(a), SY + r * .98 * math.sin(a)
        if y < 121 and not (y < 84 and abs(x) < 20 and False): kaya_tasi(g, x, y, R.uniform(-.2, .7), R.uniform(1.7, 3.8), i, R.uniform(.55, 1.0))
    for i in range(30):   # duvar dibi moloz (yol ve toplanma yeri acik)
        x, y = R.uniform(-44, 44), R.uniform(10, 118)
        if abs(x) > 24 + 6 * R.random() and (x / 53) ** 2 + ((y - 66) / 64) ** 2 < .86: kaya_tasi(g, x, y, -.1, R.uniform(.7, 2.6), 40 + i, R.uniform(.5, .85))
    kaya_tasi(g, 0, -7.6, 4.6, 8.2, 77, .98)   # muhurlu kayanin ic yuzu
    for x, y in MANGAL:   # tas mangal: basamakli ayak + canak + kor
        don(g, x, y, [(1.15, -.3), (1.15, .25), (.8, .32), (.62, 1.0), (.75, 1.25), (1.35, 1.75), (1.42, 1.95), (1.2, 1.98), (.95, 1.72)], TAS_, 14, BETON, .8, kapak=False); g.m[-14 * 8:] = [KY] * (14 * 8)
        if not kati: isikli(g, KOR, lambda: [g.kutu((x + R.uniform(-.55, .55), y + R.uniform(-.55, .55), 1.74 + R.uniform(0, .2)), (.42, .34, .3), PARCA, (1, .5, .16), DUZ, Matrix.Rotation(R.uniform(0, 3), 3, 'Z')) for _ in range(12)])
    # muhur yeri: y = 52, ice ice oyulmus halka + dokuz isin (canavar burada cekilir)
    if not kati:
        for r0, r1, q in ((7.6, 7.95, .30), (6.7, 6.85, .34), (3.0, 3.25, .30)):
            for i in range(60): t0, t1 = 2 * math.pi * i / 60, 2 * math.pi * (i + 1) / 60; c = lambda r, t: V((r * math.sin(t), 52 + r * math.cos(t), .035)); g.duz([c(r1, t0), c(r0, t0), c(r0, t1), c(r1, t1)], ZM, kat_renk(TAS_, q), (0, 0, 1))
        for i in range(9): t = 2 * math.pi * i / 9; o = V((math.sin(t), math.cos(t), 0)); w = V((o.y, -o.x, 0)) * .13; c = V((0, 52, .035)); g.duz([c + o * 3.3 - w, c + o * 6.7 - w, c + o * 6.7 + w, c + o * 3.3 + w], ZM, kat_renk(TAS_, .32), (0, 0, 1))
    # pano kosesi (x 12, y 40): iki tomruk arasi tahta pano, harita ve aranan sayfalari; onunde tas masa, kasa sandigi, serit sancak
    P0 = V((14.6, 42.4, 0)); M = Matrix.Rotation(-.62, 3, 'Z'); q = lambda a, b, c: P0 + M @ V((a, b, c)); [g.boru([q(s * 2.5, 0, -.3), q(s * 2.45, .05, 3.7)], .17, TAHTAK, 8, AHSAP, PARCA, .13, True) for s in (-1, 1)]; g.kutu(q(0, 0, 2.15), (4.9, .12, 2.3), PARCA, TAHTA, AHSAP, M); g.kutu(q(0, 0, 3.42), (5.6, .5, .12), PARCA, TAHTAK, AHSAP, M)
    if not kati:
        g.kutu(q(-1.1, -.09, 2.2), (2.1, .03, 1.7), PARCA, h('#cdbb93'), DUZ, M); W = lambda pts, r, c: [g.kutu(q((a[0] + b[0]) / 2, -.115, (a[1] + b[1]) / 2), (math.dist(a, b) + r, .02, r), PARCA, c, DUZ, M @ Matrix.Rotation(-math.atan2(b[1] - a[1], b[0] - a[0]), 3, 'Y')) for a, b in zip(pts, pts[1:])]
        W([(-1.95, 1.7), (-1.5, 2.0), (-1.3, 2.5), (-.7, 2.6), (-.3, 2.95)], .05, h('#5b6f8a')); W([(-2.0, 2.6), (-1.5, 2.45), (-1.0, 1.9), (-.4, 1.6)], .04, h('#6d5a3c')); [g.kutu(q(x, -.12, z), (.13, .02, .13), PARCA, h('#a3281f'), DUZ, M @ Matrix.Rotation(.78, 3, 'Y')) for x, z in ((-1.5, 2.72), (-.75, 2.25), (-1.7, 1.75), (-.45, 1.95))]
        for i in range(6): x, z = .45 + (i % 3) * .72, 2.68 - (i // 3) * 1.0; g.kutu(q(x, -.09, z), (.56, .03, .78), PARCA, h('#d8caa6'), DUZ, M @ Matrix.Rotation(R.uniform(-.09, .09), 3, 'Y')); g.kutu(q(x, -.11, z + .1), (.34, .02, .38), PARCA, kat_renk(h('#6a5a55'), R.uniform(.7, 1.3)), DUZ, M); g.kutu(q(x, -.112, z - .26), (.4, .02, .05), PARCA, h('#3a2f2a'), DUZ, M); i in (1, 5) and [g.kutu(q(x, -.125, z), (.8, .02, .06), PARCA, h('#a3281f'), DUZ, M @ Matrix.Rotation(e, 3, 'Y')) for e in (.95, -.95)]
    S0 = V((18.6, 38.2, 0)); T = Matrix.Rotation(-1.05, 3, 'Z'); s_ = lambda a, b, c: S0 + T @ V((a, b, c)); g.kutu(s_(0, 0, .5), (1.9, 1.15, 1.0), PARCA, TAHTA, AHSAP, T); g.boru([s_(-.95, 0, 1.0), s_(.95, 0, 1.0)], .575, TAHTA, 12, AHSAP, PARCA, None, True); [g.kutu(s_(e, 0, .55), (.14, 1.22, 1.12), PARCA, DEMIR, METAL, T) for e in (-.7, .7)]; g.kutu(s_(0, -.6, .9), (.34, .1, .4), PARCA, h('#b0903e'), METAL, T)
    # serit sancaklar: kara bez, kizil bulut (girisin iki yaninda, sutunlardan sarkar)
    if not kati:
        for s in (-1, 1):
            X0, Y0, Z0 = s * 21.5, 26.5, 11.5; O = Matrix.Rotation(s * .55, 3, 'Z'); q = lambda a, b, c: V((X0, Y0, Z0)) + O @ V((a, b, c)); g.boru([q(-1.9, 0, 0), q(1.9, 0, 0)], .12, TAHTAK, 7, AHSAP); [g.boru([q(e * 1.7, 0, 0), q(e * .4, 0, 26)], .05, h('#8c7a5a'), 5, BEZ) for e in (-1, 1)]; n = 9; c = lambda i, e, k=0.: q(e * (1.55 - .04 * i), -.02 * i - .16 * math.sin(i * .9) * i / n - k, -.95 * i)
            for i in range(n):
                for k, nn in ((0., -1), (-.03, 1)): g.yuz([c(i, -1, k), c(i, 1, k), c(i + 1, 1, k), c(i + 1, -1, k)][::1 if nn < 0 else -1], PARCA, g.at(BEZ), kat_renk(h('#26222c'), 1.15 - .05 * (i % 2)), O @ V((0, nn, 0)))
            for y0, bo in ((2.6, 1.0), (5.9, .82)):   # bulut: bes yuvarlak + kuyruk, once ak cizgi sonra kizil
                for kal, ren, od in ((.13, h('#d9d2cc'), .05), (0., h('#a02828'), .08)):
                    for ax, az, ar in ((-.62, .05, .44), (-.12, .34, .50), (.45, .18, .46), (.12, -.2, .46), (-.35, -.24, .38), (.86, -.12, .28)):
                        f = lambda t, r: c((y0 - (az * bo + r * math.sin(t))) / .95, (ax * bo + r * math.cos(t)) / 1.5, od); r = ar * bo + kal; g.yuz([f(-2 * math.pi * j / 16, r) for j in range(16)], PARCA, [g.at(DUZ)[0]] * 16, ren, O @ V((0, -1, 0)))


def tepe_yarigi(g):   # tavandaki catlaktan giren ay isigi
    P = [(-5.2, 60, 1.2), (-3.0, 57.6, 1.7), (-.6, 58.8, 1.1), (1.8, 56.4, 2.1), (4.2, 58.2, 1.4), (6.8, 56.2, .8)]; z = lambda x, y: kubbe_z(x, y) - 4.2
    for (x0, y0, w0), (x1, y1, w1) in zip(P, P[1:]): g.yuz([(x0, y0 - w0, z(x0, y0)), (x1, y1 - w1, z(x1, y1)), (x1, y1 + w1, z(x1, y1)), (x0, y0 + w0, z(x0, y0))], AY, [(0, 0)] * 4, (.74, .82, 1.), (0, 0, -1))


def yap(ad, *f):
    g = Ag(5); g.kati = False
    for q in f: q(g)
    return bitir(g, ad)


def ic(): return yap('ic', magara, esya, tepe_yarigi)
def katilar():
    g = Ag(5); g.kati = True; ekle(g, magara_f, (-62, -14, -3.2), (62, 136, 66), 1.55, magara_renk, lambda p, n: KY); esya(g, True); return bitir(g, 'k')
def heykel_kati():
    g = Ag(5); ekle(g, govde_f, (-36, 70, -3), (36, 116, 64), 1.5, govde_renk, lambda p, n: DM); ekle(g, lambda X, Y, Z: yuz_f(X, Y, Z), (-9, 74, 21 - HZ), (9, 94, 53 - HZ), 1., kafa_renk, lambda p, n: DM); [ekle(g, el_f(s), (s * 13.3 - 9.6, 74, 0), (s * 13.3 + 9.6, 84.5, 32), .7, govde_renk, lambda p, n: DM) for s in (-1, 1)]; return bitir(g, 'k')


def uclar():   # parmak ucu (dunya olcusu): 0..4 viewer sagindaki el serce -> basparmak, 5..9 viewer solundaki el basparmak -> serce (yuzuk sirasi 空 南 北 三 玉 / 零 青 白 朱 玄)
    q = [V(p[2]) for p in PARM]; sol = [V((-13.3 + p.x, 79.8 + p.y, p.z)) for p in q]; sag = [V((13.3 - p.x, 79.8 + p.y, p.z)) for p in q]; return sag[::-1] + sol
