"""Konoha 2 bina kiti: her bina TEK ag, butun sehir ORTAK 4 malzeme (siva, cati, beton, parca). Ayni tarif hem saglam hem yikik hali kurar:
yikik=True iken yikim alani (kal(x,y,z)) duvar / doseme / sacak hucrelerini siler, kirik kenar kalinlik kazanir, dibe moloz yigilir.
Orijin: on yuz ortasi zemin, on = -Y, 1 birim = 1 m."""
import bpy, math, random, os
from mathutils import Vector as V, Matrix, noise
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex')
SIVA, CATI, BETON, PARCA = range(4)
OLC = (6., 4., 6., 1.)
CAM, ISIK, AHSAP, METAL, KAPI, PANJUR, TABELA, BEZ, MOLOZ, TUGLA, KARA, BOYA, FENER, TAS, IZGARA, DUZ = range(16)


def h(x):
    return tuple((int(x[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5))


def kat_renk(c, k):
    return tuple(x * k for x in c)


KIR, KIR2, KREM, KAHVE, BOZ, GRI = h('#c9b593'), h('#b7a382'), h('#ddd2b8'), h('#a97f55'), h('#a3977f'), h('#aeb0aa')
CATIK, CATIT, CATIB = h('#cf6f52'), h('#b85a45'), h('#96705c')
AHS, AHSK, BORU, BORUK, CERCEVE = h('#8d6242'), h('#553a2b'), h('#8b959b'), h('#a8423a'), h('#5c4334')
CATIZ = h('#d2b990')   # duz cati yuzeyi: gunes yemis ten rengi beton
_M = None


def malzemeler():
    global _M
    if _M:
        return _M
    _M = []
    for ad in ('siva', 'cati', 'beton', 'parca'):
        m = bpy.data.materials.new('K2_' + ad); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(TEX, ad + '.png'), check_existing=True)
        c = nt.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'Col'
        x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1
        nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(c.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = .9; b.inputs['Specular IOR Level'].default_value = .15
        _M.append(m)
    return _M


class Ag:
    def __init__(s, tohum=1, yikik=False, yon=None, H=10, R=6, merkez=(0, 0), uzak=False):
        s.kati = False; s.uzak = uzak; s.kapi = None   # uzak: hafif uzak model (carpisma da ondan); kapi: ana kapi konumu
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
        if s.uzak and max(boy) < 1.25:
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
            if m == PARCA:
                s.yuz(P, m, s.at(DUZ if at is None else at), col, N)
            else:
                kk = [(0, 2), (0, 2), (1, 2), (1, 2), (0, 1), (0, 1)][i]
                s.yuz(P, m, [((q[kk[0]] + ort[0] + ort[1]) / OLC[m] + s.ou, (q[kk[1]] + ort[2]) / OLC[m] + s.ov) for q in Q], col, N)

    def boru(s, P, r, c=BORU, n=8, at=METAL, m=PARCA, r2=None, kapak=False):
        if s.uzak:
            if max(r, r2 or 0) < .24:
                return
            n = min(n, 10)
            if len(P) > 4 and (V(P[0]) - V(P[-1])).cross(V(P[1]) - V(P[0])).length < .01:
                P = [P[0], P[-1]] if not s.yikik else P
        P = [V(p) for p in P]; hal = []; onceki = None
        for i, p in enumerate(P):
            t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); u = V((0, 0, 1)) if abs(t.z) < .9 else V((1, 0, 0))
            a = t.cross(u).normalized()
            if onceki is not None and (onceki - t * onceki.dot(t)).length > .2:   # cerceve bir onceki halkadan tasinir: kemer / cember dikeye gelince eksen degisip boru buruluyordu
                a = (onceki - t * onceki.dot(t)).normalized()
            onceki = a; b = a.cross(t); rr = r if r2 is None else r + (r2 - r) * i / (len(P) - 1)
            hal.append([p + (a * math.cos(q * 2 * math.pi / n) + b * math.sin(q * 2 * math.pi / n)) * rr for q in range(n)])
        for i in range(len(P) - 1):
            o = (P[i] + P[i + 1]) / 2
            if not s.kal(*o):
                continue
            for q in range(n):
                e = (q + 1) % n; Q = [hal[i][q], hal[i][e], hal[i + 1][e], hal[i + 1][q]]; nn = (Q[0] + Q[1] + Q[2] + Q[3]) / 4 - o
                if m == PARCA:
                    s.yuz(Q, m, s.at(at, q / n, 0, (q + 1) / n, 1), c, nn)
                else:
                    L = 6.283 * r / OLC[m]; z0, z1 = P[i].z / OLC[m], P[i + 1].z / OLC[m]
                    s.yuz(Q, m, [(q / n * L + s.ou, z0), ((q + 1) / n * L + s.ou, z0), ((q + 1) / n * L + s.ou, z1), (q / n * L + s.ou, z1)], c, nn)
        if kapak:
            for hh, o, k in ((hal[0], P[0] - P[1], .8), (hal[-1], P[-1] - P[-2], 1.08)):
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
                        s = 1. if n > 4 else .6; R = [p[0], q[0], q[0].lerp(q[1], s), p[0].lerp(p[1], s)]   # yuvarlak duvarda pervaz tam derin: cam kirisin ustunde kalip arada bosluk birakiyordu
                    g.yuz(R, m, [(0, 0), (.1, 0), (.1, .05), (0, .05)], kat_renk(c, .7), ez - ce)
    for u, z, w, b, k in ALL:
        x, y = nok(u, 0); a1, a2 = V(nok(u - w / 2, 0)), V(nok(u + w / 2, 0)); tg = (a2 - a1).normalized(); no = V((tg.y, -tg.x))
        M = Matrix(((tg.x, -no.x, 0), (tg.y, -no.y, 0), (0, 0, 1)))
        if g.kal(x, y, z + b * .5):
            pencere(g, V(((a1.x + a2.x) / 2, (a1.y + a2.y) / 2, z + b / 2)), M, (a2 - a1).length, b, k)


def pencere(g, o, M, w, b, k):
    if g.uzak:
        if not g.yikik:
            q = lambda a, e: o + M @ V((a, -.03, e)); i = {'kapi': KAPI, 'dukkan': KARA}.get(k, CAM); s = 1. if k in ('kapi', 'dukkan') else 1.14
            if s > 1:
                g.yuz([q(-w / 2 * 1.16, -b / 2 * 1.16) , q(w / 2 * 1.16, -b / 2 * 1.16), q(w / 2 * 1.16, b / 2 * 1.16), q(-w / 2 * 1.16, b / 2 * 1.16)], PARCA, g.at(AHSAP), CERCEVE, -(M @ V((0, 1, 0))))
            g.yuz([p - (M @ V((0, .02, 0))) for p in (q(-w / 2, -b / 2), q(w / 2, -b / 2), q(w / 2, b / 2), q(-w / 2, b / 2))], PARCA, g.at(i), (1.1,) * 3 if s > 1 else (1.6, 1.5, 1.4) if k == 'dukkan' else (1, 1, 1), -(M @ V((0, 1, 0))))
        return
    y = g.yikik; kir = y and g.r.random() < .75; q = lambda a, d, e: o + M @ V((a, d, e)); cer = CERCEVE; f = .09; on = -(M @ V((0, 1, 0)))
    if k != 'dukkan':
        for p, s in (((0, -.03, b / 2 + f / 2), (w + 2 * f, .14, f)), ((0, -.06, -b / 2 - f / 2), (w + 3 * f, .22, f)), ((-w / 2 - f / 2, -.03, 0), (f, .14, b)), ((w / 2 + f / 2, -.03, 0), (f, .14, b))):
            g.kutu(q(*p), s, PARCA, cer, AHSAP, M, bos=(1,))
    if k == 'kapi':
        g.kutu(q(0, -.36, -b / 2 - .2), (w + .5, .62, .3), BETON, GRI, R=M)   # tas esik
        if not (y and g.r.random() < .5):
            g.yuz([q(-w / 2, .12, -b / 2), q(w / 2, .12, -b / 2), q(w / 2, .12, b / 2), q(-w / 2, .12, b / 2)], PARCA, g.at(KAPI), (1, 1, 1), on)
        return
    if k == 'dukkan':
        W2, D2, z0, z1 = w / 2 + .12, 1.15, -b / 2, b / 2 + .06; ex = M @ V((1, 0, 0)); ic = h('#a58a66')   # dukkanin ici: arka duvar, iki yan, tavan, doseme (eskiden tek siyah yuzdu, yanlarindan gok gorunuyordu)
        g.yuz([q(-W2, D2, z0), q(W2, D2, z0), q(W2, D2, z1), q(-W2, D2, z1)], PARCA, g.at(DUZ), [kat_renk(ic, x) for x in (.5, .5, .34, .34)], on)
        for s_ in (-1, 1):
            g.yuz([q(s_ * W2, .02, z0), q(s_ * W2, D2, z0), q(s_ * W2, D2, z1), q(s_ * W2, .02, z1)], PARCA, g.at(DUZ), [kat_renk(ic, x) for x in (.62, .46, .32, .42)], ex * -s_)
        g.yuz([q(-W2, .02, z1), q(W2, .02, z1), q(W2, D2, z1), q(-W2, D2, z1)], PARCA, g.at(DUZ), kat_renk(ic, .3), V((0, 0, -1))); g.yuz([q(-W2, .02, z0), q(W2, .02, z0), q(W2, D2, z0), q(-W2, D2, z0)], PARCA, g.at(DUZ), kat_renk(ic, .4), V((0, 0, 1)))
        if not y:
            for r_, zr in enumerate((.12, .55)):   # arka rafta kavanoz ve kutular
                g.kutu(q(0, D2 - .16, zr), (w * .92, .28, .05), PARCA, AHS, AHSAP, M)
                for i in range(max(3, int(w / .34))):
                    x_ = -w * .42 + i * .34; c_ = (h('#a5543f'), h('#d9ccae'), h('#4d6b45'), h('#4f7387'), h('#c9a55c'))[(i * 2 + r_) % 5]; b_ = .16 + .05 * ((i + r_) % 3); g.kutu(q(x_, D2 - .16, zr + .025 + b_ / 2), (.17, .17, b_), PARCA, kat_renk(c_, .8), DUZ, M)
        g.kutu(q(0, .25, -b / 2 + .45), (w * .94, .5, .9), PARCA, AHS, AHSAP, M); g.kutu(q(0, -.05, b / 2), (w + .3, .2, .2), PARCA, AHSK, AHSAP, M)
        bz = g.r.choice((h('#a8372c'), h('#31577a'), h('#e0d5bb'), h('#4d6b45'))); n = max(3, int(w / .55))
        for i in range(n):
            if y and g.r.random() < .5:
                continue
            x0 = -w / 2 + w * i / n + .03; x1 = -w / 2 + w * (i + 1) / n - .03; L = .72 + .05 * (i % 2)
            g.yuz([q(x0, -.1, b / 2 - .1 - L), q(x1, -.1, b / 2 - .1 - L), q(x1, -.06, b / 2 - .1), q(x0, -.06, b / 2 - .1)], PARCA, g.at(BEZ), bz, on)
        return
    if not kir:
        g.yuz([q(-w / 2, .12, -b / 2), q(w / 2, .12, -b / 2), q(w / 2, .12, b / 2), q(-w / 2, .12, b / 2)], PARCA, g.at(CAM), (1.15, 1.15, 1.15), on)
    if not (kir and g.r.random() < .5):
        g.kutu(q(0, .08, 0), (.05, .06, b), PARCA, cer, AHSAP, M, bos=(1, 4, 5))
        if b > .9:
            g.kutu(q(0, .08, b * .14), (w, .06, .05), PARCA, cer, AHSAP, M, bos=(1, 2, 3))
    if k == 'panjur':
        for sg in (-1, 1):
            if not (y and g.r.random() < .4):
                g.kutu(q(sg * (w / 2 + f + w * .25), -.07, 0), (w * .48, .06, b + .1), PARCA, CATIT, PANJUR, M, bos=(1,))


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
            g.kutu((x, y, z + .22), (r.uniform(.8, 1.9), r.uniform(.7, 1.2), .05), CATI, kat_renk(CATIK, .75), R=R)
    if not g.uzak:   # ezilmis sokak esyasi, devrik tel diregi, kopuk kablolar
        import esya as e
        D = V((g.yon[0], g.yon[1], 0)); S = V((-D.y, D.x, 0)); p = lambda q, w: oyuk + D * A * q + S * A * w
        for i in range(3):
            q = p(r.uniform(.3, .9), r.uniform(-.9, .9)); e.sandik(g, q.x, q.y, max(0, yuk(q.x, q.y)), r.uniform(.5, .8), .55, .45, r.uniform(0, 3), None if i else [h('#c8452f'), h('#e0b23c')])
        q = p(.75, -.6); g.boru([q + V((0, 0, .34 + max(0, yuk(q.x, q.y)))), q + S * .45 + V((0, 0, .42)), q + S * .9 + V((0, 0, .34))], .32, AHS, 10, AHSAP, PARCA, None, True)
        q = p(.6, .8); e.saksi(g, q.x, q.y, max(0, yuk(q.x, q.y)) - .08, .24, .3, h('#b5653f'), 0); q = p(1., .2); e.cuval(g, q.x, q.y, 0)
        a = p(.1, -.2) + V((0, 0, .5)); b = p(1.0, .55) + V((0, 0, .45)); g.boru([a, (a + b) / 2, b], .08, AHSK, 7, AHSAP); u = (b - a).normalized(); g.boru([b - u * .5 - V((u.y, -u.x, 0)) * .7, b - u * .5 + V((u.y, -u.x, .3)) * .7], .05, AHSK, 5, AHSAP)
        for i in range(4):
            w = (i - 1.5) * .45; a = V((g.o[0], g.o[1], 0)) + S * A * w - D * A * .25; a.z = max(1.5, min(g.H * .8, g.esik(a.x, a.y) - .3)); b = p(r.uniform(.5, 1.1), w + r.uniform(-.2, .2)); b.z = max(.05, yuk(b.x, b.y) + .05); n = 7
            g.boru([a.lerp(b, t / n) - V((0, 0, (a.z - b.z) * .33 * math.sin(math.pi * t / n))) + S * .12 * math.sin(t * 2.1 + i) for t in range(n + 1)], .024, h('#24242a'), 4, DUZ)
    g.yikik = True


def bitir(g, ad):
    import bmesh
    me = bpy.data.meshes.new(ad); me.from_pydata(g.v, [], g.f); uv = me.uv_layers.new(name='UVMap'); co = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); U = []; C = []
    for a, b in zip(g.uv, g.c):
        for p, q in zip(a, b):
            U += [p[0], p[1]]; C += [q[0], q[1], q[2], 1]
    # yeni katman eklenince eski isaretci gecersizlesir: adla yeniden al
    me.uv_layers['UVMap'].data.foreach_set('uv', U); me.color_attributes['Col'].data.foreach_set('color', C); me.color_attributes.active_color = me.color_attributes['Col']
    for m in malzemeler():
        me.materials.append(m)
    me.polygons.foreach_set('material_index', g.m); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0015); bm.to_mesh(me); bm.free()
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(34))
    o = bpy.data.objects.new(ad, me); o['ucgen'] = sum(len(p.vertices) - 2 for p in me.polygons); return o
