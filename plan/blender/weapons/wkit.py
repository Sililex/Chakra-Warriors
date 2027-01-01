"""Silah Blender kiti: Godot ekseninde geometri kurucu, doku atlası boyacıları, glb aktarımı, ölçüm ve görüntü.

Sözleşme (oyundaki prosedürel silahla aynı): kabza / tutma noktası (0,0,0), namlu Godot +Z, Godot +Y = keskin ağız (Japon
kılıçlarında) / el sırtı. Kurucular Godot koordinatında çalışır; Blender'a geçerken G(x,y,z) -> B(x,-z,y) çevrilir, glTF Y-up
aktarımı bunu yeniden G(x,y,z) yapar.
"""
import bpy, bmesh, math, os, json, random
import numpy as np
from mathutils import Vector, Matrix, geometry

ROOT = r"D:\Naruto 3D Game"
OUT_GLB = os.path.join(ROOT, "_tmp", "assets", "glb", "weapons")
OUT_TEX = os.path.join(ROOT, "_tmp", "wbl", "tex")
OUT_REN = os.path.join(ROOT, "_tmp", "wbl", "render")
for _d in (OUT_GLB, OUT_TEX, OUT_REN):
    os.makedirs(_d, exist_ok=True)


def g2b(p):
    return Vector((p[0], -p[2], p[1]))


def V3(x, y, z):
    return Vector((x, y, z))


# ====================================================================== geometri (Godot ekseni)
class Part:
    """Paylaşılan köşeler + köşe başına UV (bölge yerel 0..1) + bölge adı. Keskin kenarlar açıyla ve elle."""

    def __init__(self, name):
        self.name = name
        self.v = []
        self.f = []          # (idx, uvs, region, smooth)
        self.sharp = set()
        self.role = {}       # köşe -> rol (blade/grip/guard/...)
        self.cur_role = "misc"

    def vert(self, p):
        self.v.append((float(p[0]), float(p[1]), float(p[2])))
        self.role[len(self.v) - 1] = self.cur_role
        return len(self.v) - 1

    def face(self, idx, uvs, region, smooth=True):
        if len(set(idx)) < 3:
            return
        self.f.append((tuple(idx), tuple(uvs), region, smooth))

    def mark_sharp(self, a, b):
        self.sharp.add((min(a, b), max(a, b)))

    def merge(self, o):
        off = len(self.v)
        for i, p in enumerate(o.v):
            self.v.append(p)
            self.role[off + i] = o.role[i]
        for idx, uvs, reg, sm in o.f:
            self.f.append((tuple(i + off for i in idx), uvs, reg, sm))
        for a, b in o.sharp:
            self.sharp.add((a + off, b + off))

    def aabb(self, roles=None):
        pts = [p for i, p in enumerate(self.v) if roles is None or self.role[i] in roles]
        if not pts:
            return None
        a = np.array(pts)
        return a.min(0), a.max(0)

    def transform(self, M, start=0):
        for i in range(start, len(self.v)):
            self.v[i] = tuple(M @ Vector(self.v[i]))


def grid(part, P, region, uvf, closed=False, smooth=True, sharp_cols=(), sharp_rows=()):
    """P[i][j]: i istasyon (boy), j kesit noktası; bir satır tek nokta olabilir (uç: yelpaze üçgen).
    region: ad ya da j -> ad. uvf(i, j, region) -> (s, t) bölge yerel UV; kapalı kesitte dikiş için j == n da sorulur."""
    rows = []
    for row in P:
        if isinstance(row, str):          # "first": ilk satırın köşelerini yeniden kullan (kapalı profil dikişi)
            rows.append(rows[0]); continue
        if isinstance(row[0], (int, float)) or (hasattr(row, "x") and not isinstance(row, list)):
            rows.append([part.vert(row)])
        else:
            rows.append([part.vert(p) for p in row])
    for i in range(len(rows) - 1):
        A, B = rows[i], rows[i + 1]
        n = max(len(A), len(B))
        segs = n if closed else n - 1
        for j in range(segs):
            j2 = j + 1; k2 = j2 % n
            reg = region(j) if callable(region) else region
            ga = lambda R, k: R[0] if len(R) == 1 else R[k]
            idx = [ga(A, j), ga(A, k2), ga(B, k2), ga(B, j)]
            uv = [uvf(i, j, reg), uvf(i, j2, reg), uvf(i + 1, j2, reg), uvf(i + 1, j, reg)]
            if len(A) == 1:
                idx = [idx[0], idx[2], idx[3]]; uv = [uv[0], uv[2], uv[3]]
            elif len(B) == 1:
                idx = idx[:3]; uv = uv[:3]
            part.face(idx, uv, reg, smooth)
        for j in sharp_cols:
            if len(A) > 1 and len(B) > 1:
                part.mark_sharp(A[j], B[j])
    for i in sharp_rows:
        R = rows[i]
        for j in range(len(R) - (0 if closed else 1)):
            part.mark_sharp(R[j], R[(j + 1) % len(R)])
    return rows


def arr_uv(UV):
    """UV dizisinden uvf (satır başına n+1 değer ya da tek değer)."""
    def f(i, j, reg):
        r = UV[i]
        if not isinstance(r, list):
            return r
        return r[min(j, len(r) - 1)]
    return f


def cap(part, ring_idx, region, center_uv=(0.5, 0.5), flip=False, uv_fn=None):
    """Halka köşelerini düz çokgenle kapat (uv_fn(p) yoksa merkezden dairesel)."""
    pts = [Vector(part.v[i]) for i in ring_idx]
    c = sum(pts, Vector()) / len(pts)
    uvs = []
    for k, p in enumerate(pts):
        if uv_fn:
            uvs.append(uv_fn(p))
        else:
            a = 2 * math.pi * k / len(pts)
            uvs.append((center_uv[0] + 0.45 * math.cos(a), center_uv[1] + 0.45 * math.sin(a)))
    idx = list(ring_idx)
    if flip:
        idx.reverse(); uvs.reverse()
    part.face(idx, uvs, region, smooth=False)


def lathe(part, prof, segs, region, M=None, sx=1.0, sy=1.0, a0=0.0, closed_prof=False, smooth=True, cap0=False, cap1=False,
          sharp_rows=(), s_scale=1.0):
    """Dönel yüzey: prof [(r, z)], Godot z ekseni etrafında (sx, sy oval). M: Godot uzayında ek dönüşüm (Matrix 4x4).
    UV: s = profil boyu (0..1), t = açı (0..1)."""
    M = M or Matrix.Identity(4)
    L = [0.0]
    for k in range(1, len(prof)):
        L.append(L[-1] + math.hypot(prof[k][0] - prof[k - 1][0], prof[k][1] - prof[k - 1][1]))
    tot = L[-1] or 1.0
    P = []; UV = []
    for k, (r, z) in enumerate(prof):
        row = []; uvr = []
        if abs(r) < 1e-9:
            P.append(M @ V3(0, 0, z)); UV.append((L[k] / tot * s_scale, 0.5)); continue
        for j in range(segs):
            a = a0 + 2 * math.pi * j / segs
            row.append(M @ V3(math.sin(a) * r * sx, math.cos(a) * r * sy, z))
            uvr.append((L[k] / tot * s_scale, j / segs))
        uvr.append((L[k] / tot * s_scale, 1.0))
        P.append(row); UV.append(uvr)
    if closed_prof:
        P.append("first"); UV.append([(1.0 * s_scale, t) for _, t in UV[0]])
    rows = grid(part, P, region, arr_uv(UV), closed=True, smooth=smooth, sharp_rows=sharp_rows)
    if cap0:
        cap(part, rows[0], region, flip=False)
    if cap1:
        cap(part, rows[-1], region, flip=True)
    return rows


def torus(part, R, r, region, M=None, segs=24, tsegs=8, sx=1.0, sy=1.0):
    """Godot z ekseni etrafında halka (düzlem XY); M ile döndür. sx/sy ana halkayı ovalleştirir."""
    prof = [(R + r * math.cos(2 * math.pi * k / tsegs), r * math.sin(2 * math.pi * k / tsegs)) for k in range(tsegs)]
    return lathe(part, prof, segs, region, M=M, sx=sx, sy=sy, closed_prof=True)


def stadium_link(part, L, W, r, region, M=None, segs=20, tsegs=8):
    """Zincir halkası: iki yarım daire + iki düz kol (XY düzleminde, uzun eksen Y), tel yarıçapı r."""
    M = M or Matrix.Identity(4)
    Rr = W / 2 - r
    half = L / 2 - W / 2
    path = []
    n2 = segs // 2
    for k in range(n2 + 1):
        a = math.pi * k / n2
        path.append(V3(Rr * math.cos(a), half + Rr * math.sin(a), 0))
    for k in range(n2 + 1):
        a = math.pi + math.pi * k / n2
        path.append(V3(Rr * math.cos(a), -half + Rr * math.sin(a), 0))
    return sweep(part, [M @ p for p in path], [r] * len(path), region, segs=tsegs, closed_path=True)


