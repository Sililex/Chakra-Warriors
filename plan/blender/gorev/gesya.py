"""Gorev esyalari (2026-12-31). Kokler oyundaki eski kurulumla ayni: ad = alinan parca, ad + _y = yerde kalan. Godot ekseni: x yan, y yukari, z on."""
from mekan import *
ONCE = set(MODEL)
sin, cos, tau = math.sin, math.cos, math.tau
KAG, MUR, ALTIN, BEYAZ, TOP, CAM = h('#ece2c4'), h('#a3261f'), h('#d9b04c'), h('#f4efe2'), h('#5c4630'), h('#4a4c50')
OT = [h(q) for q in ('#3f7a3a', '#55924a', '#2f6638', '#6aa455')]; KEMIK = h('#e8e0ca'); LACI = h('#26376b')


def RR(r): return Rz(math.radians(r[1])) @ Matrix.Rotation(math.radians(r[0]), 3, 'X') @ Ry(-math.radians(r[2]))
def D(g, p, b, c, r=(0, 0, 0), n=9, m=6, at=DUZ, alt=-1.):   # elips (b = tam olcu); alt = -1 tam, 0 ustten yarim
    R = RR(r); o = V(G(p)); P = lambda i, j: (lambda t, a: o + R @ V((cos(t) * cos(a) * b[0] / 2, cos(t) * sin(a) * b[2] / 2, sin(t) * b[1] / 2)))((math.asin(alt) if alt > -1 else -math.pi / 2) + (math.pi / 2 - (math.asin(alt) if alt > -1 else -math.pi / 2)) * i / m, tau * j / n)
    for i in range(m):
        for j in range(n):
            Q = [P(i, j), P(i, j + 1), P(i + 1, j + 1), P(i + 1, j)]; Q = [q for k, q in enumerate(Q) if (q - Q[k - 1]).length > 1e-4]
            if len(Q) < 3: continue
            nn = sum(Q, V((0, 0, 0))) / len(Q) - o; g.yuz(Q, PARCA, g.at(at, j / n, i / m, (j + 1) / n, (i + 1) / m)[:len(Q)], c, nn)
def T_(g, p, L, c, n=10, at=DUZ, r=(0, 0, 0)):   # torna: L = [(yaricap, y)]
    R = RR(r); o = V(G(p)); H = [[o + R @ V((q * cos(tau * j / n), q * sin(tau * j / n), y)) for j in range(n)] for q, y in L]; ek = [o + R @ V((0, 0, y)) for _, y in L]
    for i in range(len(L) - 1):
        for j in range(n):
            Q = [H[i][j], H[i][(j + 1) % n], H[i + 1][(j + 1) % n], H[i + 1][j]]; Q = [q for k, q in enumerate(Q) if (q - Q[k - 1]).length > 1e-4]
            if len(Q) < 3: continue
            e = ek[i + 1] - ek[i]; nn = sum(Q, V((0, 0, 0))) / len(Q) - (ek[i] + ek[i + 1]) / 2; dr = L[i + 1][0] - L[i][0]; ax = R @ V((0, 0, 1))
            if abs(dr) > 1e-5 and abs(e.length) < 1e-4: nn = ax * (1 if dr < 0 else -1)
            g.yuz(Q, PARCA, g.at(at, j / n, i / (len(L) - 1), (j + 1) / n, (i + 1) / (len(L) - 1))[:len(Q)], c, nn)
def Y(g, P, W, c, c2=None, e=.006):   # yaprak: orta damarli kapali ince govde; P = Godot noktalari, W = genislikler
    Q = [V(G(p)) for p in P]; k = len(Q)
    def kes(i):
        t = (Q[min(i + 1, k - 1)] - Q[max(i - 1, 0)]).normalized(); y = t.cross(V((0, 0, 1))); y = y.normalized() if y.length > .05 else V((1, 0, 0)); u = y.cross(t); return Q[i] + y * W[i] / 2, Q[i] + u * e, Q[i] - y * W[i] / 2, Q[i] - u * e
    H = [kes(i) for i in range(k)]
    for i in range(k - 1):
        o = (Q[i] + Q[i + 1]) / 2
        for a, b, cc in ((0, 1, c), (1, 2, c2 or kat_renk(c, .9)), (2, 3, kat_renk(c, .7)), (3, 0, kat_renk(c, .7))):
            F = [H[i][a], H[i][b], H[i + 1][b], H[i + 1][a]]; g.yuz(F, PARCA, g.at(BEZ, 0, i / k, 1, (i + 1) / k), cc, sum(F, V((0, 0, 0))) / 4 - o)
def H_(g, x, y, z, r, c, k=.012, n=16, r2=0): R = RR((r2, 0, 0)); g.boru([V(G((x, y, z))) + R @ V((r * cos(a * tau / n), r * sin(a * tau / n), 0)) for a in range(n + 1)], k, c, 5, DUZ)   # halka
def kagit(g, p, w, d, c=KAG, a=0, yazi=3, muh=True, e=.006, r=(0, 0)):   # duz kagit + yazi satirlari + muhur
    R = RR((r[0], a, r[1])); T = lambda x, z, y=0: tuple((lambda v: (p[0] + v.x, p[1] + v.z, p[2] - v.y))(R @ V((x, -z, y)))); B(g, p, (w, e, d), c, BEZ, (r[0], a, r[1]))
    for k in range(yazi): B(g, T(w * (.28 - k * .56 / max(1, yazi - 1)), -.03 * d, e / 2 + .002), (w * .06, .004, d * g.r.uniform(.45, .74)), h('#2b2622'), DUZ, (r[0], a, r[1]))
    if muh: B(g, T(-w * .3, d * .36, e / 2 + .003), (w * .2, .005, w * .2), MUR, DUZ, (r[0], a, r[1]))
def tomar(g, p, L, r, c=h('#3c6b4c'), a=0, bant=MUR, uc=ALTIN):   # x boyunca parsomen rulosu
    R = RR((0, a, 0)); T = lambda x: tuple((lambda v: (p[0] + v.x, p[1], p[2] - v.y))(R @ V((x, 0, 0))))
    S_(g, T(-L / 2), T(L / 2), r, c, 12, at=BEZ); S_(g, T(-L * .14), T(L * .14), r * 1.05, KAG, 12, at=BEZ); bant and S_(g, T(-L * .045), T(L * .045), r * 1.12, bant, 12, at=BEZ)
    for s in (-1, 1): S_(g, T(s * L * .5), T(s * L * .57), r * 1.18, uc, 12, at=DUZ); S_(g, T(s * L * .57), T(s * L * .66), r * .45, KOYU, 8); S_(g, T(s * L * .36), T(s * L * .39), r * 1.03, uc, 12, at=DUZ)
def toprak(g, w, d, y=.035, c=TOP): D(g, (0, 0, 0), (w, y * 2, d), c, n=12, m=3, alt=0, at=BEZ); [D(g, (cos(a) * w * .46, 0, sin(a) * d * .46), (g.r.uniform(.05, .1), .05, g.r.uniform(.05, .09)), kat_renk(c, g.r.uniform(.8, 1.15)), n=6, m=3, alt=0) for a in [g.r.uniform(0, tau) for _ in range(7)]]
def tas_(g, x, y, z, b, c=None): D(g, (x, y, z), b, c or kat_renk(g.r.choice(TASC), g.r.uniform(.8, 1.)), (g.r.uniform(-8, 8), g.r.uniform(0, 90), 0), 7, 4, BEZ)
def kunai_(g, p, uc=-1, k=1.):   # dikey; uc = -1 ucu asagi. kabza ortasi p
    x, y, z = p; f = lambda q: y - uc * q * k * -1
    T = lambda q: y + uc * q * k
    S_(g, (x, T(-.055), z), (x, T(.045), z), .012 * k, h('#d8cfb4'), 7, at=BEZ); [S_(g, (x, T(-.05 + i * .022), z), (x, T(-.044 + i * .022), z), .0135 * k, h('#8f8468'), 7) for i in range(5)]
    [S_(g, (x + .018 * k * cos(a), T(-.075) + .018 * k * sin(a), z), (x + .018 * k * cos(a + .7), T(-.075) + .018 * k * sin(a + .7), z), .005 * k, CAM, 5, at=METAL) for a in [i * tau / 9 for i in range(9)]]
    A = [(x, T(.045)), (x + .03 * k, T(.085)), (x, T(.215)), (x - .03 * k, T(.085))]
    for s in (-1, 1):
        for i in range(4): F = [G((A[i][0], A[i][1], z)), G((A[(i + 1) % 4][0], A[(i + 1) % 4][1], z)), G((x, T(.09), z + s * .009 * k))]; g.yuz(F, PARCA, g.at(METAL)[:3], kat_renk(CAM, 1.15 if (i + s) % 2 else .85), G((0, 0, s)))


# ---------- otlar
def ot_(g, tohum):
    n = 9
    for k in range(n):
        a = tau * k / n + g.r.uniform(-.2, .2); L = g.r.uniform(.24, .38); y = g.r.uniform(.12, .22); c = kat_renk(g.r.choice((h('#6f8f38'), h('#84a243'), h('#5d7c30'))), g.r.uniform(.9, 1.1)); f = lambda t, yy: (cos(a) * L * t, yy, sin(a) * L * t)
        Y(g, [f(.08, .02), f(.3, y * .75), f(.55, y), f(.8, y * .85), f(1, y * .45)], [.02, .07, .1, .07, .008], c)
        for s in (-1, 1): q = (cos(a + s * .35) * L * .62, y * .9, sin(a + s * .35) * L * .62); Y(g, [f(.42, y * .9), q], [.03, .006], c)
    for k in range(3):
        x, z = g.r.uniform(-.05, .05), g.r.uniform(-.05, .05); H = g.r.uniform(.36, .55); ex, ez = x * 1.8, z * 1.8; g.boru([G((x, 0, z)), G((x * 1.2, H * .5, z * 1.2)), G((ex, H, ez))], .009, h('#6b8f3a'), 6, BEZ)
        D(g, (ex, H, ez), (.05, .05, .05), h('#5f8534'), n=8, m=4); [Y(g, [(ex, H + .015, ez), (ex + cos(a) * .045, H + .035, ez + sin(a) * .045), (ex + cos(a) * .07, H + .018, ez + sin(a) * .07)], [.012, .026, .006], h('#f0c52f') if i % 2 else h('#e3af22')) for i, a in enumerate([tau * i / 11 for i in range(11)])]; D(g, (ex, H + .03, ez), (.045, .03, .045), h('#d89a1e'), n=8, m=3)
for k in 'ab': model('gv_ot_' + k)(lambda g, k=k: ot_(g, k))
@model('gv_ot_kok')
def _(g):
    D(g, (0, -.02, 0), (.13, .08, .13), TOP, n=9, m=5, at=BEZ); g.boru([G((0, 0, 0)), G((.012, -.09, 0)), G((-.006, -.17, .01)), G((.008, -.25, 0))], .026, h('#b39a68'), 7, BEZ, PARCA, .004)
    for k in range(7): a = k * 2.4; y = -.05 - k * .022; g.boru([G((0, y, 0)), G((cos(a) * .05, y - .02, sin(a) * .05)), G((cos(a) * .085, y - .055, sin(a) * .085))], .006, h('#a08656'), 5, BEZ, PARCA, .002)
@model('gv_ot_toprak')
def _(g): toprak(g, .32, .3)
def sifa_(g, fl):
    n = 6
    for k in range(n):
        a = tau * k / n + g.r.uniform(-.25, .25); e = g.r.uniform(.05, .17); H = g.r.uniform(.32, .47); P = [(cos(a) * .025, .06, sin(a) * .025), (cos(a) * (.03 + e * .4), H * .55, sin(a) * (.03 + e * .4)), (cos(a) * (.03 + e), H, sin(a) * (.03 + e))]; g.boru([G(p) for p in P], .008, h('#4b7d3c'), 6, BEZ, PARCA, .005)
        for j in range(4):
            t = .22 + j * .2; q = [P[0][i] + (P[2][i] - P[0][i]) * t for i in range(3)]
            for s in (-1, 1): b = a + s * 1.4 + j * .5; L = .13 - j * .018; Y(g, [q, (q[0] + cos(b) * L * .5, q[1] + .03, q[2] + sin(b) * L * .5), (q[0] + cos(b) * L, q[1] - .005, q[2] + sin(b) * L)], [.012, .055 - j * .007, .005], kat_renk(OT[(k + j) % 4], g.r.uniform(.9, 1.1)))
        for j in range(9): b = j * 2.4; r = .032 * (1 - j / 11); D(g, (P[2][0] + cos(b) * r, H + j * .013, P[2][2] + sin(b) * r), (.03 - j * .0014,) * 3, kat_renk(fl, 1.08 - (j % 3) * .1), n=6, m=4)
for k, c in enumerate(('#a678d8', '#f2efe2', '#86a9ea')): model('gv_sifa_%d' % k)(lambda g, c=c: sifa_(g, h(c)))
@model('gv_sifa_kok')
def _(g):
    [S_(g, (cos(a) * .025, 0, sin(a) * .025), (cos(a) * .032, .07, sin(a) * .032), .009, h('#4b7d3c'), 6, at=BEZ) for a in [tau * k / 6 for k in range(6)]]
    for k in range(5): a = tau * k / 5 + .4; Y(g, [(cos(a) * .03, .02, sin(a) * .03), (cos(a) * .1, .045, sin(a) * .1), (cos(a) * .16, .015, sin(a) * .16)], [.015, .07, .006], OT[k % 4])
# ---------- tarla ve bahce parcalari
@model('gv_sirt')   # 1 m toprak sirt (x boyunca)
def _(g):
    D(g, (0, 0, 0), (1.2, .4, .8), h('#5f4530'), n=12, m=4, alt=0, at=BEZ); [D(g, (g.r.uniform(-.5, .5), g.r.uniform(.05, .13), g.r.uniform(-.24, .24)), (g.r.uniform(.07, .15), .08, g.r.uniform(.07, .13)), kat_renk(h('#6b4f37'), g.r.uniform(.85, 1.15)), (0, g.r.uniform(0, 90), 0), 6, 4, BEZ) for _ in range(9)]
@model('gv_fide')   # turp fidesi
def _(g):
    T_(g, (0, .16, 0), [(.0, -.05), (.05, 0), (.058, .035), (.035, .075), (.0, .085)], BEYAZ, 9, BEZ)
    for k in range(7): a = k * 2.4; L = .15 + .02 * (k % 3); Y(g, [(0, .23, 0), (cos(a) * L * .5, .36, sin(a) * L * .5), (cos(a) * L, .37, sin(a) * L), (cos(a) * L * 1.35, .3, sin(a) * L * 1.35)], [.02, .055, .085, .01], OT[k % 4])
@model('gv_lahana')
def _(g):
    D(g, (0, .15, 0), (.24, .24, .24), h('#b9d38a'), n=10, m=6, at=BEZ)
    for k in range(13): a = k * 2.4; r = .1 + k * .008; y = .24 - k * .013; Y(g, [(cos(a) * .05, .05, sin(a) * .05), (cos(a) * r, y * .7, sin(a) * r), (cos(a) * r * 1.35, y, sin(a) * r * 1.35), (cos(a) * r * 1.75, y * .85, sin(a) * r * 1.75)], [.07, .17, .18, .06], kat_renk(h('#7fae58'), 1.18 - k * .035))
