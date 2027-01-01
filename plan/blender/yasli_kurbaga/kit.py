"""Cagri yaratiklari ortak uretim kiti: SDF heykel -> tek mesh -> boyali atlas -> iskelet -> hareket -> glb.
Eksen: Blender Z yukari, on +Y, sag +X (glTF/Godot: +Y yukari, on -Z). 1 birim = 1 m, 30 fps."""
import bpy, bmesh, math, os, sys, json, random, time
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # .../cagri
FPS = 30
T0 = time.time()


def log(*a):
    print("KIT %.0fs" % (time.time() - T0), *a, flush=True)


def A(*v):
    return np.array(v, dtype=np.float64)


def V(*a):
    return Vector(a if len(a) > 1 else a[0])


def unit(v):
    v = np.asarray(v, dtype=np.float64)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def spline(pts, n):
    """catmull-rom, n+1 esit aralikli nokta (nokta boyutu serbest: yaricap vb. da tasinir)"""
    P = np.asarray(pts, dtype=np.float64)
    if P.ndim == 1:
        P = P[:, None]
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(Q) - 2):
        for t in np.linspace(0, 1, 24, endpoint=False):
            a, b, c, d = Q[i - 1], Q[i], Q[i + 1], Q[i + 2]
            out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(P[-1]); out = np.array(out)
    m = min(3, out.shape[1])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(out[:, :m], axis=0), axis=1))])
    g = np.linspace(0, s[-1], n + 1)
    return np.stack([np.interp(g, s, out[:, k]) for k in range(out.shape[1])], 1)


def frames_along(P, up=(0, 0, 1)):
    """T, yan (S), ust (U) cerceveleri"""
    T = unit(np.gradient(P, axis=0))
    up = np.asarray(up, float)
    if up.ndim == 1:
        up = np.repeat(up[None], len(P), 0)
    S = np.cross(T, up)
    bad = np.linalg.norm(S, axis=1) < 1e-3
    S[bad] = np.cross(T[bad], np.array([0, 1, 0.01]))
    S = unit(S); U = np.cross(S, T)
    return T, S, U


