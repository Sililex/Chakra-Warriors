"""Kullanıcının reddettiği silahlar (2026-12-15) kaynaktan sıfırdan: Ryūjin, Fujaku (+tek), Gariandō (+kısa), ikiz hançer,
altın (chakra metali) kunai, Hiraishin kunai. Kutu blok yok: ağızlar baklava / tek ağız kesitli, kabzalar dönel, plakalar pahlı.
Sözleşme: kabza (0,0,0), namlu Godot +Z, toplam boy oyundaki prosedürel modelle aynı (vekil = oyun modeli)."""
import math
import numpy as np
from mathutils import Vector, Matrix
import wkit as W
from wkit import Part, Atlas, V3, grid, lathe, torus, slab, frame_fn, cap, catmull, _offset
import w_proc as P
from weapons_bl import finish_weapon

RB = "refs/weapons_bl/"


# ====================================================================== anime boyacıları (renkli ağız, ağ sargı, pul, yazı ...)
def _st(h, w):
    t = np.linspace(0, 1, h)[:, None] * np.ones((1, w))
    s = np.linspace(0, 1, w)[None, :] * np.ones((h, 1))
    return s, t


def _mix(col, c, m):
    c = np.asarray(c, dtype=float)
    return col * (1 - m[..., None]) + c[None, None, :] * m[..., None]


def p_dblade(h, w, p, seed):
    """iki ağızlı baklava ağız: t 0..1 bir ağızdan ötekine, sırt (orta çizgi) 0.5; bir yarı açık, öbür yarı ana ton,
    ağızlarda tek beyaz şerit"""
    s, t = _st(h, w)
    lt, mn, sh = W._tones(np.array(p["color"]), 1.2, 0.74)
    col = W._cel(h, w, mn, seed, 1.08, 0.9, 0.5)
    half = W._smooth(0.53, 0.47, t)
    col = _mix(col, lt, half * 0.75)
    col = _mix(col, sh, W._smooth(0.47, 0.53, t) * W._smooth(0.82, 0.62, t) * 0.25)
    ridge = W._smooth(0.025, 0.0, np.abs(t - 0.5))
    col = _mix(col, np.clip(lt * 1.06, 0, 1), ridge * 0.8)
    edge = W._smooth(0.075, 0.045, np.minimum(t, 1 - t))
    col = _mix(col, (0.97, 0.98, 1.0), edge)
    if p.get("chev"):           # Gariandō: zincir düğümü çizgileri (ok ucu biçimli), ağızlar boyunca
        n = p["chev"]
        f = (s * n + np.abs(t - 0.5) * p.get("chev_k", 1.4)) % 1.0
        m = W._smooth(0.05, 0.025, np.minimum(f, 1 - f)) * W._smooth(0.04, 0.08, np.minimum(t, 1 - t))
        col = _mix(col, sh * 0.8, m * 0.85)
    return W._flat(h, w, col, 0.7, 0.25)


def p_sblade(h, w, p, seed):
    """tek ağız: t 0 sırt (koyu), 1 ağız (beyaz şerit), arada tek yumuşak açık bant"""
    s, t = _st(h, w)
    lt, mn, sh = W._tones(np.array(p["color"]), 1.18, 0.7)
    col = W._cel(h, w, mn, seed, 1.08, 0.9, 0.5)
    col = _mix(col, sh, W._smooth(0.2, 0.14, t))
    band = W._smooth(0.5, 0.6, t) * W._smooth(0.86, 0.76, t)
    col = _mix(col, lt, band * 0.6)
    col = _mix(col, (0.97, 0.98, 1.0), W._smooth(0.9, 0.94, t))
    return W._flat(h, w, col, 0.7, 0.25)


def p_vplate(h, w, p, seed):
    """Gariandō ağız kökü: düz mavi plaka, kabzadan açılan V çizgisi + orta sırt"""
    s, t = _st(h, w)
    lt, mn, sh = W._tones(np.array(p["color"]), 1.22, 0.7)
    col = W._cel(h, w, mn, seed, 1.1, 0.85, 0.6)
    tl = 0.12 + np.abs(s - 0.5) * 1.3
    col = _mix(col, lt, (t > tl) * W._smooth(0.5, 0.47, s) * 0.55)
    v = W._smooth(0.03, 0.012, np.abs(t - tl))
    col = _mix(col, sh * 0.85, v)
    col = _mix(col, lt, W._smooth(0.012, 0.004, np.abs(s - 0.5)) * (t > 0.12))
    return W._flat(h, w, col, 0.72, 0.25)


def p_net(h, w, p, seed):
    """Fujaku kabzası: açık mavi üstüne koyu ağ (çapraz kafes)"""
    lt, mn, sh = W._tones(np.array(p["color"]), 1.15, 0.75)
    col = W._cel(h, w, mn, seed, 1.1, 0.85, 0.6)
    m = W._wrap_lines(h, w, max(6.0, w / 12.0), 1.0, 0.16)
    col = _mix(col, p["line"], m)
    return W._flat(h, w, col, 0.88, 0.0)


def p_xwrap(h, w, p, seed):
    """koyu sap üstüne açık bez sargı (çapraz)"""
    col = W._cel(h, w, np.array(p["color"]), seed, 1.15, 0.8, 0.6)
    m = W._wrap_lines(h, w, max(8.0, w / 7.0), 1.0, 0.2)
    lt, mn, sh = W._tones(np.array(p["line"]), 1.05, 0.8)
    tape = W._cel(h, w, mn, seed + 3, 1.05, 0.85, 0.5)
    col = col * (1 - m[..., None]) + tape * m[..., None]
    return W._flat(h, w, col, 0.9, 0.0)