def sweep(part, path, radii, region, segs=8, closed_path=False, cap0=False, cap1=False, s_len=None, tip0=False, tip1=False,
          flat=None):
    """Yol boyunca yuvarlak (ya da flat=(sx,sy) yassı) kesit. Paralel taşıma çerçevesi. UV s = yol boyu, t = çevre."""
    n = len(path)
    T = []
    for i in range(n):
        if closed_path:
            d = path[(i + 1) % n] - path[(i - 1) % n]
        else:
            d = path[min(i + 1, n - 1)] - path[max(i - 1, 0)]
        T.append(d.normalized())
    ref = Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((1, 0, 0))
    N = [(ref - T[0] * ref.dot(T[0])).normalized()]
    for i in range(1, n):
        v = N[-1] - T[i] * N[-1].dot(T[i])
        N.append(v.normalized() if v.length > 1e-6 else N[-1])
    L = [0.0]
    for i in range(1, n):
        L.append(L[-1] + (path[i] - path[i - 1]).length)
    tot = s_len or L[-1] or 1.0
    P = []; UV = []
    fx, fy = flat or (1.0, 1.0)
    for i in range(n):
        B = T[i].cross(N[i])
        if (tip0 and i == 0) or (tip1 and i == n - 1):
            P.append(tuple(path[i])); UV.append((L[i] / tot, 0.5)); continue
        row = []; uvr = []
        for j in range(segs):
            a = 2 * math.pi * j / segs
            row.append(path[i] + (N[i] * math.cos(a) * fx + B * math.sin(a) * fy) * radii[i])
            uvr.append((L[i] / tot, j / segs))
        uvr.append((L[i] / tot, 1.0))
        P.append(row); UV.append(uvr)
    if closed_path:
        P.append("first"); UV.append([(1.0, t) for _, t in UV[0]])
    rows = grid(part, P, region, arr_uv(UV), closed=True)
    if cap0 and not tip0:
        cap(part, rows[0], region, flip=True)
    if cap1 and not tip1:
        cap(part, rows[-1], region)
    return rows


def catmull(pts, n_per=6, closed=False):
    """2B/3B Catmull-Rom yumuşatma (noktalardan geçer)."""
    P = [Vector(p) if len(p) == 3 else Vector((p[0], p[1], 0)) for p in pts]
    out = []
    m = len(P)
    rng = range(m) if closed else range(m - 1)
    for i in rng:
        p0 = P[(i - 1) % m] if closed else P[max(i - 1, 0)]
        p1 = P[i]; p2 = P[(i + 1) % m]
        p3 = P[(i + 2) % m] if closed else P[min(i + 2, m - 1)]
        for k in range(n_per):
            t = k / n_per
            t2 = t * t; t3 = t2 * t
            q = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)
            out.append(q)
    if not closed:
        out.append(P[-1])
    if len(pts[0]) == 2:
        return [(q.x, q.y) for q in out]
    return out


def _area(poly):
    a = 0.0
    for i in range(len(poly)):
        x0, y0 = poly[i]; x1, y1 = poly[(i + 1) % len(poly)]
        a += x0 * y1 - x1 * y0
    return a * 0.5


def _offset(poly, d):
    """Sola (malzeme içine) d[i] kadar kaydır. poly malzeme solda kalacak yönde (dış CCW, delik CW)."""
    n = len(poly); out = []
    for i in range(n):
        p0 = Vector(poly[i - 1]); p1 = Vector(poly[i]); p2 = Vector(poly[(i + 1) % n])
        e1 = (p1 - p0).normalized(); e2 = (p2 - p1).normalized()
        n1 = Vector((-e1.y, e1.x)); n2 = Vector((-e2.y, e2.x))
        m = (n1 + n2)
        if m.length < 1e-6:
            m = n1
        m.normalize()
        k = max(0.35, m.dot(n1))
        out.append(tuple(p1 + m * (d[i] / k)))
    return out


def slab(part, outer, holes, th, frame, reg_flat, reg_bev, reg_edge=None, bevel=0.0012, edge_w=None, grind=0.008,
         edge_half=0.00035, th_fn=None, flat_uv=None):
    """Pahlı yassı parça: 2B dış çizgi (+ delikler) ve kalınlık. frame(u, v, w) -> Godot noktası (w = kalınlık yönü).
    edge_w[i] (0..1): o noktada keskin ağız (taşlama genişliği grind, kenarda yarı kalınlık edge_half).
    th_fn(u, v) -> kalınlık (yoksa th). Düz yüzler reg_flat (düzlemsel UV), pah şeridi reg_bev / ağız reg_edge."""
    outer = list(outer)
    ew = list(edge_w) if edge_w is not None else [0.0] * len(outer)
    if _area(outer) < 0:
        outer.reverse(); ew.reverse()
    loops = [(outer, ew)]
    for h in holes:
        h = list(h)
        if _area(h) > 0:
            h.reverse()
        loops.append((h, [0.0] * len(h)))
    allp = [p for lp, _ in loops for p in lp]
    u0 = min(p[0] for p in allp); u1 = max(p[0] for p in allp)
    v0 = min(p[1] for p in allp); v1 = max(p[1] for p in allp)
    fuv = flat_uv or (lambda u, v: ((u - u0) / ((u1 - u0) or 1), (v - v0) / ((v1 - v0) or 1)))
    tops = []; bots = []
    for lp, e in loops:
        n = len(lp)
        ins = [bevel + (grind - bevel) * e[i] for i in range(n)]
        A2 = _offset(lp, ins)
        thv = [(th_fn(*lp[i]) if th_fn else th) for i in range(n)]
        thA = [(th_fn(*A2[i]) if th_fn else th) for i in range(n)]
        hm = [max(edge_half, (thv[i] * 0.5 - bevel * 0.85) * (1 - e[i]) + edge_half * e[i]) for i in range(n)]
        A = [part.vert(frame(A2[i][0], A2[i][1], thA[i] * 0.5)) for i in range(n)]
        B = [part.vert(frame(lp[i][0], lp[i][1], hm[i])) for i in range(n)]
        C = [part.vert(frame(lp[i][0], lp[i][1], -hm[i])) for i in range(n)]
        D = [part.vert(frame(A2[i][0], A2[i][1], -thA[i] * 0.5)) for i in range(n)]
        Ls = [0.0]
        for i in range(1, n + 1):
            Ls.append(Ls[-1] + math.dist(lp[i - 1], lp[i % n]))
        tot = Ls[-1]
        for i in range(n):
            j = (i + 1) % n
            s0 = Ls[i] / tot; s1 = Ls[i + 1] / tot
            emid = (e[i] + e[j]) * 0.5
            reg = reg_edge if (reg_edge and emid > 0.5) else reg_bev
            # dış yüzler: A(üst iç) -> B -> C -> D(alt iç); malzeme solda: dış normal sağda
            part.face([A[j], A[i], B[i], B[j]], [(s1, 0.0), (s0, 0.0), (s0, 0.33), (s1, 0.33)], reg)
            part.face([B[j], B[i], C[i], C[j]], [(s1, 0.33), (s0, 0.33), (s0, 0.66), (s1, 0.66)], reg)
            part.face([C[j], C[i], D[i], D[j]], [(s1, 0.66), (s0, 0.66), (s0, 1.0), (s1, 1.0)], reg)
            for a, b in ((A[i], A[j]), (D[i], D[j])):
                part.mark_sharp(a, b)
            if e[i] < 0.5 or e[j] < 0.5:
                part.mark_sharp(B[i], B[j]); part.mark_sharp(C[i], C[j])
        tops.append((A, A2)); bots.append((D, A2))
    # düz yüzler: delikli çokgen üçgenleme (iç kaydırılmış halkalar)
    polys = [[Vector((p[0], p[1], 0)) for p in A2] for _, A2 in tops]
    tris = geometry.tessellate_polygon(polys)
    flat_idx_top = [i for A, _ in tops for i in A]
    flat_idx_bot = [i for D, _ in bots for i in D]
    flat_pts = [p for _, A2 in tops for p in A2]
    for t in tris:
        a, b, c = t
        pa, pb, pc = (Vector((*flat_pts[k], 0)) for k in t)
        cr = (pb - pa).cross(pc - pa).z
        if cr < 0:
            a, c = c, a
        uv = [fuv(*flat_pts[k]) for k in (a, b, c)]
        part.face([flat_idx_top[a], flat_idx_top[b], flat_idx_top[c]], uv, reg_flat)
        part.face([flat_idx_bot[c], flat_idx_bot[b], flat_idx_bot[a]], [uv[2], uv[1], uv[0]], reg_flat)


def frame_fn(O, U, Vv, W):
    O = Vector(O); U = Vector(U); Vv = Vector(Vv); W = Vector(W)
    return lambda u, v, w: tuple(O + U * u + Vv * v + W * w)


# ====================================================================== doku boyacıları (numpy, satır 0 = üst)
def _noise(h, w, seed, beta=2.0, lo=1.0, sx=1.0, sy=1.0):
    rs = np.random.RandomState(seed)
    a = rs.randn(h, w)
    F = np.fft.fft2(a)
    ky = np.fft.fftfreq(h)[:, None] * h * sy
    kx = np.fft.fftfreq(w)[None, :] * w * sx
    k = np.sqrt(kx ** 2 + ky ** 2); k[0, 0] = 1
    F = F / k ** (beta / 2 * 2 / 2) * (k >= lo)
    r = np.real(np.fft.ifft2(F))
    return (r - r.mean()) / (r.std() + 1e-9)


def _blur_aniso(a, sx, sy):
    h, w = a.shape
    ky = np.fft.fftfreq(h)[:, None]; kx = np.fft.fftfreq(w)[None, :]
    G = np.exp(-(2 * np.pi * kx * sx) ** 2 * 0.5 - (2 * np.pi * ky * sy) ** 2 * 0.5)
    return np.real(np.fft.ifft2(np.fft.fft2(a) * G))


def _smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def _lines(h, w, rs, n, ang=(0.0, 0.0), length=(0.1, 0.5), width=(0.6, 1.2)):
    """İnce çizik maskesi (0..1): n çizgi, açı aralığı (radyan, yatay eksene göre), boy (görüntü genişliği oranı)."""
    m = np.zeros((h, w))
    yy, xx = np.mgrid[0:h, 0:w]
    for _ in range(n):
        a = rs.uniform(*ang); L = rs.uniform(*length) * w; wd = rs.uniform(*width)
        x0 = rs.uniform(0, w); y0 = rs.uniform(0, h)
        x1 = x0 + math.cos(a) * L; y1 = y0 + math.sin(a) * L
        xa, xb = int(max(0, min(x0, x1) - 3)), int(min(w, max(x0, x1) + 3))
        ya, yb = int(max(0, min(y0, y1) - 3)), int(min(h, max(y0, y1) + 3))
        if xb <= xa or yb <= ya:
            continue
        X = xx[ya:yb, xa:xb]; Y = yy[ya:yb, xa:xb]
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1)
        d = np.hypot(X - (x0 + t * dx), Y - (y0 + t * dy))
        fade = np.sin(np.pi * t) ** 0.5
        m[ya:yb, xa:xb] = np.maximum(m[ya:yb, xa:xb], np.clip(1 - d / wd, 0, 1) * fade * rs.uniform(0.4, 1.0))
    return m