# ------------------------------------------------------------------ gurultu
def _h(ix, iy, iz, seed):
    n = (ix * 374761393 + iy * 668265263 + iz * 2147483647 + seed * 1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0


def noise(P, sc=1.0, seed=0):
    Q = np.asarray(P, dtype=np.float64) * sc + 1000.0
    I = np.floor(Q).astype(np.int64); F = Q - I; F = F * F * (3 - 2 * F)
    r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = np.abs(1 - dx - F[..., 0]) * np.abs(1 - dy - F[..., 1]) * np.abs(1 - dz - F[..., 2])
                r = r + w * _h(I[..., 0] + dx, I[..., 1] + dy, I[..., 2] + dz, seed)
    return r


def fbm(P, sc=1.0, oct=3, seed=0):
    r = 0; a = 0.5; s = 0
    for i in range(oct):
        r = r + a * noise(P, sc * 2.03 ** i, seed + i * 17); s += a; a *= 0.5
    return r / s


def worley(P, sc=1.0, seed=0):
    """en yakin iki hucre uzakligi + hucre kimligi (0..1)"""
    Q = np.asarray(P, dtype=np.float64) * sc + 500.0
    I = np.floor(Q).astype(np.int64)
    d1 = np.full(len(Q), 9.0); d2 = np.full(len(Q), 9.0); cid = np.zeros(len(Q))
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                J = I + (dx, dy, dz)
                c = J + np.stack([_h(J[:, 0], J[:, 1], J[:, 2], seed + k) for k in (1, 2, 3)], 1)
                d = np.linalg.norm(Q - c, axis=1)
                near = d < d1
                d2 = np.where(near, d1, np.minimum(d2, d)); cid = np.where(near, _h(J[:, 0], J[:, 1], J[:, 2], seed + 9), cid)
                d1 = np.minimum(d1, d)
    return d1, d2, cid


# ------------------------------------------------------------------ SDF heykel
def smin(a, b, k):
    if k <= 1e-6:
        return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * h * k / 6.0


class Sculpt:
    def __init__(self):
        self.pr = []

    def _add(self, fn, lo, hi, k, op, tag, bones):
        self.pr.append(dict(fn=fn, lo=np.asarray(lo, float), hi=np.asarray(hi, float), k=k, op=op, tag=tag,
                            bones=[bones] if isinstance(bones, str) else bones))

    def ell(self, c, r, tag, bones, k=0.6, rot=None, op="add"):
        c = np.asarray(c, float); r = np.asarray(r, float)
        Rm = np.eye(3) if rot is None else np.array(Matrix.Rotation(math.radians(rot[2]), 3, 'Z') @ Matrix.Rotation(math.radians(rot[0]), 3, 'X') @ Matrix.Rotation(math.radians(rot[1]), 3, 'Y'))

        def fn(P):
            q = (P - c) @ Rm
            k0 = np.sqrt(((q / r) ** 2).sum(-1)); k1 = np.sqrt(((q / (r * r)) ** 2).sum(-1))
            return k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)
        e = np.abs(Rm) @ r
        self._add(fn, c - e, c + e, k, op, tag, bones)

    def tube(self, pts, rads, tag, bones, k=0.4, n=None, up=(0, 0, 1), op="add"):
        """egri boyunca degisen elips kesitli govde. rads: [(yan, ust)] ya da [r]"""
        R = np.asarray([(x, x) if np.isscalar(x) else x for x in rads], float)
        P = np.asarray(pts, float)
        if n is None:
            n = max(6, (len(P) - 1) * 5)
        C = spline(np.hstack([P, R]), n)
        c, r = C[:, :3], np.maximum(C[:, 3:], 0.02)
        T, S, U = frames_along(c, up)

        def fn(Q):
            best = np.full(Q.shape[:-1], 1e3)
            for i in range(len(c) - 1):
                ab = c[i + 1] - c[i]; L2 = ab @ ab
                t = np.clip(((Q - c[i]) @ ab) / L2, 0, 1)
                q = Q - c[i] - t[..., None] * ab
                ra = r[i, 0] + (r[i + 1, 0] - r[i, 0]) * t; rb = r[i, 1] + (r[i + 1, 1] - r[i, 1]) * t
                m = np.minimum(ra, rb)
                s_ = unit(S[i] + S[i + 1]); u_ = unit(U[i] + U[i + 1]); t_ = unit(ab)
                qs = (q @ s_) / ra; qu = (q @ u_) / rb; qt = (q @ t_) / m
                d = (np.sqrt(qs * qs + qu * qu + qt * qt) - 1.0) * m
                best = np.minimum(best, d)
            return best
        mr = r.max()
        self._add(fn, c.min(0) - mr, c.max(0) + mr, k, op, tag, bones)

    def custom(self, fn, lo, hi, tag, bones, k=0.3, op="add"):
        self._add(fn, lo, hi, k, op, tag, bones)

    def mesh(self, vox):
        import pyopenvdb as vdb
        adds = [p for p in self.pr if p["op"] == "add"]
        lo = np.min([p["lo"] for p in adds], 0) - 4 * vox; hi = np.max([p["hi"] for p in adds], 0) + 4 * vox
        n = np.ceil((hi - lo) / vox).astype(int) + 1
        ax = [lo[i] + np.arange(n[i]) * vox for i in range(3)]
        D = np.full(n, 3.0, dtype=np.float32)
        for p in self.pr:
            m = p["k"] + 3 * vox
            a = np.clip(np.floor((p["lo"] - m - lo) / vox).astype(int), 0, n - 1); b = np.clip(np.ceil((p["hi"] + m - lo) / vox).astype(int) + 1, 1, n)
            if np.any(b <= a):
                continue
            G = np.stack(np.meshgrid(ax[0][a[0]:b[0]], ax[1][a[1]:b[1]], ax[2][a[2]:b[2]], indexing='ij'), -1)
            d = p["fn"](G).astype(np.float32)
            sl = (slice(a[0], b[0]), slice(a[1], b[1]), slice(a[2], b[2]))
            if p["op"] == "add":
                D[sl] = smin(D[sl], d, p["k"])
            else:
                D[sl] = -smin(-D[sl], d, p["k"])
        g = vdb.FloatGrid(3.0); g.copyFromArray(D)
        pts, tris, quads = g.convertToPolygons(isovalue=0.0, adaptivity=0.0)
        pts = np.asarray(pts, float) * vox + lo
        F = [tuple(f) for f in tris] + [tuple(f) for f in quads]
        log("sdf", tuple(n), "kose", len(pts))
        return pts, F


def mesh_obj(name, P, F, col=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in P], [], [tuple(int(i) for i in f) for f in F]); me.update()
    o = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(o)
    return o


def apply_mods(o):
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); old = o.data; o.data = me
    bpy.data.meshes.remove(old)


def get_np(me):
    n = len(me.vertices); P = np.zeros(n * 3); me.vertices.foreach_get("co", P)
    N = np.zeros(n * 3); me.vertices.foreach_get("normal", N)
    return P.reshape(-1, 3), N.reshape(-1, 3)


def tris_of(me):
    me.calc_loop_triangles()
    t = np.zeros(len(me.loop_triangles) * 3, dtype=np.int64); me.loop_triangles.foreach_get("vertices", t)
    return t.reshape(-1, 3)