def p_scales(h, w, p, seed):
    """Ryūjin kabzası: tuğla dizili yuvarlak köşeli pullar (s boy, t çevre)"""
    s, t = _st(h, w)
    lt, mn, sh = W._tones(np.array(p["color"]), 1.35, 0.55)
    ns, nr = p.get("ns", 9), p.get("nr", 7)
    u = s * ns
    v = t * nr + 0.5 * (np.floor(u) % 2)
    fu = u % 1.0; fv = v % 1.0
    d = np.minimum(np.minimum(fu, 1 - fu) * 1.0, np.minimum(fv, 1 - fv) * 1.0)
    col = np.ones((h, w, 1)) * mn[None, None, :]
    col = _mix(col, lt, W._smooth(0.25, 0.1, fu) * W._smooth(0.06, 0.16, d) * 0.7)
    col = _mix(col, sh * 0.7, W._smooth(0.07, 0.035, d))
    return W._flat(h, w, col, 0.75, 0.1)


def p_runes(h, w, p, seed):
    """Ryūjin halkası: çelik mavi, iki düz yüzde sarı yazı dizisi"""
    s, t = _st(h, w)
    col = W._cel(h, w, np.array(p["color"]), seed, 1.18, 0.78)
    rs = np.random.RandomState(seed)
    n = p.get("n", 40)
    k = np.floor(t * n).astype(int)
    f = t * n - k
    sh = rs.uniform(0.15, 0.45, n + 1)[np.clip(k, 0, n)]
    ln = rs.uniform(0.35, 0.75, n + 1)[np.clip(k, 0, n)]
    for a, b in p.get("bands", ((0.07, 0.26), (0.52, 0.72))):
        sb = (s - a) / (b - a)
        m = (sb > 0.3) * (sb < 0.3 + 0.4 * ln) * (f > sh) * (f < sh + 0.42)
        m2 = (sb > 0.18) * (sb < 0.82) * (f > 0.75) * (f < 0.9) * (rs.rand(h, 1) > 0.6)
        col = _mix(col, p["ink"], np.clip(m + m2, 0, 1).astype(float))
    return W._flat(h, w, col, 0.72, 0.25)


def p_kanji(h, w, p, seed):
    """Hiraishin kunai sargısı: krem bez, ön ve arkada dikey fırça yazısı (s boy, t çevre)"""
    col = W._cel(h, w, np.array(p["color"]), seed, 1.08, 0.82, 0.6)
    m = W._wrap_lines(h, w, max(9.0, w / 9.0), 2.2, 0.07, cross=False)
    lt, mn, sh = W._tones(np.array(p["color"]), 1.1, 0.78)
    col = _mix(col, sh, m * 0.6)
    rs = np.random.RandomState(seed)
    ink = np.zeros((h, w))
    yy, xx = np.mgrid[0:h, 0:w]
    ng = p.get("ng", 5)
    for (a, b) in ((0.13, 0.37), (0.63, 0.87)):
        y0, y1 = a * h, b * h
        cw = w * 0.82 / ng
        for g in range(ng):
            x0 = w * 0.09 + g * cw + cw * 0.12; x1 = x0 + cw * 0.76
            for _ in range(rs.randint(8, 12)):
                kind = rs.randint(3)
                if kind == 0:     # dikey (çevre yönünde) çizgi
                    px = rs.uniform(x0, x1); pa = (px, rs.uniform(y0, (y0 + y1) / 2)); pb = (px + rs.uniform(-2, 2), rs.uniform((y0 + y1) / 2, y1))
                elif kind == 1:   # yatay
                    py = rs.uniform(y0, y1); pa = (rs.uniform(x0, (x0 + x1) / 2), py); pb = (rs.uniform((x0 + x1) / 2, x1), py + rs.uniform(-2, 2))
                else:             # eğik
                    pa = (rs.uniform(x0, x1), rs.uniform(y0, y1)); pb = (rs.uniform(x0, x1), rs.uniform(y0, y1))
                ax, ay = pa; bx, by = pb
                dx, dy = bx - ax, by - ay
                L2 = dx * dx + dy * dy + 1e-9
                u = np.clip(((xx - ax) * dx + (yy - ay) * dy) / L2, 0, 1)
                d = np.hypot(xx - (ax + u * dx), yy - (ay + u * dy))
                ink = np.maximum(ink, W._smooth(2.6, 1.4, d))
    col = _mix(col, (0.06, 0.05, 0.05), ink)
    return W._flat(h, w, col, 0.9, 0.0)


W.ANIME_PAINTERS.update({"dblade": p_dblade, "sblade": p_sblade, "vplate": p_vplate, "net": p_net, "xwrap": p_xwrap,
                         "scales": p_scales, "runes": p_runes, "kanji": p_kanji})


# ====================================================================== geometri yardımcıları
def diamond(w, t, y0=0.0):
    """baklava kesit: ağızlar ±y, sırt ±x; ağızda ince ikincil pah"""
    if w < 1e-5:
        return [(0.0, y0)] * 8
    eb = min(0.0028, w * 0.25)
    te = max(0.00035, t * eb / w * 1.6)
    return [(0, y0 + w), (te, y0 + w - eb), (t, y0), (te, y0 - w + eb), (0, y0 - w), (-te, y0 - w + eb), (-t, y0), (-te, y0 + w - eb)]


def sections(part, st, reg, tip=None, uvt=None, regf=None, cap0=True):
    """st: [(z, [(x, y) ...])] aynı nokta sayısı; tip: (x, y, z) uç noktası. uvt(x, y, z) -> t; s = boy oranı."""
    z0 = st[0][0]; z1 = tip[2] if tip else st[-1][0]
    N = len(st[0][1])
    Pp = [[V3(x, y, z) for x, y in pts] for z, pts in st]
    if tip:
        Pp.append(V3(*tip))
    def uvf(i, j, r):
        if i >= len(st):
            return (1.0, uvt(*tip))
        z, pts = st[i]
        x, y = pts[j % N]
        return ((z - z0) / ((z1 - z0) or 1), uvt(x, y, z))
    rows = grid(part, Pp, regf or reg, uvf, closed=True)
    if cap0:
        cap(part, rows[0], reg, flip=True)
    return rows


