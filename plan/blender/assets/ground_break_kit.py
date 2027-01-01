"""Gedō Mazō yer kırılma parçaları (yalnız Gedō'nun kendi kodu kullanır; ortak efekt değil).

Kaynak: refs/gedo_mazo/Demonic_Statue_of_the_Outer_Path.PNG (inişte ayak/el altından yıldız biçimli siyah çatlaklar,
kalkan levhalar), Earth_Release_Sandwich / B_attacks_Gedo_Mazo (havada kırık toprak-taş levhaları, üstü çimen, altı koyu),
Gedo_Mazo_transformation (köşeli küçük moloz). Tarz: 2-3 tonlu boyalı doku, düz/toon.

Çıktı: _tmp/assets/glb/gedo/gedo_ground_break.glb içinde nesneler:
  GB_crack_0..3    yıldız/radyal çatlak dekal mesh'i (yer +2 cm, yarıçap ~9 m; ölçekle büyüt)
  GB_slab_0..6     kalkan toprak/taş levha (üst çimen, yan katmanlı toprak, alt koyu toprak; köken = üst yüz ortası)
  GB_rubble_0..9   moloz/kaya/toprak topağı (0.3-1.3 m)
  GB_crater_rim    krater kırık kenar halkası (iç yarıçap ~9 m, dış ~15 m; 7 kopuk yay)
Çalıştır: blender -b --python plan/blender/assets/ground_break_kit.py
"""
import bpy, bmesh, math, os, random, sys
import numpy as np
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gedo_mazo as G

V = lambda *a: Vector(a)
OUT = os.path.join(G.OUT_GLB, "gedo_ground_break.glb")
TEX = os.path.join(G.TMP, "tex")
SHOT = os.path.join(G.SHOTS, "gedo_yer_kirilma.png")


def lin(c):
    return G.lin(c)


# ------------------------------------------------------------------ boyalı dokular (numpy, 2-3 ton)
def noise2(n, scale, seed):
    rng = np.random.default_rng(seed)
    g = rng.random((scale + 1, scale + 1))
    x = np.linspace(0, scale, n, endpoint=False)
    i = x.astype(int); f = x - i
    f = f * f * (3 - 2 * f)
    a = g[i][:, i]; b = g[i][:, i + 1]; c = g[i + 1][:, i]; d = g[i + 1][:, i + 1]
    fx = f[None, :]; fy = f[:, None]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(n, seed, oct_=(4, 9, 19), w=(0.55, 0.3, 0.15)):
    return sum(noise2(n, o, seed + k) * ww for k, (o, ww) in enumerate(zip(oct_, w)))


def save_tex(name, rgb):
    n = rgb.shape[0]
    img = bpy.data.images.new(name, n, n, alpha=False)
    a = np.ones((n, n, 4), np.float32)
    lin_ = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    a[..., :3] = lin_
    img.pixels = a.ravel()
    p = os.path.join(TEX, name + ".png")
    img.filepath_raw = p; img.file_format = 'PNG'; img.save()
    return p


def tones(mask_list, cols):
    n = mask_list[0].shape[0]
    out = np.zeros((n, n, 3), np.float32)
    out[:] = cols[0]
    for m, c in zip(mask_list, cols[1:]):
        out[m] = c
    return out


def make_textures():
    os.makedirs(TEX, exist_ok=True)
    n = 512
    # çimen üstü: açık yeşil zemin, koyu yeşil ot vuruşları, toprak lekesi
    f = fbm(n, 11)
    strokes = (noise2(n, 64, 5) > 0.72) & (fbm(n, 3) > 0.45)
    earth = f > 0.66
    grass = tones([strokes, earth], [(0.43, 0.56, 0.29), (0.30, 0.42, 0.20), (0.52, 0.42, 0.30)])
    # yan toprak: yatay katman bantları (3 ton) + çakıl noktaları
    yy = np.linspace(0, 1, n)[:, None] + (fbm(n, 21) - 0.5) * 0.12
    band = (np.floor(yy * 6) % 3)
    side = np.zeros((n, n, 3), np.float32)
    side[:] = (0.50, 0.38, 0.27)
    side[np.broadcast_to(band == 1, (n, n))] = (0.42, 0.31, 0.22)
    side[np.broadcast_to(band == 2, (n, n))] = (0.56, 0.44, 0.31)
    pebbles = noise2(n, 90, 8) > 0.8
    side[pebbles] = (0.33, 0.25, 0.19)
    # alt koyu toprak
    bot = tones([fbm(n, 31) > 0.55], [(0.24, 0.18, 0.14), (0.18, 0.13, 0.10)])
    # kaya: gri-kahve iki ton + ince koyu çatlak çizgisi
    rf = fbm(n, 41)
    crack = np.abs(noise2(n, 7, 9) - 0.5) < 0.012
    rock = tones([rf > 0.58, crack], [(0.52, 0.49, 0.45), (0.41, 0.38, 0.35), (0.22, 0.20, 0.19)])
    return {k: save_tex("gb_" + k, v) for k, v in (("grass", grass), ("earth", side), ("soil", bot), ("rock", rock))}


