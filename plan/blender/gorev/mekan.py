"""Gorev mekanlari. Olculer oyundaki kurulumla ayni (mission_work.gd site); B() Godot ekseniyle yazar: x yan, y yukari, z on."""
from gorev import *
ODA = [h(q) for q in ('#93714c', '#84633f', '#a17d56', '#785938')]; SIVAC, SAZ, TASC, KIR, KUREK = h('#d9ccac'), [h(q) for q in ('#c2a25c', '#b39250', '#cfb06a', '#a5854a')], TASLAR, h('#8b3a33'), h('#5b4630')
PAD = [h(q) for q in ('#5d4c40', '#6b584a', '#524338', '#746152')]; YES = [h(q) for q in ('#4f7a35', '#5f8b3f', '#437030', '#6f994a')]; HASIR = h('#c4aa70')


def G(p): return (p[0], -p[2], p[1])
def B(g, p, b, c, at=AHSAP, r=(0, 0, 0), m=PARCA): R = Rz(math.radians(r[1])) @ Matrix.Rotation(math.radians(r[0]), 3, 'X') @ Ry(-math.radians(r[2])) if any(r) else None; g.kutu(G(p), (b[0], b[2], b[1]), m, c, at, R)
def S_(g, a, b, r, c, n=8, r2=None, at=AHSAP): g.boru([G(a), G(b)], r, c, n, at, PARCA, r2, True)
def KATI(g, p, b, r=(0, 0, 0)): B(g, p, b, KOYU, AHSAP, r)
def dilim(g, x, z, y0, y1, r, c, n=10, r2=None): S_(g, (x, y0, z), (x, y1, z), r, c, n, r2)


def tahta_duvar(g, a, b, y0, y1, L=ODA, en=.24, kal=.05, bos=(), at=AHSAP):   # dik tahtalar: her biri ayri ton, boy, hafif egri; bos = [(u0, u1, z0, z1)] aciklik
    A, C = V((a[0], 0, a[1])), V((b[0], 0, b[1])); L_ = (C - A).length; n = max(1, round(L_ / en)); w = L_ / n; ya = math.degrees(math.atan2(-(b[1] - a[1]), b[0] - a[0]))
    for i in range(n):
        u = (i + .5) * w; q = A + (C - A) * (u / L_); P = [(y0, y1)]
        for u0, u1, z0, z1 in bos: P = [s for (s0, s1) in P for s in ([(s0, min(s1, z0)), (max(s0, z1), s1)] if u0 < u < u1 else [(s0, s1)]) if s[1] - s[0] > .03]
        for s0, s1 in P: j = g.r.uniform(-.02, .025); B(g, (q.x, (s0 + s1) / 2 + j, q.z), (w - .012, s1 - s0, kal + g.r.uniform(-.008, .012)), ton(g, L), at, (0, ya, g.r.uniform(-.7, .7)))


def cati(g, x, z, y, w, d, yuk, tur='saz', boyuna=True):   # besik cati: mahya x boyunca (boyuna) ya da z boyunca; ust uste binen siralar
    sg = 4 if tur == 'saz' else 6; q = d / 2 if boyuna else w / 2; U_ = w if boyuna else d; eg = math.degrees(math.atan2(yuk, q)); L = math.hypot(yuk, q) / sg
    for s in (-1, 1):
        for i in range(sg):
            t = (i + .5) / sg; o = q * (1 - t); yy = y + yuk * t + .05; n = 1 if tur == 'saz' and U_ < 1.2 else round(U_ / (.55 if tur == 'saz' else .3)); e = U_ / n
            for k in range(n):
                u = -U_ / 2 + (k + .5) * e; c = ton(g, SAZ if tur == 'saz' else PAD, .85, 1.08); kal = .16 if tur == 'saz' else .05; j = g.r.uniform(-.02, .02); bo = (e + (.03 if tur == 'saz' else -.012), kal, L * 1.45 + j)
                if boyuna: B(g, (x + u, yy + j * .5, z + s * o), bo, c, BEZ if tur == 'saz' else AHSAP, (s * eg - s * 4, 0, g.r.uniform(-1.2, 1.2)))
                else: B(g, (x + s * o, yy + j * .5, z + u), (bo[2], kal, bo[0]), c, BEZ if tur == 'saz' else AHSAP, (0, 0, -s * eg + s * 4))
    P = [(x - w / 2 - .1, y + yuk + .1, z), (x + w / 2 + .1, y + yuk + .1, z)] if boyuna else [(x, y + yuk + .1, z - d / 2 - .1), (x, y + yuk + .1, z + d / 2 + .1)]; S_(g, P[0], P[1], .11 if tur == 'saz' else .08, KUREK, 8)
    for s in (-1, 1):   # alinlik ucgenleri: kademeli tahtalar
        for k in range(4): t = (k + .5) / 4; e = 2 * q * .86 * (1 - t); v = U_ / 2 * .86 * s; B(g, (x + v, y + yuk * t, z) if boyuna else (x, y + yuk * t, z + v), (.05, yuk / 4, e) if boyuna else (e, yuk / 4, .05), ton(g, ODA, .8, .95))


def kaz(g, x, z, y0, y1, r=.08, c=None): dilim(g, x, z, y0 - .25, y1, r, c or ton(g, ODUN, .7, .85), 7, r * .92)
def tas_halka(g, x, z, y, r, b, kat, n, en=.3):
    for k in range(kat):
        for i in range(n): a = math.tau * (i + .5 * (k % 2)) / n; B(g, (x + math.cos(a) * r, y + b / kat * (k + .5), z + math.sin(a) * r), (math.tau * r / n - .015, b / kat - .015, en + g.r.uniform(-.03, .05)), kat_renk(g.r.choice(TASC), g.r.uniform(.8, 1.05)), None, (g.r.uniform(-2, 2), 90 - math.degrees(a), 0), BETON)
def topak(g, p, r, c, yas=1., n=8, at=BEZ):   # yumusak kure (cuval, ot, hamur)
    R = [(-1, .02), (-.75, .62), (-.3, .95), (.2, 1.), (.65, .74), (.92, .36), (1, .02)]; g.boru([(p[0], -p[2], p[1] + a * r * yas) for a, _ in R], [r * q for _, q in R], c, n, at) if 0 else [g.boru([(p[0], -p[2], p[1] + R[i][0] * r * yas), (p[0], -p[2], p[1] + R[i + 1][0] * r * yas)], r * R[i][1], c, n, at, PARCA, r * R[i + 1][1]) for i in range(6)]
def cuv(g, x, y, z, c=HASIR, r=.27): topak(g, (x, y + r * .72, z), r, kat_renk(c, g.r.uniform(.88, 1.06)), .78, 9); dilim(g, x + .02, z, y + r * 1.4, y + r * 1.75, .05, c, 6, .1); dilim(g, x + .02, z, y + r * 1.4, y + r * 1.48, .062, IP, 6)
def fici_(g, x, y, z, r=.31, b=.86):
    for a0, a1, r0, r1 in ((0, .3, .86, 1), (.3, .7, 1, 1), (.7, 1, 1, .86)): dilim(g, x, z, y + b * a0, y + b * a1, r * r0, ton(g, ODUN, .8, .95), 12, r * r1)
    for t, k in ((.08, .91), (.3, 1.02), (.7, 1.02), (.92, .91)): dilim(g, x, z, y + b * t - .02, y + b * t + .02, r * k + .008, h('#4a4c50'), 12)
def kova_(g, x, y, z, yan=False):
    if yan: S_(g, (x - .17, y + .15, z), (x + .17, y + .15, z), .12, ODUN[0], 10, .16); S_(g, (x + .171, y + .15, z), (x + .175, y + .15, z), .13, KOYU, 10)
    else: dilim(g, x, z, y, y + .32, .13, ODUN[0], 10, .165); dilim(g, x, z, y + .322, y + .326, .14, h('#4f7f95'), 10); [dilim(g, x, z, y + q, y + q + .025, .15 + q * .05, h('#4a4c50'), 10) for q in (.06, .22)]; g.boru([G((x - .16, y + .3, z)), G((x - .1, y + .48, z)), G((x + .1, y + .48, z)), G((x + .16, y + .3, z))], .012, IP, 5, BEZ)
def sandik_(g, x, y, z, w, b, d, a=0, acik=False):
    c = ton(g, ODA); B(g, (x, y + b / 2, z), (w - .04, b, d - .04), kat_renk(c, .8), AHSAP, (0, a, 0)); R = Matrix.Rotation(math.radians(a), 3, 'Y'); T = lambda p: tuple(V((x, y, z)) + R @ V(p))
    for s in (-1, 1):
        for k in range(3): B(g, T((0, b * (k + .5) / 3, s * d / 2)), (w, b / 3 - .015, .03), ton(g, ODA), AHSAP, (0, a, 0)); B(g, T((s * w / 2, b * (k + .5) / 3, 0)), (.03, b / 3 - .015, d), ton(g, ODA), AHSAP, (0, a, 0))
        for q in (-1, 1): B(g, T((s * w / 2, b / 2, q * d / 2)), (.06, b + .01, .06), KOYU, AHSAP, (0, a, 0))
    if acik: B(g, T((0, b + .003, 0)), (w - .07, .01, d - .07), h('#17120e'), DUZ, (0, a, 0))
    else: [B(g, T(((k - 1) * w / 3, b + .02, 0)), (w / 3 - .012, .035, d + .04), ton(g, ODA), AHSAP, (0, a, 0)) for k in range(3)]
def bezcik(g, a, b, c_, d_, c, n=6, m=4, sark=.12):
    bez(g, [G(a), G(b)], [G(c_), G(d_)], c, n=n, m=m, sark=sark)
    if g.kati: return
    # alt yuz: malzeme tek yuzlu, bez() ise yuzu hep yukari cevirir -> yonu burada ters verilir
    k_ = lambda q: G((q[0], q[1] - .012, q[2] - .008)); yuz = g.yuz
    g.yuz = lambda R, mt, U, al, N: yuz(R, mt, U, al, -N)
    try: bez(g, [k_(a), k_(b)], [k_(c_), k_(d_)], kat_renk(c, .82), n=n, m=m, sark=sark)
    finally: del g.yuz