def ribbon(part, path, hw, surf, reg, closed=False, lift=0.0007, sink=0.0012):
    """yüzeye yatık ince şerit (sarı zikzak vb.): path [(y, z)], surf(y, z) -> yüzey x (+ yüz için), her iki yüzde."""
    pts = [Vector((0, y, z)) for y, z in path]
    n = len(pts)
    for side in (1.0, -1.0):
        rows = []; UV = []
        L = 0.0
        for i in range(n):
            a = pts[(i - 1) % n] if closed else pts[max(i - 1, 0)]
            b = pts[(i + 1) % n] if closed else pts[min(i + 1, n - 1)]
            d = (b - a).normalized()
            nv = Vector((0, -d.z, d.y))
            if i:
                L += (pts[i] - pts[i - 1]).length
            ring = []
            for o, xo in ((hw, lift), (-hw, lift), (-hw, -sink), (hw, -sink)):
                q = pts[i] + nv * o
                ring.append(V3(side * (surf(q.y, q.z) + xo), q.y, q.z))
            rows.append(ring); UV.append([(L * 8, 0.0), (L * 8, 0.3), (L * 8, 0.6), (L * 8, 0.9), (L * 8, 1.0)])
        if closed:
            rows.append("first"); UV.append([(L * 8 + 0.1, v) for v in (0.0, 0.3, 0.6, 0.9, 1.0)])
        grid(part, rows, reg, W.arr_uv(UV), closed=True)


def rbox(part, M, reg, n=3, rr=0.35):
    P.rounded_box(part, M, reg, n, rr)


def S(x, y, z):
    return Matrix.Diagonal((x, y, z, 1.0))


def T(x, y, z):
    return Matrix.Translation((x, y, z))


def RX(d):
    return Matrix.Rotation(math.radians(d), 4, 'X')


def RY(d):
    return Matrix.Rotation(math.radians(d), 4, 'Y')


def RZ(d):
    return Matrix.Rotation(math.radians(d), 4, 'Z')


def game_proxy(wid):
    _, _, pr, _ = P.realize(P.wm_mb(wid), wid)
    return pr


