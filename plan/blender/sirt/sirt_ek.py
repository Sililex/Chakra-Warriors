"""Sırt eşyası kitinin ikinci devamı: sap, ilmek, kumaş levha, gövdeye oturan plaka, boncuk dizisi. Birden çok tür tek Blender açılışında: uret(globals())."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_kit import *
import sirt_kit as K_

_kosum = kosum
def kosum(*a, **k): k.setdefault("otur", True); return _kosum(*a, **k)


T = lambda x=0, y=0, z=0: Matrix.Translation(V(x, y, z))
D = lambda a, e='Z': Matrix.Rotation(math.radians(a), 4, e)
X_ = lambda M: M.to_3x3() @ V(1, 0, 0)
Y_ = lambda M: M.to_3x3() @ V(0, 1, 0)
Z_ = lambda M: M.to_3x3() @ V(0, 0, 1)
CEM = lambda n, r=1.0, a0=0.0: [(math.cos(a0 + 2 * math.pi * k / n) * r, math.sin(a0 + 2 * math.pi * k / n) * r) for k in range(n)]


def uret(ad):
    ist = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for k in ist:
        ad["e_" + k](); sys.stdout.flush()


def sap(g, M, y0, y1, r, bolge="ahsap", seg=9, n=6, boy=0.30, uc=True, yassi=None):
    """Düz sap: r sayı ya da (alt, üst)"""
    a, b = r if isinstance(r, tuple) else (r, r)
    boru(g, [M @ V(0, y0 + (y1 - y0) * i / (n - 1), 0) for i in range(n)], [a + (b - a) * i / (n - 1) for i in range(n)], bolge, seg, uc0=uc, uc1=uc, boy=boy, yassi=yassi)


def yuzuk(g, M, y0, y1, r, bolge="pirinc", seg=12, bom=0.12, r2=None):
    """Sapı saran kabartma bilezik"""
    q = r2 or r
    donel(g, [(r * 0.90, y0 - 0.0012), (r, y0), (max(r, q) * (1 + bom), (y0 + y1) / 2), (q, y1), (q * 0.90, y1 + 0.0012)], seg, bolge, M, uc0=True, uc1=True, keskin=(1, 3))


def ilmek(g, M, y, a, b, r=0.010, en=0.034, bolge="deri_kayis", ped=0.018):
    """Eşyayı saran deri ilmek + sırta bakan yastık"""
    Mq = M @ T(0, y, 0); kusat(g, Mq, dortgen(a, b, min(r, a * 0.9, b * 0.9)), en, 0.0042, bolge, boy=None)
    if ped:
        serit(g, [Mq @ V(0, 0.030, b + 0.004), Mq @ V(0, 0, b + 0.002), Mq @ V(0, -0.030, b + 0.004)], X_(M), 0.050, ped, "deri", dis=V(0, 0, 1))


def percin(g, p, n, r=0.006, bolge="pirinc", seg=7, h=0.62):
    donel(g, [(r, -r * 0.2), (r * 0.98, r * h * 0.3), (r * 0.62, r * h * 0.85), (0.0, r * h)], seg, bolge, eksen(p, n))


def diken(g, p, n, r, boy, bolge="celik", seg=6):
    donel(g, [(r * 1.25, -r * 0.3), (r * 1.2, r * 0.25), (r * 0.80, r * 0.35), (0.0, boy)], seg, bolge, eksen(p, n), keskin=(1, 2))


def yassi(g, M, cizgi, th, bolge, del_=(), pah=None, z=0.0, uv=None, agiz=None, yan=None, tas=0.010):
    """M'nin xy düzleminde pahlı yassı parça. agiz: köşe başına keskinlik (0..1)"""
    slab(g, cizgi, list(del_), th, lambda u, v, w: M @ V(u, v, z + w), bolge, yan or bolge, reg_edge="celik" if agiz else None, bevel=pah or min(0.0022, th * 0.32), edge_w=agiz, grind=tas, flat_uv=uv)


