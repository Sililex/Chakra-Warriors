"""KOY TALIM SAHALARI (2026-12-25, kullanici: "oyundaki tum koylerin guzel bi training grounds'i olmali"): her koyun sahasi kendi takimi (renk, doku) ve kendi fikri.
Orijin = sahanin ortasi, zemin z 0; on (-Y) = giris. BOS kalacak yer: |x| < 8, -15 < y < 3 (oyunun vurulabilir kuklalari y 0'da x -5 / 0 / 5; etkilesim noktasi y -12).
Uzerine cikilan her sey carpismaya girsin diye kalin: silindir r >= .3, kutunun uzun kenari >= 1.3."""
import math
from binalar import *
import esya as _e
from mathutils import noise as _n
T_ = {}
HASIR, IPR, TOP = h('#d3b06a'), h('#cdb78a'), h('#b99a6b')


def talim(koy):
    def d(fn): T_[koy] = fn; return fn
    return d


def saha(g, r, c, n=40, z=.06, dalga=.05, m=SIVA, t=0.):
    """basilmis toprak / tas zemin: kenari duzgun daire degil, icten disa ton farki"""
    R = [r * (1 + dalga * math.sin(3 * i * math.tau / n + t) + dalga * .6 * math.sin(7 * i * math.tau / n + 2 * t)) for i in range(n)]
    P = lambda i, k, zz: V((math.sin(i * math.tau / n) * R[i % n] * k, -math.cos(i * math.tau / n) * R[i % n] * k, zz)); H_ = ((0., .55, 1.06, 1.02), (.55, .86, 1.02, .95), (.86, 1., .95, .74))
    for i in range(n):
        for a, b, p, q in H_:
            Q = [P(i, a, z), P(i, b, z), P(i + 1, b, z), P(i + 1, a, z)] if a else [V((0, 0, z)), P(i, b, z), P(i + 1, b, z)]; k = [p, q, q, p] if a else [p, q, q]
            g.yuz(Q, m, [(v.x / 9, v.y / 9) for v in Q], [kat_renk(c, e) for e in k], (0, 0, 1))
        A, B2 = P(i, 1, z), P(i + 1, 1, z); g.yuz([A, B2, V((B2.x * 1.012, B2.y * 1.012, -.5)), V((A.x * 1.012, A.y * 1.012, -.5))], m, [(0, 0), (.1, 0), (.1, .06), (0, .06)], kat_renk(c, .62), (A.x + B2.x, A.y + B2.y, 0))


def kaya(g, x, y, r, b, c, s=0, z=-.2, n=11, m=6, us=.55, mat=SIVA):
    """elle yontulmus gibi iri kaya: gurultulu, tepesi yassi, dibi genis"""
    if g.uzak: n, m = 8, 4
    def p(i, j):
        a, t = i * math.tau / n, j / m; k = r * (1.08 - .5 * t ** 2.2) if t < 1 else r * us
        q = 1 + .24 * _n.noise(V((math.cos(a) * 1.3 + s, math.sin(a) * 1.3, t * 2.1 + s * .7))); return V((x + math.cos(a) * k * q, y + math.sin(a) * k * q, z + (b - z) * (t + .06 * _n.noise(V((i * .9, t * 3, s))) * (t < 1))))
    X = [[p(i % n, j) for i in range(n)] for j in range(m + 1)]; O = V((x, y, 0))
    for j in range(m):
        for i in range(n):
            Q = [X[j][i], X[j][(i + 1) % n], X[j + 1][(i + 1) % n], X[j + 1][i]]; o = sum(Q, V((0, 0, 0))) / 4; k = .72 + .34 * j / m + .1 * _n.noise(V((i * .7, j * .8, s + 4)))
            g.yuz(Q, mat, [((i + a) / n * r * .7, (j + e) / m * b / 9) for a, e in ((0, 0), (1, 0), (1, 1), (0, 1))], kat_renk(c, k), o - O - V((0, 0, o.z)))
    g.yuz(X[m], mat, [(v.x / 9, v.y / 9) for v in X[m]], kat_renk(c, 1.14), (0, 0, 1))


def kutuk(g, x, y, b, r=.42, c=None, ip=None, z=-.3):
    """uzerine cikilan dikili kutuk: halkali kesik ust, iki sira ip"""
    c = c or AHS; g.boru([(x, y, z), (x, y, b * .5), (x, y, b)], r * 1.05, c, 12, AHSAP, PARCA, r); g.yuz([(x + r * math.cos(i * math.tau / 12), y + r * math.sin(i * math.tau / 12), b) for i in range(12)], PARCA, [g.at(AHSAP, .5 + .4 * math.cos(i * math.tau / 12), .5 + .4 * math.sin(i * math.tau / 12))[0] for i in range(12)], kat_renk(TOP, 1.12), (0, 0, 1))
    if ip and not g.uzak: [g.boru([(x, y, e), (x, y, e + .12)], r * 1.1, ip, 12, BEZ) for e in (b - .34, b - .18) if e > .1]


def cubuk(g, a, b, r=.07, c=None, n=7, r2=None): g.boru([V(a), V(b)], r, c or AHSK, n, AHSAP, PARCA, r2)


def ip(g, a, b, sark=.3, r=.03, c=IPR, k=7):
    a, b = V(a), V(b); g.boru([a.lerp(b, i / k) - V((0, 0, sark * 4 * (i / k) * (1 - i / k))) for i in range(k + 1)], r, c, 5, BEZ)


def torba(g, x, y, zt, L=1.4, r=.3, c=HASIR, bag=None):
    """ipte asili hasir torba"""
    g.boru([(x, y, zt), (x, y, zt - .7)], .025, IPR, 5, BEZ); z = zt - .7; g.boru([(x, y, z), (x, y, z - .15), (x, y, z - L * .5), (x, y, z - L + .15), (x, y, z - L)], r, c, 12, BEZ, PARCA, r); g.duz([(x + r * math.cos(i * math.tau / 12), y + r * math.sin(i * math.tau / 12), z - L) for i in range(12)], SIVA, kat_renk(c, .6), (0, 0, -1))
    [g.boru([(x, y, z - q), (x, y, z - q - .07)], r * 1.07, bag or IPR, 12, BEZ) for q in (.2, L * .5, L - .28)]


def makara(g, x, y, a, b=1.7, c=None):
    """makiwara: egik yay tahtasi + ustunde hasir ped"""
    R, T = yerel(x, y, a); g.kutu(T(0, .05, b / 2), (.24, .09, b + .3), PARCA, c or AHS, AHSAP, R @ Matrix.Rotation(-.06, 3, 'X')); g.kutu(T(0, -.06, b - .22), (.3, .14, .42), PARCA, HASIR, BEZ, R); g.kutu(T(0, .14, .1), (.9, .5, .3), PARCA, AHSK, AHSAP, R)


def gong(g, x, y, a, c, r=.8, cc=h('#b08a3e')):
    R, T = yerel(x, y, a); [cubuk(g, T(s * 1.25, 0, -.2), T(s * 1.25, 0, 3.), .12, c, 8) for s in (-1, 1)]; cubuk(g, T(-1.6, 0, 2.9), T(1.6, 0, 2.9), .12, c, 8)
    for q, k, d in ((1., 1., 0.), (.8, .84, -.03), (.34, 1.14, -.06)): g.boru([T(0, .07, 1.65), T(0, -.07 + d, 1.65)], r * q, kat_renk(cc, k), 20, METAL, PARCA, None, True)
    [ip(g, T(s * .5, 0, 2.85), T(s * .5, 0, 1.65 + r * .8), 0., .025) for s in (-1, 1)]