def _spots(h, w, rs, n, r=(2, 6)):
    m = np.zeros((h, w))
    yy, xx = np.mgrid[0:h, 0:w]
    for _ in range(n):
        cx, cy = rs.uniform(0, w), rs.uniform(0, h); rr = rs.uniform(*r)
        xa, xb = int(max(0, cx - rr * 2)), int(min(w, cx + rr * 2) + 1)
        ya, yb = int(max(0, cy - rr * 2)), int(min(h, cy + rr * 2) + 1)
        if xb <= xa or yb <= ya:
            continue
        d = np.hypot(xx[ya:yb, xa:xb] - cx, yy[ya:yb, xa:xb] - cy) / rr
        m[ya:yb, xa:xb] = np.maximum(m[ya:yb, xa:xb], np.clip(1 - d, 0, 1) ** 1.5)
    return m


def _tex(h, w, col, rough, metal, height=None):
    c = np.ones((h, w, 3)) * np.array(col)[None, None, :] if np.ndim(col) == 1 else col
    return {"col": c, "rough": np.ones((h, w)) * rough if np.ndim(rough) == 0 else rough,
            "metal": np.ones((h, w)) * metal if np.ndim(metal) == 0 else metal,
            "height": np.zeros((h, w)) if height is None else height}


def paint_blade(h, w, p, seed):
    """Japon kılıcı ağzı: s (sütun) boy, t (satır) 0 = mune (sırt) .. 1 = ha (keskin ağız).
    shinogi-ji (sırta yakın, perdahlı koyu), ji (çelik, uzamış hada damarı), hamon (buzlu açık şerit, nioi sınırı + ashi),
    ağız ucu parlak şerit; ince çizikler, habaki yanında hafif pas lekeleri."""
    rs = np.random.RandomState(seed)
    t = np.linspace(0, 1, h)[:, None] * np.ones((1, w))
    s = np.ones((h, 1)) * np.linspace(0, 1, w)[None, :]
    base = np.array(p.get("steel", (0.60, 0.62, 0.66)))
    hada = _blur_aniso(rs.randn(h, w), 6.0, 0.6)
    hada = hada / (hada.std() + 1e-9)
    v = np.ones((h, w)) * 1.0 + 0.035 * hada + 0.03 * _noise(h, w, seed + 1, 2.4, 1, 0.3, 1.0)
    shin = p.get("shinogi", 0.28)
    hv = p.get("hamon_v", 0.70)
    amp = p.get("hamon_amp", 0.06); fr = p.get("hamon_freq", 9.0)
    style = p.get("hamon", "notare")
    if style == "suguha":
        line = hv + 0.012 * np.sin(s * 2 * np.pi * fr * 1.7)
    elif style == "gunome":
        ph = s * fr
        line = hv - amp * (np.abs(np.sin(np.pi * ph)) ** 0.7) + 0.01 * np.sin(s * 70)
    else:
        line = hv + amp * np.sin(2 * np.pi * fr * s + 1.3 * np.sin(2 * np.pi * 2.3 * s)) * 0.6 \
            + 0.012 * _noise(1, w, seed + 7, 2.0)[0][None, :]
    # uçta (boshi) hamon sırta doğru döner
    tip = _smooth(0.86, 1.0, s)
    line = line * (1 - tip) + (line - 0.35 * tip) * tip
    nioi = _smooth(line - 0.012, line + 0.012, t)
    ashi = (np.abs(np.sin(s * w * 0.11)) > 0.93) * _smooth(line - 0.01, line + 0.06, t) * (t < line + 0.1)
    col = base[None, None, :] * v[..., None]
    col = col * (1 - (t < shin)[..., None] * 0.08)                      # shinogi-ji perdahlı koyu
    hamon_c = np.array(p.get("hamon_col", (0.86, 0.87, 0.88)))
    froth = 0.96 + 0.04 * _noise(h, w, seed + 3, 1.2)
    col = col * (1 - nioi[..., None]) + (hamon_c[None, None, :] * froth[..., None]) * nioi[..., None]
    col = col + 0.05 * ashi[..., None]
    edge = _smooth(0.955, 0.985, t)
    col = col * (1 - edge[..., None] * 0.6) + np.array((0.93, 0.94, 0.95))[None, None, :] * edge[..., None] * 0.6
    if p.get("dark"):
        col = col * p["dark"]
    sc = _lines(h, w, rs, p.get("scratches", 70), (-0.25, 0.25), (0.03, 0.25), (0.5, 1.0))
    col = col * (1 - 0.10 * sc[..., None]) + 0.06 * sc[..., None]
    rust = _spots(h, w, rs, p.get("rust", 10), (1.0, 3.0)) * (_smooth(0.18, 0.0, s) + 0.25)
    rust = np.clip(rust, 0, 1)
    rc = np.array((0.42, 0.26, 0.16))
    col = col * (1 - 0.75 * rust[..., None]) + rc[None, None, :] * 0.75 * rust[..., None]
    rough = 0.22 - 0.05 * (t < shin) + 0.10 * nioi - 0.06 * edge + 0.12 * sc + 0.45 * rust + 0.03 * hada
    if p.get("dark"):
        rough = rough + 0.35
    metal = 1.0 - 0.6 * rust
    height = -0.6 * sc
    return _tex(h, w, np.clip(col, 0, 1), np.clip(rough, 0.05, 1), np.clip(metal, 0, 1), height)


def paint_ito(h, w, p, seed):
    """İpek tsuka-ito (yassı örgü şerit): s boy, t en. Balıksırtı örgü sırtları, kenarlarda kıvrım gölgesi, el teri kirlenmesi."""
    rs = np.random.RandomState(seed)
    yy, xx = np.mgrid[0:h, 0:w]
    t = yy / max(1, h - 1)
    per = p.get("period", 5.0)
    sgn = np.where(t < 0.5, 1.0, -1.0)
    ph = (xx + sgn * (yy - h * 0.5) * 0.9) / per
    rib = 0.5 + 0.5 * np.cos(2 * np.pi * ph)
    rib = rib ** 0.6
    fold = 1 - 0.55 * (np.abs(t - 0.5) * 2) ** 3
    c = np.array(p["color"])
    dirt = np.clip(_noise(h, w, seed + 2, 2.4) * 0.5 + 0.2, 0, 1)
    col = c[None, None, :] * ((0.72 + 0.34 * rib) * fold)[..., None]
    col = col * (1 - 0.18 * dirt[..., None]) + np.array((0.12, 0.1, 0.08))[None, None, :] * 0.18 * dirt[..., None]
    rough = 0.55 + 0.15 * (1 - rib) + 0.15 * dirt
    height = 0.6 * rib + 1.0 * fold
    return _tex(h, w, np.clip(col, 0, 1), np.clip(rough, 0, 1), 0.0, height)


def paint_same(h, w, p, seed):
    """Same-kawa (vatoz derisi): fildişi boncuk taneler, araları koyu; ortada iri tane öbeği; cilalı."""
    rs = np.random.RandomState(seed)
    ht = np.zeros((h, w))
    yy, xx = np.mgrid[0:h, 0:w]
    n = int(h * w / p.get("density", 26))
    for _ in range(n):
        cx, cy = rs.uniform(0, w), rs.uniform(0, h)
        r = rs.uniform(1.6, 3.2)
        xa, xb = int(max(0, cx - r - 1)), int(min(w, cx + r + 2))
        ya, yb = int(max(0, cy - r - 1)), int(min(h, cy + r + 2))
        if xb <= xa or yb <= ya:
            continue
        d = np.hypot(xx[ya:yb, xa:xb] - cx, yy[ya:yb, xa:xb] - cy) / r
        ht[ya:yb, xa:xb] = np.maximum(ht[ya:yb, xa:xb], np.sqrt(np.clip(1 - d * d, 0, 1)))
    for _ in range(p.get("big", 6)):     # oyatsubu (iri taneler) satırı ortada
        cx, cy = rs.uniform(0, w), h * (0.5 + rs.uniform(-0.12, 0.12)); r = rs.uniform(4, 7)
        d = np.hypot(xx - cx, yy - cy) / r
        ht = np.maximum(ht, np.sqrt(np.clip(1 - d * d, 0, 1)))
    c = np.array(p.get("color", (0.90, 0.87, 0.78)))
    gap = c * 0.5
    k = _smooth(0.05, 0.5, ht)
    col = gap[None, None, :] * (1 - k[..., None]) + c[None, None, :] * (0.86 + 0.14 * ht)[..., None] * k[..., None]
    col = col * (0.95 + 0.05 * _noise(h, w, seed + 1, 2.0))[..., None]
    return _tex(h, w, np.clip(col, 0, 1), 0.38 + 0.25 * (1 - k), 0.0, ht)


