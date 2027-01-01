"""Kacak siginagi (2026-12-23 kullanici: "hala kodla uretiliyor kotu gorunuyor, distan ve icten tasarla").
Kaynak: refs/siginak (kayaligin arasina gomulu ahsap cephe, mumla yanan tas yuz, sargili sutunlar, sarkitlar) -> ortak dil, kopya degil.
dis: birbirine yaslanan iki kaya sivrisi, araya sikismis ahsap cephe, sivride gozcu yuvasi; esya_*: onundeki avlu (her parca kendi zeminine oturur).
ic: oyundaki oda noktalariyla ayni olcu (x, derinlik y, yukseklik z). alnina cizik atilmis alinliklar = kacaklik isareti."""
import sys, os, math; U = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [U, os.path.join(os.path.dirname(U), 'iwa2'), os.path.join(os.path.dirname(U), 'suna2')]
from binalar import *
import numpy as np, kaya as K
from kaya import gur, birles, cikar, cubuk, elips
TASLAR = [h(q) for q in ('#8d8273', '#a2937e', '#766c60', '#96897a', '#b0a08a')]; YOSUN, TOPR, TAHTA, TAHTAK, IP = h('#66743f'), h('#7d6a50'), h('#7c5e40'), h('#4a372a'), h('#a48f66')
BEZLER = [h(q) for q in ('#8b3a33', '#3f5563', '#6b6a45', '#5b3f5c', '#a07a3c')]; DEMIR, ALEV = h('#8c9196'), h('#ffb04a'); ISIK = 5


