"""Ortak geçiş aileleri (10_ASSET_LISTESI §K "ortak"): merdiven / set-teras duvarı / köprü aileleri için yardımcılar.
asset_kit, big_kit, _pass_helpers ÜSTÜNE kurulur; onları değiştirmez. Yalnız stair_fam.py, terrace_fam.py, bridge_fam.py kullanır.

- Malzeme aileleri (biyom paleti onaylı köy setlerinden): stone (Konoha/Kiri gri granit), wood (orman köyleri), carved_rock
  (Iwa kahve-gri oyma kaya), metal (Ame çelik ızgara / Kumo), sandstone (Suna kerpiç + kumtaşı).
- Doku: M_* adları _tex_map kurallarına göre gri ayrıntı dokusu alır. _tex_map yalnız köy önekli assetlere uygulandığı için
  (stair_/terrace_/bridge_ öneki listede yok) burada apply_tex_map kök adına "rural_" eklenerek çağrılır (asset adı değişmez).
- rock(): gürültüyle bozulmuş alt bölümlü kutu (yassı yüzlü anime kaya), üst yüzü yosun / çimen malzemesi alır.
- rail(): 5 korkuluk türü (wood, stone, pipe, rope, adobe) taban çizgisi boyunca (merdiven eğimini izler) + -colonly katı.
- para(): dikey kenarlı paralelkenar prizma (eğimli yanak duvarı, korkuluk duvarı, kiriş).
"""
import math, random, os, sys
import bpy, bmesh
from mathutils import Vector, Matrix, noise
import asset_kit as K
import big_kit as BK
import _pass_helpers as PH

UP = Vector((0, 0, 1))
R_STD, T_STD = 1.0 / 6.0, 0.34     # rıht 0,1667 (≤ 0,17), basış 0,34 (≥ 0,32)


