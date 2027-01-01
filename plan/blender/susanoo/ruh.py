"""Ruh gövdesi: işaretli uzaklık alanından yontulan kas + yukarı taşınan alev alanı. Birim: 10 = devin boyu; +X devin solu, +Y yukarı, +Z ön."""
import numpy as np, math, bpy
import pyopenvdb as vdb
V3 = lambda *a: np.array(a, np.float32)
def nrm(v): v = np.asarray(v, np.float32); return v / (np.linalg.norm(v) + 1e-9)
class Alan:
    def __init__(s, lo, hi, dx):
        s.lo, s.dx = np.array(lo, np.float32), dx; s.n = np.ceil((np.array(hi) - s.lo) / dx).astype(int); s.f = np.full(s.n, 1.5, np.float32); s.ax = [s.lo[i] + np.arange(s.n[i], dtype=np.float32) * dx for i in range(3)]
    def _kutu(s, lo, hi, m):
        a = np.clip(((np.array(lo) - m - s.lo) / s.dx).astype(int), 0, s.n); b = np.clip(((np.array(hi) + m - s.lo) / s.dx).astype(int) + 2, 0, s.n)
        return tuple(slice(int(i), int(j)) for i, j in zip(a, b))
    def xyz(s, sl): return s.ax[0][sl[0]][:, None, None], s.ax[1][sl[1]][None, :, None], s.ax[2][sl[2]][None, None, :]
    yas = None; _t = 0.0
    def kat(s, sl, d, k, op="+"):
        c = s.f[sl]
        if c.size == 0: return
        if s.yas is not None and op == "+": m = d < c; s.yas[sl] = np.where(m, s._t, s.yas[sl])
        if op == "+": h = np.maximum(k - np.abs(c - d), 0) / k if k > 0 else 0; s.f[sl] = np.minimum(c, d) - h * h * h * k / 6
        else: d = -d; h = np.maximum(k - np.abs(c - d), 0) / k if k > 0 else 0; s.f[sl] = np.maximum(c, d) + h * h * h * k / 6
    def kon(s, a, b, ra, rb, k=.12, op="+", yas=1.0, n=None):
        """yuvarlak koni; yas<1: n yönünde yassı"""
        a, b = V3(*a), V3(*b); R = max(ra, rb); sl = s._kutu(np.minimum(a, b) - R, np.maximum(a, b) + R, k + .25); x, y, z = s.xyz(sl); d = b - a; L2 = float(d @ d) + 1e-9
        px, py, pz = x - a[0], y - a[1], z - a[2]; t = np.clip((px * d[0] + py * d[1] + pz * d[2]) / L2, 0, 1); qx, qy, qz = px - t * d[0], py - t * d[1], pz - t * d[2]
        if n is not None: n = nrm(n); c = (qx * n[0] + qy * n[1] + qz * n[2]) * (1 / yas - 1); qx, qy, qz = qx + c * n[0], qy + c * n[1], qz + c * n[2]
        if s.yas is not None: s._t = (s.t0 + (s.t1 - s.t0) * np.clip(t, 0, 1)).astype(np.float32)
        q = np.sqrt(qx * qx + qy * qy + qz * qz) - (ra + (rb - ra) * t); s.kat(sl, (q * (yas if n is not None else 1)).astype(np.float32), k, op)
    def yol(s, P, r, k=.12, op="+", say=None):
        """kıvrımlı kol (Catmull-Rom)"""
        P = [V3(*p) for p in P]; r = list(r); m = say or (len(P) - 1) * 5; Q = [cr(P, i / m) for i in range(m + 1)]; q = [cr(r, i / m) for i in range(m + 1)]
        for i in range(m): s.kon(Q[i], Q[i + 1], max(q[i], .004), max(q[i + 1], .004), k, op)
    def elp(s, c, r, k=.15, op="+", x=None, y=None):
        """elipsoit; x,y: yerel eksenler"""
        c, r = V3(*c), V3(*r); X = nrm(x if x is not None else (1, 0, 0)); Y = nrm(y if y is not None else (0, 1, 0)); Y = nrm(Y - X * (X @ Y)); Z = np.cross(X, Y); B = np.stack([X, Y, Z]); e = np.sqrt(((B * r[:, None]) ** 2).sum(0)); sl = s._kutu(c - e, c + e, k + .25); gx, gy, gz = s.xyz(sl); gx, gy, gz = gx - c[0], gy - c[1], gz - c[2]
        u = [(gx * a[0] + gy * a[1] + gz * a[2]) for a in B]; k0 = np.sqrt(sum((u[i] / r[i]) ** 2 for i in range(3))); k1 = np.sqrt(sum((u[i] / r[i] ** 2) ** 2 for i in range(3))) + 1e-6; s.kat(sl, (k0 * (k0 - 1) / k1).astype(np.float32), k, op)
    def duz(s, p, n, k=.03, sinir=None):
        """düzlemle yontar: n yönündeki fazlayı keser (keskin yüzey geçişleri için)"""
        n = nrm(n); x, y, z = s.xyz((slice(None),) * 3); d = (x - p[0]) * n[0] + (y - p[1]) * n[1] + (z - p[2]) * n[2]
        if sinir is not None: d = np.where(sinir(x, y, z), d, -9)
        c = s.f; h = np.maximum(k - np.abs(c - d), 0) / k; s.f = (np.maximum(c, d) + h * h * h * k / 6).astype(np.float32)
    def kabuk(s, c, r, kal, kes, k=.03, x=None, y=None, hed=None):
        """eğri levha: elipsoit kabuğu, kes = [(nokta, dışa normal)] yarı uzaylarıyla kesilir (düz ya da eğri kenar)"""
        c, r = V3(*c), V3(*r); X = nrm(x if x is not None else (1, 0, 0)); Y = nrm(y if y is not None else (0, 1, 0)); Y = nrm(Y - X * (X @ Y)); Z = np.cross(X, Y); B = np.stack([X, Y, Z]); e = np.sqrt(((B * r[:, None]) ** 2).sum(0)); sl = s._kutu(c - e, c + e, .3); gx, gy, gz = s.xyz(sl); hx, hy, hz = gx - c[0], gy - c[1], gz - c[2]; u = [(hx * a[0] + hy * a[1] + hz * a[2]) for a in B]
        k0 = np.sqrt(sum((u[i] / r[i]) ** 2 for i in range(3))); k1 = np.sqrt(sum((u[i] / r[i] ** 2) ** 2 for i in range(3))) + 1e-6; d = np.abs(k0 * (k0 - 1) / k1); m = None
        for q in kes:
            if callable(q): e_ = q(u[0], u[1], u[2])
            else: n = nrm(q[1]); p = V3(*q[0]); e_ = (u[0] - p[0]) * n[0] + (u[1] - p[1]) * n[1] + (u[2] - p[2]) * n[2]
            m = e_ if m is None else np.maximum(m, e_)
        d = d - kal * np.clip(-m / .5 + .25, .25, 1); s.kat(sl, np.maximum(d, m).astype(np.float32), k, "+")