def isik(g, P, r, n=8, r2=None): b = len(g.m); g.boru(P, r, (1., .55, .16), n, DUZ, PARCA, r2, True); g.m[b:] = [ISIK] * (len(g.m) - b)   # kendi isigi olan parcalar (fener kagidi, mum alevi); BEZM bezlerin bolmesi (ikisi ayni iken butun bezler oyunda isik gibi parliyordu)
def mum(g, x, y, z, b=.16): g.kati or (g.boru([(x, y, z), (x, y, z + b)], .035, h('#efe6cf'), 6, DUZ), isik(g, [(x, y, z + b), (x, y, z + b + .05), (x, y, z + b + .13)], .028, 6, .004))
def ip(g, a, b, sark=.6, r=.03, n=8): a, b = V(a), V(b); g.kati or g.boru([a.lerp(b, i / n) - V((0, 0, sark * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)], r, IP, 5, BEZ)


def fener_(g, x, y, z, r=.27, ust=1.):   # iple asili kagit fener (z = orta)
    if g.kati: return
    b = r * 1.35; g.boru([(x, y, z + b), (x, y, z + b + ust)], .018, IP, 4, BEZ)
    for (a, p), (c, q) in zip(((-1, .55), (-.5, .95), (0, 1.05), (.5, .95)), ((-.5, .95), (0, 1.05), (.5, .95), (1, .55))): isik(g, [(x, y, z + a * b), (x, y, z + c * b)], r * p, 10, r * q)
    [g.boru([(x, y, z + s * b - .035), (x, y, z + s * b + .035)], r * .62, TAHTAK, 8, AHSAP, PARCA, None, True) for s in (-1, 1)]; [g.boru([(x, y, z + s * b * .5 - .012), (x, y, z + s * b * .5 + .012)], r * .98, TAHTAK, 10, DUZ) for s in (-1, 1)]


def alinlik(g, x, y, z, a=0., e=0.):   # kacak alinligi: bez serit + celik levha + boydan boya cizik (on = -Y)
    if g.kati: return
    R = Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(e, 3, 'Y'); T = lambda p, q, s: V((x, y, z)) + R @ V((p, q, s)); c = g.r.choice([h('#39424f'), h('#2f3b33'), h('#5b2f2b'), h('#3a3a3c')])
    g.kutu(T(0, 0, 0), (.62, .025, .13), PARCA, c, BEZ, R); [g.kutu(T(s * .33, 0, -.17), (.075, .02, .34), PARCA, c, BEZ, R) for s in (-1, 1)]; g.kutu(T(0, -.025, 0), (.34, .03, .13), PARCA, DEMIR, METAL, R); g.kutu(T(0, -.043, 0), (.32, .012, .018), PARCA, h('#26282b'), DUZ, R @ Matrix.Rotation(.12, 3, 'Y'))


def kaya_ekle(g, f, lo, hi, v, renk):
    P, F, N, G = K.ag(f, lo, hi, v); C = renk(P, N, G); u = OLC[BETON] * .7; P = [V(p) for p in P]
    for q in F:
        n = sum((V(N[i]) for i in q), V((0, 0, 0))); ax = max(range(3), key=lambda i: abs(n[i])); k = [(1, 2), (0, 2), (0, 1)][ax]; g.yuz([P[i] for i in q], BETON if ax < 2 else SIVA, [(P[i][k[0]] / u, P[i][k[1]] / u) for i in q], [tuple(C[i]) for i in q])


def tabaka(P, sd=0.):   # yatay kaya katmanlari: keskin gecisli 5 ton
    k = P[:, 2] / 1.9 + 1.6 * gur(P[:, 0] * .07, P[:, 1] * .07, P[:, 2] * .05 + sd) + 50; i = np.floor(k).astype(int); t = np.clip((k - i) * 5, 0, 1)[:, None]; T = np.array([c[:3] for c in TASLAR]); return T[(i * 3) % 5] * (1 - t) + T[(i * 3 + 3) % 5] * t


# ------------------------------------------------------------------ DIS
def sivri(X, Y, Z, c, e, H, R, us=1.25):
    t = np.clip(Z / H, -.3, 1.1); r = R * (1.08 - .74 * np.clip(t, 0, 1) ** us); return np.maximum(np.hypot(X - c[0] - e[0] * t, (Y - c[1] - e[1] * t)) - r, (Z - H) * .8)


def dis_f(X, Y, Z):
    d = birles(sivri(X, Y, Z, (10.2, 8.5), (-5.2, .5), 27., 9.2), sivri(X, Y, Z, (-10.6, 8.), (2.8, 1.), 20., 8.2, 1.05), 1.6); d = birles(d, sivri(X, Y, Z, (.5, 14.), (0, 0), 16.5, 9.6, 2.2), 2.2)
    for c, R, H in (((16.5, .5), 3.6, 5.2), ((-16.8, 1.), 3.8, 6.4), ((-7.6, -.6), 2.5, 3.2), ((18.5, 9.), 4.2, 8.)): d = birles(d, sivri(X, Y, Z, c, (.4, .6), H, R, 1.6), .9)
    q = Z / 2.7 + .9 * gur(X * .07, Y * .07, 4.); q = q - np.floor(q); d = d - 1.7 * gur(X * .12, Y * .12, Z * .07 + 3) - .65 * gur(X * .36, Y * .36, Z * .16) - .75 * (q - .45) + .9 * np.clip(.16 - np.abs(gur(X * .2 + 9, Y * .2, Z * .03)), 0, .16) / .16
    oy = K.kutu(X, Y, Z, (0, -5.4, 4.2), (4.35, 7.6, 6.2), 1.2); return cikar(oy, d, .5)


def dis_renk(P, N, G):
    c = tabaka(P) * (.34 + .72 * G)[:, None]; ust = np.clip((N[:, 2] - .55 + .35 * gur(*(P * .35).T)) * 3.2, 0, 1)[:, None]; al = np.clip(1.6 - P[:, 2] * .55 + gur(*(P * .5).T), 0, 1)[:, None] * .7
    c = c * (1 - ust) + np.array(YOSUN[:3]) * (.7 + .5 * G)[:, None] * ust; return c * (1 - al) + np.array(TOPR[:3]) * (.5 + .5 * G)[:, None] * al


def cephe(g):   # sivrilerin arasina sikismis iki katli derme catma cephe; on yuz y = 1.4
    y = 1.4; g.kutu((0, y + .5, 2.2), (9.4, .3, 4.8), PARCA, TAHTA, AHSAP)
    for i in range(0 if g.uzak else 17):   # dikey kalaslar: boylari ve tonlari tutmaz, yama tahtalar
        x = -4.25 + i * .53
        if abs(x) > 1.75: g.kutu((x, y + .28 + .03 * (i % 3), 2.15 + g.r.uniform(-.1, .1)), (.5, .1, 4.5 + g.r.uniform(-.2, .2)), PARCA, kat_renk(TAHTA, g.r.uniform(.72, 1.12)), AHSAP)
    for s in (-1, 1): g.kutu((s * .83, y + .2, 1.95), (1.62, .16, 3.7), PARCA, h('#6a4a34'), KAPI); g.boru([(s * 1.85, y + .05, -.4), (s * 1.8, y + .05, 4.3)], .2, TAHTAK, 7, AHSAP); g.boru([(s * 4.2, y, -.4), (s * 4.1, y, 8.6)], .24, TAHTAK, 7, AHSAP); g.boru([(s * .25, y + .06, 1.6), (s * .25, y + .06, 2.1)], .035, DEMIR, 5)
    g.boru([(-4.9, y - .05, 4.25), (4.9, y - .05, 4.45)], .26, TAHTAK, 7, AHSAP); [alinlik(g, -3.3 + i * .82, y - .34, 4.3 + .03 * i, 0, g.r.uniform(-.2, .2)) for i in range(9)]
    g.kutu((0, y - .55, 4.75), (9., 2.2, .16), PARCA, TAHTA, AHSAP); [g.boru([(x, y - 1.5, 4.7), (x, y - .1, 3.4)], .1, TAHTAK, 6, AHSAP) for x in (-3.4, 3.4)]   # galeri
    g.kutu((0, y + .55, 6.6), (8.6, .2, 3.6), PARCA, kat_renk(TAHTA, .82), AHSAP); [g.kutu((x, y + .42, 6.5), (1.7, .08, 1.5), PARCA, h('#e2b070') if x else TAHTAK, CAM if x else AHSAP) for x in (-2.6, 0, 2.6)]
    [g.boru([(x, y - 1.55, 4.8), (x, y - 1.55, 5.85)], .055, TAHTAK, 5, AHSAP) for x in np.linspace(-4.3, 4.3, 8)]; [g.boru([(-4.4, y - 1.55, z), (4.4, y - 1.55, z + .04)], .05, TAHTAK, 5, AHSAP) for z in (5.35, 5.85)]
    g.duz([(-4.9, y - 2.1, 7.9), (4.9, y - 2.1, 7.7), (4.6, y + 1.6, 9.9), (-4.7, y + 1.6, 10.)], KAYA, h('#6f6a63'), (0, -.5, 1)); g.duz([(-4.9, y - 2.1, 7.78), (4.9, y - 2.1, 7.58), (4.6, y + 1.6, 9.78), (-4.7, y + 1.6, 9.88)], PARCA, TAHTAK, (0, .5, -1)) if 0 else g.kutu((0, y - .25, 8.68), (9.5, 4.1, .1), PARCA, TAHTAK, AHSAP, Matrix.Rotation(math.atan2(2.2, 3.7), 3, 'X'))
    [g.kutu((x, y - .5 + g.r.uniform(-.6, .8), 8.95), (1.1, 1.5, .07), PARCA, kat_renk(TAHTA, .8), AHSAP, Matrix.Rotation(math.atan2(2.2, 3.7), 3, 'X') @ Matrix.Rotation(g.r.uniform(-.2, .2), 3, 'Z')) for x in (-2.9, .6, 3.1)]   # cati yamalari
    [fener_(g, s * 2.6, y - .75, 3.35, .24, .75) for s in (-1, 1)]; bez(g, [(-3.9, y - 1.62, 5.8), (-1.6, y - 1.62, 5.8)], [(-3.8, y - 1.75, 3.9), (-1.9, y - 1.75, 4.2)], BEZLER[0], n=6, m=5); bez(g, [(2., y - 1.62, 5.8), (3.6, y - 1.62, 5.8)], [(2.1, y - 1.7, 4.5), (3.5, y - 1.7, 4.2)], BEZLER[1], n=5, m=4)


def yuva(g):   # sol sivrinin omzunda gozcu yuvasi, ip merdiven, karsi kayaya gerili halatta yirtik kamuflaj bezleri
    x, y, z = -8.4, 1.6, 12.2; g.kutu((x, y, z), (4., 3.6, .18), PARCA, TAHTA, AHSAP); [g.boru([(x + sx * 1.5, y - 1.4, z), (x + sx * .9, y + 1.9, z - 3.2)], .13, TAHTAK, 6, AHSAP) for sx in (-1, 1)]
    for sx in (-1, 1): g.boru([(x + sx * 1.8, y - 1.6, z), (x + sx * 1.8, y - 1.6, z + 2.9)], .09, TAHTAK, 6, AHSAP); g.boru([(x + sx * 1.8, y + 1.5, z), (x + sx * 1.8, y + 1.5, z + 3.5)], .09, TAHTAK, 6, AHSAP); g.boru([(x + sx * 1.8, y - 1.6, z + 1.), (x + sx * 1.8, y + 1.5, z + 1.)], .05, TAHTAK, 5, AHSAP)
    g.kutu((x, y - .05, z + 3.2), (4.6, 4.1, .1), PARCA, h('#8a7448'), BEZ, Matrix.Rotation(.19, 3, 'X')); g.boru([(x - 1.8, y - 1.6, z + 1.), (x + .6, y - 1.6, z + 1.)], .05, TAHTAK, 5, AHSAP); fener_(g, x, y - 1.2, z + 2.2, .2, .5)
    for s in (-.28, .28): g.kati or g.boru([(x + 1.2 + s, y - 1.75, z), (x + 1.3 + s, y - 2.0, .1)], .025, IP, 4, BEZ)
    [g.boru([(x + .9 + .1 * k / 30, y - 1.76 - .24 * k / 30, z - .4 - k * .4), (x + 1.5 + .1 * k / 30, y - 1.76 - .24 * k / 30, z - .4 - k * .4)], .03, TAHTA, 5, AHSAP) for k in range(0 if g.uzak else 29)]
    a, b = V((-6.8, .6, 14.8)), V((6.6, .2, 15.6)); ip(g, a, b, 1.6, .045, 14)
    for i in range(0 if g.kati else 9): t = .08 + i * .1; p = a.lerp(b, t) - V((0, 0, 6.4 * t * (1 - t))); w = g.r.uniform(.35, .55); bez(g, [p - V((w, 0, 0)), p + V((w, 0, 0))], [p + V((-w * .8, 0, -g.r.uniform(.9, 2.1))), p + V((w * .7, 0, -g.r.uniform(.9, 2.1)))], h(['#6f6b4a', '#59603f', '#7b6a4d'][i % 3]), n=3, m=4)


def dis(uzak=False, kati=False):
    g = Ag(3, False, None, 27, 14, (0, 8), uzak); g.kati = kati; v = 1.25 if kati else 1.5 if uzak else .62; kaya_ekle(g, dis_f, (-23.5, -4.5, -5), (25.5, 25.5, 29.5), v, dis_renk); cephe(g); yuva(g); return bitir(g, 'dis')


def ates_cukuru(g, y0=0.):   # tas halka + kul + kutukler; alev oyunda
    for a in range(11): t = a * math.tau / 11; g.kati or g.kutu((1.15 * math.cos(t), y0 + 1.15 * math.sin(t), .14), (.5, .36, .4), BETON, kat_renk(TASLAR[a % 5], .8), None, Matrix.Rotation(t + 1.57 + .3 * (a % 3 - 1), 3, 'Z') @ Matrix.Rotation(.2 * (a % 2), 3, 'X'))
    g.kati or g.silindir(0, y0, .0, .06, 1.0, h('#2a2624'), BETON, 12); [g.boru([(.75 * math.cos(a), y0 + .75 * math.sin(a), .08), (-.15 * math.cos(a), y0 - .15 * math.sin(a), .5)], .1, h('#3c2a1f'), 7, AHSAP, PARCA, .08, True) for a in (.3, 1.7, 3.1, 4.4, 5.5) if not g.kati]


def kutuk(g, a, r=2.75, L=1.9, y0=0.):   # atese teget devrik kutuk oturak
    o = V((r * math.cos(a), y0 + r * math.sin(a), .26)); d = V((-math.sin(a), math.cos(a), 0)) * L / 2; g.boru([o - d, o + d], .26, TAHTA, 9, AHSAP, PARCA, .23, True)


ESYA = {}
def esya_(ad): return lambda f: ESYA.setdefault(ad, f)


@esya_('ates')
def _(g): ates_cukuru(g); [kutuk(g, k * math.pi / 2 + .4) for k in range(4)]; [g.boru([(.95 * math.cos(a), .95 * math.sin(a), 0), (.05 * math.cos(a), .05 * math.sin(a), 2.1)], .045, TAHTAK, 5, AHSAP) for a in (0, 2.09, 4.19)]; g.kati or (g.boru([(0, 0, 1.95), (0, 0, 1.3)], .015, DEMIR, 4), g.boru([(0, 0, .92), (0, 0, 1.08), (0, 0, 1.3)], .3, h('#35332f'), 12, METAL, PARCA, .27))


def cadir(g, c, a):   # egri dikmeli siperlik cadir: tek egik bez, icinde hasir + bohca
    [g.boru([(s * 1.5, -1.2, -.1), (s * 1.45, -1.1, 2.05)], .06, TAHTAK, 6, AHSAP) for s in (-1, 1)]; g.boru([(-1.75, -1.1, 2.03), (1.75, -1.1, 1.97)], .05, TAHTAK, 5, AHSAP)
    if g.kati: g.kutu((0, .3, .9), (3.3, .1, 3.4), PARCA, c, BEZ, Matrix.Rotation(-.95, 3, 'X')); return
    bez(g, [(-1.75, -1.35, 2.02), (1.75, -1.35, 1.96)], [(-1.9, 1.6, .02), (1.9, 1.6, .02)], c, n=8, m=8, sark=.16, alfa=(0, .15)); [bez(g, [(s * 1.72, -1.2, 1.95), (s * 1.86, 1.5, .1)], [(s * 1.8, -.9, .05), (s * 1.88, 1.45, .02)], kat_renk(c, .8), n=4, m=4, alfa=(0, .1)) for s in (-1, 1)]
    [ip(g, (s * 1.6, -1.2, 2.), (s * 2.3, -2.5, 0), .05, .02, 3) for s in (-1, 1)]; g.kutu((-.4, .1, .05), (1., 1.9, .07), PARCA, h('#b79f63'), BEZ); g.kutu((-.4, .55, .13), (.9, 1., .08), PARCA, BEZLER[a], BEZ); e.cuval(g, .95, .5, 0, .24, .42, BEZLER[(a + 2) % 5])


@esya_('cadir_a')
def _(g): cadir(g, h('#7d7350'), 0)
@esya_('cadir_b')
def _(g): cadir(g, h('#6a6448'), 1)


@esya_('ganimet')   # calinti mal: ortusu yarim acik sandiklar, ficilar, kirik kervan tekeri
def _(g):
    e.sandik(g, 0, 0, 0, 1.2, .9, .85, .1, None, TAHTA); e.sandik(g, 1.25, .1, 0, 1., .9, .7, -.2, None, AHS); e.sandik(g, .3, 0, .86, .9, .7, .6, .35, None, TAHTA); e.fici(g, -1.15, .1, 0, .38, 1.); e.fici(g, -1.2, -.8, 0, .36, .95); e.cuval(g, 1.9, -.6, 0, .3, .5)
    g.kati or bez(g, [(-.6, .5, 1.5), (.95, .5, 1.5)], [(-.7, -.62, .55), (1., -.7, .5)], BEZLER[3], n=6, m=6, sark=-.28, alfa=(0, .3)); r = .62; o = V((2.1, .3, .58)); T = lambda a, q=r: o + V((.18 * math.sin(a) * q, math.cos(a) * q, math.sin(a) * q))
    g.boru([T(i * math.tau / 14) for i in range(13)], .06, TAHTAK, 6, AHSAP); [g.boru([o, T(i * math.tau / 7)], .035, TAHTA, 5, AHSAP) for i in range(6)]


@esya_('kurutma')   # balik / et kurutma sehpasi
def _(g):
    [g.boru([(s * 1.3 + q, 0, 0), (s * 1.3 - q * .2, 0, 1.95)], .05, TAHTAK, 5, AHSAP) for s in (-1, 1) for q in (-.45, .45)]; g.boru([(-1.7, 0, 1.8), (1.7, 0, 1.84)], .045, TAHTAK, 5, AHSAP)
    for i in range(0 if g.kati else 8): x = -1.05 + i * .3; g.boru([(x, 0, 1.8), (x, 0, 1.62)], .008, IP, 4, BEZ); g.boru([(x, 0, 1.64), (x, 0, 1.45), (x, 0, 1.12)], .075, h('#a9694f') if i % 3 else h('#8f9aa0'), 6, DUZ, PARCA, .02)


@esya_('levha')   # yola bakan uyari diregi: cizik alinliklar + kirik mizrak
def _(g): g.boru([(0, 0, -.4), (.08, 0, 3.1)], .13, TAHTAK, 7, AHSAP, PARCA, .1, True); g.boru([(-.85, 0, 2.35), (.95, 0, 2.5)], .08, TAHTA, 6, AHSAP); [alinlik(g, -.55 + i * .55, -.13, 2.3 + .06 * i, 0, .1 - .1 * i) for i in range(3)]; [alinlik(g, .03, -.16, 1.8 - i * .42, 0, .15 * (-1) ** i) for i in range(2)]; ip(g, (-.8, 0, 2.3), (.9, 0, 2.45), .5, .02)


# ------------------------------------------------------------------ IC
SUTUN = ((-4.6, 16.), (6.2, 19.), (-4.6, 37.), (6.6, 39.5)); TEZ = [12.5 + 7 * i for i in range(5)]; KY = 49.9


def ic_f(X, Y, Z):
    n1 = gur(X * .16, Y * .16, Z * .2 + 5); n2 = gur(X * .45, Y * .45, Z * .5); n = 1.1 * n1 + .45 * n2; hava = K.kutu(X, Y, Z, (0, 30.6, 4.4), (14.9, 22.6, 8.2), 5.4); hava = birles(hava, K.kutu(X, Y, Z, (0, 4.2, 2.), (3.9, 6., 3.5), 1.6), 1.)
    for y in TEZ: hava = birles(hava, elips(X, Y, Z, (-14.6, y, 1.6), (2.9, 2.9, 3.2)), .7)
    hava = birles(hava, K.kutu(X, Y, Z, (14.2, 18., 2.2), (2.2, 8.2, 2.6), 1.), .6); d = -(hava - np.where(Y < 1.2, 0, n))
    for i, (x, y) in enumerate(SUTUN): t = np.abs(Z - 5.6) / 5.6; d = birles(d, np.hypot(X - x, Y - y) - .78 - .95 * np.clip(t, 0, 1.4) ** 3 - .18 * n2 - .12 * np.sin(Z * 2.6 + 2 * n1), .7)
    r = np.random.RandomState(4)
    for i in range(58):   # sarkit; dipteki sutunlara ve fener halatlarina girmez
        x, y, L = r.uniform(-13, 13), r.uniform(10, 48), r.uniform(1.2, 4.2) if i % 3 else r.uniform(3.5, 5.2); L = min(L, 2.6) if abs(x) < 4.5 else L; d = birles(d, cubuk(X, Y, Z, (x, y, 13.), (x + r.uniform(-.2, .2), y, 11.6 - L), .85, .05), .5)
    for i in range(16): s = 1 if i % 2 else -1; x, y = s * r.uniform(12.6, 14), r.uniform(27 if s > 0 else 10, 47); d = birles(d, cubuk(X, Y, Z, (x, y, -.5), (x, y, r.uniform(.7, 2.2)), .7, .06), .4) if s > 0 else d
    # arka duvarda kayadan yontulmus koruyucu yuz (bekci tanri): catik kas, oyuk gozler, disli agiz, kirik boynuz
    B = elips(X, Y, Z, (0, KY + 4., 5.4), (6.4, 4.1, 7.)); A = np.abs(X)
    for P in (cubuk(A, Y, Z, (4.9, KY + .9, 8.7), (.7, KY - .2, 6.9), .75, .7), cubuk(X, Y, Z, (0, KY + .3, 7.2), (0, KY - .5, 4.7), .5, .85), elips(A, Y, Z, (1.05, KY - .1, 4.55), (.75, .8, .55)), elips(A, Y, Z, (3.7, KY + .8, 4.4), (1.8, 1.3, 1.5)), elips(X, Y, Z, (0, KY + .9, .3), (3.6, 1.7, 1.3)), cubuk(A, Y, Z, (3.3, KY + .4, 3.0), (0, KY - .1, 3.5), .45, .5)): B = birles(B, P, .55)
    B = birles(B, np.where(X > 0, cubuk(X, Y, Z, (3.9, KY + 1.4, 10.), (6.3, KY + .2, 13.), 1., .35), cubuk(X, Y, Z, (-3.9, KY + 1.4, 10.), (-4.7, KY + 1., 11.), 1., .8)), .6); B = cikar(elips(A, Y, Z, (2.55, KY + .1, 6.15), (1.45, 1.6, .72)), B, .3); B = cikar(K.kutu(X, Y, Z, (0, KY + .4, 2.1), (3., 1.7, .85), .4), B, .25)
    for x, a in ((1.9, 1.), (.7, .7)): B = np.minimum(B, cubuk(A, Y, Z, (x, KY + .1, 3.), (x * 1.02, KY - .05, 3. - 1.35 * a), .34 * a, .05)); B = np.minimum(B, cubuk(A, Y, Z, (x * .8 + .6, KY + .15, 1.1), (x * .8 + .6, KY + .1, 1.1 + 1. * a), .3 * a, .05))
    B = B - .10 * n2 + .22 * np.clip(.05 - np.abs(gur(X * .3 + 3, Z * .3, 8.)), 0, .05) / .05; d = birles(d, B, .5); return np.minimum(d, Z)


def ic_renk(P, N, G):
    x, y, z = P.T; c = tabaka(P, 7.) * .74; zem = (N[:, 2] > .8) & (z < .3); g2 = gur(x * .3, y * .3, 2.); c = np.where(zem[:, None], np.array(TOPR[:3]) * (.86 + .3 * g2)[:, None], c); yol = np.clip(1.5 - np.abs(np.abs(x + 1.5 * np.sin(y * .2)) - 0) * .6, 0, 1) * zem; c = c * (1 + .18 * yol)[:, None]
    isl = np.exp(-(np.hypot(x, y - 23.) / 4.5) ** 2) * (z > 8); c = c * (1 - .65 * isl)[:, None]; yos = np.clip((gur(x * .22, y * .22, z * .3 + 9) - .28) * 3, 0, 1) * (z < 7) * ~zem; c = c * (1 - .55 * yos)[:, None] + np.array(YOSUN[:3]) * (.4 * yos)[:, None]
    yuz = (y > KY - 1.6) & (np.abs(x) < 6.6) & (z > .6); c = np.where(yuz[:, None], np.array(h('#9a8f80')[:3]) * (.95 + .25 * g2)[:, None], c); return c * (.3 + .78 * G)[:, None]


def tezgah(g, i, y):
    x = -9.4; c = BEZLER[i]; g.kutu((x, y, 1.0), (1.1, 3.4, .1), PARCA, TAHTA, AHSAP); g.kutu((x + .45, y, .5), (.08, 3.3, .95), PARCA, kat_renk(TAHTA, .75), AHSAP); [g.kutu((x + .5, y - 1.1 + 1.1 * k, .5), (.06, .12, .95), PARCA, TAHTAK, AHSAP) for k in range(3)]; g.kutu((x - .3, y, .45), (.4, 3.2, .06), PARCA, TAHTAK, AHSAP)
    for s in (-1, 1): g.boru([(x - 2., y + s * 1.8, 0), (x - 2., y + s * 1.8, 3.3)], .08, TAHTAK, 6, AHSAP); g.boru([(x + .85, y + s * 1.8, 0), (x + .85, y + s * 1.8, 2.7)], .07, TAHTAK, 6, AHSAP); g.boru([(x - 2., y + s * 1.8, 3.25), (x + 1.1, y + s * 1.8, 2.62)], .05, TAHTAK, 5, AHSAP)
    bez(g, [(x - 2.1, y + 2., 3.32), (x - 2.1, y - 2., 3.32)], [(x + 1.35, y + 2., 2.58), (x + 1.35, y - 2., 2.58)], c, n=8, m=8, sark=.14, alfa=(0, .1))
    for k in range(6): bez(g, [(x + 1.36, y + 1.98 - k * .66, 2.6), (x + 1.36, y + 1.36 - k * .66, 2.6)], [(x + 1.42, y + 1.92 - k * .66, 2.6 - .4 - .1 * (k % 2)), (x + 1.42, y + 1.42 - k * .66, 2.6 - .4 - .1 * (k % 2))], kat_renk(c, 1.35 if k % 2 else .85), n=2, m=2)
    fener_(g, x + 1.2, y + 1.9, 1.95, .2, .35); X = x - 3.1; [g.kutu((X, y, z), (.55, 3.6, .06), PARCA, TAHTAK, AHSAP) for z in (.5, 1.25, 2.)]; [g.kutu((X - .2, y + s * 1.8, 1.2), (.14, .1, 2.4), PARCA, TAHTAK, AHSAP) for s in (-1, 1)]   # oyuktaki raf
    if g.kati: return
    r = g.r; [mum(g, x + .3, y + s * 1.5, 1.05) for s in ((-1,) if i % 2 else (1,))]
    if i == 0:   # kara terzi: top top kumas, askida pelerinler, maske
        for z in (.53, 1.28, 2.03): [g.boru([(X - .05, y - 1.5 + k * .3, z + .1), (X + .25, y - 1.5 + k * .3, z + .1)], .11, BEZLER[(k + int(z * 3)) % 5], 8, BEZ, PARCA, None, True) for k in range(11)]
        [g.kutu((x + .05, y - 1.1 + k * .62, 1.1 + .07 * q), (.6, .46, .07), PARCA, kat_renk(BEZLER[(k + q) % 5], 1.1), BEZ) for k in range(3) for q in range(1 + k % 3 + 1)]; g.boru([(x - 1.2, y - 1.8, 2.75), (x - 1.2, y + 1.8, 2.75)], .03, TAHTAK, 5, AHSAP)
        for k in (-1.3, 1.25): bez(g, [(x - 1.2, y + k - .4, 2.72), (x - 1.2, y + k + .4, 2.72)], [(x - 1.25, y + k - .5, 1.35), (x - 1.25, y + k + .5, 1.3)], h('#25262c') if k < 0 else BEZLER[0], n=5, m=5)
    elif i == 1:   # kara silahci: duvarda kiliclar, kunai demetleri, dev bicak
        for k in range(7): yy = y - 1.5 + k * .5; g.boru([(X + .32, yy, 1.05), (X + .3, yy, 1.35)], .035, h('#2a2528'), 6, BEZ); g.kutu((X + .31, yy, 1.36), (.1, .14, .03), PARCA, h('#a58a4a'), METAL); g.boru([(X + .3, yy, 1.36), (X + .26, yy + .05, 2.35 + .12 * (k % 3))], .035, h('#b9bec2'), 4, METAL, PARCA, .01)
        g.kutu((x, y - .9, 1.07), (.8, 1.2, .03), PARCA, h('#3c2723'), BEZ)
        for k in range(10): xx, yy = x - .25 + (k % 2) * .42, y - 1.4 + (k // 2) * .25; g.boru([(xx - .12, yy, 1.1), (xx + .02, yy, 1.1)], .012, h('#2a2528'), 5, BEZ); g.boru([(xx + .02, yy, 1.1), (xx + .08, yy, 1.1), (xx + .22, yy, 1.1)], .03, h('#6f757b'), 4, METAL, PARCA, .004)
        for k in range(3): g.boru([(x, y + .35 + k * .4, 1.06), (x, y + .35 + k * .4, 1.08)], .15, h('#5e646a'), 4, METAL, PARCA, .12, True)
        silah_sehpa(g, x - 1.9, y + 2.9, 1.57)
    elif i == 2:   # kara parsomenci: raf raf rulo, tezgahta acik parsomen
        for z in (.53, 1.28, 2.03): [g.boru([(X - .15, y - 1.6 + k * .21, z + .09 + .17 * q), (X + .28, y - 1.6 + k * .21, z + .09 + .17 * q)], .075, h(['#d9caa0', '#b7a06d', '#9e4336', '#5c6f58'][(k * 7 + q * 3 + int(z)) % 4]), 7, BEZ, PARCA, None, True) for k in range(16) for q in range(2)]
        g.kutu((x, y + .5, 1.065), (.62, 1.5, .015), PARCA, h('#eadfbf'), BEZ); [g.boru([(x - .36, y + .5 + s * .78, 1.12), (x + .36, y + .5 + s * .78, 1.12)], .07, h('#8c3b30'), 8, AHSAP, PARCA, None, True) for s in (-1, 1)]; [g.kutu((x - .18 + (k % 3) * .17, y + .05 + (k // 3) * .16, 1.076), (.03, .1, .004), PARCA, h('#2b2522'), DUZ) for k in range(15)]
        [g.boru([(x - .4, y - 1.3 + k * .24, 1.13), (x + .3, y - 1.25 + k * .24, 1.13)], .07, h('#cdbb8c'), 7, BEZ, PARCA, None, True) for k in range(4)]
    elif i == 3:   # sozlesme ustasi: sirt boyu dev parsomen, muhur bezi, kafesler
        g.boru([(X + .5, y - 1., .05), (X + .35, y - 1., 2.5)], .3, h('#cdb98a'), 12, BEZ, PARCA, None, True); [g.boru([(X + .5 - .06 * z, y - 1., z), (X + .5 - .06 * z, y - 1., z + .12)], .33, h('#7c2f28'), 12, BEZ) for z in (.4, 1.2, 2.)]; g.kutu((x, y + .4, 1.065), (.85, 1.3, .015), PARCA, h('#e6dab8'), BEZ)
        c0 = V((x, y + .4, 1.08)); g.boru([c0 + V((.3 * math.cos(a), .3 * math.sin(a), 0)) for a in np.linspace(0, math.tau, 19)], .014, h('#7a1f1c'), 4, DUZ); [g.boru([c0, c0 + V((.42 * math.cos(a), .42 * math.sin(a), 0))], .01, h('#7a1f1c'), 4, DUZ) for a in np.linspace(0, math.tau, 8, False)]
        for k, yy in enumerate((y + .3, y + 1.3)): [g.boru([(X + .1 + .24 * math.cos(a), yy + .24 * math.sin(a), 1.3), (X + .1 + .24 * math.cos(a), yy + .24 * math.sin(a), 1.8), (X + .1, yy, 1.95)], .012, TAHTAK, 4, AHSAP) for a in np.linspace(0, math.tau, 10, False)]; g.silindir(X + .1, yy, 1.28, 1.33, .27, TAHTA, PARCA, 12); e.top(g, (X + .1, yy, 1.45), .12, h('#5f7a3d') if k else h('#8a6a4a'), 7, .8)
        for k in range(5): g.boru([(X - .1, y - .2 + k * .3, .62), (X + .25, y - .2 + k * .3, .62)], .09, h('#d2c193'), 7, BEZ, PARCA, None, True)
    else:   # kara cerrah: kavanozlar, tedavi masasi, asili otlar
        for z in (1.28, 2.03):
            for k in range(9): yy = y - 1.5 + k * .37; cc = h(['#6f9c7e', '#93a86a', '#8b6c9a', '#a8763f'][(k + int(z)) % 4]); g.boru([(X + .1, yy, z), (X + .1, yy, z + .26)], .1, cc, 9, DUZ, PARCA, None, True); g.boru([(X + .1, yy, z + .26), (X + .1, yy, z + .31)], .105, TAHTAK, 9, AHSAP, PARCA, None, True); k % 3 == 0 and e.top(g, (X + .19, yy, z + .13), .045, h('#efe9dc'), 6)
        for k in range(4): yy = y - 1.2 + k * .34; g.boru([(x + .1, yy, 1.05), (x + .1, yy, 1.33)], .11, h('#7fae94'), 10, DUZ, PARCA, None, True); e.top(g, (x + .2, yy, 1.2), .05, h('#efe9dc'), 6)
        g.kutu((x, y + .8, 1.07), (.7, .9, .02), PARCA, h('#d8d2c0'), BEZ); [g.boru([(x - .2, y + .5 + k * .13, 1.09), (x + .2, y + .5 + k * .13, 1.09)], .012, h('#b9bec2'), 4, METAL) for k in range(5)]; sedye(g, x - 1.6, y + 3.1, 1.57)
        for k in range(6): yy = y - 1.5 + k * .6; g.boru([(x + .3, yy, 2.5), (x + .3, yy, 2.3), (x + .3, yy, 2.02)], .02, h('#6d7a45'), 5, BEZ, PARCA, .1)


def ranza(g, y, k):
    x = 12.2; c = BEZLER[(k + 1) % 5]
    for s in (-1, 1): g.boru([(x - 1.25, y + s * 1.25, 0), (x - 1.25, y + s * 1.25, 3.3)], .08, TAHTAK, 6, AHSAP); g.boru([(x + 1.2, y + s * 1.25, 0), (x + 1.2, y + s * 1.25, 3.)], .08, TAHTAK, 6, AHSAP)
    for z in (.42, 1.95):
        g.kutu((x, y, z), (2.55, 2.4, .1), PARCA, TAHTA, AHSAP); g.kutu((x - 1.22, y, z + .12), (.07, 2.45, .24), PARCA, TAHTAK, AHSAP)
        if not g.kati: g.kutu((x, y, z + .13), (2.3, 1.7, .16), PARCA, h('#c6b78e'), BEZ); g.kutu((x + .85, y, z + .27), (.42, 1.1, .15), PARCA, h('#ddd4bd'), BEZ); g.kutu((x - .35, y + .05 * k, z + .24), (1.5, 1.8, .08), PARCA, c if z < 1 else BEZLER[(k + 3) % 5], BEZ, Matrix.Rotation(.05 * (k % 3 - 1), 3, 'Z'))
    [g.boru([(x - 1.38, y - 1. + .0, z), (x - 1.38, y - .45, z)], .03, TAHTA, 5, AHSAP) for z in (.75, 1.1, 1.45, 1.8)]; [g.boru([(x - 1.38, y - 1. + s * .55, 0), (x - 1.38, y - 1. + s * .55, 2.3)], .035, TAHTAK, 5, AHSAP) for s in (0, 1)]; k % 2 and bez(g, [(x - 1.3, y - 1.2, 3.2), (x - 1.3, y + .1, 3.2)], [(x - 1.3, y - 1.2, 2.2), (x - 1.3, y - .5, 2.15)], c, n=5, m=5)


def aranan(g, x, y, z, a=0., e_=0., carpi=False, yuz_=True):   # Bingo sayfasi: kagit + yuz lekesi + satirlar; carpi = ustu cizilmis
    if g.kati: return
    R = Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(e_, 3, 'Y'); T = lambda p, q, s: V((x, y, z)) + R @ V((p, q, s)); g.kutu(T(0, 0, 0), (.62, .015, .86), PARCA, h('#e4d7b2'), BEZ, R)
    if yuz_: g.kutu(T(0, -.012, .16), (.42, .012, .4), PARCA, h('#b9a884'), DUZ, R); g.kutu(T(0, -.02, .13), (.2, .012, .24), PARCA, h('#6b5743'), DUZ, R); g.kutu(T(0, -.026, .27), (.26, .012, .12), PARCA, h(['#2b2522', '#7c4a2a', '#8d8d86', '#5b2f2b'][int(abs(x * 13 + z * 7)) % 4]), DUZ, R)
    [g.kutu(T(-.04 * s, -.014, -.16 - .1 * s), (.44 - .08 * s, .01, .035), PARCA, h('#3a2f28'), DUZ, R) for s in range(3)]; carpi and [g.kutu(T(0, -.034, .05), (.84, .012, .05), PARCA, h('#a3221d'), DUZ, R @ Matrix.Rotation(s * .85, 3, 'Y')) for s in (-1, 1)]


def ic_esya(g):
    r = g.r; z0 = .5
    # tunel: kalas kapi, aralarindan sizan gunduz; maden dikmeleri
    g.kutu((0, .1, 2.7), (8.6, .2, 5.6), PARCA, kat_renk(TAHTA, .6), AHSAP); [g.kutu((-4. + i * .5, .24, 2.6), (.46, .1, 5.3), PARCA, kat_renk(TAHTA, r.uniform(.6, .95)), AHSAP) for i in range(17) if abs(-4. + i * .5) > 1.7 or g.uzak]
    [g.kutu((s * .8, .3, 1.85), (1.56, .14, 3.6), PARCA, h('#6a4a34'), KAPI) for s in (-1, 1)]; g.kutu((0, .42, 1.7), (2.9, .14, .24), PARCA, TAHTAK, AHSAP); g.kati or [g.boru([(p, .385, a), (p, .385, b)], .018, (1., .86, .6), 4, DUZ, BEZM) for p, a, b in ((0, .1, 3.6), (-1.66, .2, 3.4), (1.66, .3, 3.5), (-2.75, 1.2, 4.2), (3.25, .6, 3.1))]
    for y in (1.6, 4.4, 7.2):
        for s in (-1, 1): g.boru([(s * 3.3, y, -.1), (s * 3.1, y, 4.4)], .19, TAHTAK, 7, AHSAP); g.boru([(s * 3.12, y, 3.3), (s * 2.2, y, 4.35)], .1, TAHTAK, 6, AHSAP)
        g.boru([(-3.7, y, 4.45), (3.7, y, 4.55)], .21, TAHTAK, 7, AHSAP); fener_(g, 1.4 * (-1) ** int(y), y, 3.55, .22, .55)
    # alinlik panosu (salona girince sagda): her kacak kendi alinligini cizip asar
    g.kutu((8.2, 9.75, 2.3), (4.4, .14, 2.6), PARCA, TAHTA, AHSAP); [g.boru([(8.2 + s * 2.25, 9.72, 0), (8.2 + s * 2.25, 9.72, 3.8)], .1, TAHTAK, 6, AHSAP) for s in (-1, 1)]; [alinlik(g, 6.6 + (i % 5) * .8, 9.86, 3.2 - (i // 5) * .62, math.pi, r.uniform(-.16, .16)) for i in range(18) if i != 13]; fener_(g, 6.0, 10.2, 3.2, .2, .7)
    # orgut masasi
    g.kutu((0, 13.5, .75), (2.6, 1.4, .1), PARCA, TAHTA, AHSAP); [g.boru([(sx * 1.1, 13.5 + sy * .5, 0), (sx * 1.05, 13.5 + sy * .5, .72)], .08, TAHTAK, 6, AHSAP) for sx in (-1, 1) for sy in (-1, 1)]
    if not g.kati: g.kutu((0, 13.5, .81), (1.8, 1., .015), PARCA, h('#d9c795'), BEZ); [g.kutu((p, 13.5 + q, .822), (a, b, .008), PARCA, c, DUZ) for p, q, a, b, c in ((-.4, .1, .5, .3, h('#8fa06a')), (.35, -.15, .45, .4, h('#b08a5a')), (.1, .3, .9, .05, h('#5f8494')))]; [g.boru([(p, 13.5 + q, .82), (p, 13.5 + q, .98)], .02, h('#a3221d'), 5, DUZ, PARCA, .035, True) for p, q in ((-.3, .1), (.42, -.2), (.1, .28))]; mum(g, 1.1, 13.1, .8); g.boru([(-1.05, 13.8, .87), (-.6, 13.95, .87)], .06, h('#cdbb8c'), 7, BEZ, PARCA, None, True)
    # sutunlar: kalin halat + muhur kagitlari
    for i, (x, y) in enumerate(SUTUN):
        for z, q in ((2.3, 1.05), (4.3, .88)): g.kati or g.boru([(x + q * math.cos(a), y + q * math.sin(a), z + .08 * math.sin(3 * a)) for a in np.linspace(0, math.tau, 21)], .13, IP, 7, BEZ)
        for k in range(0 if g.kati else 9): a = k * .7 + i; g.kutu((x + 1.2 * math.cos(a), y + 1.2 * math.sin(a), 1.85), (.2, .015, .62), PARCA, h('#e4d7b2'), BEZ, Matrix.Rotation(a + math.pi / 2, 3, 'Z') @ Matrix.Rotation(.12, 3, 'X')); g.kutu((x + 1.215 * math.cos(a), y + 1.215 * math.sin(a), 1.88), (.05, .012, .4), PARCA, h('#7a1f1c'), DUZ, Matrix.Rotation(a + math.pi / 2, 3, 'Z') @ Matrix.Rotation(.12, 3, 'X'))
    # fener halatlari
    for k in range(7): y = 10. + k * 5.5; ip(g, (-13.6, y, 8.2), (13.6, y, 8.2), 1.5, .04, 14); [fener_(g, s * 3.2, y, 4.6 + .35 * ((k + s) % 3 - 1), .3, 1.9 - .35 * ((k + s) % 3 - 1)) for s in (-1, 1)]
    # ates: tas halka, kazan, kalas banklar
    ates_cukuru(g, 23.); [g.boru([(1.0 * math.cos(a), 23. + 1.0 * math.sin(a), 0), (0, 23., 2.05)], .05, TAHTAK, 5, AHSAP) for a in (0, 2.09, 4.19)]; g.kati or (g.boru([(0, 23., 2.), (0, 23., 1.15)], .016, DEMIR, 4), g.boru([(0, 23., .76), (0, 23., .95), (0, 23., 1.14)], .36, h('#35332f'), 14, METAL, PARCA, .33), g.silindir(0, 23., 1.08, 1.1, .32, h('#8d6a3c'), BETON, 14))
    for k in range(0 if g.kati else 4): a = k * math.pi / 2 + .4; R = Matrix.Rotation(a, 3, 'Z'); o = V((3.4 * math.cos(a), 23. + 3.4 * math.sin(a), 0)); g.kutu(o + V((0, 0, .42)), (.5, 2.2, .12), PARCA, TAHTA, AHSAP, R); [g.boru([o + R @ V((0, s * .75, 0)), o + R @ V((0, s * .75, .37))], .18, TAHTAK, 8, AHSAP) for s in (-1, 1)]
    [e.kilim(g, x, y, w, d, c, a) for x, y, w, d, c, a in ((0, 17.6, 2.6, 3.4, BEZLER[0], .1), (0, 30.6, 3., 4., BEZLER[1], -.08), (-6.6, 26.5, 1.7, 3., BEZLER[3], .05), (0, 38.5, 2.4, 5.4, BEZLER[0], 0.))]
    [tezgah(g, i, y) for i, y in enumerate(TEZ)]; [ranza(g, 12.2 + 2.95 * k, k) for k in range(5)]
    # erzak ve talim kosesi
    [e.sandik(g, x, y, z, 1., .95, .9, a, None, TAHTA if (x + y) % 2 else AHS) for x, y, z, a in ((12.6, 30., 0, .1), (12.5, 31.1, 0, -.1), (12.6, 30.5, .92, .3), (11.4, 30.2, 0, .05), (12.7, 32.4, 0, 0.), (12.6, 33.6, 0, .2), (12.7, 33., .92, -.2))]; [e.fici(g, x, y, 0, .42, 1.1) for x, y in ((11., 31.6), (11.2, 32.7), (10.9, 33.9))]; [e.cuval(g, x, y, 0, .32, .55) for x, y in ((10.2, 30.4), (10., 31.1), (10.4, 34.8), (11., 35.1))]; [e.kup(g, x, y, 0, .4, 1.) for x, y in ((12.9, 35.), (12.3, 35.8))]
    silah_sehpa(g, 12.2, 38., -1.57); talim_ = [e.talim_kuklasi(g, 10.6, 42., -.9), e.hedef(g, 12.8, 44.6, 1.4, .55, -1.2)]; g.kati or [aranan(g, 12.9 - .3 * i, 40. + .5 * i, 2., -1.4) for i in ()]
    # asma gecit (gozcu yolu)
    for i in range(38): x = -13.9 + i * .75; q = (i - 18.5) / 18.5; g.kutu((x, 30., 6.9 + .7 * q * q), (.66, 1.5, .08), PARCA, kat_renk(TAHTA, r.uniform(.75, 1.1)), AHSAP, Matrix.Rotation(-.05 * q, 3, 'Y')) if not g.kati else i % 19 == 0 and g.kutu((x + 7.1, 30., 7.05), (14.3, 1.5, .1), PARCA, TAHTA)
    [ip(g, (-14., 30. + s * .72, 8.7), (14., 30. + s * .72, 8.7), .7, .045, 16) for s in (-1, 1)]; [g.kati or g.boru([(x, 30. + s * .72, 6.9 + .7 * (x / 13.9) ** 2), (x, 30. + s * .72, 8. + .7 * (x / 13.9) ** 2)], .02, IP, 4, BEZ) for s in (-1, 1) for x in np.linspace(-12, 12, 13)]
    # simsarin kursusu
    g.kutu((0, 47.5, .25), (11., 8., .5), PARCA, kat_renk(TAHTAK, 1.1), AHSAP); [g.kati or g.kutu((-5.2 + i * .8, 47.5, .505), (.74, 7.9, .03), PARCA, kat_renk(TAHTA, r.uniform(.7, .95)), AHSAP) for i in range(14)]; g.yuz([(-2, 41.4, 0), (2, 41.4, 0), (2, 43.55, .52), (-2, 43.55, .52)], PARCA, g.at(AHSAP), TAHTA, (0, 0, 1)); [g.yuz([(s * 2, 41.4, 0), (s * 2, 43.55, .52), (s * 2, 43.55, 0)], PARCA, g.at(AHSAP)[:3], TAHTAK, (s, 0, 0)) for s in (-1, 1)]
    [g.boru([(-1.98, 41.5 + k * .42, .05 + k * .1), (1.98, 41.5 + k * .42, .05 + k * .1)], .03, TAHTAK, 4, AHSAP) for k in range(5)]
    g.kutu((0, 46., 1.28), (3.2, 1.5, .12), PARCA, TAHTA, AHSAP); g.kutu((0, 45.4, .88), (2.9, .08, .7), PARCA, TAHTAK, AHSAP); [g.kutu((s * 1.4, 46., .88), (.12, 1.3, .76), PARCA, TAHTAK, AHSAP) for s in (-1, 1)]
    if not g.kati:
        g.kutu((-.1, 46., 1.35), (1.7, 1., .015), PARCA, h('#d9c795'), BEZ); [mum(g, x, y, 1.34, b) for x, y, b in ((1.3, 46.45, .2), (1.42, 46.25, .12), (-1.4, 46.4, .16))]; [g.kutu((x, 45.7 + .1 * i, 1.355 + .012 * i), (.42, .56, .012), PARCA, h('#e4d7b2'), BEZ, Matrix.Rotation(.3 * i - .4, 3, 'Z')) for i, x in enumerate((-1., -.85, .9))]; g.kutu((1.05, 46.15, 1.42), (.34, .46, .13), PARCA, h('#1f1d1f'), BEZ); [g.boru([(.35 + .13 * i, 45.55, 1.34), (.35 + .13 * i, 45.55, 1.34 + .05 * (1 + i % 3))], .06, h('#c9a24a'), 8, METAL, PARCA, None, True) for i in range(4)]
        g.kutu((0, 47.55, .98), (.9, .8, .08), PARCA, TAHTA, AHSAP); g.kutu((0, 47.93, 1.75), (.95, .08, 1.5), PARCA, TAHTAK, AHSAP); [g.boru([(sx * .38, 47.55 + sy * .33, .5), (sx * .38, 47.55 + sy * .33, .96)], .045, TAHTAK, 5, AHSAP) for sx in (-1, 1) for sy in (-1, 1)]
        for s in (-1, 1):   # tas yuzun gozlerinde ve onunde mumlar
            [mum(g, s * (2.55 + d), KY + .35 + abs(d) * .3, 5.62, .2 + b) for d, b in ((-.5, 0), (0, .16), (.45, .05))]; [mum(g, s * (4.1 + .25 * k), 50.1 - .2 * (k % 2), .52, .12 + .09 * (k % 3)) for k in range(5)]; e.sandik(g, s * 4.6, 45.2, .5, 1.1, .8, .7, .2 * s, None, TAHTA); bez(g, [(s * 5.1 - .55, 44.4, 4.6), (s * 5.1 + .55, 44.4, 4.6)], [(s * 5.1 - .5, 44.4, 1.7), (s * 5.1 + .5, 44.4, 1.5)], BEZLER[0], n=5, m=7)
    for s in (-1, 1): g.boru([(s * 5.1, 44.45, 0), (s * 5.1, 44.45, 4.75)], .1, TAHTAK, 6, AHSAP); g.boru([(s * 5.1 - .75, 44.42, 4.62), (s * 5.1 + .75, 44.42, 4.62)], .05, TAHTAK, 5, AHSAP); fener_(g, s * 3.7, 48.2, 3.3, .28, 4.5)
    # is panosu (solda) + Bingo duvari (sagda)
    for x, w in ((-7.5, 2.9), (8.6, 4.4)): yy = 45. if x < 0 else 45.6; [g.boru([(x + s * w * .48, yy + .1, 0), (x + s * w * .48, yy + .1, 3.4)], .1, TAHTAK, 6, AHSAP) for s in (-1, 1)]; g.kutu((x, yy, 1.95), (w, .1, 2.2), PARCA, TAHTA, AHSAP); g.kutu((x, yy - .25, 3.4), (w + .7, .95, .09), PARCA, TAHTAK, AHSAP, Matrix.Rotation(.25, 3, 'X'))
    [aranan(g, -8.35 + (k % 3) * .85, 44.92, 2.45 - (k // 3) * .95, 0, r.uniform(-.08, .08), False, k % 2 == 0) for k in range(6)]; [aranan(g, 6.95 + (k % 5) * .82, 45.52, 2.48 - (k // 5) * .98, 0, r.uniform(-.09, .09), k in (1, 4, 7)) for k in range(10)]; fener_(g, -6., 44.6, 2.7, .2, .6); fener_(g, 6.3, 45.1, 2.7, .2, .6)


def ic(uzak=False, kati=False):
    g = Ag(5, False, None, 13, 20, (0, 26), kati); g.kati = kati; kaya_ekle(g, ic_f, (-20, -1.5, -1.), (20, 56.5, 15.5), 1.1 if kati else .5, ic_renk); ic_esya(g); return bitir(g, 'ic')


def esya(ad, kati=False): g = Ag(sum(map(ord, ad)), False, None, 3, 2, (0, 0), kati); g.kati = kati; ESYA[ad](g); return bitir(g, ad)