def cicek_(g, c):
    for k in range(3):
        x, z = cos(k * 2.1) * .06, sin(k * 2.1) * .06; H = .34 + .06 * k; g.boru([G((x * .4, 0, z * .4)), G((x, H, z))], .008, OT[0], 6, BEZ); D(g, (x, H + .01, z), (.04, .03, .04), h('#e2ac2c'), n=7, m=4)
        for i in range(8): a = tau * i / 8; Y(g, [(x, H, z), (x + cos(a) * .05, H + .02, z + sin(a) * .05), (x + cos(a) * .085, H + .005, z + sin(a) * .085)], [.015, .045, .01], kat_renk(c, 1.05 - .1 * (i % 2)))
        for s in (0, 2.6): Y(g, [(x * .6, H * .3, z * .6), (x + cos(s + k) * .09, H * .5, z + sin(s + k) * .09), (x + cos(s + k) * .14, H * .38, z + sin(s + k) * .14)], [.015, .05, .006], OT[1])
for k, c in enumerate(('#e8788c', '#f1cf49', '#e9e6f2')): model('gv_cicek_%d' % k)(lambda g, c=c: cicek_(g, h(c)))
@model('gv_cit_goz')   # 1.5 m bahce citi: iki dikme + iki kusak (tahtalar ayri: boyanir)
def _(g):
    for s in (-1, 1): B(g, (s * .75, .5, 0), (.11, 1.4, .11), ton(g, ODUN, .75, .9)); T_(g, (s * .75, 1.2, 0), [(.09, 0), (.09, .025), (.0, .1)], KOYU, 4, AHSAP, (0, 45, 0))
    for y in (.35, .9): B(g, (0, y, -.045), (1.5, .07, .04), ton(g, ODUN)); [S_(g, (x, y, -.02), (x, y, .045), .008, CAM, 6, at=METAL) for x in (-.5, 0, .5)]
@model('gv_cit_tahta')   # tek tahta, beyaz: rengi oyun verir
def _(g): B(g, (0, .57, 0), (.45, 1.02, .035), (1, 1, 1)); [B(g, (0, 1.08 + k * .028, 0), (.45 - k * .1 - .05, .03, .035), (1, 1, 1)) for k in range(4)]
@model('gv_ip_cit')   # 1.61 m: tarla siniri kazik + sarkan ip
def _(g): dilim(g, 0, 0, -.2, .6, .035, ODUN[0], 7, .03); T_(g, (0, .6, 0), [(.03, 0), (.0, .05)], YENI[0], 7, AHSAP); g.boru([G((k * .2013, .5 - .32 * (k / 8) * (1 - k / 8), 0)) for k in range(9)], .008, IP, 5, BEZ); S_(g, (0, .47, 0), (0, .53, 0), .042, IP, 7, at=BEZ)
@model('gv_korkuluk_adam')
def _(g):
    if g.kati: KATI(g, (0, 1., 0), (.4, 2., .3)); return
    dilim(g, 0, 0, -.3, 2., .035, ODUN[1], 7); S_(g, (-.8, 1.5, 0), (.8, 1.5, 0), .03, ODUN[2], 7); KU = h('#8b4a3c')
    T_(g, (0, .88, 0), [(.3, 0), (.29, .02), (.22, .35), (.24, .6), (.12, .72), (.05, .76)], KU, 10, BEZ); [B(g, (.02 * s, 1.36 - .1 * k, .21 + .01 * k), (.05, .13, .02), KAG, BEZ, (0, 0, s * 28)) for k in range(4) for s in (-1, 1)]; S_(g, (0, 1.05, 0), (0, 1.1, 0), .255, h('#3a4a66'), 10, at=BEZ)
    for s in (-1, 1):
        T_(g, (s * .2, 1.5, 0), [(.12, 0), (.1, .25), (.13, .5), (.12, .505)], kat_renk(KU, .92), 9, BEZ, (0, 0, -90 * s)); [Y(g, [(s * .68, 1.5, 0), (s * .8, 1.5 + cos(a) * .06, sin(a) * .06), (s * .92, 1.46 + cos(a) * .1, sin(a) * .1)], [.03, .035, .006], SAZ[k % 4]) for k, a in enumerate([tau * i / 7 for i in range(7)])]
        B(g, (s * .12, 1.0, .29), (.14, .16, .012), h(('#a07a3c', '#3f5563')[s > 0]), BEZ, (-8, 0, s * 12))
    [Y(g, [(cos(a) * .2, .9, sin(a) * .2), (cos(a) * .28, .74, sin(a) * .28), (cos(a) * .3, .6, sin(a) * .3)], [.06, .05, .008], SAZ[i % 4]) for i, a in enumerate([tau * k / 11 for k in range(11)])]
    D(g, (0, 1.84, 0), (.36, .38, .36), h('#cdb98a'), n=11, m=7, at=BEZ); S_(g, (0, 1.64, 0), (0, 1.69, 0), .09, IP, 8, at=BEZ); [D(g, (s * .075, 1.87, .17), (.045, .06, .02), KOYU, n=7, m=4) for s in (-1, 1)]; [B(g, (-.06 + k * .03, 1.755 + abs(k - 2) * .008, .165), (.008, .035, .012), KOYU, DUZ) for k in range(5)]
    T_(g, (0, 1.94, 0), [(.45, 0), (.44, .015), (.22, .13), (.03, .25), (.0, .26)], SAZ[0], 14, BEZ); [Y(g, [(cos(a) * .4, 1.955, sin(a) * .4), (cos(a) * .52, 1.9, sin(a) * .52)], [.05, .006], SAZ[i % 4]) for i, a in enumerate([tau * k / 15 for k in range(15)])]
@model('gv_kova')
def _(g):
    for k in range(12): a = tau * k / 12; B(g, (cos(a) * .142, .14, sin(a) * .142), (.075, .28, .016), ton(g, ODUN), AHSAP, (0, 90 - math.degrees(a), 0))
    dilim(g, 0, 0, .01, .04, .135, KOYU, 12); [H_(g, 0, y, 0, .155, CAM, .01) for y in (.05, .24)]; g.boru([G((cos(a) * .155, .25 + sin(a) * .15, 0)) for a in [math.pi * k / 8 for k in range(9)]], .008, CAM, 5, METAL)
@model('gv_kova_sivi')   # beyaz: rengi oyun verir
def _(g): T_(g, (0, .245, 0), [(.134, .0), (.07, .012), (.0, .012)], (1, 1, 1), 12)
def orgu(g, x, y, z, r, b, r2=None, kat=6, c=HASIR):   # hasir sepet govdesi
    r2 = r2 or r; [g.boru([G((x + (r + (r2 - r) * (k + .5) / kat + .008 * (-1) ** (j + k)) * cos(tau * j / 16), y + b * (k + .5) / kat, z + (r + (r2 - r) * (k + .5) / kat + .008 * (-1) ** (j + k)) * sin(tau * j / 16))) for j in range(17)], b / kat * .58, kat_renk(c, .9 + .14 * (k % 2)), 5, BEZ) for k in range(kat)]; dilim(g, x, z, y, y + .02, r * .97, kat_renk(c, .7), 14); H_(g, x, y + b, z, r2 + .005, kat_renk(c, .75), b / kat * .42)
@model('gv_sepet')
def _(g): orgu(g, 0, .0, 0, .27, .32, .31); dilim(g, 0, 0, .2, .21, .28, h('#4d3d28'), 12); [g.boru([G((s * (.31 + .05 * sin(a)), .28 + .06 * sin(a), cos(a) * .08)) for a in [math.pi * k / 6 for k in range(7)]], .014, IP, 5, BEZ) for s in (-1, 1)]; [Y(g, [(cos(a) * .05, .21, sin(a) * .05), (cos(a) * .16, .26, sin(a) * .16), (cos(a) * .24, .22, sin(a) * .24)], [.02, .06, .008], OT[k % 4]) for k, a in enumerate([k * 1.7 for k in range(9)])]
@model('gv_ot_sepeti')
def _(g):
    orgu(g, 0, 0, 0, .13, .13, .155, 5); g.boru([G((cos(a) * .155, .13 + sin(a) * .16, 0)) for a in [math.pi * k / 10 for k in range(11)]], .009, IP, 5, BEZ)
    for k in range(12): a = k * 2.4; r = .04 + .008 * k; Y(g, [(cos(a) * .02, .11, sin(a) * .02), (cos(a) * r, .185, sin(a) * r), (cos(a) * r * 1.5, .165, sin(a) * r * 1.5)], [.015, .05, .006], OT[k % 4])
    [D(g, (cos(k * 1.7) * .06, .19, sin(k * 1.7) * .06), (.035,) * 3, h('#a678d8'), n=7, m=4) for k in range(5)]
# ---------- elde tasinanlar
def kitap_(g): B(g, (.006, 0, 0), (.226, .046, .306), h('#ece4cc'), BEZ); [B(g, (0, s * .027, 0), (.24, .008, .32), h('#2b3a63'), BEZ) for s in (-1, 1)]; B(g, (-.118, 0, 0), (.008, .06, .32), h('#22304f'), BEZ); [B(g, (-.108, 0, -.12 + k * .08), (.03, .063, .006), KAG, BEZ) for k in range(4)]; B(g, (.03, .033, 0), (.075, .004, .2), KAG, BEZ); [B(g, (.03, .036, -.06 + k * .04), (.035, .003, .02), KOYU, DUZ) for k in range(4)]; B(g, (.07, 0, .06), (.02, .066, .322), MUR, BEZ)
model('gv_kitap')(kitap_)
model('gv_tomar')(lambda g: tomar(g, (0, 0, 0), .5, .072))
@model('gv_muhurlu')   # kucuk muhurlu mektup rulosu
def _(g): tomar(g, (0, .03, 0), .27, .03, KAG, bant=MUR, uc=h('#4d3322')); D(g, (0, .036, .03), (.045, .045, .014), ALTIN, n=9, m=4)
@model('gv_harita')
def _(g): tomar(g, (0, .05, 0), .42, .043, h('#dcc894'), bant=h('#4d64a3'), uc=KOYU)
@model('gv_harita_acik')
def _(g): tomar(g, (0, .05, 0), .42, .043, h('#dcc894'), bant=h('#4d64a3'), uc=KOYU); kagit(g, (0, .012, .14), .44, .22, h('#e0cf9f'), yazi=0, muh=False); [B(g, (-.14 + k * .07, .018, .14 + .03 * sin(k * 1.6)), (.075, .003, .012), h('#4d64a3'), DUZ, (0, 30 * cos(k * 1.6), 0)) for k in range(5)]; [B(g, (.14, .018, .1), (.05, .004, .012), MUR, DUZ, (0, s * 45, 0)) for s in (-1, 1)]; [T_(g, (x, .015, z), [(.02, 0), (.0, .012)], h('#5f7a45'), 5) for x, z in ((-.1, .08), (-.06, .09), (.05, .2), (.09, .19))]
@model('gv_mektup_deste')
def _(g): [kagit(g, (0, .008 + i * .013, 0), .26, .17, kat_renk(KAG, 1 - .05 * i), i * 9 - 6, 0, False, .01) for i in range(3)]; B(g, (0, .022, 0), (.028, .05, .2), MUR, BEZ); B(g, (0, .022, 0), (.29, .05, .028), MUR, BEZ); [D(g, (s * .025, .055, 0), (.055, .02, .035), MUR, (0, s * 20, 0), 7, 4, BEZ) for s in (-1, 1)]
@model('gv_kese')
def _(g): T_(g, (0, 0, 0), [(.0, 0), (.06, .003), (.088, .035), (.085, .075), (.055, .11), (.028, .125), (.034, .14), (.05, .163), (.044, .165), (.0, .14)], h('#8a6a38'), 12, BEZ); H_(g, 0, .125, 0, .032, MUR, .008); [g.boru([G((.03, .125, .01)), G((.055, .11, .02 + k * .025)), G((.06, .07, .035 + k * .03))], .005, MUR, 5, BEZ) for k in (0, 1)]; [D(g, (.06, .066, .036 + k * .03), (.02,) * 3, ALTIN, n=7, m=4) for k in (0, 1)]
DAN = (h('#f3a9ba'), h('#f6f1e4'), h('#97c274'))
@model('gv_dango')
def _(g): S_(g, (0, -.05, 0), (0, .27, 0), .006, YENI[0], 6); [D(g, (0, .09 + k * .066, 0), (.076, .07, .076), DAN[2 - k], n=12, m=7) for k in range(3)]
@model('gv_dango_sis')
def _(g): S_(g, (0, -.06, 0), (0, .13, 0), .0042, YENI[0], 6)
for k in range(3): model('gv_dango_top%d' % k)(lambda g, k=k: D(g, (0, .115 - k * .04, 0), (.044, .042, .044), DAN[k], n=12, m=7))
@model('gv_sisbalik')
def _(g): S_(g, (0, -.1, 0), (0, .165, 0), .0042, YENI[0], 6); [Y(g, [(0, .012, 0), (s * .03, -.03, 0)], [.02, .012], h('#6b4a2a'), e=.004) for s in (-1, 1)]
for k in range(3):
    def f_(g, k=k):
        y = .13 - k * .048; w = (.044, .054, .042)[k]; D(g, (0, y, 0), (w, .066, .03), h(('#a9783f', '#b98848', '#9d6c36')[k]), n=10, m=6, at=BEZ); [B(g, (0, y + e, 0), (w * .93, .006, .029), h('#3b2413'), DUZ, (0, 0, 24)) for e in (-.012, .012)]
        if k == 0: [D(g, (s * .012, .146, .011), (.01, .01, .006), BEYAZ, n=6, m=4) for s in (-1, 1)]
        else: Y(g, [(w * .42, y + .01, 0), (w * .75, y - .012, 0)], [.02, .004], h('#7a5229'), e=.003)
    model('gv_sisbalik%d' % k)(f_)
@model('gv_elma')
def _(g): T_(g, (0, 0, 0), [(.0, .008), (.018, .003), (.034, .02), (.0395, .044), (.033, .067), (.018, .075), (.0, .066)], h('#c9281f'), 14); [D(g, (.026 * cos(a), .062, .026 * sin(a)), (.012, .006, .006), h('#e8b04a'), (0, 0, 0), 6, 3) for a in (0, 1.2, 4)]
@model('gv_elma_sap')
def _(g): g.boru([G((0, .066, 0)), G((.003, .084, 0)), G((.008, .098, 0))], .0025, KOYU, 5, AHSAP); Y(g, [(.004, .086, 0), (.018, .096, .004), (.034, .09, .008)], [.004, .016, .002], OT[1], e=.002)
@model('gv_elma_kocan')
def _(g): T_(g, (0, 0, 0), [(.0, .008), (.02, .006), (.012, .025), (.0105, .045), (.02, .068), (.0, .07)], h('#f0e2b4'), 9); [D(g, (.011, .036 + k * .008, 0), (.004, .008, .004), KOYU, n=5, m=3) for k in (0, 1)]
for k in range(2): model('gv_elma_isirik%d' % k)(lambda g, k=k: [D(g, (x, .052 - k * .026, -.027 + k * .004), (.024, .034, .032), h('#f6ecc0'), n=8, m=5) for x in (-.012, .012)])
@model('gv_bant')   # alin bandi (duz serili)
def _(g):
    Y(g, [(-.17, .014, 0), (-.06, .024, 0), (.06, .024, 0), (.17, .014, 0)], [.068, .07, .07, .068], LACI); Y(g, [(-.16, .014, .005), (-.24, .022, .05), (-.31, .008, .08)], [.066, .05, .04], kat_renk(LACI, .85)); Y(g, [(.16, .014, -.005), (.25, .02, -.045), (.33, .006, -.05)], [.066, .05, .045], kat_renk(LACI, .85))
    B(g, (0, .034, 0), (.17, .01, .06), DEMIR, METAL); B(g, (0, .0395, 0), (.158, .004, .049), kat_renk(DEMIR, 1.18), METAL); [D(g, (s * .072, .042, q * .019), (.01, .006, .01), CAM, n=6, m=3) for s in (-1, 1) for q in (-1, 1)]
