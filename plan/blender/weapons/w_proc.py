"""Oyundaki prosedürel model kodunu (character_model.gd weapon_mesh + fx dosyaları) çevirip (gd2py + gdshim) Blender'da gerçek
parçaya döker: kutu / silindir / koni / küre / halka / prizma yeniden, kendi pahı ve yüksek kesitiyle kurulur; yassı profiller
ve hazır üçgen ağlar (Loft tüpü, ağız loft'u) birebir alınır. Renk -> malzeme sınıfı (çelik, dövme demir, ahşap, pirinç, lake, bez)
-> doku atlası bölgesi. Vekil (ölçüm) aynı işlemlerden, böylece boy / en / tutma noktası oyundakiyle birebir.

Kullanım (Blender içinde):
    mb = wm_mb("tenro_doriru")         # oyunun kurduğu işlem kaydı
    body, atlas, proxy, regions = realize(mb, "tenro_doriru")
"""
import math, os, colorsys
import numpy as np
from mathutils import Vector, Matrix, geometry
import wkit as W
from wkit import Part, Atlas, Proxy
import gd2py
import gdshim as G

_NS = {}


def _ns_for(path, fn):
    key = (path, fn)
    if key not in _NS:
        code, names = gd2py.translate([(path, fn)])
        ns = {}
        exec(compile(code, "gd_%s" % fn, "exec"), ns)
        ns["_weapon_cache"] = G.GDict()
        _NS[key] = (ns, names[0])
    return _NS[key]


def wm_mb(wid):
    ns, f = _ns_for(gd2py.CM, "weapon_mesh")
    ns["_weapon_cache"] = G.GDict()
    return ns[f](wid)


def fx_mb(fxname, fn, *args):
    path = os.path.join(gd2py.ROOT, "scripts", "combat", "fx", fxname + ".gd")
    ns, f = _ns_for(path, fn)
    b = G.MB()
    r = ns[f](b, *args)
    return r if isinstance(r, G.MB) else b


# ====================================================================== işlem düzleştirme
def _m4(xf):
    M = Matrix.Identity(4)
    for i in range(3):
        for j in range(3):
            M[i][j] = float(xf.basis.m[i, j])
    M[0][3], M[1][3], M[2][3] = xf.origin.x, xf.origin.y, xf.origin.z
    return M


def flatten(mb, M=None, out=None):
    """-> [("prim", kind, M4, col, seg) | ("slab", outline[(u,v)], th list, M4, col, side_col) | ("raw", tris[(p,p,p)], cols)]"""
    M = M if M is not None else Matrix.Identity(4)
    out = out if out is not None else []
    for op in mb.ops:
        if op[0] == "prim":
            _, kind, xf, col, seg, _x = op
            out.append(("prim", kind, M @ _m4(xf), col, seg))
        elif op[0] == "slab":
            _, outline, thick, col, xf, thick_fn, side_col = op
            pts = [(p.x, p.y) for p in outline]
            area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
            if area < 0:
                pts.reverse()
            th = [float(thick_fn(G.Vector2(*p))) if thick_fn else thick for p in pts]
            out.append(("slab", pts, th, M @ _m4(xf), col, side_col))
        elif op[0] == "mesh":
            flatten(op[1], M @ _m4(op[2]), out)
        elif op[0] == "tube":
            _, pts, rad, col, seg, sub, ca, cb = op
            out.append(("tube", [M @ Vector(tuple(p)) for p in pts], rad, col, seg, sub, ca, cb, M))
    if len(mb.idx):
        tris = []; cols = []
        V = mb.verts; C = mb.colors
        for k in range(0, len(mb.idx) - 2, 3):
            a, b, c = mb.idx[k], mb.idx[k + 1], mb.idx[k + 2]
            tris.append(tuple(M @ Vector(tuple(V[i])) for i in (a, b, c)))
            cc = C[a] if a < len(C) else G.Color(0.5, 0.5, 0.5)
            cols.append(cc)
        out.append(("raw", tris, cols))
    return out