def levha(g, f, nu, nv, bolge, th=0.003, uv=None):
    """Eğri kumaş / plaka: f(u, v) -> nokta (0..1), iki yüzlü, kenarları kapalı"""
    uv = uv or (lambda u, v: (u, v)); e = 1e-3; A = []; B = []
    for i in range(nu + 1):
        a = []; b = []
        for j in range(nv + 1):
            u, v = i / nu, j / nv; p = Vector(f(u, v)); du = Vector(f(min(u + e, 1), v)) - Vector(f(max(u - e, 0), v)); dv = Vector(f(u, min(v + e, 1))) - Vector(f(u, max(v - e, 0)))
            n = du.cross(dv); n = n.normalized() if n.length > 1e-12 else V(0, 0, -1)
            a.append(g.vert(p + n * th / 2)); b.append(g.vert(p - n * th / 2))
        A.append(a); B.append(b)
    U = lambda i, j: uv(i / nu, j / nv)
    for i in range(nu):
        for j in range(nv):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            g.face([A[x][y] for x, y in q], [U(x, y) for x, y in q], bolge); g.face([B[x][y] for x, y in q[::-1]], [U(x, y) for x, y in q[::-1]], bolge)
    ken = [(i, 0) for i in range(nu)] + [(nu, j) for j in range(nv)] + [(i, nv) for i in range(nu, 0, -1)] + [(0, j) for j in range(nv, 0, -1)]
    for p, q in zip(ken, ken[1:] + ken[:1]):
        g.face([A[p[0]][p[1]], B[p[0]][p[1]], B[q[0]][q[1]], A[q[0]][q[1]]], [U(*p), U(*p), U(*q), U(*q)], bolge, smooth=False)
        g.mark_sharp(A[p[0]][p[1]], A[q[0]][q[1]]); g.mark_sharp(B[p[0]][p[1]], B[q[0]][q[1]])


def zincir(g, yol, r=0.0032, L=0.0125, bolge="demir", seg=6, ts=4, en=0.62):
    """Yol boyunca birbirine dik bakan gerçek baklalar"""
    P = [Vector(p) for p in yol]; U = [0.0]
    for a, b in zip(P, P[1:]): U.append(U[-1] + (b - a).length)
    n = max(2, int(U[-1] / (L * 1.45)))
    def al(d):
        d = min(max(d, 0), U[-1]); j = max(0, min(len(P) - 2, int(np.searchsorted(U, d)) - 1)); return P[j].lerp(P[j + 1], (d - U[j]) / max(U[j + 1] - U[j], 1e-9))
    ref = V(0.31, 0.12, 0.94).normalized()
    for k in range(n):
        d = U[-1] * (k + 0.5) / n; p = al(d); t = (al(d + 0.004) - al(d - 0.004)).normalized(); x = (ref - t * ref.dot(t)).normalized(); x = x if k % 2 else t.cross(x)
        boru(g, [p + t * math.cos(a) * L + x * math.sin(a) * L * en for a in [2 * math.pi * q / seg for q in range(seg)]], r, bolge, ts, kapali=True)


def yonpay(gv, p, n, en_az=0.0):
    """Gövdedeki noktanın giysi yönü ve payı"""
    d = Vector(n).normalized(); g = gv.giysi_payi(p, d); e = 1.0 - 0.62 * max(0.0, d.y) ** 1.5
    return d, max(en_az, min(max(e, g if g is not None else e), GMAX))