def bool_cut(part, start, cutters, wall_reg, uvfn):
    """part'ın start'tan sonraki köşe / yüzlerini (tek gövde) delikli prizmalarla oyar (Blender kesin boolean).
    cutters: [(y, z) çokgen] x boyunca delik. Geri yazılan yüzlerde bölge eski bölge / wall_reg, UV uvfn(reg, Vector)."""
    import bpy, bmesh
    old_f = [f for f in part.f if min(f[0]) >= start]
    keep_f = [f for f in part.f if min(f[0]) < start]
    regs = sorted(set(f[2] for f in old_f))
    me = bpy.data.meshes.new("cut_src")
    vs = part.v[start:]
    me.from_pydata([tuple(v) for v in vs], [], [tuple(i - start for i in f[0]) for f in old_f])
    for r in regs + [wall_reg]:
        me.materials.append(bpy.data.materials.get("cutm_" + r) or bpy.data.materials.new("cutm_" + r))
    for poly, f in zip(me.polygons, old_f):
        poly.material_index = regs.index(f[2])
    ob = bpy.data.objects.new("cut_src", me); bpy.context.scene.collection.objects.link(ob)
    bm = bmesh.new()
    for poly in cutters:
        ring_a = [bm.verts.new((-0.06, y, z)) for y, z in poly]
        ring_b = [bm.verts.new((0.06, y, z)) for y, z in poly]
        n = len(poly)
        bm.faces.new(ring_a[::-1]); bm.faces.new(ring_b)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new([ring_a[i], ring_a[j], ring_b[j], ring_b[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    cm = bpy.data.meshes.new("cutter"); bm.to_mesh(cm); bm.free()
    for r in regs + [wall_reg]:
        cm.materials.append(bpy.data.materials.get("cutm_" + r))
    for poly in cm.polygons:
        poly.material_index = len(regs)
    co = bpy.data.objects.new("cutter", cm); bpy.context.scene.collection.objects.link(co)
    md = ob.modifiers.new("b", "BOOLEAN"); md.operation = "DIFFERENCE"; md.solver = "EXACT"; md.object = co
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    m2 = ev.to_mesh()
    role = part.role.get(start, "blade")
    newv = [tuple(v.co) for v in m2.vertices]
    newf = []
    mats = [m.name[5:] for m in m2.materials]
    for poly in m2.polygons:
        r = mats[poly.material_index] if poly.material_index < len(mats) else wall_reg
        newf.append((tuple(poly.vertices), r, poly.use_smooth or r != wall_reg))
    ev.to_mesh_clear()
    bpy.data.objects.remove(ob); bpy.data.objects.remove(co)
    # yeniden yaz
    del part.v[start:]
    for k in list(part.role):
        if k >= start:
            del part.role[k]
    part.f = keep_f
    part.sharp = set(e for e in part.sharp if max(e) < start)
    for p in newv:
        part.v.append(p); part.role[len(part.v) - 1] = role
    for idx, r, sm in newf:
        gi = [start + i for i in idx]
        part.face(gi, [uvfn(r, Vector(part.v[i])) for i in gi], r, smooth=(r != wall_reg))


# ====================================================================== RYŪJİN
def ryujin():
    """Kaynak refs/ryujin/dragon_blade_and_orbs.png (Dragon Blade Chronicles): uzun baklava kunai ağzı, ortasında sarı zikzak
    çerçeveli üç açık pencere, ağız kökünde yazılı kalın çelik halka (ağızla aynı düzlemde), iki çelik bilezik arasında
    turkuaz pullu kabza, kare çelik başlık (turuncu örgü püskül oyunda ayrı sarkan parça)."""
    wid = "ryujin"
    A = Atlas(512)
    A.add("blade", "dblade", {"color": (0.56, 0.68, 0.76)}, 300, 120)
    A.add("wall", "metal", {"color": (0.36, 0.42, 0.48)}, 60, 60)
    A.add("zig", "gold", {"color": (0.9, 0.72, 0.2)}, 120, 40)
    A.add("ring", "runes", {"color": (0.48, 0.58, 0.66), "ink": (0.95, 0.82, 0.25)}, 120, 300)
    A.add("scales", "scales", {"color": (0.16, 0.52, 0.5), "ns": 9, "nr": 8}, 220, 160)
    A.add("steel", "metal", {"color": (0.56, 0.68, 0.76)}, 120, 120)
    A.add("cap", "iron", {"color": (0.3, 0.38, 0.44)}, 60, 60)
    b = Part(wid)
    # ---- ağız: kökte halkaya oturan omuz, en geniş yer z .21, uç z 1.0
    zb, zs, zw, zt = 0.128, 0.16, 0.215, 1.0
    def wz(z):
        if z <= zs:
            return 0.05 + (0.072 - 0.05) * (z - zb) / (zs - zb)
        if z <= zw:
            return 0.072 + (0.095 - 0.072) * ((z - zs) / (zw - zs)) ** 0.7
        u = (z - zw) / (zt - zw)
        return 0.095 * (1 - u) * (1 + 0.25 * u * (1 - u))
    def tz(z):
        return 0.012 + (0.0016 - 0.012) * max(0.0, (z - zb) / (zt - zb)) ** 0.9
    zs_ = [zb + (zs - zb) * k / 3 for k in range(3)] + [zs + (zw - zs) * k / 4 for k in range(4)] + [zw + (zt - zw) * (k / 24) for k in range(24)]
    st = [(z, diamond(wz(z), tz(z))) for z in zs_]
    start = len(b.v)
    b.cur_role = "blade"
    sections(b, st, "blade", tip=(0, 0, zt), uvt=lambda x, y, z: 0.5 + 0.5 * y / max(wz(z), 1e-4))
    wins = []
    for zc in (0.31, 0.43, 0.55):
        wins.append([(-0.03, zc - 0.028), (0.002, zc - 0.028), (0.03, zc + 0.028), (-0.002, zc + 0.028)])
    def uvfn(r, p):
        if r == "wall":
            return ((p.z * 9) % 1.0, 0.5 + p.x * 20)
        return ((p.z - zb) / (zt - zb), 0.5 + 0.5 * p.y / max(wz(p.z), 1e-4))
    bool_cut(b, start, wins, "wall", uvfn)
    # ---- sarı zikzak: pencereleri çerçeveler, aralarını bağlar (iki yüzde)
    def surf(y, z):
        w = max(wz(z), 1e-4)
        return tz(z) * max(0.0, 1 - abs(y) / w)
    for wpoly in wins:
        loop = _offset(wpoly, [-0.0042] * 4)
        ribbon(b, loop, 0.0026, surf, "zig", closed=True)
    zz = [(-0.052, 0.205), (-0.034, 0.278)]
    for k in range(len(wins) - 1):
        zz_seg = [(0.034, wins[k][2][1] + 0.004), (-0.034, wins[k + 1][0][1] - 0.004)]
        ribbon(b, zz_seg, 0.0026, surf, "zig")
    ribbon(b, zz, 0.0026, surf, "zig")
    ribbon(b, [(0.034, wins[-1][2][1] + 0.004), (0.0, 0.66)], 0.0026, surf, "zig")
    # ---- halka: yassı kalın çelik bilezik, ağızla aynı düzlem (eksen x), merkez z .07
    b.cur_role = "guard"
    prof = [(0.052, -0.008), (0.055, -0.011), (0.077, -0.011), (0.08, -0.008), (0.08, 0.008), (0.077, 0.011), (0.055, 0.011), (0.052, 0.008)]
    lathe(b, prof, 40, "ring", M=T(0, 0, 0.07) @ RY(90), closed_prof=True)
    # ---- kabza: halka boynu bilezik, turkuaz pullu sap, başlık bileziği
    b.cur_role = "grip"
    lathe(b, [(0.0, -0.032), (0.026, -0.032), (0.03, -0.028), (0.03, -0.012), (0.026, -0.006), (0.018, -0.004), (0.016, 0.012), (0.0, 0.012)],
          20, "steel", sharp_rows=(1, 4))
    lathe(b, [(0.0, -0.236), (0.0245, -0.236), (0.026, -0.2), (0.026, -0.07), (0.0245, -0.03), (0.0, -0.03)], 20, "scales")
    lathe(b, [(0.0, -0.258), (0.027, -0.258), (0.031, -0.252), (0.031, -0.236), (0.027, -0.23), (0.0, -0.23)], 20, "steel", sharp_rows=(1, 4))
    # ---- kare başlık (45° dönük), alt yüzde gömük koyu kare
    b.cur_role = "pommel"
    rbox(b, T(0, 0, -0.2795) @ RZ(45) @ S(0.0695, 0.0695, 0.05), "steel", 3, 0.3)
    rbox(b, T(0, 0, -0.3025) @ RZ(45) @ S(0.042, 0.042, 0.004), "cap", 2, 0.4)
    finish_weapon(wid, b, A, game_proxy(wid), blade_roles=("blade",), grip_roles=("grip", "pommel"),
                  notes="kaynaktan yeniden (2026-12-15): baklava ağız + 3 açık pencere, sarı zikzak çerçeve, yazılı yassı halka, pullu sap, kare başlık",
                  sources=["refs/ryujin/dragon_blade_and_orbs.png"])


# ====================================================================== FUJAKU
def _fujaku(wid, merged):
    """Kaynak refs/fujaku/Shoken.png (Fujaku Hishō Shōken, anime 217): ince düz açık mavi ağız (orta sırt), ağız tarafı geniş
    altın üçgen balçak + ortada çerçeveli yeşil taş, açık mavi üstüne koyu ağ sargılı kabza, altın topuz başlık.
    Tek kılıç: iki ağız yan yana birleşmiş, ortada koyu ek çizgisi."""
    A = Atlas(512)
    A.add("blade", "dblade", {"color": (0.62, 0.78, 0.9)}, 320, 120)
    A.add("seam", "metal", {"color": (0.3, 0.42, 0.52)}, 80, 40)
    A.add("gold", "gold", {"color": (0.74, 0.6, 0.24)}, 160, 160)
    A.add("gold_e", "gold", {"color": (0.86, 0.72, 0.34)}, 160, 40)
    A.add("gem", "lacquer", {"color": (0.2, 0.68, 0.52)}, 60, 60)
    A.add("grip", "net", {"color": (0.56, 0.72, 0.86), "line": (0.22, 0.28, 0.4)}, 220, 140)
    b = Part(wid)
    L = 1.04 if merged else 0.74
    w0 = 0.042 if merged else 0.021
    zb, ztp = 0.075, L - (0.09 if merged else 0.075)
    def wz(z):
        if z <= ztp:
            return w0 * (1.0 - 0.06 * (z - zb) / (ztp - zb))
        u = (z - ztp) / (L - ztp)
        return w0 * 0.94 * (1 - u ** 1.15)
    t0 = 0.0052
    b.cur_role = "blade"
    zs_ = [zb + (ztp - zb) * k / 10 for k in range(10)] + [ztp + (L - ztp) * k / 6 for k in range(6)]
    if not merged:
        st = [(z, diamond(wz(z), t0 * (1 - 0.6 * (z - zb) / (L - zb)))) for z in zs_]
        sections(b, st, "blade", tip=(0, 0, L), uvt=lambda x, y, z: 0.5 + 0.5 * y / max(wz(z), 1e-4))
    else:
        def sec(z):
            w = wz(z); t = t0 * (1 - 0.5 * (z - zb) / (L - zb)); h = w * 0.5
            eb = min(0.0028, w * 0.12); te = max(0.00035, t * 0.25); sd = 0.0025 if w > 0.006 else w * 0.3; ts = t * 0.55
            return [(0, w), (te, w - eb), (t, h), (ts, sd), (ts, -sd), (t, -h), (te, -w + eb), (0, -w), (-te, -w + eb), (-t, -h),
                    (-ts, -sd), (-ts, sd), (-t, h), (-te, w - eb)]
        st = [(z, sec(z)) for z in zs_]
        regs = lambda j: "seam" if j in (3, 10) else "blade"
        sections(b, st, "blade", tip=(0, 0, L), regf=regs, uvt=lambda x, y, z: min(1.0, abs(y) / max(wz(z), 1e-4)))
    # ---- balçak: ağız tarafı geniş altın üçgen (kaynakta tepe kabzaya bakar), pahlı kenar
    b.cur_role = "guard"
    gw = 0.075
    tri = [(-0.016, -0.012), (0.016, -0.012), (gw, 0.082), (gw - 0.006, 0.094), (-gw + 0.006, 0.094), (-gw, 0.082)]
    slab(b, tri, [], 0.022, frame_fn((0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)), "gold", "gold_e", bevel=0.0045)
    for sx in (1.0, -1.0):      # çerçeveli yeşil taş (iki yüzde)
        torus(b, 0.0135, 0.0024, "gold_e", M=T(sx * 0.0105, 0, 0.052) @ RY(90), segs=20, tsegs=6)
        lathe(b, [(0.0, -0.0001), (0.0118, 0.0), (0.0098, 0.0035), (0.0055, 0.0055), (0.0, 0.0062)], 16, "gem",
              M=T(sx * 0.0098, 0, 0.052) @ RY(90 * sx))
    # ---- kabza + topuz
    b.cur_role = "grip"
    lathe(b, [(0.0, -0.176), (0.0142, -0.176), (0.0152, -0.165), (0.0155, -0.03), (0.0148, -0.004), (0.0, -0.004)], 16, "grip")
    lathe(b, [(0.0, -0.215), (0.0155, -0.215), (0.0195, -0.209), (0.02, -0.186), (0.0168, -0.176), (0.013, -0.17), (0.0, -0.17)], 16, "gold",
          sharp_rows=(1, 3))
    finish_weapon(wid, b, A, game_proxy(wid), blade_roles=("blade",), grip_roles=("grip", "guard"),
                  notes="kaynaktan yeniden (2026-12-15): " + ("birleşik çift ağız, orta ek çizgisi" if merged else "ince düz baklava ağız")
                        + ", altın üçgen balçak + yeşil taş, ağ sargılı kabza, altın başlık",
                  sources=["refs/fujaku/Shoken.png"])


# ====================================================================== GARİANDŌ
def _gariando(wid, short):
    """Kaynak refs/gariando/Garian_Sword.png: geniş mavi ağız kökü (kabzadan V çizgisi), üç çatal (orta uzun, yanlar kısa) ve
    çatallarda zincir düğümü çizgileri (ok ucu), aralarında dar yarık; ucu ağıza doğru kalkık pahlı altın balçak, açık leylak-gri
    incelen kabza, altın halkada yeşil taş başlık. Kısa hal: yalnız kabza + kök (ağızlar zincirle açılmış)."""
    A = Atlas(512)
    A.add("blade", "dblade", {"color": (0.25, 0.32, 0.78), "chev": 6, "chev_k": 1.3}, 320, 100)
    A.add("blade_s", "dblade", {"color": (0.25, 0.32, 0.78), "chev": 4, "chev_k": 1.3}, 170, 80)
    A.add("plate", "vplate", {"color": (0.25, 0.32, 0.78)}, 150, 130)
    A.add("plate_e", "metal", {"color": (0.42, 0.5, 0.88)}, 160, 40)
    A.add("gold", "gold", {"color": (0.86, 0.76, 0.46)}, 160, 100)
    A.add("gold_e", "gold", {"color": (0.95, 0.86, 0.6)}, 160, 40)
    A.add("grip", "lacquer", {"color": (0.82, 0.78, 0.76)}, 120, 90)
    A.add("gem", "lacquer", {"color": (0.25, 0.72, 0.56)}, 50, 50)
    b = Part(wid)
    fr = frame_fn((0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0))
    # ---- ağız kökü plakası (pahlı)
    b.cur_role = "blade"
    plate = [(-0.052, 0.03), (0.052, 0.03), (0.088, 0.13), (0.09, 0.235), (0.05, 0.235), (0.032, 0.262), (-0.032, 0.262),
             (-0.05, 0.235), (-0.09, 0.235), (-0.088, 0.13)]
    slab(b, plate, [], 0.02, fr, "plate", "plate_e", bevel=0.004)
    if not short:
        # ---- üç çatal: baklava kesit, orta z .24 -> 1.06, yanlar y ±.07 z .2 -> .74
        for yc, wv, z0, zt, ztp, reg, n_ in ((0.0, 0.032, 0.24, 1.06, 0.9, "blade", 26), (0.07, 0.02, 0.2, 0.74, 0.62, "blade_s", 16),
                                             (-0.07, 0.02, 0.2, 0.74, 0.62, "blade_s", 16)):
            def wz(z, wv=wv, z0=z0, zt=zt, ztp=ztp):
                if z <= ztp:
                    return wv
                u = (z - ztp) / (zt - ztp)
                return wv * (1 - u ** 1.2)
            th = 0.0095 if yc == 0 else 0.0078
            zs_ = [z0 + (ztp - z0) * k / (n_ - 6) for k in range(n_ - 6)] + [ztp + (zt - ztp) * k / 6 for k in range(6)]
            st = [(z, diamond(wz(z), th * (1 - 0.55 * max(0, z - ztp) / (zt - ztp)), yc)) for z in zs_]
            sections(b, st, reg, tip=(0, yc, zt), uvt=lambda x, y, z, yc=yc, wz=wz: 0.5 + 0.5 * (y - yc) / max(wz(z), 1e-4))
    # ---- balçak: uçları ağıza doğru kalkık, pahlı altın kol
    b.cur_role = "guard"
    gd = [(-0.13, 0.05), (-0.1, 0.0), (0.1, 0.0), (0.13, 0.05), (0.118, 0.054), (0.05, 0.04), (-0.05, 0.04), (-0.118, 0.054)]
    slab(b, gd, [], 0.034, fr, "gold", "gold_e", bevel=0.007)
    # ---- kabza: ağızdan başlığa incelen
    b.cur_role = "grip"
    lathe(b, [(0.0, -0.186), (0.0118, -0.186), (0.0125, -0.17), (0.0165, -0.02), (0.017, 0.004), (0.0, 0.004)], 18, "grip")
    lathe(b, [(0.0, -0.194), (0.0145, -0.194), (0.0165, -0.19), (0.0165, -0.18), (0.0135, -0.176), (0.0, -0.176)], 18, "gold", sharp_rows=(1, 4))
    # ---- başlık: altın halka içinde yeşil taş (halka ağızla aynı düzlemde)
    b.cur_role = "pommel"
    torus(b, 0.0245, 0.0065, "gold", M=T(0, 0, -0.2065) @ RY(90), segs=28, tsegs=10)
    lathe(b, [(0.0, -0.0195), (0.0105, -0.017), (0.017, -0.0095), (0.0195, 0.0), (0.017, 0.0095), (0.0105, 0.017), (0.0, 0.0195)], 20, "gem",
          M=T(0, 0, -0.2065) @ RY(90) @ S(1.0, 1.0, 0.85))
    finish_weapon(wid, b, A, game_proxy(wid), blade_roles=("blade",), grip_roles=("grip", "guard", "pommel"),
                  notes="kaynaktan yeniden (2026-12-15): " + ("kısa hal: kök plakası + kabza" if short else "üç çatallı baklava ağız + zincir düğümü çizgileri")
                        + ", pahlı altın balçak, incelen kabza, halkalı yeşil taş başlık",
                  sources=["refs/gariando/Garian_Sword.png", "refs/gariando/Garian_Sword3.png"])


# ====================================================================== İKİZ HANÇER (Shinobi Striker "Hidden Leaf Dagger")
def ikiz_hancer():
    """Kaynak refs/weapons_bl/ikiz_hancer/Hidden_Leaf_Blade.jpg (Shinobi Striker çift hançeri) + Knife.jpg: balçaksız düz tek
    ağızlı hançer, eğik kesik uç (sırt tarafında sivri), sırt kalın / ağız ince, ağız kökünde koyu bilezik, koyu sap üstüne açık
    çapraz bez sargı, oval koyu başlık. Boy oyundakiyle aynı (z -0.085 .. 0.283)."""
    wid = "ikiz_hancer"
    A = Atlas(512)
    A.add("blade", "sblade", {"color": (0.7, 0.72, 0.76)}, 300, 110)
    A.add("collar", "iron", {"color": (0.24, 0.24, 0.27)}, 120, 80)
    A.add("grip", "xwrap", {"color": (0.35, 0.22, 0.15), "line": (0.86, 0.84, 0.78)}, 200, 140)
    b = Part(wid)
    zb, zc, zt = 0.03, 0.232, 0.283
    ys0, ye0 = 0.0165, -0.0165
    def sec(z):
        if z <= zc:
            ys, ye, ts = ys0, ye0, 0.0032
        else:
            u = (z - zc) / (zt - zc)
            ys = ys0 - 0.008 * u ** 2; ye = ye0 + (0.0085 - ye0) * u ** 1.25; ts = 0.0032 * (1 - 0.7 * u)
        if ys - ye < 1e-4:
            ye = ys - 1e-4
        yg = ye + (ys - ye) * 0.38
        te = max(0.00035, ts * 0.12)
        return ys, ye, [(ts * 0.75, ys + 0.0004), (ts, ys - 0.0012), (ts * 0.92, yg), (te, ye + 0.0012), (0, ye), (-te, ye + 0.0012),
                        (-ts * 0.92, yg), (-ts, ys - 0.0012), (-ts * 0.75, ys + 0.0004)]
    zs_ = [zb + (zc - zb) * k / 8 for k in range(8)] + [zc + (zt - zc) * k / 8 for k in range(8)]
    st = []; SE = {}
    for z in zs_:
        ys, ye, pts = sec(z); st.append((z, pts)); SE[round(z, 6)] = (ys, ye)
    def uvt(x, y, z):
        ys, ye = SE.get(round(z, 6), (0.0085, 0.0084))
        return min(1.0, max(0.0, (ys - y) / max(ys - ye, 1e-4)))
    b.cur_role = "blade"
    sections(b, st, "blade", tip=(0, 0.0085, zt), uvt=uvt)
    b.cur_role = "grip"
    lathe(b, [(0.0, 0.017), (0.0175, 0.017), (0.02, 0.021), (0.02, 0.04), (0.0175, 0.045), (0.0, 0.045)], 18, "collar", sx=0.62, sy=1.0,
          sharp_rows=(1, 4))
    lathe(b, [(0.0, -0.07), (0.0155, -0.07), (0.0168, -0.06), (0.0172, 0.0), (0.0165, 0.02), (0.0, 0.02)], 18, "grip", sx=0.78, sy=1.0)
    lathe(b, [(0.0, -0.085), (0.0135, -0.085), (0.0175, -0.081), (0.0182, -0.072), (0.0165, -0.066), (0.0, -0.066)], 18, "collar",
          sx=0.78, sy=1.0, sharp_rows=(1,))
    finish_weapon(wid, b, A, game_proxy(wid), blade_roles=("blade",), grip_roles=("grip",),
                  notes="kaynaktan yeniden (2026-12-15): Shinobi Striker Hidden Leaf Dagger biçimi, tek ağız kesit, eğik uç, çapraz sargı",
                  sources=["refs/weapons_bl/ikiz_hancer/Hidden_Leaf_Blade.jpg", "refs/weapons_bl/ikiz_hancer/Knife.jpg"])


# ====================================================================== ALTIN (CHAKRA METALİ) KUNAI
def altin_kunai():
    """Kaynak refs/weapons_bl/altin_kunai/Kunai.jpg (Shinobi Striker kunai) + refs/weapons_bl/kunai/Kunai.png (anime): baklava
    uçurtma ağız, sargılı sap, ağızla aynı düzlemde halka. Chakra metali: ağız altın tonu (oyun rengi), sap koyu sargı, halka
    koyu demir. Boy oyundaki gibi (z -0.087 .. 0.185)."""
    wid = "altin_kunai"
    A = Atlas(512)
    A.add("blade", "dblade", {"color": (0.85, 0.7, 0.3)}, 260, 110)
    A.add("grip", "tape", {"color": (0.17, 0.16, 0.17)}, 200, 120)
    A.add("ring", "iron", {"color": (0.2, 0.19, 0.18)}, 140, 80)
    b = Part(wid)
    zb, zw, zt = 0.026, 0.06, 0.185
    Wm, Tm = 0.026, 0.0066
    def wz(z):
        if z <= zw:
            return 0.0058 + (Wm - 0.0058) * ((z - zb) / (zw - zb)) ** 0.85
        u = (z - zw) / (zt - zw)
        return Wm * (1 - u) * (1 + 0.16 * u)
    def tz(z):
        if z <= zw:
            return 0.0048 + (Tm - 0.0048) * (z - zb) / (zw - zb)
        u = (z - zw) / (zt - zw)
        return Tm * (1 - u) + 0.0003
    zs_ = [zb + (zw - zb) * k / 7 for k in range(7)] + [zw + (zt - zw) * k / 14 for k in range(14)]
    b.cur_role = "blade"
    sections(b, [(z, diamond(wz(z), tz(z))) for z in zs_], "blade", tip=(0, 0, zt), uvt=lambda x, y, z: 0.5 + 0.5 * y / max(wz(z), 1e-4))
    b.cur_role = "grip"
    lathe(b, [(0.0, 0.016), (0.0068, 0.016), (0.0082, 0.019), (0.0082, 0.027), (0.0062, 0.03), (0.0, 0.03)], 16, "ring", sharp_rows=(1, 4))
    lathe(b, [(0.0, -0.052), (0.0082, -0.052), (0.0089, -0.049), (0.0089, 0.014), (0.0082, 0.017), (0.0, 0.017)], 16, "grip")
    b.cur_role = "ring"
    torus(b, 0.0145, 0.0032, "ring", M=T(0, 0, -0.0688) @ RY(90), segs=24, tsegs=8)
    lathe(b, [(0.0, -0.0512), (0.0048, -0.054), (0.0056, -0.0556), (0.0, -0.0556)], 10, "ring")
    finish_weapon(wid, b, A, game_proxy(wid), blade_roles=("blade",), grip_roles=("grip",),
                  notes="kaynaktan yeniden (2026-12-15): kunai biçimi (baklava ağız, halka ağızla aynı düzlemde), altın chakra metali ağız",
                  sources=["refs/weapons_bl/altin_kunai/Kunai.jpg", "refs/weapons_bl/kunai/Kunai.png"])


# ====================================================================== HİRAİSHİN KUNAİ (Minato)
def hiraishin_kunai():
    """Kaynak refs/weapons_bl/hiraishin_kunai/Minato_Kunai.png (anime karesi, = refs/auto/hiraishin_kunai.png), piksel ölçüsü:
    halka tepesi y0 -> ağız ucu y945 px = oyun boyu 0.684 m (0.000724 m/px). Halka dış çap 142 px, boru 35 px; boyun 100-122;
    krem kâğıt sargılı kalın sap 120-362 (çap 118 px, dört büyük formül yazısı); üç küçülen disk 362-420; kubbe biçimli hilal
    balçak 420 (tepe) -> uçlar 562 (açıklık 360 px, uçlar ağız yönüne kıvrık, alt / iç kenarlar keskin ve açık tonda);
    orta ağız köke 100 px enli, 945'te sivri, ortada sırt (bir yarı koyu, bir yarı açık)."""
    wid = "hiraishin_kunai"
    k = 0.000724
    Z = lambda ypx: -0.204 + ypx * k
    A = Atlas(512)
    A.add("blade", "dblade", {"color": (0.44, 0.44, 0.47)}, 280, 110)
    A.add("prong", "metal", {"color": (0.42, 0.42, 0.45)}, 160, 120)
    A.add("prong_e", "edge", {"color": (0.86, 0.87, 0.9)}, 160, 40)
    A.add("prong_b", "metal", {"color": (0.5, 0.5, 0.53)}, 160, 40)
    A.add("grip", "kanji", {"color": (0.86, 0.75, 0.56), "ng": 4}, 260, 170)
    A.add("grey", "metal", {"color": (0.4, 0.4, 0.43)}, 140, 80)
    b = Part(wid)
    # ---- orta ağız (baklava kesit)
    z0, zt = Z(468), Z(945)
    def wz(z):
        u = (z - z0) / (zt - z0)
        return 50 * k * (1 - u) ** 1.05
    def tz(z):
        return 0.0095 * (1 - 0.85 * (z - z0) / (zt - z0)) + 0.0003
    zs_ = [z0 + (zt - z0) * (q / 22) for q in range(22)]
    b.cur_role = "blade"
    sections(b, [(z, diamond(wz(z), tz(z))) for z in zs_], "blade", tip=(0, 0, zt), uvt=lambda x, y, z: 0.5 + 0.5 * y / max(wz(z), 1e-4))
    # ---- hilal balçak: kubbe dış kenar kör, alt (iç) kenarlar ve uçlar keskin
    fr = frame_fn((0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0))
    outer = [(-180, 562), (-150, 505), (-110, 463), (-60, 434), (0, 421), (60, 434), (110, 463), (150, 505), (180, 562)]
    inner = [(180, 562), (150, 534), (110, 508), (70, 490), (42, 484)]
    o_s = catmull([(x * k, Z(y)) for x, y in outer], 4)
    i_s = catmull([(x * k, Z(y)) for x, y in inner], 4)
    poly = o_s + i_s[1:] + [(42 * k, Z(500)), (-42 * k, Z(500))] + [(-x, z) for x, z in i_s[::-1][:-1]]
    nO, nI = len(o_s), len(i_s) - 1
    ramp = [min(1.0, 0.25 + 0.75 * q / 4) for q in range(1, nI + 1)]       # uca yakın ince yerde taşlama daralır
    ew = [0.0] * nO + ramp + [0.0, 0.0] + ramp[::-1]
    ew[0] = 0.2; ew[nO - 1] = 0.2
    b.cur_role = "guard"
    slab(b, poly, [], 0.013, fr, "prong", "prong_b", "prong_e", bevel=0.0014, edge_w=ew, grind=0.0075)
    # ---- diskler, sap, boyun, halka
    b.cur_role = "grip"
    for (ya, yb, r) in ((362, 382, 50), (381, 401, 42), (400, 424, 33)):
        za, zb_ = Z(ya), Z(yb); rr = r * k
        lathe(b, [(0.0, za), (rr * 0.88, za), (rr, za + 0.003), (rr, zb_ - 0.003), (rr * 0.88, zb_), (0.0, zb_)], 22, "grey")
    za, zb_ = Z(118), Z(364); R = 56 * k
    lathe(b, [(0.0, za), (R * 0.7, za), (R * 0.93, za + 0.005), (R, za + 0.014), (R, zb_ - 0.014), (R * 0.93, zb_ - 0.005), (R * 0.7, zb_),
              (0.0, zb_)], 24, "grip")
    lathe(b, [(0.0, Z(96)), (0.0105, Z(96)), (0.0115, Z(104)), (0.0115, Z(124)), (0.0, Z(124))], 16, "grey")
    b.cur_role = "ring"
    Rc, rt = 53.5 * k, 17.5 * k
    torus(b, Rc, rt, "grey", M=T(0, 0, -0.204 + Rc + rt) @ RY(90), segs=36, tsegs=12, sx=1.0, sy=1.0)
    finish_weapon(wid, b, A, game_proxy(wid), blade_roles=("blade",), grip_roles=("grip",),
                  notes="animeden piksel ölçüsüyle yeniden (2026-12-15): kubbe hilal balçak + uzun orta ağız, kalın krem formül sargısı, üç disk, kalın halka",
                  sources=["refs/weapons_bl/hiraishin_kunai/Minato_Kunai.png", "refs/auto/hiraishin_kunai.png"])


BUILDERS = {"ryujin": ryujin, "fujaku": lambda: _fujaku("fujaku", False), "fujaku_bir": lambda: _fujaku("fujaku_bir", True),
            "gariando": lambda: _gariando("gariando", False), "gariando_k": lambda: _gariando("gariando_k", True),
            "ikiz_hancer": ikiz_hancer, "altin_kunai": altin_kunai, "hiraishin_kunai": hiraishin_kunai}
W.NO_TARGET = set(BUILDERS)
