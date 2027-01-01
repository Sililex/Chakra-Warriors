"""Gökyüzü + bulutlar (YENİ DÜNYA 1a). Hepsi Blender'da üretilir.
  blender -b --python plan/blender/sky/sky_clouds.py -- [clouds] [grads] [stars]
Çıktı: _tmp/sky/
  cloud_<tür>_<n>.glb  : metaball yığınından yumuşak bulut gövdesi; köşe rengi R = pişmiş ortam kapatması (iç gölge),
                         G = gövde içi derinlik (merkeze yakın 1), B = alt yüz (taban düzlüğü 1). Oyunda bulut gölgelendiricisi
                         güneşe göre 3 tonlu anime gölge + kenar parlaması yapar; bu renkler boyanmış iç hacmi verir.
  sky_<an>.png         : 256 (güneşten açı 0..180°) x 512 (yükseklik -12..90°) boyanmış gök geçişi, 6 an.
  stars.png            : 2048x1024 eşdikdörtgen yıldız alanı.
"""
import bpy, bmesh, sys, os, math, random
import numpy as np
from mathutils import Vector, noise

OUT = r"D:\Naruto 3D Game\_tmp\sky"
os.makedirs(OUT, exist_ok=True)
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
DO = set(args) or {"clouds", "grads", "stars"}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


# ------------------------------------------------------------------ bulut gövdesi
def blob_cloud(name, puffs, res=None, flat_z=0.0, tris=3500, seed=1):
    """puffs: [(x,y,z,r)] metre. Metaball -> mesh -> voksel düzgünleştirme -> taban düzleştir -> seyrelt -> köşe rengi pişir."""
    if os.path.exists(os.path.join(OUT, name + ".glb")) and os.environ.get("FORCE") != "1":
        print("CLOUD_SKIP", name); return
    reset()
    mb = bpy.data.metaballs.new(name)
    span0 = max(max(abs(p[0]) + p[3], abs(p[1]) + p[3]) for p in puffs) * 2
    res = res or max(2.0, span0 / 90.0)   # boyuta göre: büyük bulutta küçük adım milyonlarca üçgen yapıyordu
    mb.resolution = res
    mb.render_resolution = res
    mb.threshold = 0.6
    ob = bpy.data.objects.new(name, mb)
    bpy.context.scene.collection.objects.link(ob)
    for (x, y, z, r) in puffs:
        e = mb.elements.new()
        e.co = (x, y, z)
        e.radius = r
        e.stiffness = 2.0
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.convert(target='MESH')
    me_ob = bpy.context.object
    # taban: anime kümülüsü düz tabanlı
    me = me_ob.data
    zs = [v.co.z for v in me.vertices]
    zmin = min(zs)
    for v in me.vertices:
        if v.co.z < flat_z:
            v.co.z = flat_z + (v.co.z - flat_z) * 0.12
    # yüzey dalgası (küçük kabarcıklar): gürültüyle dışa it
    rnd = random.Random(seed)
    off = Vector((rnd.random() * 50, rnd.random() * 50, rnd.random() * 50))
    me.calc_normals_split() if hasattr(me, "calc_normals_split") else None
    for v in me.vertices:
        n = noise.noise(v.co * 0.06 + off) * 0.5 + noise.noise(v.co * 0.15 + off) * 0.25
        if v.co.z > flat_z + 1.0:
            v.co += v.normal * n * 6.0
    mod = me_ob.modifiers.new("rm", 'REMESH')
    mod.mode = 'VOXEL'
    span = max(me_ob.dimensions)
    mod.voxel_size = max(0.6, span / 60.0)
    print('VERTS', name, len(me_ob.data.vertices), flush=True)
    bpy.ops.object.modifier_apply(modifier="rm")
    sm = me_ob.modifiers.new("sm", 'SMOOTH')
    sm.iterations = 6
    sm.factor = 0.6
    bpy.ops.object.modifier_apply(modifier="sm")
    dec = me_ob.modifiers.new("dc", 'DECIMATE')
    dec.ratio = min(1.0, tris / max(1, len(me_ob.data.polygons) * 2))
    bpy.ops.object.modifier_apply(modifier="dc")
    bpy.ops.object.shade_smooth()
    me = me_ob.data
    # taban yeniden düz (seyreltme bozmasın)
    for v in me.vertices:
        if v.co.z < flat_z + 0.4:
            v.co.z = flat_z
    # köşe rengi: R ortam kapatması (Cycles pişirme), G derinlik, B alt yüz
    ca = me.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 12
    w = bpy.data.worlds.new("w"); sc.world = w
    mat = bpy.data.materials.new("cl"); mat.use_nodes = True
    me.materials.append(mat)
    me.color_attributes.active_color = ca
    bpy.ops.object.select_all(action='DESELECT'); me_ob.select_set(True); bpy.context.view_layer.objects.active = me_ob
    sc.render.bake.target = 'VERTEX_COLORS'
    sc.world.light_settings.distance = span * 0.35
    bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
    ao = np.empty(len(me.vertices) * 4, np.float32)
    ca.data.foreach_get("color", ao)
    ao = ao.reshape(-1, 4)[:, 0].copy()
    co = np.array([v.co[:] for v in me.vertices])
    ctr = co.mean(0); ctr[2] = flat_z + (co[:, 2].max() - flat_z) * 0.4
    d = np.linalg.norm((co - ctr) / (np.abs(co - ctr).max(0) + 1e-6), axis=1)
    depth = np.clip(1.0 - d, 0, 1)
    nz = np.array([v.normal.z for v in me.vertices])
    bottom = np.clip(-nz, 0, 1) * (co[:, 2] < flat_z + (co[:, 2].max() - flat_z) * 0.3)
    col = np.stack([ao, depth, bottom, np.ones_like(ao)], 1).astype(np.float32)
    ca.data.foreach_set("color", col.ravel())
    me.materials.clear()
    p = os.path.join(OUT, name + ".glb")
    bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', use_selection=True, export_yup=True,
                              export_vertex_color='ACTIVE' if bpy.app.version >= (4, 2, 0) else True)
    print("CLOUD_OK", name, len(me.polygons), "tris dims %.0fx%.0fx%.0f" % tuple(me_ob.dimensions))