# ---------- is aletleri (uc +z)
@model('gv_kunai_el')
def _(g):
    S_(g, (0, 0, -.065), (0, 0, .03), .0105, h('#d8cfb4'), 7, at=BEZ); [S_(g, (0, 0, -.06 + k * .02), (0, 0, -.054 + k * .02), .012, h('#8f8468'), 7) for k in range(5)]; g.boru([G((.02 * cos(a), .02 * sin(a), -.085)) for a in [tau * i / 10 for i in range(11)]], .0045, CAM, 5, METAL)
    A = [(0, .03), (.027, .07), (0, .2), (-.027, .07)]
    for s in (-1, 1): [g.yuz([G((A[i][0], 0, A[i][1])), G((A[(i + 1) % 4][0], 0, A[(i + 1) % 4][1])), G((0, s * .008, .075))], PARCA, g.at(METAL)[:3], kat_renk(CAM, 1.15 if (i + s) % 2 else .85), G((0, s, 0))) for i in range(4)]
@model('gv_firca')
def _(g): S_(g, (0, 0, -.02), (0, 0, .09), .011, YENI[1], 8); S_(g, (0, 0, .09), (0, 0, .17), .014, YENI[0], 8, .03); B(g, (0, 0, .19), (.09, .024, .045), DEMIR, METAL)
@model('gv_firca_uc')   # beyaz: rengi oyun verir
def _(g): [B(g, (-.036 + k * .012, 0, .237 + .006 * (k % 2)), (.0115, .02, .07), (1, 1, 1), BEZ) for k in range(7)]
@model('gv_capa')
def _(g): g.boru([G((0, 0, 0)), G((0, .01, .7)), G((0, 0, 1.4))], .016, ODUN[2], 8, AHSAP, PARCA, None, True); S_(g, (0, 0, .0), (0, 0, .07), .024, CAM, 8, at=METAL); B(g, (0, -.05, .022), (.12, .1, .014), CAM, METAL, (6, 0, 0)); B(g, (0, -.15, .012), (.17, .12, .01), kat_renk(DEMIR, .9), METAL, (6, 0, 0)); B(g, (0, -.212, .006), (.17, .012, .007), h('#c9ced2'), METAL)
# ---------- ipuclari
def iz_zemin(g, w=1.15, d=.95): toprak(g, w, d, .028, h('#6b5338'))
@model('gv_iz_ayak')
def _(g):
    D(g, (0, 0, 0), (.72, .05, 2.4), h('#5f472f'), n=14, m=3, alt=0, at=BEZ)
    for k in range(6):
        z = -.9 + k * .36; x = .12 if k % 2 else -.12; a = g.r.uniform(-8, 8); R = RR((0, a, 0)); T = lambda u, w: (lambda v: (x + v.x, .022 + .012 * (1 - abs(z)), z - v.y))(R @ V((u, -w, 0)))
        for q, b in (((0, .05), (.115, .02, .19)), ((0, -.1), (.095, .02, .12))): p = T(*q); D(g, p, b, h('#2f2218'), (0, a, 0), 10, 4, BEZ)
        [D(g, T(-.04 + j * .02, .15 - abs(j - 1.4) * .008), (.018, .016, .022), h('#2f2218'), n=6, m=3) for j in range(5)]; [D(g, T(s * .075, w), (.03, .035, .15), h('#765a3c'), (0, a, 0), 6, 4, BEZ) for s in (-1, 1) for w in (.05, -.08)]
def komur_(g):
    D(g, (0, 0, 0), (1.05, .07, 1.05), h('#4d4a47'), n=14, m=3, alt=0, at=BEZ); D(g, (.04, .02, -.02), (.5, .07, .46), h('#a19c95'), n=11, m=3, alt=0, at=BEZ)
@model('gv_iz_ates')
def _(g):
    komur_(g); [tas_(g, cos(a) * .56, .06, sin(a) * .56, (.27, .17, .22)) for a in [tau * k / 8 for k in range(8)]]
    for k in range(5): a = k * 1.3; S_(g, (cos(a) * .3, .04, sin(a) * .3), (-cos(a) * .12, .13, -sin(a) * .12), .042, h('#1d1a18'), 7, .03); D(g, (-cos(a) * .12, .13, -sin(a) * .12), (.06, .05, .06), h('#7b7671'), n=6, m=3)
    kemik_(g, (.75, .03, .3), 40); kemik_(g, (.62, .03, .52), -20, .7)
def kemik_(g, p, a, k=1.): c, s = cos(math.radians(a)), sin(math.radians(a)); q = lambda t: (p[0] + s * t * k, p[1], p[2] + c * t * k); S_(g, q(-.11), q(.11), .015 * k, KEMIK, 7, at=DUZ); [D(g, (q(e)[0] + c * w * k, p[1], q(e)[2] - s * w * k), (.045 * k,) * 3, KEMIK, n=7, m=5) for e in (-.12, .12) for w in (-.016, .016)]
@model('gv_iz_bandana')
def _(g):
    iz_zemin(g, .8, .7); g.boru([G((0, -.1, 0)), G((-.03, .3, .01)), G((-.05, .7, 0))], .03, h('#5c432a'), 7, AHSAP, PARCA, .016); g.boru([G((-.03, .42, 0)), G((.1, .58, 0)), G((.29, .7, .02))], .016, h('#5c432a'), 6, AHSAP, PARCA, .005); g.boru([G((-.02, .28, 0)), G((-.14, .4, .06))], .012, h('#5c432a'), 5, AHSAP, PARCA, .004)
    K = h('#a02a22'); Y(g, [(.06, .56, 0), (.17, .6, .02), (.29, .61, 0)], [.09, .13, .08], K); Y(g, [(.16, .6, .015), (.19, .47, .035), (.17, .34, .02), (.2, .24, .03)], [.13, .15, .09, .01], kat_renk(K, .92)); Y(g, [(.25, .61, 0), (.31, .48, -.02), (.29, .37, .01)], [.08, .09, .008], kat_renk(K, .85)); D(g, (.13, .59, .01), (.055, .07, .055), kat_renk(K, .8), n=8, m=5, at=BEZ); B(g, (.185, .45, .048), (.05, .05, .004), KAG, BEZ, (10, 0, 20))
@model('gv_iz_pirinc')
def _(g):
    iz_zemin(g); topak(g, (-.5, .13, 0), .24, HASIR, .55, 11); [D(g, (-.34 + .02 * k, .11, .06 + .03 * k), (.12, .1, .1), kat_renk(HASIR, .9), (0, 30, 20), 7, 4, BEZ) for k in range(2)]; Y(g, [(-.32, .1, .12), (-.22, .05, .2), (-.14, .02, .22)], [.12, .09, .02], HASIR); S_(g, (-.72, .13, -.04), (-.8, .14, -.06), .04, HASIR, 7, .07, BEZ); H_(g, -.7, .13, -.04, .05, IP, .01, 10)
    D(g, (-.18, .01, .05), (.34, .11, .26), BEYAZ, n=12, m=4, alt=0, at=BEZ)
    for k in range(70): t = k / 70; D(g, (-.2 + t * 1.25 + g.r.uniform(-.05, .05), .035, .05 + t * .5 + g.r.gauss(0, .05)), (.035, .017, .017), BEYAZ, (0, g.r.uniform(0, 180), 0), 5, 3)
def sise_(g, p, c, r=(0, 0, 0), k=1., man=True): T_(g, p, [(.0, 0), (.055 * k, .002), (.07 * k, .03 * k), (.072 * k, .1 * k), (.05 * k, .15 * k), (.024 * k, .17 * k), (.022 * k, .22 * k), (.032 * k, .225 * k), (.032 * k, .24 * k), (.0, .24 * k)], c, 12, DUZ, r); man and T_(g, p, [(.0, .235 * k), (.02 * k, .236 * k), (.025 * k, .27 * k), (.0, .272 * k)], YENI[1], 8, AHSAP, r)
@model('gv_iz_sise')
def _(g):
    iz_zemin(g); D(g, (.12, .025, .06), (.6, .03, .44), h('#5b2f74'), n=13, m=3); D(g, (.3, .028, .18), (.24, .03, .2), h('#743f92'), n=9, m=3); sise_(g, (.0, .085, .1), h('#7fae94'), (96, 25, 0), 1.15, False); T_(g, (.32, .035, -.26), [(.0, 0), (.028, .001), (.034, .045), (.0, .046)], YENI[1], 8, AHSAP, (75, 30, 0))
    for k in range(9): a = tau * k / 9; x, z = cos(a) * .42, sin(a) * .34; [Y(g, [(x, .02, z), (x + cos(a + e) * .05, .1, z + sin(a + e) * .05), (x + cos(a + e) * .13, .05, z + sin(a + e) * .13)], [.012, .016, .004], h('#8a7434')) for e in (-.7, 0, .7)]
@model('gv_iz_bez')
def _(g):
    iz_zemin(g); D(g, (.2, .024, .08), (.85, .03, .6), h('#1f1914'), n=14, m=3)
    for k in range(3): x, z = -.3 + k * .28, (-.12, .15, -.02)[k]; [Y(g, [(x - .13, .035, z - .04 + e * .06), (x, .075 + .02 * e, z + e * .05), (x + .14, .035, z + .05 + e * .04)], [.05, .11, .04], c) for e, c in ((-1, h('#2d251f')), (0, h('#b5a070')), (1, h('#3a2e25')))]; Y(g, [(x + .08, .06, z - .05), (x + .15, .05, z - .02)], [.05, .01], h('#c4601f'))
    T_(g, (.72, .135, -.24), [(.0, 0), (.08, .004), (.14, .08), (.14, .16), (.07, .25), (.05, .28), (.068, .31), (.05, .312)], h('#8c5a3a'), 12, BEZ, (0, 20, 84)); S_(g, (.41, .12, -.17), (.405, .12, -.17), .045, h('#17110c'), 9)
@model('gv_iz_canta')
def _(g):
    iz_zemin(g, 1.3, 1.15); CA = h('#8a7146'); topak(g, (0, .13, 0), .27, CA, .55, 11); B(g, (0, .24, .04), (.4, .05, .3), kat_renk(CA, .85), BEZ, (-8, 15, 4)); [B(g, (s * .1, .22, .19), (.035, .13, .02), KOYU, BEZ, (-20, 15, 0)) for s in (-1, 1)]; B(g, (.05, .272, .02), (.24, .012, .035), h('#1c1612'), DUZ, (0, 40, 0)); g.boru([G(p) for p in ((-.22, .12, .06), (-.38, .06, .12), (-.5, .03, .26), (-.62, .03, .3))], .018, KOYU, 6, BEZ)
    T_(g, (.5, .02, .25), [(.0, .02), (.05, .0), (.06, .02), (.1, .09), (.094, .092), (.05, .035), (.0, .03)], h('#7c3a2a'), 12); B(g, (.42, .035, -.25), (.2, .014, .025), YENI[0], AHSAP, (0, 55, 0)); [B(g, (.42 + (k - 4) * .021 * cos(.96) + .028 * sin(.96), .035, -.25 - (k - 4) * .021 * sin(.96) + .028 * cos(.96)), (.008, .01, .055), YENI[0], AHSAP, (0, 55, 0)) for k in range(9)]
    D(g, (-.1, .035, .45), (.24, .03, .1), HASIR, (0, -20, 0), 10, 4, BEZ); [Y(g, [(-.02, .05, .47 + s * .03), (-.07, .085, .45), (-.12, .05, .43 + s * .04)], [.015, .018, .015], h('#3c4a80')) for s in (-1, 1)]; kagit(g, (.2, .03, .5), .16, .22, a=25)
@model('gv_iz_kukla')
def _(g):
    P = h('#b89a69'); iz_zemin(g); S_(g, (-.4, .075, -.08), (-.02, .075, .05), .052, P, 9, .043); [S_(g, (-.4 + t * .38, .075, -.08 + t * .13), (-.385 + t * .38, .075, -.075 + t * .13), .056, KOYU, 9) for t in (.1, .85)]; D(g, (.03, .075, .07), (.1,) * 3, CAM, n=10, m=6, at=METAL); B(g, (.15, .07, .12), (.13, .05, .11), P, AHSAP, (0, -20, 0)); S_(g, (-.43, .075, -.09), (-.48, .08, -.11), .02, CAM, 6)
    for k in range(4): a = math.radians(20 - k * 9); x, z = .21, .13 + (k - 1.5) * .03; Q = [(x, .075, z), (x + .06 * cos(a), .09, z + .06 * sin(a)), (x + .115 * cos(a), .05, z + .115 * sin(a))]; g.boru([G(q) for q in Q], .0115, kat_renk(P, 1.08), 6, AHSAP, PARCA, .008); D(g, Q[1], (.026,) * 3, CAM, n=6, m=4)
    g.boru([G((-.18 + k * .1, .035 + .008 * (k % 2), -.3 + sin(k * 1.3) * .07)) for k in range(8)], .005, h('#9fdcff'), 5, DUZ); [B(g, (g.r.uniform(-.45, .45), .032, g.r.uniform(-.35, .35)), (.07, .009, .02), kat_renk(P, 1.15), AHSAP, (0, g.r.uniform(0, 180), g.r.uniform(-10, 10))) for _ in range(8)]
@model('gv_iz_kil')
def _(g):
    KI = h('#d9d2c4'); iz_zemin(g); D(g, (0, .09, 0), (.3, .19, .26), KI, n=12, m=6, at=BEZ); [D(g, (-.066 + k * .042, .172 - abs(k - 1.5) * .008, .03), (.03, .03, .075), h('#a39b8d'), (15, 0, 0), 7, 4) for k in range(4)]; [D(g, (x, .055, z), (b, b * .62, b * .85), kat_renk(KI, .96), (0, x * 90, 0), 9, 5, BEZ) for x, z, b in ((-.35, .15, .2), (-.24, -.22, .15), (.27, -.24, .19), (.18, .26, .12), (-.45, -.08, .1))]
    E = h('#c9a94c'); D(g, (.5, .045, .24), (.17, .05, .2), E, (0, 30, 0), 10, 4, BEZ); [S_(g, (.5 + (k - 1.5) * .036 + .03, .045, .31 + (1.5 - k) * .02), (.53 + (k - 1.5) * .05 + .05, .038, .44 + (1.5 - k) * .02), .017, E, 7, .014, BEZ) for k in range(4)]; S_(g, (.58, .045, .19), (.65, .04, .23), .018, E, 7, .015, BEZ); S_(g, (.46, .045, .16), (.43, .045, .1), .07, kat_renk(E, .8), 9, .078, BEZ)
@model('gv_iz_makbuz')
def _(g):
    iz_zemin(g); D(g, (.1, .024, 0), (.9, .024, .7), h('#6d8796'), n=15, m=3); [kagit(g, (-.2 + k * .14, .042 + k * .006, (-.06, .08, -.03, .07)[k]), .2, .28, kat_renk(KAG, .95 - k * .04), (-30, 12, 35, -14)[k], 3, True, .005) for k in range(4)]; tas_(g, -.25, .1, -.05, (.28, .18, .22)); tas_(g, .5, .05, -.3, (.16, .1, .14))