def sculpt_to_mesh(sc, vox, target, disp=None, dens=None, smooth=3):
    P, F = sc.mesh(vox)
    o = mesh_obj("_sc", P, F)
    bm = bmesh.new(); bm.from_mesh(o.data)
    seen = set(); isls = []          # kopuk kucuk adalari at
    bm.verts.ensure_lookup_table()
    for v in bm.verts:
        if v.index in seen:
            continue
        st = [v]; seen.add(v.index); isl = [v]
        while st:
            x = st.pop()
            for e in x.link_edges:
                w = e.other_vert(x)
                if w.index not in seen:
                    seen.add(w.index); st.append(w); isl.append(w)
        isls.append(isl)
    isls.sort(key=len, reverse=True)
    for isl in isls[1:]:
        bmesh.ops.delete(bm, geom=isl, context='VERTS')
    if len(isls) > 1:
        log("kopuk ada", [len(b) for b in isls[1:6]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free()
    m = o.modifiers.new("s", 'SMOOTH'); m.factor = 0.5; m.iterations = smooth
    apply_mods(o)
    if disp:
        P, N = get_np(o.data); P = P + N * disp(P, N)[:, None]
        o.data.vertices.foreach_set("co", P.ravel()); o.data.update()
    nt = len(tris_of(o.data))
    if dens:
        md = o.modifiers.new("d", 'DECIMATE'); md.ratio = target * 1.5 / nt
        vg = o.vertex_groups.new(name="dens"); w = np.clip(dens(get_np(o.data)[0]), 0, 1)
        for i, x in enumerate(w):
            vg.add([i], float(1 - x * 0.75), 'REPLACE')
        md.vertex_group = "dens"; md.vertex_group_factor = 1.0; apply_mods(o); o.vertex_groups.clear()
    n1 = len(tris_of(o.data)); md = o.modifiers.new("d", 'DECIMATE'); md.ratio = min(1.0, target / n1)
    o.modifiers.new("t", 'TRIANGULATE'); apply_mods(o); log("ara", n1)
    P, N = get_np(o.data); T = tris_of(o.data)
    bpy.data.objects.remove(o)
    log("heykel", nt, "->", len(T))
    return P, T


# ------------------------------------------------------------------ parca (levha, tuy, yaprak, dis...) toplayici
class Parts:
    """her parca: P, T(ri), etiket, agirlik {kemik: dizi/sayi}, loc (N,3) parca-ici koordinat"""
    def __init__(self):
        self.L = []

    def add(self, P, T, tag, w, loc=None):
        P = np.asarray(P, float); T = np.asarray(T, int)
        W = {b: (np.full(len(P), float(x)) if np.isscalar(x) else np.asarray(x, float)) for b, x in (w if isinstance(w, dict) else {w: 1.0}).items()}
        self.L.append((P, T, tag, W, np.zeros((len(P), 3)) if loc is None else np.asarray(loc, float)))

    def ntri(self):
        return sum(len(x[1]) for x in self.L)


def fix_wind(P, T):
    """kapali / kapaliya yakin parcada yuzleri disa cevir (isaretli hacim)"""
    c = P.mean(0); a, b, d = P[T[:, 0]] - c, P[T[:, 1]] - c, P[T[:, 2]] - c
    return T[:, ::-1] if np.einsum('ij,ij->i', a, np.cross(b, d)).sum() < 0 else T


def tube_mesh(pts, rads, ring=8, n=None, up=(0, 0, 1), cap=True, twist=0.0, shape=None):
    """-> P, T, loc(u boyunca, aci/2pi, 0). rads [(yan, ust)]"""
    R = np.asarray([(x, x) if np.isscalar(x) else x for x in rads], float)
    n = n or (len(pts) - 1) * 3
    C = spline(np.hstack([np.asarray(pts, float), R]), n); c, r = C[:, :3], np.maximum(C[:, 3:], 0.002)
    _, S, U = frames_along(c, up)
    P = []; loc = []
    for i in range(n + 1):
        for j in range(ring):
            a = 2 * math.pi * j / ring + twist * i / n
            m = shape(i / n, a) if shape else 1.0
            P.append(c[i] + S[i] * math.cos(a) * r[i, 0] * m + U[i] * math.sin(a) * r[i, 1] * m); loc.append((i / n, j / ring, 0))
    F = []
    for i in range(n):
        for j in range(ring):
            j2 = (j + 1) % ring
            F += [(i * ring + j, (i + 1) * ring + j, (i + 1) * ring + j2), (i * ring + j, (i + 1) * ring + j2, i * ring + j2)]
    if cap:
        for e, i in ((0, 0), (1, n)):
            k = len(P); P.append(c[i]); loc.append((e, 0, 0))
            for j in range(ring):
                j2 = (j + 1) % ring
                F.append((k, i * ring + j, i * ring + j2) if e == 0 else (k, i * ring + j2, i * ring + j))
    P = np.array(P); T = np.array(F)
    return P, fix_wind(P, T), np.array(loc)


def slab(outline, thick, top=None, bot=None, inset=0.75):
    """2B cokgen (xy) -> kenari pahli kapali levha. loc = (x, y, 0 ust / 1 kenar / 2 alt)"""
    O = np.asarray(outline, float); n = len(O); c = O.mean(0)
    top = top or (lambda q: np.full(len(q), thick)); bot = bot or (lambda q: np.zeros(len(q)))
    P = []; loc = []; F = []

    def ring(sc_, zf, tagz, dz=0.0):
        q = c + (O - c) * sc_; z = zf(q) + dz; i0 = len(P)
        for a, zz in zip(q, z):
            P.append((a[0], a[1], zz)); loc.append((a[0], a[1], tagz))
        return i0
    idx = [ring(0.4, top, 0), ring(inset, top, 0), ring(1.0, top, 0.6, -thick * 0.28), ring(0.97, bot, 1.4, thick * 0.12), ring(0.6, bot, 2)]
    for a, b in zip(idx[:-1], idx[1:]):
        for j in range(n):
            j2 = (j + 1) % n
            F += [(a + j, b + j, b + j2), (a + j, b + j2, a + j2)]
    k = len(P); P.append((c[0], c[1], float(top(c[None])[0]))); loc.append((c[0], c[1], 0))
    for j in range(n):
        F.append((k, idx[0] + j, idx[0] + (j + 1) % n))
    k = len(P); P.append((c[0], c[1], float(bot(c[None])[0]))); loc.append((c[0], c[1], 2))
    for j in range(n):
        F.append((k, idx[-1] + (j + 1) % n, idx[-1] + j))
    P = np.array(P); T = np.array(F)
    return P, fix_wind(P, T), np.array(loc)


def blade(L, W, nseg=5, curve=0.0, cup=0.15, thick=0.03, wfn=None):
    """iki yuzlu ince yaprak / tuy: +y boyunca L, yarim en W*wfn(u), z yukari. loc=(u, v -1..1, yuz)"""
    wfn = wfn or (lambda u: math.sin(math.pi * min(1, u * 0.93 + 0.07)) ** 0.7)
    P = []; loc = []; F = []
    for side in (0, 1):
        o = len(P)
        for i in range(nseg + 1):
            u = i / nseg; w = max(0.004, W * wfn(u)); z = curve * L * u * u
            for v in (-1, 0, 1):
                P.append((v * w, L * u, z - cup * w * abs(v) - (thick if side else 0) * (1 if v == 0 else 0.15))); loc.append((u, v, side))
        for i in range(nseg):
            for j in range(2):
                a = o + i * 3 + j; b = a + 3
                q = [(a, a + 1, b + 1), (a, b + 1, b)]
                F += q if side == 0 else [t[::-1] for t in q]
    return np.array(P), np.array(F), np.array(loc)


def place(P, origin, y, z):
    """yerel (x, y ileri, z ust) -> dunya"""
    y = unit(y); z = np.asarray(z, float); z = unit(z - y * (z @ y)); x = np.cross(y, z)
    return np.asarray(origin) + P[:, :1] * x + P[:, 1:2] * y + P[:, 2:3] * z


# ------------------------------------------------------------------ agirlik
def seg_d(P, a, b):
    ab = b - a; t = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-9), 0, 1)
    return np.linalg.norm(P - a - t[:, None] * ab, axis=1)