def tezgah_(g):
    for i in range(4): B(g, (0, .82 + .004 * (i % 2), -.375 + i * .25), (2.66, .07, .235), ton(g, ODA, 1., 1.12))
    tahta_duvar(g, (-1.28, .44), (1.28, .44), .06, .78); [tahta_duvar(g, (s * 1.27, -.46), (s * 1.27, .44), .06, .78) for s in (-1, 1)]; B(g, (0, .16, 0), (2.5, .04, .86), KOYU)
    [kaz(g, sx * 1.25, sz * .48, 0, 2.3 if sz > 0 else 2.55, .055) for sx in (-1, 1) for sz in (-1, 1)]; [S_(g, (-1.4, y, z), (1.4, y, z), .04, ODUN[3], 6) for y, z in ((2.28, .48), (2.53, -.48))]


@model('gv_tezgah_kirik')
def _(g):
    if g.kati: KATI(g, (0, .45, 0), (2.66, .9, 1.)); return
    tezgah_(g); bezcik(g, (-1.45, 2.62, -.6), (.35, 2.62, -.6), (-1.45, 2.22, .85), (.1, 2.1, .7), BEZLER[1], 7, 5, .16); bezcik(g, (.35, 2.6, -.6), (1.42, 2.6, -.55), (.75, 1.35, .62), (1.38, .95, .66), kat_renk(BEZLER[1], .85), 5, 6, .05)
    sandik_(g, 1.95, 0, .95, .62, .5, .55, 28, True); sandik_(g, -1.75, 0, 1.2, .55, .42, .5, -30, True); R = [h(q) for q in ('#d8532f', '#e0a93c', '#7ea243')]
    for k in range(13): a = k * .9; topak(g, (math.cos(a) * (.6 + k * .1), .065, 1.15 + math.sin(a) * .55), .066, R[k % 3], .92, 7, DUZ)
    for k in range(5): a = k * 1.3; B(g, (-.6 + math.cos(a) * .16, .06, 1.5 + math.sin(a) * .14), (.15, .015, .11), h('#a5673f'), DUZ, (50 + k * 13, k * 70, 0))
    sandik_(g, .35, .86, .05, .42, .14, .3, 8, True); B(g, (.33, 1.12, -.13), (.42, .28, .025), ton(g, ODA), AHSAP, (-22, 8, 0)); B(g, (-.7, .865, .1), (.5, .012, .32), h('#e8e2cd'), BEZ, (0, 20, 0))
    [B(g, (-.4 + k * .5, .03, .85 + .2 * (k % 2)), (.4, .03, .09), ton(g, ODA), AHSAP, (0, k * 47, 0)) for k in range(4)]