@model('gv_iz_sandalet')
def _(g):
    D(g, (0, 0, .35), (.6, .045, 2.6), h('#6b5338'), n=14, m=3, alt=0, at=BEZ); [g.boru([G((s * .1 + .03 * sin(k), .024, -.35 + k * .3)) for k in range(8)], .02, h('#3d2d1d'), 5, BEZ) for s in (-1, 1)]
    D(g, (.2, .045, -.5), (.1, .03, .19), HASIR, (0, 35, 0), 10, 4, BEZ); [Y(g, [(.2 + s * .035, .055, -.52), (.215, .09, -.56), (.23, .06, -.6)], [.016, .02, .012], h('#c8332c')) for s in (-1, 1)]; g.boru([G((-.16, .035, -.2)), G((-.47, .04, -.4))], .007, YENI[1], 6, AHSAP)
    for k in range(4): a = k * tau / 4 + .4; c = (h('#dd4a45'), h('#f0d248'))[k % 2]; Y(g, [(-.47, .05, -.4), (-.47 + cos(a) * .06, .085, -.4 + sin(a) * .06), (-.47 + cos(a + .5) * .12, .05, -.4 + sin(a + .5) * .12)], [.02, .07, .01], c)
    D(g, (-.47, .06, -.4), (.02,) * 3, ALTIN, n=6, m=4)
@model('gv_iz_gomlek')   # dev yilan gomlegi: cokuk, pullu, agzi yirtik
def _(g):
    GO = h('#e9dcae'); N = 40; f = lambda t: (sin(t * tau) * .6, -1.7 + t * 3.4); rr = lambda t: .3 * (.4 + .6 * sin(min(1, t * 1.12) * math.pi)) * (.88 + .12 * sin(t * 47)); n = 12
    def kes(i):
        t = i / N; x, z = f(t); dx, dz = cos(t * tau) * .6 * tau / N, 3.4 / N; L = math.hypot(dx, dz); r = rr(t); return [(x + dz / L * r * cos(a), max(.012, r * .62 * (sin(a) + .8) * (.9 + .1 * sin(3 * a + i))), z - dx / L * r * cos(a)) for a in [tau * j / n for j in range(n)]], (x, r * .4, z)
    H = [kes(i) for i in range(N + 1)]
    for i in range(N):
        for j in range(n):
            F = [G(H[i][0][j]), G(H[i][0][(j + 1) % n]), G(H[i + 1][0][(j + 1) % n]), G(H[i + 1][0][j])]; g.yuz(F, PARCA, g.at(BEZ, j / n, 0, (j + 1) / n, 1), kat_renk(GO, (1.06 if (i + j) % 2 else .86) * (.8 if j > 6 else 1)), sum([V(q) for q in F], V((0, 0, 0))) / 4 - V(G(H[i][1])))
    x, y, z = H[N][1]; [Y(g, [(x + s * .06, .06 + .06 * q, z - .05), (x + s * .17, .1 + .1 * q, z + .16), (x + s * .3, .03, z + .36)], [.16, .15, .01], kat_renk(GO, 1.05 - .1 * q)) for s in (-1, 1) for q in (0, 1)]
@model('gv_iz_senbon')
def _(g):
    iz_zemin(g); [B(g, (x, .055, z), (.27, .05, .42 + e), ton(g, ODUN), AHSAP, (0, 12, 3)) for x, z, e in ((-.29, .05, 0), (0, 0, .07), (.29, -.05, -.05))]; B(g, (0, .09, -.02), (.92, .035, .07), KOYU, AHSAP, (0, 12, 3)); B(g, (.55, .045, .32), (.4, .04, .12), ton(g, ODUN), AHSAP, (0, -30, 0)); [T_(g, (x, .05, z), [(.022, 0), (.0, .1)], YENI[0], 4, AHSAP, (90, a, 0)) for x, z, a in ((-.25, .27, 10), (.02, .24, -12), (.3, .17, 20))]
    for k in range(7): x = -.36 + k * .12; z = (.06, -.12, .1, -.04, .13, -.1, .04)[k]; dx, dz = g.r.uniform(-.12, .12), g.r.uniform(-.12, .12); S_(g, (x, .07, z), (x + dx, .37, z + dz), .0065, h('#c4cbd2'), 5, .004, METAL); D(g, (x + dx * .06, .09, z + dz * .06), (.05, .022, .05), h('#6d3a86'), n=7, m=3)
# ---------- ganimet, sandik, masa
@model('gv_cuval')
def _(g): topak(g, (0, .22, 0), .29, h('#b79d66'), .8, 13); T_(g, (0, .43, 0), [(.11, 0), (.075, .035), (.08, .05), (.14, .12), (.12, .125), (.0, .08)], h('#a98f5b'), 11, BEZ); H_(g, 0, .465, 0, .082, IP, .014); B(g, (.0, .24, .262), (.15, .15, .02), h('#8f7a50'), BEZ, (-6, 0, 8)); [B(g, (s * .075, .24, .272), (.008, .15, .01), IP, BEZ, (-6, 0, 8)) for s in (-1, 1)]
@model('gv_cuval_y')
def _(g): sandik_(g, .55, 0, .1, .44, .3, .32, 8); [B(g, (.55 + s * .2, .15, .1), (.03, .31, .335), CAM, METAL, (0, 8, 0)) for s in (-1, 1)]; [D(g, (x, .012, z), (.035, .01, .035), ALTIN, n=8, m=3) for x, z in ((.3, .3), (.38, .34), (.24, .38), (.72, .36))]
@model('gv_defter_masa')
def _(g):
    if g.kati: KATI(g, (0, .27, 0), (.9, .55, .62)); return
    sandik_(g, 0, 0, 0, .86, .5, .58); B(g, (0, .535, 0), (.96, .035, .68), ton(g, ODUN), AHSAP); [B(g, (s * .45, .27, q * .3), (.06, .52, .06), KOYU, AHSAP) for s in (-1, 1) for q in (-1, 1)]
    dilim(g, .3, -.15, .553, .575, .085, KOYU, 8); isik(g, [G((.3, .575, -.15)), G((.3, .7, -.15))], .058, 8, .062); [S_(g, (.3 + cos(a) * .07, .575, -.15 + sin(a) * .07), (.3 + cos(a) * .07, .71, -.15 + sin(a) * .07), .006, KOYU, 5) for a in [tau * k / 6 for k in range(6)]]; T_(g, (.3, .705, -.15), [(.09, 0), (.08, .015), (.025, .05), (.0, .055)], KOYU, 8); g.boru([G((.3 + cos(a) * .05, .75 + sin(a) * .07, -.15)) for a in [math.pi * k / 6 for k in range(7)]], .005, CAM, 5, METAL)
    kagit(g, (-.2, .557, -.13), .42, .3, h('#dcc894'), 14, 0, False); [B(g, (-.32 + k * .06, .563, -.13 + .04 * sin(k * 1.7)), (.065, .003, .009), h('#7d4a2e'), DUZ, (0, 25 * cos(k * 1.7), 0)) for k in range(5)]; T_(g, (.06, .553, .2), [(.0, 0), (.03, .001), (.035, .02), (.025, .05), (.02, .05), (.0, .035)], h('#22222a'), 9); S_(g, (.12, .56, .24), (.27, .56, .18), .006, YENI[0], 6); S_(g, (.12, .56, .24), (.09, .56, .25), .008, KOYU, 6, .002)
@model('gv_ikmal')   # ikmal yigini (sabotaj)
def _(g):
    sandik_(g, 0, 0, 0, .9, .9, .9); sandik_(g, .95, 0, -.1, .8, .8, .8, 12); sandik_(g, .4, .93, -.05, .7, .66, .7, -9); fici_(g, -.86, 0, .05, .36, 1.); cuv(g, 1.05, .82, -.1, r=.24); [B(g, (x, .45, .46), (.05, .9, .02), CAM, METAL) for x in (-.38, .38)]
    bezcik(g, (-.1, 1.64, -.45), (.9, 1.66, -.45), (-.12, 1.58, .34), (.92, 1.6, .3), h('#59664a'), 6, 4, -.03); bezcik(g, (-.12, 1.58, .34), (.92, 1.6, .3), (-.1, 1.32, .37), (.88, 1.38, .33), h('#4f5c42'), 6, 3, 0); g.boru([G(p) for p in ((-.02, 1.61, .35), (.4, 1.64, .1), (.86, 1.62, -.4))], .012, IP, 5, BEZ)
@model('gv_muhur_kagit')   # patlayici muhur (dik, on +z), orta merkez
def _(g): B(g, (0, 0, 0), (.16, .34, .006), KAG, BEZ); [B(g, (s * .072, 0, .0045), (.005, .32, .004), MUR, DUZ) for s in (-1, 1)]; [B(g, (0, s * .157, .0045), (.148, .005, .004), MUR, DUZ) for s in (-1, 1)]; [B(g, (.034 * cos(a), .034 * sin(a), .005), (.022, .009, .004), MUR, DUZ, (0, 0, math.degrees(a) + 90)) for a in [tau * k / 12 for k in range(12)]]; [B(g, (0, 0, .005), (.045, .008, .004), KOYU, DUZ, (0, 0, k * 60)) for k in range(3)]; [B(g, (x, y, .005), (w, .009, .004), KOYU, DUZ, (0, 0, a)) for x, y, w, a in ((0, .12, .08, 0), (0, .09, .05, 0), (0, .105, .045, 90), (0, -.085, .08, 0), (-.02, -.11, .05, 60), (.02, -.11, .05, -60), (0, -.135, .06, 0))]
# ---------- toplanan esyalar
@model('gv_mantar')
def _(g):
    for i, (x, z, H, r) in enumerate(((.065, .02, .09, .08), (-.05, .055, .14, .07), (-.015, -.065, .19, .06), (.09, -.07, .06, .045))): T_(g, (x, 0, z), [(.0, 0), (.024, .002), (.017, H * .5), (.015, H)], h('#efe7d2'), 8, BEZ); T_(g, (x, H - .008, z), [(.014, 0), (r, -.004), (r * .96, .018), (r * .7, .045), (r * .3, .06), (.0, .063)], kat_renk(h('#a9622f'), .95 + i * .07), 12, BEZ); [D(g, (x + cos(a) * r * .6, H + .042, z + sin(a) * r * .6), (.015, .008, .015), h('#efdfbf'), n=6, m=3) for a in (i, i + 2.1, i + 4.2)]
@model('gv_mantar_y')
def _(g): S_(g, (.02, .1, -.22), (.5, .12, .28), .125, h('#5c4630'), 11, .11); [H_(g, .5, .12, .28, .001, YENI[0], .001, 3)]; [D(g, (.12 + k * .11, .2, -.1 + k * .11), (.16, .06, .13), OT[k % 4], n=8, m=4, alt=0, at=BEZ) for k in range(3)]; toprak(g, .5, .45)
@model('gv_pete')
def _(g):
    B(g, (0, .07, 0), (.26, .07, .2), h('#d8941f'), BEZ)
    for i in range(5):
        for k in range(4): x, z = -.1 + i * .05, -.07 + k * .045 + .022 * (i % 2); T_(g, (x, .1, z), [(.027, 0), (.027, .014), (.021, .014), (.018, .004), (.0, .004)], h('#eab23a') if (i + k) % 3 else h('#f6cf62'), 6)
    [D(g, (x, .03, z), b, h('#eda62a'), n=9, m=4) for x, z, b in ((.1, .09, (.15, .05, .11)), (-.06, .11, (.08, .06, .05)), (.13, -.02, (.05, .09, .05)))]
@model('gv_pete_y')
def _(g): T_(g, (-.2, .22, -.1), [(.25, 0), (.24, .1), (.2, .22), (.12, .34), (.03, .39), (.0, .39)], h('#c4a45c'), 14, BEZ, (0, 0, 80)); [T_(g, (-.2, .22, -.1), [(q, y), (q + .014, y + .018), (q, y + .036)], h('#a5854a'), 14, BEZ, (0, 0, 80)) for q, y in ((.246, .02), (.238, .09), (.218, .16), (.18, .23), (.125, .31))]; S_(g, (-.21, .22, -.1), (-.205, .22, -.1), .2, h('#2a1c10'), 12); toprak(g, .9, .6)
@model('gv_nehirtas')
def _(g): D(g, (0, .035, 0), (.3, .08, .22), h('#8d979d'), (0, 20, 0), 14, 6, BEZ); [D(g, (x, .071, z), (.05, .012, .03), h('#aab4b9'), (0, a, 0), 8, 3) for x, z, a in ((.03, .02, 20), (-.05, -.02, 60))]
@model('gv_nehirtas_y')
def _(g): [tas_(g, .24 + i * .12, .025, -.12 + i * .13, (.2 + .05 * i, .08, .16)) for i in range(3)]; tas_(g, -.25, .02, .12, (.12, .06, .1)); D(g, (.1, 0, 0), (.95, .04, .7), h('#8b7a5c'), n=12, m=3, alt=0, at=BEZ)
def yuva_(g):
    for k in range(34): a = k * 2.4; r = .14 + .02 * (k % 3); y = .035 + .016 * (k % 6); g.boru([G((cos(a + e) * r, y + .014 * sin(k + e * 5), sin(a + e) * r)) for e in (-.55, -.2, .2, .55)], .0075, kat_renk(h('#806441'), g.r.uniform(.75, 1.3)), 5, BEZ)
    D(g, (0, .02, 0), (.27, .06, .27), h('#5f4a30'), n=11, m=4, at=BEZ); [Y(g, [(cos(a) * .15, .1, sin(a) * .15), (cos(a + .3) * .2, .15, sin(a + .3) * .2)], [.012, .004], SAZ[k % 4]) for k, a in enumerate((.3, 1.5, 2.9, 4.4, 5.5))]
@model('gv_yuva')
def _(g): yuva_(g); Y(g, [(0, .085, -.02), (.06, .11, 0), (.12, .1, .03)], [.008, .035, .005], h('#e9e6dd'))
model('gv_yumurta_y')(yuva_)
@model('gv_yumurta')
def _(g):
    for i in range(3): a = i * 2.1; p = (cos(a) * .05, -.01, sin(a) * .05); T_(g, p, [(.0, 0), (.022, .008), (.036, .035), (.033, .062), (.018, .085), (.0, .092)], h('#c5e0e2'), 11, DUZ, (12 * cos(i), 0, i * 12 - 10)); [D(g, (p[0] + cos(b) * .033, .03 + .012 * (j % 2), p[2] + sin(b) * .033), (.008, .008, .008), h('#7b8f94'), n=5, m=3) for j, b in enumerate((.2, 1.6, 3., 4.4))]
@model('gv_kokeshi')
def _(g):
    T_(g, (0, 0, 0), [(.0, 0), (.044, .001), (.047, .02), (.043, .1), (.036, .16), (.0, .165)], h('#c8463a'), 13); [T_(g, (0, 0, 0), [(q, y), (q + .002, y + .004), (q + .002, y + .012), (q, y + .016)], c, 13) for q, y, c in ((.0445, .075, ALTIN), (.0465, .03, BEYAZ), (.0395, .125, BEYAZ))]; D(g, (0, .215, 0), (.125, .12, .125), h('#f0d3a6'), n=13, m=8); D(g, (0, .222, -.006), (.134, .13, .13), h('#1f1a1c'), (-22, 0, 0), 13, 5, DUZ, .15); D(g, (0, .285, -.01), (.045, .045, .045), h('#1f1a1c'), n=9, m=5)
    [B(g, (s * .022, .215, .061), (.016, .004, .004), KOYU, DUZ, (0, 0, s * 8)) for s in (-1, 1)]; D(g, (0, .192, .058), (.012, .008, .008), MUR, n=6, m=4); [D(g, (cos(a) * .012, .1 + sin(a) * .012, .043), (.013, .013, .006), h('#f3b6bf'), n=6, m=3) for a in [tau * k / 5 for k in range(5)]]