# ------------------------------------------------------------------ paletler
def pal(kind):
    p = {}
    p["iron"] = K.mat("M_metal_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6)
    p["rope"] = K.mat("M_rope", (0.58, 0.49, 0.35), rough=0.95)
    p["moss"] = K.mat("M_moss", (0.32, 0.45, 0.22), rough=0.95)
    p["moss_dk"] = K.mat("M_moss_dark", (0.22, 0.33, 0.16), rough=0.95)
    p["grass"] = K.mat("M_grass_top", (0.42, 0.56, 0.27), rough=0.95)
    p["wet"] = K.mat("M_wet_band", (0.20, 0.21, 0.20), rough=0.4)
    p["stain"] = K.mat("M_x_stain", (0.30, 0.30, 0.28), rough=0.9)
    p["earth"] = K.mat("M_earth", (0.47, 0.38, 0.28), rough=1.0)
    p["wood"] = K.mat("M_wood", (0.55, 0.36, 0.22))
    p["wood_dk"] = K.mat("M_wood_dark", (0.33, 0.21, 0.13))
    p["wood_lt"] = K.mat("M_wood_light", (0.70, 0.54, 0.36))
    if kind == "stone":
        p["step"] = K.mat("M_stone_slab", (0.66, 0.64, 0.60))
        p["mass"] = K.mat("M_stone_block", (0.58, 0.56, 0.52))
        p["dark"] = K.mat("M_stone_block_dark", (0.45, 0.43, 0.40))
        p["rail"] = p["mass"]
        p["rock"] = K.mat("M_rock_granite", (0.58, 0.57, 0.53), rough=0.9)
        p["rail_kind"] = "stone"
    elif kind == "wood":
        p["step"] = p["wood_lt"]
        p["mass"] = p["wood"]
        p["dark"] = p["wood_dk"]
        p["rail"] = p["wood"]
        p["rock"] = K.mat("M_rock_forest", (0.50, 0.49, 0.43), rough=0.9)
        p["stone"] = K.mat("M_stone_block", (0.56, 0.54, 0.50))
        p["rail_kind"] = "wood"
    elif kind == "carved_rock":
        p["step"] = K.mat("M_rock_carved", (0.66, 0.57, 0.48), rough=0.9)
        p["mass"] = K.mat("M_rock_iwa", (0.58, 0.48, 0.40), rough=0.9)
        p["dark"] = K.mat("M_rock_iwa_dark", (0.46, 0.38, 0.32), rough=0.9)
        p["rail"] = p["iron"]
        p["rock"] = p["mass"]
        p["rail_kind"] = "rope"
    elif kind == "metal":
        p["step"] = K.mat("M_ame_grate", (0.30, 0.32, 0.34), rough=0.5, metal=0.6)
        p["mass"] = K.mat("M_ame_steel", (0.36, 0.40, 0.43), rough=0.5, metal=0.5)
        p["dark"] = K.mat("M_ame_steel_dark", (0.24, 0.26, 0.28), rough=0.5, metal=0.5)
        p["rust"] = K.mat("M_ame_rust", (0.50, 0.31, 0.20), rough=0.85)
        p["conc"] = K.mat("M_concrete", (0.62, 0.62, 0.60))
        p["rail"] = K.mat("M_ame_pipe", (0.47, 0.55, 0.53), rough=0.45, metal=0.35)
        p["rock"] = K.mat("M_rock_basalt", (0.38, 0.39, 0.40), rough=0.9)
        p["rail_kind"] = "pipe"
    elif kind == "sandstone":
        p["step"] = K.mat("M_sandstone", (0.78, 0.62, 0.43), rough=0.9)
        p["mass"] = K.mat("M_adobe_sand", (0.80, 0.63, 0.42))
        p["dark"] = K.mat("M_adobe_sand_dark", (0.62, 0.46, 0.31))
        p["rail"] = p["mass"]
        p["rock"] = K.mat("M_rock_sandstone", (0.80, 0.56, 0.36), rough=0.9)
        p["wood"] = K.mat("M_wood_suna", (0.42, 0.28, 0.17))
        p["rail_kind"] = "adobe"
    elif kind == "concrete":
        p["step"] = K.mat("M_concrete", (0.66, 0.66, 0.64))
        p["mass"] = K.mat("M_concrete_wall", (0.60, 0.61, 0.60))
        p["dark"] = K.mat("M_concrete_dark", (0.46, 0.47, 0.47))
        p["rail"] = K.mat("M_ame_pipe", (0.47, 0.55, 0.53), rough=0.45, metal=0.35)
        p["rust"] = K.mat("M_ame_rust", (0.50, 0.31, 0.20), rough=0.85)
        p["rock"] = K.mat("M_rock_basalt", (0.38, 0.39, 0.40), rough=0.9)
        p["rail_kind"] = "pipe"
    p["kind"] = kind
    return p


# ------------------------------------------------------------------ geometri
def para(G, m, a, b, t, z0a, z1a, z0b=None, z1b=None, col=False, off=0.0):
    """a->b yatay doğrultuda, t kalınlıkta, dikey kenarlı prizma; a ucunda z0a..z1a, b ucunda z0b..z1b.
    off: kalınlık merkezinin doğrultuya dik kayması (+ = sol)."""
    a = Vector((a[0], a[1], 0)); b = Vector((b[0], b[1], 0))
    if z0b is None:
        z0b = z0a
    if z1b is None:
        z1b = z1a
    d = b - a; d.normalize()
    n = Vector((-d.y, d.x, 0))
    o = n * off
    h = n * (t / 2)
    bm = G._bm(m, col)
    q = [a + o - h, b + o - h, b + o + h, a + o + h]
    zl = [z0a, z0b, z0b, z0a]; zh = [z1a, z1b, z1b, z1a]
    v = [bm.verts.new((q[i].x, q[i].y, zl[i])) for i in range(4)] + [bm.verts.new((q[i].x, q[i].y, zh[i])) for i in range(4)]
    for f in [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
        bm.faces.new([v[j] for j in f])
    return v


def quad_prism(G, m, pts4, z0s, z1s, col=False):
    """Dört köşeli taban (sırayla, saat tersine), her köşede ayrı alt/üst kot (eğri kama basamak, sektör)."""
    bm = G._bm(m, col)
    lo = [bm.verts.new((p[0], p[1], z0s[i])) for i, p in enumerate(pts4)]
    hi = [bm.verts.new((p[0], p[1], z1s[i])) for i, p in enumerate(pts4)]
    bm.faces.new(list(reversed(lo)))
    bm.faces.new(hi)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))