def cumulus(w, h, seed, n=None):
    """anime kümülüsü (yayvan): geniş düz taban, birkaç alçak tepeli düzensiz lob; yükseklik genişliğin ~1/3'ü.
    Tek merkezli 'kalıp' tepe yok: 2-4 ayrı tepe merkezi rastgele yerlerde, lobların arası boğumlu."""
    r = random.Random(seed)
    n = n or int(18 + w / 10)
    tops = [(r.uniform(-w * 0.38, w * 0.38), r.uniform(-w * 0.18, w * 0.18), r.uniform(0.55, 1.0)) for _ in range(r.randint(2, 4))]
    P = []
    for i in range(n):
        x = r.uniform(-w * 0.5, w * 0.5)
        y = r.uniform(-w * 0.26, w * 0.26) * (1 - abs(x) / (w * 0.6))
        # en yakın tepeye göre yükseklik
        k = max(t[2] * max(0.0, 1 - math.hypot(x - t[0], y - t[1]) / (w * 0.32)) for t in tops)
        rad = w * (0.07 + 0.09 * k) * r.uniform(0.75, 1.25)
        z = rad * 0.3 + k * h * r.uniform(0.3, 0.6)
        P.append((x, y, z, rad))
    for t in tops:
        P.append((t[0], t[1], h * 0.55 * t[2], w * r.uniform(0.09, 0.13)))
    # dolgu: tabanda delik / kurt gibi kollar kalmasın diye tepeler arası gövde
    for a in range(len(tops)):
        for b in range(a + 1, len(tops)):
            for q in range(5):
                f = (q + 0.5) / 5
                x = tops[a][0] * (1 - f) + tops[b][0] * f
                y = tops[a][1] * (1 - f) + tops[b][1] * f
                P.append((x, y, h * 0.18, w * r.uniform(0.11, 0.14)))
    for q in range(6):
        ang = q / 6 * math.tau
        P.append((math.cos(ang) * w * 0.12, math.sin(ang) * w * 0.06, h * 0.15, w * 0.13))
    return P


def cumulonimbus(seed):
    r = random.Random(seed)
    P = cumulus(500, 300, seed)
    for i in range(18):   # kule
        t = i / 17
        P.append((r.uniform(-60, 60) * (1 - t), r.uniform(-40, 40), 250 + t * 650, 130 - t * 30))
    for i in range(16):   # örs başı
        a = i / 16 * math.tau
        P.append((math.cos(a) * r.uniform(120, 330) + 80, math.sin(a) * r.uniform(60, 160), 880 + r.uniform(-30, 30), r.uniform(70, 110)))
    return P


def stratocumulus(seed, length=900):
    r = random.Random(seed)
    P = []
    x = -length / 2
    while x < length / 2:
        rad = r.uniform(30, 60)
        P.append((x, r.uniform(-60, 60), rad * 0.5 + r.uniform(0, 18), rad))
        x += rad * r.uniform(0.7, 1.1)
    return P


def cloud_sea(seed, size=600):
    r = random.Random(seed)
    P = []
    for i in range(110):
        P.append((r.uniform(-size / 2, size / 2), r.uniform(-size / 2, size / 2), r.uniform(0, 14), r.uniform(35, 70)))
    return P