@model('gv_kokeshi_y')
def _(g): T_(g, (.22, .055, .1), [(.0, -.055), (.012, -.04), (.07, .01), (.068, .028), (.012, .036), (.009, .08), (.0, .082)], h('#4a74b8'), 13, DUZ, (0, 0, 25)); T_(g, (.22, .055, .1), [(.071, .008), (.074, .014), (.07, .022)], h('#f0d248'), 13, DUZ, (0, 0, 25)); g.boru([G((.12 + .05 * cos(k * .9) + k * .008, .012, .22 + .05 * sin(k * .9))) for k in range(14)], .004, IP, 5, BEZ)
@model('gv_bant_y')
def _(g): toprak(g, .9, .7); kunai_(g, (0, .17, 0), -1); [S_(g, (-.3 + i * .25, .03, .35 - i * .2), (-.2 + i * .25, .035, .5 - i * .25), .005, h('#c4cbd2'), 5, .002, METAL) for i in range(3)]; Y(g, [(.38, .035, -.28), (.46, .05, -.24), (.53, .03, -.2)], [.06, .08, .02], LACI); [g.boru([G((x, .035, z)), G((x + .16, .033, z + .1))], .009, h('#3d2d1d'), 4, BEZ) for x, z in ((-.35, -.1), (-.3, -.16), (.2, .22))]
model('gv_kunai_yer')(lambda g: kunai_(g, (0, .12, 0), -1, 1.15))
@model('gv_kunai_yer_y')
def _(g): toprak(g, .24, .22, .025)
def krist(g, x, z, H, r, c, a=(0, 0, 0)): T_(g, (x, 0, z), [(.0, -.03), (r * .8, -.02), (r, H * .3), (r * .85, H * .72), (.0, H)], c, 6, DUZ, a)
@model('gv_kristal')
def _(g): [krist(g, cos(a) * .045, sin(a) * .045, H, r, h(c), (sin(a) * 15, 0, -cos(a) * 15)) for a, H, r, c in ((0, .2, .03, '#8fd0ff'), (1.4, .29, .034, '#b7e6ff'), (2.9, .24, .03, '#7cc0f5'), (4.3, .33, .036, '#d5f2ff'), (5.4, .16, .022, '#f7ea9a'))]
@model('gv_kristal_y')
def _(g): tas_(g, 0, .02, 0, (.6, .3, .5), h('#57555c')); tas_(g, .27, .02, .2, (.3, .2, .28), h('#4c4a52')); tas_(g, -.3, .0, -.14, (.26, .18, .24), h('#5f5d64')); g.boru([G(p) for p in ((-.2, .1, .18), (-.1, .155, .12), (-.05, .15, .15), (.08, .16, .06), (.2, .1, .1))], .006, h('#1c1b20'), 4, DUZ); [krist(g, x, z, .1, .014, h('#8fd0ff'), (a, 0, a)) for x, z, a in ((.22, .12, 18), (-.2, .1, -14))]
def siseli(g, c): sise_(g, (0, 0, 0), c, k=1.05); H_(g, 0, .185, 0, .03, IP, .006, 10); B(g, (0, .075, .075), (.06, .06, .006), KAG, BEZ, (-4, 0, 0)); [B(g, (0, .085 - k * .018, .08), (.035, .006, .004), KOYU, DUZ, (-4, 0, 0)) for k in (0, 1)]
model('gv_sise_mavi')(lambda g: siseli(g, h('#6cc6e8'))); model('gv_sise_kirmizi')(lambda g: siseli(g, h('#a3222a')))
@model('gv_sise_mavi_y')
def _(g): [g.boru([G(p) for p in P], r, h('#6a5138'), 8, AHSAP, PARCA, r * .45) for P, r in ((((-.75, -.03, -.3), (-.45, .13, -.18), (-.15, .1, -.08), (.1, -.03, .02)), .085), (((-.35, -.04, -.45), (.05, .09, -.33), (.45, -.03, -.25)), .06), (((-.5, .1, -.2), (-.38, .06, .08), (-.3, -.03, .22)), .045))]; [D(g, (x, y, z), (.16, .05, .1), OT[k % 4], n=8, m=3, alt=0, at=BEZ) for k, (x, y, z) in enumerate(((-.45, .19, -.18), (.05, .13, -.33)))]
@model('gv_muhur_y')
def _(g): S_(g, (-.08, -.1, -.03), (.09, .64, -.03), .018, ODUN[1], 7); T_(g, (.09, .64, -.03), [(.012, 0), (.0, .07)], YENI[1], 5, AHSAP, (0, 0, -20)); B(g, (.25, .03, .2), (.4, .03, .3), h('#56514b'), METAL, (0, 30, 4)); [B(g, (.25 + s * .1, .05, .2), (.04, .012, .29), CAM, METAL, (0, 30, 4)) for s in (-1, 1)]; toprak(g, .6, .5)
@model('gv_mektup')
def _(g): B(g, (0, .01, 0), (.26, .01, .17), KAG, BEZ, (0, 12, 0)); [B(g, (s * .052 * cos(.21) + .0, .0165, -s * .052 * sin(.21) - .028), (.135, .003, .006), h('#b7a67c'), DUZ, (0, 12 + s * 28, 0)) for s in (-1, 1)]; D(g, (0, .018, .005), (.042, .014, .042), MUR, n=10, m=3)
@model('gv_mektup_y')
def _(g): kagit(g, (.24, .008, .12), .19, .27, a=-25); kagit(g, (-.22, .008, -.14), .19, .27, kat_renk(KAG, .94), 40)
@model('gv_kil')
def _(g): D(g, (0, .07, 0), (.24, .16, .2), h('#ded8cb'), n=12, m=6, at=BEZ); D(g, (.075, .13, .03), (.13, .1, .12), h('#d2cbbd'), n=10, m=5, at=BEZ); [D(g, (-.07 + k * .035, .143 - abs(k - 1) * .006, .02), (.022, .016, .05), h('#a9a194'), n=6, m=3) for k in range(3)]
@model('gv_kil_y')
def _(g): D(g, (-.2, .015, .1), (.15, .06, .12), h('#cfc8ba'), n=9, m=4, at=BEZ); D(g, (.22, .01, -.12), (.09, .05, .08), h('#cfc8ba'), n=8, m=4, at=BEZ); toprak(g, .55, .45, .02)
@model('gv_kukla_kol')
def _(g):
    P = h('#b78f5c'); S_(g, (-.26, .04, 0), (-.0, .04, 0), .036, P, 9, .03); S_(g, (.05, .04, .008), (.25, .04, .072), .03, P, 9, .024); D(g, (.025, .04, 0), (.082,) * 3, h('#4d4742'), n=10, m=6, at=METAL); [S_(g, (x, .04, 0), (x + .012, .04, 0), .039, KOYU, 9) for x in (-.24, -.04)]; D(g, (-.27, .04, 0), (.05, .085, .085), CAM, n=9, m=5, at=METAL); B(g, (.285, .04, .085), (.085, .032, .08), kat_renk(P, .92), AHSAP, (0, -18, 0))
    for i in range(4): a = -.32 + .06 * i; z = .055 + i * .022; g.boru([G((.32, .04, z)), G((.36, .052, z + .012)), G((.395, .03, z + .022))], .009, P, 6, AHSAP, PARCA, .006)
@model('gv_turna')   # kagit turna
def _(g):
    KA = h('#f3efe6')
    def u(a, b, c, k=1.): n = (V(G(b)) - V(G(a))).cross(V(G(c)) - V(G(a))); [g.yuz([V(G(q)) + n.normalized() * s * .0012 for q in (a, b, c)], PARCA, g.at(BEZ)[:3], kat_renk(KA, k * (1 if s > 0 else .9)), n * s) for s in (-1, 1)]
    for s in (-1, 1): u((0, .125, .08), (0, .125, -.08), (s * .045, .04, 0), .93); u((s * .012, .115, .055), (s * .012, .115, -.055), (s * .25, .2, -.03), 1.); u((s * .012, .115, .055), (s * .25, .2, -.03), (s * .12, .12, .05), .88); u((0, .05, .03), (s * .012, .1, .075), (0, .265, .16), .97); u((0, .05, -.03), (s * .012, .1, -.075), (0, .25, -.2), .92); u((s * .008, .262, .16), (0, .24, .15), (0, .235, .215), 1.)
    [u((s * .045, .04, 0), (0, .02, .06), (0, .02, -.06), .8) for s in (-1, 1)]; [u((s * .045, .04, 0), (0, .02, s2 * .06), (0, .125, s2 * .08), .86) for s in (-1, 1) for s2 in (-1, 1)]
@model('gv_kurbaga')
def _(g):
    K = h('#67a649'); D(g, (0, .07, 0), (.18, .12, .23), K, (-14, 0, 0), 12, 7, BEZ); D(g, (0, .055, .015), (.165, .085, .2), h('#e4e3b0'), (-8, 0, 0), 11, 5); D(g, (0, .095, .085), (.15, .075, .12), K, (-4, 0, 0), 11, 6, BEZ); [B(g, (s * .036, .083, .136 - .006), (.07, .004, .012), h('#33502a'), DUZ, (0, s * 28, 0)) for s in (-1, 1)]; [D(g, p, (.025, .012, .025), h('#4a7f35'), n=7, m=3) for p in ((.03, .132, -.01), (-.04, .125, -.03), (.0, .12, -.055), (.05, .11, -.045))]
    for s in (-1, 1): D(g, (s * .05, .137, .095), (.05,) * 3, K, n=9, m=6); D(g, (s * .058, .141, .108), (.034,) * 3, ALTIN, n=8, m=5); D(g, (s * .063, .142, .122), (.022, .012, .01), h('#151515'), n=7, m=4); D(g, (s * .1, .04, -.05), (.07, .065, .15), kat_renk(K, .88), (0, s * 25, 0), 9, 5, BEZ); g.boru([G((s * .12, .03, -.09)), G((s * .15, .02, -.0)), G((s * .145, .01, .04))], .017, kat_renk(K, .88), 6, BEZ, PARCA, .012); g.boru([G((s * .075, .06, .07)), G((s * .1, .035, .1)), G((s * .09, .01, .12))], .016, kat_renk(K, .92), 6, BEZ, PARCA, .01); [Y(g, [(s * x, .012, z), (s * x + s * .02 * e, .01, z + .035)], [.016, .008], kat_renk(K, .85)) for x, z in ((.145, .04), (.09, .12)) for e in (-1, 0, 1)]
@model('gv_kurbaga_y')
def _(g):
    c = h('#3c7f41'); n = 18
    for i in range(1, n): a0, a1 = [math.pi / 2 + .12 + (tau - .24) * q / n for q in (i - 1, i)]; F = [G((0, .012, 0)), G((cos(a0) * .25, .012 + .006 * sin(a0 * 5), -sin(a0) * .23)), G((cos(a1) * .25, .012 + .006 * sin(a1 * 5), -sin(a1) * .23))]; g.yuz(F, PARCA, g.at(BEZ)[:3], kat_renk(c, .92 + .16 * (i % 2)), (0, 0, 1))
    D(g, (.2, .035, -.2), (.05, .05, .05), h('#f0a7c0'), n=8, m=5); [Y(g, [(.2, .025, -.2), (.2 + cos(a) * .04, .05, -.2 + sin(a) * .04), (.2 + cos(a) * .06, .07, -.2 + sin(a) * .06)], [.015, .03, .005], h('#f6c9d8')) for a in [tau * k / 8 for k in range(8)]]
@model('gv_pul')   # yilan derisi parcasi, kivrik
def _(g):
    P = [(cos(a) * r, .035 + .012 * sin(a * 3), sin(a) * r) for a, r in [(k * .42, .06 + k * .009) for k in range(16)]]; g.boru([G(p) for p in P], .034, h('#d9cf9f'), 9, BEZ, PARCA, .012, True); [S_(g, P[k], [P[k][i] + (P[k + 1][i] - P[k][i]) * .3 for i in range(3)], .036 - k * .0014, h('#a39a6a') if k % 2 else h('#8b9162'), 9, at=BEZ) for k in range(14)]
@model('gv_cevher')
def _(g): tas_(g, 0, .12, 0, (.36, .27, .32), h('#625d5a')); tas_(g, .1, .07, .08, (.22, .18, .2), h('#575250')); [krist(g, x, z, H, .03, h(c), (a, 0, b)) or 0 for x, z, H, c, a, b in ()]; [D(g, (cos(a) * .15, .14 + sin(k * 2.) * .06, sin(a) * .13), (.09, .05, .07), h(('#c8763d', '#e09a52')[k % 2]), (k * 30, k * 50, 0), 6, 3, METAL) for k, a in enumerate([i * 1.05 for i in range(6)])]
@model('gv_cevher_y')
def _(g): tas_(g, .3, .03, .2, (.24, .14, .2), h('#5a5653')); tas_(g, -.28, .02, .14, (.15, .1, .13), h('#5a5653')); D(g, (.32, .09, .21), (.06, .03, .05), h('#c8763d'), n=6, m=3); toprak(g, .7, .55, .02)
@model('gv_yuk')
def _(g): sandik_(g, 0, 0, 0, .5, .43, .44); B(g, (0, .22, .232), (.19, .15, .006), KAG, BEZ); [B(g, (0, .245 - k * .025, .237), (.12 - .03 * k, .01, .004), KOYU, DUZ) for k in range(2)]; B(g, (.05, .175, .237), (.035, .035, .004), MUR, DUZ); [B(g, (s * .15, .222, 0), (.018, .47, .49), IP, BEZ) for s in (-1, 1)]
@model('gv_odun')
def _(g):
    for i, (y, z) in enumerate(((.07, -.13), (.07, 0), (.07, .13), (.18, -.065), (.18, .065))): r = .062 + .004 * (i % 2); S_(g, (-.3 + .015 * (i % 3), y, z), (.3 - .012 * (i % 2), y, z), r, kat_renk(h('#6b4e33'), .9 + .06 * i), 9); [S_(g, (s * .3, y, z), (s * .304, y, z), r * .86, YENI[i % 3], 9) for s in (-1, 1)]
    [g.boru([G((x, y, z)) for y, z in ((.005, -.2), (.09, -.2), (.245, -.09), (.25, .09), (.09, .2), (.005, .2), (.005, -.2))], .011, IP, 5, BEZ) for x in (-.16, .16)]
@model('gv_odun_y')
def _(g): S_(g, (-.7, .03, .05), (-.3, .035, .35), .025, h('#6b4e33'), 7, .014); [B(g, (x, .012, z), (.08, .014, .03), YENI[1], AHSAP, (0, a, 0)) for x, z, a in ((-.4, -.1, 20), (.38, .2, 70), (.42, -.14, -30))]
@model('gv_ag')
def _(g):
    D(g, (0, .06, 0), (.56, .22, .46), h('#4b5a52'), n=14, m=5, at=BEZ); f = lambda x, z: .065 + .115 * math.sqrt(max(0, 1 - (x / .29) ** 2 - (z / .24) ** 2))
    for i in range(-5, 6):
        for s in (-1, 1): L = [(x, x * s * .8 + i * .075) for x in [-.28 + k * .056 for k in range(11)]]; L = [(x, z) for x, z in L if (x / .29) ** 2 + (z / .24) ** 2 < 1]; len(L) > 1 and g.boru([G((x, f(x, z), z)) for x, z in L], .0055, h('#94a89b'), 4, BEZ)
    [D(g, (cos(a) * .28, .06, sin(a) * .23), (.085, .06, .06), h('#d98534'), (0, -math.degrees(a), 0), 9, 5) for a in [tau * k / 6 for k in range(6)]]; g.boru([G((cos(a) * (.31 + .02 * sin(a * 5)), .02, sin(a) * (.26 + .02 * sin(a * 4)))) for a in [tau * k / 20 for k in range(21)]], .012, IP, 5, BEZ)