def davul(g, x, y, a, c, r=.8, L=1.1):
    """ayakli savas davulu"""
    R, T = yerel(x, y, a); g.boru([T(0, -L / 2, 1.5), T(0, -L * .2, 1.5), T(0, L * .2, 1.5), T(0, L / 2, 1.5)], r, c, 18, AHSAP, PARCA, r); g.boru([T(0, -L * .2, 1.5), T(0, L * .2, 1.5)], r * 1.09, c, 18, AHSAP)
    for s in (-1, 1): g.boru([T(0, s * L / 2, 1.5), T(0, s * (L / 2 + .02), 1.5)], r * .97, h('#e8dcc0'), 18, BEZ, PARCA, None, True); g.boru([T(0, s * (L / 2 - .08), 1.5), T(0, s * (L / 2 - .02), 1.5)], r * 1.04, h('#2e2a2a'), 18, DUZ)
    for s in (-1, 1): cubuk(g, T(s * .9, -.4, 0), T(s * .55, 0, 1.), .09, AHSK); cubuk(g, T(s * .9, .4, 0), T(s * .55, 0, 1.), .09, AHSK)
    cubuk(g, T(-.9, 0, .4), T(.9, 0, .4), .07, AHSK)


def platform(g, x, y, z, w, d, c, a=0., kal=.24, ayak=True, cc=None):
    """tahta tahta doseme + ayaklar"""
    R, T = yerel(x, y, a); n = max(1, round(w / (99 if g.uzak else .55)))
    for i in range(n): g.kutu(T(-w / 2 + (i + .5) * w / n, 0, z - kal / 2), (w / n - (0 if g.uzak else .03), d + g.r.uniform(-.08, .08), kal), PARCA, kat_renk(c, g.r.uniform(.88, 1.1)), AHSAP, R)
    if ayak:
        for sx in (-1, 1):
            for sy in (-1, 1): cubuk(g, T(sx * (w / 2 - .25), sy * (d / 2 - .25), -.4), T(sx * (w / 2 - .25), sy * (d / 2 - .25), z - kal), .13, cc or AHSK, 8)
        if z > 1.6: [cubuk(g, T(s * (w / 2 - .25), -(d / 2 - .25), .2), T(s * (w / 2 - .25), d / 2 - .25, z - .3), .06, cc or AHSK, 6) for s in (-1, 1)]


def bank(g, x, y, a, L=2.6, c=None): R, T = yerel(x, y, a); g.kutu(T(0, 0, .42), (L, .42, .09), PARCA, c or AHS, AHSAP, R); [g.kutu(T(s * (L / 2 - .3), 0, .18), (.12, .38, .44), PARCA, AHSK, AHSAP, R) for s in (-1, 1)]


def hedef(g, x, y, z=1.4, r=.6, a=0.): _e.hedef(g, x, y, z, r, a)


def kilic(g, x, y, b=1.5, a=0., yat=.12, c=h('#aab0b6'), sap=h('#3a3536')):
    """yere saplanmis kilic"""
    R, T = yerel(x, y, a); q = lambda e: T(yat * e, 0, e); g.kutu(q(b * .36), (.085, .02, b * .8), PARCA, c, METAL, R @ Matrix.Rotation(math.atan(yat), 3, 'Y')); g.kutu(q(b * .76), (.22, .07, .04), PARCA, h('#8d7440'), METAL, R); g.boru([q(b * .77), q(b)], .032, sap, 6, BEZ)