def wisp(name, seed, length=1200):
    """sirrüs: ince, kıvrılan, yassı 3B şerit demeti (kart değil; kalınlığı var)."""
    reset()
    r = random.Random(seed)
    bm = bmesh.new()
    for s in range(7):
        y0 = r.uniform(-90, 90); z0 = r.uniform(-15, 15)
        segs = 40
        prev = None
        w0 = r.uniform(10, 26)
        for i in range(segs + 1):
            t = i / segs
            x = (t - 0.5) * length * r.uniform(0.8, 1.0)
            y = y0 + math.sin(t * 3.0 + s) * 60 + t * t * 120
            z = z0 + math.sin(t * 5 + s * 2) * 8
            wd = w0 * math.sin(math.pi * t) ** 0.6 + 0.5
            th = wd * 0.12
            ring = [bm.verts.new((x, y - wd, z)), bm.verts.new((x, y, z + th)), bm.verts.new((x, y + wd, z)), bm.verts.new((x, y, z - th))]
            if prev:
                for k in range(4):
                    bm.faces.new((prev[k], prev[(k + 1) % 4], ring[(k + 1) % 4], ring[k]))
            prev = ring
    me = bpy.data.meshes.new(name); bm.to_mesh(me)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    ca = me.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
    col = np.tile(np.array([1.0, 0.0, 0.0, 1.0], np.float32), len(me.vertices))
    ca.data.foreach_set("color", col)
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.shade_smooth()
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + ".glb"), export_format='GLB', use_selection=True, export_yup=True)
    print("CLOUD_OK", name, len(me.polygons))


# ------------------------------------------------------------------ gök geçişleri (boyanmış)
SKY = {
    # (yükseklik durakları: derece, güneş yanı renk, karşı yan renk)
    "day":    [(-12, (0.62, 0.74, 0.80), (0.60, 0.72, 0.80)), (0, (0.80, 0.91, 0.98), (0.74, 0.86, 0.96)), (8, (0.62, 0.81, 0.98), (0.56, 0.76, 0.96)),
               (30, (0.36, 0.62, 0.95), (0.33, 0.58, 0.93)), (90, (0.17, 0.40, 0.84), (0.17, 0.40, 0.84))],
    "dawn":   [(-12, (0.55, 0.45, 0.50), (0.35, 0.38, 0.52)), (0, (1.00, 0.78, 0.55), (0.66, 0.62, 0.76)), (6, (0.98, 0.70, 0.60), (0.55, 0.58, 0.78)),
               (25, (0.55, 0.62, 0.86), (0.42, 0.50, 0.80)), (90, (0.25, 0.36, 0.70), (0.25, 0.36, 0.70))],
    "golden": [(-12, (0.70, 0.62, 0.50), (0.58, 0.66, 0.75)), (0, (1.00, 0.86, 0.60), (0.78, 0.86, 0.94)), (8, (0.90, 0.85, 0.75), (0.60, 0.78, 0.95)),
               (30, (0.45, 0.64, 0.92), (0.38, 0.60, 0.92)), (90, (0.20, 0.40, 0.80), (0.20, 0.40, 0.80))],
    "dusk":   [(-12, (0.45, 0.20, 0.22), (0.22, 0.18, 0.32)), (0, (1.00, 0.62, 0.28), (0.62, 0.38, 0.45)), (5, (0.98, 0.45, 0.25), (0.55, 0.33, 0.48)),
               (18, (0.80, 0.33, 0.35), (0.42, 0.28, 0.50)), (45, (0.42, 0.24, 0.48), (0.30, 0.22, 0.48)), (90, (0.18, 0.15, 0.36), (0.18, 0.15, 0.36))],
    "night":  [(-12, (0.03, 0.04, 0.08), (0.03, 0.04, 0.08)), (0, (0.10, 0.15, 0.27), (0.07, 0.10, 0.20)), (10, (0.07, 0.11, 0.22), (0.05, 0.08, 0.17)),
               (40, (0.04, 0.07, 0.16), (0.03, 0.06, 0.14)), (90, (0.02, 0.04, 0.10), (0.02, 0.04, 0.10))],
    "storm":  [(-12, (0.36, 0.38, 0.40), (0.34, 0.36, 0.39)), (0, (0.60, 0.63, 0.66), (0.55, 0.58, 0.62)), (15, (0.48, 0.52, 0.57), (0.45, 0.49, 0.55)),
               (90, (0.30, 0.34, 0.40), (0.30, 0.34, 0.40))],
}