@model('gv_kfener')   # kagit fener
def _(g): T_(g, (0, .03, 0), [(.085, 0), (.13, .04), (.165, .1), (.172, .17), (.165, .24), (.13, .3), (.085, .34)], h('#d5503a'), 14, BEZ); [H_(g, 0, .03 + y, 0, r + .002, h('#9c2d20'), .004, 14) for r, y in ((.13, .04), (.165, .1), (.172, .17), (.165, .24), (.13, .3))]; [T_(g, (0, y, 0), [(.0, 0), (.088, .001), (.088, .03), (.0, .031)], h('#231b18'), 12) for y in (.01, .36)]; g.boru([G((cos(a) * .07, .39 + sin(a) * .09, 0)) for a in [math.pi * k / 8 for k in range(9)]], .005, KOYU, 5); B(g, (0, .2, .173), (.09, .13, .004), KAG, BEZ); [B(g, (0, .235 - k * .03, .177), (.05, .008, .003), KOYU, DUZ, (0, 0, k * 12)) for k in range(3)]; [S_(g, (0, .01, 0), (.012 * cos(a), -.0, .012 * sin(a)), .004, MUR, 4, at=BEZ) for a in (0, 2, 4)]
@model('gv_basak')
def _(g):
    for i in range(13): a = i * 2.4; r = .012 + .003 * i; k = .06 + .011 * i; P = [(cos(a) * r * 1.2, 0, sin(a) * r * 1.2), (cos(a) * r * .8, .27, sin(a) * r * .8), (cos(a) * k * .8, .52, sin(a) * k * .8), (cos(a) * k * 1.5, .6, sin(a) * k * 1.5), (cos(a) * k * 2., .53, sin(a) * k * 2.)]; g.boru([G(p) for p in P], .0055, SAZ[i % 4], 5, BEZ); [D(g, [P[3][q] + (P[4][q] - P[3][q]) * t + (.008 if q == i % 3 else 0) for q in range(3)], (.022, .032, .022), h('#e3bf5a') if j % 2 else h('#cfa645'), n=6, m=4) for j, t in enumerate((-.35, 0, .3, .6, .9))]
    T_(g, (0, .24, 0), [(.05, 0), (.058, .012), (.058, .035), (.05, .047)], IP, 10, BEZ)
@model('gv_basak_y')
def _(g): [S_(g, (x, 0, z), (x * 1.03, .09, z * 1.03), .009, SAZ[i % 4], 5, at=BEZ) for i, (x, z) in enumerate([(cos(q * 1.3) * (.2 + .012 * q), sin(q * 1.3) * (.2 + .012 * q)) for q in range(14)])]; toprak(g, .75, .7, .02)
@model('gv_tavuk')
def _(g):
    W = h('#f1ece0'); D(g, (0, .2, -.01), (.23, .22, .32), W, (-14, 0, 0), 13, 8, BEZ); S_(g, (0, .24, .08), (0, .36, .14), .075, W, 10, .05, BEZ); D(g, (0, .375, .145), (.105, .11, .11), W, n=11, m=7, at=BEZ); T_(g, (0, .37, .19), [(.022, 0), (.014, .025), (.0, .05)], h('#e7a42c'), 7, DUZ, (100, 0, 0)); [D(g, (0, .425 + .012 * (1 - abs(k - 1)), .11 + k * .03), (.018, .045, .035), MUR, n=7, m=4) for k in range(3)]; [D(g, (s * .012, .325, .19), (.02, .042, .02), MUR, n=7, m=5) for s in (-1, 1)]
    for s in (-1, 1): D(g, (s * .044, .39, .175), (.016,) * 3, h('#1b1614'), n=7, m=5); [Y(g, [(s * .1, .24 - k * .022, .06 - k * .01), (s * .125, .215 - k * .022, -.04), (s * .1, .2 - k * .015, -.15 + k * .02)], [.05, .06, .01], kat_renk(W, 1.02 - k * .06)) for k in range(4)]; S_(g, (s * .05, .11, .0), (s * .05, .012, .015), .009, h('#e7a42c'), 6); [S_(g, (s * .05, .01, .015), (s * .05 + sin(a) * .045, .005, .015 + cos(a) * .045), .006, h('#e7a42c'), 5, .003) for a in (-.6, 0, .6, 3.1)]
    [Y(g, [(0, .24, -.12), (sin(a) * .06, .36, -.2), (sin(a) * .1, .4 - abs(a) * .05, -.27)], [.05, .06, .01], kat_renk(W, .95 - .05 * abs(k - 2))) for k, a in enumerate((-.9, -.45, 0, .45, .9))]
# ---------- noktalar
@model('gv_sandik')   # ganimet sandigi (kapak ayri)
def _(g):
    A = h('#6b4a30'); [tahta_duvar(g, (-.4, s * .235), (.4, s * .235), .02, .4, [A, kat_renk(A, 1.12), kat_renk(A, .9)], .16, .03) for s in (-1, 1)]; [tahta_duvar(g, (s * .385, -.22), (s * .385, .22), .02, .4, [A, kat_renk(A, .9)], .15, .03) for s in (-1, 1)]; B(g, (0, .03, 0), (.76, .04, .46), KOYU); B(g, (0, .3, 0), (.74, .03, .44), h('#241a12'), DUZ)
    [[B(g, (x, .21, s * .255), (.06, .4, .014), CAM, METAL) for s in (-1, 1)] for x in (-.3, .3)]; B(g, (0, .35, .262), (.11, .13, .016), ALTIN, METAL); D(g, (0, .345, .272), (.022, .03, .01), KOYU, n=7, m=4); [g.boru([G((s * .41, .25 + .05 * cos(a), .07 * sin(a))) for a in [math.pi * (.5 + k / 6) for k in range(7)]], .009, CAM, 5, METAL) for s in (-1, 1)]
    for i in range(26): x, z = g.r.uniform(-.3, .3), g.r.uniform(-.15, .15); D(g, (x, .325 + .035 * (1 - (x / .35) ** 2) + g.r.uniform(0, .02), z), (.07, .012, .07), kat_renk(ALTIN, g.r.uniform(.85, 1.15)), (g.r.uniform(-20, 20), 0, g.r.uniform(-20, 20)), 9, 3, METAL)
    tomar(g, (.12, .39, -.07), .24, .03, a=20)
@model('gv_sandik_kapak')   # mentese kokte, one +z
def _(g):
    A = h('#7a5638'); n = 7
    for k in range(n): a0 = math.pi * k / n; a = a0 + math.pi / n / 2; [B(g, (x, .015 + sin(a) * .13, .25 - cos(a) * .255), (.265, .035, .125), kat_renk(A, .9 + .06 * ((k + i) % 3)), AHSAP, (math.degrees(a) - 90, 0, 0)) for i, x in enumerate((-.27, 0, .27))]; [B(g, (x, .022 + sin(a) * .145, .25 - cos(a) * .27), (.06, .02, .13), CAM, METAL, (math.degrees(a) - 90, 0, 0)) for x in (-.3, .3)]
    for s in (-1, 1): [B(g, (s * .385, .02 + .04 * k, .25), (.03, .04, .48 - .1 * k * k * .6), KOYU) for k in range(3)]
    B(g, (0, .0, .515), (.05, .09, .014), ALTIN, METAL)
@model('gv_kaide')
def _(g): B(g, (0, .06, 0), (.72, .12, .56), TASC[0], None, (0, 0, 0), BETON); B(g, (0, .24, 0), (.58, .28, .43), TASC[3], None, (0, 0, 0), BETON); B(g, (0, .41, 0), (.7, .07, .54), TASC[1], None, (0, 0, 0), BETON); B(g, (0, .45, 0), (.52, .014, .56), h('#7c2420'), BEZ); [B(g, (0, .38, s * .284), (.52, .14, .012), h('#7c2420'), BEZ) for s in (-1, 1)]; [B(g, (0, .33, s * .291), (.52, .02, .012), ALTIN, BEZ) for s in (-1, 1)]; [D(g, (x, .02, z), (.2, .07, .14), YES[k % 4], n=8, m=3, alt=0, at=BEZ) for k, (x, z) in enumerate(((-.33, .22), (.3, .26), (.34, -.2)))]; [S_(g, (s * .2, .455, -.03), (s * .2, .5, -.03), .02, KOYU, 7) for s in (-1, 1)]
@model('gv_acik_kagit')   # +z yonunde acilir (koku kenarda)
def _(g): B(g, (0, 0, .22), (.44, .006, .44), KAG, BEZ); [B(g, (-.13 + i * .065, .005, .2), (.018, .003, .32 - .05 * (i % 2)), KOYU, DUZ) for i in range(5)]; [B(g, (.075 * cos(a), .0065, .25 + .075 * sin(a)), (.042, .003, .011), MUR, DUZ, (0, 90 - math.degrees(a), 0)) for a in [tau * k / 12 for k in range(12)]]; [B(g, (0, .0065, .25), (.12, .003, .012), MUR, DUZ, (0, k * 60, 0)) for k in range(3)]
@model('gv_hucre')   # hucre kabi (cam sivisi oyunda)
def _(g):
    D_ = h('#5a5d63'); T_(g, (0, 0, 0), [(.0, 0), (.56, .001), (.56, .2), (.5, .28), (.5, .33), (.46, .36), (.0, .36)], D_, 18, METAL); [B(g, (cos(a) * .44, 1.05, sin(a) * .44), (.055, 1.42, .055), kat_renk(D_, .85), METAL, (0, 90 - math.degrees(a), 0)) for a in [tau * k / 4 + .78 for k in range(4)]]; H_(g, 0, 1.05, 0, .455, D_, .018, 20); [D(g, (cos(a) * .53, .3, sin(a) * .53), (.05, .035, .05), kat_renk(D_, 1.3), n=7, m=3) for a in [tau * k / 12 for k in range(12)]]
    g.boru([G(p) for p in ((-.66, 0, -.22), (-.66, 1.3, -.22), (-.62, 1.48, -.2), (-.42, 1.56, -.14), (-.2, 1.72, -.08))], .045, h('#3f4247'), 9, METAL); g.boru([G(p) for p in ((.3, 0, -.6), (.32, .9, -.56), (.2, 1.5, -.42), (.12, 1.74, -.2))], .028, h('#7c3d2c'), 8, METAL); [S_(g, (-.66, y, -.22), (-.66, y + .05, -.22), .06, D_, 9, at=METAL) for y in (.35, .95)]
    B(g, (0, .15, .56), (.34, .17, .02), h('#d8c98f'), METAL); [B(g, (0, .19 - k * .035, .573), (.26 - .06 * k, .012, .004), KOYU, DUZ) for k in range(3)]; T_(g, (.33, .2, .5), [(.0, 0), (.055, .001), (.055, .03), (.0, .031)], h('#d9d9cf'), 12, DUZ, (90, 0, 0)); B(g, (.33, .215, .535), (.006, .045, .004), MUR, DUZ, (0, 0, 30))
@model('gv_hucre_doku')
def _(g): DO = h('#e3d6b6'); D(g, (0, 0, 0), (.28, .36, .26), DO, n=13, m=8, at=BEZ); [D(g, p, b, kat_renk(DO, k), n=9, m=5, at=BEZ) for p, b, k in (((.08, .1, .1), (.13, .12, .09), .9), ((-.09, .02, .08), (.12, .16, .1), 1.05), ((.05, -.1, -.08), (.14, .13, .12), .94))]; [g.boru([G((cos(a) * .08, -.12, sin(a) * .08)), G((cos(a) * .15, -.25, sin(a) * .15)), G((cos(a + .5) * .13, -.4, sin(a + .5) * .13))], .02, h('#a88a5c'), 6, BEZ, PARCA, .004) for a in [tau * k / 8 for k in range(8)]]
@model('gv_hucre_kapak')
def _(g): D_ = h('#6d7077'); T_(g, (0, 0, 0), [(.0, -.01), (.5, -.01), (.5, .08), (.44, .13), (.27, .15), (.25, .22), (.0, .23)], D_, 18, METAL); [D(g, (cos(a) * .47, .1, sin(a) * .47), (.05, .035, .05), kat_renk(D_, 1.25), n=7, m=3) for a in [tau * k / 10 for k in range(10)]]
@model('gv_hucre_vana')
def _(g): S_(g, (0, -.11, 0), (0, .03, 0), .03, CAM, 9, at=METAL); H_(g, 0, 0, 0, .25, h('#a83a2c'), .022, 20); [S_(g, (0, 0, 0), (cos(a) * .25, 0, sin(a) * .25), .015, h('#a83a2c'), 6, at=METAL) for a in [tau * k / 5 for k in range(5)]]; D(g, (0, .02, 0), (.09, .06, .09), CAM, n=9, m=4)
@model('gv_zirve')
def _(g):
    y = 0
    for k in range(7): w = .95 - k * .11; b = .2 - .008 * k; D(g, (g.r.uniform(-.03, .03), y + b / 2, g.r.uniform(-.03, .03)), (w, b * 1.3, w * g.r.uniform(.82, 1.)), kat_renk(g.r.choice(TASC), .92), (g.r.uniform(-3, 3), g.r.uniform(0, 90), g.r.uniform(-3, 3)), 11, 5, BEZ); y += b * .92
    S_(g, (0, y - .1, 0), (.05, y + .78, 0), .019, ODUN[1], 7, .013); g.boru([G((.03 + .035 * cos(a), y + .6 + .01 * a, .035 * sin(a))) for a in [k * .7 for k in range(18)]], .008, IP, 5, BEZ)
    [Y(g, [(.04, y + q, 0), (.2, y + q - .02, .03), (.34, y + q - .1, -.02), (.46, y + q - .1, .03)], [.1, .1, .08, .02], c) for q, c in ((.72, h('#b83a2c')), (.58, h('#ece5d3')), (.45, h('#46689a')))]; [tas_(g, cos(a) * .72, .06, sin(a) * .72, (.36, .22, .3)) for a in [tau * k / 6 + .3 for k in range(6)]]; [Y(g, [(cos(a) * .55, 0, sin(a) * .55), (cos(a) * .6, .16, sin(a) * .6), (cos(a) * .68, .2, sin(a) * .68)], [.03, .025, .004], YES[k % 4]) for k, a in enumerate((.1, .9, 2., 2.2, 3.7, 4.9))]
@model('gv_muhurtas')
def _(g):
    T = h('#8b8980'); P = [(0, .33, .24), (.28, .35, .25), (.62, .33, .225), (.95, .31, .205), (1.15, .25, .17), (1.25, .12, .09)]
    def hal(i): y, a, b = P[i]; return [(a * (.99 + .03 * sin(j * 2.1 + i)) * (1 if abs(cos(t)) > .75 else .93) * math.copysign(abs(cos(t)) ** .5, cos(t)), y, b * math.copysign(abs(sin(t)) ** .5, sin(t))) for j, t in enumerate([tau * (q + .5) / 12 for q in range(12)])]
    H = [hal(i) for i in range(len(P))]
    for i in range(len(P) - 1):
        for j in range(12): F = [G(H[i][j]), G(H[i][(j + 1) % 12]), G(H[i + 1][(j + 1) % 12]), G(H[i + 1][j])]; c = sum([V(q) for q in F], V((0, 0, 0))) / 4; g.duz(F, BETON, kat_renk(T, .92 + .1 * ((i * 5 + j) % 3) / 2), c - V((0, 0, c.z)) + V((0, 0, .05 * i)))
    g.duz([G(q) for q in H[-1]], BETON, T, (0, 0, 1)); D(g, (0, .0, 0), (1., .18, .8), h('#6d6a62'), n=12, m=3, alt=0, at=BEZ); [D(g, p, b, YES[k % 4], n=9, m=4, at=BEZ) for k, (p, b) in enumerate((((-.24, .1, .2), (.3, .12, .12)), ((.25, .2, .2), (.16, .24, .08)), ((-.3, .45, .06), (.09, .26, .2)), ((.05, 1.24, 0), (.26, .05, .16)), ((.3, .07, -.18), (.3, .16, .16))))]
    for k in range(20): a0, a1 = tau * k / 20, tau * (k + 1.6) / 20; f = lambda a, d: (.345 * math.copysign(abs(cos(a)) ** .6, cos(a)), .95 + d, .235 * math.copysign(abs(sin(a)) ** .6, sin(a))); S_(g, f(a0, -.018), f(a1, .018), .024, IP, 6, at=BEZ)
    for x in (-.2, 0, .2): [B(g, (x + (.018 if k % 2 else -.012), .87 - k * .05, .26), (.05, .055, .005), BEYAZ, BEZ, (0, 0, 12 * (-1) ** k)) for k in range(3)]
    [B(g, (.155 * cos(a), .52 + .155 * sin(a), .232), (.066, .024, .012), h('#3b3a38'), DUZ, (0, 0, math.degrees(a) + 90)) for a in [tau * k / 16 for k in range(16)]]; [B(g, (0, .52, .232), (.22, .024, .012), h('#3b3a38'), DUZ, (0, 0, k * 45)) for k in range(4)]
