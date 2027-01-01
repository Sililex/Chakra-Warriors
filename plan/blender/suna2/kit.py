"""Sunagakure 2 bina kiti: her bina TEK ag, butun sehir ORTAK 4 malzeme (siva, cati, beton, parca). Ayni tarif hem saglam hem yikik hali kurar:
yikik=True iken yikim alani (kal(x,y,z)) duvar / doseme / sacak hucrelerini siler, kirik kenar kalinlik kazanir, dibe moloz yigilir.
Orijin: on yuz ortasi zemin, on = -Y, 1 birim = 1 m."""
import bpy, math, random, os
from mathutils import Vector as V, Matrix, noise
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex')
SIVA, KAYA, BETON, PARCA, BEZM = range(5)   # BEZM: parca atlasi, ruzgarda sallanan bez (kose rengi alfa = 1 - salinim)
CATI = KAYA
OLC = (9., 24., 6., 1., 1.)
CAM, ISIK, AHSAP, METAL, KAPI, MUHUR, TABELA, BEZ, MOLOZ, TUGLA, KARA, BOYA, FENER, RUZGAR, IZGARA, DUZ = range(16)
PANJUR = AHSAP


def h(x):
    return tuple((int(x[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5))


def kat_renk(c, k):
    return tuple(x * k for x in c)


KIR, KIR2, KREM, KAHVE, BOZ, GRI = h('#d3b987'), h('#c4a878'), h('#dfcba2'), h('#c39468'), h('#b8a17c'), h('#b9ad98')
CATIK, CATIT, CATIB = h('#c9a874'), h('#b9956a'), h('#a5825e')
KIRM, KIRMK = h('#c04a42'), h('#9c3a36')   # gunes solugu kirmizi bez
AHS, AHSK, BORU, BORUK, CERCEVE = h('#93704f'), h('#5d4a42'), h('#827b7b'), h('#6d6163'), h('#6b5444')
CATIZ = h('#d9c397')   # duz cati yuzeyi: gunes yemis ten rengi beton
_M = None


def malzemeler():
    global _M
    if _M:
        return _M
    _M = []
    for ad, mad in (('siva', 'siva'), ('kaya', 'kaya'), ('beton', 'beton'), ('parca', 'parca'), ('parca', 'bez')):
        m = bpy.data.materials.new('S2_' + mad); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(TEX, ad + '.png'), check_existing=True)
        c = nt.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'Col'
        x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1
        nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(c.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = .9; b.inputs['Specular IOR Level'].default_value = .15
        _M.append(m)
    return _M


class Ag:
    def __init__(s, tohum=1, yikik=False, yon=None, H=10, R=6, merkez=(0, 0), uzak=False):
        s.incel = 0.; s.kati = False; s.uzak = uzak; s.kapi = None   # uzak: hafif uzak model (carpisma da ondan); kapi: ana kapi konumu
        s.v = []; s.f = []; s.uv = []; s.m = []; s.c = []; s.r = random.Random(tohum); s.yikik = yikik; s.H = H; s.R = R; s.o = merkez; s.t = tohum
        a = s.r.uniform(0, 6.28) if yon is None else yon
        s.yon = (math.cos(a), math.sin(a)); s.ou, s.ov = s.r.random() * 5, s.r.random() * 5

    # yikim alani: secilen yonden cokmus kose + gurultulu kirik cizgi
    def esik(s, x, y):
        d = ((x - s.o[0]) * s.yon[0] + (y - s.o[1]) * s.yon[1]) / s.R; q = max(0, min(1, (d + .75) / 1.35)); q = q * q * (3 - 2 * q)
        return s.H * (1.02 - .94 * q) + noise.noise(V((x * .45 + s.t * 7, y * .45, 0))) * 2.2 + noise.noise(V((x * 1.7, y * 1.7, s.t))) * .7

    def kal(s, x, y, z):
        return (not s.yikik) or z < max(.7, s.esik(x, y))

    def is_(s, x, y, z):   # kirik cizgiye yakin is / toz
        return 1 if not s.yikik else max(.24, min(1, .24 + (s.esik(x, y) - z) / 4.0 + .22 * noise.noise(V((x * .8, y * .8, z * .8 + s.t)))))

    def yuz(s, P, m, uv, c, n=None):
        P = [V(p) for p in P]; nn = (P[1] - P[0]).cross(P[-1] - P[0])
        if n is not None and nn.dot(V(n)) < 0:
            P = P[::-1]; uv = list(uv)[::-1]; c = c[::-1] if isinstance(c, list) else c
        i = len(s.v); s.v += P; s.f.append(tuple(range(i, i + len(P)))); s.uv.append(uv); s.m.append(m); s.c.append(c if isinstance(c, list) else [c] * len(P))

    def at(s, i, u0=0, v0=0, u1=1, v1=1):   # atlas karesi (v yukari)
        e = .012; f = lambda u, v: ((i % 4 + e + (1 - 2 * e) * u) / 4, 1 - (i // 4 + 1 - e - (1 - 2 * e) * v) / 4)
        return [f(u0, v0), f(u1, v0), f(u1, v1), f(u0, v1)]

    def duz(s, P, m, c, n):   # duzlem izdusum uv
        n = V(n); ax = max(range(3), key=lambda i: abs(n[i])); k = [(1, 2), (0, 2), (0, 1)][ax]; o = OLC[m]
        s.yuz(P, m, [(p[k[0]] / o + s.ou, p[k[1]] / o + s.ov) for p in P], c, n)

    def kutu(s, ort, boy, m, c, at=None, R=None, alt=.8, bos=()):
        if s.uzak and (max(boy) < (.55 if s.kati else 1.25) or (s.kati and sorted(boy)[1] < .14)):
            return
        x, y, z = [b / 2 for b in boy]; o = V(ort); T = lambda p: o + (R @ V(p) if R else V(p))
        yz = (((0, -1, 0), ((-x, -y, -z), (x, -y, -z), (x, -y, z), (-x, -y, z))), ((0, 1, 0), ((x, y, -z), (-x, y, -z), (-x, y, z), (x, y, z))),
              ((-1, 0, 0), ((-x, y, -z), (-x, -y, -z), (-x, -y, z), (-x, y, z))), ((1, 0, 0), ((x, -y, -z), (x, y, -z), (x, y, z), (x, -y, z))),
              ((0, 0, 1), ((-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z))), ((0, 0, -1), ((-x, y, -z), (x, y, -z), (x, -y, -z), (-x, -y, -z))))
        for i, (n, Q) in enumerate(yz):
            if i in bos:
                continue
            P = [T(q) for q in Q]; N = (R @ V(n)) if R else V(n); k = (1, 1, .93, .93, 1.08, .6)[i]
            col = [tuple(a * k * (alt if q[2] < 0 else 1) for a in c) for q in Q]
            if m >= PARCA:
                s.yuz(P, m, s.at(DUZ if at is None else at), col, N)
            else:
                kk = [(0, 2), (0, 2), (1, 2), (1, 2), (0, 1), (0, 1)][i]
                s.yuz(P, m, [((q[kk[0]] + ort[0] + ort[1]) / OLC[m] + s.ou, (q[kk[1]] + ort[2]) / OLC[m] + s.ov) for q in Q], col, N)

    def boru(s, P, r, c=BORU, n=8, at=METAL, m=PARCA, r2=None, kapak=False):
        if s.uzak:
            if max(r, r2 or 0) < (.16 if s.kati else .24):
                return
            n = min(n, 10)
            if len(P) > 4 and (V(P[0]) - V(P[-1])).cross(V(P[1]) - V(P[0])).length < .01:
                P = [P[0], P[-1]] if not s.yikik else P
        P = [V(p) for p in P]; hal = []
        for i, p in enumerate(P):
            t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); u = V((0, 0, 1)) if abs(t.z) < .9 else V((1, 0, 0))
            a = t.cross(u).normalized(); b = a.cross(t); rr = r if r2 is None else r + (r2 - r) * i / (len(P) - 1)
            hal.append([p + (a * math.cos(q * 2 * math.pi / n) + b * math.sin(q * 2 * math.pi / n)) * rr for q in range(n)])
        for i in range(len(P) - 1):
            o = (P[i] + P[i + 1]) / 2
            if not s.kal(*o):
                continue
            for q in range(n):
                e = (q + 1) % n; Q = [hal[i][q], hal[i][e], hal[i + 1][e], hal[i + 1][q]]; nn = (Q[0] + Q[1] + Q[2] + Q[3]) / 4 - o
                if m >= PARCA:
                    s.yuz(Q, m, s.at(at, q / n, 0, (q + 1) / n, 1), c, nn)
                else:
                    L = 6.283 * r / OLC[m]; z0, z1 = P[i].z / OLC[m], P[i + 1].z / OLC[m]
                    s.yuz(Q, m, [(q / n * L + s.ou, z0), ((q + 1) / n * L + s.ou, z0), ((q + 1) / n * L + s.ou, z1), (q / n * L + s.ou, z1)], c, nn)
        if kapak:
            for hh, o, k, u in ((hal[0], P[0] - P[1], .8, P[0]), (hal[-1], P[-1] - P[-2], 1.08, P[-1])):
                if not s.kal(*u):
                    continue
                s.duz(hh, m if m != PARCA else BETON, kat_renk(c, k), o)

    def silindir(s, x, y, z0, z1, r, c, m=BETON, n=18, r2=None, kapak=True, cz=1):
        s.boru([(x, y, z0 + (z1 - z0) * i / cz) for i in range(cz + 1)], r, c, n, DUZ, m, r2, kapak)

    def demir(g, o, e):
        if g.uzak:
            return
        p = [o - e * .2]; d = V(e)
        for _ in range(3):
            d = (d + V((g.r.uniform(-.5, .5), g.r.uniform(-.5, .5), g.r.uniform(-.7, .3)))).normalized(); p.append(p[-1] + d * g.r.uniform(.2, .4))
        y = g.yikik; g.yikik = False; g.boru(p, .018, h('#6d4632'), 4); g.yikik = y


# ---------------------------------------------------------------- taban cizgileri (saat yonunun tersi)
def dik(w, d, y0=0, x=0):
    return [(x - w / 2, y0), (x + w / 2, y0), (x + w / 2, y0 + d), (x - w / 2, y0 + d)]


def daire(r, n=20, y0=0, x=0, yb=None):
    return [(x + r * math.sin(a), (y0 + r if yb is None else yb) - r * math.cos(a)) for a in ((i + .5) * 2 * math.pi / n for i in range(n))]


def yuvdik(w, d, r, y0=0, n=5, x=0):
    P = []
    for cx, cy, a0 in ((w / 2 - r, y0 + r, -90), (w / 2 - r, y0 + d - r, 0), (-w / 2 + r, y0 + d - r, 90), (-w / 2 + r, y0 + r, 180)):
        P += [(x + cx + r * math.cos(math.radians(a0 + 90 * i / n)), cy + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
    return P


def otele(P, d):   # disari (d>0)
    n = len(P); o = []
    for i in range(n):
        a, b, c = V(P[i - 1]), V(P[i]), V(P[(i + 1) % n]); u = (b - a).normalized(); w = (c - b).normalized()
        n1 = V((u.y, -u.x)); n2 = V((w.y, -w.x)); m = (n1 + n2).normalized(); o.append(tuple(b + m * d / max(.35, m.dot(n1))))
    return o


def uzunluk(P):
    L = [0]
    for i in range(len(P)):
        L.append(L[-1] + (V(P[(i + 1) % len(P)]) - V(P[i])).length)
    return L


def _bol(kes, ara):
    U = []
    for a, b in zip(kes, kes[1:]):
        if b - a < .02:
            continue
        k = max(1, round((b - a) / ara)); U += [a + (b - a) * i / k for i in range(k)]
    return U + [kes[-1]]


# ---------------------------------------------------------------- duvar: cevre boyunca izgara, pencere gercek bosluk
def duvar(g, P, z0, z1, c, pen=(), m=SIVA, t=.28, alt=.72, ust=.80):
    """pen: (cevre konumu u orta, z alt, en, boy, tur) tur: cam / kapi / dukkan / panjur"""
    L = uzunluk(P); T = L[-1]; I = otele(P, -t); n = len(P); pen = [(u % T, z, w, b, k) for u, z, w, b, k in pen]; ALL = pen
    if g.uzak and not g.yikik:
        pen = []   # uzak model: bosluk yok, pencere duvarin onunde tek yuz
    U = _bol(sorted({round(x, 3) for x in L} | {round(x, 3) for u, z, w, b, k in pen for x in (u - w / 2, u + w / 2) if 0 <= x <= T}), .62 if g.yikik and not g.uzak else 1.5 if g.yikik else 99.)
    ek = [] if g.yikik or g.uzak or z1 - z0 < 1.2 else [z0 + .5, z1 - .45]
    Z = _bol(sorted({round(x, 3) for x in [z0, z1] + ek} | {round(x, 3) for u, z, w, b, k in pen for x in (z, z + b)}), .55 if g.yikik and not g.uzak else 1.3 if g.yikik else 99. if g.uzak else 1.6)

    def nok(u, ic):
        u = min(max(u, 0), T - 1e-5); i = max(j for j in range(n) if L[j] <= u + 1e-6); f = (u - L[i]) / max(1e-6, L[i + 1] - L[i]); Q = I if ic else P
        a, b = Q[i], Q[(i + 1) % n]; return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
    po = [nok(u, 0) for u in U]; pi = [nok(u, 1) for u in U]; po[-1] = po[0]; pi[-1] = pi[0]; nu, nz = len(U) - 1, len(Z) - 1; D = {}
    for i in range(nu):
        um = (U[i] + U[i + 1]) / 2; x, y = (po[i][0] + po[i + 1][0]) / 2, (po[i][1] + po[i + 1][1]) / 2
        for j in range(nz):
            zm = (Z[j] + Z[j + 1]) / 2
            D[i, j] = 0 if not g.kal(x, y, zm) else 2 if any(abs(um - u) < w / 2 and z < zm < z + b for u, z, w, b, k in pen) else 1
    al = lambda i, j: D.get((i % nu, j), -1); KK = {}

    def K(i, j):   # kirik kenar koseleri oynar; pencere koseleri sabit
        i %= nu
        if (i, j) not in KK:
            k = [al(i - 1, j - 1), al(i, j - 1), al(i - 1, j), al(i, j)]; du = dz = 0
            if g.yikik and 0 in k and 2 not in k:
                du = g.r.uniform(-.2, .2); dz = g.r.uniform(-.24, .24) if j else 0
            a, b = po[(i - 1) % nu], po[(i + 1) % nu]; tx, ty = b[0] - a[0], b[1] - a[1]; l = math.hypot(tx, ty) or 1
            e = lambda p: V((p[0] + tx / l * du, p[1] + ty / l * du, Z[j] + dz)); KK[i, j] = (e(po[i]), e(pi[i]), du)
        return KK[i, j]

    def ren(p):
        k = min(1, alt + (1 - alt) * (p.z - z0) / .9); k *= ust + (1 - ust) * max(0, min(1, (z1 - p.z) / .55))
        k *= .94 + .12 * noise.noise(V((p.x * .2 + g.t, p.y * .2, p.z * .25))); return kat_renk(c, k * g.is_(p.x, p.y, p.z))
    o = OLC[m]
    for i in range(nu):
        for j in range(nz):
            if D[i, j] != 1:
                continue
            a, b, cc, d = K(i, j), K(i + 1, j), K(i + 1, j + 1), K(i, j + 1); Q = [a[0], b[0], cc[0], d[0]]
            uv = [((u + q[2]) / o + g.ou, q[0].z / o + g.ov) for u, q in ((U[i], a), (U[i + 1], b), (U[i + 1], cc), (U[i], d))]
            dis = Q[0] + Q[1] - a[1] - b[1]; dis.z = 0
            g.yuz(Q, m, uv, [ren(p) for p in Q], dis)
            if g.yikik:
                g.yuz([a[1], b[1], cc[1], d[1]], m, uv, [kat_renk(ren(p), .62) for p in Q], -dis)
            ce = (Q[0] + Q[1] + Q[2] + Q[3] + a[1] + b[1] + cc[1] + d[1]) / 8
            for kom, (p, q) in ((al(i - 1, j), (a, d)), (al(i + 1, j), (b, cc)), (al(i, j - 1) if j else 1, (a, b)), (al(i, j + 1) if j < nz - 1 else (0 if g.yikik else 1), (d, cc))):
                if kom in (1, -1):
                    continue
                R = [p[0], q[0], q[1], p[1]]; ez = (R[0] + R[1] + R[2] + R[3]) / 4
                if kom == 0:
                    g.yuz(R, PARCA, g.at(TUGLA if (i + j) % 3 else MOLOZ, 0, 0, .25, .12), (.62, .58, .54), ez - ce)
                else:
                    if not g.yikik:
                        R = [p[0], q[0], q[0].lerp(q[1], .8), p[0].lerp(p[1], .8)]
                    g.yuz(R, m, [(0, 0), (.1, 0), (.1, .05), (0, .05)], kat_renk(c, .7), ez - ce)
    for u, z, w, b, k in ALL:
        x, y = nok(u, 0); a1, a2 = V(nok(u - w / 2, 0)), V(nok(u + w / 2, 0)); tg = (a2 - a1).normalized(); no = V((tg.y, -tg.x))
        M = Matrix(((tg.x, -no.x, 0), (tg.y, -no.y, 0), (0, 0, 1)))
        if g.kal(x, y, z + b * .5):
            pencere(g, V(((a1.x + a2.x) / 2, (a1.y + a2.y) / 2, z + b / 2)), M, (a2 - a1).length, b, k)


def pencere(g, o, M, w, b, k):
    q = lambda a, d, e: o + M @ V((a, d, e)); on = -(M @ V((0, 1, 0))); D = lambda d, at, c, kk=1.: g.yuz([q(-w / 2 * kk, d, -b / 2 * kk), q(w / 2 * kk, d, -b / 2 * kk), q(w / 2 * kk, d, b / 2 * kk), q(-w / 2 * kk, d, b / 2 * kk)], PARCA, g.at(at), c, on)
    if g.uzak:
        if not g.yikik:
            D(-.04, {'kapi': KAPI, 'dukkan': KARA}.get(k, CAM), (1, 1, 1) if k != 'dukkan' else (1.6, 1.5, 1.4))
        return
    y = g.yikik
    if k == 'kapi':
        for p, s in (((0, -.04, b / 2 + .1), (w + .5, .2, .2)), ((-w / 2 - .09, -.02, 0), (.18, .16, b)), ((w / 2 + .09, -.02, 0), (.18, .16, b))):
            g.kutu(q(*p), s, PARCA, AHSK, AHSAP, M, bos=(1,))
        g.kutu(q(0, -.34, -b / 2 - .2), (w + .6, .6, .3), BETON, GRI, R=M)
        if not (y and g.r.random() < .5):
            D(.12, KAPI, (1, 1, 1))
        return
    if k == 'dukkan':
        D(1.1, KARA, (1.7, 1.6, 1.5)); g.kutu(q(0, .25, -b / 2 + .45), (w * .96, .5, .9), PARCA, AHS, AHSAP, M); g.kutu(q(0, .2, -b / 2 + .93), (w, .7, .06), PARCA, kat_renk(AHS, 1.15), AHSAP, M); g.kutu(q(0, -.03, b / 2 + .06), (w + .4, .2, .2), PARCA, AHSK, AHSAP, M)
        return
    if not y or g.r.random() < .3:
        D(.2, CAM, (1, 1, 1), 1.06)
    if k == 'cikinti':   # ustunde ince lento
        g.kutu(q(0, -.05, b / 2 + .07), (w + .24, .16, .12), BETON, GRI, R=M, bos=(1,))


# ---------------------------------------------------------------- sacak (egik sac etek), duz cati, doseme
def sacak(g, P, z, c=CATIK, gen=1.0, dus=.45, kal=.10, ic=.02):
    A = otele(P, -ic); L = uzunluk(P); n = len(P); B = otele(P, gen); al = V((0, 0, kal))
    for i in range(n):
        e = (i + 1) % n; le = L[i + 1] - L[i]; k = max(1, round(le / (.8 if g.yikik else 1.6))) if not g.uzak else max(1, round(le / 1.6)) if g.yikik else 1
        lp = lambda Q, f: V((Q[i][0] + (Q[e][0] - Q[i][0]) * f, Q[i][1] + (Q[e][1] - Q[i][1]) * f))
        sg = lambda q: .05 * noise.noise(V((q.x * .5, q.y * .5, z + g.t)))
        for j in range(k):
            f0, f1 = j / k, (j + 1) / k; a, b, cc, d = lp(A, f0), lp(A, f1), lp(B, f1), lp(B, f0); mx = (a + b) / 2
            if not g.kal(mx.x, mx.y, z + .35) or (g.yikik and g.r.random() < .12):
                continue
            T = [V((d.x, d.y, z - dus + sg(d))), V((cc.x, cc.y, z - dus + sg(cc))), V((b.x, b.y, z)), V((a.x, a.y, z))]
            u0, u1 = (L[i] + le * f0) / 4 + g.ou, (L[i] + le * f1) / 4 + g.ou; w = math.hypot(gen, dus) / 4; k1 = g.is_(mx.x, mx.y, z)
            no = (T[1] - T[0]).cross(T[3] - T[0]); no = no if no.z > 0 else -no
            g.yuz(T, CATI, [(u0, 0), (u1, 0), (u1, w), (u0, w)], [kat_renk(c, k1 * q) for q in (1.06, 1.06, .86, .86)], no)
            W = [p - al for p in T]
            g.yuz([W[0], W[1], T[1], T[0]], PARCA, g.at(BOYA, 0, 0, 1, .2), kat_renk(c, .72 * k1), V((d.x - a.x, d.y - a.y, 0)))
            g.yuz(W, PARCA, g.at(AHSAP), kat_renk(AHSK, .55), -no)


def doseme(g, P, z, c=GRI, kal=.22, m=BETON):
    if not g.yikik:
        g.duz([(x, y, z) for x, y in P], m, c, (0, 0, 1)); return
    xs = [p[0] for p in P]; ys = [p[1] for p in P]; x0, y0 = min(xs), min(ys); a = 1.7 if g.uzak else .8
    nx, ny = int((max(xs) - x0) / a) + 1, int((max(ys) - y0) / a) + 1; dx, dy = (max(xs) - x0) / nx, (max(ys) - y0) / ny

    def ici(x, y):
        s = False
        for i in range(len(P)):
            (x1, y1), (x2, y2) = P[i - 1], P[i]
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                s = not s
        return s
    D = {(i, j) for i in range(nx) for j in range(ny) for X, Y in [(x0 + dx * (i + .5), y0 + dy * (j + .5))] if ici(X, Y) and g.kal(X, Y, z + .5)}; J = {}

    def k(i, j):
        if (i, j) not in J:
            e = len({(i, j), (i - 1, j), (i, j - 1), (i - 1, j - 1)} & D) < 4; u = g.r.uniform
            J[i, j] = V((x0 + dx * i + (u(-.25, .25) if e else 0), y0 + dy * j + (u(-.25, .25) if e else 0), z - (u(0, .18) if e else 0)))
        return J[i, j]
    al = V((0, 0, -kal))
    for i, j in sorted(D):
        Q = [k(i, j), k(i + 1, j), k(i + 1, j + 1), k(i, j + 1)]; ce = (Q[0] + Q[1] + Q[2] + Q[3]) / 4
        g.duz(Q, m, kat_renk(c, g.is_(ce.x, ce.y, z)), (0, 0, 1)); g.duz([q + al for q in Q], m, kat_renk(c, .5), (0, 0, -1))
        for kom, (p, q) in (((i - 1, j), (0, 3)), ((i + 1, j), (1, 2)), ((i, j - 1), (0, 1)), ((i, j + 1), (3, 2))):
            if kom not in D:
                o = (Q[p] + Q[q]) / 2; g.yuz([Q[p], Q[q], Q[q] + al, Q[p] + al], PARCA, g.at(MOLOZ, 0, 0, .5, .15), (.36, .33, .29), o - ce)
                if z > 1 and g.r.random() < .35:
                    g.demir(o + al * .5, (o - ce).normalized())


def korkuluk(g, P, z, c, b=.6, t=.22):
    duvar(g, P, z, z + b, c, t=t, alt=.9, ust=.95)
    if g.yikik:
        return
    I = otele(P, -t); B = otele(P, .07); C = otele(P, -t - .05); n = len(P); cc = kat_renk(GRI, 1.04)
    for i in range(n):
        e = (i + 1) % n; no = (B[i][0] + B[e][0] - P[i][0] - P[e][0], B[i][1] + B[e][1] - P[i][1] - P[e][1], 0)
        g.duz([(*I[i], z), (*I[e], z), (*I[e], z + b), (*I[i], z + b)], SIVA, kat_renk(c, .8), (-no[0], -no[1], 0))
        g.duz([(*B[i], z + b + .1), (*B[e], z + b + .1), (*C[e], z + b + .1), (*C[i], z + b + .1)], BETON, cc, (0, 0, 1))
        g.duz([(*B[i], z + b - .03), (*B[e], z + b - .03), (*B[e], z + b + .1), (*B[i], z + b + .1)], BETON, kat_renk(cc, .8), no)


def cerceve(P, n, w, b, z, tur='cam', kenarlar=None, pay=.9):
    """kenar basina n pencere; cokgende cevreye esit aralik"""
    L = uzunluk(P); o = []
    if len(P) > 4:
        return [(L[-1] * (i + .5) / n, z, w, b, tur) for i in range(n)]
    for i in range(4):
        if kenarlar is not None and i not in kenarlar:
            continue
        le = L[i + 1] - L[i] - 2 * pay; k = n if isinstance(n, int) else n[i]
        o += [(L[i] + pay + le * (j + .5) / k, z, w, b, tur) for j in range(k)]
    return o


# ---------------------------------------------------------------- tank, boru, cati esyasi
def tank(g, x, y, z, r, b, c=GRI, n=20, ayak=.0):
    y_ = g.yikik
    if not g.kal(x, y, z + .6):   # devrilmis: yikilan yonde yere dusmus
        a = math.atan2(g.yon[1], g.yon[0]); R = min(r, 2.2); o = V((g.o[0] + g.yon[0] * g.R * 1.05, g.o[1] + g.yon[1] * g.R * 1.05, R * .7)); e = V((-math.sin(a + .5), math.cos(a + .5), .14))
        g.yikik = False; g.boru([o - e * b * .4, o, o + e * b * .4], R, kat_renk(c, .8), n, DUZ, BETON, None, True); g.yikik = y_; return
    g.yikik = False; z1 = z + ayak
    g.silindir(x, y, z1, z1 + b, r, c, n=n, cz=2); g.silindir(x, y, z1 + b - .16, z1 + b + .06, r + .07, kat_renk(c, 1.05), n=n); g.silindir(x, y, z1 + b * .5, z1 + b * .5 + .10, r + .04, kat_renk(c, .8), n=n, kapak=False)
    if ayak:
        for q in range(4):
            a = q * 1.571 + .78; g.boru([(x + math.cos(a) * r * .75, y + math.sin(a) * r * .75, z), (x + math.cos(a) * r * .75, y + math.sin(a) * r * .75, z1)], .07, BORU, 6)
    g.yikik = y_


def kure(g, x, y, z, r, c=GRI, n=22, m=12):
    if not g.kal(x, y, z - r):
        z = r * .72; x = g.o[0] + g.yon[0] * (g.R + .6); y = g.o[1] + g.yon[1] * (g.R + .6)
    P = lambda i, j: V((x + r * math.sin(math.pi * j / m) * math.cos(2 * math.pi * i / n), y + r * math.sin(math.pi * j / m) * math.sin(2 * math.pi * i / n), z - r * math.cos(math.pi * j / m)))
    for j in range(m):
        for i in range(n):
            Q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]; u = [((i + a) / n * r * 1.047 + g.ou, (j + b) / m * r * .52) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
            if j == 0:
                Q, u = Q[1:], u[1:]
            elif j == m - 1:
                Q, u = Q[:3], u[:3]
            g.yuz(Q, BETON, u, [kat_renk(c, .62 + .4 * (p.z - z + r) / (2 * r)) for p in Q], sum(Q, V((0, 0, 0))) / len(Q) - V((x, y, z)))
    y_ = g.yikik; g.yikik = False
    g.boru([(x + (r + .02) * math.cos(i * math.pi / 14), y + (r + .02) * math.sin(i * math.pi / 14), z + .12) for i in range(29)], .07, kat_renk(c, .7), 6); g.silindir(x, y, z + r - .1, z + r + .25, .45, CATIT, n=10); g.yikik = y_


def catiesya(g, P, z, n=4):
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    for i in range(n):
        x = g.r.uniform(min(xs) + 1.2, max(xs) - 1.2); y = g.r.uniform(min(ys) + 1.2, max(ys) - 1.2); k = (i + g.t) % 4
        if not g.kal(x, y, z + .5):
            continue
        if k == 0 and g.t % 2:   # cardak: 4 dikme + citali ust
            for a in (-.9, .9):
                for b in (-.7, .7):
                    g.kutu((x + a, y + b, z + 1.05), (.1, .1, 2.1), PARCA, AHSK, AHSAP)
            for i in range(6):
                g.kutu((x, y - .8 + i * .32, z + 2.14), (2.3, .1, .08), PARCA, AHS, AHSAP)
        elif k == 0:   # dam bahcesi: tahta kasalar
            for i in range(2):
                g.kutu((x, y - .5 + i, z + .2), (1.8, .6, .4), PARCA, AHS, AHSAP); g.kutu((x, y - .5 + i, z + .45), (1.6, .42, .22), PARCA, h('#6f9a3f'), DUZ)
        elif k == 1:
            g.kutu((x, y, z + .4), (1., .6, .8), PARCA, h('#c7c9c2'), IZGARA)
        elif k == 2:
            g.boru([(x, y, z), (x, y, z + 1.1), (x + .35, y, z + 1.25)], .13, BORU, 8)
        else:
            g.kutu((x, y, z + .7), (1.3, 1.3, 1.4), SIVA, KIR2); g.kutu((x, y, z + 1.45), (1.5, 1.5, .1), CATI, CATIB)


def yuruyen_boru(g, x, y, z0, z1, r=.13, c=BORU, yon=(0, -1)):
    a = (x + yon[0] * .22, y + yon[1] * .22); g.boru([(*a, z0), (*a, (z0 + z1) / 2), (*a, z1), (x - yon[0] * .2, y - yon[1] * .2, z1 + .25)], r, c, 8)
    for z in (z0 + .8, (z0 + z1) / 2, z1 - .5):
        if g.kal(x, y, z):
            g.kutu((x + yon[0] * .12, y + yon[1] * .12, z), (.36, .36, .10), PARCA, kat_renk(c, .7), METAL)


def tabela(g, x, y, z, w, b, c, yazi=0):   # yatay: 4 satirlik levha karesi; dikey (b > w): 4 sutunluk
    if g.kal(x, y, z):
        if not g.uzak:
            g.kutu((x, y - .12, z), (w, .12, b), PARCA, c, DUZ)
        v = 3 - yazi % 4; Y = y - .19; uv = g.at(ISIK, (yazi % 4) / 4 + .004, 0, (yazi % 4 + 1) / 4 - .004, 1) if b > w else g.at(TABELA, 0, v / 4 + .004, 1, (v + 1) / 4 - .004)
        g.yuz([(x - w / 2, Y, z - b / 2), (x + w / 2, Y, z - b / 2), (x + w / 2, Y, z + b / 2), (x - w / 2, Y, z + b / 2)], PARCA, uv, c, (0, -1, 0))


def fener(g, x, y, z, r=.2, c=h('#c83a2c')):
    if g.uzak or not g.kal(x, y, z):
        return
    k = r / .2; pr = ((-.26, .10), (-.18, .19), (0, .22), (.18, .19), (.26, .10)); y_ = g.yikik; g.yikik = False
    for (a, ra), (b, rb) in zip(pr, pr[1:]):
        g.boru([(x, y, z + a * k), (x, y, z + b * k)], ra * k, c, 8, FENER, PARCA, rb * k)
    g.boru([(x, y, z + .26 * k), (x, y, z + .5 * k)], .07 * k, AHSK, 6); g.yikik = y_


# ---------------------------------------------------------------- Suna govdeleri
def agiz(g, bos, kes, c, m=SIVA):
    """halka yapının giriş ağzı: tribünün bütün kesiti (r, z) iki yanda tek duvarla kapanır (basamak basamak kapak altı boş kalıyordu: oyuncu tribünün içine giriyordu)"""
    for a, t in ((bos[0], 1), (bos[1], -1)):
        d = V((math.sin(a), -math.cos(a), 0)); nn = V((math.cos(a), math.sin(a), 0)) * t
        for (r0, a0, b0), (r1, a1, b1) in zip(kes, kes[1:]):   # kes: (r, alt z, üst z) dilimleri; dışbükey parçalar
            P = [V((0, 0, q[1])) + d * q[0] for q in ((r0, a0), (r1, a1), (r1, b1), (r0, b0))]; P = [p for i, p in enumerate(P) if (p - P[i - 1]).length > 1e-4]
            if len(P) > 2 and r1 - r0 + abs(b1 - a1) > .01: g.duz(P, m, c, nn)


def tribun(R0, k0, h0, z0, dz, z, dis):
    """tribün kesiti: iç duvar R0..R0+k0 (h0), 6 kademe (2.1 m; z0, dz), üstü z; dis = dış duvarın (r, üst z) noktaları"""
    K = [(R0, 0, h0), (R0 + k0, 0, h0)]
    for k in range(6): r = R0 + k0 + k * 2.1; K += [(r, 0, z0 + (k + 1) * dz), (r + 2.1, 0, z0 + (k + 1) * dz)]
    return K + [(r_, 0, z_) for r_, z_ in dis]


def don(g, x, y, prof, c, n=20, m=SIVA, alt=.82, ic=False, bos=None, kapak=True):
    """profil (r, z) dondurmesi: kubbe, omuz, cikinti bant. Yikikta hucre hucre silinir, ic yuzu de gorunur."""
    if g.uzak and not g.kati:
        n = max(8, int(n * .6))
    if bos and kapak:   # bos = (a0, a1): halkada aciklik (merdiven basi), uclari kapali
        for a, t in ((bos[0], 1), (bos[1], -1)):
            d = V((math.sin(a), -math.cos(a), 0)); g.duz([V((x, y, q[1])) + d * q[0] for q in prof], m, c, V((math.cos(a), math.sin(a), 0)) * t)
    z0, z1 = prof[0][1], prof[-1][1]; P = lambda i, j: V((x + prof[j][0] * math.sin(2 * math.pi * i / n), y - prof[j][0] * math.cos(2 * math.pi * i / n), prof[j][1])); R = max(p[0] for p in prof)
    S = [0]
    for a, b in zip(prof, prof[1:]):
        S.append(S[-1] + math.hypot(a[0] - b[0], a[1] - b[1]))
    for j in range(len(prof) - 1):
        for i in range(n):
            Q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]; ce = sum(Q, V((0, 0, 0))) / 4
            if not g.kal(ce.x, ce.y, ce.z) or (bos and 0 < (2 * math.pi * (i + .5) / n - bos[0]) % (2 * math.pi) < bos[1] - bos[0]):
                continue
            uv = [((i + a) / n * 6.283 * R / OLC[m] + g.ou, (prof[0][1] + S[j + b]) / OLC[m] + g.ov) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
            if prof[j + 1][0] < .01:
                Q, uv = Q[:3], uv[:3]
            if prof[j][0] < .01:
                Q, uv = [Q[0], Q[2], Q[3]], [uv[0], uv[2], uv[3]]
            dn = V((ce.x - x, ce.y - y, 0)); dn = dn.normalized() if dn.length > 1e-4 else V((0, 0, 1)); drr, dzz = prof[j + 1][0] - prof[j][0], prof[j + 1][1] - prof[j][1]; N = dn * dzz - V((0, 0, drr)); N = N if N.length > 1e-6 else V((0, 0, 1))
            col = [kat_renk(c, g.is_(*p) * (alt + (1 - alt) * min(1, (p.z - z0 + .01) / max(.8, (z1 - z0) * .5))) * (.95 + .1 * noise.noise(p * .3 + V((g.t, 0, 0))))) for p in Q]
            g.yuz(Q, m, uv, col, N)
            if g.yikik or ic:
                o = [p - N.normalized() * .25 for p in Q]; g.yuz(o, m, uv, [kat_renk(q, .5) for q in col], -N)
                if g.yikik:   # kalinlik kenari
                    for a, b, di, dj in ((0, 1, 0, -1), (1, 2, 1, 0), (2, 3, 0, 1), (3, 0, -1, 0)):
                        if len(Q) < 4 or not 0 <= j + dj < len(prof) - 1:
                            continue
                        e = sum([P(i + di, j + dj), P(i + di + 1, j + dj), P(i + di + 1, j + dj + 1), P(i + di, j + dj + 1)], V((0, 0, 0))) / 4
                        if not g.kal(*e):
                            g.yuz([Q[a], Q[b], o[b], o[a]], PARCA, g.at(TUGLA, 0, 0, .4, .15), (.7, .64, .56), (Q[a] + Q[b]) / 2 - ce)


def kubbe(g, x, y, z, r, b, c, n=20, m=6):
    don(g, x, y, [(r * math.cos(math.pi / 2 * j / m) if j < m else 0., z + b * math.sin(math.pi / 2 * j / m)) for j in range(m + 1)], c, n, alt=.94)


def omuz(g, x, y, z, r, r2, b, c, n=20, m=4):   # siskin omuz: r'den r2'ye yumusak daralma
    don(g, x, y, [(r2 + (r - r2) * math.cos(math.pi / 2 * j / m), z + b * math.sin(math.pi / 2 * j / m)) for j in range(m + 1)], c, n, alt=.96)


def bant(g, x, y, z, r, b=.45, c=GRI, tasma=.35, n=20, ic=.4):   # govdeyi saran cikintili halka
    don(g, x, y, [(r - .05, z - tasma * .7), (r + tasma, z), (r + tasma, z + b), (r - ic, z + b + .04)], c, n, BETON, 1.)


def halka_yol(g, x, y, z, r, en=1.5, c=GRI, n=24, kork=False, atla=(), bos=None):   # yurunebilir cevre balkon (kopruler buraya baglanir)
    don(g, x, y, [(r - .05, z - 1.1), (r + en * .55, z - .42), (r + en, z - .3), (r + en, z), (r - .1, z)], c, n, BETON, .9, bos=bos)
    if kork and not g.uzak:
        for i in range(n):
            a = 2 * math.pi * (i + .5) / n; b = a + 2 * math.pi / n
            if any(abs((a - q + math.pi) % (2 * math.pi) - math.pi) < w for q, w in atla):
                continue
            p, q = [V((x + (r + en - .1) * math.sin(t), y - (r + en - .1) * math.cos(t), z)) for t in (a, b)]
            if not g.kal(*p) or not g.kal(*q):
                continue
            g.kutu(p + V((0, 0, .45)), (.09, .09, .95), PARCA, AHSK, AHSAP)
            if not any(abs((b - t + math.pi) % (2 * math.pi) - math.pi) < w for t, w in atla):
                [g.boru([p + V((0, 0, e)), q + V((0, 0, e))], .035, AHSK, 4, AHSAP) for e in (.5, .9)]


def bez(g, P, Q, c, at=BEZ, n=4, sark=.25, alfa=(0, 1), iki=True, uv=(0, 0, 1, 1), m=3):
    """P (iki ust nokta) -> Q (iki alt/uzak nokta) gerilmis bez; alfa: ustte / altta salinim"""
    if g.kati:
        return
    P, Q = [V(p) for p in P], [V(q) for q in Q]; n, m = (2, 1) if g.uzak else (n, m)
    f = lambda i, j: P[0].lerp(P[1], i / n).lerp(Q[0].lerp(Q[1], i / n), j / m) - V((0, 0, sark * math.sin(math.pi * j / m))) ; N = (P[1] - P[0]).cross(Q[0] - P[0]); N = N if N.z > 0 or (abs(N.z) < 1e-3 and N.y < 0) else -N; u0, v0, u1, v1 = uv
    for i in range(n):
        for j in range(m):
            R = [f(i, j + 1), f(i + 1, j + 1), f(i + 1, j), f(i, j)]; al = [1 - (alfa[0] + (alfa[1] - alfa[0]) * t) for t in ((j + 1) / m, (j + 1) / m, j / m, j / m)]; U = g.at(at, u0 + (u1 - u0) * i / n, v1 - (v1 - v0) * (j + 1) / m, u0 + (u1 - u0) * (i + 1) / n, v1 - (v1 - v0) * j / m); k = g.r.uniform(.94, 1.04) if at == BEZ else 1
            g.yuz(R, BEZM, U, [(*kat_renk(c, k), a) for a in al], N)


def tente(g, x, y, z, w, d, c=KIRM, dus=.7, yon=0., ayak=True):
    """duvardan one uzanan kirmizi golgelik: 2 dikme, sarkan bez, on sacak"""
    if g.yikik and not g.kal(x, y, z * .6):
        return
    R = Matrix.Rotation(yon, 3, 'Z'); o = V((x, y, 0)); T = lambda a, b, e: o + R @ V((a, b, e)); yr = g.yikik and g.r.random() < .5; e1 = .25 if yr else z - dus
    if g.kati and not g.yikik:
        g.duz([T(-w / 2, 0, z - .1), T(w / 2, 0, z - .1), T(w / 2, -d, z - dus), T(-w / 2, -d, z - dus)], BETON, c, (0, 0, 1))
    bez(g, [T(-w / 2, 0, z), T(w / 2, 0, z)], [T(-w / 2, -d, z - dus), T(w / 2, -d, e1)], c, n=max(3, int(w / .8)), sark=.28, alfa=(0, .35)); bez(g, [T(-w / 2, -d, z - dus), T(w / 2, -d, e1)], [T(-w / 2, -d - .03, z - dus - .38), T(w / 2, -d - .03, e1 - .25)], kat_renk(c, .85), n=max(3, int(w / .8)), sark=0, alfa=(.35, .9), m=1)
    for s in (-1, 1):
        if ayak and not (yr and s > 0):
            g.boru([T(s * w / 2, -d + .04, 0), T(s * w / 2, -d + .04, z - dus + .12)], .06, AHSK, 6, AHSAP)
        g.boru([T(s * w / 2, -d + .04, (z - dus) if s < 0 else e1), T(s * w / 2, 0, z)], .035, AHSK, 4, AHSAP)
    g.boru([T(-w / 2 - .1, -d + .04, z - dus), T(w / 2 + .1, -d + .04, e1)], .04, AHSK, 5, AHSAP)


def sancak(g, x, y, z, w, b, c=KIRM, yazi=RUZGAR, yon=0., uc=.0):
    """duvara asili yazili sancak: ust cita, yazi karesi ortada; (x, y, z) ust orta"""
    if not g.kal(x, y, z - b * .4):
        return
    R = Matrix.Rotation(yon, 3, 'Z'); T = lambda a, e, d=0.: V((x, y, z)) + R @ V((a, -.12 - d, e)); k = min(w * .92, b * .8); a0 = -(b - k) * .5; yir = g.yikik and g.r.random() < .5
    bez(g, [T(-w / 2, 0), T(w / 2, 0)], [T(-w / 2, -b * (.55 if yir else 1)), T(w / 2, -b)], c, n=4, m=6, sark=0, alfa=(0, 1))
    if yazi is not None and not yir:   # yazi ayni kumasla birlikte sallanir (ayni agirlik)
        uv = (0, 0, 1, 1) if yazi == RUZGAR else ((yazi % 10 % 2) / 2, 1 - (yazi % 10 // 2 + 1) / 2, (yazi % 10 % 2 + 1) / 2, 1 - (yazi % 10 // 2) / 2); t0, t1 = -a0 / b, (-a0 + k) / b
        bez(g, [T(-k / 2, a0, .025), T(k / 2, a0, .025)], [T(-k / 2, a0 - k, .025), T(k / 2, a0 - k, .025)], c, RUZGAR if yazi == RUZGAR else MUHUR, 4, 0, (t0, t1), False, uv, 5)
    g.boru([T(-w / 2 - .15, .02), T(w / 2 + .15, .02)], .05, AHSK, 6, AHSAP)
    if not g.uzak:
        [g.boru([T(s * (w / 2 + .05), .02), T(s * (w / 2 + .05), .02, -.25)], .03, BORUK, 4) for s in (-1, 1)]


def levha(g, x, y, z, w, kod, c=KREM, yon=0.):   # duvara gomulu yazili pano: kod RUZGAR ya da 0..3 (医 学 傀 砂)
    if not g.kal(x, y, z):
        return
    R = Matrix.Rotation(yon, 3, 'Z'); T = lambda a, d, e: V((x, y, z)) + R @ V((a, d, e)); uv = g.at(RUZGAR) if kod == RUZGAR else g.at(MUHUR, (kod % 2) / 2 + .01, 1 - (kod // 2 + 1) / 2 + .01, (kod % 2 + 1) / 2 - .01, 1 - (kod // 2) / 2 - .01)
    g.kutu(T(0, -.02, 0), (w * 1.14, .3, w * 1.14), BETON, kat_renk(c, .72), R=R); g.yuz([T(-w / 2, -.2, -w / 2), T(w / 2, -.2, -w / 2), T(w / 2, -.2, w / 2), T(-w / 2, -.2, w / 2)], PARCA, uv, c, R @ V((0, -1, 0)))


def sutank(g, x, y, z, r=.75, b=1.3, ayak=1.4):   # ayakli kucuk metal tank (az kullan)
    if not g.kal(x, y, z + ayak + b):
        return
    y_ = g.yikik; g.yikik = False
    g.silindir(x, y, z + ayak, z + ayak + b, r, h('#b4aea6'), PARCA, 12); g.boru([(x, y, z + ayak + b), (x, y, z + ayak + b + .28)], r * 1.08, h('#c7c0b4'), 12, METAL, PARCA, r * .25); g.silindir(x, y, z + ayak - .12, z + ayak, r + .25, AHSK, PARCA, 12)
    for i in range(4):
        a = i * 1.571 + .78; d = V((math.cos(a), math.sin(a), 0)) * r * .85; g.boru([V((x, y, z)) + d * 1.15, V((x, y, z + ayak)) + d], .07, AHSK, 5, AHSAP); e = V((math.cos(a + 1.571), math.sin(a + 1.571), 0)) * r * .95; g.boru([V((x, y, z + .2)) + d, V((x, y, z + ayak - .2)) + e], .035, AHSK, 4, AHSAP)
    g.yikik = y_


def cubuk_merdiven(g, x, y, z0, z1, yon=0.):   # duvara dayali dik ahsap merdiven
    R = Matrix.Rotation(yon, 3, 'Z'); T = lambda a, d, e: V((x, y, 0)) + R @ V((a, d, e))
    if g.kati and g.uzak and g.kal(x, y, z1 - .5):   # tirmanma: dik rampa
        g.duz([T(-.3, -.5, z0), T(.3, -.5, z0), T(.3, -.1, z1), T(-.3, -.1, z1)], BETON, AHS, R @ V((0, -1, .2)))
    if g.uzak or not g.kal(x, y, z1 - .5):
        return
    [g.boru([T(s * .24, -.22, z0), T(s * .24, -.12, z1 + .7)], .04, AHSK, 5, AHSAP) for s in (-1, 1)]; n = int((z1 - z0) / .4); [g.boru([T(-.24, -.22 + .1 * i / n, z0 + .4 * i + .2), T(.24, -.22 + .1 * i / n, z0 + .4 * i + .2)], .028, AHS, 4, AHSAP) for i in range(n + 1)]


def sarmal(g, x, y, r, z0, z1, a0, a1, en=1.15, c=GRI):   # govdeye sarilan tas basamaklar
    n = int((z1 - z0) / .34)
    for i in range(n):
        a = a0 + (a1 - a0) * (i + .5) / n; z = z0 + (z1 - z0) * (i + 1) / n; d = V((math.sin(a), -math.cos(a), 0)); p = V((x, y, 0)) + d * (r + en / 2 - .05)
        if g.kal(p.x, p.y, z):
            W = abs(a1 - a0) / n * (r + en) + .12; y_ = g.uzak; g.uzak = False; g.kutu(p + V((0, 0, z - .25)), (W, en, .5), BETON, kat_renk(c, .95 + .05 * (i % 2)), R=Matrix.Rotation(a, 3, 'Z')); g.uzak = y_


# ---------------------------------------------------------------- moloz
def moloz(g, miktar=1.):
    if not g.yikik:
        return
    r = g.r; g.yikik = False; A = g.R; oyuk = V((g.o[0] + g.yon[0] * A * .55, g.o[1] + g.yon[1] * A * .55, 0)); RR = A * 1.05; HH = min(3.2, g.H * .20); n, m = (12, 4) if g.uzak else (22, 7)
    yuk = lambda x, y: max(-.05, HH * max(0, 1 - ((V((x, y, 0)) - oyuk).length / RR) ** 1.5) + .45 * noise.noise(V((x * .6, y * .6, g.t))) + .2 * noise.noise(V((x * 1.9, y * 1.9, g.t))) - .02)

    def K(i, j):
        q, a = RR * 1.08 * j / m, 2 * math.pi * i / n; x, y = oyuk.x + math.cos(a) * q, oyuk.y + math.sin(a) * q; return V((x, y, yuk(x, y) if j < m else -.15))
    for i in range(n):
        for j in range(m):
            Q = [K(i, j), K(i + 1, j), K(i + 1, j + 1), K(i, j + 1)]; Q = Q[1:] if j == 0 else Q
            g.yuz(Q, BETON, [(p.x / 2.2, p.y / 2.2) for p in Q], kat_renk(KIR2, .62 + .2 * noise.noise(Q[0] * .7)), (0, 0, 1))
    for i in range(0 if g.uzak else int((70 + A * 16) * miktar)):
        a = r.uniform(0, 6.28); q = RR * (1.35 if i % 5 else 1.9) * r.random() ** .62; x, y = oyuk.x + math.cos(a) * q, oyuk.y + math.sin(a) * q; b = r.uniform(.14, .5) if i % 6 else r.uniform(.6, 1.35); z = max(0, yuk(x, y))
        R = Matrix.Rotation(r.uniform(0, 6.28), 3, 'Z') @ Matrix.Rotation(r.uniform(-.7, .7), 3, 'X') @ Matrix.Rotation(r.uniform(-.5, .5), 3, 'Y'); t = i % 9
        if t < 4:
            g.kutu((x, y, z + b * .12), (b, b * r.uniform(.5, .9), b * r.uniform(.28, .6)), SIVA, r.choice((KIR, KIR2, BOZ)), R=R)
        elif t < 6:
            g.kutu((x, y, z + b * .12), (b, b * .8, b * .3), BETON, GRI, R=R)
            if b > .6:
                g.demir(V((x, y, z + b * .2)), R @ V((1, 0, 0)))
        elif t == 6:
            g.kutu((x, y, z + .15), (b * .7, b * .4, b * .35), PARCA, (1, 1, 1), TUGLA, R)
        elif t == 7:
            g.kutu((x, y, z + .2), (r.uniform(1.2, 2.8), .16, .2), PARCA, AHSK, AHSAP, R)
        else:
            g.kutu((x, y, z + .16), (r.uniform(.8, 1.7), r.uniform(.5, .9), .05), PARCA, kat_renk(r.choice((KIRM, KIRMK, AHS)), .85), BEZ if i % 2 else AHSAP, R)
    if not g.uzak:   # ezilmis sokak esyasi: kirik kup, sandik, cuval, yirtik tente, kopuk tel
        import esya as e
        D = V((g.yon[0], g.yon[1], 0)); S = V((-D.y, D.x, 0)); p = lambda q, w: oyuk + D * A * q + S * A * w; zz = lambda q: max(0, yuk(q.x, q.y))
        q = p(r.uniform(.3, .9), r.uniform(-.9, .9)); e.sandik(g, q.x, q.y, zz(q), .7, .55, .45, r.uniform(0, 3), [h('#c98a3a'), h('#b5533f')])
        for i in range(3):
            q = p(r.uniform(.5, 1.1), r.uniform(-.9, .9)); e.kup(g, q.x, q.y, zz(q) - .1, r.uniform(.24, .4), r.uniform(.5, .8), kirik=True)
        q = p(1., .2); e.cuval(g, q.x, q.y, zz(q)); q = p(.8, -.5); bez(g, [q + V((-.9, 0, zz(q) + .7)), q + V((.8, .3, zz(q) + .5))], [q + D * 1.5 + V((-.7, 0, .06)), q + D * 1.3 + V((.9, .2, .05))], KIRM, sark=.1, alfa=(0, .2)); a = q + V((0, 0, zz(q))); g.boru([a - D * .4 + V((0, 0, .9)), a + D * 1.6 + V((.3, 0, .08))], .06, AHSK, 6, AHSAP)
        for i in range(3):
            w = (i - 1) * .5; a = V((g.o[0], g.o[1], 0)) + S * A * w - D * A * .25; a.z = max(1.5, min(g.H * .8, g.esik(a.x, a.y) - .3)); b = p(r.uniform(.5, 1.1), w + r.uniform(-.2, .2)); b.z = zz(b) + .05; n = 7
            g.boru([a.lerp(b, t / n) - V((0, 0, (a.z - b.z) * .33 * math.sin(math.pi * t / n))) + S * .12 * math.sin(t * 2.1 + i) for t in range(n + 1)], .024, h('#24242a'), 4, DUZ)
    g.yikik = True


def bitir(g, ad):
    import bmesh
    if g.incel:   # yukari dogru hafif incelme (kerpic govde)
        for p in g.v:
            f = 1 - g.incel * max(0, min(1, p.z / g.H)); p.x = g.o[0] + (p.x - g.o[0]) * f; p.y = g.o[1] + (p.y - g.o[1]) * f
    me = bpy.data.meshes.new(ad); me.from_pydata(g.v, [], g.f); uv = me.uv_layers.new(name='UVMap'); co = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); U = []; C = []
    for a, b in zip(g.uv, g.c):
        for p, q in zip(a, b):
            U += [p[0], p[1]]; C += [q[0], q[1], q[2], q[3] if len(q) > 3 else 1]
    # yeni katman eklenince eski isaretci gecersizlesir: adla yeniden al
    me.uv_layers['UVMap'].data.foreach_set('uv', U); me.color_attributes['Col'].data.foreach_set('color', C); me.color_attributes.active_color = me.color_attributes['Col']
    for m in malzemeler():
        me.materials.append(m)
    me.polygons.foreach_set('material_index', g.m); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0015); bm.to_mesh(me); bm.free()
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(34))
    o = bpy.data.objects.new(ad, me); o['ucgen'] = sum(len(p.vertices) - 2 for p in me.polygons); return o