def cr(P, t):
    n = len(P) - 1; q = min(max(t, 0), .99999) * n; i = int(q); f = q - i; a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(n, i + 2)]
    return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)
def gurultu(A, fr, kay=(0, 0, 0), tohum=0):
    """eksen hizalı 3B değer gürültüsü 0..1 (örgü -> 3 matris çarpımı)"""
    M = []; lat = []
    for i in range(3):
        q = A.ax[i] * fr[i] + kay[i] + 500; b = np.floor(q).astype(int); f = q - b; f = f * f * (3 - 2 * f); o = b.min(); m = np.zeros((len(q), b.max() - o + 2), np.float32); m[np.arange(len(q)), b - o] = 1 - f; m[np.arange(len(q)), b - o + 1] += f; M.append(m); lat.append((o, m.shape[1]))
    I = np.meshgrid(*[np.arange(o, o + n) for o, n in lat], indexing="ij"); h = np.sin(I[0] * 127.1 + I[1] * 311.7 + I[2] * 74.7 + tohum * 17.3) * 43758.5453; L = (h - np.floor(h)).astype(np.float32)
    return np.einsum("ia,jb,kc,abc->ijk", *M, L, optimize=True)
def yumusak(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def bulanik(f, n):
    for ax in range(3):
        c = np.cumsum(np.concatenate([np.repeat(f.take([0], ax), n + 1, ax), f, np.repeat(f.take([-1], ax), n, ax)], ax), ax, dtype=np.float64); m = f.shape[ax]; f = ((c.take(range(2 * n + 1, 2 * n + 1 + m), ax) - c.take(range(0, m), ax)) / (2 * n + 1)).astype(np.float32)
    return f
def alev(A, src, egim, tavan, yon, sure=0.0, tohum=0):
    """kaynağın içini dilim dilim yukarı taşır; her dilimde egim kadar incelir -> sivri, birleşik diller. döner: alan, yaş/ömür (0 kök, 1 uç)"""
    nx, ny, nz = A.n; dx = A.dx; cur = np.maximum(src, -tavan); age = np.zeros_like(cur); ix = np.arange(nx, dtype=np.float32)[:, None]; iz = np.arange(nz, dtype=np.float32)[None, :]
    for j in range(1, ny):
        vx, vz = yon(j); sx = np.clip(ix - vx, 0, nx - 1.001); sz = np.clip(iz - vz, 0, nz - 1.001); a = sx.astype(int); b = sz.astype(int); fx, fz = sx - a, sz - b
        def al(q): return (q[a, b] * (1 - fx) + q[a + 1, b] * fx) * (1 - fz) + (q[a, b + 1] * (1 - fx) + q[a + 1, b + 1] * fx) * fz
        g = al(cur[:, j - 1]) + egim[:, j] * dx; y = al(age[:, j - 1]) + egim[:, j] * dx / tavan[:, j]; s = cur[:, j]; m = g < s; cur[:, j] = np.where(m, g, s); age[:, j] = np.where(m, y, 0)
    return cur, age
def ornek(A, f, P):
    q = (P - A.lo) / A.dx; q = np.clip(q, 0, A.n - 1.001); i = q.astype(int); t = (q - i).astype(np.float32); o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): o = o + f[i[:, 0] + a, i[:, 1] + b, i[:, 2] + c] * (t[:, 0] if a else 1 - t[:, 0]) * (t[:, 1] if b else 1 - t[:, 1]) * (t[:, 2] if c else 1 - t[:, 2])
    return o