def paint_iron(h, w, p, seed):
    """Dövme demir / tsuba: çekiç izi (tsuchime) lekeleri, ince oyuklar, oyuk diplerinde pas, açık aşınma benekleri."""
    rs = np.random.RandomState(seed)
    c = np.array(p.get("color", (0.20, 0.19, 0.18)))
    big = _noise(h, w, seed, 2.6, 1)
    ham = _spots(h, w, rs, int(h * w / 180), (2.5, 6))
    pits = _spots(h, w, rs, int(h * w / 260), (0.6, 1.4))
    v = 1.0 + 0.08 * big - 0.12 * pits + 0.06 * ham
    col = c[None, None, :] * v[..., None]
    rust = np.clip(_noise(h, w, seed + 5, 2.2) - 1.3, 0, 1) * p.get("rust", 0.8)
    rc = np.array((0.36, 0.2, 0.11))
    col = col * (1 - rust[..., None]) + rc[None, None, :] * rust[..., None]
    sc = _lines(h, w, rs, p.get("scratches", 25), (-3.1, 3.1), (0.02, 0.12), (0.5, 0.9))
    col = col + 0.07 * sc[..., None]
    rough = p.get("rough", 0.55) + 0.12 * big * 0.3 + 0.3 * rust - 0.15 * sc
    return _tex(h, w, np.clip(col, 0, 1), np.clip(rough, 0.1, 1), p.get("metal", 0.85) * (1 - 0.6 * rust), 0.25 * ham - 0.4 * pits)


def paint_gold(h, w, p, seed):
    """Pirinç / bakır-altın (habaki, menuki, seppa): ince eğe çizgileri (neko-gaki), kararma lekeleri, oyuklarda koyulaşma."""
    rs = np.random.RandomState(seed)
    yy, xx = np.mgrid[0:h, 0:w]
    c = np.array(p.get("color", (0.80, 0.62, 0.30)))
    file_ = 0.5 + 0.5 * np.sin((xx + yy * p.get("slant", 1.0)) * 2 * np.pi / p.get("period", 3.0))
    tarn = np.clip(_noise(h, w, seed, 2.4) * 0.5, -1, 1)
    col = c[None, None, :] * (0.96 + 0.035 * file_ - 0.12 * np.clip(tarn, 0, 1))[..., None]
    sc = _lines(h, w, rs, 18, (-3.1, 3.1), (0.03, 0.15), (0.5, 0.9))
    col = col + 0.06 * sc[..., None]
    return _tex(h, w, np.clip(col, 0, 1), np.clip(0.32 + 0.05 * file_ + 0.15 * np.clip(tarn, 0, 1), 0, 1), 1.0, 0.08 * file_)


def paint_metal(h, w, p, seed):
    """Genel boyalı / karartılmış çelik (kunai, kunai-tō gövdesi, muşta plakası): dövme dalgası, çizikler, kenar aşınması yok
    (pah şeridi ayrı bölge), hafif kir."""
    rs = np.random.RandomState(seed)
    c = np.array(p.get("color", (0.45, 0.47, 0.5)))
    big = _noise(h, w, seed, 2.6, 1)
    mid = _noise(h, w, seed + 1, 1.6, 4)
    v = 1.0 + 0.06 * big + 0.03 * mid
    col = c[None, None, :] * v[..., None]
    sc = _lines(h, w, rs, p.get("scratches", 45), p.get("sang", (-0.5, 0.5)), (0.03, 0.2), (0.5, 1.0))
    col = col * (1 - sc[..., None] * 0.3) + np.array(p.get("bare", (0.78, 0.79, 0.81)))[None, None, :] * sc[..., None] * 0.3
    dirt = np.clip(_noise(h, w, seed + 4, 2.3) - 0.9, 0, 1) * 0.5
    col = col * (1 - 0.35 * dirt[..., None])
    rust = _spots(h, w, rs, p.get("rust", 6), (1.0, 3.0))
    col = col * (1 - 0.6 * rust[..., None]) + np.array((0.4, 0.24, 0.14))[None, None, :] * 0.6 * rust[..., None]
    rough = p.get("rough", 0.38) + 0.05 * big - 0.12 * sc + 0.25 * dirt + 0.4 * rust
    return _tex(h, w, np.clip(col, 0, 1), np.clip(rough, 0.05, 1), p.get("metal", 0.9) * (1 - 0.5 * rust), -0.5 * sc + 0.02 * big)


def paint_edge(h, w, p, seed):
    """Bileylenmiş ağız / aşınmış kenar şeridi: s boy, t en (0 üst yüz .. 1 alt yüz). Boyuna bileği çizgileri, parlak."""
    rs = np.random.RandomState(seed)
    c = np.array(p.get("color", (0.86, 0.87, 0.89)))
    hone = _blur_aniso(rs.randn(h, w), 8.0, 0.4)
    hone = hone / (hone.std() + 1e-9)
    col = c[None, None, :] * (1 + 0.04 * hone)[..., None]
    if p.get("worn"):   # boyalı parçanın kenarı: boya ile çelik arası geçiş
        k = np.clip(0.5 + 0.6 * _noise(h, w, seed + 2, 2.0), 0, 1)
        under = np.array(p["worn"])
        col = col * k[..., None] + under[None, None, :] * (1 - k[..., None])
        return _tex(h, w, np.clip(col, 0, 1), 0.2 + 0.25 * (1 - k), 0.95, 0.2 * hone)
    return _tex(h, w, np.clip(col, 0, 1), np.clip(p.get("rough", 0.14) + 0.04 * hone, 0, 1), 1.0, 0.2 * hone)


def paint_tape(h, w, p, seed):
    """Pamuk bez sargı (kunai / kunai-tō sapı): bez dokuması (çapraz iplik), el teri kiri ortada yoğun, uçlarda kumaş tüyü."""
    rs = np.random.RandomState(seed)
    yy, xx = np.mgrid[0:h, 0:w]
    per = p.get("period", 3.0)
    wa = 0.5 + 0.5 * np.sin(xx * 2 * np.pi / per) * np.sign(np.sin(yy * 2 * np.pi / (per * 2)) + 1e-6)
    wb = 0.5 + 0.5 * np.sin(yy * 2 * np.pi / per)
    weave = 0.5 * wa + 0.5 * wb
    c = np.array(p["color"])
    s = xx / max(1, w - 1)
    grime = np.clip(_noise(h, w, seed + 1, 2.2) * 0.45 + 0.35 + 0.35 * np.sin(np.pi * s), 0, 1) * p.get("dirt", 0.6)
    gc = np.array(p.get("grime", (0.32, 0.28, 0.22)))
    col = c[None, None, :] * (0.86 + 0.18 * weave)[..., None]
    col = col * (1 - 0.45 * grime[..., None]) + gc[None, None, :] * 0.45 * grime[..., None]
    return _tex(h, w, np.clip(col, 0, 1), 0.85 + 0.1 * weave, 0.0, 0.7 * weave)


def paint_cord(h, w, p, seed):
    """Bükülü ip (sai sapı sargısı): s ip boyu, t çevre; bükümler çapraz çizgi."""
    yy, xx = np.mgrid[0:h, 0:w]
    tw = 0.5 + 0.5 * np.sin(2 * np.pi * (xx / p.get("period", 4.0) + yy / max(1, h) * 3.0))
    c = np.array(p["color"])
    col = c[None, None, :] * (0.7 + 0.4 * tw)[..., None]
    col = col * (0.93 + 0.07 * _noise(h, w, seed, 2.0))[..., None]
    return _tex(h, w, np.clip(col, 0, 1), 0.6 + 0.2 * (1 - tw), p.get("metal", 0.0), tw)


def paint_wood(h, w, p, seed):
    """Yağlı sert ağaç: s lif yönü; yıllık halka çizgileri (dalgalı), gözenek, el aşınması."""
    rs = np.random.RandomState(seed)
    yy, xx = np.mgrid[0:h, 0:w]
    warp = _noise(h, w, seed, 2.8, 1, 0.25, 1.0) * 4.0
    ring = 0.5 + 0.5 * np.sin((yy + warp * 3.0) * 2 * np.pi / p.get("period", 7.0))
    pores = _blur_aniso(rs.randn(h, w), 3.0, 0.3)
    pores = pores / (pores.std() + 1e-9)
    c = np.array(p["color"])
    col = c[None, None, :] * (0.82 + 0.22 * ring + 0.05 * pores)[..., None]
    return _tex(h, w, np.clip(col, 0, 1), 0.55 + 0.1 * ring, 0.0, 0.4 * ring + 0.15 * pores)


def paint_lacquer(h, w, p, seed):
    """Lake / boyalı yüzey (sap, kın): koyu parlak, hafif portakal kabuğu, çizik ve aşınmada alt renk."""
    rs = np.random.RandomState(seed)
    c = np.array(p["color"])
    op = _noise(h, w, seed, 1.4, 6)
    sc = _lines(h, w, rs, 20, (-3.1, 3.1), (0.02, 0.1), (0.4, 0.8))
    col = c[None, None, :] * (1 + 0.03 * op)[..., None] + 0.08 * sc[..., None]
    return _tex(h, w, np.clip(col, 0, 1), np.clip(p.get("rough", 0.22) + 0.15 * sc, 0, 1), p.get("metal", 0.0), 0.02 * op)


def paint_planks(h, w, p, seed):
    """Tahta kalkan: n tahta (v yönünde şerit), her biri kendi tonunda, lif u boyunca; aralarda koyu ek yeri, kenar kiri."""
    rs = np.random.RandomState(seed)
    n = p.get("n", 7)
    base = paint_wood(h, w, {"color": p["color"], "period": p.get("period", 9.0)}, seed)
    col, rough, metal, hgt = base["col"], base["rough"], base["metal"], base["height"]
    yy, xx = np.mgrid[0:h, 0:w]
    f = xx / max(1, w - 1) * n
    k = np.floor(f).astype(int)
    tone = rs.uniform(0.86, 1.1, n + 1)[np.clip(k, 0, n)]
    fr = f - k
    seam = np.clip(1 - np.minimum(fr, 1 - fr) * w / n / 1.6, 0, 1)
    dirt = np.clip(_noise(h, w, seed + 3, 2.0) * 0.5 + 0.3, 0, 1) * p.get("dirt", 0.4)
    col = col * tone[..., None] * (1 - 0.65 * seam[..., None]) * (1 - 0.25 * dirt[..., None])
    return _tex(h, w, np.clip(col, 0, 1), np.clip(rough + 0.2 * seam, 0, 1), metal, hgt - 0.8 * seam)