# ====================================================================== malzeme sınıfı (renkten)
def classify(col, hint=None):
    r, g, b = col.r, col.g, col.b
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    if hint:
        return hint
    if col.a < 0.6:
        return "glass"
    if s < 0.16:
        warm = r - b
        if v > 0.7 and warm > 0.04:
            return "cloth"
        if v > 0.5:
            return "steel"
        if v > 0.26:
            return "gunmetal"
        return "iron"
    if 0.1 <= h <= 0.17 and v > 0.5 and s > 0.35:
        return "gold"
    if 0.02 <= h <= 0.12 and v < 0.62 and s > 0.25:
        return "wood"
    if 0.05 <= h <= 0.16 and s < 0.45 and v > 0.6:
        return "cloth"
    return "lacquer"


def painter_for(cls, col):
    c = (col.r, col.g, col.b)
    if cls == "steel":
        return "metal", {"color": c, "rough": 0.3, "metal": 0.95, "scratches": 50, "rust": 4}
    if cls == "gunmetal":
        return "metal", {"color": c, "rough": 0.45, "metal": 0.85, "scratches": 35, "rust": 8}
    if cls == "iron":
        return "iron", {"color": tuple(max(0.06, x) for x in c), "rust": 0.5, "rough": 0.5, "scratches": 30}
    if cls == "gold":
        return "gold", {"color": c}
    if cls == "wood":
        return "wood", {"color": c, "period": 7.0}
    if cls == "cloth":
        return "tape", {"color": c, "dirt": 0.45, "period": 3.0}
    if cls == "glass":
        return "lacquer", {"color": c, "rough": 0.08}
    return "lacquer", {"color": c, "rough": 0.38}


def _ckey(col):
    return (round(col.r * 24) / 24, round(col.g * 24) / 24, round(col.b * 24) / 24)


# ====================================================================== parça kurma (Godot ekseni)
SWAP = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))    # lathe (x, y, z) -> birim ilkel (x, z, y): ekseni Y


def _scale_r(M):
    """birim ilkelin dünya yarıçap ölçüsü (x / z ekseni)"""
    return max(Vector((M[0][0], M[1][0], M[2][0])).length, Vector((M[0][2], M[1][2], M[2][2])).length) * 0.5


UP = 1.0


def _up(seg, r, lo=10, hi=20):
    """kesit sayısını katla artır: köşe kümesi oyundakini içerir (AABB aynı kalır)"""
    if r < 0.006 or UP <= 0 or seg % 4 != 0:     # 4'ün katı değilse katlamak uç köşe ekler (AABB büyür): oyundaki gibi kalır
        return seg
    want = (lo if r < 0.02 else (14 if r < 0.05 else hi)) * UP
    k = max(1, math.ceil(want / max(seg, 1)))
    return seg * k


ROUND_N = 3       # yuvarlatılmış blok alt bölmesi (0: düz kutu)


def _box_sizes(M):
    return [Vector((M[0][j], M[1][j], M[2][j])).length for j in range(3)]


def is_block(M):
    """kutu gibi kaba blok: en kısa kenar en uzunun 1/4'ünden büyük ve en uzun > 2 cm"""
    s = _box_sizes(M)
    return max(s) > 0.02 and min(s) > 0.25 * max(s)