def col_slab(root, name, corners_top, thick=0.3, base=None):
    """Üst yüzü 4 köşe (sırayla) olan eğimli plaka -colonly (yürüme rampası / güverte). base: alt yüz bu kota iner (dolu kama)."""
    bm = bmesh.new()
    top = [bm.verts.new(Vector(c)) for c in corners_top]
    if base is None:
        bot = [bm.verts.new(Vector(c) - UP * thick) for c in corners_top]
    else:
        bot = [bm.verts.new((c[0], c[1], base)) for c in corners_top]
    bm.faces.new(top)
    bm.faces.new(list(reversed(bot)))
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name + "-colonly", me)
    return K._link(o, root)


def col_strip(root, name, left, right, thick=0.3):
    """Sol / sağ kenar nokta dizilerinden şerit güverte (helis, sehim) -colonly."""
    bm = bmesh.new()
    L = [(bm.verts.new(Vector(a)), bm.verts.new(Vector(a) - UP * thick)) for a in left]
    R = [(bm.verts.new(Vector(b)), bm.verts.new(Vector(b) - UP * thick)) for b in right]
    for i in range(len(L) - 1):
        a0, a1, b0, b1 = L[i], L[i + 1], R[i], R[i + 1]
        bm.faces.new((a0[0], b0[0], b1[0], a1[0]))
        bm.faces.new((a0[1], a1[1], b1[1], b0[1]))
        bm.faces.new((a0[0], a1[0], a1[1], a0[1]))
        bm.faces.new((b0[0], b0[1], b1[1], b1[0]))
    bm.faces.new((L[0][0], L[0][1], R[0][1], R[0][0]))
    bm.faces.new((L[-1][0], R[-1][0], R[-1][1], L[-1][1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    return K._link(bpy.data.objects.new(name + "-colonly", me), root)


def loft4(G, m, bot4, z0, top4, z1, col=False):
    """Alt dörtgen (z0) -> üst dörtgen (z1), aynı köşe sırası (şevli duvar gövdesi)."""
    bm = G._bm(m, col)
    lo = [bm.verts.new((p[0], p[1], z0)) for p in bot4]
    hi = [bm.verts.new((p[0], p[1], z1)) for p in top4]
    bm.faces.new(list(reversed(lo)))
    bm.faces.new(hi)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))


def offset_poly(pts, dist):
    """Açık çoklu çizgiyi sol normaline dist kadar kaydır (köşelerde gönye)."""
    pts = [Vector((p[0], p[1], 0)) for p in pts]
    out = []
    n = len(pts)
    def nrm(a, b):
        d = (b - a).normalized()
        return Vector((-d.y, d.x, 0))
    for i in range(n):
        if i == 0:
            out.append(pts[0] + nrm(pts[0], pts[1]) * dist)
        elif i == n - 1:
            out.append(pts[-1] + nrm(pts[-2], pts[-1]) * dist)
        else:
            n1 = nrm(pts[i - 1], pts[i]); n2 = nrm(pts[i], pts[i + 1])
            m = (n1 + n2).normalized()
            out.append(pts[i] + m * (dist / max(0.2, m.dot(n1))))
    return out


def flush_colonly(G):
    """Geo'yu yalnız çarpışma nesnesi olarak boşalt (-colonly, malzemesiz)."""
    objs = G.flush()
    for o in objs:
        o.name = o.name.replace("-col", "") + "_c-colonly"
        o.data.materials.clear()
    return objs


def col_box(root, name, c, s):
    o = K.box(root, name, c, s, None)
    o.name = name + "-colonly"
    return o


def rock(root, name, m, c, size, seed, amp=0.25, cell=0.6, top=None, flat_top=False, taper=0.0, strata=0.0,
         col=True, keep_bottom=True, moss_low=None, freq=0.45, sides=None, round_=False, corner=0.14, shear_y=0.0,
         big=0.35, rot_z=0.0):
    """Yassı yüzlü kaya kütlesi: c merkez, size boyut. top: üst yüz malzemesi (yosun / çimen). flat_top: üst yüz düz
    kalır (yürünür). strata: yatay tabaka basamağı genliği (kumtaşı / Iwa). moss_low: (malzeme, yükseklik) dip yosunu.
    sides: bozulacak yan yüzler kümesi ('x-','x+','y-','y+'); None = hepsi (bitişik modül yüzü düz kalsın diye)."""
    rnd = random.Random(seed)
    off = Vector((rnd.uniform(0, 100), rnd.uniform(0, 100), rnd.uniform(0, 100)))
    sx, sy, sz = size
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    cuts = max(1, min(16, int(max(sx, sy, sz) / cell)))
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    e = 1e-4
    for v in bm.verts:
        p = v.co.copy()
        nx = (1 if p.x > 0.5 - e else -1 if p.x < -0.5 + e else 0)
        ny = (1 if p.y > 0.5 - e else -1 if p.y < -0.5 + e else 0)
        nz = (1 if p.z > 0.5 - e else -1 if p.z < -0.5 + e else 0)
        if sides is not None:
            if (nx < 0 and "x-" not in sides) or (nx > 0 and "x+" not in sides):
                nx = 0
            if (ny < 0 and "y-" not in sides) or (ny > 0 and "y+" not in sides):
                ny = 0
        if round_:      # kare kesit -> daire (sütun / iğne)
            px, py = p.x * 2, p.y * 2
            p = Vector((px * math.sqrt(max(0.0, 1 - py * py / 2)) / 2, py * math.sqrt(max(0.0, 1 - px * px / 2)) / 2, p.z))
        elif corner:    # kenar / köşe yuvarlatma (kutu görünmesin)
            ax, ay, az = abs(p.x) * 2, abs(p.y) * 2, abs(p.z) * 2
            kx = 1 - corner * max(ay ** 4 * (1 if (sides is None or ny) else 0.3), az ** 4 * (0 if (keep_bottom and p.z < 0) else 1))
            ky = 1 - corner * max(ax ** 4 * (1 if (sides is None or nx) else 0.3), az ** 4 * (0 if (keep_bottom and p.z < 0) else 1))
            kz = 1 - corner * 0.6 * max(ax ** 4, ay ** 4) if p.z > 0 else 1.0
            if sides is not None:
                if not nx and abs(p.x) > 0.5 - e: kx = 1.0
                if not ny and abs(p.y) > 0.5 - e: ky = 1.0
            p = Vector((p.x * kx, p.y * ky, p.z * kz))
        w = Vector((p.x * sx, p.y * sy, p.z * sz))
        tp = 1.0 - taper * (p.z + 0.5)
        w.x *= tp; w.y *= tp
        if keep_bottom and nz < 0:
            nz = 0
        if flat_top and nz > 0:
            nz = 0
        n = Vector((nx, ny, nz))
        if shear_y:
            w.z += (p.z + 0.5) * shear_y * w.y
        if round_ and (nx or ny):
            n = Vector((p.x, p.y, 0)).normalized() + Vector((0, 0, nz))
        if n.length < 0.5:
            v.co = (Matrix.Rotation(rot_z, 3, 'Z') @ w if rot_z else w) + Vector(c); continue
        n.normalize()
        q = w + off
        if big:
            w = w + n * (big * noise.noise(q * 0.12 + off * 0.5))
        d = amp * (noise.noise(q * freq) + 0.45 * noise.noise(q * freq * 2.7 + off) + 0.2 * noise.noise(q * freq * 6.0))
        if strata:
            zz = w.z + sz / 2
            d += strata * (0.5 + 0.5 * math.copysign(1, math.sin(zz * 2.4 + noise.noise(q * 0.3) * 1.5)))
        if nz > 0 and not flat_top:
            d *= 0.6
        if keep_bottom and p.z < -0.5 + e:
            d = max(d, -0.02)
        v.co = w + n * d
        if rot_z:
            v.co = Matrix.Rotation(rot_z, 3, 'Z') @ v.co
        v.co += Vector(c)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    me.materials.append(m)
    mi_top = mi_low = None
    if top is not None:
        me.materials.append(top); mi_top = len(me.materials) - 1
    if moss_low is not None:
        me.materials.append(moss_low[0]); mi_low = len(me.materials) - 1
    zb = c[2] - sz / 2
    for f in me.polygons:
        if mi_top is not None and f.normal.z > 0.55:
            f.material_index = mi_top
        elif mi_low is not None and f.center.z < zb + moss_low[1] * (0.6 + 0.8 * abs(noise.noise(Vector(f.center) * 0.7 + off))):
            f.material_index = mi_low
    o = bpy.data.objects.new(name + ("-col" if col else ""), me)
    return K._link(o, root)


# ------------------------------------------------------------------ korkuluk
def _resample(pts, step):
    pts = [Vector(p) for p in pts]
    out = [(pts[0], 0.0)]
    acc = 0.0
    for a, b in zip(pts[:-1], pts[1:]):
        L = (Vector((b.x, b.y)) - Vector((a.x, a.y))).length
        n = max(1, int(math.ceil(L / step - 1e-6)))
        for i in range(1, n + 1):
            out.append((a.lerp(b, i / n), acc + L * i / n))
        acc += L
    return out


def rail(G, root, p, pts, tag, h=1.05, step=1.5, kind=None, col=True, ends=(True, True)):
    """Taban çizgisi (yürüme kotu, kenar) boyunca korkuluk. kind None = paletin türü."""
    kind = kind or p["rail_kind"]
    pts = [Vector(q) for q in pts]
    up = UP
    if kind == "wood":
        m, md = p["wood"], p["wood_dk"]
        for i, (q, _) in enumerate(_resample(pts, step)):
            G.box(m, q + up * ((h + 0.05) / 2 - 0.1), (0.12, 0.12, h + 0.15))
            G.box(md, q + up * (h + 0.07), (0.15, 0.15, 0.04))
        for a, b in zip(pts[:-1], pts[1:]):
            G.seg_box(m, a + up * (h - 0.02), b + up * (h - 0.02), 0.11, 0.08)
            G.seg_box(md, a + up * (h * 0.5), b + up * (h * 0.5), 0.05, 0.07)
    elif kind == "stone":
        m = p["rail"]
        for i, (q, _) in enumerate(_resample(pts, step)):
            G.box(m, q + up * (h / 2 - 0.05), (0.22, 0.22, h + 0.1))
            G.cyl(p["dark"], q + up * (h + 0.04), 0.13, 0.08, segs=8, r2=0.06, smooth=False)
        for a, b in zip(pts[:-1], pts[1:]):
            G.seg_box(m, a + up * (h - 0.12), b + up * (h - 0.12), 0.2, 0.14)
            G.seg_box(p["dark"], a + up * 0.12, b + up * 0.12, 0.18, 0.24)
    elif kind == "pipe":
        m = p["rail"]
        for i, (q, _) in enumerate(_resample(pts, step)):
            G.cyl(m, q + up * (h / 2), 0.03, h, segs=6, smooth=False)
            G.box(p["dark"], q + up * 0.02, (0.12, 0.12, 0.04))
        G.tube(m, [q + up * h for q in pts], 0.035, segs=8)
        G.tube(m, [q + up * (h * 0.5) for q in pts], 0.025, segs=6)
    elif kind == "rope":
        posts = _resample(pts, step)
        for q, _ in posts:
            G.cyl(p["iron"], q + up * (h / 2 - 0.1), 0.035, h + 0.2, segs=6, smooth=False)
            G.cyl(p["iron"], q + up * (h - 0.02), 0.07, 0.03, segs=8, axis='X', smooth=False)
        for (a, _), (b, _) in zip(posts[:-1], posts[1:]):
            n = 6
            rp = []
            for k in range(n + 1):
                t = k / n
                rp.append(a.lerp(b, t) + up * (h - 0.06 - 0.16 * 4 * t * (1 - t)))
            G.tube(p["rope"], rp, 0.028, segs=6)
    elif kind == "adobe":
        m = p["rail"]
        for a, b in zip(pts[:-1], pts[1:]):
            para(G, m, a, b, 0.3, a.z - 0.15, a.z + h - 0.12, b.z - 0.15, b.z + h - 0.12)
        G.tube(m, [q + up * (h - 0.12) for q in pts], 0.16, segs=8)
    elif kind == "none":
        return
    if col:
        PH.rail_col(root, tag + "_rc", [tuple(q) for q in pts], h=h, t=0.12)


# ------------------------------------------------------------------ dip yosunu / yıpranma
def moss_base(G, p, a, b, seed, face_n, density=1.6, z=0.0):
    """a->b duvar dibi boyunca yosun yastıkları + ıslak koyu bant + birkaç çimen öbeği. face_n: duvarın dış normali."""
    rnd = random.Random(seed)
    a = Vector(a); b = Vector(b); n = Vector(face_n).normalized()
    L = (b - a).length
    d = (b - a).normalized()
    k = int(L * density)
    for i in range(k):
        t = (i + rnd.uniform(0.1, 0.9)) / k
        q = a.lerp(b, t) + n * rnd.uniform(-0.02, 0.12)
        q.z = z
        sx = rnd.uniform(0.35, 0.8)
        G.sphere(p["moss"] if rnd.random() < 0.6 else p["moss_dk"], q, 1.0, segs=7, rings=4,
                 scale=(sx * abs(d.x) + 0.25 * abs(n.x) + 0.05, sx * abs(d.y) + 0.25 * abs(n.y) + 0.05, rnd.uniform(0.12, 0.3)))


def wet_band(G, p, a, b, face_n, h=0.35, z=0.0):
    a = Vector(a); b = Vector(b); n = Vector(face_n).normalized()
    para(G, p["wet"], a + n * 0.015, b + n * 0.015, 0.03, z, z + h)


def stains(G, p, a, b, face_n, z_top, seed, n=4, z0=0.2, m=None):
    rnd = random.Random(seed)
    a = Vector(a); b = Vector(b); fn = Vector(face_n).normalized()
    for i in range(n):
        t = (i + rnd.uniform(0.2, 0.8)) / n
        q = a.lerp(b, t) + fn * 0.012
        hh = rnd.uniform(0.6, 1.6)
        w = rnd.uniform(0.12, 0.3)
        d = (b - a).normalized()
        para(G, m or p["stain"], q - d * w / 2, q + d * w / 2, 0.02, max(z0, z_top - hh), z_top - 0.1)


# ------------------------------------------------------------------ bitiş
def finish(root, G, name, views=None, ground=None, anim=None, fig=None, gs=()):
    if G is not None:
        G.flush()
    for g in gs:
        g.flush()
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import _tex_map
    _tex_map.apply_tex_map(root, "rural_" + name)       # stair_/terrace_/bridge_ öneki INCLUDE'da yok
    orig_sc = K._scene_for_render
    if ground is not None or fig is not None:
        PH.ground_at(ground if ground is not None else 0.0, fig)
    t = 0
    for o in root.children_recursive:
        if o.type == 'MESH' and not o.name.endswith("-colonly"):
            o.data.calc_loop_triangles(); t += len(o.data.loop_triangles)
    print("FAM_TRIS", name, t)
    kw = {}
    if views:
        kw["views"] = views
    if anim is not None and anim.rig is not None:
        import _prop_anim as A
        A.finish_anim(root, name, anim.rig, 240, check_frames=None, view=(30, 18))
    else:
        K.finish(root, name, video=False, **kw)
    K._scene_for_render = orig_sc
    return t