# ====================================================================== ANİME (Storm / cel) boyacıları
# Kural (2026-12-15, kullanıcı: aşırı gerçekçi olmasın): her parça 2-3 düz ton (açık / ana / gölge), yumuşak sınırlı büyük lekeler;
# mikro çizik, pas, ince gürültü yok. Metal: düz açık gri-mavi + kenar boyunca tek beyaz parlama şeridi + sırtta koyu ton.
# Pürüzlülük yüksek ve düz, metallik düşük, normal haritası yok (yükseklik 0).
STYLE = "anime"


def _tones(c, light=1.18, shade=0.74):
    c = np.array(c, dtype=float)
    lt = np.clip(c * light + 0.04, 0, 1)
    sh = np.clip(c * shade, 0, 1)
    return lt, c, sh


def _blob(h, w, seed, k=0.55, soft=0.35, sx=1.0, sy=1.0):
    """büyük yumuşak leke maskesi (0..1): düşük frekans gürültü, yumuşak eşik"""
    n = _noise(h, w, seed, 3.6, 1, sx, sy)
    return _smooth(k - soft, k + soft, n)


def _cel(h, w, c, seed, light=1.18, shade=0.74, amount=1.0, sx=1.0, sy=1.0):
    lt, mn, sh = _tones(c, light, shade)
    a = _blob(h, w, seed, 0.6, 0.45, sx, sy) * amount          # açık leke
    b = _blob(h, w, seed + 9, 0.75, 0.45, sx, sy) * amount     # gölge leke
    col = mn[None, None, :] * np.ones((h, w, 1))
    col = col * (1 - a[..., None] * 0.35) + lt[None, None, :] * a[..., None] * 0.35
    col = col * (1 - b[..., None] * 0.3) + sh[None, None, :] * b[..., None] * 0.3
    return col


def _flat(h, w, col, rough=0.85, metal=0.1):
    return _tex(h, w, np.clip(col, 0, 1), rough, metal, np.zeros((h, w)))


def a_blade(h, w, p, seed):
    t = np.linspace(0, 1, h)[:, None] * np.ones((1, w))
    base = np.array(p.get("steel", (0.62, 0.66, 0.72))) * 0.55 + np.array((0.70, 0.76, 0.84)) * 0.45
    if p.get("dark"):
        base = base * p["dark"] * 0.9
    lt, mn, sh = _tones(base, 1.15, 0.72)
    col = mn[None, None, :] * np.ones((h, w, 1))
    shin = p.get("shinogi", 0.28)
    back = _smooth(shin + 0.03, shin - 0.03, t)                        # sırt: koyu ton
    col = col * (1 - back[..., None]) + sh[None, None, :] * back[..., None]
    hv = p.get("hamon_v", 0.70)
    band = _smooth(hv - 0.10, hv - 0.02, t) * _smooth(hv + 0.16, hv + 0.06, t)   # yumuşak tek açık hamon bandı
    col = col * (1 - band[..., None] * 0.6) + lt[None, None, :] * band[..., None] * 0.6
    edge = _smooth(0.90, 0.93, t)                                      # kenarda tek beyaz parlama şeridi
    col = col * (1 - edge[..., None]) + np.array((0.97, 0.98, 1.0))[None, None, :] * edge[..., None]
    return _flat(h, w, col, 0.72, 0.25)


def a_edge(h, w, p, seed):
    c = np.array(p["worn"]) if p.get("worn") else np.array((0.80, 0.85, 0.92))
    col = np.ones((h, w, 1)) * c[None, None, :]
    t = np.linspace(0, 1, h)[:, None] * np.ones((1, w))
    hi = _smooth(0.32, 0.42, t) * _smooth(0.68, 0.58, t)
    col = col * (1 - hi[..., None]) + np.array((0.97, 0.98, 1.0))[None, None, :] * hi[..., None]
    return _flat(h, w, col, 0.7, 0.25)


def a_metal(h, w, p, seed):
    c = np.array(p.get("color", (0.45, 0.47, 0.5))) * 0.8 + np.array((0.48, 0.52, 0.6)) * 0.2
    return _flat(h, w, _cel(h, w, c, seed), 0.75, 0.25)


def a_iron(h, w, p, seed):
    c = np.maximum(np.array(p.get("color", (0.2, 0.19, 0.18))), 0.1) * 1.15
    return _flat(h, w, _cel(h, w, c, seed, 1.35, 0.72), 0.85, 0.15)


def a_gold(h, w, p, seed):
    c = np.array(p.get("color", (0.80, 0.62, 0.30)))
    return _flat(h, w, _cel(h, w, c, seed, 1.15, 0.78), 0.7, 0.3)


def _wrap_lines(h, w, period, slant=1.0, width=0.22, cross=True):
    yy, xx = np.mgrid[0:h, 0:w]
    f1 = ((xx + yy * slant) / period) % 1.0
    m = _smooth(width, width * 0.5, np.minimum(f1, 1 - f1))
    if cross:
        f2 = ((xx - yy * slant) / period) % 1.0
        m = np.maximum(m, _smooth(width, width * 0.5, np.minimum(f2, 1 - f2)))
    return m


def a_ito(h, w, p, seed):
    c = np.array(p.get("color", (0.12, 0.12, 0.14)))
    lt, mn, sh = _tones(np.maximum(c, 0.08), 1.3, 0.55)
    col = _cel(h, w, mn, seed, 1.15, 0.85, 0.6)
    m = _wrap_lines(h, w, max(6.0, w / 9.0), 1.0, 0.12)                 # sargı çizgisi: koyu ton
    col = col * (1 - m[..., None]) + sh[None, None, :] * m[..., None]
    return _flat(h, w, col, 0.9, 0.0)


def a_same(h, w, p, seed):
    c = np.array(p.get("color", (0.90, 0.87, 0.78)))
    return _flat(h, w, _cel(h, w, c, seed, 1.05, 0.9, 0.5), 0.9, 0.0)


def a_tape(h, w, p, seed):
    c = np.array(p["color"])
    lt, mn, sh = _tones(c, 1.12, 0.7)
    col = _cel(h, w, mn, seed, 1.1, 0.85, 0.6)
    m = _wrap_lines(h, w, max(7.0, w / 10.0), 1.6, 0.08, cross=False)
    col = col * (1 - m[..., None]) + sh[None, None, :] * m[..., None]
    return _flat(h, w, col, 0.9, 0.0)


def a_cord(h, w, p, seed):
    c = np.array(p["color"])
    lt, mn, sh = _tones(c, 1.15, 0.65)
    col = _cel(h, w, mn, seed, 1.1, 0.85, 0.5)
    m = _wrap_lines(h, w, p.get("period", 4.0) * 2.5, 2.0, 0.1, cross=False)
    col = col * (1 - m[..., None]) + sh[None, None, :] * m[..., None]
    return _flat(h, w, col, 0.9, 0.0)


def a_wood(h, w, p, seed):
    c = np.array(p["color"])
    lt, mn, sh = _tones(c, 1.15, 0.72)
    col = _cel(h, w, mn, seed, 1.12, 0.8, 0.7, 0.3, 1.0)
    st = _smooth(0.9, 1.4, _noise(h, w, seed + 3, 3.0, 1, 0.15, 1.2))    # birkaç uzun yumuşak damar
    col = col * (1 - st[..., None] * 0.6) + sh[None, None, :] * st[..., None] * 0.6
    return _flat(h, w, col, 0.88, 0.0)


def a_lacquer(h, w, p, seed):
    c = np.array(p["color"])
    return _flat(h, w, _cel(h, w, c, seed, 1.2, 0.78), 0.75, 0.05)


def a_planks(h, w, p, seed):
    rs = np.random.RandomState(seed)
    n = p.get("n", 7)
    col = a_wood(h, w, p, seed)["col"]
    yy, xx = np.mgrid[0:h, 0:w]
    f = xx / max(1, w - 1) * n
    k = np.floor(f).astype(int)
    tone = rs.uniform(0.92, 1.06, n + 1)[np.clip(k, 0, n)]
    fr = f - k
    seam = _smooth(0.5, 0.0, np.minimum(fr, 1 - fr) * w / n / 2.0)
    sh = np.array(p["color"]) * 0.5
    col = col * tone[..., None]
    col = col * (1 - seam[..., None]) + sh[None, None, :] * seam[..., None]
    return _flat(h, w, col, 0.88, 0.0)


ANIME_PAINTERS = {"planks": a_planks, "blade": a_blade, "ito": a_ito, "same": a_same, "iron": a_iron, "gold": a_gold,
                  "metal": a_metal, "edge": a_edge, "tape": a_tape, "cord": a_cord, "wood": a_wood, "lacquer": a_lacquer}


PAINTERS = {"planks": paint_planks, "blade": paint_blade, "ito": paint_ito, "same": paint_same, "iron": paint_iron, "gold": paint_gold,
            "metal": paint_metal, "edge": paint_edge, "tape": paint_tape, "cord": paint_cord, "wood": paint_wood,
            "lacquer": paint_lacquer}


# Kullanıcı (2026-12-15): kabzadaki altın / pirinç parçalar göze batıyor. Kaynak açıkça altın değilse sarı metal yok:
# tsuba koyu demir, fuchi / kashira siyah-koyu gri, habaki / menuki / diğer pirinç koyu gri-gümüş.
GOLD_OK = {"altin_kunai"}
# Altın yasağı YALNIZ Japon kılıçlarının sap parçaları (habaki, menuki, tsuba, fuchi / kashira). Diğer silahlar oyundaki rengi korur.
NO_GOLD = {"tanto", "wakizashi", "katana", "nodachi", "kokuto", "kurosawa", "hakko_chakura_to", "chokuto", "kusanagi", "nuibari"}
SAP_REGIONS = {"tsuba", "tsuba_e", "gold", "fitting"}