def boyun_yolu(gv, n=36, on=0.02, yan=0.095, pay=0.006, R=0.086, ust=0.0, arka=0.0):
    """Boyundan göğse inen kolyenin yolu: ense ve omuzda boynun dibinde (yukarıdan inen ışın), göğüste önden gelen ışınla yüzeye oturur.
    on: ön alt ucun yüksekliği (göğse göre) -> noktalar, dışa yönler"""
    ol = gv.olc; zc = gv.nk.z; Q = []
    def tepe(a, r):
        while True:                                           # sırtın gerisine taşan yarıçap gövdeye değene kadar daralır
            x, z = math.sin(a) * r * ol, zc + math.cos(a) * r * ol * 1.02; h = gv.bvh.ray_cast(V(x, gv.nk.y + 0.045 * ol, z), V(0, -1, 0), 0.16 * ol)
            if h[0] is not None: return h[0] + h[1] * pay * ol
            r *= 0.94
            assert r > 0.03, a
    def once(x, y):
        h = gv.bvh.ray_cast(V(x * ol, gv.ch.y + y * ol, 0.6), V(0, 0, -1), 0.9); return h[0] + h[1] * pay * ol
    y0 = (tepe(math.radians(52), R * 1.05).y - gv.ch.y) / ol; sol = [once(yan * math.sin(math.pi * 0.5 * t ** 0.85), on + (y0 - 0.014 - on) * t ** 1.25) for t in (0.0, 0.20, 0.42, 0.66, 0.88)]
    sol += [tepe(math.radians(a), R * k) for a, k in ((52, 1.06), (78, 1.02), (104, 0.95), (130, 0.86), (156, 0.79), (180, 0.77))]
    ay = lambda p: V(-p.x, p.y, p.z); Q = catmull(sol + [ay(p) for p in sol[-2:0:-1]], 8, closed=True)
    for _ in range(4):
        o = [(Q[i - 1] + Q[i] * 2 + Q[(i + 1) % len(Q)]) / 4 for i in range(len(Q))]; Q = []
        for p in o:
            h = gv.bvh.find_nearest(p); d = (p - h[0]).dot(h[1]); Q.append(p + h[1] * (pay * ol - d) if d < pay * ol else p)
    L = [0.0]
    for i in range(1, len(Q) + 1): L.append(L[-1] + (Q[i % len(Q)] - Q[i - 1]).length)
    P = []; j = 0
    for k in range(n):
        d = L[-1] * k / n
        while L[j + 1] < d: j += 1
        P.append(Q[j].lerp(Q[(j + 1) % len(Q)], (d - L[j]) / max(L[j + 1] - L[j], 1e-9)))
    N = []
    for p in P:
        h = gv.bvh.find_nearest(p); N.append(Vector(h[1]))
    for _ in range(5): N = [(N[i - 1] + N[i] * 2 + N[(i + 1) % n]).normalized() for i in range(n)]
    return P, N


def on_yuz(gv, x, y, pay=0.006, arka=False):
    """Göğüs (ya da sırt) yüzeyinde gövdeye göre (x, y) noktası -> (nokta, normal)"""
    ol = gv.olc; s = -1 if arka else 1; o = V(x * ol, gv.ch.y + y * ol, s * 0.6); h = gv.bvh.ray_cast(o, V(0, 0, -s), 1.2)
    if h[0] is None or h[0].z * s < -0.02:
        return None
    return h[0] + h[1] * pay * ol, h[1]


def gogusluk(g, gv, cev, nu, nv, bolge, th=0.008, pay=0.010, uv=None, bom=0.0, yumus=2):
    """Gövdenin önüne oturan plaka. cev(u, v) -> (x, y) göğüs koordinatı. Giysi payı öne."""
    G = [[None] * (nv + 1) for _ in range(nu + 1)]
    for i in range(nu + 1):
        for j in range(nv + 1):
            x, y = cev(i / nu, j / nv); r = on_yuz(gv, x, y, pay); k = 1.0
            while r is None and k > 0.5: k -= 0.05; r = on_yuz(gv, x * k, y, pay)
            G[i][j] = V(x * gv.olc, gv.ch.y + y * gv.olc, r[0].z)
    for _ in range(yumus):
        G = [[V(G[i][j].x, G[i][j].y, max(G[i][j].z, sum(G[min(max(i + a, 0), nu)][min(max(j + b, 0), nv)].z for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0))) / 4)) for j in range(nv + 1)] for i in range(nu + 1)]
    def f(u, v):
        a, b = u * nu, v * nv; i, j = min(int(a), nu - 1), min(int(b), nv - 1); s, t = a - i, b - j
        p = (G[i][j] * (1 - s) + G[i + 1][j] * s) * (1 - t) + (G[i][j + 1] * (1 - s) + G[i + 1][j + 1] * s) * t
        return p + V(0, 0, bom * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2))
    g.cy = V(0, 0, 1)
    def cg(p):
        o = gv.giysi_payi(V(p.x, p.y, p.z), V(0, 0, 1)); return min(max(1.0, o if o is not None else 1.0), GMAX)
    g.cg = cg; levha(g, f, nu, nv, bolge, th, uv); return f