def mat_img(name, path):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["Specular IOR Level"].default_value = 0.1
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=True)
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    return m


# ------------------------------------------------------------------ parçalar
def crack_decal(name, seed, col, m_core, m_edge, R=9.0):
    """Yıldız çatlak: merkezden 6-9 ana kol, rastgele yürüyüş, incelen şerit + yan dallar. İki katman: açık kenar (alt), koyu çekirdek (üst)."""
    rnd = random.Random(seed)
    bm = bmesh.new()

    def ribbon(pts, w0, w1, z, mi, widen):
        L = []
        for i, p in enumerate(pts):
            t = i / (len(pts) - 1)
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            nrm = V(-d.y, d.x, 0)
            w = (w0 + (w1 - w0) * t) * widen * (0.8 + 0.4 * rnd.random())
            L.append((bm.verts.new(p + nrm * w + V(0, 0, z)), bm.verts.new(p - nrm * w + V(0, 0, z))))
        for i in range(len(L) - 1):
            f = bm.faces.new((L[i][0], L[i][1], L[i + 1][1], L[i + 1][0]))
            f.material_index = mi

    def walk(start, ang, length, steps):
        pts = [start]
        a = ang
        for i in range(steps):
            a += rnd.uniform(-0.45, 0.45)
            pts.append(pts[-1] + V(math.cos(a), math.sin(a), 0) * (length / steps))
        return pts
    arms = rnd.randint(6, 9)
    for k in range(arms):
        ang = 2 * math.pi * k / arms + rnd.uniform(-0.3, 0.3)
        ln = R * rnd.uniform(0.55, 1.0)
        pts = walk(V(0, 0, 0), ang, ln, 9)
        ribbon(pts, 0.55, 0.04, 0.010, 1, 1.9)   # kenar (açık, geniş, altta)
        ribbon(pts, 0.38, 0.02, 0.020, 0, 1.0)   # çekirdek (koyu)
        for b in range(rnd.randint(1, 3)):
            i0 = rnd.randint(2, 6)
            sub = walk(pts[i0], ang + rnd.choice((-1, 1)) * rnd.uniform(0.5, 1.1), ln * rnd.uniform(0.25, 0.45), 5)
            ribbon(sub, 0.2, 0.02, 0.012, 1, 1.8)
            ribbon(sub, 0.13, 0.01, 0.022, 0, 1.0)
    # merkez çöküntü
    ring = []
    for i in range(14):
        a = 2 * math.pi * i / 14
        r = rnd.uniform(0.9, 1.4)
        ring.append(bm.verts.new(V(math.cos(a) * r, math.sin(a) * r, 0.024)))
    f = bm.faces.new(ring); f.material_index = 0
    bm.normal_update()
    for f in bm.faces:
        if f.normal.z < 0:
            f.normal_flip()
    return G.obj_from_bm(name, bm, [m_core, m_edge], col)