def _lab(c):
    c = np.clip(np.array(c, dtype=float), 0, 1)
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    X, Y, Z = M @ lin
    Xn, Yn, Zn = 0.95047, 1.0, 1.08883
    f = lambda t: np.cbrt(t) if t > 0.008856 else 7.787 * t + 16 / 116
    fx, fy, fz = f(X / Xn), f(Y / Yn), f(Z / Zn)
    return np.array([116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)])


def color_off(a, b):
    """-> (ΔE76, ΔL oranı) a: model, b: oyun"""
    la, lb = _lab(a), _lab(b)
    return float(np.linalg.norm(la - lb)), float(abs(la[0] - lb[0]) / 100.0)      # açıklık farkı: Lab L (0-100) ölçeğinde


def _no_gold(name, params):
    n = name.lower()
    if "tsuba" in n:
        return "iron", {"color": (0.15, 0.15, 0.17)}
    if "fit" in n or "kashira" in n or "fuchi" in n:
        return "iron", {"color": (0.13, 0.13, 0.14)}
    return "metal", {"color": (0.36, 0.38, 0.42)}


class Atlas:
    """Raf yerleşimli doku atlası. Bölge: (ad, boyacı, parametre, gen px, yük px)."""

    def __init__(self, size=512, pad=3):
        self.S = size; self.pad = pad
        self.rect = {}
        self.spec = []
        self._x = 0; self._y = 0; self._rowh = 0

    def add(self, name, painter, params, w, h):
        P = self.pad
        if self._x + w + 2 * P > self.S:
            self._x = 0; self._y += self._rowh; self._rowh = 0
        x, y = self._x + P, self._y + P
        if y + h + P > self.S:
            raise RuntimeError("atlas taştı: %s" % name)
        self.rect[name] = (x, y, w, h)
        self.spec.append((name, painter, params))
        self._x += w + 2 * P; self._rowh = max(self._rowh, h + 2 * P)

    def uv(self, region, s, t):
        x, y, w, h = self.rect[region]
        S = self.S
        s = min(max(s, 0.0), 1.0); t = min(max(t, 0.0), 1.0)
        u = (x + 0.5 + s * (w - 1)) / S
        v = 1.0 - (y + 0.5 + t * (h - 1)) / S
        return (u, v)

    def paint(self, tag, seed=1):
        S = self.S
        col = np.zeros((S, S, 3)); orm = np.zeros((S, S, 3)); nrm = np.zeros((S, S, 3))
        orm[..., 0] = 1.0; nrm[..., 2] = 1.0
        P = self.pad
        for k, (name, painter, params) in enumerate(self.spec):
            x, y, w, h = self.rect[name]
            if STYLE == "anime" and painter == "edge" and params.get("worn") and tag in NO_GOLD:
                wr = params["worn"]
                if wr[0] > wr[2] + 0.08:          # pirinç / bronz parçanın kenarı: koyu demir
                    params = dict(params, worn=(0.15, 0.15, 0.17))
            gold_removed = False
            if STYLE == "anime" and painter == "gold" and tag in NO_GOLD:
                painter, params = _no_gold(name, params); gold_removed = True
            d = (ANIME_PAINTERS if STYLE == "anime" else PAINTERS)[painter](h + 2 * P, w + 2 * P, params, seed * 101 + k * 7)
            tg = getattr(self, "targets", {}).get(name)
            if tg is not None:          # oyundaki renk: bölgenin ana tonu belirgin farklıysa oyun rengine kaydır (anime tonları korunur)
                trgb = np.array(tg[0])
                inner = d["col"][P:P + h, P:P + w]
                m = inner.reshape(-1, 3).mean(0)
                dE, dL = color_off(m, trgb)
                exempt = (tag in NO_GOLD and (name in SAP_REGIONS or name == "same" or gold_removed)) or painter == "edge"
                ent = {"region": name, "game": [round(float(v), 3) for v in trgb], "model": [round(float(v), 3) for v in m],
                       "dE": round(dE, 1), "dL": round(dL * 100, 1), "share": tg[1], "changed": False, "exempt": exempt}
                if not exempt and (dE > 12 or dL > 0.2):
                    d["col"] = np.clip(d["col"] + (trgb - m)[None, None, :], 0, 1)
                    m2 = d["col"][P:P + h, P:P + w].reshape(-1, 3).mean(0)
                    ent["changed"] = True; ent["after"] = [round(float(v), 3) for v in m2]
                    ent["dE_after"] = round(color_off(m2, trgb)[0], 1)
                self.color_log = getattr(self, "color_log", []) + [ent]
            hgt = d["height"] * params.get("nstr", 1.0)
            gx = np.gradient(hgt, axis=1); gy = np.gradient(hgt, axis=0)
            n = np.dstack([-gx * 0.6, gy * 0.6, np.ones_like(hgt)])
            n /= np.linalg.norm(n, axis=2, keepdims=True)
            sl = (slice(y - P, y + h + P), slice(x - P, x + w + P))
            col[sl] = d["col"]; orm[sl][..., 1] = d["rough"]; orm[sl][..., 2] = d["metal"]
            nrm[sl] = n
        nrm = nrm * 0.5 + 0.5
        paths = {}
        for kind, arr in (("col", col), ("orm", orm), ("nrm", nrm)):
            p = os.path.join(OUT_TEX, "%s_%s.png" % (tag, kind))
            _save_png(arr, p)
            paths[kind] = p
        return paths


def _save_png(arr, path):
    h, w, _ = arr.shape
    rgba = np.dstack([np.clip(arr, 0, 1), np.ones((h, w))]).astype(np.float32)
    name = os.path.basename(path)
    if name in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[name])
    img = bpy.data.images.new(name, w, h, alpha=True)
    img.pixels = rgba[::-1].ravel()
    img.filepath_raw = path; img.file_format = 'PNG'; img.save()
    bpy.data.images.remove(img)


def make_material(name, paths):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    def img(p, noncolor=False):
        im = bpy.data.images.load(p, check_existing=False)
        if noncolor:
            im.colorspace_settings.name = "Non-Color"
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = im
        return n
    c = img(paths["col"])
    nt.links.new(c.outputs["Color"], b.inputs["Base Color"])
    o = img(paths["orm"], True)
    sp = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(o.outputs["Color"], sp.inputs["Color"])
    nt.links.new(sp.outputs["Green"], b.inputs["Roughness"])
    nt.links.new(sp.outputs["Blue"], b.inputs["Metallic"])
    if STYLE == "anime":     # anime: normal haritası yok (düz cel yüzey; doku bütçesi de küçülür)
        return m
    n = img(paths["nrm"], True)
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 1.0
    nt.links.new(n.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m


BEVEL = 0.0
BEVEL_SEG = 2
SHARP_ANGLE = 0.0
WELD = 0.0


def to_object(part, atlas, material, coll, name=None, angle=40.0):
    """Part -> Blender nesnesi (Godot -> Blender ekseni, atlas UV, açıyla + elle keskin kenar)."""
    bm = bmesh.new()
    vs = [bm.verts.new(g2b(p)) for p in part.v]
    bm.verts.ensure_lookup_table()
    uvl = bm.loops.layers.uv.new("UVMap")
    for idx, uvs, reg, sm in part.f:
        try:
            f = bm.faces.new([vs[i] for i in idx])
        except ValueError:
            continue
        f.smooth = sm
        for loop, (s, t) in zip(f.loops, uvs):
            loop[uvl].uv = atlas.uv(reg, s, t)
    if WELD:
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=WELD)
    big = [f for f in bm.faces if len(f.verts) > 4]
    if big:
        bmesh.ops.triangulate(bm, faces=big)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.edges.ensure_lookup_table()
    if BEVEL > 0:      # makine parçaları: keskin kutu / silindir kenarlarına küçük pah (ışık yakalar, plastik keskinlik gider)
        th_b = math.radians(50.0)
        eds = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > th_b
               and any(not f.smooth for f in e.link_faces)]      # yalnız düz yüzlü kenar (kutu, plaka, kapak); koni / tüp ucu kırpılmaz
        if eds:
            bmesh.ops.bevel(bm, geom=eds, offset=BEVEL, offset_type='OFFSET', segments=BEVEL_SEG, profile=0.5, affect='EDGES',
                            clamp_overlap=True)
        big2 = [f for f in bm.faces if len(f.verts) > 4]
        if big2:
            bmesh.ops.triangulate(bm, faces=big2)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.edges.ensure_lookup_table()
    thr = math.radians(SHARP_ANGLE or angle)
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > thr:
            e.smooth = False
    for a, b in part.sharp:
        if not (vs[a].is_valid and vs[b].is_valid) or vs[a] is vs[b]:
            continue
        e = bm.edges.get((vs[a], vs[b]))
        if e:
            e.smooth = False
    me = bpy.data.meshes.new(name or part.name)
    bm.to_mesh(me); bm.free()
    me.materials.append(material)
    ob = bpy.data.objects.new(name or part.name, me)
    coll.objects.link(ob)
    return ob


# ====================================================================== prosedürel model vekili (Godot MB taklidi)
def _euler_godot(rot):
    rx, ry, rz = (math.radians(a) for a in rot)
    return Matrix.Rotation(ry, 3, 'Y') @ Matrix.Rotation(rx, 3, 'X') @ Matrix.Rotation(rz, 3, 'Z')