def grads():
    W, H = 256, 512
    rng = np.random.default_rng(4)
    # fırça dokusu: yatay uzun lekeler (boyama hissi) — Blender gürültüsünden
    reset()
    img = bpy.data.images.new("tmp", 8, 8)
    brush = np.zeros((H, W))
    for y in range(H):
        for x in range(W):
            brush[y, x] = noise.noise(Vector((x * 0.012, y * 0.09, 3.7))) * 0.6 + noise.noise(Vector((x * 0.04, y * 0.25, 9.1))) * 0.4
    for an, st in SKY.items():
        out = np.zeros((H, W, 3))
        el = -12 + (np.arange(H) + 0.5) / H * 102.0        # satır 0 = alt (Blender)
        ang = (np.arange(W) + 0.5) / W                      # 0 güneş yönü, 1 karşı
        sunw = (1 - ang) ** 2.2
        for yi in range(H):
            e = el[yi]
            for k in range(len(st) - 1):
                if st[k][0] <= e <= st[k + 1][0]:
                    t = (e - st[k][0]) / (st[k + 1][0] - st[k][0])
                    t = t * t * (3 - 2 * t)
                    a = np.array(st[k][1]) * (1 - t) + np.array(st[k + 1][1]) * t
                    b = np.array(st[k][2]) * (1 - t) + np.array(st[k + 1][2]) * t
                    break
            out[yi] = b[None, :] * (1 - sunw[:, None]) + a[None, :] * sunw[:, None]
        # fırça izi: yalnız ufka yakın bantta belirgin, tepeye doğru sönük
        amp = np.clip(1.0 - (el - 2) / 50.0, 0.2, 1.0)[:, None, None] * (0.035 if an != "night" else 0.015)
        out = out * (1 + brush[:, :, None] * amp)
        _save(out, os.path.join(OUT, "sky_%s.png" % an))
        print("SKY_OK", an)


def _save(arr, path, alpha=None):
    h, w = arr.shape[:2]
    o = np.ones((h, w, 4), np.float32)
    o[..., :3] = np.clip(arr, 0, 1)
    if alpha is not None:
        o[..., 3] = alpha
    img = bpy.data.images.new("sv", w, h, alpha=True)
    img.colorspace_settings.name = 'sRGB'
    img.pixels.foreach_set(o.ravel())
    img.filepath_raw = path; img.file_format = 'PNG'; img.save()
    bpy.data.images.remove(img)


def stars():
    W, H = 2048, 1024
    rng = np.random.default_rng(7)
    a = np.zeros((H, W, 3))
    # samanyolu bandı
    yy, xx = np.mgrid[0:H, 0:W]
    band = np.exp(-((yy - H * 0.55 - np.sin(xx / W * math.tau) * H * 0.18) / (H * 0.07)) ** 2)
    neb = np.zeros((H, W))
    for y in range(0, H, 1):
        pass
    small = rng.random((H // 8, W // 8))
    from_neb = np.kron(small, np.ones((8, 8)))
    a += (band * (0.05 + from_neb * 0.05))[:, :, None] * np.array([0.6, 0.65, 0.9])
    n = 5200
    ys = rng.integers(0, H, n); xs = rng.integers(0, W, n)
    br = rng.random(n) ** 6
    for y, x, b in zip(ys, xs, br):
        c = np.array([1.0, 0.95, 0.85]) if rng.random() < 0.3 else np.array([0.85, 0.9, 1.0])
        a[y, x] = np.maximum(a[y, x], c * (0.25 + b * 0.75))
        if b > 0.5:
            for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                yy2, xx2 = (y + dy) % H, (x + dx) % W
                a[yy2, xx2] = np.maximum(a[yy2, xx2], c * b * 0.45)
    _save(a, os.path.join(OUT, "stars.png"))
    print("STARS_OK")


if "clouds" in DO:
    for i in range(3):
        blob_cloud("cloud_cu_s_%d" % i, cumulus(200, 60, 10 + i), tris=1800, seed=i)
        blob_cloud("cloud_cu_m_%d" % i, cumulus(420, 120, 20 + i), tris=3000, seed=i + 5)
        blob_cloud("cloud_cu_l_%d" % i, cumulus(760, 200, 30 + i), tris=4500, seed=i + 9)
        blob_cloud("cloud_cu_w_%d" % i, cumulus(1100, 140, 80 + i, n=70), tris=5000, seed=i + 80)
    blob_cloud("cloud_cb_0", cumulonimbus(41), tris=6000, seed=41)
    for i in range(2):
        blob_cloud("cloud_sc_%d" % i, stratocumulus(50 + i), tris=3500, seed=50 + i)
        blob_cloud("cloud_sea_%d" % i, cloud_sea(60 + i), tris=5000, seed=60 + i)
        wisp("cloud_ci_%d" % i, 70 + i)
if "grads" in DO:
    grads()
if "stars" in DO:
    stars()