def slab(name, seed, col, m_grass, m_earth, m_soil):
    rnd = random.Random(seed)
    nv = rnd.randint(6, 9)
    R = rnd.uniform(1.6, 3.5)
    th = rnd.uniform(0.7, 1.5)
    pts = []
    for i in range(nv):
        a = 2 * math.pi * i / nv + rnd.uniform(-0.25, 0.25)
        r = R * rnd.uniform(0.6, 1.1)
        pts.append(V(math.cos(a) * r * 1.2, math.sin(a) * r, 0))
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    top_c = bm.verts.new(V(0, 0, rnd.uniform(0.0, 0.15)))
    top = [bm.verts.new(p + V(0, 0, rnd.uniform(-0.12, 0.12))) for p in pts]
    # kırık yan: üst kenar ile alt kenar arasında bir ara halka (girintili, eğik)
    mid = [bm.verts.new(p * rnd.uniform(0.86, 1.04) + V(rnd.uniform(-.15, .15), rnd.uniform(-.15, .15), -th * rnd.uniform(0.4, 0.6))) for p in pts]
    bot = [bm.verts.new(p * rnd.uniform(0.55, 0.8) + V(0, 0, -th * rnd.uniform(0.9, 1.15))) for p in pts]
    bot_c = bm.verts.new(V(rnd.uniform(-.2, .2), rnd.uniform(-.2, .2), -th * 1.1))

    def uvset(f, fn):
        for lp in f.loops:
            lp[uvl].uv = fn(lp.vert.co)
    for i in range(nv):
        j = (i + 1) % nv
        f = bm.faces.new((top_c, top[i], top[j])); f.material_index = 0
        uvset(f, lambda c: (c.x / 4 + 0.5, c.y / 4 + 0.5))
        for ring_a, ring_b, mi in ((top, mid, 1), (mid, bot, 1)):
            f = bm.faces.new((ring_a[j], ring_a[i], ring_b[i], ring_b[j])); f.material_index = mi
            ang0 = i / nv
            uvset(f, lambda c, ang0=ang0: (math.atan2(c.y, c.x) / (2 * math.pi) * 3, c.z / 2.5))
        f = bm.faces.new((bot_c, bot[j], bot[i])); f.material_index = 2
        uvset(f, lambda c: (c.x / 4, c.y / 4))
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = G.obj_from_bm(name, bm, [m_grass, m_earth, m_soil], col)
    return o


def rubble(name, seed, col, m_rock, m_earth):
    rnd = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    s = rnd.uniform(0.3, 1.3)
    sx, sy, sz = rnd.uniform(0.7, 1.3), rnd.uniform(0.7, 1.2), rnd.uniform(0.45, 0.9)
    for v in bm.verts:
        v.co = V(v.co.x * sx, v.co.y * sy, v.co.z * sz) * s * rnd.uniform(0.88, 1.08)
    # bir iki düz kırık yüz (köşeli)
    for k in range(3):
        nrm = V(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)).normalized()
        cut = s * rnd.uniform(0.35, 0.6)
        for v in bm.verts:
            d = v.co.dot(nrm)
            if d > cut:
                v.co -= nrm * (d - cut)
    uvl = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for lp in f.loops:
            c = lp.vert.co
            lp[uvl].uv = (c.x / 2 + c.z / 3, c.y / 2 + c.z / 3)
    bm.normal_update()
    mat = m_rock if seed % 2 == 0 else m_earth
    return G.obj_from_bm(name, bm, [mat], col)