def _prim_pts(kind, seg):
    pts = []
    if kind == "box":
        pts = [(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]
    elif kind in ("cyl", "cone"):
        for i in range(seg):
            a = 2 * math.pi * i / seg
            pts.append((math.sin(a) * .5, -.5, math.cos(a) * .5))
            if kind == "cyl":
                pts.append((math.sin(a) * .5, .5, math.cos(a) * .5))
        if kind == "cone":
            pts.append((0, .5, 0))
    elif kind == "sphere":
        rings = max(3, seg // 2)
        for j in range(rings + 2):          # Godot SphereMesh: rings + 2 satır (v = j / (rings + 1))
            v = j / (rings + 1); wv = math.sin(math.pi * v); y = math.cos(math.pi * v) * .5
            for i in range(seg):
                a = 2 * math.pi * i / seg
                pts.append((math.sin(a) * .5 * wv, y, math.cos(a) * .5 * wv))
    elif kind == "torus":
        R = 0.46; r = 0.04
        for i in range(seg):
            a = 2 * math.pi * i / seg
            for j in range(6):
                b = 2 * math.pi * j / 6
                rad = R + r * math.cos(b)
                pts.append((math.sin(a) * rad, r * math.sin(b), math.cos(a) * rad))
    return pts


class Proxy:
    """Oyundaki prosedürel silahın kaba eşi: AABB ölçümü + görüntüde gri siluet."""

    def __init__(self):
        self.items = []      # (role, pts(list Vector), faces or None)

    def add(self, kind, pos, size, rot=(0, 0, 0), seg=8, role="misc"):
        B = _euler_godot(rot) @ Matrix.Diagonal(Vector(size))
        pts = [B @ Vector(p) + Vector(pos) for p in _prim_pts(kind, seg)]
        self.items.append((role, pts, "hull"))

    def slab(self, outline, thick, xf=None, role="misc", thick_fn=None):
        xf = xf or Matrix.Identity(4)
        top = []; bot = []
        for (a, b) in outline:
            th = thick_fn(a, b) if thick_fn else thick
            top.append(xf @ Vector((th * .5, a, b))); bot.append(xf @ Vector((-th * .5, a, b)))
        self.items.append((role, top + bot, ("slab", len(outline), [(a, b) for a, b in outline])))

    def add_basis(self, kind, cols, origin, seg=8, role="misc"):
        B = Matrix((cols[0], cols[1], cols[2])).transposed()
        pts = [B @ Vector(p) + Vector(origin) for p in _prim_pts(kind, seg)]
        self.items.append((role, pts, "hull"))

    def tube(self, pts, radii, role="misc"):
        P = catmull([tuple(p) for p in pts], 4)
        R = np.interp(np.linspace(0, len(radii) - 1, len(P)), range(len(radii)), radii)
        for i in range(len(P) - 1):
            a, b = Vector(P[i]), Vector(P[i + 1]); r = max(R[i], R[i + 1], 0.01)
            d = (b - a); L = d.length
            if L < 1e-6:
                continue
            q = Vector((0, 1, 0)).rotation_difference(d.normalized()).to_matrix()
            pts2 = [q @ Vector((x * r * 2, y * L, z * r * 2)) + (a + b) / 2 for x, y, z in _prim_pts("cyl", 8)]
            self.items.append((role, pts2, "hull"))

    def tri(self, a, b, c, role="misc"):
        self.items.append((role, [Vector(a), Vector(b), Vector(c)], "tri"))

    def aabb(self, roles=None):
        pts = [p for r, ps, _ in self.items for p in ps if roles is None or r in roles]
        if not pts:
            return None
        a = np.array([tuple(p) for p in pts])
        return a.min(0), a.max(0)

    def to_object(self, coll, mat, offset_b=Vector()):
        bm = bmesh.new()
        for role, pts, kind in self.items:
            if kind == "hull":
                vs = [bm.verts.new(g2b(p) + offset_b) for p in pts]
                try:
                    bmesh.ops.convex_hull(bm, input=vs)
                except Exception:
                    pass
            elif kind == "tri":
                vs = [bm.verts.new(g2b(p) + offset_b) for p in pts]
                bm.faces.new(vs)
            else:
                _, n, outline = kind
                tris = geometry.tessellate_polygon([[Vector((a, b, 0)) for a, b in outline]])
                vt = [bm.verts.new(g2b(p) + offset_b) for p in pts[:n]]
                vb = [bm.verts.new(g2b(p) + offset_b) for p in pts[n:]]
                for t in tris:
                    try:
                        bm.faces.new([vt[t[0]], vt[t[1]], vt[t[2]]]); bm.faces.new([vb[t[2]], vb[t[1]], vb[t[0]]])
                    except ValueError:
                        pass
                for i in range(n):
                    j = (i + 1) % n
                    try:
                        bm.faces.new([vt[i], vt[j], vb[j], vb[i]])
                    except ValueError:
                        pass
        me = bpy.data.meshes.new("proc_proxy")
        bm.to_mesh(me); bm.free()
        me.materials.append(mat)
        ob = bpy.data.objects.new("proc_proxy", me)
        coll.objects.link(ob)
        return ob


# ====================================================================== aktarım + görüntü
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def export_glb(coll_name, path):
    lc = bpy.context.view_layer.layer_collection.children[coll_name]
    bpy.context.view_layer.active_layer_collection = lc
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_active_collection=True, export_apply=True,
                              export_yup=True, export_image_format="AUTO", export_tangents=True)


def tri_count(objs):
    return sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs if o.type == 'MESH')


def _flat_mat(name, rgb, alpha=1.0, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = 0.9
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m


def setup_render(res=(1600, 900)):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = 48
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.image_settings.file_format = "PNG"
    w = bpy.data.worlds.new("w"); sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.45; ramp.color_ramp.elements[0].color = (0.05, 0.05, 0.055, 1)
    ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.02, 1)
    mid = ramp.color_ramp.elements.new(0.52); mid.color = (0.32, 0.33, 0.36, 1)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -1; mr.inputs["From Max"].default_value = 1
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixRGB")
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs[1])
    mix.inputs[2].default_value = (0.36, 0.38, 0.42, 1)
    nt.links.new(mix.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0
    lights = (("key", 3.0, (40, 0, 30)), ("rim", 2.0, (120, 0, 200)), ("fill", 0.6, (70, 0, -110)))
    ang = 4
    if STYLE == "anime":     # düz yumuşak ışık, yansımasız: tek tip gök + geniş yumuşak güneş
        nt.links.remove(mix.outputs["Color"].links[0])
        bg.inputs["Color"].default_value = (0.55, 0.56, 0.6, 1)
        lights = (("key", 1.6, (45, 0, 30)), ("fill", 0.5, (70, 0, -130)))
        ang = 40
    for nm, en, rot in lights:
        ld = bpy.data.lights.new(nm, 'SUN'); ld.energy = en; ld.angle = math.radians(ang)
        lo = bpy.data.objects.new(nm, ld); sc.collection.objects.link(lo)
        lo.rotation_euler = tuple(math.radians(a) for a in rot)
    return sc


def cam(sc, loc, target, ortho=None, lens=50, name="cam", up=Vector((0, 0, 1))):
    cd = bpy.data.cameras.new(name)
    if ortho:
        cd.type = 'ORTHO'; cd.ortho_scale = ortho
    else:
        cd.lens = lens
    cd.clip_start = 0.002; cd.clip_end = 50
    co = bpy.data.objects.new(name, cd); sc.collection.objects.link(co)
    co.location = Vector(loc)
    d = Vector(target) - co.location
    co.rotation_euler = d.to_track_quat('-Z', 'Y' if abs(d.normalized().z) < 0.99 else 'Y').to_euler()
    sc.camera = co
    return co


def render(sc, path, res=None):
    if res:
        sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path


def guide_box(coll, mat, center_b, size_b, name="guide"):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size_b), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(center_b), verts=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me); coll.objects.link(o)
    return o


# ====================================================================== üst düzey yardımcılar (aileler)
def look_mat(p, d, up=None):
    """Godot uzayında: yerel +z -> d, orijin p (4x4)."""
    d = Vector(d).normalized()
    up = Vector(up) if up is not None else (Vector((0, 0, 1)) if abs(d.z) < 0.95 else Vector((1, 0, 0)))
    x = up.cross(d)
    if x.length < 1e-6:
        x = Vector((1, 0, 0)).cross(d)
    x.normalize(); y = d.cross(x)
    M = Matrix(((x.x, y.x, d.x, p[0]), (x.y, y.y, d.y, p[1]), (x.z, y.z, d.z, p[2]), (0, 0, 0, 1)))
    return M


def staff(part, z0, z1, r_mid, r_end, region, segs=12, round_end=True, sx=1.0, sy=1.0):
    """Ahşap / metal sap: ortada r_mid, uçlara doğru r_end; uçlar yuvarlatılmış."""
    prof = []
    if round_end:
        prof += [(0.0, z0), (r_end * 0.6, z0 + r_end * 0.15), (r_end * 0.92, z0 + r_end * 0.55)]
    else:
        prof += [(0.0, z0)]
    for i in range(9):
        u = i / 8; z = z0 + (z1 - z0) * (0.02 + 0.96 * u)
        r = r_end + (r_mid - r_end) * math.sin(math.pi * u) ** 0.35
        prof.append((r, z))
    if round_end:
        prof += [(r_end * 0.92, z1 - r_end * 0.55), (r_end * 0.6, z1 - r_end * 0.15), (0.0, z1)]
    else:
        prof += [(0.0, z1)]
    return lathe(part, prof, segs, region, sx=sx, sy=sy)


def ferrule(part, z0, z1, r, region, segs=12, ch=0.002, M=None):
    return lathe(part, [(0.0, z0), (r - ch, z0), (r, z0 + ch), (r, z1 - ch), (r - ch, z1), (0.0, z1)], segs, region, M=M,
                 sharp_rows=(1, 2, 3, 4))


def cone_at(part, p, d, L, r, region, segs=6, base_back=0.08, M_extra=None, sx=1.0, sy=1.0):
    M = look_mat(p, d)
    if M_extra is not None:
        M = M @ M_extra
    return lathe(part, [(0.0, -L * base_back), (r, -L * base_back), (r * 0.15, L * 0.9), (0.0, L * (1 - base_back))], segs, region,
                 M=M, sx=sx, sy=sy, sharp_rows=(1,))