@model('gv_sokak_fener')   # sondurulmus fener diregi (kagidi oyunda yanar)
def _(g):
    A = h('#4f3a29'); B(g, (0, .06, 0), (.42, .16, .42), TASC[1], None, (0, 0, 0), BETON); B(g, (0, .17, 0), (.28, .08, .28), TASC[3], None, (0, 8, 0), BETON); dilim(g, 0, 0, .1, 2.42, .058, A, 9, .048); T_(g, (0, 2.42, 0), [(.07, 0), (.07, .03), (.0, .09)], KOYU, 9); S_(g, (-.1, 2.3, 0), (.66, 2.33, 0), .036, A, 8); g.boru([G((.02, 1.95, 0)), G((.14, 2.18, 0)), G((.36, 2.3, 0))], .024, A, 7, AHSAP); S_(g, (0, 2.2, 0), (0, 2.26, 0), .062, IP, 9, at=BEZ); [g.boru([G((.55 + .018 * cos(a), 2.24 + .06 * q + .018 * sin(a), 0)) for a in [tau * k / 8 for k in range(9)]], .004, CAM, 4, METAL) for q in (-.35, .1, .6)]
    [B(g, (.55, y, 0), (.3, .035, .3), KOYU) for y in (2.11, 1.67)]; T_(g, (.55, 2.125, 0), [(.24, 0), (.22, .02), (.06, .09), (.0, .1)], h('#352a22'), 4, AHSAP, (0, 45, 0)); [B(g, (.55 + a * .128, 1.89, b * .128), (.022, .42, .022), KOYU) for a in (-1, 1) for b in (-1, 1)]; [B(g, (.55 + (s * .128 if q else 0), 1.89, 0 if q else s * .128), (.01, .012, .25) if q else (.25, .012, .01), KOYU) for q in (0, 1) for s in (-1, 1)]
# ---------- savunma, yangin, yem
@model('gv_barikat')
def _(g):
    if g.kati: KATI(g, (0, .55, 0), (3., 1.1, .5)); return
    S_(g, (-1.55, .62, 0), (1.55, .62, 0), .1, ODUN[1], 9)
    for k in range(6):
        for s in (-1, 1): x = -1.25 + k * .5 + s * .07; a, b = (x, 0, -s * .62), (x + g.r.uniform(-.05, .05), 1.28, s * .62); S_(g, a, b, .052, ton(g, ODUN), 8, .045); d = [(b[i] - a[i]) * .13 for i in range(3)]; S_(g, b, [b[i] + d[i] for i in range(3)], .046, YENI[k % 3], 8, .004)
        g.boru([G((-1.25 + k * .5 + .13 * cos(a) , .62 + .13 * sin(a), .04 * sin(3 * a))) for a in [tau * q / 9 for q in range(10)]], .014, IP, 5, BEZ)
@model('gv_balya')
def _(g): B(g, (0, .39, 0), (1., .74, .68), SAZ[0], BEZ); [B(g, (0, .39, s * .34), (.96, .7, .03), SAZ[1], BEZ) for s in (-1, 1)]; [B(g, (x, .39, 0), (.03, .765, .72), IP, BEZ) for x in (-.27, .27)]; [(lambda x, y, z, s: Y(g, [(x, y, z), (x + g.r.uniform(-.08, .08), y + g.r.uniform(.0, .07), z + s * .08)], [.018, .004], g.r.choice(SAZ)))(g.r.uniform(-.48, .48), g.r.uniform(.05, .76), s * .34, s) for s in (-1, 1) for _ in range(16)]; [Y(g, [(x, .76, z), (x + .06, .81, z + .03)], [.018, .004], SAZ[k % 4]) for k, (x, z) in enumerate([(g.r.uniform(-.45, .45), g.r.uniform(-.3, .3)) for _ in range(14)])]
@model('gv_araba_devrik')   # yana devrilmis el arabasi
def _(g):
    def teker(p, ax): R = RR(ax); o = V(G(p)); f = lambda r, a, d=0: o + R @ V((r * cos(a), r * sin(a), d)); g.boru([f(.38, tau * k / 18) for k in range(19)], .035, KOYU, 6, AHSAP); g.boru([f(.42, tau * k / 18) for k in range(19)], .012, CAM, 5, METAL); [g.boru([f(.05, tau * k / 8), f(.37, tau * k / 8)], .018, ODUN[2], 6, AHSAP) for k in range(8)]; g.boru([f(0, 0, -.07), f(0, 0, .07)], .06, ODUN[1], 9, AHSAP, PARCA, None, True)
    teker((.0, .42, .52), (0, 0, 82)); teker((-.52, .4, .5), (62, 0, 10)); [B(g, (.05 + .0 * k, .52 + 0 * k, -.45 + k * .19), (.05, .95, .175), ton(g, ODUN), AHSAP, (0, 0, 12)) for k in range(6)]; [B(g, (-.2, .52, z), (.46, .9, .035), ton(g, ODUN), AHSAP, (0, 0, 12)) for z in (-.56, .56)]; [S_(g, (.05, y, -.5), (.35, y + .06, -1.45), .028, ODUN[0], 7) for y in (.25, .82)]; topak(g, (-.7, .16, -.1), .24, HASIR, .65, 10)
@model('gv_yanan_ev')   # on yuz +z, x -3..1
def _(g):
    if g.kati: KATI(g, (-1, 1.2, 0), (4., 2.4, 3.2)); return
    IS_ = h('#1f1a16'); W = SIVAC; B(g, (-1, .1, 0), (4.3, .3, 3.5), TASC[3], None, (0, 0, 0), BETON); [B(g, (-1, 1.3, s * 1.56), (4., 2.2, .08), W, BEZ) for s in (-1, 1)]; [B(g, (-1 + s * 1.96, 1.3, 0), (.08, 2.2, 3.12), W, BEZ) for s in (-1, 1)]
    for s in (-1, 1):
        [B(g, (x, 1.25, s * 1.61), (.14, 2.4, .1), ton(g, ODUN, .5, .65)) for x in (-3., -1., 1.)]; [B(g, (-1, y, s * 1.615), (4.14, .13, .09), ton(g, ODUN, .5, .65)) for y in (.3, 2.4)]; [B(g, (-1 + s * 2., 1.25, z), (.1, 2.4, .14), ton(g, ODUN, .5, .65)) for z in (-1.55, 0, 1.55)]
    B(g, (0, 1.15, 1.63), (1., 1.9, .05), KOYU); tahta_duvar(g, (-.42, 1.67), (.42, 1.67), .25, 2.05, ODA, .2, .03); B(g, (.3, 1.1, 1.71), (.04, .12, .03), CAM, METAL); B(g, (-2, 1.45, 1.62), (1., .85, .05), h('#15100d'), DUZ); [B(g, (-2 + k * .2, 1.45, 1.66), (.035, .8, .04), KOYU) for k in range(-2, 3)]; [B(g, (-2, y, 1.665), (1.05, .06, .05), KOYU) for y in (1.03, 1.45, 1.87)]
    cati(g, -1, 0, 2.45, 4.9, 4.2, 1.45, 'tahta'); [B(g, (x + g.r.uniform(-.2, .2), y, 1.6 + .006 * k), (w, b, .012), kat_renk(IS_, 1 + .15 * k), BEZ) for k, (x, y, w, b) in enumerate(((-2, 2.12, 1., .4), (-2.05, 2.0, .6, .7), (.62, 1.8, .6, 1.), (.7, 2.1, .5, .5)))]
    for x, z, s in ((-1.9, .95, 1), (.1, -.9, -1)): [B(g, (x + g.r.uniform(-.65, .65), 2.45 + 1.45 * (1 - (abs(z) + o) / 2.1) + .15, s * (abs(z) + o)), (.32, .04, .5), kat_renk(IS_, g.r.uniform(.8, 1.4)), AHSAP, (s * 34.6, 0, g.r.uniform(-6, 6))) for o in (-.45, -.15, .15, .45) for _ in range(4)]
    [B(g, (x, .04, z), (.5, .05, .12), IS_, AHSAP, (0, a, 0)) for x, z, a in ((-2.4, 2.1, 20), (-1.6, 2.3, -35), (.9, 2.1, 60))]; kova_(g, 1.5, 0, 1.9)
@model('gv_kuyu')
def _(g):
    if g.kati: KATI(g, (0, .4, 0), (1.6, .8, 1.6)); return
    tas_halka(g, 0, 0, 0, .68, .66, 3, 11, .28); H_(g, 0, .69, 0, .68, TASC[1], .11, 18); dilim(g, 0, 0, .3, .5, .58, h('#3d6d86'), 16); [B(g, (s * .86, 1.1, 0), (.1, 2.2, .12), ton(g, ODUN, .7, .85)) for s in (-1, 1)]; cati(g, 0, 0, 2.12, 2.1, 1.4, .5, 'tahta'); S_(g, (-.98, 1.75, 0), (.98, 1.75, 0), .055, ODUN[0], 9); [S_(g, (-.13 + k * .045, 1.75, 0), (-.095 + k * .045, 1.75, 0), .075, IP, 9, at=BEZ) for k in range(6)]; S_(g, (0, 1.72, .06), (0, 1.18, .06), .012, IP, 5, at=BEZ); kova_(g, 0, .72, .06); g.boru([G((.98, 1.75, 0)), G((1.08, 1.75, 0)), G((1.08, 1.55, 0)), G((1.18, 1.55, 0))], .02, CAM, 6, METAL)
def yuzgec(g, P, c):   # dik ince yuzgec, iki yuzu ayri
    for s in (-1, 1): Q = [V(G((s * .006, y, z))) for _, y, z in P]; g.yuz(Q, PARCA, g.at(BEZ)[:len(Q)], c, G((s, 0, 0)))
def balik_(g, c):   # boy 1 (bas -z), oyunda olceklenir
    c = h(c) if isinstance(c, str) else c; n = 12; P = [(-.5, .015, .02), (-.46, .05, .07), (-.36, .085, .125), (-.18, .115, .16), (.05, .11, .15), (.28, .06, .095), (.44, .022, .05), (.5, .014, .055)]
    H = [[(w * cos(a), q * sin(a) + .01, z) for a in [tau * j / n for j in range(n)]] for z, w, q in P]
    for i in range(len(P) - 1):
        for j in range(n): F = [G(H[i][j]), G(H[i][(j + 1) % n]), G(H[i + 1][(j + 1) % n]), G(H[i + 1][j])]; a = sin(tau * (j + .5) / n); o = sum([V(q) for q in F], V((0, 0, 0))) / 4; g.yuz(F, PARCA, g.at(BEZ, j / n, 0, (j + 1) / n, 1), kat_renk(c, 1.75 if a < -.3 else (.82 if a > .7 else 1.05 + .12 * ((i + j) % 2))), o - V((0, o.y, .01)))
    for s in (-1, 1): yuzgec(g, [(0, .01, .44), (0, .01 + s * .2, .74), (0, .01 + s * .02, .6)], kat_renk(c, .8)); Y(g, [(s * .1, -.05, -.2), (s * .17, -.09, -.08), (s * .19, -.1, .0)], [.03, .09, .01], kat_renk(c, .85)); D(g, (s * .068, .035, -.4), (.03, .055, .055), BEYAZ, n=9, m=5); D(g, (s * .08, .035, -.405), (.02, .032, .032), h('#14120f'), n=8, m=4); g.boru([G((s * .098, .09, -.27)), G((s * .116, .01, -.25)), G((s * .09, -.07, -.28))], .006, kat_renk(c, .6), 4, DUZ)
    yuzgec(g, [(0, .14, -.2), (0, .26, .02), (0, .22, .1), (0, .13, .2)], kat_renk(c, .8)); yuzgec(g, [(0, -.07, .15), (0, -.16, .25), (0, -.05, .32)], kat_renk(c, .8))
for k, c in enumerate(('#7f94a8', '#9e7f4d', '#6b8f80')): model('gv_balik_%d' % k)(lambda g, c=c: balik_(g, c))
model('gv_balik_golge')(lambda g: balik_(g, h('#141f29')))
# ---------- kamp: kale suru, tas sur, salon
@model('gv_kazik_sur')   # 2 m sivri kazik sur (x boyunca)
def _(g):
    if g.kati: KATI(g, (0, 1.7, 0), (2., 4.4, .45)); return
    for k in range(5): x = -.8 + k * .4; H = 3.45 + g.r.uniform(-.12, .15); c = ton(g, ODUN, .75, .95); dilim(g, x, g.r.uniform(-.03, .03), -.9, H, .2, c, 8, .185); T_(g, (x, H, 0), [(.185, 0), (.0, .42)], YENI[k % 3], 8, AHSAP)
    [S_(g, (-1., y, .2), (1., y, .2), .06, ODUN[3], 7) for y in (1., 2.7)]; [S_(g, (x, y - .09, .0), (x, y + .09, .0), .215, IP, 9, at=BEZ) for x in (-.4, .4) for y in (1., 2.7)]
@model('gv_tas_sur')   # 4 m alcak tas sur
def _(g):
    if g.kati: KATI(g, (0, .35, 0), (4., 1.6, .95)); return
    for k in range(5):
        n = 6 - (k % 2); w = 4. / n
        for i in range(n): B(g, (-2 + (i + .5) * w, -.35 + k * .33, g.r.uniform(-.03, .03)), (w - .025, .315, 1.05 - k * .06), kat_renk(g.r.choice(TASC), g.r.uniform(.8, 1.05)), None, (0, g.r.uniform(-1.5, 1.5), 0), BETON)
    [D(g, (g.r.uniform(-1.8, 1.8), 1.13, g.r.uniform(-.3, .3)), (.45, .06, .25), YES[k % 4], n=8, m=3, alt=0, at=BEZ) for k in range(5)]