# ------------------------------------------------------------------------------------------------ KUSA: dev mantar acikligi
@talim('kusa')
def _(g):
    saha(g, 19.5, h('#a89468'), dalga=.07, t=1.)
    def mantar(x, y, b, r, c, s):   # sapi siskin, sapkasi yassi: tepesine basilir
        E = [(r * .30, -.4), (r * .25, b * .22), (r * .17, b * .62), (r * .2, b * .9)]; don(g, x, y, E, h('#dccfae'), 12 if not g.uzak else 8, SIVA, .72); u = r * .5
        don(g, x, y, [(r * .2, b * .86), (r * .72, b * .8), (r * .98, b * .86)][::-1], h('#b7a47c'), 18, SIVA, .7); don(g, x, y, [(r * .98, b * .86), (r, b * .93), (r * .86, b + u * .1), (r * .55, b + u * .24), (0.02, b + u * .28)], c, 18, SIVA, .86)
        if not g.uzak:
            for i in range(9):
                a, k = s + i * 2.4, (.3 + .55 * ((i * .618) % 1)) * r; zz = b + u * (.27 - .24 * (k / r) ** 2.4); g.boru([(x + k * math.cos(a), y + k * math.sin(a), zz - .05), (x + k * math.cos(a), y + k * math.sin(a), zz + .035)], .11 * r * (1 - .4 * (i % 3) / 2), h('#eadfc0'), 9, DUZ, PARCA, None, True)
    KZ, YS, KH = h('#a4483a'), h('#6d8c56'), h('#b98448')
    for x, y, b, r, c, s in ((-15.4, 4.2, 1.5, 2.1, KH, 1.), (-13.2, 9.2, 3., 2.5, KZ, 2.), (-8.2, 13.6, 4.8, 2.9, YS, 3.), (-1.4, 16.2, 6.8, 3.4, KZ, 4.), (6., 15., 4.9, 2.6, KH, 5.), (11.6, 11.4, 3.1, 2.3, YS, 6.), (15.4, 6.6, 1.6, 1.9, KZ, 7.)): mantar(x, y, b, r, c, s)
    for i in range(13):   # kesilmis ve kesilmemis bambu sirasi: kilic talimi
        x, y = 12.4 + (i % 4) * 1.25 + .4 * math.sin(i * 7), -9.6 + (i // 4) * 1.7 + .3 * math.cos(i * 5); kes = i % 3 == 0; b = (1.1 + .5 * ((i * .37) % 1)) if kes else 5.2 + 1.6 * ((i * .61) % 1); m = 2 if kes else 6
        for k in range(m): z0, z1 = b * k / m, b * (k + 1) / m; g.boru([(x + .05 * z0, y, z0 - (.3 if k == 0 else 0)), (x + .05 * z1, y, z1 - .03)], .1, kat_renk(h('#8fa452'), .9 + .12 * (k % 2)), 7, DUZ); g.boru([(x + .05 * z1, y, z1 - .05), (x + .05 * z1, y, z1 + .02)], .118, h('#b7bf74'), 7, DUZ)
        if not kes: [_e.yaprak(g, x + .05 * e, y, e, 5, 1.1, .16, h('#7e9a48'), .7) for e in (b * .62, b * .82, b)]
    for i, (x, y) in enumerate(((-13.8, -8.6), (-15.2, -5.6), (-15.8, -2.4))): hedef(g, x, y, 1.45, .62, 1.05 + i * .12)
    silah_sehpa(g, -9.8, -13., .5); [kutuk(g, 9.4 + i * 1.3, 3.8 + .8 * math.sin(i * 2.2), .55 + .28 * i, .4, None, h('#6d8c56')) for i in range(4)]
    bank(g, 9.8, -14.4, -.6); bayrak_direk(g, -6.2, -16.6, 5., YES); bayrak_direk(g, 6.2, -16.6, 5., YES)


# ------------------------------------------------------------------------------------------------ OTO: yanki avlusu
@talim('oto')
def _(g):
    saha(g, 19., h('#7f8078'), m=BETON, dalga=.02)
    for r, k in ((5.2, .7), (9.6, .74), (14.2, .7)):   # ses dalgasi gibi ic ice halkalar (zemine gomulu)
        n = 44
        for i in range(n): P = [V((q * math.sin(a), -q * math.cos(a), .085)) for a, q in ((i * math.tau / n, r), (i * math.tau / n, r + .34), ((i + 1) * math.tau / n, r + .34), ((i + 1) * math.tau / n, r))]; g.duz(P, BETON, kat_renk(CT, k + .25), (0, 0, 1))
    N = 17   # arkada yanki duvari: yukselip alcalan ses borulari, agizlari acik
    for i in range(N):
        a = math.pi * (.62 + .76 * i / (N - 1)); x, y = 16.6 * math.sin(a), -16.6 * math.cos(a); q = 1 - abs(i - (N - 1) / 2) / ((N - 1) / 2); b = 2.2 + 6.4 * q ** 1.4 + .5 * math.sin(i * 2.1); r = .62 + .22 * q
        g.silindir(x, y, -.5, .5, r * 1.3, TS, BETON, 12); g.boru([(x, y, .4), (x, y, b * .5), (x, y, b)], r, kat_renk(CTK if i % 2 else CT, 1.15), 14, METAL); g.boru([(x, y, b - .02), (x, y, b + .2)], r * 1.16, h('#8f7a4c'), 14, METAL); g.duz([(x + r * .98 * math.cos(t * math.tau / 14), y + r * .98 * math.sin(t * math.tau / 14), b + .08) for t in range(14)], SIVA, h('#14161a'), (0, 0, 1))
        d = V((-x, -y, 0)).normalized(); o = V((x, y, 1.5)) + d * r; g.kutu(o, (.5 * r, .1, .7), PARCA, h('#14161a'), DUZ, Matrix.Rotation(math.atan2(d.x, -d.y), 3, 'Z'))
        if not g.uzak: g.boru([(x, y, b * .62), (x, y, b * .62 + .14)], r * 1.05, h('#8f7a4c'), 14, METAL)
    for s in (-1, 1):   # canli ip parkuru: dokunmadan gec (sessiz adim talimi)
        X = s * 12.6
        for y in (-9.5, -4.5, .5): [cubuk(g, (X + q * 1.7, y, -.3), (X + q * 1.7, y, 2.7), .13, DK, 8) for q in (-1, 1)]; cubuk(g, (X - 2., y, 2.62), (X + 2., y, 2.62), .11, DK, 8)
        for j, y in enumerate((-9.5, -7., -4.5, -2., .5)):
            for k in range(3):
                x, z = X - 1.2 + k * 1.2, 1.15 + .5 * ((j * 2 + k * 3) % 4) / 3; ust = 2.6 if j % 2 == 0 else 2.45; cubuk(g, (x, y, ust), (x, y, z + .2), .018, IPR, 4); don(g, x, y, [(.17, z - .12), (.14, z + .05), (.08, z + .17), (.02, z + .22)], h('#a88a44'), 10, SIVA, .8)
            if j % 2: ip(g, (X - 1.7, y - 2.5, 2.6), (X - 1.7, y + 2.5, 2.6), .15); ip(g, (X + 1.7, y - 2.5, 2.6), (X + 1.7, y + 2.5, 2.6), .15); cubuk(g, (X - 1.8, y, 2.45), (X + 1.8, y, 2.45), .035, IPR, 5)
    gong(g, -10.6, 7.6, .7, DK, .95); davul(g, 10.8, 7.8, -.75, h('#5b4636'), .95, 1.3); silah_sehpa(g, 9.6, -14.2, -.5); hedef(g, -9.4, -14., 1.4, .55, .4)


# ------------------------------------------------------------------------------------------------ YU: buharli havuz ustunde kazik talimi (su + buhar oyundan)
@talim('yu')
def _(g):
    saha(g, 19., h('#c2ab82'), dalga=.04, t=2.)
    n = 30; HX, HY, RX, RY_ = 0., 11.2, 10.2, 5.6   # arkadaki tas kenarli kaplica havuzu
    for i in range(n):
        a = i * math.tau / n; k = 1 + .05 * math.sin(i * 2.7); x, y = HX + RX * k * math.cos(a), HY + RY_ * k * math.sin(a); kaya(g, x, y, .82 + .22 * ((i * .618) % 1), .62 + .3 * ((i * .37) % 1), TS, i, -.4, 8, 3)
    P = [(HX + RX * .98 * math.cos(i * math.tau / 26), HY + RY_ * .98 * math.sin(i * math.tau / 26)) for i in range(26)]; g.duz([(*p, .1) for p in P], SIVA, h('#6f8f86'), (0, 0, 1))
    for i, (x, y, b) in enumerate(((-7.6, 10.2, 1.2), (-5.4, 12.4, 1.7), (-3., 10.4, 2.3), (-.6, 12.8, 3.), (1.9, 10.6, 3.7), (4.4, 12.6, 3.), (6.6, 10.4, 2.), (-1., 8.6, 1.3), (3.8, 8.6, 1.5))): kutuk(g, x, y, b, .44, h('#8a6a4a'), TU, -.1)
    g.kutu((-13.4, 14.6, 1.4), (1.6, 1.6, 3.6), BETON, TS); g.kutu((-13.4, 14.6, 3.3), (2., 2., .3), BETON, kat_renk(TS, .85))   # sicak su: tas baca + bambu oluk
    for k in range(3): cubuk(g, (-12.9 + k * 1.7, 14.2 - k * .55, 2.7 - k * .42), (-11.1 + k * 1.7, 13.62 - k * .55, 2.26 - k * .42), .17, h('#a9a456'), 9); cubuk(g, (-11.4 + k * 1.7, 13.7 - k * .55, -.2), (-11.4 + k * 1.7, 13.7 - k * .55, 2.2 - k * .42), .07, DK) if k < 2 else None
    for s in (-1, 1):   # iki yanda makiwara koridoru, kiremit damli golgelik
        for j in range(3): makara(g, s * 14.4, -8.6 + j * 2.8, -s * 1.57, 1.75)
    platform(g, 14.6, 3.6, .5, 5.4, 4.2, DK, 0., .24); [cubuk(g, (14.6 + sx * 2.4, 3.6 + sy * 1.8, .4), (14.6 + sx * 2.4, 3.6 + sy * 1.8, 3.), .13, DK, 8) for sx in (-1, 1) for sy in (-1, 1)]; cati(g, 12., 17.2, 1.7, 5.5, 3., 1.5, .7, TU)
    bank(g, 14.6, 4.6, 0., 4.); [_e.kova(g, 12.9 + i * .5, 2.4, .5, .18, .3, DK) for i in range(2)]; [_e.kumas(g, 12.8 + i * 1.25, 13.7 + i * 1.25, 1.75, 2.6, .9, c) for i, c in enumerate((h('#e9e4d6'), h('#7fa8b0'), h('#e9e4d6')))]
    [hedef(g, -14.6 + i * .5, 1.8 + i * 2.5, 1.45, .6, 1.3) for i in range(2)]; silah_sehpa(g, -9., -14.6, .45); _e.sandik(g, 9.4, -14.8, 0, 1.1, .8, .7, -.4); bayrak_direk(g, -5.6, -16.8, 5., TU); bayrak_direk(g, 5.6, -16.8, 5., TU)


# ------------------------------------------------------------------------------------------------ SHIMO: buz sutunlari ve ates cukuru
@talim('shimo')
def _(g):
    saha(g, 19.5, h('#c3cad4'), dalga=.06, t=.6); saha(g, 11.5, h('#9ba3ac'), 34, .09, .05, SIVA, 2.)
    BU, BUA = h('#8fb7cf'), h('#cfe3ee')
    def buz(x, y, b, r, s):   # alti kose kirik buz direk, ustunde kar takkesi
        n = 6; R = [r * (1 + .22 * math.sin(s + i * 2.3)) for i in range(n)]; e = lambda i, k, z: V((x + R[i % n] * k * math.cos(i * math.tau / n + s), y + R[i % n] * k * math.sin(i * math.tau / n + s), z + (.35 * math.sin(i * 1.9 + s) if z > b * .9 else 0)))
        for (z0, k0, c0), (z1, k1, c1) in zip(((-.4, 1.5, .7), (b * .22, 1.12, .86), (b * .7, .98, 1.), (b, .84, 1.12)), ((b * .22, 1.12, .86), (b * .7, .98, 1.), (b, .84, 1.12))):
            for i in range(n): Q = [e(i, k0, z0), e(i + 1, k0, z0), e(i + 1, k1, z1), e(i, k1, z1)]; w = .92 + .16 * (i % 2); g.yuz(Q, SIVA, [(i * .1, z0 / 9), (i * .1 + .1, z0 / 9), (i * .1 + .1, z1 / 9), (i * .1, z1 / 9)], [kat_renk(BU, c0 * w), kat_renk(BU, c0 * w), kat_renk(BU, c1 * w), kat_renk(BU, c1 * w)], (Q[0] + Q[1]) / 2 - V((x, y, z0)))
        T = [e(i, .9, b) for i in range(n)]; o = sum(T, V((0, 0, 0))) / n + V((0, 0, .16)); [g.yuz([T[i], T[(i + 1) % n], o], SIVA, [(0, 0), (.1, 0), (.05, .1)], KARR, (0, 0, 1)) for i in range(n)]
        for i in range(n): A, B2 = T[i], T[(i + 1) % n]; g.yuz([A * 1., B2 * 1., B2 - V((0, 0, .22)), A - V((0, 0, .22))], SIVA, [(0, 0), (.1, 0), (.1, .03), (0, .03)], BUA, (A + B2) / 2 - V((x, y, A.z)))
    for i, (x, y, b, r) in enumerate(((-15., 3.2, 1.3, 1.1), (-13.4, 7.6, 2.6, 1.2), (-9.8, 11.6, 4.2, 1.35), (-4.6, 14.6, 6., 1.5), (1.4, 15.6, 7.8, 1.7), (6.8, 13.6, 5.6, 1.4), (11., 10., 3.6, 1.25), (14., 5.6, 1.8, 1.15))): buz(x, y, b, r, i * 1.7)
    for i in range(9): a = i * math.tau / 9; kaya(g, 13.2 + 1.35 * math.cos(a), -8.6 + 1.35 * math.sin(a), .36, .42, TS, i, -.2, 7, 3)   # ates cukuru + kutuk oturaklar
    for i in range(5): a = i * math.tau / 5; cubuk(g, (13.2 + .8 * math.cos(a), -8.6 + .8 * math.sin(a), .08), (13.2 - .12 * math.cos(a), -8.6 - .12 * math.sin(a), .85), .09, h('#3a2c26'), 7)
    for a in (.6, 2.2, 3.9): x, y = 13.2 + 3. * math.cos(a), -8.6 + 3. * math.sin(a); d = V((-math.sin(a), math.cos(a), 0)); g.boru([V((x, y, .3)) - d * 1.1, V((x, y, .3)) + d * 1.1], .32, AH, 10, AHSAP, PARCA, None, True)
    for i in range(3): R, T = yerel(-14.6, -9.6 + i * 3.2, 1.57); buz(-16.2, -9.6 + i * 3.2, 2.1, .9, i * 2.); hedef(g, -14.6, -9.6 + i * 3.2, 1.35, .55, 1.57)
    platform(g, 13.8, .2, .55, 4.4, 4., AH); [cubuk(g, (13.8 + sx * 1.9, .2 + sy * 1.7, .4), (13.8 + sx * 1.9, .2 + sy * 1.7, 2.9), .14, DK, 8) for sx in (-1, 1) for sy in (-1, 1)]; cati(g, 11.7, 15.9, -1.7, 2.1, 2.9, 1.6, .8, CT, 'kirma', 1.); silah_sehpa(g, 13.8, 1.1, 0.)
    torba(g, 13.8, -.8, 2.9, 1.1, .27, HASIR, DK); bayrak_direk(g, -6., -16.8, 5., h('#5c7288')); bayrak_direk(g, 6., -16.8, 5., h('#5c7288'))


# ------------------------------------------------------------------------------------------------ TAKI: kokler arasinda asili kutukler
@talim('taki')
def _(g):
    saha(g, 19.5, h('#8b7a56'), dalga=.07, t=3.)
    KB, KBA, YS = h('#7a5a40'), h('#94714f'), h('#6f8a4e')
    def kok(P, r0, r1):   # topraktan cikip kemer yapan dev kok; ustunde yosun seridi, sirtinda kosulur
        Y = []; m = len(P) - 1; N = 9 if g.uzak else 20; q = [V(p) for p in P]
        for i in range(N + 1):
            t = i / N * m; k = min(int(t), m - 1); f = t - k; a, b, c, d = q[max(k - 1, 0)], q[k], q[k + 1], q[min(k + 2, m)]; Y.append(.5 * ((2 * b) + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))
        R = [r0 + (r1 - r0) * i / N + .07 * math.sin(i * 1.7) for i in range(N + 1)]; boynuz(g, Y, R, KB, 9 if not g.uzak else 7, .12)
        if not g.uzak:
            for i in range(N): a, b = Y[i] + V((0, 0, R[i] * .97)), Y[i + 1] + V((0, 0, R[i + 1] * .97)); s = (Y[i + 1] - Y[i]).cross(V((0, 0, 1))).normalized(); w = .32 * R[i] * (1 + .4 * math.sin(i * 2.2)); abs((Y[i + 1] - Y[i]).normalized().z) < .8 and g.yuz([a - s * w, a + s * w, b + s * w, b - s * w], SIVA, [(0, 0), (.1, 0), (.1, .1), (0, .1)], kat_renk(YS, .9 + .2 * (i % 2)), (0, 0, 1))
    kok([(-19., 3., -1.4), (-16.6, 6.4, 1.6), (-11.4, 10.6, 4.4), (-3.6, 13.4, 5.6), (4.6, 13.4, 4.6), (10.6, 11., 2.2), (14.4, 9.6, -1.2)], 1.25, .8); kok([(19.4, -2., -1.2), (17.4, 3.4, 2.4), (12.6, 8.4, 5.4), (6., 13., 7.), (-1., 17., 5.6), (-6.4, 19.4, 1.2), (-8., 20., -1.4)], 1.1, .72)
    kok([(-18.4, -10., -1.), (-16.6, -7.4, .9), (-15.6, -3.6, 1.5), (-16.4, .6, .5), (-17.6, 3., -1.)], .62, .5)
    for x, y, zt, L in ((-8.2, 11.6, 4.3, 1.7), (-3.2, 13.2, 4.7, 2.), (2.2, 13.4, 4.4, 1.8), (6.4, 12.4, 3.2, 1.2)):   # kokten sarkan yatay kutukler: cekil, sicra, vur
        cubuk(g, (x, y, zt + .9), (x, y, zt - L + .3), .03, IPR, 5); d = 1.; ip(g, (x, y, zt - L + 1.1), (x - d, y, zt - L), 0., .025); ip(g, (x, y, zt - L + 1.1), (x + d, y, zt - L), 0., .025); g.boru([(x - 1.35, y, zt - L - .3), (x + 1.35, y, zt - L - .3)], .32, KBA, 10, AHSAP, PARCA, None, True)
    platform(g, 13.8, -6.6, 1.5, 4.6, 5.4, TH, 0.); platform(g, 14.6, -1.4, 3., 3.6, 3.6, TH, 0.); [cubuk(g, (13.8 - 2.6, -8.2 + k * .0, .2), (13.8 - 2.6, -8.2, .2), .05) for k in range(1)]
    [kutuk(g, 9.6 + .4 * i, -9.4 + i * 1.5, .45 + .3 * i, .38, KBA, PB) for i in range(3)]; korku(g, (15.9, -9.1), (15.9, -4.1), 1.5, DK); korku(g, (16.2, -3.), (16.2, .2), 3., DK)
    [hedef(g, -13.6 - .3 * i, -12.4 + i * 2.4, 1.4, .58, .95 + .15 * i) for i in range(3)]; silah_sehpa(g, -8.8, -15., .4); bank(g, 8.6, -15.2, -.4); bayrak_direk(g, -5.8, -17., 5., PB); bayrak_direk(g, 5.8, -17., 5., PB)


# ------------------------------------------------------------------------------------------------ NAMI: karaya cekilmis tekne diregi, agli tirmanis
@talim('nami')
def _(g):
    saha(g, 19.5, h('#cdbb92'), dalga=.06, t=1.6)
    TE, TEK = h('#7d5f49'), h('#5e4636'); n = 9; Y0, YB = 12.4, 3.1   # yan yatmamis tekne govdesi: kaburgali tahta borda, guverteye cikilir
    ke = lambda t: (1 - abs(t) ** 2.6) ** .6 if abs(t) < 1 else 0.; X = [-10.4 + 20.8 * i / (n * 2) for i in range(n * 2 + 1)]
    for s in (-1, 1):
        for i in range(n * 2):
            t0, t1 = X[i] / 10.4, X[i + 1] / 10.4
            for j in range(4):
                q0, q1 = j / 4, (j + 1) / 4; f = lambda x, t, q: V((x * (1 + .05 * q), Y0 + s * YB * ke(t) * (.42 + .58 * q ** .6), -.3 + q * (2.5 + 1.3 * abs(t) ** 2.4))); Q = [f(X[i], t0, q0), f(X[i + 1], t1, q0), f(X[i + 1], t1, q1), f(X[i], t0, q1)]
                if (Q[0] - Q[1]).length < .02: continue
                g.yuz(Q, PARCA, g.at(AHSAP, 0, 0, .4, 1), kat_renk(TE if j < 3 else KI, .78 + .1 * j + .06 * ((i + j) % 2)), (0, s, .1)); g.yuz([p - V((0, s * .12, 0)) for p in Q], PARCA, g.at(AHSAP, 0, 0, .4, 1), kat_renk(TEK, .8), (0, -s, 0))
    for i in range(n * 2 - 2):   # guverte
        t0, t1 = X[i + 1] / 10.4, X[i + 2] / 10.4; g.yuz([(X[i + 1], Y0 - YB * ke(t0) * .93, 1.9), (X[i + 2], Y0 - YB * ke(t1) * .93, 1.9), (X[i + 2], Y0 + YB * ke(t1) * .93, 1.9), (X[i + 1], Y0 + YB * ke(t0) * .93, 1.9)], PARCA, g.at(AHSAP), kat_renk(TE, 1.1 + .1 * (i % 2)), (0, 0, 1))
    g.kutu((-6.2, Y0, 2.9), (3.4, 3., 2.), PARCA, KR, AHSAP); g.kutu((-6.2, Y0, 4.), (4., 3.6, .22), PARCA, KI, AHSAP); g.kutu((-4.46, Y0, 2.8), (.08, .9, 1.7), PARCA, WH_, KAPI) if False else None
    cubuk(g, (1.6, Y0, 0), (1.6, Y0, 11.6), .34, TEK, 12, .2); cubuk(g, (1.6, Y0 - 5.2, 8.2), (1.6, Y0 + 5.2, 8.2), .16, TEK, 8); don(g, 1.6, Y0, [(.5, 9.6), (1.25, 9.8), (1.35, 10.6), (1.2, 10.62), (1.1, 9.95), (.3, 9.9)], TE, 14, SIVA, .8)   # direk, seren, gozcu sepeti
    for i in range(9):   # tirmanma agi: serenden kuma iner
        u = i / 8; ip(g, (1.6 - 3.4 + 6.8 * u, 3.4, .05), (1.6 - .6 + 1.2 * u, Y0 - 3.4, 8.1), .25, .035)
    for j in range(1, 10): v = j / 10; w = 3.4 - 2.8 * v; y, z = 3.4 + (Y0 - 6.8) * v, .05 + 8.05 * v - .25 * 4 * v * (1 - v); ip(g, (1.6 - w, y, z), (1.6 + w, y, z), .06, .03)
    for q, L in ((-4.6, 1.5), (-2.6, 2.6), (3., 2.2), (4.8, 1.4)): torba(g, 1.6, Y0 + q, 8.1, 1.2, .27, HASIR, KI) if abs(q) > 3.6 else None
    for i, (x, y, b) in enumerate(((-15.6, 5.4, .8), (-15., 2.8, 1.3), (-15.8, .2, 1.8), (-14.6, -2.4, 2.4), (-15.8, -5., 1.7), (-14.8, -7.6, 1.1))): kutuk(g, x, y, b, .4, KO, h('#d8cfb6')); (i and ip(g, (LX := x, y, b - .1), (LP[0], LP[1], LP[2] - .1), .35, .04)); LP = (x, y, b)
    [_e.fici(g, 13.6 + (i % 2) * .8, -9.4 + (i // 2) * .8, 0, .38, .95, KO) for i in range(3)]; [hedef(g, 15., -5.6 + i * 2.7, 1.4, .58, -1.45) for i in range(3)]; silah_sehpa(g, 10.6, -13.4, -.6)
    for i in range(4): g.boru([(-10.2 + .9 * i, -14.6 + .2 * i, .28), (-10.2 + .9 * i, -14.6 + .2 * i, .5)], .3, (KI, h('#e4ddc8'))[i % 2], 10, DUZ, PARCA, .12, True); _e.top(g, (-10.2 + .9 * i, -14.6 + .2 * i, .26), .32, (KI, h('#e4ddc8'))[i % 2], 9, 1.)
    bank(g, 14.2, 5.4, -1.2, 2.6)


# ------------------------------------------------------------------------------------------------ TANI: yarik duvarlari ve ip kopru
@talim('tani')
def _(g):
    saha(g, 19.5, h('#b09a74'), dalga=.05, t=2.4)
    def yar(x0, x1, y, b, s, d=2.6):   # kat kat tortul kaya duvar: raflari tutunma yeri
        n = max(3, round((x1 - x0) / (2.6 if g.uzak else 1.3))); K = [(-.5, 1.12), (.14, 1.), (.16, .9), (.38, .95), (.40, 1.06), (.6, .92), (.62, .8), (.82, .86), (.84, .96), (1., .82)]
        f = lambda i, z, k, sg: V((x0 + (x1 - x0) * i / n, y + sg * d * k * (.82 + .26 * _n.noise(V((i * .55 + s, z * 2.2, sg * 3. + s)))), max(z * b, -.5) + (.5 * _n.noise(V((i * .6, s, 5))) if z > .95 else 0)))
        for sg in (-1, 1):
            for j in range(len(K) - 1):
                for i in range(n): (z0, k0), (z1, k1) = K[j], K[j + 1]; Q = [f(i, z0, k0, sg), f(i + 1, z0, k0, sg), f(i + 1, z1, k1, sg), f(i, z1, k1, sg)]; g.yuz(Q, SIVA, [(v.x / 9, v.z / 9) for v in Q], kat_renk((TS, h('#a08f74'), TSK, h('#b19c78'))[j // 3 % 4], .84 + .2 * j / 9 + .06 * _n.noise(V((i, j, s)))), (0, sg, .25 if z1 - z0 > .03 else sg * 0 + .9))
        for i in range(n): Q = [f(i, 1., .82, -1), f(i + 1, 1., .82, -1), f(i + 1, 1., .82, 1), f(i, 1., .82, 1)]; g.yuz(Q, SIVA, [(v.x / 9, v.y / 9) for v in Q], kat_renk(h('#9a9a62'), 1.02), (0, 0, 1))
        for i, sx in ((0, -1), (n, 1)): L = [f(i, z, k, -1) for z, k in K]; R = [f(i, z, k, 1) for z, k in K]; [g.yuz([L[j], R[j], R[j + 1], L[j + 1]], SIVA, [(v.y / 9, v.z / 9) for v in (L[j], R[j], R[j + 1], L[j + 1])], kat_renk(TSK, .9), (sx, 0, 0)) for j in range(len(K) - 1)]
    yar(-15.6, -3.4, 12.4, 6.6, 1.); yar(3.4, 15.4, 12.8, 5.4, 6.); yar(-17.8, -13.6, 4.4, 2.6, 11., 1.9); yar(13.4, 17.6, 5., 2.2, 17., 1.9)
    A, B2 = V((-3.8, 12.4, 6.5)), V((3.8, 12.8, 5.4))   # yariktan gecen ip kopru
    k = 15; Z = lambda t: A.lerp(B2, t) - V((0, 0, 1.1 * 4 * t * (1 - t)))
    for i in range(k): p = Z((i + .5) / k); g.kutu(p, (.46, 1.5, .09), PARCA, kat_renk(AHS, g.r.uniform(.85, 1.1)), AHSAP)
    if g.uzak: [g.kutu(Z((i + .5) / 4), (2.1, 1.5, .1), PARCA, AHS, AHSAP) for i in range(4)]
    for s in (-1, 1):
        for q in (0., .95): ip(g, A + V((0, s * .75, q + .1)), B2 + V((0, s * .75, q + .1)), 1.1, .05, IPR, 10)
        [cubuk(g, V((e.x, e.y + s * .75, e.z - .6)), V((e.x, e.y + s * .75, e.z + 1.3)), .11, DK, 8) for e in (A, B2)]; [cubuk(g, Z(i / 8) + V((0, s * .75, .05)), Z(i / 8) + V((0, s * .75, 1.02)), .022, IPR, 4) for i in range(1, 8)]
    ip(g, (-8.4, 10.1, 6.4), (-8.2, 8.9, .1), 0., .06); ip(g, (-10.6, 10.1, 6.2), (-10.5, 9., .1), 0., .06)   # tirmanma ipleri
    for i, (x, y, b, r) in enumerate(((13.6, -1.4, .7, 1.), (15.2, -4.2, 1.2, 1.1), (13.4, -7., 1.8, 1.1), (15., -9.8, 1.1, 1.), (12.8, -12., .6, .9))): kaya(g, x, y, r, b, TS, i + 3, -.4, 10, 5, .72)
    [hedef(g, -14.8 + .2 * i, -9.8 + i * 2.7, 1.4, .58, 1.4) for i in range(4)]; silah_sehpa(g, -9.4, -14.6, .5); bank(g, 9.2, -15.4, -.5); [_e.kup(g, -11.8 + i * .75, -13.2 + .3 * i, 0, .32, .75) for i in range(2)]; bayrak_direk(g, -5.8, -16.8, 5., CT); bayrak_direk(g, 5.8, -16.8, 5., CT)


# ------------------------------------------------------------------------------------------------ UZUSHIO: yikik girdap avlusu
@talim('uzushio')
def _(g):
    saha(g, 19.4, h('#a8a696'), m=BETON, dalga=.03, t=.9)
    for k in range(2):   # zemine gomulu cift kollu girdap (kizil tas serit); yer yer eksik
        N = 74
        for i in range(N):
            if (i * 7 + k * 13) % 17 == 0: continue
            f = lambda j, e: (lambda t: V((math.cos(t * 4.6 * math.pi + k * math.pi) * (15.4 * t + e), math.sin(t * 4.6 * math.pi + k * math.pi) * (15.4 * t + e), .1)))(.06 + .94 * j / N); w = .28 + .3 * i / N; g.duz([f(i, -w), f(i, w), f(i + 1, w), f(i + 1, -w)], BETON, kat_renk(KI, g.r.uniform(.8, 1.1)), (0, 0, 1))
    def sutun(x, y, b, r, kirik):
        g.kutu((x, y, .1), (r * 3., r * 3., .7), BETON, TS); don(g, x, y, [(r * 1.2, .4), (r, .8), (r * .92, b * .6), (r * .95, b)], KR, 14, BETON, .8)
        if kirik: g.boru([(x, y, b - .1), (x + .25, y, b + .5)], r * .93, KRK, 9, DUZ, SIVA, r * .3)
        else: g.kutu((x, y, b + .2), (r * 2.8, r * 2.8, .4), BETON, KR); g.kutu((x, y, b + .5), (r * 3.4, r * 3.4, .22), CATI, KI)
    for i, (a, b, q) in enumerate(((.60, 3.2, 1), (.72, 5.4, 0), (.84, 6.6, 0), (.95, 4.2, 1), (1.05, 6.6, 0), (1.16, 5.6, 0), (1.28, 2.2, 1), (1.4, 3.6, 1))): a *= math.pi; sutun(16. * math.sin(a), -16. * math.cos(a), b, .78, q)
    for a0, a1 in ((.72, .84), (1.05, 1.16)):   # ayakta kalan kemer kirisleri: ustunde yurunur
        p, q = [V((16. * math.sin(a * math.pi), -16. * math.cos(a * math.pi), z)) for a, z in ((a0, 6.1 if a0 < 1 else 7.2), (a1, 7.2 if a0 < 1 else 6.3))]; d = q - p; g.kutu((p + q) / 2, (d.length, 1.3, .5), BETON, KRK, None, Matrix.Rotation(math.atan2(d.y, d.x), 3, 'Z') @ Matrix.Rotation(-math.asin(d.z / d.length), 3, 'Y'))
    for i, (x, y, a) in enumerate(((-11.6, -8., 1.2), (-13.4, -3.6, 1.4), (-13., 1.2, 1.7), (11.6, -8., -1.2), (13.4, -3.6, -1.4), (13., 1.2, -1.7))):   # muhur kaziklari: kizil direk, sarkan kagit muhurler
        cubuk(g, (x, y, -.3), (x, y, 3.2), .26, KI, 10); g.kutu((x, y, 3.3), (.8, .8, .16), PARCA, KIK, AHSAP); R, T = yerel(x, y, a)
        for j in range(3): g.kutu(T(0, -.3, 2.5 - j * .72), (.34, .02, .6), PARCA, h('#efe6cc'), BEZ, R @ Matrix.Rotation(g.r.uniform(-.08, .08), 3, 'Y')); g.kutu(T(0, -.315, 2.5 - j * .72), (.13, .02, .38), PARCA, h('#7d2a26'), DUZ, R)
        j = (i + 1) if i % 3 < 2 else None
    for s in (-1, 1): ip(g, (s * 11.6, -8., 3.), (s * 13.4, -3.6, 3.), .5, .05, h('#d9cfae')); ip(g, (s * 13.4, -3.6, 3.), (s * 13., 1.2, 3.), .5, .05, h('#d9cfae'))
    [kaya(g, x, y, r, b, KRK, i + 9, -.3, 9, 4, .6, BETON) for i, (x, y, r, b) in enumerate(((-9.4, 9.4, 1., .9), (-7.6, 11., .7, .6), (9.8, 9., 1.2, 1.3), (11.6, 7.4, .7, .5)))]; [hedef(g, q, 11.6, 1.45, .6, 0.) for q in (-3., 0., 3.)]; silah_sehpa(g, -9., -14.8, .5); bank(g, 9., -14.8, -.5)


# ------------------------------------------------------------------------------------------------ TETSU: samuray kilic sahasi
@talim('tetsu')
def _(g):
    saha(g, 17.6, h('#cfd6de'), dalga=.05, t=.2); saha(g, 11., h('#8d857c'), 32, .09, .03)
    P = [(-9., 7.4), (9., 7.4), (9., 14.6), (-9., 14.6)]; duvar(g, P, -.5, 1.1, TS, m=BETON, alt=.75, ust=1.); g.duz([(*p, 1.1) for p in P], BETON, TSK, (0, 0, 1)); n = 1 if g.uzak else 18   # tas kaideli talim sahnesi
    for i in range(n): g.kutu((-8.7 + (i + .5) * 17.4 / n, 11., 1.2), (17.4 / n - (0 if g.uzak else .03), 6.8, .2), PARCA, kat_renk(h('#a98a63'), g.r.uniform(.9, 1.08)), AHSAP)
    [g.kutu((0, 7.1 - k * .55, .9 - .3 * k - .45), (4.4, .6, .9), BETON, kat_renk(TS, 1.05)) for k in range(3)]
    for s in (-1, 1): [cubuk(g, (s * 8.3, y, 1.1), (s * 8.3, y, 4.7), .2, KA, 10) for y in (8.2, 13.8)]
    cati(g, -8.8, 8.8, 7.8, 14.2, 4.7, 2.4, 1.2, CT, 'kirma', .7); cubuk(g, (-8.3, 13.8, 4.4), (8.3, 13.8, 4.4), .14, KA, 8); cubuk(g, (-8.3, 8.2, 4.4), (8.3, 8.2, 4.4), .14, KA, 8)
    davul(g, 0, 12.6, 0., h('#6a3a32'), 1.05, 1.3) if False else None; R, T = yerel(0., 12.4, 0.); g.boru([(0, 11.7, 2.75), (0, 13.1, 2.75)], 1.15, h('#6a3a32'), 20, AHSAP); [g.boru([(0, y, 2.75), (0, y + .03, 2.75)], 1.1, h('#e8dcc0'), 20, BEZ, PARCA, None, True) for y in (11.66, 13.1)]; [cubuk(g, (s * 1.2, y, 1.3), (s * .8, y, 2.2), .1, KA) for s in (-1, 1) for y in (11.9, 12.9)]
    for i, s in enumerate((-1, 1)):   # islak hasir rulo kesme: dikili rulolar, bir kismi verev kesik, kesilen parca yerde
        for j in range(3):
            x, y = s * (12.2 + .5 * (j % 2)), -8.6 + j * 3.4; g.kutu((x, y, .2), (1.4, .7, .35), PARCA, KA, AHSAP); kes = (i + j) % 2 == 0; b = 1.35 if kes else 2.05; g.boru([(x, y, .35), (x, y, b)], .17, HASIR, 12, BEZ)
            [g.boru([(x, y, e), (x, y, e + .05)], .185, h('#8a6a3c'), 12, BEZ) for e in (.6, 1., 1.6) if e < b - .1]
            if kes: g.yuz([(x + .17 * math.cos(q * math.tau / 12), y + .17 * math.sin(q * math.tau / 12), b + .17 * math.cos(q * math.tau / 12) * 1.1) for q in range(12)], PARCA, [g.at(BEZ, .5, .5)[0]] * 12, h('#efdca8'), (0, 0, 1)); g.boru([(x - s * .9, y - .5, .24), (x - s * 1.4, y + .1, .24)], .17, HASIR, 12, BEZ, PARCA, None, True)
    for s in (-1, 1):   # zirhli talim mankenleri: gercek dovuse alistiran agirlik
        x, y = s * 6.2, 10.2; cubuk(g, (x, y, 1.2), (x, y, 3.), .1, KA); g.boru([(x, y, 1.95), (x, y, 2.3), (x, y, 2.75)], .34, h('#4a5262'), 10, IZGARA, PARCA, .42); g.boru([(x, y, 1.5), (x, y, 1.95)], .56, h('#3c4250'), 10, IZGARA, PARCA, .36); [g.kutu((x + q * .56, y, 2.52), (.34, .42, .46), PARCA, h('#3c4250'), IZGARA) for q in (-1, 1)]; don(g, x, y, [(.34, 2.98), (.3, 3.16), (.16, 3.32), (.02, 3.38)], h('#3c4250'), 12, SIVA, .8); _e.top(g, (x, y, 3.), .17, h('#8a7a66'), 8, 1.1)
    silah_sehpa(g, -3.6, 13.6, 0.) if False else None; [silah_sehpa(g, s * 8.6, -12.6, -s * .6) for s in (-1, 1)]; [kilic(g, s * 14.6, 3.6 + k * 1.1, 1.5, k, .1 * s) for s in (-1, 1) for k in range(3)]
    [kaya(g, x, y, r, b, TSK, i + 2, -.4, 10, 5, .6) for i, (x, y, r, b) in enumerate(((-14.2, 7.6, 1.5, 1.7), (14.4, 7.8, 1.7, 2.1), (-13.4, -12.4, 1., .9)))]; bayrak_direk(g, -5.4, -15.4, 5.4, h('#46506a')); bayrak_direk(g, 5.4, -15.4, 5.4, h('#46506a'))


# ------------------------------------------------------------------------------------------------ KIRI: sis icinde direk ormani
@talim('kiri')
def _(g):
    saha(g, 21., h('#a59d92'), m=BETON, dalga=.02)
    for i, (r, z) in enumerate(((20.4, .32), (19.6, .62))): n = 40; [g.kutu((r * math.sin(a), -r * math.cos(a), z / 2 - .2), (r * math.tau / n + .1, .8, z + .4), BETON, kat_renk(TASG if i else TASK, .9 + .08 * (k % 2)), None, Matrix.Rotation(a, 3, 'Z')) for k in range(n) for a in [(k + .5) * math.tau / n] if .16 < (k + .5) / n < .84]
    for i in range(22):   # goz gozu gormezken atlanan ince uzun tas direkler
        a = math.pi * (.56 + .88 * ((i * .618) % 1)); r = 8.6 + 9.2 * ((i * .37 + .11) % 1); x, y = r * math.sin(a), -r * math.cos(a)
        if y < 5.2 and abs(x) < 9.5: y += 6.
        b = 1.6 + 5.6 * ((i * .73) % 1); g.kutu((x, y, .1), (1.7, 1.7, .6), BETON, TASK); g.boru([(x, y, .3), (x, y, b * .5), (x, y, b)], .5, kat_renk(TASG, .9 + .2 * ((i * .3) % 1)), 10, DUZ, BETON, .44); g.silindir(x, y, b, b + .26, .72, TEAL if i % 3 else MOR, BETON, 12)
    for s in (-1, 1):   # agir tas fener: siste yon verir
        x, y = s * 9.2, -14.8; g.kutu((x, y, .15), (1.5, 1.5, .5), BETON, TASG); g.silindir(x, y, .4, 1.7, .3, TASG, BETON, 10); g.kutu((x, y, 1.95), (1.15, 1.15, .4), BETON, TASG); g.kutu((x, y, 2.5), (.8, .8, .7), PARCA, h('#f0d9a0'), FENER); g.kutu((x, y, 3.), (1.6, 1.6, .24), BETON, TEAL); g.kutu((x, y, 3.24), (.9, .9, .26), BETON, TEAL)
    for i in range(7): kaya(g, -14.8 + .3 * math.sin(i * 3), -9.4 + i * 1.75, .62, .55, TASG, i, -.3, 8, 3); kilic(g, -14.8 + .3 * math.sin(i * 3), -9.4 + i * 1.75, 1.9 + .3 * (i % 3), i * 1.1, .12 * (-1) ** i)   # taslara saplanmis talim kiliclari
    for j in range(3): X = 14.6; y = -9. + j * 3.6; [cubuk(g, (X - 1.4, y + q, -.3), (X - 1.4 + 1.4, y + q * .0, 3.6), .13, h('#4f4a48'), 8) for q in (-1.1, 1.1)]; cubuk(g, (X, y, 3.5), (X - 2.2, y, 3.7), .13, h('#4f4a48'), 8); torba(g, X - 1.9, y, 3.6, 1.35, .3, h('#8f9a94'), MAVI)
    [hedef(g, q, 7.6, 1.45, .6, 0.) for q in (-6., 6.)]; silah_sehpa(g, 5.8, -17.2, -.2); bank(g, -5.8, -17.2, .2)


# ------------------------------------------------------------------------------------------------ IWA: tas kaldirma ve kaya kirma ocagi
@talim('iwa')
def _(g):
    saha(g, 21., h('#a8946f'), dalga=.06, t=1.2)
    for i, (x, y, r, b) in enumerate(((-16.6, 8.4, 3.2, 4.4), (-11.4, 14., 3.8, 7.4), (-3.6, 17.2, 4., 5.4), (4.6, 17.6, 3.7, 8.6), (11.6, 14., 3.6, 6.), (16.6, 8.2, 3., 3.4))): kaya(g, x, y, r, b, KAY_, i * 1.3, -.6, 13, 8, .7); kaya(g, x + .25, y + .1, r * .44, b + .8, TASA, i + 7, b - .7, 10, 4, .72)   # basamakli kayalik: tirmanis duvari
    for i in range(5):   # siralanmis gulle taslar: kucukten buyuge kaldirma
        r = .42 + .17 * i; x = -15.6; y = -11. + sum(1.05 + .37 * k for k in range(i)); g.kutu((x, y, .1), (r * 2.2 + .5, r * 2.2 + .3, .4), BETON, TASK); kure(g, x, y, .3 + r, r, TASA, 14, 9); cubuk(g, (x - r - .1, y, .3 + r), (x + r + .1, y, .3 + r), r * .16, h('#6b6f74'), 7)
    for i, (x, y, q) in enumerate(((14.2, -9., 0), (15.4, -5.4, 1), (14., -1.8, 0), (15.2, 1.8, 2))):   # yumrukla kirilan bloklar: saglam, catlak, ikiye bolunmus
        if q < 2: g.kutu((x, y, .7), (1.7, 1.5, 1.8), BETON, kat_renk(TAS, 1.05), None, Matrix.Rotation(.2 * i, 3, 'Z')); q and [cubuk(g, (x - .2 + e * .22, y - .8, 1.5 - e * .4), (x - .05 - e * .2, y - .82, 1.2 - e * .42), .035, h('#4b4238'), 4) for e in range(3)]
        else: [g.kutu((x + s * .75, y, .55), (1., 1.4, 1.5), BETON, TAS, None, Matrix.Rotation(s * .22, 3, 'Y')) for s in (-1, 1)]; [kaya(g, x + .5 * math.sin(k * 2.4), y - 1.3 + .3 * math.cos(k * 3.), .22, .24, TASA, k, -.1, 6, 2) for k in range(5)]
    for s in (-1, 1): g.silindir(s * 4.4, -17.6, -.4, 3.1, .62, TASA, BETON, 14); g.silindir(s * 4.4, -17.6, 3.1, 3.45, .85, LEN, BETON, 14); don(g, s * 4.4, -17.6, [(1.05, 3.45), (.7, 3.8), (.02, 4.3)], KIRE, 14, CATI, .85)
    platform(g, 9.6, -15.4, .5, 4.4, 3.4, AHO, -.4); silah_sehpa(g, 9.6, -15., -.4); [hedef(g, -9. + i * 1.9, 9.4 + .4 * i, 1.45, .6, .1) for i in range(3)]; [kutuk(g, 7.4 + i * 1.35, 8.6 - .5 * i, .6 + .35 * i, .46, h('#8a6a4a'), KIRE) for i in range(4)]; bank(g, -9.4, -15.6, .4)


# ------------------------------------------------------------------------------------------------ AME: boru sahasi
@talim('ame')
def _(g):
    saha(g, 20.5, h('#6a7074'), m=BETON, dalga=.015)
    for i in range(12): a = (i + .5) * math.tau / 12; g.kutu((13.6 * math.sin(a), -13.6 * math.cos(a), .075), (.18, 12., .05), PARCA, h('#4b5054'), METAL, Matrix.Rotation(a, 3, 'Z')) if False else None
    n = 34   # kenarda kanalli oluk (yagmur suyu) ve izgara
    for i in range(n): a0, a1 = i * math.tau / n, (i + 1) * math.tau / n; P = [V((q * math.sin(a), -q * math.cos(a), .085)) for a, q in ((a0, 17.2), (a0, 18.), (a1, 18.), (a1, 17.2))]; g.yuz(P, PARCA, g.at(IZGARA), h('#5b6166'), (0, 0, 1))
    def hat(P, r, c, bil=True):   # flansli kalin boru: ustunde kosulur
        g.boru(P, r, c, 14, METAL)
        if bil and not g.uzak:
            for a, b in zip(P, P[1:]):
                a, b = V(a), V(b); m = max(1, round((b - a).length / 3.2)); [g.boru([a.lerp(b, (k + .5) / m) - (b - a).normalized() * .1, a.lerp(b, (k + .5) / m) + (b - a).normalized() * .1], r * 1.18, kat_renk(c, .82), 14, METAL, PARCA, None, True) for k in range(m)]
    hat([(-17.4, 1., .7), (-17., 6.4, 1.6), (-13., 11.6, 3.), (-6., 15., 4.4), (1.6, 15.8, 5.4)], .62, BORA); hat([(17.4, 2., 1.1), (15.6, 8., 2.6), (10.4, 13., 4.), (1.6, 15.8, 5.4)], .62, KIZ)
    g.silindir(1.6, 15.8, -.5, 6.4, 1.5, GR, BETON, 18); g.silindir(1.6, 15.8, 6.4, 6.8, 2.5, GRK, BETON, 18); g.silindir(1.6, 15.8, 6.8, 8.6, .7, BOR, PARCA, 12)   # ortadaki basinc kulesi
    for x, y, b in ((-17., 6.4, 1.6), (-13., 11.6, 3.), (-6., 15., 4.4), (15.6, 8., 2.6), (10.4, 13., 4.)): cubuk(g, (x, y, -.3), (x, y, b), .26, DEM, 8); g.kutu((x, y, .05), (1.3, 1.3, .3), BETON, GRK)
    for s, c in ((-1, GRA), (1, GY)):   # celik duvar kosusu panolari
        for j in range(2): y = -9.4 + j * 5.; R = Matrix.Rotation(s * .12, 3, 'Y'); g.kutu((s * 16., y, 2.3), (.28, 4.4, 5.), PARCA, kat_renk(c, .95 + .08 * j), METAL, R); [cubuk(g, (s * 17.6, y + q, -.2), (s * 16.3, y + q, 3.8), .13, DEM, 7) for q in (-1.6, 1.6)]; [g.kutu((s * 15.82, y, z), (.1, 4.5, .16), PARCA, DEM, METAL, R) for z in (.5, 2.3, 4.2)]
    for x, y in ((-8.6, 9.6), (-4.4, 11.6), (8., 10.4)):   # zincirde agirlik
        cubuk(g, (x - 1.3, y, -.2), (x - 1.3, y, 3.7), .15, DEM, 8); cubuk(g, (x + 1.3, y, -.2), (x + 1.3, y, 3.7), .15, DEM, 8); cubuk(g, (x - 1.6, y, 3.6), (x + 1.6, y, 3.6), .15, DEM, 8); [g.kutu((x, y, 3.4 - k * .16), (.12 if k % 2 else .05, .05 if k % 2 else .12, .2), PARCA, h('#7e868b'), METAL) for k in range(8)]; g.silindir(x, y, 1.2, 2.15, .42, KIZ if x > 0 else GRK, PARCA, 12)
    for s in (-1, 1): x, y = s * 7.6, -16.4; cubuk(g, (x, y, 0), (x, y, 4.4), .11, DEM, 8); cubuk(g, (x, y, 4.35), (x - s * 1.1, y, 4.55), .08, DEM, 7); g.kutu((x - s * 1.1, y, 4.42), (.6, .34, .16), PARCA, DEM, METAL); g.kutu((x - s * 1.1, y, 4.31), (.46, .24, .08), PARCA, h('#f4e2a8'), FENER)
    [hedef(g, q, 8.4, 1.45, .58, 0.) for q in (-1.4, 2.4)]; silah_sehpa(g, 10.6, -14.6, -.55); bank(g, -10.6, -14.6, .55, 2.6, GRK)