def rounded_box(part, M, reg, n=3, rr=0.5):
    """Yuvarlatılmış kutu: köşe / kenar yarıçapı = rr * en kısa yarı kenar (dünyada her eksende eşit). Izgara çizgileri
    yuvarlak bandın sınırında (n >= 3: bantta 2 dilim), düz orta yüz tek parça; AABB yüz merkezlerinde aynı kalır."""
    s = _box_sizes(M)
    h = [0.5, 0.5, 0.5]
    rl = [min(0.45, rr * min(s) * 0.5 / max(sv, 1e-9)) for sv in s]
    def P(p):
        q = [max(-h[i] + rl[i], min(h[i] - rl[i], p[i])) for i in range(3)]
        d = [(p[i] - q[i]) / max(rl[i], 1e-9) for i in range(3)]
        L = math.sqrt(sum(x * x for x in d)) or 1.0
        return M @ Vector([q[i] + d[i] / L * rl[i] for i in range(3)])
    def ticks(ax):
        r = rl[ax]
        if n >= 3:
            return [-0.5, -0.5 + r * 0.3, -0.5 + r, 0.5 - r, 0.5 - r * 0.3, 0.5]
        return [-0.5, -0.5 + r, 0.5 - r, 0.5]
    faces = [(0, 1, 2, 1), (0, 1, 2, -1), (1, 2, 0, 1), (1, 2, 0, -1), (2, 0, 1, 1), (2, 0, 1, -1)]
    for a, bb, c, sg in faces:
        ta, tb = ticks(a), ticks(bb)
        grid_ix = []
        for x in ta:
            row = []
            for y in tb:
                p = [0, 0, 0]
                p[c] = 0.5 * sg; p[a] = x; p[bb] = y
                row.append(part.vert(P(p)))
            grid_ix.append(row)
        for i in range(len(ta) - 1):
            for j in range(len(tb) - 1):
                q = [grid_ix[i][j], grid_ix[i + 1][j], grid_ix[i + 1][j + 1], grid_ix[i][j + 1]]
                uv = [(ta[i] + 0.5, tb[j] + 0.5), (ta[i + 1] + 0.5, tb[j] + 0.5), (ta[i + 1] + 0.5, tb[j + 1] + 0.5), (ta[i] + 0.5, tb[j + 1] + 0.5)]
                if sg < 0:
                    q = q[::-1]; uv = uv[::-1]
                part.face(q, uv, reg, smooth=True)


def _seg_round(seg, r):
    """az kesitli yuvarlak (5-6 kesit, köşeli görünür): 4'ün katı kesite çıkar, uç köşeleri oyundakiyle aynı kalsın diye
    kesit x / z'de oyundaki uç değere ölçeklenir. -> (n, sx, sy)"""
    if seg % 4 == 0 or UP <= 0 or r < 0.004:
        return _up(seg, r), 1.0, 1.0
    ex = max(abs(math.sin(2 * math.pi * i / seg)) for i in range(seg))
    ez = max(abs(math.cos(2 * math.pi * i / seg)) for i in range(seg))
    n = max(12, 4 * math.ceil(seg * 2 / 4))
    return n, ex, ez