def nbr_smooth(T, n, X, it):
    E = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); E = np.vstack([E, E[:, ::-1]])
    deg = np.maximum(np.bincount(E[:, 0], minlength=n).astype(float), 1).reshape(-1, *([1] * (X.ndim - 1)))
    for _ in range(it):
        S = np.zeros_like(X); np.add.at(S, E[:, 0], X[E[:, 1]])
        X = 0.5 * X + 0.5 * S / deg
    return X


def vnormals(P, T):
    n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); N = np.zeros_like(P)
    for j in range(3):
        np.add.at(N, T[:, j], n)
    return unit(N)


def components(P, T, mask):
    """maskeli koselerin bagli bilesen numarasi (-1 maske disi)"""
    lab = np.where(mask, np.arange(len(P)), -1); E = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); E = E[mask[E[:, 0]] & mask[E[:, 1]]]
    while True:
        o = lab.copy(); m = np.minimum(lab[E[:, 0]], lab[E[:, 1]]); np.minimum.at(lab, E[:, 0], m); np.minimum.at(lab, E[:, 1], m)
        if (o == lab).all():
            return lab


def near(P, q):
    return int(np.linalg.norm(P - np.asarray(q, float), axis=1).argmin())


def skin_sculpt(sc, P, T, bdef, soft=0.25, it=6, power=4):
    """heykel kosesi -> kemik agirligi + en yakin ilkel etiketi"""
    names = [b[0] for b in bdef]; ix = {n: i for i, n in enumerate(names)}
    H = {b[0]: np.array(b[1], float) for b in bdef}; Tl = {b[0]: np.array(b[2], float) for b in bdef}
    pr = [p for p in sc.pr if p["op"] == "add"]
    D = np.stack([p["fn"](P) for p in pr], 1); dm = D.min(1, keepdims=True)
    wp = np.exp(-(D - dm) / soft); wp[wp < 0.02] = 0; wp /= wp.sum(1, keepdims=True)
    W = np.zeros((len(P), len(names)))
    for i, p in enumerate(pr):
        act = wp[:, i] > 0
        if not act.any():
            continue
        Q = P[act]; w = np.stack([1.0 / (seg_d(Q, H[b], Tl[b]) + 0.02) ** power for b in p["bones"]], 1); w /= w.sum(1, keepdims=True)
        for j, b in enumerate(p["bones"]):
            W[act, ix[b]] += wp[act, i] * w[:, j]
    W = nbr_smooth(T, len(P), W, it)
    tags = np.array([p["tag"] for p in pr])[D.argmin(1)]
    return W, tags