@model('gv_kale_salon')   # on +z
def _(g):
    if g.kati: KATI(g, (0, .15, 0), (10.5, .9, 7.5)); KATI(g, (0, 2.1, 0), (9.5, 3.2, 6.5)); return
    B(g, (0, .15, 0), (10.5, .9, 7.5), TASC[1], None, (0, 0, 0), BETON); [B(g, (0, .13 - k * .2, 3.95 + k * .32), (2.6, .2, .36), TASC[k % 5], None, (0, 0, 0), BETON) for k in range(3)]
    for s in (-1, 1): B(g, (0, 2.1, s * 3.2), (9.4, 3., .1), SIVAC, BEZ); B(g, (s * 4.7, 2.1, 0), (.1, 3., 6.4), SIVAC, BEZ); [B(g, (x, 2.1, s * 3.25), (.22, 3.1, .22), ton(g, ODUN, .5, .6)) for x in (-4.7, -2.8, -1.1, 1.1, 2.8, 4.7)]; [B(g, (s * 4.75, 2.1, z), (.2, 3.1, .2), ton(g, ODUN, .5, .6)) for z in (-1.1, 1.1)]; [B(g, (0, y, s * 3.27), (9.6, .16, .16), ton(g, ODUN, .5, .6)) for y in (.75, 3.5)]; tahta_duvar(g, (-4.6, s * 3.27), (-1.2 if s > 0 else 4.6, s * 3.27), .8, 1.5, ODA, .3, .06); s > 0 and tahta_duvar(g, (1.2, 3.27), (4.6, 3.27), .8, 1.5, ODA, .3, .06)
    [tahta_duvar(g, (s * .52 - .5, 3.28), (s * .52 + .5, 3.28), .62, 2.9, [h('#5c4029'), h('#6b4b30')], .2, .07) for s in (-1, 1)]; [B(g, (0, y, 3.34), (2., .1, .03), CAM, METAL) for y in (1.1, 2.4)]; [H_(g, s * .14, 1.75, 3.36, .08, ALTIN, .012, 14, 90) for s in (-1, 1)]
    for x in (-3.75, -1.95, 1.95, 3.75): B(g, (x, 2.35, 3.27), (1.05, 1.1, .05), h('#e8d9a8'), BEZ); [B(g, (x + k * .21, 2.35, 3.31), (.04, 1.1, .04), KOYU) for k in range(-2, 3)]; [B(g, (x, y, 3.31), (1.1, .05, .05), KOYU) for y in (1.8, 2.35, 2.9)]
    cati(g, 0, 0, 3.6, 11.4, 8.6, 2.2, 'tahta'); [B(g, (s * 2.05, 2.6, 3.42), (.55, 1.5, .02), KIR, BEZ) for s in (-1, 1)]; [T_(g, (s * 1.35, 2.75, 3.6), [(.0, -.2), (.09, -.2), (.15, -.08), (.15, .08), (.09, .2), (.0, .2)], h('#ecd9a0'), 12, BEZ) for s in (-1, 1)]
@model('gv_talim_kukla')
def _(g):
    if g.kati: KATI(g, (0, .9, 0), (.5, 1.8, .5)); return
    dilim(g, 0, 0, -.2, 1.35, .07, ODUN[1], 8); [S_(g, (0, .05, 0), (cos(a) * .5, -.02, sin(a) * .5), .045, ODUN[3], 7) for a in (.7, 2.3, 3.9, 5.4)]; T_(g, (0, .75, 0), [(.0, 0), (.2, .01), (.24, .2), (.22, .5), (.1, .62), (.0, .63)], SAZ[1], 12, BEZ); [H_(g, 0, y, 0, .245, IP, .016) for y in (.9, 1.05, 1.2)]; S_(g, (-.6, 1.18, 0), (.6, 1.18, 0), .04, ODUN[2], 7); D(g, (0, 1.58, 0), (.32, .36, .32), HASIR, n=11, m=7, at=BEZ); T_(g, (0, 1.66, 0), [(.25, 0), (.2, .06), (.12, .16), (.0, .2)], CAM, 12, METAL); B(g, (0, 1.02, .235), (.34, .4, .03), h('#4a3f3a'), METAL); [B(g, (0, .88 + k * .09, .255), (.34, .02, .012), MUR, BEZ) for k in range(4)]
@model('gv_kufe')   # sirt kufesi
def _(g): [B(g, (s * .17, .3, -.12), (.035, .78, .03), ODUN[2]) for s in (-1, 1)]; [B(g, (0, y, -.12), (.36, .03, .025), ODUN[0]) for y in (.05, .32, .6)]; orgu(g, 0, .0, .04, .17, .4, .21, 8); [g.boru([G((s * .13, .58, -.14)), G((s * .16, .48, -.24)), G((s * .15, .25, -.25)), G((s * .13, .06, -.14))], .016, KOYU, 6, BEZ) for s in (-1, 1)]
# ---------- rehine, bohca, olta, enkaz
@model('gv_rehine_kazik')
def _(g):
    dilim(g, 0, 0, -.35, 1.7, .085, ODUN[2], 9, .07); T_(g, (0, 1.7, 0), [(.07, 0), (.045, .06), (.0, .13)], YENI[1], 9, AHSAP); [H_(g, 0, y, 0, .088, IP, .012, 12) for y in (1.3, 1.325, 1.35)]
    [tas_(g, cos(a) * .15, .02, sin(a) * .15, (.14, .1, .12)) for a in (.4, 1.9, 3.3, 4.9)]
@model('gv_rehine_ip')   # govde (z -.5) ile kazigi saran ip
def _(g):
    for i, y in enumerate((.48, .52, .56, .6, .64, .68)):
        P = [(.11, .09), (.0, .12), (-.11, .09), (-.18, -.1), (-.225, -.34), (-.19, -.49), (0, -.545), (.19, -.49), (.225, -.34), (.18, -.1), (.11, .09)]; g.boru([G((x, y + .012 * sin(k * 1.7 + i), z)) for k, (x, z) in enumerate(P)], .017, kat_renk(IP, .9 + .06 * (i % 3)), 7, BEZ)
    D(g, (.02, .58, .135), (.09, .1, .07), IP, n=8, m=5, at=BEZ); [g.boru([G((s * .02, .56, .14)), G((s * .06, .46, .17)), G((s * .05, .36, .15))], .014, IP, 6, BEZ) for s in (-1, 1)]
@model('gv_top')   # temari: ip sarma oyun topu, merkez kokte
def _(g):
    D(g, (0, 0, 0), (.34, .34, .34), h('#d8443a'), n=18, m=12, at=BEZ)
    for k in range(6):
        a = tau * k / 12; g.boru([V(G((.171 * sin(t) * cos(a), .171 * cos(t), .171 * sin(t) * sin(a)))) for t in [tau * i / 24 for i in range(25)]], .0055, (h('#f3e9cf'), h('#e9b83c'))[k % 2], 5, DUZ)
    for y in (-.03, 0, .03): H_(g, 0, y, 0, math.sqrt(.171 ** 2 - y * y), h('#f3e9cf'), .006, 24)
for ad_, c_ in (('mavi', '#52739c'), ('gri', '#50525c')):
    @model('gv_bohca_' + ad_)
    def _(g, c=h(c_)): topak(g, (0, .19, 0), .3, c, .66, 14); [Y(g, [(cos(a) * .09, .4, sin(a) * .09), (cos(a) * .2, .33, sin(a) * .2), (cos(a) * .29, .2, sin(a) * .28)], [.03, .05, .02], kat_renk(c, .85), e=.012) for a in [i * tau / 7 + .3 for i in range(7)]]
    @model('gv_bohca_dugum_' + ad_)
    def _(g, c=kat_renk(h(c_), 1.12)):
        D(g, (0, .425, 0), (.12, .09, .1), c, n=10, m=6, at=BEZ)
        for s in (-1, 1): Y(g, [(s * .03, .43, 0), (s * .12, .5, .02), (s * .2, .47, .03), (s * .26, .38, .04)], [.05, .1, .09, .012], c, e=.02)
@model('gv_ic_balik')
def _(g):
    for k in range(3):
        x = -.12 + k * .12; c = kat_renk(h('#a9835a'), 1 - k * .08); D(g, (x, .43, .02 * k), (.09, .05, .32), c, (0, 12 * k - 10, 0), 10, 6, BEZ); Y(g, [(x, .43, .15 + .02 * k), (x, .435, .21 + .02 * k), (x, .43, .26 + .02 * k)], [.02, .07, .1], kat_renk(c, .8)); D(g, (x + .03, .447, -.1 + .02 * k), (.016, .012, .016), KOYU, n=6, m=4)
    H_(g, 0, .44, .04, .17, IP, .008, 14)
@model('gv_ic_kumas')
def _(g):
    for k, c in enumerate(('#bf3f4c', '#e4ca7c', '#4a7f72')): x = -.14 + k * .14; S_(g, (x, .45, -.2), (x, .45, .2), .064, h(c), 14, at=BEZ); [S_(g, (x, .45, s * .2), (x, .45, s * .207), .05, kat_renk(h(c), .75), 12) for s in (-1, 1)]; S_(g, (x, .45, -.025), (x, .45, .025), .067, KAG, 14, at=BEZ)
@model('gv_ic_pirinc')
def _(g):
    for s in (-1, 1): T_(g, (s * .11, .36, 0), [(.0, 0), (.09, .01), (.115, .07), (.09, .14), (.035, .17), (.055, .205), (.0, .2)], h('#e2d7b8'), 12, BEZ); H_(g, s * .11, .53, 0, .037, MUR, .009, 10); [D(g, (s * .11 + g.r.uniform(-.09, .09), .39, .12 + g.r.uniform(0, .05)), (.012, .008, .02), BEYAZ, n=5, m=3) for _ in range(9)]
@model('gv_mesale')
def _(g): dilim(g, 0, 0, -.35, .33, .02, ODUN[1], 8, .026); T_(g, (0, .3, 0), [(.026, 0), (.046, .03), (.052, .09), (.045, .15), (.0, .165)], h('#3a2f27'), 10, BEZ); [H_(g, 0, y, 0, .05, h('#7d6a48'), .006, 12) for y in (.35, .385, .42)]
@model('gv_olta')
def _(g):
    P = [(.2, .021), (-.3, .019), (-.9, .015), (-1.6, .011), (-2.75, .004)]; [S_(g, (0, 0, a[0]), (0, 0, b[0]), a[1], h('#c2a24e'), 8, b[1], BEZ) for a, b in zip(P, P[1:])]; S_(g, (0, 0, .18), (0, 0, -.18), .027, h('#4a3526'), 9, at=BEZ); T_(g, (0, 0, .2), [(.027, 0), (.022, .02), (.0, .025)], KOYU, 8, DUZ, (90, 0, 0))
    [S_(g, (0, 0, z), (0, 0, z - .02), r, h('#8a6e30'), 8) for z, r in ((-.42, .021), (-.75, .019), (-1.1, .017), (-1.45, .015), (-1.85, .012), (-2.25, .009))]; [H_(g, 0, -.022, z, .01, CAM, .002, 8) for z in (-.9, -1.6, -2.3)]
@model('gv_samandira')
def _(g): T_(g, (0, 0, 0), [(.0, -.055), (.032, -.045), (.05, 0)], BEYAZ, 12); T_(g, (0, 0, 0), [(.05, 0), (.038, .045), (.012, .065), (.007, .18), (.0, .185)], h('#d8332a'), 12); H_(g, 0, .002, 0, .05, h('#7c1e18'), .003, 12)
@model('gv_enkaz')   # patlamis sandik yigini
def _(g):
    D(g, (0, 0, 0), (4.2, .07, 3.6), h('#1c1815'), n=20, m=3, alt=0, at=BEZ); D(g, (.1, .02, 0), (2.4, .1, 2.1), h('#2b231d'), n=14, m=3, alt=0, at=BEZ); KO = [h(q) for q in ('#241d18', '#33281f', '#4a3827', '#5d452d')]
    for k in range(20):
        a = g.r.uniform(0, tau); r = g.r.uniform(.2, 1.9); L = g.r.uniform(.4, 1.); B(g, (cos(a) * r, g.r.uniform(.07, .32) * (1.2 - r * .4), sin(a) * r), (L, .035, g.r.uniform(.1, .17)), g.r.choice(KO), AHSAP, (g.r.uniform(-14, 14), g.r.uniform(0, 180), g.r.uniform(-26, 26)))
    for k in range(5): a = k * 1.3; S_(g, (cos(a) * .3, 0, sin(a) * .3), (cos(a) * .55, g.r.uniform(.45, .85), sin(a) * .55), .05, KO[k % 3], 6, .012, AHSAP)
    dilim(g, -.6, .2, .02, .34, .33, KO[1], 12, .28); [H_(g, -.6, y, .2, .32, CAM, .014, 14) for y in (.1, .26)]; [tas_(g, cos(k) * 1.5, .03, sin(k * 1.9) * 1.3, (.22, .14, .18), h('#3b3735')) for k in range(5)]
@model('gv_ayak_iz')   # camurlu sandal izi cifti (sag, sol 50 cm geride)
def _(g):
    for s, z in ((1, 0), (-1, .5)):
        for zz, b in ((-.07, (.13, .014, .18)), (.08, (.095, .014, .15))): D(g, (s * .18, .004, z + zz), b, h('#3a2918'), n=12, m=3, alt=0, at=BEZ)
        [B(g, (s * .18, .011, z - .12 + k * .04), (.09, .004, .012), h('#22180e'), DUZ) for k in range(6)]; [D(g, (s * .18 + g.r.uniform(-.1, .1), .004, z + g.r.uniform(-.2, .2)), (.03, .012, .025), h('#4a3521'), n=6, m=3, alt=0) for _ in range(5)]
@model('gv_sikke')   # ortasi kare delikli ryo
def _(g):
    A = lambda r_, k, y, kare: ((max(-r_, min(r_, 1.42 * r_ * cos(k * tau / 24))), y, max(-r_, min(r_, 1.42 * r_ * sin(k * tau / 24)))) if kare else (r_ * cos(k * tau / 24), y, r_ * sin(k * tau / 24)))
    for k in range(24):
        for y, s in ((.004, 1), (-.004, -1)):
            Q = [V(G(A(.0075, k, y, 1))), V(G(A(.025, k, y, 0))), V(G(A(.025, k + 1, y, 0))), V(G(A(.0075, k + 1, y, 1)))]; g.yuz(Q, PARCA, g.at(METAL), ALTIN, G((0, s, 0)))
        a = (k + .5) * tau / 24; g.yuz([V(G(A(.025, k, -.004, 0))), V(G(A(.025, k + 1, -.004, 0))), V(G(A(.025, k + 1, .004, 0))), V(G(A(.025, k, .004, 0)))], PARCA, g.at(METAL), kat_renk(ALTIN, .8), G((cos(a), 0, sin(a))))
    H_(g, 0, .004, 0, .0225, kat_renk(ALTIN, 1.15), .0018, 24)
@model('gv_kervan_sandik')
def _(g):
    [tahta_duvar(g, a, b, .02, .4, [h('#6b472b'), h('#5d3d25'), h('#75502f')], .1, .035) for a, b in (((-.34, .21), (.34, .21)), ((.34, -.21), (-.34, -.21)), ((.34, .21), (.34, -.21)), ((-.34, -.21), (-.34, .21)))]
    [B(g, (0, .415 + (k % 2) * .004, -.2 + k * .08), (.74, .06, .082), kat_renk(h('#5d3d25'), .9 + .08 * (k % 3)), AHSAP) for k in range(6)]; [B(g, (x, .235, 0), (.05, .44, .5), CAM, METAL) for x in (-.24, .24)]; [B(g, (x, .45, 0), (.05, .02, .52), CAM, METAL) for x in (-.24, .24)]; B(g, (0, .33, .25), (.11, .13, .03), ALTIN, METAL); B(g, (0, .32, .268), (.018, .045, .006), KOYU)
BU = [a for a in MODEL if a not in ONCE]
KATILI = {'gv_korkuluk_adam', 'gv_defter_masa', 'gv_barikat', 'gv_yanan_ev', 'gv_kuyu', 'gv_kazik_sur', 'gv_tas_sur', 'gv_kale_salon', 'gv_talim_kukla'}