def ctube(part, pts, radii, region, segs=10, sub=6, cap0=True, cap1=True, tip1=False, flat=None):
    """Catmull-Rom yumuşatılmış tüp (Loft.tube eşi): pts Godot noktaları, radii aynı sayıda yarıçap."""
    P = catmull([tuple(p) for p in pts], sub)
    R = np.interp(np.linspace(0, len(radii) - 1, len(P)), range(len(radii)), radii)
    return sweep(part, [Vector(p) for p in P], list(R), region, segs=segs, cap0=cap0, cap1=cap1, tip1=tip1, flat=flat)


def diamond_loft(part, stations, region_face, region_edge, wide="y", ref_w=None, tip=None, z_axis_M=None, sharp=True):
    """Baklava kesitli ağız: stations [(z, yarı_en, yarı_kalınlık)], tip (z) varsa sivri uç. wide='y' en Godot y, 'x' en x.
    Kenarlarda ince ikincil pah (açık renk ağız bölgesi)."""
    P = []; S = []
    M = z_axis_M or Matrix.Identity(4)
    refw = ref_w or max(w for _, w, _ in stations)
    def pt(a, b, z):    # a: en ekseni, b: kalınlık ekseni
        return M @ (V3(b, a, z) if wide == "y" else V3(a, b, z))
    for z, w, t in stations:
        eb = min(0.004, w * 0.28); te = max(0.00035, t * eb / max(w, 1e-6) * 1.7)
        P.append([pt(w, 0, z), pt(w - eb, te, z), pt(0, t, z), pt(-w + eb, te, z), pt(-w, 0, z), pt(-w + eb, -te, z), pt(0, -t, z),
                  pt(w - eb, -te, z)])
        S.append((z, w))
    if tip is not None:
        P.append(M @ V3(0, 0, tip)); S.append((tip, 0.0))
    z0 = stations[0][0]; z1 = tip if tip is not None else stations[-1][0]
    regs = [region_edge, region_face, region_face, region_edge, region_edge, region_face, region_face, region_edge]
    def uvf(i, j, reg):
        z, w = S[i]
        s = (z - z0) / ((z1 - z0) or 1)
        if len(P[i]) == 3 and not isinstance(P[i], list):
            return (1.0, 0.5)
        if not isinstance(P[i], list):
            return (1.0, 0.5)
        jj = j % 8
        if reg == region_edge:
            return (s, 0.0 if jj in (0, 4) else 1.0)
        a = [w, w, 0, -w, -w, -w, 0, w][jj]
        return (s, 0.5 + 0.5 * a / refw)
    rows = grid(part, P, lambda j: regs[j], uvf, closed=True, sharp_cols=range(8) if sharp else ())
    cap(part, rows[0], region_face)
    if tip is None:
        cap(part, rows[-1], region_face)
    return rows


# ====================================================================== parça bağlantısı (boşluk) denetimi
def _islands(bm):
    bm.verts.ensure_lookup_table()
    seen = set(); out = []
    for v in bm.verts:
        if v.index in seen:
            continue
        stack = [v]; comp = []
        seen.add(v.index)
        while stack:
            a = stack.pop(); comp.append(a)
            for e in a.link_edges:
                o = e.other_vert(a)
                if o.index not in seen:
                    seen.add(o.index); stack.append(o)
        out.append(comp)
    return out


def _inside(bvh, p):
    d = Vector((0.5773, 0.5774, 0.5775)); n = 0; o = Vector(p)
    for _ in range(40):
        hit = bvh.ray_cast(o, d)
        if hit[0] is None:
            break
        n += 1; o = hit[0] + d * 1e-5
    return n % 2 == 1


def gap_scan(ob, thr=0.002):
    """-> [(ada no, boşluk m, en yakın nokta farkı (Vector), komşu ada, ada boyu)]; içeride / değen adalar listelenmez."""
    from mathutils.bvhtree import BVHTree
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    isl = _islands(bm)
    isl_idx = [[v.index for v in comp] for comp in isl]
    if len(isl) < 2:
        bm.free(); return [], isl_idx, None
    vid = {}
    for k, comp in enumerate(isl):
        for v in comp:
            vid[v.index] = k
    faces_of = [[] for _ in isl]
    for f in bm.faces:
        faces_of[vid[f.verts[0].index]].append([v.index for v in f.verts])
    co = [tuple(v.co) for v in bm.verts]
    res = []
    for k, comp in enumerate(isl):
        others = [(f, vid[f[0]]) for j in range(len(isl)) if j != k for f in faces_of[j]]
        if not others:
            continue
        polys = [f for f, _ in others]
        bvh = BVHTree.FromPolygons(co, polys, all_triangles=False)
        best = (1e9, None, None)
        for v in comp:
            hit = bvh.find_nearest(v.co)
            if hit[0] is not None and hit[3] < best[0]:
                best = (hit[3], hit[0] - v.co, others[hit[2]][1])
        if best[0] > thr:       # ters yön: komşuların köşelerinden bu adanın yüzeyine (geniş düz yüzlerde köşe uzak kalır)
            own = BVHTree.FromPolygons(co, faces_of[k], all_triangles=False)
            for j in range(len(isl)):
                if j == k:
                    continue
                for vi in isl_idx[j]:
                    hit = own.find_nearest(bm.verts[vi].co)
                    if hit[0] is not None and hit[3] < best[0]:
                        best = (hit[3], bm.verts[vi].co - hit[0], j)
        if best[0] <= thr:
            continue
        cen = sum((v.co for v in comp), Vector()) / len(comp)
        if _inside(bvh, cen) or any(_inside(bvh, v.co) for v in comp[::max(1, len(comp) // 6)]):
            continue
        pts = [v.co for v in comp]
        size = max((max(p[i] for p in pts) - min(p[i] for p in pts)) for i in range(3))
        res.append((k, best[0], best[1], best[2], size))
    bm.free()
    return res, isl_idx, None


def fix_gaps(ob, thr=0.002, max_fix=0.035, sink=0.002):
    """Boşta duran adayı (küçük olanı) komşusuna doğru boşluk + 2 mm kaydırır; boy / AABB %0,5'ten fazla değişirse geri alır."""
    before, isl, _ = gap_scan(ob, thr)
    me = ob.data
    lo0 = [min(v.co[i] for v in me.vertices) for i in range(3)]; hi0 = [max(v.co[i] for v in me.vertices) for i in range(3)]
    log = []
    for k, d, vec, nb, size in sorted(before, key=lambda t: t[1]):
        ent = {"island": k, "gap_mm": round(d * 1000, 1), "size_mm": round(size * 1000, 1), "moved": False}
        if d <= max_fix and vec is not None and vec.length > 1e-9:
            nb_size = None
            idx_k = isl[k]
            idx_n = isl[nb]
            pk = [me.vertices[i].co for i in idx_k]; pn = [me.vertices[i].co for i in idx_n]
            sk = max(max(p[i] for p in pk) - min(p[i] for p in pk) for i in range(3))
            sn = max(max(p[i] for p in pn) - min(p[i] for p in pn) for i in range(3))
            mv_idx, dv = (idx_k, vec.normalized() * (d + sink)) if sk <= sn else (idx_n, -vec.normalized() * (d + sink))
            old = {i: me.vertices[i].co.copy() for i in mv_idx}
            for i in mv_idx:
                me.vertices[i].co += dv
            lo = [min(v.co[i] for v in me.vertices) for i in range(3)]; hi = [max(v.co[i] for v in me.vertices) for i in range(3)]
            bad = any(abs((hi[i] - lo[i]) - (hi0[i] - lo0[i])) > 0.005 * max(hi0[i] - lo0[i], 0.01) for i in range(3))
            if bad:
                for i, c in old.items():
                    me.vertices[i].co = c
                # uzat: kaydırmak boyu bozuyorsa komşuyu (uçta olmayan adayı) boşluğa doğru uzat; uzak ucu yerinde kalır
                ax = max(range(3), key=lambda i: abs(vec[i])); sgn = 1.0 if vec[ax] > 0 else -1.0
                done = False
                # komşu ada (+sgn yönünde) yakın ucunu -sgn'ye uzatır; ya da boşta duran ada (-sgn yönünde) yakın ucunu +sgn'ye
                for tgt_idx, side in ((idx_n, sgn), (idx_k, -sgn)):
                    cs = [me.vertices[i].co[ax] for i in tgt_idx]
                    lo_, hi_ = min(cs), max(cs)
                    near, far = (lo_, hi_) if side > 0 else (hi_, lo_)
                    new_near = near - side * (d + sink)
                    if abs(far - near) < 1e-6:
                        continue
                    old2 = {i: me.vertices[i].co.copy() for i in tgt_idx}
                    f = (far - new_near) / (far - near)
                    for i in tgt_idx:
                        c = me.vertices[i].co
                        c[ax] = far + (c[ax] - far) * f
                    lo = [min(v.co[i] for v in me.vertices) for i in range(3)]; hi = [max(v.co[i] for v in me.vertices) for i in range(3)]
                    bad2 = any(abs((hi[i] - lo[i]) - (hi0[i] - lo0[i])) > 0.005 * max(hi0[i] - lo0[i], 0.01) for i in range(3))
                    if bad2:
                        for i, c in old2.items():
                            me.vertices[i].co = c
                        continue
                    ent["moved"] = True; ent["stretch_mm"] = round((d + sink) * 1000, 1); done = True
                    break
                if not done:
                    ent["note"] = "uçta; kaydırma da uzatma da toplam ölçüyü bozuyor, bırakıldı"
            else:
                ent["moved"] = True; ent["move_mm"] = round(dv.length * 1000, 1)
        else:
            ent["note"] = "büyük aralık: tasarım gereği ayrı ya da elle bakılmalı"
        log.append(ent)
    me.update()
    after, _, _ = gap_scan(ob, thr)
    return log, [{"island": k, "gap_mm": round(d * 1000, 1), "size_mm": round(sz * 1000, 1)} for k, d, _, _, sz in after]