# ------------------------------------------------------------------ birlestirme, UV, texel haritasi
class Model:
    def __init__(self, name, bdef):
        self.name = name; self.bdef = bdef; self.bn = [b[0] for b in bdef]; self.ix = {n: i for i, n in enumerate(self.bn)}
        self.P = np.zeros((0, 3)); self.T = np.zeros((0, 3), int); self.W = np.zeros((0, len(self.bn))); self.loc = np.zeros((0, 3))
        self.tag = np.zeros(0, dtype="U16"); self.pid = np.zeros(0, int); self.np_ = 0; self.vtag = np.zeros(0, dtype="U16")

    def add(self, P, T, W, tags, loc=None):
        o = len(self.P); n = len(P); T = np.asarray(T)
        vt = np.full(n, tags, dtype="U16") if isinstance(tags, str) else np.asarray(tags, dtype="U16")
        self.P = np.vstack([self.P, P]); self.T = np.vstack([self.T, T + o]); self.W = np.vstack([self.W, W])
        self.loc = np.vstack([self.loc, np.zeros((n, 3)) if loc is None else loc])
        self.tag = np.concatenate([self.tag, vt[T[:, 0]]]); self.vtag = np.concatenate([self.vtag, vt])
        self.pid = np.concatenate([self.pid, np.full(len(T), self.np_)]); self.np_ += 1

    def add_parts(self, parts):
        for P, T, tag, w, loc in parts.L:
            W = np.zeros((len(P), len(self.bn)))
            for b, x in w.items():
                W[:, self.ix[b]] += x
            self.add(P, T, W, tag, loc)

    def finish(self, tex=2048, uvboost=None, ao_rays=28, ao_dist=None, ayir=None):
        """tek mesh + normal + AO + egrilik + UV + texel konumlari"""
        self.tex = tex
        o = mesh_obj(self.name, self.P, self.T); me = o.data; self.obj = o
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.update()
        _, N = get_np(me); self.N = N
        n = len(self.P); size = np.ptp(self.P, axis=0).max()
        E = np.vstack([self.T[:, [0, 1]], self.T[:, [1, 2]], self.T[:, [2, 0]]]); E = np.vstack([E, E[:, ::-1]])
        d = self.P[E[:, 1]] - self.P[E[:, 0]]; L = np.linalg.norm(d, axis=1) + 1e-6
        c = np.zeros(n); np.add.at(c, E[:, 0], -(d * N[E[:, 0]]).sum(1) / L); self.curv = c / np.maximum(np.bincount(E[:, 0], minlength=n), 1)
        self.curv = nbr_smooth(self.T, n, self.curv, 1)
        self.bvh = bvh = BVHTree.FromPolygons([tuple(p) for p in self.P], [tuple(int(x) for x in t) for t in self.T])
        ad = ao_dist or size * 0.12
        rng = np.random.default_rng(3); dirs = unit(rng.normal(size=(ao_rays, 3)))
        ao = np.zeros(n)
        for i in range(n):
            nn = N[i]; p = Vector(self.P[i] + nn * size * 0.0012); h = 0.0; w = 0.0
            cs = dirs @ nn
            for dv, c_ in zip(dirs, cs):
                q = dv if c_ > 0 else -dv; c_ = abs(c_)
                r = bvh.ray_cast(p, Vector(q), ad); w += c_
                if r[0] is not None:
                    h += c_ * (1 - (r[3] / ad) ** 0.7 * 0.8)
            ao[i] = 1 - h / w
        self.ao = nbr_smooth(self.T, n, ao, 2)
        log("ao", "ucgen", len(self.T))
        Pu = self.P.copy()               # onemli bolgeye (yuz) fazla texel: UV icin gecici buyutme
        for (cen, rad, g) in (uvboost or []):
            q = Pu - np.asarray(cen); f = 1 + g * sstep(rad * 1.3, rad * 0.8, np.linalg.norm(q, axis=1)); Pu = np.asarray(cen) + q * f[:, None]
        me.vertices.foreach_set("co", Pu.ravel()); me.update()
        bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = o; o.select_set(True)
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        if ayir is None:
            bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=2.5 / tex, margin_method='ADD')
        else:                            # ic (agiz) ve dis yuz ayri acilir: ayni yone bakan ic / dis yuz ust uste binmesin
            fm = np.asarray(ayir, float)[self.T].mean(1) > 0.5; bpy.ops.mesh.select_mode(type='FACE')
            for k in (True, False):
                bpy.ops.object.mode_set(mode='OBJECT'); o.data.vertices.foreach_set("select", np.zeros(n, bool)); o.data.edges.foreach_set("select", np.zeros(len(o.data.edges), bool)); o.data.polygons.foreach_set("select", fm == k); bpy.ops.object.mode_set(mode='EDIT')
                bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=2.5 / tex, margin_method='ADD')
            bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=2.5 / tex, margin_method='ADD', rotate=True)
        bpy.ops.object.mode_set(mode='OBJECT'); me = o.data
        me.vertices.foreach_set("co", self.P.ravel()); me.update()
        uv = np.zeros(len(me.loops) * 2); me.uv_layers[0].data.foreach_get("uv", uv); self.uv = uv.reshape(-1, 3, 2)
        lv = np.zeros(len(me.loops), np.int64); me.loops.foreach_get("vertex_index", lv); assert (lv.reshape(-1, 3) == self.T).all()
        self._raster(); log("uv doluluk %.2f" % (len(self.px) / tex ** 2))

    def _raster(self):
        S = self.tex; U = self.uv * S - 0.5
        ow = np.full(S * S, -1, dtype=np.int32); B = np.zeros((S * S, 3), dtype=np.float32)
        for i in range(len(U)):
            a, b, c = U[i]
            x0 = max(0, int(math.floor(min(a[0], b[0], c[0]) - 0.6))); x1 = min(S - 1, int(math.ceil(max(a[0], b[0], c[0]) + 0.6)))
            y0 = max(0, int(math.floor(min(a[1], b[1], c[1]) - 0.6))); y1 = min(S - 1, int(math.ceil(max(a[1], b[1], c[1]) + 0.6)))
            det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(det) < 1e-9 or x1 < x0 or y1 < y0:
                continue
            xs = np.arange(x0, x1 + 1); ys = np.arange(y0, y1 + 1)[:, None]
            w1 = ((xs - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (ys - a[1])) / det
            w2 = ((b[0] - a[0]) * (ys - a[1]) - (xs - a[0]) * (b[1] - a[1])) / det
            w0 = 1 - w1 - w2; tol = 0.8 / max(1.0, math.sqrt(abs(det)))
            m = (w0 > -tol) & (w1 > -tol) & (w2 > -tol)
            yy, xx = np.nonzero(m); k = (yy + y0) * S + xx + x0
            q = np.stack([w0[m], w1[m], w2[m]], 1)
            sel = (q.min(1) >= 0) | (ow[k] < 0)
            ow[k[sel]] = i; B[k[sel]] = np.clip(q[sel], 0, 1)
        self.px = np.nonzero(ow >= 0)[0]; t = ow[self.px]; b = B[self.px]; b /= b.sum(1, keepdims=True)
        tv = self.T[t]; f = lambda X: np.einsum('ij,ij...->i...', b, X[tv])
        self._f = f
        self.t = dict(P=f(self.P), N=unit(f(self.N)), loc=f(self.loc), ao=f(self.ao), curv=f(self.curv), tag=self.tag[t], pid=self.pid[t], tri=t)

    def vm(self, *tags, it=2):
        """etiketin yumusak kose maskesi (testere dissiz renk siniri)"""
        return self._f(nbr_smooth(self.T, len(self.P), np.isin(self.vtag, tags).astype(float), it))

    def texel(self, X):
        return self._f(X)

    def save_tex(self, name, C, d, pad=10, size=None):
        S = self.tex; im = np.zeros((S, S, 3), np.float32); ok = np.zeros((S, S), bool)
        im.reshape(-1, 3)[self.px] = np.clip(C, 0, 1); ok.reshape(-1)[self.px] = True
        for _ in range(pad):
            for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)):
                r = np.roll(ok, sh, ax) & ~ok
                if r.any():
                    im[r] = np.roll(im, sh, ax)[r]; ok |= r
        im[~ok] = C.mean(0)
        if size and size < S:
            k = S // size; im = im.reshape(size, k, size, k, 3).mean((1, 3))
        os.makedirs(d, exist_ok=True)
        return save_png(os.path.join(d, name + ".png"), im)


