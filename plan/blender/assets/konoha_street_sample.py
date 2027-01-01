"""Konoha sokak zemini örneği (referans: refs/konoha_stil/kullanici_ref_1.jpg).
Referanstan okunan tasarım:
  - yol: açık bej sıkışmış toprak, boyalı geniş yumuşak ton lekeleri (ince gürültü / benek yok), ortası hafif kabarık,
    yürüme / araba izi hafif koyu uzun izler, yer yer sığ çukurda gökyüzünü yansıtan su birikintisi
  - bordür: düzensiz boylu, köşesi yuvarlak gri taş bloklar, yarı gömülü, aralarında ot; ot bordürün üstüne taşar
  - çimen şeridi: güneşte sarı-yeşil, gölgede koyu yeşil boyalı öbekler; bordür dibinde uzun ot tutamı, çiçek
  - ışık: alçak altın güneş, uzun yumuşak gölge, ağaç gölgesi lekesi, sıcak pus
Kullanım: blender -b --python konoha_street_sample.py
Çıktı: Ekran görüntüleri/<tarih>/assets/konoha_street_sample_*.png + _tmp/street_sample/*.png dokular
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
import bpy
import bmesh
from mathutils import Vector, noise as MN
import asset_kit as K

ROOT = K.ROOT_DIR
TEXO = os.path.join(ROOT, "_tmp", "street_sample")
os.makedirs(TEXO, exist_ok=True)
rnd = random.Random(7)
RW = 3.0          # yol yarı eni (m)
LEN = 76.0        # örnek boyu
GW = 3.2          # çimen şeridi eni


# ------------------------------------------------------------------ boyalı dokular (numpy, döşenebilir)
def _fbm(n, oct, seed, base=4):
    rs = np.random.RandomState(seed)
    out = np.zeros((n, n))
    amp = 1.0; tot = 0
    for o in range(oct):
        f = base * 2 ** o
        g = rs.rand(f, f)
        # periyodik çift doğrusal büyütme + yumuşatma
        x = np.linspace(0, f, n, endpoint=False)
        i0 = np.floor(x).astype(int); t = x - i0; t = t * t * (3 - 2 * t)
        i1 = (i0 + 1) % f
        a = g[i0][:, i0] * (1 - t)[None, :] + g[i0][:, i1] * t[None, :]
        b = g[i1][:, i0] * (1 - t)[None, :] + g[i1][:, i1] * t[None, :]
        out += amp * (a * (1 - t)[:, None] + b * t[:, None]); tot += amp; amp *= 0.5
    return out / tot


def _ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def _save(name, arr):
    arr = np.clip(arr, 0, 1)
    h, w = arr.shape[:2]
    img = bpy.data.images.new(name, w, h, alpha=False)
    rgba = np.ones((h, w, 4)); rgba[..., :3] = arr
    img.pixels.foreach_set(rgba[::-1].astype(np.float32).ravel())
    p = os.path.join(TEXO, name + ".png"); img.filepath_raw = p; img.file_format = "PNG"; img.save()
    return p


def _poster(x, steps, soft):
    """Boyalı görünüm: tonu birkaç kademeye topla, kenarı yumuşak (anime arka plan fırça lekesi)."""
    q = np.floor(x * steps) / steps
    return q * (1 - soft) + x * soft


def road_tex(n=1024):
    big = _fbm(n, 3, 11, 2); mid = _fbm(n, 3, 12, 6); fine = _fbm(n, 2, 13, 40)
    tone = _poster(0.6 * big + 0.4 * mid, 6, 0.8)
    lite = np.array([0.88, 0.72, 0.48]); base = np.array([0.78, 0.62, 0.40]); dark = np.array([0.66, 0.51, 0.33])
    t = tone[..., None]
    col = np.where(t > 0.5, base + (lite - base) * _ss(0.5, 0.75, t) , dark + (base - dark) * _ss(0.25, 0.5, t))
    col = col * (0.96 + 0.06 * fine[..., None])
    # boyuna hafif izler (v yönü = yol boyu): uzun ince koyu çizgiler
    rs = np.random.RandomState(5)
    u = np.arange(n)
    streak = np.zeros(n)
    for _ in range(14):
        c = rs.randint(n); w = rs.uniform(3, 10); s = rs.uniform(0.02, 0.06)
        d = np.minimum(np.abs(u - c), n - np.abs(u - c))
        streak += s * np.exp(-(d / w) ** 2)
    wav = _fbm(n, 2, 21, 3)
    col = col * (1 - (streak[None, :] * (0.5 + wav))[..., None])
    # seyrek çakıl: açık üst, koyu alt gölge (çok az)
    for _ in range(140):
        x, y = rs.randint(n), rs.randint(n); r = rs.uniform(1.5, 3.5)
        yy, xx = np.ogrid[-6:7, -6:7]
        m = np.exp(-((xx ** 2 + yy ** 2) / (r * r)) ** 2)
        ys = (y + yy) % n; xs = (x + xx) % n
        sh = np.exp(-(((xx - 1.5) ** 2 + (yy + 1.5) ** 2) / (r * r)) ** 2)
        col[ys, xs] = col[ys, xs] * (1 - 0.25 * sh[..., None])
        col[ys, xs] = col[ys, xs] * (1 - m[..., None]) + np.array([0.80, 0.76, 0.70]) * m[..., None]
    return col


def grass_tex(n=1024):
    big = _fbm(n, 3, 31, 2); mid = _fbm(n, 3, 32, 5); fine = _fbm(n, 2, 33, 64)
    t = _poster(0.55 * big + 0.45 * mid, 5, 0.4)[..., None]
    dark = np.array([0.16, 0.32, 0.10]); base = np.array([0.30, 0.50, 0.16]); lite = np.array([0.56, 0.68, 0.26])
    col = np.where(t > 0.5, base + (lite - base) * _ss(0.5, 0.78, t), dark + (base - dark) * _ss(0.22, 0.5, t))
    # fırça vuruşu: kısa dik çizgiler (ot) - ince ton titreşimi
    rs = np.random.RandomState(9)
    strokes = np.zeros((n, n))
    for _ in range(9000):
        x, y = rs.randint(n), rs.randint(n); L = rs.randint(4, 11)
        ys = (y - np.arange(L)) % n
        strokes[ys, x] += rs.uniform(-1, 1)
    from_k = strokes
    col = col * (1 + 0.07 * np.clip(from_k, -1, 1)[..., None]) * (0.95 + 0.08 * fine[..., None])
    return col


def stone_tex(n=512):
    a = _fbm(n, 4, 41, 4); b = _fbm(n, 2, 42, 24)
    t = _poster(a, 3, 0.25)[..., None]
    col = np.array([0.60, 0.59, 0.56]) + (t - 0.5) * 0.18 + (b[..., None] - 0.5) * 0.02
    moss = _ss(0.62, 0.75, _fbm(n, 3, 43, 3))[..., None]
    return col * (1 - moss * 0.35) + np.array([0.36, 0.44, 0.20]) * moss * 0.35


def img_mat(name, path, rough=0.9, scale=1.0, spec=0.2):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(path)
    nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Specular IOR Level"].default_value = spec
    return m


def edge_dark(m, rw):
    """Yol kenarına doğru (bordür dibi) koyulaşma + ayak izi tozu: nesne uzayı |x|."""
    nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    tx = [n for n in nt.nodes if n.type == "TEX_IMAGE"][0]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = rw - 1.1; mr.inputs["From Max"].default_value = rw
    mr.inputs["To Min"].default_value = 1.0; mr.inputs["To Max"].default_value = 0.74
    mx = nt.nodes.new("ShaderNodeMixRGB"); mx.blend_type = "MULTIPLY"; mx.inputs["Fac"].default_value = 1.0
    nt.links.new(tc.outputs["Object"], sp.inputs[0]); nt.links.new(sp.outputs["X"], ab.inputs[0])
    nt.links.new(ab.outputs[0], mr.inputs["Value"])
    nt.links.new(tx.outputs["Color"], mx.inputs[1]); nt.links.new(mr.outputs["Result"], mx.inputs[2])
    nt.links.new(mx.outputs[0], bs.inputs["Base Color"])


# ------------------------------------------------------------------ sahne
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def height(x, y):
    """x: yola dik (0 = orta), y: yol boyu."""
    ax = abs(x)
    h = 0.05 * MN.noise(Vector((x * 0.08, y * 0.08, 0.3))) + 0.015 * MN.noise(Vector((x * 0.6, y * 0.6, 1.1)))
    if ax < RW:
        h += 0.04 * (1 - (ax / RW) ** 2)                                  # orta kabarık
        for rx in (-1.0, 1.0):                                            # araba / ayak izi çukuru
            h -= 0.025 * math.exp(-((x - rx) / 0.35) ** 2)
        h -= 0.07 * puddle(x, y)
    else:
        h += 0.06 + 0.03 * min(1.0, (ax - RW) / 1.2)                      # çimen bordürden biraz yüksek
    return h


def puddle(x, y):
    if abs(x) > RW - 0.6:
        return 0.0
    best = 0.0
    for (cx, cy, rx, ry) in ((0.9, -4.0, 1.3, 2.2), (-1.1, 14.0, 0.9, 1.6), (0.6, 30.0, 1.1, 1.8)):   # elips + gürültülü kenar
        d = math.hypot((x - cx) / rx, (y - cy) / ry) + 0.35 * MN.noise(Vector((x * 1.1, y * 1.1, cy)))
        best = max(best, max(0.0, min(1.0, (1.0 - d) / 0.35)))
    return best


def grid_mesh(name, x0, x1, y0, y1, step, mat, uvs=4.0, fz=None):
    nx = int(round((x1 - x0) / step)) + 1; ny = int(round((y1 - y0) / step)) + 1
    verts = []; faces = []
    for j in range(ny):
        for i in range(nx):
            x = x0 + (x1 - x0) * i / (nx - 1); y = y0 + (y1 - y0) * j / (ny - 1)
            verts.append((x, y, (fz or height)(x, y)))
    for j in range(ny - 1):
        for i in range(nx - 1):
            a = j * nx + i; faces.append((a, a + 1, a + nx + 1, a + nx))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    uv = me.uv_layers.new()
    for lp in me.loops:
        v = verts[lp.vertex_index]; uv.data[lp.index].uv = (v[0] / uvs, v[1] / uvs)
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    return o


def kerb(side, mat):
    y = -LEN / 2 + 0.2
    n = 0
    while y < LEN / 2:
        L = rnd.uniform(0.38, 0.85)
        if rnd.random() < 0.06:                     # eksik taş: ot dolmuş boşluk
            y += L + 0.05; continue
        W = rnd.uniform(0.28, 0.40); Hh = rnd.uniform(0.26, 0.34)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co.x *= W; v.co.y *= L; v.co.z *= Hh
            if v.co.z > 0:
                v.co.z += rnd.uniform(-0.025, 0.025); v.co.x *= rnd.uniform(0.85, 1.0)
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.045, segments=3, profile=0.6, affect="EDGES")
        me = bpy.data.meshes.new("kerb"); bm.to_mesh(me); bm.free()
        for p in me.polygons:
            p.use_smooth = True
        me.materials.append(mat)
        o = bpy.data.objects.new("kerb", me); bpy.context.scene.collection.objects.link(o)
        cx = side * (RW + W / 2)
        o.location = (cx, y + L / 2, height(side * (RW - 0.1), y) + Hh * 0.18)
        o.rotation_euler = (rnd.uniform(-0.04, 0.04), rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05))
        # bevel'li kutuya dünya UV (taş dokusu)
        uv = me.uv_layers.new()
        for lp in me.loops:
            v = me.vertices[lp.vertex_index].co; uv.data[lp.index].uv = (v.y * 0.8 + v.x * 0.6 + rnd.random() * 0.0, v.z * 0.8 + v.x)
        y += L + rnd.uniform(0.02, 0.07); n += 1
    return n


def water(mat):
    verts = []; faces = []; step = 0.12
    idx = {}
    for j in range(int(LEN / step)):
        for i in range(int(2 * RW / step)):
            x = -RW + i * step; y = -LEN / 2 + j * step
            if puddle(x + step / 2, y + step / 2) > 0.25:
                q = []
                for (dx, dy) in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    k = (i + dx, j + dy)
                    if k not in idx:
                        idx[k] = len(verts); verts.append((-RW + k[0] * step, -LEN / 2 + k[1] * step, 0.0))
                    q.append(idx[k])
                faces.append(q)
    if not faces:
        return
    zs = sorted(height(v[0], v[1]) for v in verts)
    lvl = zs[int(len(zs) * 0.55)]
    verts = [(v[0], v[1], lvl) for v in verts]
    me = bpy.data.meshes.new("puddle"); me.from_pydata(verts, [], faces); me.materials.append(mat)
    o = bpy.data.objects.new("puddle", me); bpy.context.scene.collection.objects.link(o)


def import_glb(path, loc, rotz=0.0, scale=1.0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if "-colonly" in o.name or "_col" in o.name.lower() and o.type == "MESH" and not o.data.materials:
            o.hide_render = True
    roots = [o for o in new if o.parent is None]
    for r in roots:
        r.location = Vector(loc); r.rotation_euler.z += rotz; r.scale = (scale,) * 3
    return new


def scatter_tufts():
    import gc_scatter as GS
    kinds = {}
    for nm in ("gc_grass_short_a", "gc_grass_short_b", "gc_grass_short_c", "gc_grass_tall_a", "gc_grass_tall_b",
               "gc_flowers_wild_a", "gc_flowers_wild_b", "gc_clover_patch", "gc_grass_dry_a"):
        try:
            kinds[nm] = GS.baked_mesh(nm)
        except Exception as e:
            print("MISS", nm, e)
    # içe alma artığı nesneleri gizle (baked_mesh mesh'i döndürür, kaynak nesneler sahnede kalabilir)
    for o in list(bpy.data.objects):
        if o.name.startswith("gc_") or o.type == "ARMATURE":
            o.hide_render = True; o.hide_viewport = True
    def put(nm, x, y, sc):
        if nm not in kinds:
            return
        o = bpy.data.objects.new("t_" + nm, kinds[nm]); bpy.context.scene.collection.objects.link(o)
        o.location = (x, y, height(x, y) - 0.02); o.rotation_euler.z = rnd.uniform(0, 6.28); o.scale = (sc,) * 3
    n = 0
    for _ in range(8000):
        side = rnd.choice((-1, 1))
        d = rnd.uniform(0.0, GW + 0.2)                       # bordürden uzaklık
        x = side * (RW + 0.25 + d); y = rnd.uniform(-LEN / 2, LEN / 2)
        clump = MN.noise(Vector((x * 0.4, y * 0.4, 4.0)))
        edge = math.exp(-d / 0.5)                             # bordür dibi sık + uzun
        if rnd.random() > 0.22 + 0.30 * edge + 0.3 * clump:
            continue
        r = rnd.random()
        if edge > 0.5 and r < 0.10:
            nm = rnd.choice(("gc_grass_tall_a", "gc_grass_tall_b"))
        elif r < 0.05:
            nm = rnd.choice(("gc_flowers_wild_a", "gc_flowers_wild_b"))
        elif r < 0.10:
            nm = "gc_clover_patch"
        else:
            nm = rnd.choice(("gc_grass_short_a", "gc_grass_short_b", "gc_grass_short_c"))
        put(nm, x, y, rnd.uniform(0.85, 1.35)); n += 1
    # bordür taşı aralarından ve yola taşan tek tük ot
    for _ in range(260):
        side = rnd.choice((-1, 1)); x = side * rnd.uniform(RW - 0.25, RW + 0.3); y = rnd.uniform(-LEN / 2, LEN / 2)
        put(rnd.choice(("gc_grass_short_a", "gc_grass_short_c", "gc_grass_dry_a")), x, y, rnd.uniform(0.6, 1.0)); n += 1
    print("TUFTS", n)


def lights_cam():
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.render.resolution_x = 1920; sc.render.resolution_y = 1080
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = -0.1
    try:
        sc.eevee.use_shadows = True; sc.eevee.shadow_ray_count = 2; sc.eevee.use_raytracing = True
    except Exception:
        pass
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes["Background"]
    # anime gök: tepede doygun mavi, ufukta sıcak açık mavi (referans)
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.78, 0.82, 0.80, 1)
    ramp.color_ramp.elements[1].position = 0.45; ramp.color_ramp.elements[1].color = (0.18, 0.42, 0.85, 1)
    nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.9
    sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 4.2; sun.color = (1.0, 0.86, 0.66); sun.angle = math.radians(1.5)
    so = bpy.data.objects.new("sun", sun); sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(56), 0, math.radians(210))
    cam = bpy.data.cameras.new("cam"); cam.lens = 26
    co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co
    return co


def look(co, pos, tgt):
    co.location = Vector(pos)
    d = Vector(tgt) - Vector(pos)
    co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def main():
    clear()
    road_m = img_mat("road", _save("ss_road", road_tex()), rough=0.92, spec=0.15)
    edge_dark(road_m, RW)
    grass_m = img_mat("grass", _save("ss_grass", grass_tex()), rough=0.95, spec=0.1)
    stone_m = img_mat("stone", _save("ss_stone", stone_tex()), rough=0.8, spec=0.25)
    wat = bpy.data.materials.new("water"); wat.use_nodes = True
    b = wat.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.10, 0.11, 0.10, 1)
    b.inputs["Roughness"].default_value = 0.02; b.inputs["Specular IOR Level"].default_value = 0.8
    grid_mesh("road", -RW - 0.3, RW + 0.3, -LEN / 2, LEN / 2, 0.12, road_m, uvs=4.0)
    for s in (-1, 1):
        x0, x1 = sorted((s * (RW + 0.15), s * (RW + GW + 9)))
        grid_mesh("grass%d" % s, x0, x1, -LEN / 2, LEN / 2, 0.25, grass_m, uvs=3.0)
    nk = kerb(-1, stone_m) + kerb(1, stone_m)
    water(wat)
    scatter_tufts()
    KON = os.path.join(ROOT, "godot", "assets", "world_bl", "konoha")
    # binalar (oyundaki gerçek Konoha evleri) iki yanda, ön yüzleri yola
    import_glb(os.path.join(KON, "konoha_home_a.glb"), (RW + GW + 5.5, 4.0, 0), rotz=math.pi / 2)
    import_glb(os.path.join(KON, "konoha_ramen.glb"), (-(RW + GW + 5.0), 6.0, 0), rotz=-math.pi / 2)
    import_glb(os.path.join(KON, "konoha_home_b.glb"), (RW + GW + 5.5, 18.0, 0), rotz=math.pi / 2)
    import_glb(os.path.join(KON, "konoha_home_c.glb"), (-(RW + GW + 5.5), 20.0, 0), rotz=-math.pi / 2)
    for i, nm in enumerate(("konoha_dango_shop", "konoha_home_a", "konoha_bookshop", "konoha_home_b")):
        sd = 1 if i % 2 == 0 else -1
        import_glb(os.path.join(KON, nm + ".glb"), (sd * (RW + GW + 5.5), 32.0 + 7 * i, 0), rotz=sd * math.pi / 2)
    GL = K.OUT_GLB
    for (x, y, nm) in ((-(RW + 2.2), -1.5, "flora_maple_a"), ((RW + 2.4), 11.0, "flora_maple_b")):
        p = os.path.join(GL, nm + ".glb")
        if os.path.exists(p):
            import_glb(p, (x, y, 0.05), rotz=rnd.uniform(0, 6.28))
    co = lights_cam()
    out = os.path.join(K.OUT_SHOT)
    os.makedirs(out, exist_ok=True)
    shots = {"goz": ((0.3, -14.0, 1.65), (0.0, 12.0, 1.0)),
             "yakin": ((1.4, -3.5, 1.2), (2.2, 6.0, 0.0)),
             "ustten": ((-6.0, -12.0, 7.0), (1.0, 6.0, 0.0))}
    for k, (p, t) in shots.items():
        look(co, p, t)
        bpy.context.scene.render.filepath = os.path.join(out, "konoha_street_sample_%s.png" % k)
        bpy.ops.render.render(write_still=True)
    print("SAMPLE_OK kerb", nk)


if __name__ == "__main__":
    main()