def agla(A, f, ad, olcek, veri=None, konum=(0, 0, 0)):
    """alan -> Blender ağı. veri: {öznitelik: alan ya da sabit}; olcek: birim -> metre"""
    g = vdb.FloatGrid(1.5); g.copyFromArray(f); g.transform = vdb.createLinearTransform(voxelSize=1.0); P, T, Q = g.convertToPolygons(isovalue=0.0, adaptivity=0.0); P = A.lo + P.astype(np.float32) * A.dx
    if len(P) == 0: return None
    e = A.dx; N = np.stack([ornek(A, f, P + np.eye(3, dtype=np.float32)[i] * e) - ornek(A, f, P - np.eye(3, dtype=np.float32)[i] * e) for i in range(3)], 1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    tri = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]] + ([T] if len(T) else [])).astype(int); fn = np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]]); ters = (fn * N[tri[:, 0]]).sum() < 0
    if ters: Q = Q[:, ::-1]; T = T[:, ::-1] if len(T) else T
    return blag(ad, P, [Q, T], N, {k: (ornek(A, v, P) if isinstance(v, np.ndarray) else np.full(len(P), v, np.float32)) for k, v in (veri or {}).items()}, olcek, konum)
def blag(ad, P, yuz, N, veri, olcek, konum=(0, 0, 0)):
    me = bpy.data.meshes.new(ad); W = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1) * olcek + np.array(konum); me.vertices.add(len(P)); me.vertices.foreach_set("co", W.astype(np.float32).ravel()); li, st = [], []; o = 0
    for F in yuz:
        F = np.asarray(F)
        if len(F) == 0: continue
        li.append(F.ravel()); st.append(o + np.arange(len(F)) * F.shape[1]); o += F.size
    li = np.concatenate(li).astype(np.int32); st = np.concatenate(st).astype(np.int32); me.loops.add(len(li)); me.loops.foreach_set("vertex_index", li); me.polygons.add(len(st)); me.polygons.foreach_set("loop_start", st); me.update(calc_edges=True)
    if N is not None: a = me.attributes.new("nn", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", np.stack([N[:, 0], -N[:, 2], N[:, 1]], 1).astype(np.float32).ravel())
    v = np.zeros((len(P), 3), np.float32)
    for i, k in enumerate(("isi", "oyuk", "tur")): v[:, i] = veri.get(k, 0)
    a = me.attributes.new("vv", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", v.ravel()); me.polygons.foreach_set("use_smooth", np.ones(len(st), bool)); ob = bpy.data.objects.new(ad, me); bpy.context.scene.collection.objects.link(ob); return ob
# ------------------------------------------------------------------ anatomi
def kol(A, S, E, W, ic, ka=1.0, sis=1.0):
    """omuz S, dirsek E, bilek W; ic: pazı tarafı yönü. Kas gövdeleri köke yakın şişer, kirişe incelir"""
    S, E, W = map(lambda q: V3(*q), (S, E, W)); u = nrm(E - S); f = nrm(W - E); ic = nrm(np.asarray(ic, np.float32) - u * (np.asarray(ic, np.float32) @ u)); yan = np.cross(u, ic); L, M = np.linalg.norm(E - S), np.linalg.norm(W - E); p = lambda a, b=0, c=0: S + u * L * a + ic * b * ka + yan * c * ka
    A.kon(S, E, .42 * ka, .3 * ka, .2)
    for c, b in ((-.42, .12), (.0, -.05), (.42, .12)): A.yol([p(-.12, b * .3, c * .55), p(.14, b + .1 * (c == 0) - .1, c * 1.25), p(.36, b * .6, c * .75), p(.52, 0, c * .15)], [.26 * ka, .44 * ka * sis, .32 * ka * sis, .1 * ka], .1)
    A.yol([p(.22, .2, -.13), p(.5, .4, -.15), p(.74, .36, -.12), p(.98, .1, -.04)], [.14 * ka, .33 * ka * sis, .27 * ka * sis, .09 * ka], .07); A.yol([p(.22, .2, .16), p(.52, .36, .17), p(.76, .3, .13), p(.98, .1, .04)], [.13 * ka, .29 * ka * sis, .23 * ka * sis, .08 * ka], .07)
    A.yol([p(.12, -.26, -.2), p(.42, -.42, -.2), p(.68, -.34, -.12), p(1.0, -.2, 0)], [.15 * ka, .32 * ka * sis, .22 * ka, .09 * ka], .08); A.yol([p(.15, -.26, .2), p(.38, -.42, .22), p(.62, -.34, .15), p(1.0, -.2, 0)], [.15 * ka, .33 * ka * sis, .22 * ka, .09 * ka], .08)
    A.elp(E - ic * .2 * ka, (.2 * ka, .24 * ka, .2 * ka), .12)
    ub = nrm(-ic - f * (-ic @ f)) if abs(ic @ f) < .98 else yan; fy = np.cross(f, ub); q = lambda a, b=0, c=0: E + f * M * a + ub * b * ka + fy * c * ka
    A.kon(E, W, .33 * ka, .24 * ka, .15)
    for (b, c, r, uz) in ((.2, -.3, .34, .62), (.3, .12, .3, .72), (.02, .36, .36, .6), (-.26, .16, .33, .66), (-.26, -.2, .3, .74)): A.yol([q(-.06, b * .6, c * .6), q(.2, b * 1.25, c * 1.25), q(.42, b * 1.0, c * 1.0), q(uz, b * .62, c * .62), q(.98, b * .55, c * .55)], [.13 * ka, r * ka * sis, r * .86 * ka * sis, .12 * ka, .07 * ka], .06)
def el(A, W, d, n, sx, boy=1.0, kiv=(20, 25, 15), yay=.22, bas=(35, 20), kavra=None, k=.05, sivri=True, ince=1.0):
    """W bilek, d avuç yönü, n avuç içi normali, sx başparmak tarafı (+1/-1), kiv boğum açıları (listeyse parmak parmak)"""
    W = V3(*W); d = nrm(d); n = nrm(np.asarray(n, np.float32) - d * (np.asarray(n, np.float32) @ d)); s_ = np.cross(d, n) * sx; b = boy; at = lambda a, c=0, e=0: W + d * a * b + s_ * c * b + n * e * b
    for i, c in enumerate((.33, .11, -.12, -.33)): A.yol([at(-.1, c * .5, -.04), at(.45, c * .85, -.09), at(.98, c * 1.1, -.04)], [.2 * b, .17 * b, .185 * b], .1)
    A.elp(at(.42, .0, .1), (.42 * b, .36 * b, .15 * b), .12, x=d, y=s_); A.elp(at(.3, .3, .16), (.36 * b, .2 * b, .19 * b), .08, x=d + s_ * .35, y=s_)
    uz = (.92, 1.02, .97, .78); say = []
    for i, c in enumerate((.36, .12, -.13, -.36)):
        kv = kiv[i] if isinstance(kiv[0], (list, tuple)) else kiv; g = at(1.0, c * 1.08, -.04); y = d * math.cos(yay * c * 2) + s_ * math.sin(yay * c * 2); y = nrm(y); an = 0; r = .165 * b * ince; A.elp(g - n * .04 * b, (.19 * b * ince,) * 3, .05)
        for j, (l, a) in enumerate(zip((.56, .42, .56 if sivri else .4), kv)):
            an += math.radians(a); e = y * math.cos(an) + n * math.sin(an); h = g + e * l * uz[i] * b; r2 = r * (.86 if j < 2 else (.18 if sivri else .7)); A.kon(g, h, r, r2, k); 
            if j < 2: A.elp(h - (n * math.cos(an) - y * math.sin(an)) * .03 * b, (r * (1.06 if ince == 1 else 1.0),) * 3, .04)
            say.append((g, h)); g = h; r = r * .88
    g = at(.22, .36, .1); y = nrm(d * .55 + s_ * .8 + n * .25); an = 0
    for j, (l, a) in enumerate(zip((.5, .44, .42), (0,) + tuple(bas))): an += math.radians(a); y2 = nrm(y * math.cos(an) + nrm(n * .75 + d * .5 - s_ * .5) * math.sin(an)); h = g + y2 * l * b; r = (.21, .175, .15)[j] * b * (ince + 1) / 2; A.kon(g, h, r, r * (.85 if j < 2 else .2), k); g = h
def bacak(A, H, K, F, on=(0, 0, 1), ka=1.0):
    H, K, F = map(lambda q: V3(*q), (H, K, F)); u = nrm(K - H); L = np.linalg.norm(K - H); o = nrm(np.asarray(on, np.float32) - u * (np.asarray(on, np.float32) @ u)); y = np.cross(u, o); p = lambda a, b=0, c=0: H + u * L * a + o * b * ka + y * c * ka
    A.kon(H, K, .6 * ka, .36 * ka, .2)
    for b, c, r in ((.34, 0, .42), (.16, .4, .42), (.16, -.4, .42), (-.32, .22, .4), (-.32, -.22, .4)): A.yol([p(0, b * .6, c * .6), p(.32, b * 1.1, c), p(.66, b, c * .85), p(.98, b * .5, c * .3)], [.24 * ka, r * ka, r * .82 * ka, .14 * ka], .1)
    A.elp(K + o * .24 * ka, (.26 * ka, .3 * ka, .22 * ka), .1); v = nrm(F - K); M = np.linalg.norm(F - K); o2 = nrm(o - v * (o @ v)); y2 = np.cross(v, o2); q = lambda a, b=0, c=0: K + v * M * a + o2 * b * ka + y2 * c * ka; A.kon(K, F, .33 * ka, .2 * ka, .15)
    for b, c, r in ((-.3, .2, .34), (-.3, -.2, .36), (.14, .12, .22)): A.yol([q(.02, b * .5, c * .5), q(.26, b * 1.15, c), q(.5, b * .8, c * .8), q(.95, b * .3, 0)], [.14 * ka, r * ka, r * .75 * ka, .07 * ka], .08)

# ------------------------------------------------------------------ alev dilleri
def dil(A, kok, yon0, r, L, rg, yat=(0, 1, -.35), sway=.22, faz=0.0, sure=0.0, kes=0.0, k=.1, kat=0, cocuk=2, sivrikok=0):
    """tek alev dili: kökte bedenle kaynaşan, S kıvrımlı, iğne uçlu. kes>0: dip kısmı boşalır, dil kopup yükselir"""
    kok = V3(*kok); y0, y1 = nrm(yon0), nrm(yat); a = nrm(np.cross(y1, rg.normal(size=3))); b = np.cross(y1, a); n = 13; P = []; p = kok.copy(); q = rg.uniform(.7, 1.3); f2 = rg.uniform(0, 6.28); hook = rg.uniform(-1, 1)
    for i in range(n):
        u = i / (n - 1); d = nrm(y0 * (1 - yumusak(0, .45, u)) + y1 * yumusak(0, .45, u) * 1.2 + a * sway * 3.2 * math.cos(u * 5.2 * q - sure * 3.0 + faz) * (.3 + u) + b * sway * 1.6 * math.cos(u * 4.1 - sure * 2.3 + f2) * (.3 + u) + a * hook * .5 * max(0, u - .7)); P.append(p.copy()); p = p + d * L / (n - 1)
    R = [r * (1 - u) ** .85 * (1 + .28 * math.sin(3.1 * u * q + .6)) + .003 for u in [i / (n - 1) for i in range(n)]]
    i0 = int(kes * n)
    if i0: P = P[i0:]; R = [w * min(1, .06 + (j / 6) ** .8) for j, w in enumerate(R[i0:])]
    if sivrikok: R = [w * (.25 + .75 * yumusak(0, sivrikok, j / (len(R) - 1))) for j, w in enumerate(R)]
    m = len(P)
    for i in range(m - 1):
        for h in (0, .5):
            u0, u1 = (i + h) / (m - 1), (i + h + .5) / (m - 1); A.t0, A.t1 = [(i0 + (m - 1) * w) / (n - 1) for w in (u0, u1)]; A.kon(cr(P, u0), cr(P, u1), max(.003, cr(R, u0)), max(.003, cr(R, u1)), min(k, r * .6))
    if kat < 2:
        for _ in range(rg.integers(0, cocuk + 1)):
            j = int(rg.integers(2, max(3, m - 5))) if m > 7 else 1; yan = nrm(P[min(j + 1, m - 1)] - P[j - 1]) * .7 + a * rg.choice([-1, 1]) * .8 + b * rg.uniform(-.5, .5); dil(A, P[j], yan, r * rg.uniform(.35, .6) * (1 - j / m * .5), L * rg.uniform(.3, .55), rg, y1, sway * 1.2, faz + rg.uniform(0, 6), sure, 0, k, kat + 1, 1)

def kesitli(C, E, T, W, m=8):
    """silah gövdesi: her noktada C merkez, E genişlik yönü, T kalınlık yönü, W=(g0,g1,th,yuvarlaklık). döner: köşe, yüz"""
    P, F = [], []; n = len(C)
    for c, e, t, (g0, g1, th, yv) in zip(C, E, T, W):
        for j in range(m):
            a = 2 * math.pi * j / m; ca, sa = math.cos(a), math.sin(a); u = (g1 if ca >= 0 else g0) * ca; d = (1 - abs(ca) ** 1.25) * np.sign(sa) if yv < .5 else sa; P.append(c + e * u + t * th * d)
    for i in range(n - 1):
        for j in range(m): a, b = i * m + j, i * m + (j + 1) % m; F.append((a, b, b + m, a + m))
    return np.array(P, np.float32), np.array(F)