def save_png(path, im, alpha=None):
    h, w = im.shape[:2]; nm = os.path.basename(path)
    g = bpy.data.images.new("_tmp_" + nm, w, h, alpha=alpha is not None); a = np.ones((h, w, 4), np.float32); a[..., :3] = np.clip(im, 0, 1)
    if alpha is not None:
        a[..., 3] = np.clip(alpha, 0, 1)
    g.pixels.foreach_set(a.ravel()); g.filepath_raw = path; g.file_format = 'PNG'; g.save()
    bpy.data.images.remove(g); g = bpy.data.images.load(path, check_existing=False); g.name = nm
    if alpha is not None:
        g.alpha_mode = 'CHANNEL_PACKED'
    return g


def mat_tex(name, img, emit=0.0, alpha=False, img_e=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img
    nt.links.new(t.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 1.0
    b.inputs["Specular IOR Level"].default_value = 0.0
    if emit > 0:
        te = t
        if img_e is not None:
            te = nt.nodes.new("ShaderNodeTexImage"); te.image = img_e
        nt.links.new(te.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    if alpha:
        nt.links.new(t.outputs[1], b.inputs["Alpha"]); m.surface_render_method = 'BLENDED'; m.use_backface_culling = False
    else:
        m.use_backface_culling = True
    return m


# ------------------------------------------------------------------ iskelet
def build_arm(name, bdef):
    ad = bpy.data.armatures.new(name); arm = bpy.data.objects.new(name, ad); bpy.context.scene.collection.objects.link(arm)
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = arm; arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n, h, t, p in bdef:
        e = ad.edit_bones.new(n); e.head = V(h); e.tail = V(t); e.roll = 0
        if p:
            e.parent = ad.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'
    return arm


def bind(o, arm, W, bn, maxinf=4):
    W = W.copy(); k = np.argsort(-W, axis=1)[:, maxinf:]; np.put_along_axis(W, k, 0, axis=1); W[W < 0.01] = 0
    s = W.sum(1); assert (s > 0).all(), "agirliksiz kose %d" % (s <= 0).sum()
    W /= s[:, None]
    for j, n in enumerate(bn):
        vg = o.vertex_groups.new(name=n)
        for i in np.nonzero(W[:, j])[0]:
            vg.add([int(i)], float(W[i, j]), 'REPLACE')
    o.parent = arm; m = o.modifiers.new("Armature", 'ARMATURE'); m.object = arm
    return W


def qx(d): return Quaternion((1, 0, 0), math.radians(d))
def qy(d): return Quaternion((0, 1, 0), math.radians(d))
def qz(d): return Quaternion((0, 0, 1), math.radians(d))


def curve(keys, f):
    """anahtarlar [(kare, deger)] -> tekduze hermite (asma yok)"""
    if f <= keys[0][0]:
        return keys[0][1]
    if f >= keys[-1][0]:
        return keys[-1][1]

    def tan(a, b):
        return 0.0 if a * b <= 0 else 2 * a * b / (a + b)
    for i in range(len(keys) - 1):
        f0, v0 = keys[i]; f1, v1 = keys[i + 1]
        if f0 <= f <= f1:
            h = f1 - f0; s = (v1 - v0) / h
            sp = (v0 - keys[i - 1][1]) / (f0 - keys[i - 1][0]) if i > 0 else 0.0
            sn = (keys[i + 2][1] - v1) / (keys[i + 2][0] - f1) if i + 2 < len(keys) else 0.0
            m0 = tan(sp, s) * h; m1 = tan(s, sn) * h; t = (f - f0) / h; t2 = t * t; t3 = t2 * t
            return (2 * t3 - 3 * t2 + 1) * v0 + (t3 - 2 * t2 + t) * m0 + (-2 * t3 + 3 * t2) * v1 + (t3 - t2) * m1
    return keys[-1][1]


class Pose:
    """D[b]: ebeveyne gore, dunya eksenli delta donus; Tr kaydirma; S olcek. X(b): dinlenme uzayi -> dunya"""
    def __init__(self, rig):
        self.r = rig; self.D = {}; self.Tr = {}; self.S = {}; self.MX = {}

    def X(self, b):
        ch = []; M = Matrix.Identity(4)
        while b:
            if b in self.MX:
                M = self.MX[b]; break
            ch.append(b); b = self.r.par[b]
        for b in reversed(ch):
            M = M @ self.L(b)
        return M

    def L(self, b):
        if b in self.MX:                 # dunya matrisi verilen kemik (elde tutulan silah vb.)
            p = self.r.par[b]; return (self.X(p).inverted() if p else Matrix.Identity(4)) @ self.MX[b]
        h = self.r.H[b]
        M = Matrix.Translation(h + self.Tr.get(b, Vector((0, 0, 0)))) @ self.D.get(b, Quaternion()).to_matrix().to_4x4()
        if b in self.S:
            s = self.S[b]; M = M @ Matrix.Diagonal((s[0], s[1], s[2], 1))
        return M @ Matrix.Translation(-h)

    def all(self):
        M = {}
        for b in self.r.order:
            p = self.r.par[b]; M[b] = self.MX[b] if b in self.MX else (M[p] if p else Matrix.Identity(4)) @ self.L(b)
        return M

    def head(self, b):
        return self.X(b) @ self.r.H[b]

    def rot(self, b, q):
        self.D[b] = q @ self.D.get(b, Quaternion())

    def ik2(self, b1, b2, target, pole):
        """b1-b2 zinciri: b2 ucu target'a. pole: diz yonu (dunya)"""
        r = self.r; a = self.X(r.par[b1]) @ r.H[b1]
        l1 = (r.H[b2] - r.H[b1]).length; l2 = (r.Tl[b2] - r.H[b2]).length
        d = Vector(target) - a; L = d.length; mx = (l1 + l2) * 0.998; mn = abs(l1 - l2) * 1.02
        if L > mx:
            r.clamp = max(r.clamp, L - mx); L = mx
        L = max(L, mn); u = d.normalized()
        pl = Vector(pole); pl = (pl - u * pl.dot(u)).normalized()
        ca = max(-1, min(1, (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L))); j = a + u * l1 * ca + pl * l1 * math.sqrt(max(0, 1 - ca * ca))
        self.aim_to(b1, r.H[b2], j - a); self.aim_to(b2, r.Tl[b2], a + u * L - j)

    def aim_to(self, b, rest_to, d):
        """kemigi d yonune cevir; ebeveynin tasidigi yonden en kisa donus (burulmasiz)"""
        r = self.r; Qp = self.X(r.par[b]).to_quaternion().normalized()
        q = (Qp @ (rest_to - r.H[b])).rotation_difference(Vector(d))
        self.D[b] = Qp.inverted() @ q @ Qp

    def aim(self, b, d):
        self.aim_to(b, self.r.Tl[b], d)

    def orient(self, b, q):
        """dunyada mutlak donus (dinlenmeye gore q)"""
        Qp = self.X(self.r.par[b]).to_quaternion().normalized(); self.D[b] = Qp.inverted() @ q


class Rig:
    def __init__(self, arm, bdef):
        self.arm = arm; self.H = {b[0]: V(b[1]) for b in bdef}; self.Tl = {b[0]: V(b[2]) for b in bdef}; self.par = {b[0]: b[3] for b in bdef}
        self.order = [b[0] for b in bdef]; self.rest = {b: arm.data.bones[b].matrix_local.copy() for b in self.order}; self.clamp = 0.0
        self.info = {}; self.frames = {}; self.chains = []; self.floor = None

    def clip(self, name, n, fn, loop=False, release=None, notes="", speed=None):
        """fn(kare) -> Pose. dongude 0..n (n == 0)."""
        self.clamp = 0.0
        fr = [fn(f) for f in range(n if loop else n + 1)]
        self.sim(fr, loop)
        if loop:
            fr.append(fr[0])
        self.bake(name, fr)
        d = {"frames": n, "sec": round(n / FPS, 3), "loop": loop}
        if release is not None:
            d["release_frame"] = release
        if notes:
            d["notes"] = notes
        if speed:
            d["ground_speed_mps"] = round(speed, 2)
        if self.clamp > 0.02:
            d["ik_uzama_m"] = round(self.clamp, 2); log("  !! IK yetismedi", name, round(self.clamp, 2))
        self.info[name] = d; self.frames[name] = fr

    def sim(self, fr, loop):
        """sarkan zincirler: (kemikler, sertlik, sonum, yercekimi)"""
        if not self.chains:
            return
        st = {}; np_ = 4 if loop else 2
        for ps in range(np_):
            seq = fr if (loop or ps) else [fr[0]] * 12
            last = ps == np_ - 1
            for p in seq:
                base = {}; res = []
                for ci, (ch, k, dm, gr) in enumerate(self.chains):
                    pb = self.par[ch[0]]
                    if pb not in base:
                        base[pb] = p.X(pb)
                    m = base[pb]; des = []
                    for b in ch:
                        m = m @ p.L(b)
                        if not des:
                            des.append(m @ self.H[b])
                        des.append(m @ self.Tl[b])
                    if ci not in st:
                        st[ci] = ([q.copy() for q in des], [q.copy() for q in des])
                    X, O = st[ci]; X[0] = des[0].copy()
                    for i in range(1, len(X)):
                        v = (X[i] - O[i]) * dm; O[i] = X[i].copy()
                        X[i] = X[i] + v + (des[i] - X[i]) * k + Vector((0, 0, -gr))
                        Lb = (des[i] - des[i - 1]).length; d = X[i] - X[i - 1]
                        if d.length > 1e-6:
                            X[i] = X[i - 1] + d.normalized() * Lb
                        if self.floor is not None and X[i].z < self.floor and des[i].z > self.floor - 0.5:
                            X[i].z = self.floor
                    if last:
                        res.append((ch, [q.copy() for q in X]))
                if last:
                    p._ch = res
        for p in fr:
            for ch, X in p._ch:
                for i, b in enumerate(ch):
                    if (X[i + 1] - X[i]).length > 1e-6:
                        p.aim(b, X[i + 1] - X[i])
            del p._ch

    def bake(self, name, fr):
        act = bpy.data.actions.new(name); act.use_fake_user = True; n = len(fr); t = np.arange(n, dtype=np.float32)
        B = {b: np.zeros((n, 10), np.float32) for b in self.order}; prev = {}
        for f, p in enumerate(fr):
            for b in self.order:
                R = self.rest[b]; m = R.inverted() @ p.L(b) @ R; lo, q, s = m.decompose()
                if b in prev and prev[b].dot(q) < 0:
                    q = -q
                prev[b] = q; B[b][f] = (*lo, *q, *s)
        for b in self.order:
            for path, i0, k, df in (("location", 0, 3, (0, 0, 0)), ("rotation_quaternion", 3, 4, (1, 0, 0, 0)), ("scale", 7, 3, (1, 1, 1))):
                D = B[b][:, i0:i0 + k]
                if path != "rotation_quaternion" and np.abs(D - np.array(df)).max() < 1e-4:
                    continue
                for j in range(k):
                    fc = act.fcurves.new('pose.bones["%s"].%s' % (b, path), index=j, action_group=b); fc.keyframe_points.add(n)
                    fc.keyframe_points.foreach_set("co", np.stack([t, D[:, j]], 1).ravel().astype(np.float32))
                    fc.keyframe_points.foreach_set("interpolation", np.ones(n, np.int32)); fc.update()
        self.arm.animation_data_create(); tr = self.arm.animation_data.nla_tracks.new(); tr.name = name; tr.strips.new(name, 0, act); tr.mute = True

    def keyed(self, posefn, name, n, keys, release=None, notes="", base=None, loop=False):
        """keys {param: [(kare, deger)]}; base(f) -> ek parametreler"""
        def fn(f):
            o = dict(base(f)) if base else {}
            for k, v in keys.items():
                o[k] = o.get(k, 0.0) + curve(v, f)
            return posefn(o, f / FPS)
        self.clip(name, n, fn, loop, release, notes)

    def check(self, P, W, bn, skip=()):
        """her karede derili koselerin en alt noktasi (yere gomulme) + govde oteleme siniri"""
        out = {}
        Ph = np.hstack([P, np.ones((len(P), 1))])
        for nm, fr in self.frames.items():
            lo = []
            for p in fr[::3]:
                M = p.all(); X = np.array([np.array(M[b]) for b in bn]); z = np.einsum('vb,bj,vj->v', W, X[:, 2, :], Ph); i = int(z.argmin()); lo.append((z[i], bn[int(W[i].argmax())]))
            out[nm] = round(float(min(lo)[0]), 2); self.lowb = getattr(self, "lowb", {}); self.lowb[nm] = min(lo)[1]
            if nm == "idle": print("KIT en alt idle kose", P[int(np.einsum('vb,bj,vj->v', W, np.array([np.array(fr[0].all()[b]) for b in bn])[:, 2, :], Ph).argmin())], "dinlenme en alt", P[P[:, 2].argmin()])
            self.info[nm]["min_z_m"] = out[nm]
        return out


# ------------------------------------------------------------------ cikis
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = FPS


def outdir(n):
    d = os.path.join(ROOT, n); os.makedirs(os.path.join(d, "fx"), exist_ok=True); os.makedirs(os.path.join(d, "tex"), exist_ok=True); return d


def export_glb(path, objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=False, export_yup=True, export_animations=True, export_skins=True,
                              export_morph=True, export_morph_normal=False, export_def_bones=False, export_animation_mode='ACTIONS', export_force_sampling=True,
                              export_frame_step=1, export_image_format='AUTO', export_optimize_animation_size=True)


def write_info(d, info):
    p = os.path.join(d, "bilgi.json"); old = json.load(open(p, encoding="utf8")) if os.path.exists(p) else {}
    old.update(info); json.dump(old, open(p, "w", encoding="utf8"), indent=1, ensure_ascii=False)