def add_prim(part, kind, M, seg, reg):
    if kind == "box" and ROUND_N > 0 and is_block(M):
        rounded_box(part, M, reg, ROUND_N)
        return
    if kind == "box":
        P = [part.vert(M @ Vector((x, y, z))) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]
        F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        for f in F:
            part.face([P[i] for i in f], [(0, 0), (1, 0), (1, 1), (0, 1)], reg, smooth=False)
        return
    r = _scale_r(M)
    ML = M @ SWAP
    if kind in ("cyl", "cone", "frustum"):
        top = {"cyl": 0.5, "cone": 0.0, "frustum": 0.36}[kind]
        n, sx, sy = _seg_round(seg, r)
        prof = [(0.0, -0.5), (0.5, -0.5), (top, 0.5), (0.0, 0.5)] if top > 0 else [(0.0, -0.5), (0.5, -0.5), (0.0, 0.5)]
        W.lathe(part, prof, n, reg, M=ML, sharp_rows=(1, 2) if top > 0 else (1,), sx=sx, sy=sy)
        return
    if kind == "sphere":
        R = max(3, seg // 2)
        n, sx, sy = _seg_round(seg, r)
        k = 2 if (sx != 1.0 or sy != 1.0) else max(1, n // seg)
        rows = (R + 1) * k
        wmax = max(math.sin(math.pi * j / (R + 1)) for j in range(R + 2))      # oyundaki en geniş satır (ekvator yoksa < 1)
        prof = [(math.sin(math.pi * j / rows) * 0.5, -math.cos(math.pi * j / rows) * 0.5) for j in range(rows + 1)]
        prof[0] = (0.0, -0.5); prof[-1] = (0.0, 0.5)
        W.lathe(part, prof, n, reg, M=ML, sx=sx * wmax, sy=sy * wmax)
        return
    if kind == "hemi":
        R = max(3, seg // 2)
        n = _up(seg, r)
        k = max(1, n // seg)
        rows = ((R + 1) // 2 + 1) * k
        prof = [(0.0, 0.0)] + [(math.cos(0.5 * math.pi * j / rows) * 0.5, math.sin(0.5 * math.pi * j / rows) * 0.5)
                               for j in range(rows)] + [(0.0, 0.5)]
        W.lathe(part, prof, n, reg, M=ML, sharp_rows=(1,))
        return
    if kind == "torus":
        n = _up(seg, r, 16, 32)
        W.torus(part, 0.46, 0.04, reg, M=ML, segs=n, tsegs=12)
        return
    if kind == "prism":
        A = [(-.5, -.5), (.5, -.5), (0.0, .5)]
        f_ = [part.vert(M @ Vector((x, y, .5))) for x, y in A]
        b_ = [part.vert(M @ Vector((x, y, -.5))) for x, y in A]
        part.face(f_, [(0, 0), (1, 0), (.5, 1)], reg, smooth=False)
        part.face(b_[::-1], [(.5, 1), (1, 0), (0, 0)], reg, smooth=False)
        for i in range(3):
            j = (i + 1) % 3
            part.face([f_[i], b_[i], b_[j], f_[j]], [(0, 0), (0, 1), (1, 1), (1, 0)], reg, smooth=False)
        return
    if kind == "halfcyl":
        n = _up(seg, r)
        L = []; Rr = []
        for k in range(n + 1):
            t = math.pi * k / n
            L.append(part.vert(M @ Vector((-.5, math.sin(t) * .5, math.cos(t) * .5))))
            Rr.append(part.vert(M @ Vector((.5, math.sin(t) * .5, math.cos(t) * .5))))
        for k in range(n):
            part.face([L[k], L[k + 1], Rr[k + 1], Rr[k]], [(0, k / n), (0, (k + 1) / n), (1, (k + 1) / n), (1, k / n)], reg)
        part.face(L, [(0.5 + 0.5 * math.cos(math.pi * k / n), 0.5 + 0.5 * math.sin(math.pi * k / n)) for k in range(n + 1)], reg, smooth=False)
        part.face(Rr[::-1], [(0.5, 0.5)] * (n + 1), reg, smooth=False)
        return
    # tanınmayan: kutu
    add_prim(part, "box", M, seg, reg)


def add_slab(part, pts, th, M, reg, side_reg):
    n = len(pts)
    if n == 4 and ROUND_N > 0 and max(th) - min(th) < 1e-6:        # dikdörtgen plaka = kutu: blok gibiyse yuvarlatılmış kutu
        us = sorted(set(round(p[0], 6) for p in pts)); vs = sorted(set(round(p[1], 6) for p in pts))
        if len(us) == 2 and len(vs) == 2:
            Mb = M @ Matrix.Translation((0, (us[0] + us[1]) / 2, (vs[0] + vs[1]) / 2)) @ Matrix.Diagonal((th[0], us[1] - us[0], vs[1] - vs[0], 1.0))
            if is_block(Mb):
                rounded_box(part, Mb, reg, ROUND_N)
                return
    T = [part.vert(M @ Vector((th[i] * 0.5, pts[i][0], pts[i][1]))) for i in range(n)]
    B = [part.vert(M @ Vector((-th[i] * 0.5, pts[i][0], pts[i][1]))) for i in range(n)]
    tris = geometry.tessellate_polygon([[Vector((p[0], p[1], 0)) for p in pts]])
    for a, b, c in tris:
        pa, pb, pc = (Vector((*pts[k], 0)) for k in (a, b, c))
        if (pb - pa).cross(pc - pa).z < 0:
            a, c = c, a
        part.face([T[a], T[b], T[c]], [(0, 0)] * 3, reg, smooth=False)
        part.face([B[c], B[b], B[a]], [(0, 0)] * 3, reg, smooth=False)
    for i in range(n):
        j = (i + 1) % n
        if math.dist(pts[i], pts[j]) < 1e-6:
            continue
        part.face([T[j], T[i], B[i], B[j]], [(0, 0)] * 4, side_reg, smooth=False)


def add_raw(part, tris, regs):
    for (a, b, c), reg in zip(tris, regs):
        ia = part.vert(a); ib = part.vert(b); ic = part.vert(c)
        part.face([ia, ib, ic], [(0, 0)] * 3, reg, smooth=True)


# ====================================================================== UV (bölge kutusuna göre düzlemsel, en-boy korunur)
def auto_uv(part):
    regbox = {}
    for idx, uvs, reg, sm in part.f:
        for i in idx:
            p = part.v[i]
            lo, hi = regbox.get(reg, ([1e9] * 3, [-1e9] * 3))
            regbox[reg] = ([min(lo[k], p[k]) for k in range(3)], [max(hi[k], p[k]) for k in range(3)])
    newf = []
    for idx, uvs, reg, sm in part.f:
        P = [Vector(part.v[i]) for i in idx]
        nrm = Vector((0, 0, 0))
        for k in range(1, len(P) - 1):
            nrm += (P[k] - P[0]).cross(P[k + 1] - P[0])
        ax = max(range(3), key=lambda k: abs(nrm[k]))
        a, b = [k for k in range(3) if k != ax]
        lo, hi = regbox[reg]
        D = max(hi[a] - lo[a], hi[b] - lo[b], 1e-6)
        uv = [((p[a] - lo[a]) / D, (p[b] - lo[b]) / D) for p in P]
        newf.append((idx, tuple(uv), reg, sm))
    part.f = newf
    return regbox


# ====================================================================== ana dönüştürücü
def realize(mb, wid, hints=None, tex=None, role_fn=None, max_regions=18, part_name=None):
    """mb: gdshim.MB. hints: {renk anahtarı (r,g,b 1/24 yuvarlak) ya da 'cls:...': sınıf}. -> (Part, Atlas, Proxy, info)"""
    hints = hints or {}
    ops = flatten(mb)
    # renk -> bölge
    keys = {}
    def key_of(col):
        k = _ckey(col)
        if k not in keys:
            keys[k] = col
        return k
    for op in ops:
        if op[0] in ("prim", "slab"):
            key_of(op[3] if op[0] == "slab" and False else (op[3] if op[0] == "prim" else op[4]))
            if op[0] == "slab" and op[5] is not None:
                key_of(op[5])
        elif op[0] == "raw":
            for c in op[2]:
                key_of(c)
        elif op[0] == "tube":
            for c in (op[3] if isinstance(op[3], list) else [op[3]]):
                key_of(c)
    # çok renk: en yakın renkleri birleştir
    kl = list(keys)
    remap = {k: k for k in kl}
    while len(set(remap.values())) > max_regions:
        live = sorted(set(remap.values()))
        best = None
        for i in range(len(live)):
            for j in range(i + 1, len(live)):
                d = sum((live[i][q] - live[j][q]) ** 2 for q in range(3))
                if best is None or d < best[0]:
                    best = (d, live[i], live[j])
        _, a, b = best
        for k in remap:
            if remap[k] == b:
                remap[k] = a
    reg_of = {}
    for k in kl:
        rk = remap[k]
        reg_of[k] = "r%02d%02d%02d" % tuple(int(round(x * 24)) for x in rk)
    def R(col):
        return reg_of[_ckey(col)]
    part = Part(part_name or wid)
    proxy = Proxy()
    role = role_fn or (lambda op, M: "misc")
    for op in ops:
        if op[0] == "prim":
            _, kind, M, col, seg = op
            part.cur_role = role(op, M)
            add_prim(part, kind, M, seg, R(col))
            cols = [tuple(M[i][j] for i in range(3)) for j in range(3)]
            proxy.add_basis(kind if kind in ("box", "cyl", "cone", "sphere", "torus") else ("cyl" if kind in ("frustum", "hemi", "halfcyl") else "box"),
                            cols, (M[0][3], M[1][3], M[2][3]), seg=max(seg, 4), role=part.cur_role)
        elif op[0] == "slab":
            _, pts, th, M, col, side = op
            part.cur_role = role(op, M)
            add_slab(part, pts, th, M, R(col), R(side) if side is not None else R(col))
            top = [M @ Vector((th[i] * .5, pts[i][0], pts[i][1])) for i in range(len(pts))]
            bot = [M @ Vector((-th[i] * .5, pts[i][0], pts[i][1])) for i in range(len(pts))]
            proxy.items.append((part.cur_role, top + bot, "hull"))
        elif op[0] == "raw":
            _, tris, cols = op
            part.cur_role = role(op, None)
            add_raw(part, tris, [R(c) for c in cols])
            for t in tris:
                proxy.items.append((part.cur_role, list(t), "tri"))
        elif op[0] == "tube":
            _, pts, rad, col, seg, sub, ca, cb, M = op
            part.cur_role = role(op, M)
            radii = [float(r) if not hasattr(r, "x") else float(max(r.x, r.y)) for r in rad]
            c0 = col[0] if isinstance(col, list) else col
            W.ctube(part, pts, radii, R(c0), segs=max(8, seg), sub=sub, cap0=ca, cap1=cb)
            proxy.tube(pts, radii, role=part.cur_role)
    regbox = auto_uv(part)
    # atlas: bölge başına kare, boyu bölgenin en büyük ölçüsüne göre
    sizes = {}
    for reg, (lo, hi) in regbox.items():
        D = max(hi[k] - lo[k] for k in range(3))
        sizes[reg] = D
    total = sum(max(d, 0.02) ** 2 for d in sizes.values())
    S = tex or (1024 if max(sizes.values()) > 0.5 or len(sizes) > 14 else 512)
    budget = (S * 0.88) ** 2
    k = math.sqrt(budget / total) if total > 0 else 100
    A = None
    for attempt in range(12):
        A = Atlas(S)
        try:
            for reg in sorted(sizes, key=lambda r: -sizes[r]):
                px = int(max(24, min(S * 0.6, max(sizes[reg], 0.02) * k)))
                col = keys[[kk for kk in kl if reg_of[kk] == reg][0]]
                rk = [kk for kk in kl if reg_of[kk] == reg][0]
                cls = hints.get(remap[rk]) or hints.get(reg) or classify(col)
                pn, pp = painter_for(cls, G.Color(*remap[rk]))
                A.add(reg, pn, pp, px, px)
            break
        except RuntimeError:
            k *= 0.85
    A.region_game = {reg: tuple(remap[[kk for kk in kl if reg_of[kk] == reg][0]]) for reg in sizes}
    info = {"regions": {reg: classify(keys[[kk for kk in kl if reg_of[kk] == reg][0]]) for reg in sizes}, "ops": len(ops)}
    return part, A, proxy, info


def bevel_for(part):
    lo, hi = part.aabb()
    D = max(hi[k] - lo[k] for k in range(3))
    return min(0.003, max(0.0006, D * 0.002))


# ====================================================================== oyun rengi örnekleri (renk denetimi)
def _local_samples(kind):
    if kind in ("box", "prism", "halfcyl"):
        return [(.5, 0, 0), (-.5, 0, 0), (0, .5, 0), (0, -.5, 0), (0, 0, .5), (0, 0, -.5)]
    if kind in ("cyl", "frustum"):
        return [(math.sin(a) * .5, 0, math.cos(a) * .5) for a in [k * math.pi / 4 for k in range(8)]] + [(0, .5, 0), (0, -.5, 0)]
    if kind == "cone":
        return [(math.sin(a) * .25, 0, math.cos(a) * .25) for a in [k * math.pi / 4 for k in range(8)]] + [(0, -.5, 0)]
    if kind in ("sphere", "hemi"):
        return [(.5, 0, 0), (-.5, 0, 0), (0, .5, 0), (0, 0, .5), (0, 0, -.5)] + ([(0, -.5, 0)] if kind == "sphere" else [])
    if kind == "torus":
        return [(math.sin(a) * .5, 0, math.cos(a) * .5) for a in [k * math.pi / 4 for k in range(8)]]
    return [(0, 0, 0)]


def game_samples(mb):
    out = []
    for op in flatten(mb):
        if op[0] == "prim":
            _, kind, M, col, seg = op
            out += [(M @ Vector(p), (col.r, col.g, col.b)) for p in _local_samples(kind)]
        elif op[0] == "slab":
            _, pts, th, M, col, side = op
            n = len(pts)
            cu = sum(p[0] for p in pts) / n; cv = sum(p[1] for p in pts) / n
            for sg in (1, -1):
                out.append((M @ Vector((sg * th[0] * .5, cu, cv)), (col.r, col.g, col.b)))
                for i in range(0, n, max(1, n // 12)):
                    u = (pts[i][0] * 2 + cu) / 3; v = (pts[i][1] * 2 + cv) / 3
                    out.append((M @ Vector((sg * th[i] * .5, u, v)), (col.r, col.g, col.b)))
            sc = side if side is not None else col
            for i in range(0, n, max(1, n // 16)):
                out.append((M @ Vector((0, pts[i][0], pts[i][1])), (sc.r, sc.g, sc.b)))
        elif op[0] == "raw":
            _, tris, cols = op
            st = max(1, len(tris) // 4000)
            for t, c in list(zip(tris, cols))[::st]:
                out.append(((t[0] + t[1] + t[2]) / 3, (c.r, c.g, c.b)))
        elif op[0] == "tube":
            _, pts, rad, col, *_ = op
            c0 = col[0] if isinstance(col, list) else col
            out += [(Vector(p), (c0.r, c0.g, c0.b)) for p in pts]
    return out


def is_default(mb):
    return len(mb.ops) == 1 and mb.ops[0][0] == "prim" and mb.ops[0][1] == "box" and not len(mb.idx) and \
        abs(mb.ops[0][2].basis.m[2, 2] - 0.2) < 1e-6 and abs(mb.ops[0][2].basis.m[0, 0] - 0.02) < 1e-6


def color_targets(wid, parts, atlas):
    """Her atlas bölgesi için oyundaki rengi bulur: bölgenin her yüzünün merkezine en yakın oyun parçasının rengi, alanla
    ağırlıklı ortanca. atlas.targets = {bölge: (rgb, pay)}"""
    from mathutils.kdtree import KDTree
    if getattr(atlas, "region_game", None):       # oyun kodundan kurulan model: bölge rengi doğrudan oyun rengi
        atlas.targets = {r: (c, 1.0) for r, c in atlas.region_game.items()}
        return atlas.targets
    try:
        mb = wm_mb(wid)
    except Exception:
        return None
    if mb is None or is_default(mb):
        return None
    S = game_samples(mb)
    if not S:
        return None
    kd = KDTree(len(S))
    for i, (p, c) in enumerate(S):
        kd.insert(p, i)
    kd.balance()
    acc = {}
    for part in parts:
        for idx, uvs, reg, sm in part.f:
            P = [Vector(part.v[i]) for i in idx]
            cen = sum(P, Vector()) / len(P)
            area = sum(((P[k] - P[0]).cross(P[k + 1] - P[0])).length * 0.5 for k in range(1, len(P) - 1))
            _, i, _ = kd.find(cen)
            acc.setdefault(reg, []).append((S[i][1], area))
    tg = {}
    for reg, L in acc.items():
        cols = np.array([c for c, _ in L]); w = np.array([a for _, a in L]) + 1e-12
        med = []
        for ch in range(3):
            o = np.argsort(cols[:, ch]); cw = np.cumsum(w[o]) / w.sum()
            med.append(float(cols[o[np.searchsorted(cw, 0.5)], ch]))
        med = np.array(med)
        share = float(w[np.linalg.norm(cols - med[None, :], axis=1) < 0.08].sum() / w.sum())
        tg[reg] = (tuple(med), round(share, 2))
    atlas.targets = tg
    return tg