@model('gv_firin_tezgah')
def _(g):
    if g.kati: KATI(g, (0, .45, 0), (2.66, .9, 1.)); KATI(g, (0, .85, -1.6), (1.7, 1.7, 1.25)); return
    tezgah_(g)
    for k in range(7): x0 = -1.5 + k * .4286; bezcik(g, (x0, 2.62, -.65), (x0 + .4286, 2.62, -.65), (x0, 2.2, .95), (x0 + .4286, 2.2, .95), h('#c9553a') if k % 2 else h('#efe3c8'), 2, 5, .05); bezcik(g, (x0, 2.2, .95), (x0 + .4286, 2.2, .95), (x0 + .05, 1.98, .97), (x0 + .38, 1.98, .97), h('#c9553a') if k % 2 else h('#efe3c8'), 2, 2, .01)
    dilim(g, 0, -.05, .858, .864, .42, h('#f3efe4'), 14); topak(g, (0, .93, -.05), .2, h('#ecdfbf'), .42, 10, DUZ); S_(g, (.34, .895, -.2), (.7, .895, .08), .03, ODUN[2], 8)
    for k in range(5): topak(g, (-1.08 + k * .2, .93, .24 - .03 * (k % 2)), .1, kat_renk(h('#c1843f'), g.r.uniform(.88, 1.08)), .68, 8, DUZ)
    [topak(g, (-1. + k * .2, .92, -.02), .085, kat_renk(h('#d29a55'), g.r.uniform(.9, 1.05)), .7, 8, DUZ) for k in range(4)]; cuv(g, 1.02, .86, -.2, h('#e2d8bd'), .17)
    z = -1.6   # kubbe firin: tas kaide, cadirsi camur kubbe, kemer agiz, kor, baca
    for k in range(3):
        for i in range(5):
            for s in (-1, 1): B(g, (-.68 + i * .34, .14 + k * .26, z + s * .58), (.325, .245, .16), kat_renk(g.r.choice(TASC), g.r.uniform(.8, 1.)), None, (0, 0, 0), BETON)
        for i in range(3):
            for s in (-1, 1): B(g, (s * .77, .14 + k * .26, z - .34 + i * .34), (.16, .245, .33), kat_renk(g.r.choice(TASC), g.r.uniform(.8, 1.)), None, (0, 0, 0), BETON)
    B(g, (0, .82, z), (1.78, .08, 1.36), kat_renk(TASC[1], .9), None, (0, 0, 0), BETON); kc = h('#b98a62')
    for a, r0, b_, r1 in ((.86, .74, 1.12, .73), (1.12, .73, 1.36, .62), (1.36, .62, 1.54, .4), (1.54, .4, 1.61, .1)): g.boru([G((0, a, z)), G((0, b_, z))], r0, kc, 14, None, SIVA, r1)
    B(g, (0, 1.05, z + .66), (.5, .36, .2), h('#15100d'), DUZ); isik(g, [G((-.17, .92, z + .77)), G((.17, .92, z + .77))], .05, 6)
    for k in range(7): a = math.pi * k / 6; B(g, (math.cos(a) * .32, 1.03 + math.sin(a) * .26, z + .7), (.13, .13, .24), kat_renk(TASC[k % 4], .82), None, (0, 0, math.degrees(a)), BETON)
    for k in range(6): B(g, (.42, 1.3 + k * .17, z - .3), (.27, .16, .27), kat_renk(g.r.choice(TASC), .85), None, (0, g.r.uniform(-4, 4), 0), BETON)
    [S_(g, (-1.15 + .13 * (k % 4) + .065 * (k // 4), .07 + .12 * (k // 4), z - .3), (-1.15 + .13 * (k % 4) + .065 * (k // 4), .07 + .12 * (k // 4), z + .35), .06, ton(g, ODUN), 7) for k in range(7)]; S_(g, (.98, .05, z + .75), (.86, 1.75, z + .5), .018, ODUN[2], 6); B(g, (.855, 1.85, z + .49), (.24, .3, .02), ODUN[2], AHSAP, (12, 0, 3))


@model('gv_kuyu_zehir')
def _(g):
    if g.kati: KATI(g, (0, .45, 0), (2., .9, 2.)); return
    MOR = h('#6d3a86'); tas_halka(g, 0, 0, 0, .9, .84, 3, 13, .28); dilim(g, 0, 0, .5, .52, .78, MOR, 16); [topak(g, (math.cos(a) * .4, .52, math.sin(a) * .35), r, h('#9a62b4'), .5, 7, DUZ) for a, r in ((.3, .08), (2., .05), (3.4, .1), (4.9, .06))]
    for s in (-1, 1): kaz(g, s * 1.08, 0, 0, 2.62, .075); S_(g, (s * 1.08, 1.9, 0), (s * .6, 2.55, 0), .04, ODUN[3], 6)
    S_(g, (-1.25, 2.1, 0), (1.25, 2.1, 0), .065, ODUN[1], 8); [S_(g, (-.2 + k * .055, 2.1, 0), (-.16 + k * .055, 2.1, 0), .095, IP, 8, None, BEZ) for k in range(7)]; cati(g, 0, 0, 2.55, 2.75, 1.7, .62, 'padavra')
    for a, y in ((34, .89), (-36, .94)): B(g, (0, y, 0), (2.3, .05, .22), ton(g, YENI), AHSAP, (0, a, 0)); [topak(g, (math.cos(math.radians(a)) * s * .92, y + .035, -math.sin(math.radians(a)) * s * .92), .025, DEMIR, .6, 6, METAL) for s in (-1, 1)]
    B(g, (.1, 1.45, .02), (.5, .34, .025), h('#e6dcc0'), BEZ, (0, 0, -5)); B(g, (.1, 1.45, .036), (.3, .05, .006), KIR, DUZ, (0, 0, 40)); B(g, (.1, 1.45, .036), (.3, .05, .006), KIR, DUZ, (0, 0, -50)); g.boru([G((-.05, 1.62, .01)), G((.08, 2.05, 0)), G((.25, 1.62, .01))], .008, IP, 4, BEZ)
    kova_(g, 1.65, 0, .85, True); [dilim(g, x, z, .004, .012, r, MOR, 12) for x, z, r in ((2.1, .85, .3), (2.38, 1., .16), (2.2, .62, .13))]


@model('gv_ambar')
def _(g):
    if g.kati: KATI(g, (0, 1.55, -.6), (3.2, 2.9, 2.6)); return
    z = -.6; [(dilim(g, x, z + q, 0, .16, .24, TASC[2], 9), dilim(g, x, z + q, .1, .62, .11, ODUN[3], 8), dilim(g, x, z + q, .5, .56, .22, TASC[0], 9)) for x in (-1.35, 1.35) for q in (-1.05, 1.05)]
    for i in range(13): B(g, (-1.5 + i * .25, .68, z), (.24, .1, 2.7), ton(g, ODA, .8, .95))
    for s in (-1, 1): B(g, (s * 1.45, 1.72, z), (.1, 2., 2.4), SIVAC, None, (0, 0, 0), SIVA); B(g, (s * 1.05, 1.72, .55), (.8, 2., .1), SIVAC, None, (0, 0, 0), SIVA)
    B(g, (0, 1.72, -1.75), (3., 2., .1), SIVAC, None, (0, 0, 0), SIVA); B(g, (0, 2.5, .55), (1.4, .44, .1), SIVAC, None, (0, 0, 0), SIVA); B(g, (0, .735, z), (2.7, .02, 2.2), h('#3b2e22')); B(g, (0, 1.7, -1.68), (2.75, 1.9, .02), h('#221a14'), DUZ); [B(g, (s * 1.385, 1.7, z), (.02, 1.9, 2.2), h('#2b2119'), DUZ) for s in (-1, 1)]
    for x in (-1.46, -.68, .68, 1.46): B(g, (x, 1.72, .615), (.13, 2.04, .07), KOYU)
    for y in (.78, 1.7, 2.7): B(g, (0, y, .62), (3.08, .11, .06), KOYU) if y != 1.7 else [B(g, (s * 1.07, y, .62), (.72, .09, .05), KOYU) for s in (-1, 1)]
    for s in (-1, 1): [B(g, (s * 1.51, 1.72, z + q), (.05, 2., .11), KOYU) for q in (-1.1, 0, 1.1)]
    cati(g, 0, z, 2.72, 3.9, 3.3, 1.05, 'saz'); a = math.radians(62)   # acik kapi kanadi
    for k in range(4): u = .08 + k * .16; B(g, (.66 + math.cos(a) * u, 1.58, .62 + math.sin(a) * u), (.15, 1.6, .045), ton(g, ODA), AHSAP, (0, -62, 0))
    [B(g, (.66 + math.cos(a) * .33 - .03, y, .62 + math.sin(a) * .33 + .02), (.62, .09, .04), KOYU, AHSAP, (0, -62, 0)) for y in (1.05, 2.1)]; [B(g, (0, .17 + k * .25, 1.15 - k * .28), (1.25, .07, .32), ton(g, ODA)) for k in range(2)]; [B(g, (s * .55, .2, 1.05), (.07, .4, .6), KOYU) for s in (-1, 1)]
    cuv(g, -.75, .74, -.1, HASIR, .27); B(g, (.35, .05, 1.65), (.15, .1, .06), DEMIR, METAL, (0, 30, 12)); g.boru([G((.3, .1, 1.65)), G((.28, .2, 1.63)), G((.38, .22, 1.66))], .013, DEMIR, 5)
    for k in range(60): t = g.r.random(); topak(g, (-.45 + t * 1.3 + g.r.uniform(-.14, .14), .012, 1.45 + t * 1.1 + g.r.uniform(-.14, .14)), .022, h('#f4f1e6'), .5, 4, DUZ)


@model('gv_ahir_yanik')
def _(g):
    D = ((-1.7, -1.7, 2.4, 4), (1.7, -1.7, 1.5, 1.5), (-1.7, .9, 2., -2), (1.7, .9, .9, -5))
    if g.kati: [KATI(g, (x, b / 2, z), (.24, b, .24), (0, 0, e)) for x, z, b, e in D]; return
    KOM, KUL = h('#1d1a18'), h('#575350')
    for k in range(9): a = k * 2.4; topak(g, (math.cos(a) * 1.25 * (k / 9) ** .5, -.02, -.4 + math.sin(a) * 1.1 * (k / 9) ** .5), g.r.uniform(.45, .85), kat_renk(KUL, g.r.uniform(.7, 1.1)), .12, 10, DUZ)
    for x, z, b, e in D: t = math.tan(math.radians(-e)); S_(g, (x - t * .1, -.2, z), (x + t * b * .8, b * .8, z), .12, KOM, 7, .1); S_(g, (x + t * b * .8, b * .8, z), (x + t * b, b, z), .1, KOM, 6, .012)
    for a, b, r in (((-2.1, 1.75, -1.7), (1.6, .72, -1.65), .1), ((.3, .1, 1.2), (.95, 1.35, -1.55), .1), ((-1.9, .1, 1.1), (.1, .16, -.35), .09), ((-.5, .1, -1.3), (1.2, .2, .5), .08), ((-1.2, .08, -.9), (-.3, .1, .7), .07)): S_(g, a, b, r, kat_renk(KOM, g.r.uniform(.9, 1.5)), 7, r * .7)
    for k in range(9): B(g, (g.r.uniform(-1.5, 1.4), .06, g.r.uniform(-1.5, .8)), (g.r.uniform(.4, .9), .04, .14), kat_renk(KOM, g.r.uniform(.9, 1.7)), AHSAP, (g.r.uniform(-7, 7), g.r.uniform(0, 180), 0))
    for k in range(8): x, z = g.r.uniform(-1.2, 1.2), g.r.uniform(-1.2, .5); isik(g, [G((x, .07, z)), G((x + .13, .075, z + .06))], .022, 5, .008)
    topak(g, (1.3, .2, -1.15), .55, SAZ[1], .55, 10); topak(g, (.95, .22, -.95), .42, h('#2a231b'), .6, 9); [S_(g, (1.3 + math.cos(k) * .3, .4, -1.15 + math.sin(k) * .3), (1.3 + math.cos(k) * .62, .3 + .1 * (k % 3), -1.15 + math.sin(k) * .6), .012, SAZ[k % 4], 4) for k in range(14)]
    kova_(g, -2.2, 0, 1.6); kova_(g, -1.72, 0, 1.85, True)


@model('gv_atolye')
def _(g):
    if g.kati: KATI(g, (0, .45, 0), (2.6, .9, .9)); KATI(g, (0, 1.3, -.75), (2.9, 2.6, .14)); KATI(g, (1.8, .25, .3), (.8, .5, .6)); return
    for i in range(4): B(g, (0, .84, -.34 + i * .226), (2.66, .09, .215), ton(g, ODA, 1., 1.12))
    [B(g, (sx * 1.18, .4, sz * .36), (.11, .82, .11), KOYU) for sx in (-1, 1) for sz in (-1, 1)]; B(g, (0, .22, 0), (2.3, .05, .7), ton(g, ODA)); [B(g, (0, .7, s * .36), (2.4, .1, .05), KOYU) for s in (-1, 1)]
    tahta_duvar(g, (-1.38, -.78), (1.38, -.78), .05, 2.5); [kaz(g, s * 1.42, -.78, 0, 2.75, .07) for s in (-1, 1)]; [kaz(g, s * 1.42, .92, 0, 2.35, .06) for s in (-1, 1)]; [S_(g, (-1.65, y, z), (1.65, y, z), .05, ODUN[3], 7) for y, z in ((2.72, -.78), (2.34, .92))]
    for i in range(6): t = i / 5; [B(g, (-1.6 + (k + .5) * .32, 2.83 - t * .46 + .02 * (k % 2), -.98 + t * 2.1), (.31, .045, .52), ton(g, PAD), AHSAP, (12.5, 0, g.r.uniform(-1, 1))) for k in range(10)]
    B(g, (0, 1.62, -.735), (2.4, .85, .02), h('#6d5237'))
    for k in range(8): S_(g, (-1.05 + k * .3, 1.92, -.72), (-1.05 + k * .3, 1.94, -.62), .012, DEMIR, 5, None, METAL)
    S_(g, (-1.05, 1.3, -.67), (-1.05, 1.72, -.67), .018, ODUN[2], 6); B(g, (-1.05, 1.74, -.67), (.17, .07, .06), DEMIR, METAL)
    for k, (w_, b_) in enumerate(((.07, .42), (.2, .28), (.05, .5))): B(g, (-.45 + k * .6, 1.62, -.722), (w_, b_, .006), h('#a98a63'), DUZ); B(g, (-.45 + k * .6, 1.86, -.722), (.18, .07, .006), h('#a98a63'), DUZ)
    sandik_(g, 1.8, 0, .3, .8, .46, .6, 0, True); [B(g, (1.53 + k * .27, .72, -.08), (.255, .5, .03), ton(g, ODA), AHSAP, (-14, 0, 0)) for k in range(3)]
    B(g, (.4, .895, .02), (.52, .008, .38), h('#ece3c8'), BEZ, (0, 12, 0)); [B(g, (.4 + dx, .901, .02 + dz), (w_, .003, .012), h('#4d5a66'), DUZ, (0, a, 0)) for dx, dz, w_, a in ((0, -.1, .34, 12), (0, .1, .34, 12), (-.16, 0, .2, 102), (.16, 0, .2, 102), (0, 0, .28, 50))]
    S_(g, (-.75, .9, .1), (-.45, .92, .2), .025, ODUN[0], 6); B(g, (-.42, .93, .21), (.07, .08, .05), DEMIR, METAL, (0, -18, 0)); dilim(g, -.95, -.15, .885, 1.02, .06, h('#71543a'), 9); [B(g, (g.r.uniform(-1.2, 1.1), .012, g.r.uniform(.55, 1.2)), (.1, .012, .03), kat_renk(YENI[0], g.r.uniform(.9, 1.15)), DUZ, (0, g.r.uniform(0, 180), 10)) for k in range(26)]


@model('gv_ilan')
def _(g):
    if g.kati: KATI(g, (0, 1.35, 0), (2.3, 1.6, .14)); [KATI(g, (s * 1.12, .3, 0), (.16, .6, .16)) for s in (-1, 1)]; return
    for s in (-1, 1): kaz(g, s * 1.12, 0, 0, 2.5, .075); B(g, (s * 1.12, .06, 0), (.36, .16, .36), kat_renk(TASC[1], .85), None, (0, 12, 0), BETON); S_(g, (s * 1.12, .6, 0), (s * 1.12, .1, -.5), .04, ODUN[3], 6)
    for i in range(6): B(g, (0, .97 + i * .215, 0), (2.18, .205, .05), ton(g, ODA))
    [B(g, (s * 1.02, 1.5, .035), (.08, 1.34, .04), KOYU) for s in (-1, 1)]; cati(g, 0, 0, 2.32, 2.85, .85, .36, 'padavra')
    for k, (x, y, w_, b_) in enumerate(((-.68, 1.82, .42, .54), (.02, 1.84, .46, .52), (.68, 1.8, .4, .54), (-.34, 1.22, .42, .5), (.38, 1.2, .5, .46))):
        e = g.r.uniform(-5, 5); B(g, (x, y, .034), (w_, b_, .008), kat_renk(h('#e9dfc2'), g.r.uniform(.9, 1.04)), BEZ, (0, 0, e)); topak(g, (x, y + b_ * .44, .045), .016, KIR, .6, 6, DUZ)
        B(g, (x, y + .09, .0395), (.15, .19, .004), h('#d3b48d'), DUZ, (0, 0, e)); B(g, (x, y + .185, .042), (.18, .07, .005), h('#2f2825'), DUZ, (0, 0, e)); [B(g, (x + s * .08, y + .12, .042), (.035, .13, .005), h('#2f2825'), DUZ, (0, 0, e)) for s in (-1, 1)]; [B(g, (x + s * .035, y + .09, .043), (.03, .014, .004), h('#2f2825'), DUZ, (0, 0, e)) for s in (-1, 1)]
        [B(g, (x, y - .09 - j * .045, .0395), (w_ * (.66 - .12 * j), .017, .004), KIR if j == 0 else h('#3d3530'), DUZ, (0, 0, e)) for j in range(3)]
    for x, z, b_ in ((.5, .5, .2), (.62, .58, .13), (.36, .6, .1)): S_(g, (x, 0, z), (x, b_, z), .04, h('#efe6cf'), 7, None, DUZ); isik(g, [G((x, b_, z)), G((x, b_ + .05, z)), G((x, b_ + .12, z))], .026, 6, .004)
    dilim(g, .1, .58, 0, .09, .07, h('#8d5d46'), 9, .12); topak(g, (.1, .1, .58), .08, h('#f1ead6'), .5, 7, DUZ); [S_(g, (-.35 + k * .05, .02, .45 + k * .02), (-.42 + k * .08, .3, .4), .008, YES[k % 4], 4) for k in range(4)]; [topak(g, (-.42 + k * .08, .32, .4), .035, (h('#e8e4f0'), h('#e6c04a'))[k % 2], .7, 6, DUZ) for k in range(4)]


@model('gv_bariyer_dikme')
def _(g):
    if g.kati: KATI(g, (0, .6, 0), (.3, 1.3, .3)); return
    dilim(g, 0, 0, -.3, 1.25, .13, ODUN[3], 9, .12); dilim(g, 0, 0, 1.25, 1.31, .17, KOYU, 9); [S_(g, (0, .75, 0), (s * .5, 0, .1), .05, ODUN[1], 6) for s in (-1, 1)]; dilim(g, 0, 0, .95, 1.07, .14, KIR, 9)
    for k in range(6): a = k * 1.05; B(g, (math.cos(a) * .26, .06, math.sin(a) * .26), (.22, .2, .2), kat_renk(g.r.choice(TASC), .85), None, (0, k * 50, 8), BETON)


@model('gv_bariyer_kol')   # kok = mentese; +x yone uzanir
def _(g):
    if g.kati: return
    for k in range(8): S_(g, (-.2 + k * .85, 0, 0), (.65 + k * .85, 0, 0), .075, h('#e7dfca') if k % 2 else h('#b03a2c'), 9)
    B(g, (-.5, -.02, 0), (.5, .4, .36), kat_renk(TASC[2], .85), None, (0, 0, 4), BETON); [S_(g, (x, -.24, 0), (x, .22, 0), .2, IP, 8, None, BEZ) for x in ()]; [B(g, (-.5 + s * .13, -.02, 0), (.05, .43, .39), IP, BEZ, (0, 0, 4)) for s in (-1, 1)]; B(g, (3.2, -.28, .0), (.7, .38, .03), h('#e9dfc2')); B(g, (3.2, -.28, .02), (.42, .07, .01), KIR, DUZ); [S_(g, (3.2 + s * .28, -.1, 0), (3.2 + s * .28, .0, 0), .01, IP, 4) for s in (-1, 1)]


@model('gv_nobet_kulube')   # penceresi -x (yola) bakar
def _(g):
    if g.kati: KATI(g, (0, 1.2, 0), (2.2, 2.4, 2.2)); return
    B(g, (0, .08, 0), (2.4, .2, 2.4), kat_renk(TASC[2], .85), None, (0, 0, 0), BETON); tahta_duvar(g, (-1.08, 1.08), (1.08, 1.08), .18, 2.3); tahta_duvar(g, (-1.08, -1.08), (1.08, -1.08), .18, 2.3); tahta_duvar(g, (1.08, -1.08), (1.08, 1.08), .18, 2.3); tahta_duvar(g, (-1.08, -1.08), (-1.08, 1.08), .18, 2.3, bos=[(.45, 1.7, 1.1, 1.85)])
    B(g, (-1., 1.45, 0), (.03, .8, 1.3), h('#17120f'), DUZ); B(g, (-1.2, 1.08, 0), (.34, .05, 1.4), ton(g, ODA, 1., 1.1)); S_(g, (-1.02, 1.86, 0), (-1.5, 2.05, 0), .02, ODUN[1], 5); [B(g, (-1.36, 1.98, -.5 + k * .25), (.7, .035, .24), ton(g, PAD), AHSAP, (0, 0, -20)) for k in range(5)]
    [B(g, (sx * 1.1, 1.22, sz * 1.1), (.15, 2.3, .15), KOYU) for sx in (-1, 1) for sz in (-1, 1)]; cati(g, 0, 0, 2.3, 3., 3.1, 1.05, 'padavra'); B(g, (.35, .98, 1.13), (.72, 1.6, .05), kat_renk(ODA[3], .85), KAPI); topak(g, (.1, .95, 1.17), .03, DEMIR, 1, 6, METAL); fener_(g, -.75, -1.42, 1.85, .13, .3)


@model('gv_gozetleme')
def _(g):
    if g.kati: KATI(g, (0, 2.8, 0), (2.3, 5.6, 2.3)); return
    T = lambda y: 1.35 - .3 * min(1, y / 5.6); K_ = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for a, b in K_: S_(g, (a * T(0), -.3, b * T(0)), (a * T(5.6), 7.55, b * T(5.6)), .12, ton(g, ODUN, .75, .9), 8, .1); B(g, (a * T(0), .08, b * T(0)), (.5, .24, .5), kat_renk(TASC[1], .8), None, (0, 9, 0), BETON)
    for i in range(4):
        a, b = K_[i], K_[(i + 1) % 4]
        for y in (1.7, 3.6): t = T(y); S_(g, (a[0] * t, y, a[1] * t), (b[0] * t, y, b[1] * t), .07, ton(g, ODUN, .8, .95), 6)
        for y0, y1 in ((.2, 1.7), (1.7, 3.6), (3.6, 5.4)): S_(g, (a[0] * T(y0), y0, a[1] * T(y0)), (b[0] * T(y1), y1, b[1] * T(y1)), .045, ton(g, ODUN, .8, .95), 6)
        for y in (6.05, 6.45): S_(g, (a[0] * 1.42, y, a[1] * 1.42), (b[0] * 1.42, y, b[1] * 1.42), .045, ton(g, ODUN), 6)
        S_(g, (a[0] * 1.42, 5.6, a[1] * 1.42), (a[0] * 1.42, 6.55, a[1] * 1.42), .06, ODUN[3], 6)
    for i in range(12): B(g, (-1.4 + (i + .5) * .235, 5.64, 0), (.225, .07, 2.9), ton(g, ODA))
    [B(g, (0, 5.5, s * .9), (2.9, .16, .13), KOYU) for s in (-1, 1)]; cati(g, 0, 0, 7.35, 3.6, 3.6, 1.15, 'padavra'); [S_(g, (s * .24, .0, 1.72), (s * .24, 5.75, 1.35), .04, ODUN[1], 6) for s in (-1, 1)]; [S_(g, (-.26, .35 + k * .36, 1.7 - k * .0232), (.26, .35 + k * .36, 1.7 - k * .0232), .026, ODUN[2], 6) for k in range(15)]
    bezcik(g, (-1.3, 6.45, 1.47), (-.35, 6.45, 1.47), (-1.3, 5.75, 1.5), (-.35, 5.75, 1.5), KIR, 5, 4, .04); topak(g, (.75, 5.95, -.75), .3, h('#b98a3e'), 1., 10, METAL); S_(g, (.75, 6.25, -.75), (.75, 7.3, -.75), .015, IP, 4)


@model('gv_flama')   # bayrak diregi: bez malzemesi ruzgarda oynar
def _(g):
    if g.kati: KATI(g, (0, 1.2, 0), (.16, 2.4, .16)); return
    dilim(g, 0, 0, -.3, 4.7, .06, ODUN[3], 8, .045); topak(g, (0, 4.76, 0), .08, h('#c9a24a'), 1., 8, METAL); S_(g, (-.05, 4.5, 0), (1.05, 4.5, 0), .025, ODUN[1], 6); bezcik(g, (.05, 4.48, 0), (1., 4.48, 0), (.05, 2.6, 0), (1., 2.75, 0), KIR, 5, 9, .05); [S_(g, (.05, 4.48 - k * .45, 0), (0, 4.48 - k * .45, 0), .012, IP, 4) for k in range(4)]
    for k in range(5): a = k * 1.26; B(g, (math.cos(a) * .19, .05, math.sin(a) * .19), (.2, .18, .18), kat_renk(g.r.choice(TASC), .85), None, (0, k * 60, 5), BETON)


@model('gv_av_aski')
def _(g):
    if g.kati: [KATI(g, (s * 1.25, 1., 0), (.2, 2., .8)) for s in (-1, 1)]; return
    for s in (-1, 1): [S_(g, (s * 1.25, -.1, q * .5), (s * 1.25, 2.3, -q * .12), .055, ton(g, ODUN, .8, .95), 7, .045) for q in (-1, 1)]; [S_(g, (s * 1.25 - .05 + k * .03, 2.03, 0), (s * 1.25 - .03 + k * .03, 2.03, 0), .13, IP, 8, None, BEZ) for k in range(4)]
    S_(g, (-1.65, 2.08, 0), (1.65, 2.08, 0), .05, ODUN[2], 8, .042); [g.boru([G((x, 2.08, 0)), G((x, 1.93, 0)), G((x + .05, 1.86, 0)), G((x + .09, 1.92, 0))], .012, DEMIR, 5) for x in (-.8, 0, .8)]


@model('gv_av_cardak')   # on = +z
def _(g):
    if g.kati: KATI(g, (0, .5, -.6), (2.2, 1., 1.2)); return
    for s in (-1, 1): S_(g, (s * 1.15, -.2, .8), (s * 1.15, 1.78, .8), .055, ODUN[1], 7); S_(g, (s * 1.12, 1.72, .85), (s * 1.12, .05, -1.35), .05, ODUN[3], 7)
    S_(g, (-1.35, 1.72, .8), (1.35, 1.72, .8), .05, ODUN[0], 7); [S_(g, (-1.15, 1.72 - t * 1.67, .85 - t * 2.2 - .03), (1.15, 1.72 - t * 1.67, .85 - t * 2.2 - .03), .03, ODUN[2], 6) for t in (.33, .66)]
    P = [h(q) for q in ('#7a5a3c', '#8f6c49', '#5f4632', '#a07d55')]
    for k, (x0, x1) in enumerate(((-1.32, -.4), (-.5, .5), (.42, 1.32))): bezcik(g, (x0, 1.84, .98), (x1, 1.84, .98), (x0 + .04, .08, -1.38), (x1 - .02, .08, -1.38), P[k], 4, 7, .07)
    bezcik(g, (-.75, 1.4, .33), (-.05, 1.44, .36), (-.7, .85, -.36), (0, .8, -.42), P[3], 3, 3, .02); topak(g, (0, .02, -.2), .8, SAZ[1], .1, 12); bezcik(g, (-.85, .17, .2), (.85, .17, .2), (-.85, .17, -.7), (.85, .17, -.7), P[2], 6, 4, .05); topak(g, (-.62, .2, -.25), .18, P[3], .6, 8)
    dilim(g, 1.42, .95, 0, .72, .075, h('#5b3a28'), 8, .09); [S_(g, (1.38 + k * .025, .5, .93 + .03 * (k % 2)), (1.36 + k * .035, 1.02, .93 + .03 * (k % 2)), .007, h('#d9ceb0'), 4) for k in range(5)]; [B(g, (1.36 + k * .035, .98, .93 + .03 * (k % 2)), (.035, .1, .006), (KIR, h('#ece6d8'))[k % 2], DUZ) for k in range(5)]
    g.boru([G((1.2, .05 + 1.4 * t, .95 + .22 * math.sin(math.pi * t))) for t in (0, .15, .35, .5, .65, .85, 1)], .017, h('#5a3824'), 6, AHSAP); S_(g, (1.2, .05, .95), (1.2, 1.45, .95), .004, h('#e8e2d0'), 4)


@model('gv_ates_tasi')
def _(g):
    if g.kati: return
    for k in range(10): a = k * .628; B(g, (math.cos(a) * .43, .06, math.sin(a) * .43), (g.r.uniform(.19, .27), g.r.uniform(.16, .24), .2), kat_renk(g.r.choice(TASC), g.r.uniform(.6, .9)), None, (g.r.uniform(-9, 9), 90 - math.degrees(a), g.r.uniform(-9, 9)), BETON)
    dilim(g, 0, 0, 0, .025, .36, h('#38332f'), 12); [S_(g, (math.cos(a) * .3, .04, math.sin(a) * .3), (-math.cos(a) * .06, .24, -math.sin(a) * .06), .045, kat_renk(h('#2a201a'), g.r.uniform(.8, 1.5)), 6, .03) for a in (0, 1.2, 2.5, 3.7, 5.)]; [isik(g, [G((math.cos(a) * .14, .04, math.sin(a) * .14)), G((math.cos(a) * .2, .05, math.sin(a) * .2))], .03, 5, .015) for a in (.6, 1.9, 3.1, 4.4, 5.6)]


@model('gv_kutuk_balta')
def _(g):
    if g.kati: KATI(g, (0, .26, 0), (.6, .52, .6)); return
    dilim(g, 0, 0, -.1, .44, .29, ODUN[3], 11, .25); [dilim(g, 0, 0, .44 + k * .001, .441 + k * .001, r, c, 11) for k, (r, c) in enumerate(((.245, h('#c9a06a')), (.17, h('#b98d58')), (.09, h('#c9a06a'))))]; S_(g, (-.05, .5, 0), (.3, 1.02, .02), .019, ODUN[2], 7); B(g, (-.06, .51, 0), (.2, .13, .035), DEMIR, METAL, (0, 0, -34)); [B(g, (math.cos(k * 1.7) * .45, .03, math.sin(k * 1.7) * .4), (.22, .06, .09), ton(g, YENI), AHSAP, (0, k * 61, 6)) for k in range(6)]


@model('gv_nobet_kabin')
def _(g):
    if g.kati: KATI(g, (0, 1.1, -.2), (2.4, 2.2, 1.9)); return
    B(g, (0, .05, -.15), (2.5, .12, 1.9), kat_renk(TASC[2], .85), None, (0, 0, 0), BETON); tahta_duvar(g, (-1.18, -.95), (1.18, -.95), .1, 2.25); [tahta_duvar(g, (s * 1.15, -.95), (s * 1.15, .55), .1, 2.25) for s in (-1, 1)]; [B(g, (s * 1.15, 1.15, z), (.15, 2.3, .15), KOYU) for s in (-1, 1) for z in (-.95, .64)]
    [B(g, (0, .95, .36 + k * .17), (2.36, .06, .16), ton(g, ODA, 1., 1.12)) for k in range(3)]; tahta_duvar(g, (-1.08, .68), (1.08, .68), .1, .9, en=.27); B(g, (0, 2.24, .64), (2.5, .13, .14), KOYU); cati(g, 0, -.12, 2.28, 3.05, 2.45, .82, 'padavra')
    B(g, (-.5, 1.0, .5), (.44, .035, .31), h('#efe6cd'), BEZ, (0, 6, 0)); B(g, (-.5, 1.02, .5), (.012, .012, .31), KOYU, DUZ, (0, 6, 0)); [B(g, (-.5 + s * .11, 1.019, .42 + j * .045), (.15, .003, .012), h('#3b3430'), DUZ, (0, 6, 0)) for s in (-1, 1) for j in range(4)]; S_(g, (-.2, .99, .42), (-.12, 1.0, .58), .008, KOYU, 5); dilim(g, .6, .45, .98, 1.08, .038, h('#8ba08c'), 9, .05); dilim(g, .82, .4, .98, 1.13, .09, h('#6f5140'), 10, .07)
    bezcik(g, (-1.08, 2.2, .72), (1.08, 2.2, .72), (-1.08, 1.86, .74), (1.08, 1.86, .74), h('#33506b'), 8, 2, .03); [fener_(g, s * 1.32, -.72, 1.75, .13, .32) for s in (-1, 1)]; B(g, (0, 1.35, -.89), (.62, .42, .012), h('#e9dfc2'), BEZ); [B(g, (-.1 + k * .13, 1.35, -.88), (.1, .012 + .02 * k, .006), h('#8a5a3a'), DUZ, (0, 0, 30 * k)) for k in range(3)]


@model('gv_mizraklik')
def _(g):
    if g.kati: KATI(g, (0, .7, 0), (1., 1.4, .3)); return
    for s in (-1, 1): B(g, (s * .46, .7, 0), (.08, 1.42, .1), KOYU); B(g, (s * .46, .05, 0), (.1, .1, .5), KOYU)
    [B(g, (0, y, z), (1., .07, .06), ODUN[3]) for y in (.45, 1.28) for z in (-.09, .09)]; B(g, (0, .12, 0), (.95, .05, .26), ODUN[1])
    for k in range(4): x = -.3 + k * .2; S_(g, (x, .14, 0), (x + .02, 2.25, -.03), .019, ton(g, ODUN, 1., 1.15), 7); B(g, (x + .02, 2.27, -.03), (.05, .08, .05), KIR if k % 2 else h('#33506b'), BEZ); S_(g, (x + .02, 2.28, -.03), (x + .021, 2.4, -.03), .024, DEMIR, 4, .04, METAL); S_(g, (x + .021, 2.4, -.03), (x + .023, 2.64, -.03), .04, DEMIR, 4, .003, METAL)


@model('gv_yon_tabela')
def _(g):
    if g.kati: KATI(g, (0, .8, 0), (.16, 1.6, .16)); return
    dilim(g, 0, 0, -.25, 1.95, .06, ODUN[3], 7, .05); B(g, (0, 1.5, .06), (1., .58, .045), ton(g, ODA, 1., 1.1)); [B(g, (0, 1.5 + s * .29, .07), (1.06, .05, .06), KOYU) for s in (-1, 1)]; [B(g, (-.05 * k, 1.64 - k * .135, .087), (.7 - k * .13, .035, .006), h('#2b2420'), DUZ) for k in range(3)]; B(g, (.36, 1.42, .087), (.13, .13, .006), KIR, DUZ); [B(g, (s * .16, 1.9, .03), (.4, .04, .3), ton(g, PAD), AHSAP, (0, 0, -s * 22)) for s in (-1, 1)]


@model('gv_isaret_ates')
def _(g):
    if g.kati: KATI(g, (0, .7, 0), (2.4, 1.4, 2.4)); KATI(g, (0, 1.5, 0), (1.5, .4, 1.5)); return
    for k in range(4): tas_halka(g, 0, 0, k * .33, 1.24 - k * .07, .33, 1, 13 - k, .42)
    dilim(g, 0, 0, 1.18, 1.34, 1.08, kat_renk(TASC[3], .8), 16); D_ = h('#34322f'); [S_(g, (math.cos(a) * .75, 1.3, math.sin(a) * .75), (math.cos(a) * .55, 1.6, math.sin(a) * .55), .045, D_, 6, None, METAL) for a in (.5, 1.55, 2.6, 3.65, 4.7, 5.75)]
    for y0, y1, r0, r1 in ((1.36, 1.5, .4, .68), (1.5, 1.72, .68, .8)): dilim(g, 0, 0, y0, y1, r0, D_, 16, r1)
    dilim(g, 0, 0, 1.66, 1.725, .84, h('#4a4744'), 16); dilim(g, 0, 0, 1.726, 1.735, .74, h('#1b1613'), 16)
    for k in range(9): a = k * .7; S_(g, (math.cos(a) * .55, 1.78 + .1 * (k % 3), math.sin(a) * .55), (-math.cos(a) * .4, 1.86 + .12 * (k % 3), -math.sin(a) * .42), .065, ton(g, ODUN, .7, 1.), 7)
    [B(g, (0, .12 + k * .24, 1.95 - k * .26), (1.0, .24, .3), kat_renk(TASC[k], .85), None, (0, 0, 0), BETON) for k in range(2)]


def istif(g, kat, n, r, L, c=ODUN):
    for k in range(kat):
        for i in range(n - k): z = (i - (n - k - 1) / 2) * r * 2.04; j = g.r.uniform(-.06, .06); y = r + k * r * 1.75; S_(g, (-L / 2 + j, y, z), (L / 2 + j, y, z), r * g.r.uniform(.9, 1.), ton(g, c, .72, .95), 9); [S_(g, (s * L / 2 + j, y, z), (s * (L / 2 + .004) + j, y, z), r * .84, h('#c9a06a'), 9) for s in (-1, 1)]


@model('gv_odun_istif')
def _(g):
    if g.kati: KATI(g, (0, .27, 0), (1.1, .54, 1.05)); return
    istif(g, 3, 5, .11, 1.05); [dilim(g, x, s * .64, -.2, .7, .035, ODUN[3], 6) for x in (-.4, .4) for s in (-1, 1)]


@model('gv_tomruk_istif')
def _(g):
    if g.kati: KATI(g, (0, .26, 0), (3., .52, 1.3)); return
    istif(g, 2, 5, .14, 3.); [dilim(g, x, s * .78, -.25, .55, .045, ODUN[3], 6) for x in (-1.1, 1.1) for s in (-1, 1)]


@model('gv_tomruk')   # omuzda: z boyunca, ortasi kokte
def _(g): S_(g, (0, 0, -1.4), (0, 0, 1.4), .12, ODUN[1], 9, .11); [S_(g, (0, 0, s * 1.4), (0, 0, s * 1.404), .1, h('#c9a06a'), 9) for s in (-1, 1)]; S_(g, (.08, .06, .5), (.17, .16, .56), .03, ODUN[3], 6)


@model('gv_tahta')   # onarim tahtasi: 0.5 x 2.2, kok alt orta
def _(g):
    [B(g, (s * .125, 1.1 + s * .008, 0), (.243, 2.2, .065), ton(g, YENI), AHSAP) for s in (-1, 1)]; [B(g, (0, y, .038), (.46, .1, .025), ton(g, YENI, .88, .95)) for y in (.45, 1.75)]


@model('gv_iskele')   # ust yuz y = 0; -z suya uzar (z 1.9 .. -8.1)
def _(g):
    if g.kati: KATI(g, (0, -.12, -3.1), (1.96, .24, 10.)); return
    for i in range(37): B(g, (g.r.uniform(-.03, .03), -.035 + g.r.uniform(-.005, .005), 1.76 - i * .27), (1.96 + g.r.uniform(-.05, .07), .07, .25), ton(g, ODUN), AHSAP, (0, g.r.uniform(-.8, .8), 0))
    for s in (-1, 1):
        S_(g, (s * .8, -.16, 1.8), (s * .8, -.16, -8.1), .085, ODUN[3], 7)
        for z in (.8, -1.6, -4., -6.4, -7.95): S_(g, (s * .9, .28 if z < -7 else -.02, z), (s * 1.05, -3.4, z), .095, ton(g, ODUN, .65, .8), 8, .11); dilim(g, s * .93, z, -.8, -.5, .115, h('#50503a'), 8)
        for z0, z1 in ((-1.6, -4.), (-4., -6.4)): S_(g, (s * .92, -.2, z0), (s * .98, -1.7, z1), .04, ODUN[3], 6)
    for z in (-1.6, -4., -6.4): S_(g, (-1., -.24, z), (1., -.24, z), .07, ODUN[3], 7)
    dilim(g, .74, -7.7, -.1, .62, .1, ODUN[3], 9); dilim(g, .74, -7.7, .62, .68, .13, KOYU, 9); [dilim(g, .74, -7.7, .28 + k * .055, .33 + k * .055, .135, IP, 10) for k in range(4)]; g.boru([G((.74 + math.cos(t) * .2 + .35, .02, -7.1 + math.sin(t) * .2)) for t in np.linspace(0, 11, 26)][:0] or [G((-.5 + math.cos(t) * (.16 + t * .006), .02 + t * .003, -7.4 + math.sin(t) * (.16 + t * .006))) for t in np.linspace(0, 12, 30)], .022, IP, 5, BEZ)
    x, z = -.6, -5.6; SEP = h('#b8975c'); dilim(g, x, z, 0, .4, .22, SEP, 12, .29); [dilim(g, x, z, .05 + k * .085, .075 + k * .085, .235 + k * .0145, kat_renk(SEP, .72 + .1 * (k % 2)), 12) for k in range(4)]; dilim(g, x, z, .38, .42, .305, kat_renk(SEP, .8), 12); dilim(g, x, z, .421, .425, .26, h('#3a2f22'), 12)


@model('gv_olta_sehpa')
def _(g):
    if g.kati: KATI(g, (0, .5, 0), (1.2, 1., .3)); return
    for s in (-1, 1): [S_(g, (s * .55, 0, q * .22), (s * .5, 1.02, -q * .04), .032, ODUN[3], 6) for q in (-1, 1)]
    S_(g, (-.65, .95, 0), (.65, .95, 0), .03, ODUN[1], 7)
    for k in range(3): x = -.35 + k * .33; S_(g, (x, .02, .5), (x + .05, 2.5, -.65), .016, h('#b99b52'), 6, .006); [S_(g, (x + .05 * t, .02 + 2.48 * t, .5 - 1.15 * t), (x + .05 * t + .001, .04 + 2.48 * t, .491 - 1.15 * t), .02, h('#8b7038'), 6) for t in (.15, .35, .55)]
    kova_(g, .95, 0, .3)


@model('gv_onarim_ev')   # firtinanin yiktigi kulube; bosluklar x = -1.375, -.275, .275, 1.375 (z = 1.4)
def _(g):
    if g.kati: KATI(g, (0, 1.2, -.1), (4.4, 2.4, 3.05)); return
    B(g, (0, .05, -.1), (4.7, .16, 3.3), kat_renk(TASC[2], .85), None, (0, 0, 0), BETON); tahta_duvar(g, (-2.2, -1.6), (2.2, -1.6), .1, 2.4); [tahta_duvar(g, (s * 2.2, -1.6), (s * 2.2, 1.4), .1, 2.4) for s in (-1, 1)]; [B(g, (sx * 2.2, 1.25, z), (.19, 2.5, .19), KOYU) for sx in (-1, 1) for z in (-1.6, 1.4)]; [B(g, (0, y, 1.4), (4.5, .17, .17), KOYU) for y in (.15, 2.36)]; B(g, (0, 1.25, -1.5), (4.2, 2.2, .02), h('#2a2018'), DUZ); B(g, (0, .14, -.1), (4.2, .03, 2.9), h('#4b3b2b'))
    for i in range(8):
        x = -1.925 + i * .55
        if i in (1, 3, 4, 6):
            for s in (-1, 1): b_ = g.r.uniform(.35, .85); B(g, (x + s * .125, .22 + b_ / 2, 1.38), (.235, b_, .06), ton(g, ODA, .75, .9), AHSAP, (0, 0, g.r.uniform(-4, 4))); S_(g, (x + s * .125, .22 + b_ - .02, 1.38), (x + s * .17, .4 + b_, 1.38), .045, ton(g, ODA, 1., 1.15), 4, .004)
            B(g, (x + .05, 2.18, 1.38), (.4, .2, .055), ton(g, ODA, .75, .9), AHSAP, (0, 0, g.r.uniform(-9, 9)))
        else: [B(g, (x + s * .1375, 1.25, 1.4), (.265, 2.05, .06), ton(g, ODA), AHSAP, (0, 0, g.r.uniform(-.8, .8))) for s in (-1, 1)]
    cati(g, 0, -.1, 2.42, 5.2, 3.9, 1.25, 'saz'); [B(g, (-1.7 + k * .55, .04, 1.95 + .35 * (k % 3)), (g.r.uniform(.3, .6), .05, .13), ton(g, ODA, .75, .95), AHSAP, (0, g.r.uniform(0, 180), 4)) for k in range(7)]; [S_(g, (x, .03, 2. + .3 * k), (x + .4, .04, 2.2 + .3 * k), .02, SAZ[k], 4) for k, x in enumerate((-2.4, -.3, 1.3))]
    dilim(g, -1.7, -1.2, .16, .7, .2, h('#8a5d44'), 10, .24); sandik_(g, 1.5, .15, -1., .7, .45, .5, 12)


@model('gv_yapi_temel')
def _(g):
    if g.kati: return
    for sx in (-1, 1):
        for sz in (-1, 1): B(g, (sx * 1.5, .1, sz * 1.5), (.55, .26, .55), kat_renk(g.r.choice(TASC), .95), None, (0, g.r.uniform(-5, 5), 0), BETON); dilim(g, sx * 2.25, sz * 2.25, -.2, .65, .03, ODUN[2], 6, .026); topak(g, (sx * 2.25, .62, sz * 2.25), .05, KIR, .7, 6)
    for a, b in (((-2.25, -2.25), (2.25, -2.25)), ((2.25, -2.25), (2.25, 2.25)), ((2.25, 2.25), (-2.25, 2.25)), ((-2.25, 2.25), (-2.25, -2.25))): ip(g, (a[0], a[1], .54), (b[0], b[1], .54), .05, .009, 8)
    for k in range(5): topak(g, (g.r.uniform(-1.1, 1.1), -.03, g.r.uniform(-1.1, 1.1)), g.r.uniform(.3, .6), kat_renk(TOPR, g.r.uniform(.85, 1.05)), .14, 10)


@model('gv_testere_sehpa')
def _(g):
    if g.kati: KATI(g, (0, .42, 0), (1.7, .84, .6)); return
    for s in (-1, 1): [S_(g, (s * .6, 0, q * .32), (s * .6, .98, -q * .14), .04, ODUN[3], 6) for q in (-1, 1)]; S_(g, (s * .6, .3, -.24), (s * .6, .3, .24), .03, ODUN[1], 6)
    S_(g, (-.6, .42, 0), (.6, .42, 0), .035, ODUN[1], 6); S_(g, (-1., .82, 0), (.95, .82, 0), .1, ODUN[0], 9); [S_(g, (s * .98, .82, 0), (s * .984, .82, 0), .084, h('#c9a06a'), 9) for s in (-1, 1)]; B(g, (.12, .93, 0), (.012, .11, .62), DEMIR, METAL, (12, 0, 0)); S_(g, (.12, .93, .3), (.12, 1.07, .42), .022, ODUN[2], 6); [topak(g, (.12 + g.r.uniform(-.25, .25), .0, g.r.uniform(-.3, .3)), .12, h('#d9b77c'), .16, 7, DUZ) for _ in range(5)]


@model('gv_yapi_0')
def _(g): [(dilim(g, sx * 1.5, sz * 1.5, .2, 2.9, .13, ton(g, ODUN, .95, 1.1), 9), dilim(g, sx * 1.5, sz * 1.5, 2.7, 2.78, .14, IP, 9)) for sx in (-1, 1) for sz in (-1, 1)]
@model('gv_yapi_1')
def _(g):
    for s in (-1, 1): [S_(g, (-1.8, y, s * 1.5), (1.8, y, s * 1.5), r, ton(g, ODUN, .8, .95), 8) for y, r in ((2.88, .11), (.42, .09))]; [S_(g, (s * 1.5, y + .06, -1.75), (s * 1.5, y + .06, 1.75), r, ton(g, ODUN, .8, .95), 8) for y, r in ((2.88, .1), (.42, .08))]
    for k in range(12): B(g, (-1.375 + k * .25, .53, 0), (.24, .06, 3.), ton(g, YENI, .9, 1.05))
@model('gv_yapi_2')
def _(g):
    tahta_duvar(g, (-1.42, -1.5), (1.42, -1.5), .5, 2.8, YENI, .23); [tahta_duvar(g, (s * 1.5, -1.42), (s * 1.5, 1.42), .5, 2.8, YENI, .23, bos=[(.95, 1.9, 1.35, 2.1)]) for s in (-1, 1)]; [tahta_duvar(g, (s * .62, 1.5), (s * 1.42, 1.5), .5, 2.8, YENI, .2) for s in (-1, 1)]; B(g, (0, 2.62, 1.5), (1.3, .34, .06), ton(g, YENI)); [B(g, (s * .6, 1.6, 1.52), (.09, 2.1, .1), KOYU) for s in (-1, 1)]
    for s in (-1, 1): [B(g, (s * 1.53, y, 0), (.06, .06, 1.05), KOYU) for y in (1.32, 2.13)]; [B(g, (s * 1.53, 1.72, -.3 + k * .15), (.03, .78, .03), KOYU) for k in range(5)]
@model('gv_yapi_3')
def _(g): cati(g, 0, 0, 2.95, 4.2, 4.2, 1.35, 'saz', False)


@model('gv_hedef_kutuk')   # hedef tahtasi y 1.25, on yuzu z +.4
def _(g):
    if g.kati: KATI(g, (0, .9, 0), (.52, 1.8, .52)); return
    dilim(g, 0, 0, -.2, 1.8, .27, ODUN[1], 12, .25); [dilim(g, 0, 0, 1.8 + k * .002, 1.802 + k * .002, r, c, 12) for k, (r, c) in enumerate(((.24, h('#c9a06a')), (.16, h('#b98d58')), (.07, h('#c9a06a'))))]; [dilim(g, 0, 0, y, y + .07, .282, IP, 12) for y in (.35, .42, 1.62)]
    for z, r, c in ((.27, .34, KOYU), (.31, .315, h('#ece4d0')), (.33, .22, h('#2b2725')), (.35, .135, h('#ece4d0')), (.37, .06, h('#c0392b'))): S_(g, (0, 1.25, z - .05), (0, 1.25, z), r, c, 18, None, DUZ)
    for k in range(9): a, r = g.r.uniform(0, 6.3), g.r.uniform(.06, .28); S_(g, (math.cos(a) * r, 1.25 + math.sin(a) * r, .33), (math.cos(a) * r, 1.25 + math.sin(a) * r, .374 if r < .07 else .336 + (.02 if r < .22 else 0) + (.02 if r < .135 else 0)), .011, h('#3a2c22'), 5)


@model('gv_kunai_sehpa')
def _(g):
    if g.kati: KATI(g, (0, .4, 0), (1.1, .8, .5)); return
    [B(g, (0, .76, -.165 + k * .165), (1.16, .05, .155), ton(g, ODA, 1., 1.1)) for k in range(3)]; [B(g, (sx * .47, .37, sz * .18), (.07, .74, .07), KOYU) for sx in (-1, 1) for sz in (-1, 1)]; [B(g, (s * .47, .2, 0), (.05, .05, .4), KOYU) for s in (-1, 1)]; B(g, (0, .789, 0), (1., .008, .4), h('#33506b'), BEZ)


@model('gv_atis_cizgi')
def _(g): [B(g, (-4.2 + (k + .5) * 1.4, .012, 0), (1.36, .05, .13), ton(g, ODA, 1.05, 1.2), AHSAP, (0, g.r.uniform(-.5, .5), 0)) for k in range(6)]


@model('gv_devrik_kutuk')   # z boyunca 5.4 m, kok govde ekseni
def _(g):
    if g.kati: KATI(g, (0, 0, 0), (.44, .44, 5.4)); return
    Z = np.linspace(-2.7, 2.7, 8); [S_(g, (math.sin(a) * .04, .03 * math.cos(a * 2), a), (math.sin(b) * .04, .03 * math.cos(b * 2), b), .26 - .012 * i, kat_renk(ODUN[3], .82 + .08 * (i % 2)), 11, .26 - .012 * (i + 1)) for i, (a, b) in enumerate(zip(Z, Z[1:]))]
    for s, r in ((-1, .23), (1, .15)): S_(g, (0, 0, s * 2.7), (0, 0, s * 2.71), r, h('#c9a06a'), 11); S_(g, (0, 0, s * 2.71), (0, 0, s * 2.714), r * .6, h('#a97c4b'), 11)
    for z, a, L in ((.8, -35, .55), (-1.1, 40, .4), (1.7, 15, .7)): t = math.radians(a); S_(g, (0, .1, z), (math.sin(t) * L, .1 + math.cos(t) * L, z + .15), .055, ODUN[3], 6, .03)
    [topak(g, (g.r.uniform(-.08, .08), .19, z), g.r.uniform(.14, .26), YOSUN, .3, 8) for z in (-2., -.6, .3, 1.4)]; [S_(g, (.2, .02 + .06 * k, -1.6 + k * .11), (.3, .02 + .06 * k, -1.6 + k * .11), .06, h('#c98a4b'), 8, .045) for k in range(3)]


@model('gv_calilik')
def _(g):
    if g.kati: return
    for k in range(14):
        a = k * 2.4; r = 1.15 * (k / 14) ** .5; x, z = math.cos(a) * r, math.sin(a) * r * .65; H_ = g.r.uniform(.9, 1.5); S_(g, (x * .5, 0, z * .5), (x, H_ * .7, z), .025, ODUN[3], 5)
        for j in range(26): p, q = g.r.uniform(0, 6.28), g.r.uniform(-.35, 1.2); R_ = g.r.uniform(.3, .46); B(g, (x + math.cos(p) * math.cos(q) * R_, H_ * .72 + math.sin(q) * R_, z + math.sin(p) * math.cos(q) * R_), (.2, .012, .1), ton(g, YES, .75 + .3 * max(0, math.sin(q)), 1.15), DUZ, (g.r.uniform(-50, 50), g.r.uniform(0, 360), g.r.uniform(-50, 50)))


@model('gv_zula')
def _(g):
    if g.kati: KATI(g, (0, .45, 0), (1.2, .9, 1.2)); return
    for k in range(14): a = k * .449; B(g, (math.cos(a) * .62, .38, math.sin(a) * .62), (.3, 1.0 + g.r.uniform(-.06, .06), .13), kat_renk(ODUN[3], g.r.uniform(.72, 1.)), AHSAP, (g.r.uniform(-3, 3), 90 - math.degrees(a), 0))
    dilim(g, 0, 0, .02, .05, .58, h('#1d1610'), 12); [g.boru([G((math.cos(a) * .6, .28, math.sin(a) * .6)), G((math.cos(a + .1) * .95, .1, math.sin(a + .1) * .95)), G((math.cos(a - .1) * 1.4, -.08, math.sin(a - .1) * 1.4))], .11, kat_renk(ODUN[3], .8), 7, AHSAP, PARCA, .03) for a in (.2, 1.4, 2.7, 3.9, 5.2)]; [topak(g, (math.cos(a) * .66, .3 + .2 * (k % 2), math.sin(a) * .66), .17, YOSUN, .8, 7) for k, a in enumerate((.7, 2.1, 3.3, 4.6))]


@model('gv_zula_kapak')
def _(g): dilim(g, 0, 0, -.04, .03, .74, kat_renk(ODUN[3], .85), 13, .7); dilim(g, 0, 0, .031, .036, .6, h('#a97c4b'), 13); [topak(g, (x, .04, z), r, YOSUN, .3, 8) for x, z, r in ((.2, .1, .3), (-.3, .25, .2), (-.1, -.35, .22))]; [B(g, (g.r.uniform(-.5, .5), .06, g.r.uniform(-.5, .5)), (.15, .008, .08), kat_renk(h('#a0763d'), g.r.uniform(.8, 1.2)), DUZ, (6, g.r.uniform(0, 180), 6)) for _ in range(9)]


@model('gv_kafes')   # on yuzu (+z) acik: kapi ayri
def _(g):
    if g.kati: KATI(g, (-1.45, 1.2, 0), (.2, 2.4, 3.1)); KATI(g, (1.45, 1.2, 0), (.2, 2.4, 3.1)); KATI(g, (0, 1.2, -1.45), (3.1, 2.4, .2)); return
    for j in range(9): o = (j - 4) * .34; [kaz(g, x, z, .1, 2.28, .055, ton(g, ODUN, .75, .95)) for x, z in ((-1.45, o), (1.45, o), (o, -1.45))]
    [dilim(g, sx * 1.45, sz * 1.45, -.3, 2.45, .11, ODUN[3], 9) for sx in (-1, 1) for sz in (-1, 1)]
    for y in (.28, 1.25, 2.2): [S_(g, (s * 1.45, y, -1.55), (s * 1.45, y, 1.55), .065, KOYU, 7) for s in (-1, 1)]; S_(g, (-1.55, y, -1.45), (1.55, y, -1.45), .065, KOYU, 7)
    S_(g, (-1.6, 2.36, 1.45), (1.6, 2.36, 1.45), .085, KOYU, 8); [S_(g, (-1.36 + k * .34, 2.4, -1.65), (-1.36 + k * .34, 2.4, 1.65), .06, ton(g, ODUN, .75, .9), 7) for k in range(9)]; [S_(g, (sx * 1.45, 2.2 + .04 * k, sz * 1.45), (sx * 1.45, 2.23 + .04 * k, sz * 1.45), .135, IP, 8, None, BEZ) for sx in (-1, 1) for sz in (-1, 1) for k in range(3)]
    [topak(g, (g.r.uniform(-.9, .9), 0, g.r.uniform(-.9, .9)), g.r.uniform(.4, .6), g.r.choice(SAZ), .1, 9) for _ in range(9)]; [S_(g, (x, .05, z), (x + g.r.uniform(-.3, .3), .07, z + .25), .008, g.r.choice(SAZ), 4) for x, z in [(g.r.uniform(-1.1, 1.1), g.r.uniform(-1.1, 1.)) for _ in range(24)]]; dilim(g, -.95, -.95, .02, .12, .1, h('#8a5d44'), 9, .15); kova_(g, 1., .02, -1.)


@model('gv_kafes_kapi')   # kok = sol mentese alti
def _(g):
    [dilim(g, .12 + j * .325, 0, .12, 2.22, .045, ton(g, ODUN, .95, 1.1), 7) for j in range(9)]; [B(g, (1.42, y, 0), (2.76, .11, .12), KOYU) for y in (.3, 1.2, 2.08)]; S_(g, (.15, .32, -.05), (2.7, 2.05, -.05), .035, KOYU, 6); [dilim(g, 0, 0, y - .07, y + .07, .07, DEMIR, 8) for y in (.3, 2.08)]; B(g, (2.68, 1.2, .07), (.2, .24, .03), h('#4a4c50'), METAL)


@model('gv_kilit')
def _(g):
    D_ = h('#6e7278'); B(g, (0, 0, 0), (.21, .19, .085), D_, METAL); B(g, (0, 0, .045), (.16, .14, .01), kat_renk(D_, .8), METAL); g.boru([G((math.cos(t) * .068, .09 + math.sin(t) * .08, 0)) for t in np.linspace(0, math.pi, 8)], .016, h('#a8adb3'), 6); S_(g, (0, .01, .048), (0, .01, .054), .02, h('#151515'), 8); B(g, (0, -.025, .052), (.012, .05, .006), h('#151515'), DUZ)


@model('gv_kacak_sandik')   # acik, ust agzi y .62
def _(g):
    if g.kati: KATI(g, (0, .3, 0), (1.05, .6, .74)); return
    sandik_(g, 0, 0, 0, 1., .6, .7, 0, True); [B(g, (-.33 + k * .333, .9, -.44), (.32, .66, .035), ton(g, ODA), AHSAP, (-14, 0, 0)) for k in range(3)]; [B(g, (0, y, -.42), (.96, .06, .03), KOYU, AHSAP, (-14, 0, 0)) for y in (.72, 1.08)]; [topak(g, (x, .6, z), .17, SAZ[0], .35, 7) for x, z in ((-.28, .12), (.05, -.12), (.3, .1))]


@model('gv_kacak_paket')
def _(g): B(g, (0, .1, 0), (.5, .19, .34), h('#2c2d33'), BEZ); B(g, (0, .1, 0), (.53, .17, .3), h('#34353c'), BEZ); [B(g, p, b, IP, BEZ) for p, b in (((0, .1, 0), (.545, .025, .02)), ((-.1, .1, 0), (.025, .2, .355)), ((.13, .1, 0), (.025, .2, .355)))]; topak(g, (-.1, .21, 0), .03, IP, .8, 6)


@model('gv_pirinc_cuval')   # yatik, kok alt
def _(g):
    for a, b, r0, r1 in ((-.3, -.24, .08, .15), (-.24, -.1, .15, .185), (-.1, .1, .185, .185), (.1, .24, .185, .15), (.24, .3, .15, .08)): S_(g, (a, .17, 0), (b, .17, 0), r0, h('#dccfa8'), 11, r1, BEZ)
    [S_(g, (x - .012, .17, 0), (x + .012, .17, 0), r, IP, 11, None, BEZ) for x, r in ((-.17, .178), (0, .192), (.17, .178))]; [S_(g, (s * .3, .17, 0), (s * .37, .18, 0), .05, h('#cdbd90'), 8, .075, BEZ) for s in (-1, 1)]


@model('gv_depo')
def _(g):
    if g.kati: [KATI(g, (s * 2.2, 1.3, 0), (.2, 2.6, 3.)) for s in (-1, 1)]; KATI(g, (0, 1.3, -1.5), (4.4, 2.6, .2)); KATI(g, (-1.3, .55, -.45), (1.5, .9, 1.5)); KATI(g, (1.4, .4, -.95), (1.5, .7, .8)); return
    for i in range(18): B(g, (-2.2 + (i + .5) * .2445, .07, 0), (.235, .1, 3.25), ton(g, ODA, .75, .92))
    tahta_duvar(g, (-2.2, -1.5), (2.2, -1.5), .1, 2.85); [tahta_duvar(g, (s * 2.2, -1.5), (s * 2.2, 1.5), .1, 2.6) for s in (-1, 1)]; [B(g, (sx * 2.2, (3. if sz < 0 else 2.6) / 2, sz * 1.5), (.18, 3. if sz < 0 else 2.6, .18), KOYU) for sx in (-1, 1) for sz in (-1, 1)]; B(g, (0, 2.56, 1.5), (4.7, .17, .16), KOYU); B(g, (0, 2.95, -1.5), (4.7, .15, .16), KOYU)
    for i in range(8): t = (i + .5) / 8; [B(g, (-2.6 + (k + .5) * .325, 3.12 - t * .52 + .015 * (k % 2), -1.95 + t * 4.), (.31, .045, .64), ton(g, PAD), AHSAP, (7.4, 0, g.r.uniform(-1, 1))) for k in range(16)]
    for y in (1.22, 1.92): B(g, (0, y, -1.24), (4.2, .05, .44), ton(g, ODA, 1., 1.1)); [B(g, (x, y - .12, -1.36), (.05, .2, .2), KOYU) for x in (-1.8, -.6, .6, 1.8)]
    for k in range(5): x = -1.75 + k * .48; c = kat_renk(h('#96603f'), g.r.uniform(.8, 1.15)); [dilim(g, x, -1.24, 1.245 + a, 1.245 + b, r0, c, 11, r1) for a, b, r0, r1 in ((0, .12, .09, .15), (.12, .28, .15, .14), (.28, .36, .14, .07), (.36, .42, .07, .085))]; dilim(g, x, -1.24, 1.66, 1.69, .09, h('#d9ceb0'), 10)
    [sandik_(g, .85 + k * .45, 1.25, -1.24, .36, .28, .32, k * 7) for k in range(3)]; [sandik_(g, -1.5 + k * .75, 1.95, -1.24, .5, .3, .34, -4 + k * 5) for k in range(3)]; [cuv(g, .95 + k * .35, 1.95, -1.24, HASIR, .15) for k in range(3)]
    fici_(g, -1.65, .12, -.8); fici_(g, -.95, .12, -.85); fici_(g, -1.6, .12, -.1); [cuv(g, x, y, z) for x, y, z in ((.95, .12, -1.), (1.45, .12, -.9), (1.88, .12, -1.05), (1.2, .5, -.95), (1.66, .5, -.98))]; ip(g, (-2.1, 1.3, 2.4), (2.1, 1.3, 2.4), .08, .012); [[S_(g, (x, 2.36, 1.3 - 2.6), (x, 2.1, 1.3 - 2.6), .001, IP, 4) for x in ()]]; bezcik(g, (-2.1, 2.45, 1.56), (-.7, 2.45, 1.56), (-2.1, 1.95, 1.58), (-.7, 2.0, 1.58), h('#33506b'), 6, 3, .04)


@model('gv_fener_direk')   # fener x -.5, y 1.9
def _(g):
    if g.kati: KATI(g, (0, 1.1, 0), (.16, 2.2, .16)); return
    B(g, (0, 1.12, 0), (.11, 2.3, .11), KOYU); B(g, (0, .05, 0), (.34, .2, .34), kat_renk(TASC[1], .85), None, (0, 14, 0), BETON); B(g, (-.26, 2.18, 0), (.74, .08, .08), KOYU); S_(g, (0, 1.75, 0), (-.36, 2.15, 0), .028, ODUN[3], 6); fener_(g, -.5, 0, 1.86, .15, .1)


@model('gv_gorev_kutu')   # genel gorev noktasi: muhurlu sandik + isaret flamasi
def _(g):
    if g.kati: KATI(g, (0, .3, 0), (.9, .6, .65)); return
    sandik_(g, 0, 0, 0, .9, .52, .62, 6); B(g, (0, .56, .0), (.17, .012, .66), h('#efe6cd'), BEZ, (0, 6, 0)); B(g, (.03, .4, .325), (.17, .3, .012), h('#efe6cd'), BEZ, (0, 6, 0)); [B(g, (.03, .46 - k * .06, .334), (.08, .018, .004), KIR, DUZ, (0, 6, 0)) for k in range(3)]; S_(g, (.56, -.1, -.2), (.56, 1.75, -.2), .025, ODUN[2], 6); bezcik(g, (.57, 1.72, -.2), (1.02, 1.62, -.2), (.57, 1.3, -.2), (1.02, 1.4, -.2), h('#d9992f'), 4, 3, .03)