def crater_rim(name, col, m_grass, m_earth, m_soil, Rin=9.0, Rout=15.0, arcs=7, seed=5):
    """Kırık kenar halkası: iç duvar dik (toprak), dudak kırık ve dişli, dış eğim çimenle yere iner. 7 ayrı yay, aralarında yarık."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    # kesit: (r, z, malzeme) iç dipten dışa
    prof = [(Rin - 0.6, -1.4, 1), (Rin - 0.2, -0.3, 1), (Rin, 1.0, 1), (Rin + 0.4, 1.7, 0), (Rin + 2.2, 1.3, 0), (Rin + 4.0, 0.6, 0), (Rout, 0.0, 0)]
    gap = 0.07
    for k in range(arcs):
        a0 = 2 * math.pi * k / arcs + gap / 2
        a1 = 2 * math.pi * (k + 1) / arcs - gap / 2
        tilt = rnd.uniform(-0.25, 0.25)
        lift = rnd.uniform(-0.3, 0.6)
        seg = 10
        grid = []
        for i in range(seg + 1):
            a = a0 + (a1 - a0) * i / seg
            t = i / seg
            jag = rnd.uniform(-0.35, 0.35)
            row = []
            for j, (r, z, mi) in enumerate(prof):
                rr = r + (jag * 0.6 if j in (2, 3) else 0) + rnd.uniform(-0.08, 0.08)
                zz = z + (lift + tilt * (t - 0.5) * 2 + jag) * (1.0 if 1 <= j <= 4 else 0.3 if j == 5 else 0)
                row.append(bm.verts.new(V(math.cos(a) * rr, math.sin(a) * rr, zz)))
            grid.append(row)
        for i in range(seg):
            for j in range(len(prof) - 1):
                f = bm.faces.new((grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]))
                f.material_index = prof[j][2] if j < 3 else 0
                for lp in f.loops:
                    c = lp.vert.co
                    lp[uvl].uv = (math.atan2(c.y, c.x) * Rin / 4, (c.length - Rin) / 4 + c.z / 3)
        # yay uçları: kırık yüz (toprak)
        for end in (0, seg):
            vs = grid[end]
            base = [bm.verts.new(V(v.co.x, v.co.y, -1.4)) for v in vs]
            for j in range(len(prof) - 1):
                f = bm.faces.new((vs[j], base[j], base[j + 1], vs[j + 1]) if end == 0 else (vs[j + 1], base[j + 1], base[j], vs[j]))
                f.material_index = 1
                for lp in f.loops:
                    c = lp.vert.co
                    lp[uvl].uv = (c.length / 4, c.z / 2.5)
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return G.obj_from_bm(name, bm, [m_grass, m_earth, m_soil], col)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    col = bpy.data.collections.new("gedo_ground_break"); bpy.context.scene.collection.children.link(col)
    tx = make_textures()
    m_grass = mat_img("M_gb_grass", tx["grass"]); m_earth = mat_img("M_gb_earth", tx["earth"])
    m_soil = mat_img("M_gb_soil", tx["soil"]); m_rock = mat_img("M_gb_rock", tx["rock"])
    m_core = G.mat_flat("M_gb_crack", (0.09, 0.07, 0.06)); m_edge = G.mat_flat("M_gb_crack_edge", (0.36, 0.29, 0.22))
    objs = []
    for i in range(4):
        objs.append(crack_decal("GB_crack_%d" % i, 100 + i, col, m_core, m_edge))
    for i in range(7):
        objs.append(slab("GB_slab_%d" % i, 200 + i, col, m_grass, m_earth, m_soil))
    for i in range(10):
        objs.append(rubble("GB_rubble_%d" % i, 300 + i, col, m_rock, m_earth))
    objs.append(crater_rim("GB_crater_rim", col, m_grass, m_earth, m_soil))
    for o in objs:
        for p in o.data.polygons:
            p.use_smooth = o.name.startswith("GB_slab") and False
    lc = bpy.context.view_layer.layer_collection.children[col.name]
    bpy.context.view_layer.active_layer_collection = lc
    bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_active_collection=True, export_yup=True)
    tris = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs}
    print("GB_OK", OUT, "total tris", sum(tris.values()), tris)
    return objs


def render(objs):
    # yerleşim: dekallar üst sıra, levhalar orta, moloz alt, krater ayrı görüntü
    for i, o in enumerate(o for o in objs if o.name.startswith("GB_crack")):
        o.location = V(-30 + i * 20, 30, 0)
    for i, o in enumerate(o for o in objs if o.name.startswith("GB_slab")):
        o.location = V(-30 + i * 9, 6, 1.2)
        o.rotation_euler = (random.Random(i).uniform(-0.5, 0.5), random.Random(i + 9).uniform(-0.5, 0.5), i)
    for i, o in enumerate(o for o in objs if o.name.startswith("GB_rubble")):
        o.location = V(-30 + i * 6.5, -8, 0.6)
    rim = bpy.data.objects["GB_crater_rim"]
    rim.location = V(0, -45, 0)
    G.toonify()
    sc, co = G.render_setup()
    gm = bpy.data.objects["_ground"].data.materials[0]
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.32, 0.42, 0.22, 1)
    shots = []
    for nm, loc, tgt in (("gb_cracks", (0, 30.1, 70), (0, 30, 0)), ("gb_slabs", (-3, -20, 22), (-3, 6, 0)),
                         ("gb_rubble", (0, -22, 7), (0, -8, 0)), ("gb_rim", (0, -82, 30), (0, -45, 0))):
        p = os.path.join(G.REN, nm + ".png")
        G.shoot(sc, co, p, loc, tgt, 35)
        shots.append(p)
    import numpy as np_
    imgs = [bpy.data.images.load(p) for p in shots]
    w, h = imgs[0].size
    big = np_.zeros((h * 2, w * 2, 4), np_.float32)
    for i, im in enumerate(imgs):
        a = np_.array(im.pixels[:], np_.float32).reshape(h, w, 4)
        r, c = 1 - i // 2, i % 2
        big[r * h:(r + 1) * h, c * w:(c + 1) * w] = a
    sh = bpy.data.images.new("gbsheet", w * 2, h * 2)
    sh.pixels = big.ravel()
    sh.filepath_raw = SHOT; sh.file_format = 'PNG'; sh.save()
    print("GB_SHEET", SHOT)


if __name__ == "__main__":
    for d in (G.TMP, G.OUT_GLB, G.REN, TEX, G.SHOTS):
        os.makedirs(d, exist_ok=True)
    objs = build()
    render(objs)
