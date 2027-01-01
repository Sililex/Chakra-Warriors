"""Chakra Warriors - ATMOSFER EFEKTLERİ: parçacık mesh'leri (glb) + Blender önizleme videosu + oyun parametre kartı (json).

Kullanım (Git Bash, proje kökünden):
    tools/ext/blender-4.2.9-windows-x64/blender.exe -b --python plan/blender/atm_effects.py -- <efekt> [--still] [--sec 5]
    efekt: leaf_fall konoha_leaf_swirl petal_fall sand_drift kiri_mist rain snow fireflies dust_motes birds_flock
           butterflies kumo_cloud_drift iwa_dust | meshes (yalnız glb'ler)

Çıktı:
    _tmp/assets/glb/atm_<mesh>.glb            parçacık mesh'i (pivot merkezde, 3B, kart değil)
    Ekran görüntüleri/2026-12-14/assets/atm_<efekt>.mp4 / .png   (png = sahne karesi | mesh yakın çekimi)
    plan/blender/atm/<efekt>.json             oyun parametre kartı (önizleme simülasyonu da aynı sayıları kullanır)

Kurallar: 2B kart / billboard / duman kartı yok; sis yalnız hacim (Blender Principled Volume = Godot FogVolume).
"""
import sys, os, math, random, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix, Quaternion
import asset_kit as K

ROOT = K.ROOT_DIR
GLB = K.OUT_GLB
SHOT = K.OUT_SHOT
RTMP = os.path.join(ROOT, "_tmp", "assets", "render")
JDIR = os.path.join(ROOT, "plan", "blender", "atm")
FPS = 60
DT = 1.0 / FPS
TAU = math.tau
MESH_INFO = {}
_MAT = {}


def lin(c):
    return K._lin(c)


def rgb_hex(c):
    return "#%02x%02x%02x" % tuple(int(max(0, min(1, v)) * 255 + 0.5) for v in c)


# =====================================================================  malzeme
def mat_plain(name, rgb, rough=0.6, emit=None, estr=0.0, alpha=None):
    """glb'ye giden sade malzeme (oyunda renk parçacık renginden gelir)."""
    if name in _MAT:
        return _MAT[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*[lin(c) for c in rgb], 1)
    b.inputs["Roughness"].default_value = rough
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*[lin(c) for c in emit], 1)
        b.inputs["Emission Strength"].default_value = estr
    if alpha is not None:
        b.inputs["Alpha"].default_value = alpha
        if hasattr(m, "surface_render_method"):
            m.surface_render_method = 'BLENDED'
        else:
            m.blend_method = 'BLEND'
    m.use_backface_culling = False
    _MAT[name] = m
    return m


def mat_obj(name, rough=0.6, emit=None, estr=0.0, alpha=None, base=None, sss=0.0):
    """Önizleme malzemesi: taban rengi = nesne rengi (obj.color.rgb); emit varsa ışık şiddeti = obj.color.a * estr."""
    if name in _MAT:
        return _MAT[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    if base is None:
        nt.links.new(oi.outputs["Color"], b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = (*[lin(c) for c in base], 1)
    b.inputs["Roughness"].default_value = rough
    if sss > 0:
        b.inputs["Subsurface Weight"].default_value = sss
    if emit is not None:
        if emit == "obj":
            nt.links.new(oi.outputs["Color"], b.inputs["Emission Color"])
        else:
            b.inputs["Emission Color"].default_value = (*[lin(c) for c in emit], 1)
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = 'MULTIPLY'
        mul.inputs[1].default_value = estr
        nt.links.new(oi.outputs["Alpha"], mul.inputs[0])
        nt.links.new(mul.outputs[0], b.inputs["Emission Strength"])
    if alpha is not None:
        b.inputs["Alpha"].default_value = alpha
        if hasattr(m, "surface_render_method"):
            m.surface_render_method = 'BLENDED'
        else:
            m.blend_method = 'BLEND'
    m.use_backface_culling = False
    _MAT[name] = m
    return m


def mat_scene(name, rgb, rough=0.85, emit=None, estr=1.0):
    if name in _MAT:
        return _MAT[name]
    m = K.mat(name, rgb, rough=rough)
    if emit is not None:
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value = (*[lin(c) for c in emit], 1)
        b.inputs["Emission Strength"].default_value = estr
    _MAT[name] = m
    return m


# =====================================================================  mesh yapıcılar (bmesh, metre, Z yukarı)
def _solid_fan(outline, center, thick):
    """Kapalı ince katı: üst yelpaze + alt yelpaze + kenar şeridi. üçgen = 4N."""
    bm = bmesh.new()
    n = len(outline)
    top = [bm.verts.new(p) for p in outline]
    bot = [bm.verts.new((p[0], p[1], p[2] - thick)) for p in outline]
    ct = bm.verts.new(center)
    cb = bm.verts.new((center[0], center[1], center[2] - thick))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((ct, top[i], top[j]))
        bm.faces.new((cb, bot[j], bot[i]))
        bm.faces.new((top[i], bot[i], bot[j], top[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def mk_leaf_broad():
    """Konoha geniş yaprağı: sivri uçlu oval, orta damar boyunca V kıvrım + boyuna kavis. 13 cm."""
    L, W = 0.13, 0.05
    ts = [0.12, 0.3, 0.5, 0.7, 0.87]
    right = []
    for t in ts:
        hw = W * (math.sin(math.pi * t) ** 0.75) * (1.05 - 0.35 * t)
        right.append((hw, t * L))
    pts = [(0.0, 0.0)] + right + [(0.0, L)] + [(-x, y) for x, y in reversed(right)]
    out = []
    for x, y in pts:
        z = -0.010 * abs(x) / W - 0.012 * ((y / L - 0.5) * 2) ** 2   # V kıvrım + uçlara doğru sarkma
        out.append((x, y - L / 2, z))
    return _solid_fan(out, (0, 0.47 * L - L / 2, 0.004), 0.0012)


def mk_leaf_momiji():
    """Momiji (kızıl akçaağaç) 5 loblu yaprak: lob uçları kalkık, lob araları çukur (oluklu). 12 cm."""
    R = 0.06
    spec = [(0, 1.0, 1), (30, 0.42, -1), (62, 0.92, 1), (95, 0.4, -1), (128, 0.62, 1), (168, 0.22, -1),
            (180, 0.12, 0), (192, 0.22, -1), (232, 0.62, 1), (265, 0.4, -1), (298, 0.92, 1), (330, 0.42, -1)]
    out = []
    for a, r, k in spec:
        ar = math.radians(a)
        x, y = R * r * math.sin(ar), R * r * math.cos(ar)
        z = 0.004 * k - 0.012 * (r ** 2)
        out.append((x, y, z))
    return _solid_fan(out, (0, 0.0, 0.006), 0.0012)


def mk_leaf_ginkgo():
    """Ginkgo yelpaze yaprağı: dar sap ucu, dalgalı geniş üst kenar, ortada çentik; yelpaze pilileri. 9 cm."""
    right = [(0.010, 0.018), (0.030, 0.040), (0.044, 0.060), (0.038, 0.074), (0.022, 0.083), (0.007, 0.081)]
    pts = [(0.0, 0.0)] + right + [(0.0, 0.070)] + [(-x, y) for x, y in reversed(right)]
    out = []
    for i, (x, y) in enumerate(pts):
        r = math.hypot(x, y - 0.03)
        z = 0.004 * (1 if i % 2 else -1) * min(1, r / 0.04) - 0.006 * (r / 0.05) ** 2
        out.append((x, y - 0.042, z))
    return _solid_fan(out, (0, 0.045 - 0.042, 0.004), 0.0012)


def mk_petal():
    """Sakura taç yaprağı: ince tabandan genişleyen, ucu çentikli (sakura imzası), içe kıvrık çanak. 2.9 cm."""
    right = [(0.004, 0.004), (0.009, 0.010), (0.012, 0.017), (0.011, 0.024)]
    pts = [(0.0, 0.0)] + right + [(0.005, 0.029), (0.0, 0.025), (-0.005, 0.029)] + [(-x, y) for x, y in reversed(right)]
    out = []
    for x, y in pts:
        r = math.hypot(x, y - 0.015)
        out.append((x, y - 0.0145, 0.0035 * (r / 0.015) ** 2))
    return _solid_fan(out, (0, 0.0155 - 0.0145, 0.0), 0.0006)


def _revolve(profile, sides, axis='Z'):
    """profile: [(h, r)], uçlar r=0 tek tepe. Eksen boyunca dönel katı."""
    bm = bmesh.new()
    rings = []
    for h, r in profile:
        if r <= 1e-7:
            rings.append([bm.verts.new(_ax(axis, 0, 0, h))])
        else:
            rings.append([bm.verts.new(_ax(axis, r * math.cos(TAU * i / sides), r * math.sin(TAU * i / sides), h)) for i in range(sides)])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1:
            for i in range(sides):
                bm.faces.new((a[0], b[i], b[(i + 1) % sides]))
        elif len(b) == 1:
            for i in range(sides):
                bm.faces.new((a[i], b[0], a[(i + 1) % sides]))
        else:
            for i in range(sides):
                j = (i + 1) % sides
                bm.faces.new((a[i], b[i], b[j], a[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _ax(axis, u, v, h):
    if axis == 'Z':
        return (u, v, h)
    if axis == 'Y':
        return (u, h, v)
    return (h, u, v)


def mk_rain_streak():
    """Yağmur damla çizgisi: ince uzun 4 yüzlü iğ, alt ucu (damla başı) kalın. 35 cm x 1.2 cm (hıza hizalı)."""
    return _revolve([(0.175, 0), (0.06, 0.0035), (-0.13, 0.006), (-0.175, 0)], 4)


def mk_rain_ring():
    """Sıçrama halkası: kesiti yukarı sivri üçgen (taç kenarı) halka, 8x3. Ø 12 cm, genişleyip söner."""
    bm = bmesh.new()
    R, S = 0.06, 8
    sec = [(-0.005, 0.0), (0.005, 0.0), (0.0, 0.010)]   # (radyal, z)
    rings = []
    for i in range(S):
        a = TAU * i / S
        rings.append([bm.verts.new(((R + dr) * math.cos(a), (R + dr) * math.sin(a), z)) for dr, z in sec])
    for i in range(S):
        a, b = rings[i], rings[(i + 1) % S]
        for k in range(3):
            l = (k + 1) % 3
            bm.faces.new((a[k], b[k], b[l], a[l]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def mk_drip():
    """Su damlası (asılan / düşen): üstü sivri damla, 6 yüzlü dönel. 2.3 cm boy, Ø 1 cm."""
    return _revolve([(0.012, 0), (0.004, 0.0035), (-0.003, 0.005), (-0.008, 0.0035), (-0.011, 0)], 6)


def mk_ico(radius, squash=(1, 1, 1), jitter=0.0, seed=1, subdiv=1):
    rnd = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=radius)
    for v in bm.verts:
        k = 1.0 + rnd.uniform(-jitter, jitter)
        v.co = Vector((v.co.x * squash[0] * k, v.co.y * squash[1] * k, v.co.z * squash[2] * k))
    return bm


def mk_bipyramid(n, radius, h_up, h_dn, jitter, seed):
    rnd = random.Random(seed)
    bm = bmesh.new()
    ring = []
    for i in range(n):
        a = TAU * i / n + rnd.uniform(-0.3, 0.3)
        r = radius * (1 + rnd.uniform(-jitter, jitter))
        ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), rnd.uniform(-0.2, 0.2) * radius)))
    top = bm.verts.new((rnd.uniform(-0.2, 0.2) * radius, 0, h_up))
    bot = bm.verts.new((0, rnd.uniform(-0.2, 0.2) * radius, -h_dn))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((ring[i], ring[j], top))
        bm.faces.new((ring[j], ring[i], bot))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def mk_snow_plate():
    """Kar yıldızı: 6 kollu ince levha (12 köşe) - yakında yıldız, uzakta yuvarlak tane. Ø 4 cm."""
    out = []
    for i in range(12):
        a = TAU * i / 12
        r = 0.020 if i % 2 == 0 else 0.0085
        out.append((r * math.cos(a), r * math.sin(a), 0.0015))
    return _solid_fan(out, (0, 0, 0.0025), 0.003)


def mk_firefly():
    """Ateş böceği: 6 yüzlü dönel gövde (Y ileri), arka karın ışık organı ayrı malzeme (1). 1.5 cm."""
    bm = _revolve([(0.008, 0), (0.005, 0.0022), (0.0008, 0.0029), (-0.0042, 0.0029), (-0.0072, 0)], 6, axis='Y')
    for f in bm.faces:
        cy = sum(v.co.y for v in f.verts) / len(f.verts)
        f.material_index = 1 if cy < -0.0005 else 0
    return bm


def mk_sand_ribbon():
    """Kum şeridi: 1.6 m boy, ~11 cm en, enine V kesit (orta damar kalkık) - yerde akan ince 3B şerit, 12 dilim."""
    bm = bmesh.new()
    L, N = 1.6, 12
    rows = []
    for i in range(N + 1):
        t = i / N
        x = (t - 0.5) * L
        w = 0.055 * (math.sin(math.pi * t) ** 0.55) + 0.004
        y0 = 0.05 * math.sin(t * TAU * 0.8)          # hafif S kıvrımı
        rows.append([bm.verts.new((x, y0 - w, 0.0)), bm.verts.new((x, y0, 0.012 * math.sin(math.pi * t) ** 0.5)),
                     bm.verts.new((x, y0 + w, 0.0))])
    for a, b in zip(rows, rows[1:]):
        bm.faces.new((a[0], b[0], b[1], a[1]))
        bm.faces.new((a[1], b[1], b[2], a[2]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def mk_bird():
    """Kuş (güvercin/karga boyu, kanat açıklığı 50 cm): gövde iğ + kambur kanat (kök-dirsek-uç) + çatal kuyruk.
    UV2.x = kanat ağırlığı (0 gövde -> 1 uç), UV2.y = taraf (0 sol / 1 sağ): oyunda köşe gölgelendiricisi kanadı çırpar."""
    bm = bmesh.new()
    ring = lambda y, r, zc=0.0: [bm.verts.new((r * math.cos(a), y, zc + r * 1.1 * math.sin(a))) for a in (0, math.pi / 2, math.pi, 1.5 * math.pi)]
    nose = bm.verts.new((0, 0.165, 0.006))
    ra = ring(0.09, 0.032, 0.004)
    rb = ring(-0.05, 0.036)
    tail = bm.verts.new((0, -0.11, 0.008))
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((nose, ra[i], ra[j]))
        bm.faces.new((ra[i], rb[i], rb[j], ra[j]))
        bm.faces.new((rb[i], tail, rb[j]))
    t0 = bm.verts.new((0, -0.08, 0.012)); t1 = bm.verts.new((0.05, -0.2, 0.012))
    t2 = bm.verts.new((0, -0.17, 0.012)); t3 = bm.verts.new((-0.05, -0.2, 0.012))
    bm.faces.new((t0, t1, t2)); bm.faces.new((t0, t2, t3))
    st = [(0.026, [(0.07, 0.012), (0.03, 0.024), (-0.03, 0.012)]),
          (0.13, [(0.06, 0.014), (0.02, 0.022), (-0.045, 0.012)]),
          (0.25, [(0.0, 0.006), (-0.03, 0.009), (-0.075, 0.006)])]
    for s in (1, -1):
        rows = [[bm.verts.new((s * x, y, z)) for y, z in ch] for x, ch in st]
        for a, b in zip(rows, rows[1:]):
            for k in range(2):
                f = (a[k], b[k], b[k + 1], a[k + 1])
                bm.faces.new(f if s > 0 else tuple(reversed(f)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bird_uv2(co):
    return (max(0.0, min(1.0, (abs(co.x) - 0.026) / 0.224)), 1.0 if co.x > 0 else 0.0)


def mk_butterfly():
    """Kelebek (açıklık 7.2 cm): ince gövde + ön/arka kanat (hafif kavisli) + 2 anten. Malzeme 0 gövde, 1 kanat.
    UV2.x = kanat ağırlığı (menteşeden uzaklık), UV2.y = taraf."""
    bm = bmesh.new()
    body = _revolve([(0.018, 0), (0.008, 0.0028), (-0.010, 0.0025), (-0.022, 0)], 4, axis='Y')
    me = bpy.data.meshes.new("_tmpb"); body.to_mesh(me); body.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    for s in (1, -1):
        fw = [(0.002, 0.008, 0.0), (0.030, 0.023, 0.003), (0.037, 0.012, 0.004), (0.025, -0.002, 0.002), (0.002, -0.002, 0.0)]
        hw = [(0.002, -0.002, 0.0), (0.023, -0.005, 0.002), (0.019, -0.021, 0.001), (0.004, -0.017, 0.0)]
        for poly in (fw, hw):
            vs = [bm.verts.new((s * x, y, z)) for x, y, z in poly]
            for k in range(1, len(vs) - 1):
                f = bm.faces.new((vs[0], vs[k], vs[k + 1]) if s > 0 else (vs[0], vs[k + 1], vs[k]))
                f.material_index = 1
        a = [bm.verts.new((s * 0.001, 0.017, 0.001)), bm.verts.new((s * 0.009, 0.033, 0.007)), bm.verts.new((s * 0.0016, 0.0185, 0.0026))]
        bm.faces.new(a if s > 0 else list(reversed(a)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def fly_uv2(co):
    return (max(0.0, min(1.0, (abs(co.x) - 0.002) / 0.035)), 1.0 if co.x > 0 else 0.0)


# =====================================================================  glb şablonu
TEMPL = {}


def template(name, bm, mats, uv2fn=None, desc=""):
    """Parçacık mesh'ini kendi koleksiyonunda kur, glb'ye aktar, gizli şablon olarak sakla."""
    full = "atm_" + name
    col = bpy.data.collections.new(full)
    bpy.context.scene.collection.children.link(col)
    me = bpy.data.meshes.new(full)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    uv = me.uv_layers.new(name="UVMap")
    lo = Vector([min(v.co[i] for v in me.vertices) for i in range(3)])
    hi = Vector([max(v.co[i] for v in me.vertices) for i in range(3)])
    ext = hi - lo
    for li, l in enumerate(me.loops):
        co = me.vertices[l.vertex_index].co
        uv.data[li].uv = ((co.x - lo.x) / max(ext.x, 1e-6), (co.y - lo.y) / max(ext.y, 1e-6))
    if uv2fn is not None:
        uv2 = me.uv_layers.new(name="UV2")
        for li, l in enumerate(me.loops):
            uv2.data[li].uv = uv2fn(me.vertices[l.vertex_index].co)
    me.uv_layers.active_index = 0
    o = bpy.data.objects.new(full, me)
    col.objects.link(o)
    lc = bpy.context.view_layer.layer_collection.children[col.name]
    bpy.context.view_layer.active_layer_collection = lc
    path = os.path.join(GLB, full + ".glb")
    kw = dict(filepath=path, export_format="GLB", use_active_collection=True, export_apply=True, export_yup=True)
    try:
        bpy.ops.export_scene.gltf(**kw, export_texcoords=True, export_normals=True)
    except TypeError:
        bpy.ops.export_scene.gltf(**kw)
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    assert 8 <= tris <= 60, (full, tris)
    MESH_INFO[name] = {"glb": "_tmp/assets/glb/%s.glb" % full, "tris": tris,
                       "size_m": [round(ext.x, 4), round(ext.y, 4), round(ext.z, 4)], "desc": desc,
                       "uv2": "kanat ağırlığı (x) + taraf (y)" if uv2fn else None}
    o.hide_render = True
    o.location = (0, 0, -500)
    TEMPL[name] = o
    print("ATM_MESH", full, "tris=%d" % tris, "size=%.3fx%.3fx%.3f" % tuple(ext), path)
    return o


def build_meshes(which):
    leaf_m = mat_plain("M_atm_leaf", (0.42, 0.68, 0.26), 0.7)
    defs = {
        "leaf_broad": (mk_leaf_broad, [leaf_m], None, "Konoha geniş yaprağı (yeşil / sonbahar)"),
        "leaf_momiji": (mk_leaf_momiji, [mat_plain("M_atm_momiji", (0.92, 0.33, 0.16), 0.7)], None, "momiji 5 loblu yaprak"),
        "leaf_ginkgo": (mk_leaf_ginkgo, [mat_plain("M_atm_ginkgo", (0.98, 0.82, 0.25), 0.7)], None, "ginkgo yelpaze yaprak"),
        "petal_sakura": (mk_petal, [mat_plain("M_atm_petal", (0.97, 0.64, 0.76), 0.6)], None, "sakura taç yaprağı"),
        "sand_ribbon": (mk_sand_ribbon, [mat_plain("M_atm_sand", (0.93, 0.80, 0.58), 0.9, alpha=0.55)], None, "yerde akan kum şeridi"),
        "sand_grain": (lambda: mk_ico(0.006, (1, 1, 0.8), 0.25, 3), [mat_plain("M_atm_sandgrain", (0.86, 0.70, 0.46), 0.9)], None, "sıçrayan kum tanesi"),
        "drip": (mk_drip, [mat_plain("M_atm_water", (0.78, 0.88, 0.95), 0.08, alpha=0.7)], None, "su damlası"),
        "rain_streak": (mk_rain_streak, [mat_plain("M_atm_rain", (0.82, 0.88, 0.95), 0.1, alpha=0.35)], None, "yağmur çizgisi"),
        "rain_ring": (mk_rain_ring, [mat_plain("M_atm_ring", (0.85, 0.92, 1.0), 0.1, alpha=0.5)], None, "sıçrama halkası"),
        "snow_clump": (lambda: mk_ico(0.016, (1, 1, 0.6), 0.18, 7), [mat_plain("M_atm_snow", (0.97, 0.98, 1.0), 0.9)], None, "kar tanesi (yumak)"),
        "snow_plate": (mk_snow_plate, [mat_plain("M_atm_snow", (0.97, 0.98, 1.0), 0.9)], None, "kar yıldızı"),
        "firefly": (mk_firefly, [mat_plain("M_atm_ffbody", (0.12, 0.08, 0.05), 0.5),
                                 mat_plain("M_atm_fflight", (0.8, 1.0, 0.4), 0.4, emit=(0.75, 1.0, 0.35), estr=6.0)], None, "ateş böceği"),
        "dust_mote": (lambda: mk_ico(0.003, (1, 0.8, 0.7), 0.3, 5, subdiv=1) if False else mk_bipyramid(4, 0.003, 0.003, 0.0025, 0.3, 5),
                      [mat_plain("M_atm_dust", (0.95, 0.9, 0.8), 0.9, emit=(1.0, 0.92, 0.75), estr=1.0)], None, "toz zerresi"),
        "bird": (mk_bird, [mat_plain("M_atm_bird", (0.18, 0.18, 0.2), 0.8)], bird_uv2, "kuş"),
        "butterfly": (mk_butterfly, [mat_plain("M_atm_flybody", (0.1, 0.09, 0.08), 0.7), mat_plain("M_atm_flywing", (0.97, 0.95, 0.85), 0.6)], fly_uv2, "kelebek"),
        "iwa_chip": (lambda: mk_bipyramid(5, 0.01, 0.006, 0.004, 0.35, 11), [mat_plain("M_atm_iwachip", (0.52, 0.44, 0.36), 0.95)], None, "kaya tozu kırığı"),
    }
    for n in which:
        if n in TEMPL:
            continue
        f, mats, uvf, d = defs[n]
        template(n, f(), mats, uvf, d)


# =====================================================================  sahne bağlamı
FXC = None


def new_scene(sky=(0.55, 0.7, 0.9), sky_str=0.9, sun_rot=(50, 10, 35), sun_e=3.2, sun_col=(1, 0.97, 0.92)):
    global FXC
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.render.fps = FPS
    sc.eevee.taa_render_samples = 8
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format = "PNG"
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*[lin(c) for c in sky], 1)
    bg.inputs[1].default_value = sky_str
    sd = bpy.data.lights.new("sun", 'SUN')
    sd.energy = sun_e
    sd.color = sun_col
    sd.angle = math.radians(3)
    so = bpy.data.objects.new("sun", sd)
    sc.collection.objects.link(so)
    so.rotation_euler = tuple(math.radians(a) for a in sun_rot)
    FXC = bpy.data.collections.new("fx")
    sc.collection.children.link(FXC)
    return sc, so


def ctx_col():
    c = bpy.data.collections.get("ctx")
    if c is None:
        c = bpy.data.collections.new("ctx")
        bpy.context.scene.collection.children.link(c)
    return c


def obj_from_bm(name, bm, m, smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    ctx_col().objects.link(o)
    return o


def c_box(name, center, size, rgb, rot_z=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(rot_z, 3, 'Z'), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(center), verts=bm.verts)
    return obj_from_bm(name, bm, mat_scene("C_" + rgb_hex(rgb), rgb))


def c_plane(name, center, sx, sy, rgb, rough=0.9):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    bmesh.ops.scale(bm, vec=Vector((sx, sy, 1)), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(center), verts=bm.verts)
    return obj_from_bm(name, bm, mat_scene("C_" + rgb_hex(rgb) + "_%d" % int(rough * 100), rgb, rough))


def c_cone(name, center, r1, r2, h, rgb, segs=10, jitter=0.0, seed=1):
    rnd = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r1, radius2=r2, depth=h)
    for v in bm.verts:
        k = 1 + rnd.uniform(-jitter, jitter)
        v.co.x *= k
        v.co.y *= k
    bmesh.ops.translate(bm, vec=Vector((center[0], center[1], center[2] + h / 2)), verts=bm.verts)
    return obj_from_bm(name, bm, mat_scene("C_" + rgb_hex(rgb), rgb))


def c_ball(name, center, r, rgb, squash=(1, 1, 1), subdiv=2):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=r)
    bmesh.ops.scale(bm, vec=Vector(squash), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(center), verts=bm.verts)
    return obj_from_bm(name, bm, mat_scene("C_" + rgb_hex(rgb), rgb), smooth=True)


def c_figure(pos, rgb=(0.85, 0.35, 0.2)):
    """Ölçek figürü 1.7 m (gövde 1.3 m silindir + baş)."""
    x, y = pos[0], pos[1]
    z0 = pos[2] if len(pos) > 2 else 0.0
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.21, radius2=0.19, depth=1.3)
    bmesh.ops.translate(bm, vec=Vector((x, y, z0 + 0.65)), verts=bm.verts)
    obj_from_bm("_fig_body", bm, mat_scene("C_fig", rgb), smooth=True)
    c_ball("_fig_head", (x, y, z0 + 1.52), 0.17, rgb)


def c_tree(pos, crown_rgb, h=4.2, R=2.2, seed=1):
    rnd = random.Random(seed)
    x, y = pos
    c_cone("_trunk", (x, y, 0), 0.28, 0.18, h + 0.6, (0.36, 0.26, 0.18), 8)
    for i in range(5):
        a = TAU * i / 5 + rnd.uniform(0, 1)
        r = R * (0.45 if i else 0)
        c_ball("_crown", (x + r * math.cos(a), y + r * math.sin(a), h + 1.2 + rnd.uniform(-0.3, 0.5)), R * rnd.uniform(0.62, 0.8),
               crown_rgb, (1, 1, 0.8))
    return (x, y, h + 1.2), R


def c_house(center, w, d, h, wall, roof, rh=1.4, over=0.6, rot=0.0):
    """Kutu ev + beşik çatı (saçak taşması over). Saçak çizgileri döner (damlama noktaları)."""
    x, y = center
    c_box("_wall", (x, y, h / 2), (w, d, h), wall)
    bm = bmesh.new()
    W, D = w / 2 + over, d / 2 + over
    v = [bm.verts.new(p) for p in [(x - W, y - D, h), (x + W, y - D, h), (x + W, y + D, h), (x - W, y + D, h),
                                    (x - W, y, h + rh), (x + W, y, h + rh)]]
    bm.faces.new((v[0], v[1], v[5], v[4]))
    bm.faces.new((v[2], v[3], v[4], v[5]))
    bm.faces.new((v[1], v[2], v[5]))
    bm.faces.new((v[3], v[0], v[4]))
    bm.faces.new((v[3], v[2], v[1], v[0]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj_from_bm("_roof", bm, mat_scene("C_" + rgb_hex(roof), roof))
    return {"eave_front": ((x - W, y - D, h), (x + W, y - D, h)), "ridge": ((x - W, y, h + rh), (x + W, y, h + rh)),
            "foot": (x - W, x + W, y - D, y + D), "h": h, "rh": rh, "D": D, "y": y}


def roof_z(house, px, py):
    x0, x1, y0, y1 = house["foot"]
    if not (x0 <= px <= x1 and y0 <= py <= y1):
        return None
    return house["h"] + house["rh"] * (1 - abs(py - house["y"]) / house["D"])


def camera(loc, target, lens=28):
    sc = bpy.context.scene
    cd = bpy.data.cameras.new("cam")
    cd.lens = lens
    cd.clip_end = 3000
    co = bpy.data.objects.new("cam", cd)
    sc.collection.objects.link(co)
    co.location = loc
    co.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    return co


def glare(threshold=0.9, size=7):
    sc = bpy.context.scene
    sc.use_nodes = True
    nt = sc.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    rl = nt.nodes.new("CompositorNodeRLayers")
    g = nt.nodes.new("CompositorNodeGlare")
    g.glare_type = 'BLOOM'
    g.threshold = threshold
    g.size = size
    g.quality = 'MEDIUM'
    out = nt.nodes.new("CompositorNodeComposite")
    nt.links.new(rl.outputs["Image"], g.inputs["Image"])
    nt.links.new(g.outputs["Image"], out.inputs["Image"])


def vol_settings(end=250.0, tile='8', samples=48):
    e = bpy.context.scene.eevee
    for k, v in (("use_volume_custom_range", True), ("volumetric_start", 0.1), ("volumetric_end", end), ("volumetric_tile_size", tile),
                 ("volumetric_samples", samples), ("use_volumetric_shadows", True), ("volumetric_shadow_samples", 16)):
        if hasattr(e, k):
            try:
                setattr(e, k, v)
            except Exception:
                pass


def fog_box(name, lo, hi, layers, color, aniso=0.2, emit=None, emit_str=0.0):
    """Hacim sisi (= Godot FogVolume). layers: [{z0,z1,soft,dens,scale:(sx,sy,sz),lo,hi,wind:(wx,wy)}]
    yoğunluk = Σ dens * yükseklik bandı(z) * gürültü kontrastı. Döner: [(mapping düğümü, katman)] (rüzgâr kaydırma için)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    c = (Vector(lo) + Vector(hi)) / 2
    s = Vector(hi) - Vector(lo)
    bmesh.ops.scale(bm, vec=s, verts=bm.verts)
    bmesh.ops.translate(bm, vec=c, verts=bm.verts)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == 'BSDF_PRINCIPLED':
            nt.nodes.remove(n)
    outn = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    total = None
    maps = []
    for L in layers:
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.vector_type = 'POINT'
        mp.inputs["Scale"].default_value = L["scale"]
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 1.0
        nz.inputs["Detail"].default_value = L.get("detail", 4.0)
        nz.inputs["Roughness"].default_value = 0.55
        nt.links.new(mp.outputs[0], nz.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeMapRange")
        cr.clamp = True
        cr.interpolation_type = 'SMOOTHSTEP'
        cr.inputs["From Min"].default_value = L["lo"]
        cr.inputs["From Max"].default_value = L["hi"]
        nt.links.new(nz.outputs["Fac"], cr.inputs["Value"])
        b1 = nt.nodes.new("ShaderNodeMapRange")
        b1.clamp = True
        b1.interpolation_type = 'SMOOTHSTEP'
        b1.inputs["From Min"].default_value = L["z0"]
        b1.inputs["From Max"].default_value = L["z0"] + L["soft"]
        nt.links.new(sep.outputs["Z"], b1.inputs["Value"])
        b2 = nt.nodes.new("ShaderNodeMapRange")
        b2.clamp = True
        b2.interpolation_type = 'SMOOTHSTEP'
        b2.inputs["From Min"].default_value = L["z1"] - L["soft"]
        b2.inputs["From Max"].default_value = L["z1"]
        b2.inputs["To Min"].default_value = 1.0
        b2.inputs["To Max"].default_value = 0.0
        nt.links.new(sep.outputs["Z"], b2.inputs["Value"])
        m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'
        nt.links.new(cr.outputs[0], m1.inputs[0]); nt.links.new(b1.outputs[0], m1.inputs[1])
        m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'
        nt.links.new(m1.outputs[0], m2.inputs[0]); nt.links.new(b2.outputs[0], m2.inputs[1])
        m3 = nt.nodes.new("ShaderNodeMath"); m3.operation = 'MULTIPLY'
        m3.inputs[1].default_value = L["dens"]
        nt.links.new(m2.outputs[0], m3.inputs[0])
        if total is None:
            total = m3.outputs[0]
        else:
            ad = nt.nodes.new("ShaderNodeMath"); ad.operation = 'ADD'
            nt.links.new(total, ad.inputs[0]); nt.links.new(m3.outputs[0], ad.inputs[1])
            total = ad.outputs[0]
        maps.append((mp, L))
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (*[lin(x) for x in color], 1)
    pv.inputs["Anisotropy"].default_value = aniso
    if emit is not None:
        pv.inputs["Emission Color"].default_value = (*[lin(x) for x in emit], 1)
        em = nt.nodes.new("ShaderNodeMath"); em.operation = 'MULTIPLY'
        em.inputs[1].default_value = emit_str / max(1e-4, max(L["dens"] for L in layers))   # öz ışık yoğunlukla orantılı
        nt.links.new(total, em.inputs[0])
        nt.links.new(em.outputs[0], pv.inputs["Emission Strength"])
    nt.links.new(total, pv.inputs["Density"])
    nt.links.new(pv.outputs[0], outn.inputs["Volume"])
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    ctx_col().objects.link(o)
    return maps


def fog_step(maps, t):
    for mp, L in maps:
        sx, sy, sz = L["scale"]
        wx, wy = L["wind"]
        mp.inputs["Location"].default_value = (-wx * t * sx, -wy * t * sy, 0.0)


# =====================================================================  parçacık örnekleri
def inst(tname, color=(1, 1, 1, 1), mats=None):
    t = TEMPL[tname]
    o = bpy.data.objects.new(t.name + "_i", t.data)
    FXC.objects.link(o)
    if mats:
        for slot, m in zip(o.material_slots, mats):
            slot.link = 'OBJECT'
            slot.material = m
    o.color = color
    o.location = (0, 0, -300)
    return o


def own_mesh_inst(tname, color, mats):
    """Kendi mesh kopyası (köşeleri kare kare oynayan: kanat çırpma / şerit dalgası)."""
    t = TEMPL[tname]
    me = t.data.copy()
    o = bpy.data.objects.new(t.name + "_o", me)
    FXC.objects.link(o)
    for slot, m in zip(o.material_slots, mats):
        slot.link = 'OBJECT'
        slot.material = m
    o.color = color
    o.location = (0, 0, -300)
    return o


def hide(o):
    o.location = (0, 0, -300)


def place(o, loc, rot, s=1.0):
    o.matrix_world = Matrix.LocRotScale(Vector(loc), rot, Vector((s, s, s)) if not isinstance(s, (tuple, Vector)) else Vector(s))


def rot_zxy(yaw, bank_axis=None, bank=0.0, roll=0.0):
    r = Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(roll, 3, 'Y')
    if bank_axis is not None and bank != 0.0:
        r = Matrix.Rotation(bank, 3, Vector(bank_axis)) @ r
    return r


def pick_col(rnd, cols):
    c = rnd.choice(cols)
    j = rnd.uniform(-0.04, 0.04)
    return (max(0, c[0] + j), max(0, c[1] + j), max(0, c[2] + j), 1.0)


class Faller:
    """Düşen yaprak / taç yaprağı: yanlara sarkaç salınımı (uçta yavaş, ortada hızlı düşüş) + eğilme + dönüş + rüzgâr;
    yere değince yatar, bir süre kalır, söner (oyunda alfa; önizlemede küçülür)."""

    def __init__(self, rnd, obj, P, spawn_fn, s0=1.0):
        self.r, self.o, self.P, self.spawn_fn, self.s0 = rnd, obj, P, spawn_fn, s0
        self.respawn(first=True)

    def respawn(self, first=False, pos=None):
        r, P = self.r, self.P
        self.pos = Vector(pos) if pos is not None else Vector(self.spawn_fn(r))
        self.ph = r.uniform(0, TAU)
        self.om = TAU * r.uniform(*P["swing_hz"])
        self.amp = r.uniform(*P["swing_amp"])
        self.v0 = r.uniform(*P["fall"])
        a = r.uniform(0, TAU)
        self.d = Vector((math.cos(a), math.sin(a), 0))
        self.perp = Vector((-self.d.y, self.d.x, 0))
        self.yaw = r.uniform(0, TAU)
        self.yaw_rate = math.radians(r.uniform(*P["spin_dps"])) * r.choice((-1, 1))
        self.roll = r.uniform(0, TAU)
        self.roll_rate = math.radians(r.uniform(*P.get("tumble_dps", (0, 0)))) * r.choice((-1, 1))
        self.mode = "wait" if first and r.random() < 0.0 else "air"
        self.gt = 0.0
        self.rest = r.uniform(*P["rest"])
        self.vel = Vector((0, 0, 0))
        self.delay = r.uniform(0, P.get("respawn_delay", 0.5)) if not first else 0.0

    def step(self, t, dt, wind, ground=lambda x, y: 0.0):
        P = self.P
        if self.delay > 0:
            self.delay -= dt
            hide(self.o)
            return
        if self.mode == "air":
            self.ph += self.om * dt
            c = math.cos(self.ph)
            lat = self.d * (self.amp * self.om * c)
            vz = -self.v0 * (0.25 + 1.5 * c * c)
            self.vel *= math.exp(-1.5 * dt)
            self.pos += (lat + Vector((wind[0], wind[1], 0)) + self.vel) * dt
            self.pos.z += (vz + self.vel.z * 0) * dt
            self.yaw += self.yaw_rate * dt
            self.roll += self.roll_rate * dt
            g = ground(self.pos.x, self.pos.y)
            if self.pos.z <= g + 0.004:
                self.pos.z = g + 0.003
                self.mode = "ground"
                self.gt = 0.0
            bank = P["bank_deg"] * math.pi / 180 * c
            place(self.o, self.pos, rot_zxy(self.yaw, self.perp, bank, self.roll if P.get("tumble_dps") else 0.0), self.s0)
        else:
            self.gt += dt
            k = 1.0 - max(0.0, (self.gt - self.rest) / 1.0)
            if k <= 0:
                self.respawn()
                hide(self.o)
                return
            place(self.o, self.pos, rot_zxy(self.yaw, None, 0, 0) @ Matrix.Rotation(math.pi if self.roll % TAU > math.pi else 0, 3, 'Y'), self.s0 * k)


# =====================================================================  efekt parametreleri (oyun kartı = önizleme)
WIND_KONOHA = (0.45, 0.12)

P_LEAF = {
    "swing_hz": (0.45, 0.7), "swing_amp": (0.25, 0.45), "fall": (0.7, 1.1), "spin_dps": (30, 90), "bank_deg": 38,
    "rest": (4.0, 8.0), "respawn_delay": 1.5,
}
P_PETAL = {
    "swing_hz": (0.9, 1.4), "swing_amp": (0.08, 0.16), "fall": (0.45, 0.65), "spin_dps": (60, 160), "bank_deg": 25,
    "tumble_dps": (350, 650), "rest": (8.0, 14.0), "respawn_delay": 0.6,
}

LEAF_GREEN = [(0.42, 0.68, 0.26), (0.36, 0.6, 0.22), (0.52, 0.74, 0.3)]
LEAF_MOMIJI = [(0.92, 0.33, 0.16), (0.95, 0.5, 0.15), (0.8, 0.22, 0.12)]
LEAF_GINKGO = [(0.98, 0.82, 0.25), (0.95, 0.72, 0.18), (0.9, 0.8, 0.3)]
PETAL_COLS = [(0.95, 0.5, 0.66), (0.97, 0.62, 0.75), (0.9, 0.45, 0.6)]


def godot_link(fn, node, replaces):
    return {"file": fn, "node": node, "replaces": replaces}


CARDS = {}

CARDS["leaf_fall"] = {
    "desc": "Ağaç taçlarından dökülen yapraklar: sarkaç salınımı (yanlara gidip gelir, uçlarda yavaşlar, ortada hızlanarak düşer) + eğilme + yavaş dönüş; yere yatar, 4-8 sn kalır, söner.",
    "meshes": ["leaf_broad", "leaf_momiji", "leaf_ginkgo"],
    "mesh_by_tree": {"0 geniş yapraklı / 3 yaşlı meşe / 6 söğüt": "leaf_broad", "2 momiji": "leaf_momiji", "5 ginkgo": "leaf_ginkgo", "1 sakura": "petal_fall efekti"},
    "particles": {
        "emitter": "ağaç tacı alt yarısı (elipsoit r = taç yarıçapı x 0.9, yükseklik x 0.3), ağaç başına bir yayıcı",
        "rate_per_tree_per_s": [1.5, 3.5], "per_tree_cap": 40, "total_cap": 400, "density_m3_in_crown_column": 0.08,
        "lifetime_s": [6.0, 14.0], "fall_speed_ms": list(P_LEAF["fall"]), "swing": {"amp_m": list(P_LEAF["swing_amp"]), "freq_hz": list(P_LEAF["swing_hz"]),
        "bank_deg": P_LEAF["bank_deg"], "vertical_speed": "v0 * (0.25 + 1.5 * cos^2(faz)) : uçta yavaş, ortada hızlı"},
        "spin_dps": list(P_LEAF["spin_dps"]), "wind_ms": list(WIND_KONOHA), "ground_rest_s": list(P_LEAF["rest"]), "fade_s": 1.0,
        "scale": [1.1, 1.5], "scale_note": "gerçek yaprak 9-13 cm; oyunda okunurluk için x1.1-1.5",
        "colors": {"green": [rgb_hex(c) for c in LEAF_GREEN], "momiji": [rgb_hex(c) for c in LEAF_MOMIJI], "ginkgo": [rgb_hex(c) for c in LEAF_GINKGO]},
        "color_rule": "renk = ağacın kendi yaprak rengi (Props.VILLAGE_TREE_LEAF[tür]) +- %4; mevsim sistemi gelirse sonbaharda geniş yapraklı ağaçlar da turuncu/sarı karışıma geçer",
    },
    "where_when": {"villages": ["konoha", "kusa", "taki", "tani", "yu", "nami", "uzushio"], "biomes": [2, 4, 6, 7, 10, 11],
                   "time": "gündüz + akşam (gece yayıcı kapalı, yerdeki yapraklar kalır)", "weather": "açık / bulutlu tam; yağmurda %30; karda kapalı",
                   "season": "oyunda mevsim yok -> çeşitlilik ağaç türünden (momiji kızıl, ginkgo sarı) gelir; mevsim gelirse sonbahar oranı x2"},
    "lod": {"full_m": 25, "half_m": 45, "cull_m": 60, "note": "en yakın 10 ağaç (mevcut fall_pool mantığı); 25-45 m arası amount_ratio 0.5"},
    "fps_budget": {"typical_on_screen": 250, "max": 400, "tris_on_screen_max": 22000, "shadow": False},
    "logic": "Yaprak yalnız gerçek ağacın tacından (Builder.leaf_spots + bitki parçaları) doğar, rüzgâr yönünde sürüklenir, ağacın altına / rüzgâr altına düşer.",
    "godot": godot_link("godot/scripts/world/ambience.gd", "fall_pool (_refresh_fall) + leaves",
                        "QuadMesh + FX.tex_leaf kartı -> atm_leaf_* mesh (draw_pass_1); dönüş angular_velocity yerine sarkaç: ParticleProcessMaterial yerine küçük particle shader (process) ya da turbulence + angle curve"),
}

CARDS["konoha_leaf_swirl"] = {
    "desc": "Ortam rüzgârı girdabı (anime klasiği): sokak köşesinde yerdeki yaprakları kaldırıp huni biçiminde döndürür, 4-6 sn sonra söner, yapraklar sarkaçla geri düşer.",
    "meshes": ["leaf_broad", "leaf_momiji"],
    "particles": {
        "per_swirl": [35, 60], "total_cap": 120, "max_active_swirls": 2,
        "vortex": {"tangential_ms": 3.5, "lift_ms": 1.5, "funnel_radius_m": "0.35 + 0.3 * yükseklik", "max_height_m": [1.5, 2.8],
                   "drift_ms": 0.8, "envelope_s": {"ramp": 1.0, "hold": 2.6, "decay": 1.0}},
        "capture_radius_m": "1.2 + 1.5 * güç", "tumble_dps": [200, 420], "after_release": "leaf_fall sarkaç hareketi",
        "colors": "yerdeki yaprakların rengi (çevredeki ağaçlardan)",
    },
    "where_when": {"villages": ["konoha", "kusa", "tani"], "spot": "sokak kavşakları / köşeleri (Game.road_at kind=street kesişimi) + yakınında yaprak döken ağaç (Builder.leaf_spots 25 m)",
                   "time": "gündüz", "weather": "açık / bulutlu; rüzgâr (Dangle.wind) > 0.6 m/sn", "frequency": "60 m çevrede en çok 1, 40-90 sn'de bir"},
    "lod": {"full_m": 35, "cull_m": 50},
    "fps_budget": {"typical_on_screen": 50, "max": 120},
    "logic": "Girdap yerde YATAN yaprakları kaldırır: ağaçsız sokakta (yaprak yoksa) doğmaz; görev sırasında da (Missions.quiet) doğmaz.",
    "godot": godot_link("godot/scripts/world/ambience.gd", "yeni: _swirl havuzu (2 GPUParticles3D, ORBIT_VELOCITY + radial)",
                        "ParticleProcessMaterial: orbit_velocity 0.5-0.9, radial_velocity -0.3 (içe çekiş), initial_velocity Y 1.5, emission ring r 1.5"),
}

CARDS["petal_fall"] = {
    "desc": "Sakura taç yaprakları: yapraktan hafif, kendi ekseninde hızlı takla (otorotasyon) atarak sarmal süzülür, rüzgârda uzağa taşınır, yerde pembe halı.",
    "meshes": ["petal_sakura"],
    "particles": {
        "emitter": "yalnız sakura ağaçlarının tacı (Props tür 1)", "rate_per_tree_per_s": [4, 8], "per_tree_cap": 120, "total_cap": 600,
        "lifetime_s": [8.0, 20.0], "fall_speed_ms": list(P_PETAL["fall"]),
        "swing": {"amp_m": list(P_PETAL["swing_amp"]), "freq_hz": list(P_PETAL["swing_hz"]), "bank_deg": P_PETAL["bank_deg"]},
        "tumble_dps": list(P_PETAL["tumble_dps"]), "spin_dps": list(P_PETAL["spin_dps"]), "wind_ms": [0.9, 0.25], "ground_rest_s": list(P_PETAL["rest"]),
        "scale": [1.6, 2.2], "scale_note": "gerçek taç yaprağı 1.5-2 cm; anime okunurluğu için 4.5-6.5 cm", "colors": [rgb_hex(c) for c in PETAL_COLS],
    },
    "where_when": {"villages": ["konoha", "yu", "training_ground sakura"], "trees": "Props tür 1 (sakura) - zaten pembe leaf_spots",
                   "time": "gündüz + gece (fenerli sokakta güzel), yağmurda kapalı", "season": "mevsim sistemi yok: sakura hep hafif döker (oran 0.4); ilkbahar eklenirse 1.0"},
    "lod": {"full_m": 30, "half_m": 45, "cull_m": 60},
    "fps_budget": {"typical_on_screen": 300, "max": 600, "tris_per": 48},
    "logic": "Taç yaprağı yalnız sakura ağacının altında ve rüzgâr altında; başka ağaçta pembe yaprak yok.",
    "godot": godot_link("godot/scripts/world/ambience.gd", "fall_pool içinde ağaç türü 1 ise atm_petal_sakura mesh + P_PETAL sayıları", "tex_leaf kartı"),
}

CARDS["sand_drift"] = {
    "desc": "Çöl rüzgârı: yerden 0-0.9 m yükseklikte, rüzgâr yönünde akan ince kum ŞERİTLERİ (dalgalanan 3B şerit mesh) + sıçrayarak ilerleyen kum taneleri (saltasyon: alçak parabol zıplamalar).",
    "meshes": ["sand_ribbon", "sand_grain"],
    "particles": {
        "ribbon": {"calm_count": 60, "storm_count": 300, "cap": 300, "lifetime_s": [1.2, 2.0], "speed_ms": [5.0, 8.0], "height_m": [0.03, 0.9],
                   "wave": {"amp_m": 0.06, "wavelength_m": 1.2, "speed": "rüzgârla aynı (dalga şerit boyunca akar)"},
                   "fade": "uçlarda en daralır, ömür başı/sonu alfa 0", "alpha": 0.55, "scale": [0.7, 1.3]},
        "grain": {"calm_count": 200, "storm_count": 800, "cap": 800, "hop_vz_ms": [1.2, 2.4], "hop_vx_ms": [3.0, 6.0], "gravity": 9.8,
                  "hop_height_m": "0.07-0.3", "lifetime_s": [1.5, 3.0]},
        "ribbon_roll_deg": [20, 57], "colors": {"ribbon": ["#dba361", "#cc9452", "#ebb875"], "grain": ["#dbb276", "#c89c62"]},
        "storm_extra": "kum fırtınasında mevcut sis rengi (environment.gd kum pusu) + görüş 60 m",
    },
    "where_when": {"villages": ["suna"], "biomes": [3, 13], "time": "her saat (gece daha az: x0.6)", "weather": "her zaman hafif; 'kum fırtınası'nda storm_count"},
    "lod": {"full_m": 20, "cull_m": 35, "note": "şerit yalnız yere yakın; kamera 6 m üstündeyse x0.5"},
    "fps_budget": {"typical_on_screen": 260, "max": 1100, "note": "saydam şerit dolgu maliyeti: 2560'ta şerit sayısını 300'ü geçirme"},
    "logic": "Kum yalnız çöl zemininde, rüzgârın geldiği yandan, yere yakın akar; yapı içinde (Interiors) yok.",
    "godot": godot_link("godot/scripts/world/ambience.gd", "sand + sand_grit (_wind_streaks)",
                        "iki çapraz dörtgen + tex_soft kartı -> atm_sand_ribbon (köşe gölgelendiricisinde sin dalgası) + atm_sand_grain (gravity 9.8, initial Y 1.2-2.4 -> zıplama; collision_mode HIDE_ON_CONTACT yerine BOUNCE 0.4)"),
}

CARDS["kiri_mist"] = {
    "desc": "Kiri: K1-K2 arasında yatay bulut kuşağı (K2'ye çıkınca sisin üstüne çıkılır) + göl yüzeyinde alçak sis; boru ağızlarından damlayan su (damla + suda halka).",
    "meshes": ["drip", "rain_ring"],
    "fog": {
        "layers": [
            {"name": "bulut kuşağı K1-K2", "h0_m": 9.0, "h1_m": 16.0, "soft_m": 2.5, "density": 0.07, "noise_scale_m": [55, 55, 14], "contrast": [0.42, 0.66], "wind_ms": [0.6, 0.15]},
            {"name": "göl sisi", "h0_m": -0.5, "h1_m": 1.6, "soft_m": 0.9, "density": 0.09, "noise_scale_m": [16, 16, 4], "contrast": [0.40, 0.65], "wind_ms": [0.35, 0.1]},
        ],
        "heights": "köy tabanına (taban 6) göre; su yüzü 0",
        "albedo": "#e6edef", "emission": "#c7d4db", "emission_energy": 0.2, "emission_note": "çoklu saçılım yerine hafif öz ışık: sis koyu gri leke olmasın", "anisotropy": 0.2,
        "godot_fogvolume": {"shape": "BOX", "size": "köy çapı x 30 m (2 kutu: kuşak + göl)", "material": "ShaderMaterial (shader_type fog) - aşağıdaki fog_shader",
                            "requires": "env.volumetric_fog_enabled (şimdi yalnız atmosphere_quality=2 + forward_plus); düşük ayarda yedek: env.fog_height=16, fog_height_density=0.08 (+ mevcut mist_points kaldırılır)",
                            "volumetric_fog_length": "80 m (mevcut) -> uzak kuşağı mevcut üstel pus taşır"},
        "fog_shader": "shader_type fog;\nuniform float density = 0.07; uniform vec3 albedo : source_color = vec3(0.78,0.82,0.83);\nuniform float base_y = 6.0; uniform float h0 = 9.0; uniform float h1 = 16.0; uniform float soft = 2.5;\nuniform vec2 wind = vec2(0.6, 0.15); uniform vec3 nscale = vec3(0.018, 0.071, 0.018);\nuniform sampler3D noise_tex : repeat_enable;\nvoid fog() {\n  float h = WORLD_POSITION.y - base_y;\n  float band = smoothstep(h0, h0 + soft, h) * (1.0 - smoothstep(h1 - soft, h1, h));\n  vec3 p = WORLD_POSITION - vec3(wind.x, 0.0, wind.y) * TIME;\n  float n = smoothstep(0.42, 0.66, texture(noise_tex, p * nscale).r);\n  DENSITY = density * band * n; ALBEDO = albedo;\n}",
    },
    "particles": {"drip": {"emitter": "boru ağızları (B-Ki1 cephe boruları, Ø30 cm) ve saçak uçları", "interval_s": [0.6, 1.6], "hang_s": [0.4, 0.9], "gravity": 9.8,
                           "cap": 150, "splash": "suya / zemine değince rain_ring (0.35 sn, 0.3 -> 1.6 ölçek)"}},
    "where_when": {"villages": ["kiri"], "time": "her saat; sabah (0.2-0.35) kuşak yoğunluğu x1.4, öğlen x0.8, gece x1.1 (ay ışığında gri-mavi)",
                   "weather": "'sis' havasında göl sisi x1.6; yağmurda damlalar sıklaşır (x2)"},
    "lod": {"fog": "FogVolume froxel 80 m; uzağı mevcut üstel pus", "drip_cull_m": 30},
    "fps_budget": {"typical_on_screen": 60, "max": 150, "fog_cost": "volumetric fog açıkken ~1-2 ms GPU (2560); 4 GB kartta 'Atmosfer: Orta' ise yedek yükseklik pusu"},
    "logic": "Sis suyun üstünde ve K1-K2 bandında (yüksek kulelerin beli); damla yalnız boru ağzı / saçaktan, suya düşüp halka yapar. Mist kartı (QuadMesh) yerine hacim.",
    "godot": godot_link("godot/scripts/world/village_styles.gd + kiri_b/village.gd", "mist_points(...) çağrıları (peaks_mist)", "QuadMesh sis kartları -> FogVolume (fog shader); environment.gd _apply_atmo kiri fog_add korunur"),
}

CARDS["rain"] = {
    "desc": "Yağmur: hıza hizalı ince 3B damla çizgileri (dümdüz, hızlı, rüzgârla hafif eğik) + yere çarpınca genişleyip sönen sıçrama halkası + saçak boyunca sırayla biriken ve düşen damlalar.",
    "meshes": ["rain_streak", "rain_ring", "drip"],
    "particles": {
        "streak": {"count_general": 1400, "count_ame": 2200, "cap": 2400, "box_m": [36, 4, 36], "speed_ms": [9.0, 10.5], "wind_ms": [1.2, 0.3],
                   "align": "particle_flag_align_y (mesh Y ekseni hıza)", "length_scale": {"genel": 1.0, "ame": 1.3}, "alpha": 0.35,
                   "near_fade_m": [1.5, 6.0], "lifetime_s": 1.2},
        "ring": {"cap": 300, "lifetime_s": 0.35, "scale": [0.3, 1.6], "alpha": [0.5, 0.0], "where": "zemin + su yüzü (çatıya düşen damla halka yapmaz)"},
        "eave_drip": {"spacing_m": 0.25, "interval_s": [0.5, 1.4], "hang_s": [0.25, 0.6], "gravity": 9.8, "cap": 120, "where": "kameraya 15 m içindeki evlerin saçak çizgisi"},
        "colors": {"streak": "#d1e0f2", "ring": "#d9ebff"},
    },
    "where_when": {"villages": ["ame (hep)", "genel: Hava 'yağmur' olan her yer"], "weather": "yağmur (overcast > 0.4)", "indoor": "kapalı (mevcut indoor denetimi)"},
    "lod": {"streak": "kamerayla gelen kutu 36 m (local_coords)", "ring_cull_m": 14, "drip_cull_m": 15},
    "fps_budget": {"typical_on_screen": 1600, "max": 2400, "tris": "16 x 2400 = 38k", "note": "saydam ince çizgi: 2560'ta mevcut 2400 sınırı aynen"},
    "logic": "Damla gökten, çatıya düşen kaybolur (halka yok), çatıdan akan su saçaktan damlar; halka yalnız zemin / su yüzünde.",
    "godot": godot_link("godot/scripts/world/environment.gd", "_make_rain(): rain + splash", "rain QuadMesh (BILLBOARD_FIXED_Y) -> atm_rain_streak; splash TorusMesh -> atm_rain_ring; yeni: saçak damlası (Lights/Builder çatı kenarı listesi gerekir)"),
}

CARDS["snow"] = {
    "desc": "Kar: 3B yumak ve yıldız pullar; yavaş düşüş (0.6-1.1 m/sn), uzun periyotlu iki eksenli salınım (sarkaç değil, yumuşak Lissajous), yavaş takla; yere değince birikir, 6 sn sonra söner. Tipi: aynı pullar yatay hızla.",
    "meshes": ["snow_clump", "snow_plate"],
    "particles": {
        "count": {"hafif": 900, "kar": 2000, "cap": 2500}, "box_m": [40, 3, 40], "fall_speed_ms": [0.6, 1.1], "sway": {"amp_m": [0.15, 0.4], "freq_hz": [0.15, 0.4]},
        "tumble_dps": [20, 90], "mix": {"snow_clump": 0.7, "snow_plate": 0.3}, "scale": [1.0, 2.0], "density_m3": 0.45, "lifetime_s": 9.0, "ground_rest_s": 6.0,
        "blizzard": {"wind_ms": [8, 14], "fall_speed_ms": [1.0, 2.0], "note": "ambience.gd blizzard_flakes yerine aynı mesh, rüzgârla"},
        "colors": ["#f7f9ff", "#e9eef8"],
    },
    "where_when": {"villages": ["shimo", "tetsu", "kuzey"], "biomes": [8, 15], "weather": "'kar' havası (overcast > 0.3); karlı biyomda hafif sürekli",
                   "time": "her saat (gece mavi-gri)"},
    "lod": {"box_m": 40, "near_fade_m": [0.4, 1.5]},
    "fps_budget": {"typical_on_screen": 1500, "max": 2500, "tris": "70% x 20 + 30% x 48 = 34 ort -> 85k"},
    "logic": "Kar gökten tüm alana eşit; ağaç altı ve saçak altı daha seyrek (taç çarpışması); iç mekânda yok.",
    "godot": godot_link("godot/scripts/world/environment.gd + ambience.gd", "snow (_make_rain içinde) + blizzard_flakes", "QuadMesh billboard + tex_soft -> atm_snow_clump / atm_snow_plate (draw_pass_1/2)"),
}

CARDS["fireflies"] = {
    "desc": "Ateş böcekleri (yaz gecesi): su ve otun yanında 0.3-2 m yükseklikte gezinir, her biri kendi ritminde ~0.5 sn yanıp 4-7 sn söner (Photinus gibi tek flaş).",
    "meshes": ["firefly"],
    "particles": {
        "cap": 120, "per_spot": [15, 40], "height_m": [0.3, 2.0], "wander": {"speed_ms": [0.15, 0.5], "radius_m": 4.0},
        "blink": {"period_s": [4.0, 7.0], "flash_s": 0.5, "idle_glow": 0.04, "emission_peak": 6.0}, "color_light": "#bfff59", "body": "#1f140d",
    },
    "where_when": {"biomes": [2, 4, 6, 7, 10], "spot": "dere / göl kıyısı (Game.wet_at > 0.3) ve çayır; köy içinde kanal kıyısı", "time": "gece (tod < 0.23 ya da > 0.79)",
                   "weather": "açık / bulutlu; yağmur ve karda yok", "season": "mevsim yok: her gece (mevsim gelirse yalnız yaz)"},
    "lod": {"full_m": 25, "cull_m": 40},
    "fps_budget": {"typical_on_screen": 60, "max": 120},
    "logic": "Ateş böceği ıslak ot kıyısında doğar (larvası nemli toprakta), suyun üstünde alçak uçar; çölde / karda / yağmurda yok.",
    "godot": godot_link("godot/scripts/world/ambience.gd", "fireflies (_emitter)", "tex_soft additive kart -> atm_firefly (light malzemesi emission, flaş = color_ramp üzerinden ya da INSTANCE_CUSTOM.y)"),
}

CARDS["dust_motes"] = {
    "desc": "İç mekân: pencereden giren güneş huzmesinde süzülen toz zerreleri - yalnız huzmenin içindeyken parlar, dışında görünmez; çok yavaş Brown hareketi + huzmede hafif yükselme.",
    "meshes": ["dust_mote"],
    "particles": {"cap": 300, "density_m3_in_shaft": 40, "speed_ms": [0.01, 0.04], "convection_ms": 0.01, "lit_emission": 3.0, "unlit_alpha": 0.0,
                  "lifetime_s": [10, 20], "scale": [0.7, 1.5], "color": "#fff0d0"},
    "where_when": {"where": "Interiors: güneş gören pencereli odalar (pencere listesi + güneş yönü)", "time": "gündüz, güneş açısı pencereden giriyorsa", "weather": "açık"},
    "lod": {"cull_m": 12},
    "fps_budget": {"typical_on_screen": 150, "max": 300},
    "logic": "Toz yalnız ışık huzmesi içinde görünür (gerçekte de öyle): yayıcı = pencere dikdörtgeninin güneş yönünde süpürdüğü prizma.",
    "godot": godot_link("godot/scripts/world/interiors.gd", "yeni: oda kurulunca pencere başına 1 GPUParticles3D (EMISSION_SHAPE_BOX prizmaya hizalı)", "yok (yeni); huzme mevcut volumetric fog'dan"),
}

CARDS["birds_flock"] = {
    "desc": "Kuş sürüsü: gökte geniş döngü, çırp-süzül ritmi (1.2 sn çırpma 4.5 Hz, 0.8 sn süzülme), dönüşe yatış; çatı mahyasında tüneyen kuşlar sırayla havalanır (7 Hz hızlı çırpma, 30 derece tırmanış).",
    "meshes": ["bird"],
    "particles": {
        "flock": {"count": [6, 18], "flocks_max": 4, "height_m": [15, 80], "loop_radius_m": [25, 140], "speed_ms": [7, 11], "flap_hz": 4.5, "flap_deg": 50,
                  "glide": {"flap_s": 1.2, "glide_s": 0.8}, "bank_deg": 20},
        "perch": {"per_roof": [3, 8], "takeoff": "oyuncu 8 m'ye yaklaşınca / jutsu patlamasında 0.1-0.3 sn arayla", "takeoff_flap_hz": 7, "climb_deg": 30, "return_s": [30, 60]},
        "wing_anim": "UV2.x kanat ağırlığı -> köşe gölgelendiricisi: kanat açısı = flap * UV2.x^0.8 * sin(2pi f t + faz), taraf UV2.y",
        "colors": ["#2e2e33", "#4a3f36", "#6b6b70"],
    },
    "where_when": {"where": "tüm açık alanlar; köyde çatılar", "time": "gündüz (gece görünmez)", "weather": "açık / bulutlu; yağmurda tüneyenler yok"},
    "lod": {"full_m": 120, "cull_m": 300},
    "fps_budget": {"typical_on_screen": 40, "max": 80},
    "logic": "Kuş çatı mahyasından / ağaçtan havalanır, oyuncu yaklaşınca kaçar; gökte sürü dolaşır, yere inmez.",
    "godot": godot_link("godot/scripts/world/ambience.gd", "_flock() (3 kutu MB kuş)", "kutu kuş -> atm_bird + kanat köşe gölgelendiricisi; tünek için wildlife.gd çatı noktaları"),
}

CARDS["butterflies"] = {
    "desc": "Kelebekler: çiçek tarhı çevresinde düzensiz uçuş (her kanat çırpışı gövdeyi kaldırır -> sıçrayan iz), çiçeğe konar, konunca kanatları yavaşça açıp kapar.",
    "meshes": ["butterfly"],
    "particles": {"per_bed": [3, 8], "cap": 40, "speed_ms": [0.6, 1.3], "flap_hz": 7, "flap_deg": [-5, 85], "bob_m": 0.04, "perch_s": [1.5, 3.5],
                  "perch_flap_hz": 0.5, "turn_rate_rad_s": 2.0, "bed_radius_m": 4.0,
                  "colors": ["#f7f3d9", "#f5d23a", "#f08a2a", "#9ec7f0"]},
    "where_when": {"where": "çiçek tarhları / çiçekli çayır (Props çiçek, biyom 7 çimen)", "time": "gündüz 0.3-0.7", "weather": "yalnız açık"},
    "lod": {"full_m": 20, "cull_m": 30},
    "fps_budget": {"typical_on_screen": 15, "max": 40},
    "logic": "Kelebek çiçek tarhından ayrılmaz, çiçeklere konar; yağmurda / gece yok.",
    "godot": godot_link("godot/scripts/world/wildlife.gd (ya da ambience.gd)", "yeni küçük havuz", "yok (yeni)"),
}

CARDS["kumo_cloud_drift"] = {
    "desc": "Kumo: kaya iğnelerinin belini saran yatay bulut kuşağı (K1-K2), rüzgârla 2 m/sn kayar, iğnelerin arasında yırtık şeritler; uzakta şimşek (yalnız ışık + ses).",
    "meshes": [],
    "fog": {
        "layers": [{"name": "bulut kuşağı", "h0_m": 18.0, "h1_m": 30.0, "soft_m": 3.5, "density": 0.04, "emission": "#ccdbf2", "emission_energy": 0.15, "noise_scale_m": [40, 40, 9], "contrast": [0.45, 0.68], "wind_ms": [2.0, 0.4]}],
        "heights": "köy tabanına (taban 40) göre", "albedo": "#f2f5fa", "anisotropy": 0.35,
        "godot_fogvolume": {"shape": "BOX", "size": "köy çapı x 14 m", "material": "kiri_mist fog_shader ile aynı yapı, h0/h1/wind farklı",
                            "requires": "volumetric fog; yedek: mevcut kumo mist_points yerine env.fog_height"},
        "lightning": {"where": "köyden 600-1500 m uzak bulut kümesi içinde", "interval_s": [8, 25], "flash": "OmniLight3D 2-3 vuruş (60 ms açık, 80 ms kapalı), enerji 8-16, renk #dce6ff, menzil 400 m",
                      "sound_delay": "mesafe / 340 sn", "weather": "bulutlu / yağmur; açık havada yok"},
    },
    "where_when": {"villages": ["kumo"], "time": "her saat; sabah yoğun", "weather": "her zaman kuşak; şimşek yalnız bulutlu/yağmur"},
    "lod": {"fog": "froxel 80 m; uzak kuşak mevcut üstel pus"},
    "fps_budget": {"typical_on_screen": 0, "fog_cost": "kiri ile aynı"},
    "logic": "Bulut iğnelerin belinde (soğuk hava yükselir, kaya iğnesinin rüzgâraltında birikir); Raikage tepesi kuşağın üstünde kalır.",
    "godot": godot_link("godot/scripts/world/kumo_b/village.gd + village_styles.gd", "mist_points(b, mist_pts, 46.0...)", "QuadMesh bulut kartları -> FogVolume"),
}

CARDS["iwa_dust"] = {
    "desc": "Iwa: kuru rüzgâr hamlelerinde (gust) yerden kalkan kaya kırıntıları - kısa sekme / yuvarlanma, sonra yere iner; havada asılı ince taş tozu yavaşça çöker; yere yakın (0-2 m) kahverengi pus hacmi.",
    "meshes": ["iwa_chip"],
    "particles": {"chip": {"cap": 300, "gust": {"interval_s": [4, 9], "duration_s": [1.5, 3.0], "speed_ms": [2.0, 4.5]}, "hop_m": [0.03, 0.4], "lifetime_s": [2, 5], "scale": [0.9, 2.4]},
                  "suspended": {"cap": 200, "height_m": [0.3, 2.0], "settle_ms": 0.05, "drift_ms": [0.3, 1.2], "scale": [0.4, 0.7]},
                  "colors": ["#85705c", "#6e6255", "#9a8a74"]},
    "fog": {"layers": [{"name": "yer tozu", "h0_m": -0.5, "h1_m": 2.0, "soft_m": 1.2, "density": 0.07, "emission": "#9e8a75", "emission_energy": 0.25, "noise_scale_m": [12, 12, 3], "contrast": [0.45, 0.7], "wind_ms": [1.2, 0.3]}],
            "albedo": "#a89480"},
    "where_when": {"villages": ["iwa", "taş sınır", "toprak ülkesi kanyonları"], "biome": "rock", "time": "gündüz (gece x0.4)", "weather": "açık; yağmurda yok"},
    "lod": {"full_m": 20, "cull_m": 35},
    "fps_budget": {"typical_on_screen": 200, "max": 500},
    "logic": "Toz kaya zemininden ve kaya yüzünden kalkar, rüzgâr hamlesiyle gelir-gider (sürekli akış değil = kumdan farkı).",
    "godot": godot_link("godot/scripts/world/ambience.gd", "yeni iwa_dust (sand_grit benzeri ama gust zarflı)", "yok"),
}

CARDS["ember_lantern"] = {
    "status": "EKLENMEDİ",
    "reason": "Kâğıt fenerin içindeki mum gerçekte kıvılcım saçmaz (mantık denetimi başarısız); ayrıca proje kuralı: otomatik ateş / alev kartı ve duman puf yasak. Festival ateşi (kamp ateşi, havai fişek) ayrı, kaynaklı iş olmalı.",
}


# =====================================================================  önizleme efektleri
class Effect:
    sec = 5.0
    warm = 6.0
    meshes = []

    def build(self):
        pass

    def step(self, t, dt):
        pass


class LeafFall(Effect):
    meshes = ["leaf_broad", "leaf_momiji", "leaf_ginkgo"]
    warm = 10.0

    def build(self):
        new_scene()
        c_plane("_ground", (0, 0, 0), 120, 120, (0.42, 0.58, 0.3))
        c_plane("_street", (0, 0, 0.01), 60, 4.0, (0.76, 0.68, 0.54))
        c_house((-2, 11), 7, 5, 3.4, (0.9, 0.86, 0.76), (0.55, 0.28, 0.2))
        c_house((7, 12), 6, 5, 3.0, (0.86, 0.82, 0.7), (0.3, 0.42, 0.55))
        c_figure((0.8, 0.6))
        self.trees = []
        for pos, col, cols, mesh in (((-5.5, 4.0), (0.36, 0.6, 0.24), LEAF_GREEN, "leaf_broad"),
                                     ((0.5, 5.0), (0.86, 0.32, 0.16), LEAF_MOMIJI, "leaf_momiji"),
                                     ((6.0, 4.0), (0.95, 0.78, 0.26), LEAF_GINKGO, "leaf_ginkgo")):
            cc, R = c_tree(pos, col, h=3.8, R=2.1, seed=int(pos[0] * 10))
            self.trees.append((cc, R, cols, mesh))
        rnd = random.Random(4)
        m = mat_obj("PV_leaf", 0.7, sss=0.0)
        self.f = []
        for cc, R, cols, mesh in self.trees:
            def sp(r, cc=cc, R=R):
                a = r.uniform(0, TAU); rr = R * 0.9 * math.sqrt(r.random())
                return (cc[0] + rr * math.cos(a), cc[1] + rr * math.sin(a), cc[2] - r.uniform(0.2, 0.8) * R * 0.6)
            for i in range(40):
                o = inst(mesh, pick_col(rnd, cols), [m])
                f = Faller(rnd, o, P_LEAF, sp, s0=rnd.uniform(1.1, 1.5))
                f.delay = rnd.uniform(0, 12)
                self.f.append(f)
        camera((0.0, -6.0, 1.9), (0.0, 3.0, 2.6), 26)

    def step(self, t, dt):
        w = (WIND_KONOHA[0] + 0.25 * math.sin(t * 0.7), WIND_KONOHA[1])
        for f in self.f:
            f.step(t, dt, w)


class LeafSwirl(Effect):
    meshes = ["leaf_broad", "leaf_momiji"]
    sec = 7.0
    warm = 0.0

    def build(self):
        new_scene()
        c_plane("_ground", (0, 0, 0), 120, 120, (0.42, 0.58, 0.3))
        c_plane("_st1", (0, 0, 0.01), 60, 5.0, (0.76, 0.68, 0.54))
        c_plane("_st2", (0, 0, 0.012), 5.0, 60, (0.76, 0.68, 0.54))
        for (x, y) in ((-7, 7), (7, 7), (-7, -8.5), (7.5, -8.5)):
            c_house((x, y), 8, 7, 3.4, (0.9, 0.86, 0.76), (0.55, 0.28, 0.2))
        c_tree((-4.2, 4.5), (0.36, 0.6, 0.24), 3.8, 2.0, 3)
        c_figure((3.2, 1.6))
        rnd = random.Random(7)
        m = mat_obj("PV_leaf", 0.7)
        self.c0 = Vector((-3.0, -0.6, 0))
        self.L = []
        for i in range(70):
            mesh = "leaf_broad" if i % 3 else "leaf_momiji"
            col = pick_col(rnd, LEAF_GREEN if mesh == "leaf_broad" else LEAF_MOMIJI)
            o = inst(mesh, col, [m])
            a = rnd.uniform(0, TAU); r = 3.2 * math.sqrt(rnd.random())
            p = Vector((self.c0.x + 1.0 + r * math.cos(a), self.c0.y + r * math.sin(a) * 0.8, 0.003))
            lf = {"o": o, "p": p, "mode": "ground", "yaw": rnd.uniform(0, TAU), "s": rnd.uniform(0.85, 1.15), "hmax": rnd.uniform(1.5, 2.8),
                  "th": 0, "r": 0, "h": 0, "tum": rnd.uniform(200, 420) * rnd.choice((-1, 1)), "roll": 0.0, "fl": None, "flip": rnd.random() < 0.5}
            self.L.append(lf)
        self.rnd = rnd
        camera((0.8, -5.2, 1.7), (-0.2, 0.5, 1.3), 26)

    def S(self, t):
        a, ramp, hold, dec = 0.4, 1.0, 2.6, 1.0
        if t < a:
            return 0.0
        if t < a + ramp:
            return (t - a) / ramp
        if t < a + ramp + hold:
            return 1.0
        return max(0.0, 1.0 - (t - a - ramp - hold) / dec)

    def step(self, t, dt):
        S = self.S(t)
        c = self.c0 + Vector((0.8 * t, 0.15 * math.sin(t * 1.3), 0))
        rnd = self.rnd
        for lf in self.L:
            o = lf["o"]
            if lf["mode"] == "ground":
                d = (lf["p"] - c); d.z = 0
                if S > 0.3 and d.length < 1.2 + 1.5 * S:
                    lf["mode"] = "vortex"
                    lf["r"] = max(0.25, d.length); lf["th"] = math.atan2(d.y, d.x); lf["h"] = 0.02
                else:
                    place(o, lf["p"], Matrix.Rotation(lf["yaw"], 3, 'Z') @ Matrix.Rotation(math.pi if lf["flip"] else 0, 3, 'Y'), lf["s"])
                    continue
            if lf["mode"] == "vortex":
                if S < 0.25:
                    lf["mode"] = "fall"
                    pos = c + Vector((lf["r"] * math.cos(lf["th"]), lf["r"] * math.sin(lf["th"]), lf["h"]))
                    fl = Faller(rnd, o, P_LEAF, lambda r: (0, 0, 0), lf["s"])
                    fl.respawn(pos=pos)
                    tang = Vector((-math.sin(lf["th"]), math.cos(lf["th"]), 0)) * 2.0
                    fl.vel = tang
                    fl.P = dict(P_LEAF, rest=(30, 40))
                    fl.rest = 30
                    lf["fl"] = fl
                else:
                    Rt = 0.35 + 0.3 * lf["h"]
                    lf["r"] += (Rt - lf["r"]) * min(1, 2.0 * dt)
                    lf["th"] += (3.5 * S + 0.6) / max(lf["r"], 0.25) * dt
                    lf["h"] += (1.5 * S * (1 - lf["h"] / lf["hmax"]) + 0.25 * math.sin(t * 3 + lf["yaw"])) * dt
                    lf["h"] = max(0.02, lf["h"])
                    lf["roll"] += math.radians(lf["tum"]) * dt
                    pos = c + Vector((lf["r"] * math.cos(lf["th"]), lf["r"] * math.sin(lf["th"]), lf["h"]))
                    place(o, pos, Matrix.Rotation(lf["th"] + 1.2, 3, 'Z') @ Matrix.Rotation(lf["roll"], 3, 'Y') @ Matrix.Rotation(0.6, 3, 'X'), lf["s"])
                    continue
            if lf["mode"] == "fall":
                lf["fl"].step(t, dt, (0.3, 0.05))


class PetalFall(Effect):
    meshes = ["petal_sakura"]
    warm = 14.0

    def build(self):
        new_scene()
        c_plane("_ground", (0, 0, 0), 120, 120, (0.45, 0.6, 0.32))
        c_plane("_street", (0, 0, 0.01), 60, 4.0, (0.76, 0.68, 0.54))
        c_house((0, 11), 9, 5, 3.4, (0.9, 0.86, 0.76), (0.55, 0.28, 0.2))
        c_figure((0.6, 0.4))
        rnd = random.Random(9)
        m = mat_obj("PV_petal", 0.55)
        self.f = []
        for pos in ((-3.5, 3.8), (4.0, 4.2)):
            cc, R = c_tree(pos, (1.0, 0.74, 0.84), h=3.6, R=2.2, seed=int(pos[0] * 7))
            def sp(r, cc=cc, R=R):
                a = r.uniform(0, TAU); rr = R * 0.95 * math.sqrt(r.random())
                return (cc[0] + rr * math.cos(a), cc[1] + rr * math.sin(a), cc[2] - r.uniform(0.1, 0.7) * R * 0.6)
            for i in range(220):
                o = inst("petal_sakura", pick_col(rnd, PETAL_COLS), [m])
                f = Faller(rnd, o, P_PETAL, sp, s0=rnd.uniform(1.6, 2.2))
                f.delay = rnd.uniform(0, 16)
                self.f.append(f)
        camera((-0.6, -2.6, 1.6), (-1.8, 3.0, 2.6), 30)

    def step(self, t, dt):
        w = (0.9 + 0.4 * math.sin(t * 0.9), 0.25)
        for f in self.f:
            f.step(t, dt, w)


class SandDrift(Effect):
    meshes = ["sand_ribbon", "sand_grain"]
    warm = 3.0
    WIND = Vector((1.0, 0.18, 0)).normalized()

    def build(self):
        new_scene(sky=(0.78, 0.74, 0.62), sky_str=0.9, sun_rot=(55, 0, 60), sun_e=3.6, sun_col=(1.0, 0.92, 0.78))
        c_plane("_ground", (0, 0, 0), 160, 160, (0.88, 0.74, 0.52))
        for i, (x, y, s) in enumerate(((-12, 14, 6), (10, 18, 8), (-2, 26, 9))):
            c_ball("_dune", (x, y, -s * 0.55), s, (0.9, 0.76, 0.54), (1.6, 1, 0.6))
        c_box("_adobe1", (-6, 8, 2.2), (6, 5, 4.4), (0.86, 0.74, 0.56))
        c_ball("_dome", (-6, 8, 4.4), 2.2, (0.84, 0.72, 0.54), (1, 1, 0.6))
        c_box("_adobe2", (6.5, 9, 1.8), (5, 5, 3.6), (0.82, 0.7, 0.52))
        c_figure((0.6, 0.8))
        rnd = random.Random(3)
        self.rnd = rnd
        mr = mat_obj("PV_sandrib", 0.9, alpha=0.7)
        mg = mat_obj("PV_sandgrain", 0.9)
        base = TEMPL["sand_ribbon"].data
        self.base = [v.co.copy() for v in base.vertices]
        self.rib = []
        for i in range(80):
            o = own_mesh_inst("sand_ribbon", pick_col(rnd, [(0.86, 0.64, 0.38), (0.8, 0.58, 0.32), (0.92, 0.72, 0.46)]), [mr])
            self.rib.append(self._new_rib(o, first=True))
        self.gr = []
        for i in range(500):
            o = inst("sand_grain", pick_col(rnd, [(0.86, 0.7, 0.46), (0.78, 0.61, 0.38)]), [mg])
            self.gr.append(self._new_grain(o, first=True))
        camera((0.0, -7.0, 1.25), (0.3, 1.0, 0.8), 26)

    def _new_rib(self, o, first=False):
        r = self.rnd
        life = r.uniform(1.2, 2.0)
        p = Vector((r.uniform(-16, 6), r.uniform(-4, 12), r.uniform(0.03, 0.9) * r.random() ** 0.5))
        return {"o": o, "p": p, "v": r.uniform(5, 8), "life": life, "age": r.uniform(0, life) if first else 0.0, "s": r.uniform(0.7, 1.3),
                "ph": r.uniform(0, TAU), "yaw": math.atan2(self.WIND.y, self.WIND.x) + r.uniform(-0.12, 0.12), "roll": r.uniform(0.35, 1.0) * r.choice((-1, 1))}

    def _new_grain(self, o, first=False):
        r = self.rnd
        p = Vector((r.uniform(-14, 8), r.uniform(-4, 12), 0.0))
        return {"o": o, "p": p, "vz": 0.0, "vx": r.uniform(3, 6), "wait": r.uniform(0, 1.5), "age": r.uniform(0, 3) if first else 0.0,
                "life": r.uniform(1.5, 3.0), "s": r.uniform(0.7, 1.4), "rot": Quaternion((r.random(), r.random(), r.random()), r.uniform(0, TAU)), "s2": 1.5}

    def step(self, t, dt):
        W = self.WIND
        for i, rb in enumerate(self.rib):
            rb["age"] += dt
            if rb["age"] > rb["life"]:
                self.rib[i] = rb = self._new_rib(rb["o"])
            rb["p"] += W * rb["v"] * dt
            k = rb["age"] / rb["life"]
            env = math.sin(math.pi * k) ** 0.7
            me = rb["o"].data
            co = []
            for b in self.base:
                ph = b.x / 1.2 * TAU - t * rb["v"] / 1.2 * TAU + rb["ph"]
                z = b.z + 0.06 * math.sin(ph) + 0.03 * (b.x / 0.8) ** 2
                y = b.y * env + 0.04 * math.sin(ph * 0.7 + 1)
                co += [b.x, y, max(z, -rb["p"].z + 0.01)]
            me.vertices.foreach_set("co", co)
            me.update()
            place(rb["o"], rb["p"], Matrix.Rotation(rb["yaw"], 3, 'Z') @ Matrix.Rotation(rb["roll"], 3, 'X'), (rb["s"], rb["s"] * max(env, 0.05), 1.0))
        for i, g in enumerate(self.gr):
            g["age"] += dt
            if g["age"] > g["life"]:
                self.gr[i] = g = self._new_grain(g["o"])
            if g["p"].z <= 0.0 and g["vz"] <= 0.0:
                g["wait"] -= dt
                g["p"].z = 0.0
                if g["wait"] <= 0:
                    g["vz"] = self.rnd.uniform(1.2, 2.4)
                    g["vx"] = self.rnd.uniform(3, 6)
                    g["wait"] = self.rnd.uniform(0.0, 0.3)
                else:
                    g["vx"] *= math.exp(-6 * dt)
            else:
                g["vz"] -= 9.8 * dt
            g["p"] += W * g["vx"] * dt
            g["p"].z = max(0.0, g["p"].z + g["vz"] * dt)
            if g["p"].z == 0.0:
                g["vz"] = min(g["vz"], 0.0)
            place(g["o"], g["p"] + Vector((0, 0, 0.006)), g["rot"], g["s"])


class KiriMist(Effect):
    meshes = ["drip", "rain_ring"]
    warm = 2.0

    def build(self):
        new_scene(sky=(0.72, 0.78, 0.82), sky_str=1.3, sun_rot=(42, 0, 160), sun_e=2.8, sun_col=(0.9, 0.93, 0.96))
        vol_settings(260, '8', 48)
        c_plane("_water", (0, 40, 0), 400, 400, (0.22, 0.34, 0.36), 0.12)
        c_box("_pier", (0, -1.5, 0.35), (4, 9, 0.3), (0.42, 0.34, 0.26))
        for x in (-1.8, 1.8):
            for y in (-5, -1, 3):
                c_box("_pile", (x, y, -0.2), (0.25, 0.25, 1.4), (0.3, 0.24, 0.18))
        c_figure((0.4, -2.0, 0.5))
        rnd = random.Random(5)
        self.pipes = []
        # iskelenin yanında Kiri ev bloğu (B-Ki1): gri-mavi sıva, cephede iniş boruları -> ağızdan suya damla
        c_box("_kblock", (5.6, 3.5, 3.5), (4.0, 5.0, 8.0), (0.6, 0.66, 0.7))
        c_box("_kroof", (5.6, 3.5, 7.7), (4.6, 5.6, 0.4), (0.22, 0.36, 0.3))
        for py, pz in ((1.6, 2.2), (3.4, 3.0), (5.2, 1.8)):
            px = 3.35
            c_cone("_pipe", (px, py, pz), 0.15, 0.15, 7.6 - pz, (0.36, 0.38, 0.4), 10)
            self.pipes.append(Vector((px, py, pz)))
        for i, (x, y, r, h) in enumerate(((-16, 50, 4.5, 24), (9, 58, 5.5, 30), (-3, 80, 6, 36), (24, 84, 5, 28), (-30, 72, 5, 22))):
            c_cone("_tower", (x, y, -1), r, r * 0.92, h, (0.58, 0.64, 0.66), 16)
            c_cone("_troof", (x, y, h - 1), r * 1.1, 0.4, 4, (0.28, 0.46, 0.38), 16)
        for i, (x, y, h) in enumerate(((-50, 120, 70), (-15, 140, 90), (30, 130, 60), (70, 110, 75), (-75, 100, 50))):
            c_cone("_needle", (x, y, -1), 9, 1.5, h, (0.5, 0.56, 0.54), 9, 0.15, i)
        self.fog = fog_box("_fog", (-140, -12, -0.5), (140, 190, 26), [
            {"z0": 9.0, "z1": 16.0, "soft": 2.5, "dens": 0.07, "scale": (1 / 55, 1 / 55, 1 / 14), "lo": 0.42, "hi": 0.66, "wind": (0.6, 0.15)},
            {"z0": -0.5, "z1": 1.6, "soft": 0.9, "dens": 0.09, "scale": (1 / 16, 1 / 16, 1 / 4), "lo": 0.40, "hi": 0.65, "wind": (0.35, 0.1)}],
            (0.86, 0.9, 0.91), 0.2, emit=(0.7, 0.76, 0.79), emit_str=0.2)
        mw = mat_obj("PV_water", 0.05, alpha=0.75, base=(0.85, 0.92, 0.97))
        self.rnd = rnd
        self.drips = []
        for p in self.pipes:
            for k in range(3):
                o = inst("drip", (1, 1, 1, 1), [mw])
                self.drips.append({"o": o, "src": p + Vector((0, 0, -0.01)), "st": "hang", "t": -rnd.uniform(0, 1.5), "hang": rnd.uniform(0.4, 0.9), "z": 0, "vz": 0})
        self.rings = [{"o": inst("rain_ring", (1, 1, 1, 1), [mw]), "age": 9, "p": Vector()} for _ in range(20)]
        camera((-1.2, -8.0, 2.2), (0.5, 30, 7.5), 24)

    def ring(self, p):
        for r in self.rings:
            if r["age"] > 0.6:
                r["age"] = 0.0; r["p"] = p.copy(); return

    def step(self, t, dt):
        fog_step(self.fog, t)
        for d in self.drips:
            d["t"] += dt
            if d["st"] == "hang":
                if d["t"] < 0:
                    hide(d["o"]); continue
                k = min(1.0, d["t"] / d["hang"])
                place(d["o"], d["src"] + Vector((0, 0, -0.012 * k)), Matrix.Identity(3), 0.3 + 0.7 * k)
                if k >= 1:
                    d["st"] = "fall"; d["z"] = d["src"].z - 0.012; d["vz"] = 0.0
            else:
                d["vz"] -= 9.8 * dt
                d["z"] += d["vz"] * dt
                if d["z"] <= 0.0:
                    self.ring(Vector((d["src"].x, d["src"].y, 0.005)))
                    d["st"] = "hang"; d["t"] = -self.rnd.uniform(0.2, 1.2); d["hang"] = self.rnd.uniform(0.4, 0.9)
                    hide(d["o"])
                else:
                    place(d["o"], (d["src"].x, d["src"].y, d["z"]), Matrix.Identity(3), (0.85, 0.85, 1.3))
        for r in self.rings:
            if r["age"] < 0.6:
                r["age"] += dt
                k = r["age"] / 0.35
                if k >= 1:
                    hide(r["o"]); r["age"] = 9; continue
                s = 0.3 + 1.3 * k
                place(r["o"], r["p"], Matrix.Identity(3), (s * 2.2, s * 2.2, max(0.05, 1 - k)))


class Rain(Effect):
    meshes = ["rain_streak", "rain_ring", "drip"]
    warm = 1.5
    V = Vector((1.2, 0.3, -9.6))

    def build(self):
        new_scene(sky=(0.42, 0.45, 0.5), sky_str=0.9, sun_rot=(45, 0, 30), sun_e=1.0, sun_col=(0.8, 0.84, 0.9))
        c_plane("_ground", (0, 0, 0), 120, 120, (0.3, 0.36, 0.28), 0.3)
        c_plane("_street", (0, 0, 0.01), 60, 4.0, (0.44, 0.42, 0.4), 0.15)
        self.house = c_house((0, 5.5), 8, 5, 3.2, (0.82, 0.8, 0.74), (0.36, 0.3, 0.34), rh=1.5, over=0.7)
        c_house((-11, 7), 7, 5, 3.0, (0.8, 0.78, 0.7), (0.3, 0.36, 0.42))
        c_figure((1.6, 0.3))
        rnd = random.Random(2)
        self.rnd = rnd
        ms = mat_obj("PV_rain", 0.1, emit=(0.8, 0.86, 0.95), estr=0.35, alpha=0.55, base=(0.82, 0.88, 0.95))
        mr = mat_obj("PV_ring", 0.1, emit=(0.8, 0.86, 0.95), estr=0.3, alpha=0.6, base=(0.85, 0.92, 1.0))
        md = mat_obj("PV_drip", 0.05, emit=(0.8, 0.86, 0.95), estr=0.3, alpha=0.8, base=(0.85, 0.92, 0.97))
        self.box = ((-9, 9), (-3, 14), (0, 9))
        self.st = [{"o": inst("rain_streak", (1, 1, 1, 0.5), [ms]), "p": self._sp(True)} for _ in range(1300)]
        self.rings = [{"o": inst("rain_ring", (1, 1, 1, 0.5), [mr]), "age": 9, "p": Vector()} for _ in range(260)]
        (ax, ay, az), (bx, by, bz) = self.house["eave_front"]
        self.drips = []
        n = int((bx - ax) / 0.25)
        for i in range(n + 1):
            src = Vector((ax + i * 0.25, ay, az - 0.02))
            self.drips.append({"o": inst("drip", (1, 1, 1, 0.5), [md]), "src": src, "st": "hang", "t": -rnd.uniform(0, 1.0),
                               "hang": rnd.uniform(0.25, 0.6), "z": 0, "vz": 0})
        q = Vector((0, 0, 1)).rotation_difference(-self.V.normalized())
        self.q = q
        camera((-1.2, -6.2, 1.7), (0.6, 3.5, 2.2), 26)

    def _sp(self, first=False):
        r = self.rnd
        (x0, x1), (y0, y1), (z0, z1) = self.box
        return Vector((r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(z0, z1) if first else z1 + r.uniform(0, 1.5)))

    def ring(self, p):
        for r in self.rings:
            if r["age"] > 0.6:
                r["age"] = 0.0; r["p"] = p; return

    def step(self, t, dt):
        for s in self.st:
            p = s["p"]
            p += self.V * dt * (1 + 0.08 * math.sin(p.x * 13))
            rz = roof_z(self.house, p.x, p.y)
            if rz is not None and p.z < rz:
                s["p"] = self._sp(); continue
            if p.z < 0.0:
                if self.rnd.random() < 0.35:
                    self.ring(Vector((p.x, p.y, 0.012)))
                s["p"] = self._sp(); continue
            place(s["o"], p, self.q, 1.0)
        for r in self.rings:
            if r["age"] < 0.6:
                r["age"] += dt
                k = r["age"] / 0.35
                if k >= 1:
                    hide(r["o"]); r["age"] = 9; continue
                s = 0.3 + 1.3 * k
                place(r["o"], r["p"], Matrix.Identity(3), (s, s, max(0.05, 1 - k)))
        for d in self.drips:
            d["t"] += dt
            if d["st"] == "hang":
                if d["t"] < 0:
                    hide(d["o"]); continue
                k = min(1.0, d["t"] / d["hang"])
                place(d["o"], d["src"] + Vector((0, 0, -0.012 * k)), Matrix.Identity(3), 0.3 + 0.7 * k)
                if k >= 1:
                    d["st"] = "fall"; d["z"] = d["src"].z - 0.012; d["vz"] = 0.0
            else:
                d["vz"] -= 9.8 * dt
                d["z"] += d["vz"] * dt
                if d["z"] <= 0.0:
                    self.ring(Vector((d["src"].x, d["src"].y, 0.012)))
                    d["st"] = "hang"; d["t"] = -self.rnd.uniform(0.0, 0.8); d["hang"] = self.rnd.uniform(0.25, 0.6)
                    hide(d["o"])
                else:
                    place(d["o"], (d["src"].x, d["src"].y, d["z"]), Matrix.Identity(3), (0.9, 0.9, 1.5))


class Snow(Effect):
    meshes = ["snow_clump", "snow_plate"]
    warm = 10.0

    def build(self):
        new_scene(sky=(0.42, 0.5, 0.6), sky_str=1.0, sun_rot=(50, 0, 40), sun_e=1.4, sun_col=(0.88, 0.92, 1.0))
        c_plane("_ground", (0, 0, 0), 160, 160, (0.92, 0.94, 0.98))
        c_house((0, 9), 8, 5, 3.2, (0.62, 0.52, 0.44), (0.94, 0.96, 1.0), rh=1.8)
        for i, (x, y) in enumerate(((-6, 6), (-8.5, 10), (6.5, 6.5), (9, 12), (-3, 16), (4, 18))):
            c_cone("_fir", (x, y, 0), 1.6, 0.05, 6.5, (0.16, 0.3, 0.24), 9)
            c_cone("_firsnow", (x, y, 2.2), 1.25, 0.05, 4.6, (0.9, 0.93, 0.97), 9)
        c_figure((0.5, 0.4))
        rnd = random.Random(8)
        self.rnd = rnd
        m = mat_obj("PV_snow", 0.85, base=(0.98, 0.99, 1.0), emit=(0.9, 0.93, 1.0), estr=0.25)
        self.fl = []
        for i in range(1600):
            o = inst("snow_clump" if i % 10 < 7 else "snow_plate", (1, 1, 1, 1), [m])
            self.fl.append(self._new(o, True))
        camera((0.6, -7.5, 1.8), (0.2, 3.0, 2.0), 26)

    def _new(self, o, first=False):
        r = self.rnd
        return {"o": o, "p": Vector((r.uniform(-11, 11), r.uniform(-4, 16), r.uniform(0, 8) if first else 8 + r.uniform(0, 1))),
                "v": r.uniform(0.6, 1.1), "ax": r.uniform(0.15, 0.4), "ay": r.uniform(0.1, 0.3), "fx": TAU * r.uniform(0.15, 0.4), "fy": TAU * r.uniform(0.15, 0.4),
                "px": r.uniform(0, TAU), "py": r.uniform(0, TAU), "q": Quaternion((r.random() - .5, r.random() - .5, r.random() - .5), r.uniform(0, TAU)),
                "w": Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))).normalized(), "wr": math.radians(r.uniform(20, 90)),
                "s": r.uniform(1.0, 2.0), "g": -1.0}

    def step(self, t, dt):
        for i, f in enumerate(self.fl):
            if f["g"] >= 0:
                f["g"] += dt
                if f["g"] > 6.0:
                    self.fl[i] = f = self._new(f["o"])
                else:
                    k = 1 - max(0, f["g"] - 5.0)
                    place(f["o"], f["p"], f["q"], f["s"] * k)
                    continue
            p = f["p"]
            vx = f["ax"] * f["fx"] * math.cos(f["fx"] * t + f["px"]) + 0.25
            vy = f["ay"] * f["fy"] * math.cos(f["fy"] * t + f["py"])
            p += Vector((vx, vy, -f["v"])) * dt
            f["q"] = Quaternion(f["w"], f["wr"] * dt) @ f["q"]
            if p.z <= 0.005:
                p.z = 0.005
                f["g"] = 0.0
            place(f["o"], p, f["q"], f["s"])


class Fireflies(Effect):
    meshes = ["firefly"]
    warm = 2.0

    def build(self):
        new_scene(sky=(0.06, 0.09, 0.17), sky_str=1.0, sun_rot=(55, 0, 210), sun_e=0.7, sun_col=(0.55, 0.65, 1.0))
        glare(0.5, 9)
        c_plane("_ground", (0, 0, 0), 120, 120, (0.16, 0.26, 0.14))
        c_plane("_stream", (0, 4.5, 0.02), 60, 2.6, (0.12, 0.2, 0.28), 0.05)
        rnd = random.Random(12)
        for i in range(90):
            x = rnd.uniform(-10, 10); side = rnd.choice((-1, 1))
            y = 4.5 + side * rnd.uniform(1.4, 3.5)
            c_cone("_grass", (x, y, 0), rnd.uniform(0.08, 0.16), 0.01, rnd.uniform(0.4, 0.9), (0.18, 0.32, 0.14), 5)
        c_tree((-7, 9), (0.12, 0.22, 0.12), 3.6, 2.2, 4)
        c_tree((6, 10), (0.12, 0.22, 0.12), 3.6, 2.4, 5)
        c_figure((1.2, 1.0))
        mb = mat_obj("PV_ffbody", 0.5, base=(0.12, 0.08, 0.05))
        ml = mat_obj("PV_fflight", 0.4, base=(0.8, 1.0, 0.4), emit=(0.75, 1.0, 0.35), estr=600.0)
        self.ff = []
        for i in range(60):
            o = inst("firefly", (1, 1, 1, 0.0), [mb, ml])
            side = rnd.choice((-1, 1))
            home = Vector((rnd.uniform(-9, 9), 4.5 + side * rnd.uniform(0.0, 3.0), rnd.uniform(0.3, 1.8)))
            self.ff.append({"o": o, "home": home, "a": [rnd.uniform(0.3, 1.2) for _ in range(3)], "f": [TAU * rnd.uniform(0.05, 0.18) for _ in range(3)],
                            "ph": [rnd.uniform(0, TAU) for _ in range(6)], "P": rnd.uniform(4, 7), "bp": rnd.uniform(0, 7)})
        camera((0.4, -5.5, 1.5), (0.0, 4.5, 0.9), 26)

    def step(self, t, dt):
        for f in self.ff:
            a, fr, ph, h = f["a"], f["f"], f["ph"], f["home"]
            p = h + Vector((a[0] * math.sin(fr[0] * t + ph[0]) + 0.3 * math.sin(fr[1] * 2.7 * t + ph[3]),
                            a[1] * math.sin(fr[1] * t + ph[1]),
                            0.35 * math.sin(fr[2] * t + ph[2]) + 0.1 * math.sin(fr[0] * 3.1 * t + ph[4])))
            p.z = max(0.15, p.z)
            dp = Vector((a[0] * fr[0] * math.cos(fr[0] * t + ph[0]), a[1] * fr[1] * math.cos(fr[1] * t + ph[1]), 0))
            yaw = math.atan2(dp.y, dp.x) - math.pi / 2
            ct = (t + f["bp"]) % f["P"]
            e = math.exp(-((ct - 0.3) ** 2) / (2 * 0.12 ** 2))
            f["o"].color = (1, 1, 1, 0.04 + e)
            place(f["o"], p, Matrix.Rotation(yaw, 3, 'Z'), 1.0)


class DustMotes(Effect):
    meshes = ["dust_mote"]
    warm = 1.0

    def build(self):
        sc, sun = new_scene(sky=(0.6, 0.72, 0.9), sky_str=0.35, sun_rot=(55, 0, 70), sun_e=6.0, sun_col=(1.0, 0.93, 0.8))
        vol_settings(30, '4', 64)
        glare(0.85, 6)
        W, D, H = 6.0, 6.0, 3.0
        wood = (0.5, 0.36, 0.24); plaster = (0.86, 0.8, 0.7)
        c_box("_floor", (0, 0, -0.05), (W, D, 0.1), wood)
        c_box("_ceil", (0, 0, H + 0.05), (W, D, 0.1), (0.4, 0.3, 0.2))
        c_box("_wback", (0, D / 2 + 0.05, H / 2), (W, 0.1, H), plaster)
        c_box("_wleft", (-W / 2 - 0.05, 0, H / 2), (0.1, D, H), plaster)
        c_box("_wfront", (0, -D / 2 - 0.05, H / 2), (W, 0.1, H), plaster)
        # sağ duvar pencereli (x = +W/2): pencere y -0.6..0.6, z 1.2..2.4
        wy0, wy1, wz0, wz1 = -0.6, 0.6, 1.2, 2.4
        xw = W / 2 + 0.05
        c_box("_wr1", (xw, (-D / 2 + wy0) / 2, H / 2), (0.1, wy0 + D / 2, H), plaster)
        c_box("_wr2", (xw, (D / 2 + wy1) / 2, H / 2), (0.1, D / 2 - wy1, H), plaster)
        c_box("_wr3", (xw, 0, wz0 / 2), (0.1, wy1 - wy0, wz0), plaster)
        c_box("_wr4", (xw, 0, (H + wz1) / 2), (0.1, wy1 - wy0, H - wz1), plaster)
        c_box("_table", (0.3, 1.6, 0.4), (1.4, 0.8, 0.8), (0.42, 0.3, 0.2))
        c_figure((-1.2, 0.8))
        self.win = (xw, wy0, wy1, wz0, wz1)
        # güneş yönü: ışığın gittiği yön (-Z ekseni döndürülmüş)
        self.L = (sun.rotation_euler.to_matrix() @ Vector((0, 0, -1))).normalized()
        # oda içi çok hafif hacim (huzme görünsün)
        fog_box("_air", (-W / 2, -D / 2, 0), (W / 2, D / 2, H), [
            {"z0": -1, "z1": 10, "soft": 0.1, "dens": 0.25, "scale": (0.5, 0.5, 0.5), "lo": 0.0, "hi": 1.0, "wind": (0, 0)}], (1, 1, 1), 0.5)
        rnd = random.Random(21)
        self.rnd = rnd
        m = mat_obj("PV_dust", 0.9, base=(0.95, 0.9, 0.8), emit=(1.0, 0.9, 0.72), estr=40.0)
        self.d = []
        for i in range(600):
            o = inst("dust_mote", (1, 1, 1, 0), [m])
            p = Vector((rnd.uniform(-2.8, 2.8), rnd.uniform(-2.8, 2.8), rnd.uniform(0.1, 2.9)))
            self.d.append({"o": o, "p": p, "v": Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * 0.02,
                           "s": rnd.uniform(0.7, 1.5), "q": Quaternion((rnd.random(), rnd.random(), rnd.random()), rnd.uniform(0, 6))})
        camera((-2.4, -2.7, 1.6), (1.2, 0.6, 1.0), 24)

    def lit(self, p):
        xw, y0, y1, z0, z1 = self.win
        L = self.L
        if L.x >= -1e-3:
            return 0.0
        s = (xw - p.x) / (-L.x)   # p'den güneşe doğru (−L) gidip pencere düzlemine varış
        if s < 0:
            return 0.0
        q = p - L * s
        if y0 <= q.y <= y1 and z0 <= q.z <= z1:
            e = min(q.y - y0, y1 - q.y, q.z - z0, z1 - q.z)
            return min(1.0, e / 0.08)
        return 0.0

    def step(self, t, dt):
        r = self.rnd
        for d in self.d:
            d["v"] += Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))) * 0.02 * dt
            d["v"] *= math.exp(-0.3 * dt)
            if d["v"].length > 0.04:
                d["v"] *= 0.04 / d["v"].length
            k = self.lit(d["p"])
            d["p"] += (d["v"] + Vector((0, 0, 0.01 * k))) * dt
            for a, lo, hi in ((0, -2.9, 2.9), (1, -2.9, 2.9), (2, 0.05, 2.95)):
                if d["p"][a] < lo or d["p"][a] > hi:
                    d["v"][a] *= -1
                    d["p"][a] = min(hi, max(lo, d["p"][a]))
            d["o"].color = (1, 1, 1, k)
            place(d["o"], d["p"], d["q"], d["s"] * 1.6 if k > 0.01 else 0.0001)


class Birds(Effect):
    meshes = ["bird"]
    sec = 6.0
    warm = 0.0

    def build(self):
        new_scene(sky=(0.5, 0.68, 0.92), sky_str=1.0)
        c_plane("_ground", (0, 0, 0), 200, 200, (0.42, 0.58, 0.3))
        self.house = c_house((0, 6), 9, 6, 3.4, (0.9, 0.86, 0.76), (0.5, 0.26, 0.2), rh=2.0, over=0.5)
        c_house((-12, 10), 7, 6, 3.0, (0.86, 0.82, 0.7), (0.3, 0.42, 0.55))
        c_tree((10, 9), (0.36, 0.6, 0.24), 4.2, 2.4, 2)
        c_figure((1.5, -1.0))
        rnd = random.Random(31)
        self.rnd = rnd
        m = mat_obj("PV_bird", 0.8)
        base = TEMPL["bird"].data
        self.base = [(v.co.copy(), bird_uv2(v.co)[0], 1 if v.co.x > 0 else -1) for v in base.vertices]
        (ax, ay, az), (bx, by, bz) = self.house["ridge"]
        self.perch = []
        for i in range(8):
            x = ax + 0.8 + i * (bx - ax - 1.6) / 7 + rnd.uniform(-0.15, 0.15)
            o = own_mesh_inst("bird", pick_col(rnd, [(0.18, 0.18, 0.2), (0.3, 0.26, 0.22), (0.42, 0.42, 0.45)]), [m])
            self.perch.append({"o": o, "p": Vector((x, ay, az + 0.06)), "yaw": rnd.uniform(-0.6, 0.6) + (math.pi if rnd.random() < 0.3 else 0),
                               "t0": 1.0 + i * 0.12 + rnd.uniform(0, 0.25), "v": None, "fp": rnd.uniform(0, TAU)})
        self.perch.sort(key=lambda b: b["t0"])
        self.flock = []
        for i in range(16):
            o = own_mesh_inst("bird", pick_col(rnd, [(0.15, 0.15, 0.17), (0.22, 0.22, 0.24)]), [m])
            self.flock.append({"o": o, "off": Vector((rnd.uniform(-4, 4), rnd.uniform(-4, 4), rnd.uniform(-1.5, 1.5))), "fp": rnd.uniform(0, TAU),
                               "gp": rnd.uniform(0, 2.0), "ph": [rnd.uniform(0, TAU) for _ in range(3)]})
        camera((-2.0, -8.0, 1.6), (0.5, 6.0, 7.0), 22)

    def wings(self, o, ang):
        co = []
        for v, w, s in self.base:
            if w <= 0:
                co += [v.x, v.y, v.z]
                continue
            a = ang * (0.75 + 0.5 * w)
            dx = abs(v.x) - 0.026
            co += [s * (0.026 + dx * math.cos(a)), v.y, v.z + dx * math.sin(a)]
        o.data.vertices.foreach_set("co", co)
        o.data.update()

    def step(self, t, dt):
        for b in self.perch:
            if t < b["t0"]:
                self.wings(b["o"], -1.25)
                hop = 0.02 * max(0, math.sin(t * 5 + b["fp"])) if (t * 0.7 + b["fp"]) % 3 < 0.4 else 0
                place(b["o"], b["p"] + Vector((0, 0, hop)), Matrix.Rotation(b["yaw"], 3, 'Z') @ Matrix.Rotation(0.25, 3, 'X'), 1.0)
                continue
            if b["v"] is None:
                hd = Vector((0.35, 1.0, 0)).normalized() if b["p"].x > 0 else Vector((-0.35, 1.0, 0)).normalized()
                b["v"] = hd * 2.0 + Vector((0, 0, 2.5))
                b["hd"] = hd
            ta = t - b["t0"]
            b["v"] += (b["hd"] * 6.0 + Vector((0, 0, 3.5)) - b["v"]) * min(1, 1.5 * dt)
            b["p"] += b["v"] * dt
            self.wings(b["o"], 0.95 * math.sin(TAU * 7.0 * ta + b["fp"]))
            fwd = b["v"].normalized()
            q = Vector((0, 1, 0)).rotation_difference(fwd)
            place(b["o"], b["p"], q, 1.0)
        # sürü: kameranın üstünde geniş döngü
        for i, b in enumerate(self.flock):
            om = 0.32
            ang = -0.9 + om * t
            C = Vector((0, 34, 0)); R = 26.0
            pc = C + Vector((R * math.cos(ang), R * math.sin(ang) * 0.6, 22 + 2 * math.sin(ang * 2)))
            ph = b["ph"]
            jit = Vector((math.sin(t * 0.9 + ph[0]), math.sin(t * 0.7 + ph[1]), 0.5 * math.sin(t * 1.1 + ph[2])))
            p = pc + b["off"] + jit
            tang = Vector((-math.sin(ang), math.cos(ang) * 0.6, 0)).normalized()
            cyc = (t + b["gp"]) % 2.0
            flap = cyc < 1.2
            self.wings(b["o"], 0.9 * math.sin(TAU * 4.5 * t + b["fp"]) if flap else 0.18)
            q = Vector((0, 1, 0)).rotation_difference(tang)
            bank = Quaternion(tang, math.radians(20))
            place(b["o"], p, bank @ q, 1.0)


class Butterflies(Effect):
    meshes = ["butterfly"]
    warm = 2.0

    def build(self):
        new_scene()
        c_plane("_ground", (0, 0, 0), 120, 120, (0.42, 0.6, 0.3))
        c_plane("_bed", (0, 2.5, 0.015), 6.5, 4.0, (0.36, 0.26, 0.18))
        rnd = random.Random(41)
        self.rnd = rnd
        self.flowers = []
        cols = [(0.95, 0.35, 0.45), (0.98, 0.85, 0.3), (0.95, 0.95, 0.95), (0.7, 0.45, 0.9), (0.98, 0.55, 0.2)]
        for i in range(46):
            x, y = rnd.uniform(-3.0, 3.0), 2.5 + rnd.uniform(-1.8, 1.8)
            h = rnd.uniform(0.35, 0.75)
            c_cone("_stem", (x, y, 0), 0.012, 0.008, h, (0.25, 0.45, 0.2), 5)
            c_ball("_bloom", (x, y, h), rnd.uniform(0.06, 0.1), rnd.choice(cols), (1, 1, 0.55), 1)
            self.flowers.append(Vector((x, y, h + 0.05)))
        c_house((0, 9), 9, 5, 3.4, (0.9, 0.86, 0.76), (0.55, 0.28, 0.2))
        c_figure((3.8, 1.0))
        mb = mat_obj("PV_flybody", 0.7, base=(0.1, 0.09, 0.08))
        mw = mat_obj("PV_flywing", 0.55)
        base = TEMPL["butterfly"].data
        self.base = [(v.co.copy(), fly_uv2(v.co)[0], 1 if v.co.x > 0 else -1) for v in base.vertices]
        self.b = []
        for i in range(8):
            o = own_mesh_inst("butterfly", pick_col(rnd, [(0.97, 0.95, 0.85), (0.96, 0.82, 0.22), (0.94, 0.54, 0.16), (0.62, 0.78, 0.94)]), [mb, mw])
            self.b.append({"o": o, "p": Vector((rnd.uniform(-2.5, 2.5), 2.5 + rnd.uniform(-1.5, 1.5), rnd.uniform(0.5, 1.4))),
                           "h": rnd.uniform(0, TAU), "sp": rnd.uniform(0.6, 1.3), "st": "fly", "tt": rnd.uniform(1, 4), "fp": rnd.uniform(0, TAU),
                           "target": None, "alt": rnd.uniform(0.5, 1.4)})
        camera((1.2, -0.9, 1.15), (0.2, 2.4, 0.65), 30)

    def wings(self, o, ang):
        co = []
        for v, w, s in self.base:
            if w <= 0:
                co += [v.x, v.y, v.z]
                continue
            dx = abs(v.x) - 0.002
            co += [s * (0.002 + dx * math.cos(ang)), v.y, v.z + dx * math.sin(ang)]
        o.data.vertices.foreach_set("co", co)
        o.data.update()

    def step(self, t, dt):
        r = self.rnd
        for b in self.b:
            if b["st"] == "perch":
                b["tt"] -= dt
                self.wings(b["o"], math.radians(45 + 40 * math.sin(TAU * 0.5 * t + b["fp"])))
                place(b["o"], b["p"], Matrix.Rotation(b["h"], 3, 'Z'), 1.0)
                if b["tt"] <= 0:
                    b["st"] = "fly"; b["tt"] = r.uniform(2, 5); b["p"].z += 0.05
                continue
            b["tt"] -= dt
            if b["target"] is None and b["tt"] <= 0:
                b["target"] = r.choice(self.flowers)
            if b["target"] is not None:
                d = b["target"] - b["p"]
                want = math.atan2(d.y, d.x)
                if d.length < 0.12:
                    b["st"] = "perch"; b["tt"] = r.uniform(1.5, 3.5); b["p"] = b["target"].copy(); b["target"] = None
                    continue
                b["alt"] = b["target"].z
            else:
                c = Vector((0, 2.5, 0)) - b["p"]
                c.z = 0
                want = math.atan2(c.y, c.x) if c.length > 3.0 else b["h"] + r.uniform(-1, 1) * 2.0 * dt * 10
            dh = (want - b["h"] + math.pi) % TAU - math.pi
            b["h"] += max(-2.0 * dt, min(2.0 * dt, dh)) + r.uniform(-1, 1) * 1.5 * dt
            ph = TAU * 7.0 * t + b["fp"]
            ang = math.radians(40 + 45 * math.sin(ph))
            self.wings(b["o"], ang)
            v = Vector((math.cos(b["h"]), math.sin(b["h"]), 0)) * b["sp"]
            v.z = 0.9 * (b["alt"] - b["p"].z) + 0.28 * math.cos(ph)   # her çırpış gövdeyi kaldırır
            b["p"] += v * dt
            b["p"].z = max(0.15, b["p"].z)
            place(b["o"], b["p"], Matrix.Rotation(b["h"] - math.pi / 2, 3, 'Z') @ Matrix.Rotation(0.25, 3, 'X'), 1.0)


class KumoCloud(Effect):
    meshes = []
    warm = 0.0

    def build(self):
        new_scene(sky=(0.55, 0.68, 0.86), sky_str=1.0, sun_rot=(45, 0, 30), sun_e=3.0, sun_col=(0.95, 0.97, 1.0))
        vol_settings(320, '8', 48)
        c_plane("_ground", (0, 60, -30), 600, 600, (0.4, 0.46, 0.4))
        c_box("_ledge", (0, -9, 11.5), (6, 8, 1.0), (0.55, 0.5, 0.46))
        c_figure((1.4, -7.0, 12.0))
        rnd = random.Random(51)
        for i in range(16):
            x = rnd.uniform(-90, 90); y = rnd.uniform(55, 200)
            h = rnd.uniform(45, 85); r = rnd.uniform(5, 11)
            c_cone("_spire", (x, y, -30), r, r * 0.22, h + 30, (0.6, 0.56, 0.5), 9, 0.18, i)
        c_cone("_spire_main", (6, 70, -30), 9, 3.5, 92, (0.6, 0.56, 0.5), 10, 0.12, 99)
        c_ball("_bulb", (6, 70, 64), 6.5, (0.35, 0.5, 0.75), (1, 1, 1.1))
        self.fog = fog_box("_cloud", (-200, 5, 0), (200, 260, 40), [
            {"z0": 18.0, "z1": 30.0, "soft": 3.5, "dens": 0.04, "scale": (1 / 40, 1 / 40, 1 / 9), "lo": 0.45, "hi": 0.68, "wind": (2.0, 0.4)}],
            (0.95, 0.96, 0.98), 0.35, emit=(0.8, 0.86, 0.95), emit_str=0.15)
        camera((-1.0, -12.5, 13.8), (4, 80, 20), 22)

    def step(self, t, dt):
        fog_step(self.fog, t)


class IwaDust(Effect):
    meshes = ["iwa_chip"]
    warm = 4.0
    WIND = Vector((1.0, 0.25, 0)).normalized()

    def build(self):
        new_scene(sky=(0.68, 0.7, 0.72), sky_str=0.9, sun_rot=(48, 0, 55), sun_e=3.2, sun_col=(1.0, 0.94, 0.86))
        vol_settings(120, '8', 32)
        c_plane("_ground", (0, 0, 0), 160, 160, (0.55, 0.48, 0.4))
        rnd = random.Random(61)
        for i in range(9):
            x = rnd.uniform(-14, 14); y = rnd.uniform(6, 24)
            c_cone("_rock", (x, y, -0.5), rnd.uniform(1.5, 4), rnd.uniform(0.4, 1.2), rnd.uniform(3, 12), (0.5, 0.44, 0.38), 7, 0.25, i)
        c_box("_cliff", (2, 14, 6), (16, 3, 12), (0.52, 0.45, 0.38))
        c_figure((0.4, 0.6))
        self.fog = fog_box("_dust", (-40, -10, -0.5), (40, 40, 3.0), [
            {"z0": -0.5, "z1": 2.0, "soft": 1.2, "dens": 0.07, "scale": (1 / 12, 1 / 12, 1 / 3), "lo": 0.4, "hi": 0.7, "wind": (1.2, 0.3)}],
            (0.72, 0.62, 0.52), 0.1, emit=(0.62, 0.54, 0.46), emit_str=0.25)
        self.rnd = rnd
        m = mat_obj("PV_iwachip", 0.95)
        cols = [(0.52, 0.44, 0.36), (0.43, 0.38, 0.33), (0.6, 0.54, 0.45)]
        self.ch = []
        for i in range(260):
            o = inst("iwa_chip", pick_col(rnd, cols), [m])
            self.ch.append({"o": o, "p": Vector((rnd.uniform(-10, 8), rnd.uniform(-3, 12), 0.0)), "vz": 0.0, "vx": 0.0,
                            "q": Quaternion((rnd.random(), rnd.random(), rnd.random()), rnd.uniform(0, 6)), "s": rnd.uniform(0.9, 2.4),
                            "spin": Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()})
        self.sus = []
        for i in range(140):
            o = inst("iwa_chip", pick_col(rnd, cols), [m])
            self.sus.append({"o": o, "p": Vector((rnd.uniform(-10, 8), rnd.uniform(-3, 12), rnd.uniform(0.3, 2.0))), "s": rnd.uniform(0.4, 0.7),
                             "q": Quaternion((rnd.random(), rnd.random(), rnd.random()), rnd.uniform(0, 6))})
        camera((-0.6, -3.6, 0.9), (0.8, 4.0, 0.5), 28)

    def gust(self, t, x):
        # hamle cephesi rüzgârla ilerler: kısa yoğun hamleler + sakin aralar
        ph = t * 0.55 - x * 0.08
        g = max(0.0, math.sin(ph * TAU / 3.2)) ** 3
        return g

    def step(self, t, dt):
        fog_step(self.fog, t)
        r = self.rnd
        W = self.WIND
        for c in self.ch:
            g = self.gust(t, c["p"].x)
            if c["p"].z <= 0.0 and c["vz"] <= 0:
                c["p"].z = 0.0
                c["vx"] *= math.exp(-5 * dt)
                if g > 0.35 and r.random() < 2.5 * g * dt:
                    c["vz"] = r.uniform(0.6, 2.6) * g
                    c["vx"] = r.uniform(2.0, 4.5) * g
            else:
                c["vz"] -= 9.8 * dt
                c["q"] = Quaternion(c["spin"], 8 * dt) @ c["q"]
            c["p"] += W * c["vx"] * dt
            c["p"].z = max(0.0, c["p"].z + c["vz"] * dt)
            if c["p"].x > 10:
                c["p"].x -= 20
            place(c["o"], c["p"] + Vector((0, 0, 0.004 * c["s"])), c["q"], c["s"])
        for s in self.sus:
            g = self.gust(t, s["p"].x)
            s["p"] += (W * (0.3 + 1.2 * g) + Vector((0, 0, -0.05 + 0.25 * g * math.sin(t * 2 + s["p"].y)))) * dt
            if s["p"].x > 10:
                s["p"].x -= 20
            if s["p"].z < 0.1:
                s["p"].z = r.uniform(0.8, 2.0)
            place(s["o"], s["p"], s["q"], s["s"])


EFFECTS = {"leaf_fall": LeafFall, "konoha_leaf_swirl": LeafSwirl, "petal_fall": PetalFall, "sand_drift": SandDrift, "kiri_mist": KiriMist,
           "rain": Rain, "snow": Snow, "fireflies": Fireflies, "dust_motes": DustMotes, "birds_flock": Birds, "butterflies": Butterflies,
           "kumo_cloud_drift": KumoCloud, "iwa_dust": IwaDust}

ALL_MESHES = ["leaf_broad", "leaf_momiji", "leaf_ginkgo", "petal_sakura", "sand_ribbon", "sand_grain", "drip", "rain_streak", "rain_ring",
              "snow_clump", "snow_plate", "firefly", "dust_mote", "bird", "butterfly", "iwa_chip"]


# =====================================================================  çıktı
def write_card(name):
    os.makedirs(JDIR, exist_ok=True)
    c = dict(CARDS[name])
    c = {"effect": name, **c}
    if "meshes" in c:
        c["meshes"] = [dict(MESH_INFO.get(m, {"glb": "_tmp/assets/glb/atm_%s.glb" % m}), name=m) for m in c["meshes"]]
    c["preview"] = {"video": "Ekran görüntüleri/2026-12-14/assets/atm_%s.mp4" % name, "sheet": "Ekran görüntüleri/2026-12-14/assets/atm_%s.png" % name,
                    "builder": "plan/blender/atm_effects.py"}
    with open(os.path.join(JDIR, name + ".json"), "w", encoding="utf-8") as f:
        json.dump(c, f, ensure_ascii=False, indent=1)


def closeup(names, res):
    """Mesh yakın çekimi: şablonlar ~0.8 m'ye büyütülüp yan yana (sahneden uzakta)."""
    sc = bpy.context.scene
    base = Vector((5000, 0, 0))
    col = bpy.data.collections.new("closeup")
    sc.collection.children.link(col)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    bmesh.ops.scale(bm, vec=Vector((12, 12, 1)), verts=bm.verts)
    bmesh.ops.translate(bm, vec=base + Vector((0, 0, -0.45)), verts=bm.verts)
    me = bpy.data.meshes.new("_cu_floor"); bm.to_mesh(me); bm.free()
    me.materials.append(mat_scene("C_cufloor", (0.5, 0.52, 0.55)))
    fl = bpy.data.objects.new("_cu_floor", me); col.objects.link(fl)
    n = len(names)
    sp = 1.05
    for i, nm in enumerate(names):
        t = TEMPL[nm]
        o = bpy.data.objects.new("_cu_" + nm, t.data)
        col.objects.link(o)
        mx = max(t.dimensions) if max(t.dimensions) > 0 else 0.01
        k = 0.8 / mx
        x = (i - (n - 1) / 2) * sp
        o.matrix_world = Matrix.LocRotScale(base + Vector((x, 0, 0)), Matrix.Rotation(-0.5, 3, 'Z') @ Matrix.Rotation(0.6, 3, 'X'), Vector((k, k, k)))
    w = max(2.4, n * sp + 0.6)
    lens = 35
    dist = w / 2 / math.tan(math.atan(18 / lens)) * 1.05
    cd = bpy.data.cameras.new("cu"); cd.lens = lens
    co = bpy.data.objects.new("cu", cd); sc.collection.objects.link(co)
    co.location = base + Vector((0, -dist * 0.9, dist * 0.45))
    co.rotation_euler = (base - co.location).to_track_quat('-Z', 'Y').to_euler()
    old = sc.camera
    sc.camera = co
    li = bpy.data.lights.new("cu_key", 'AREA'); li.energy = 400; li.size = 3
    lo = bpy.data.objects.new("cu_key", li); sc.collection.objects.link(lo)
    lo.location = base + Vector((-1.5, -2.5, 3.0))
    lo.rotation_euler = (base - lo.location).to_track_quat('-Z', 'Y').to_euler()
    p = os.path.join(RTMP, "atm_cu.png")
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    sc.camera = old
    return p


def run(name, still, sec=None):
    K.reset()
    E = EFFECTS[name]()
    build_meshes(ALL_MESHES if name == "meshes" else E.meshes)
    E.build()
    write_card(name)
    sc = bpy.context.scene
    sec = sec or E.sec
    t = 0.0
    for i in range(int(E.warm * FPS)):
        E.step(t, DT)
        t += DT
    fdir = os.path.join(RTMP, "atm_" + name)
    os.makedirs(fdir, exist_ok=True)
    n = int(sec * FPS)
    still_at = int(n * 0.5)
    still_png = os.path.join(RTMP, "atm_%s_still.png" % name)
    for f in range(n):
        E.step(t, DT)
        t += DT
        if still and f != still_at:
            continue
        if f == still_at:
            sc.render.resolution_x, sc.render.resolution_y = 1280, 720
            sc.eevee.taa_render_samples = 16
            sc.render.filepath = still_png
            bpy.ops.render.render(write_still=True)
            if still:
                break
        sc.render.resolution_x, sc.render.resolution_y = 960, 540
        sc.eevee.taa_render_samples = 8
        sc.render.filepath = os.path.join(fdir, "%04d.png" % f)
        bpy.ops.render.render(write_still=True)
    names = sorted(set(E.meshes))
    if names:
        cu = closeup(names, (1280, 720))
        K._sheet([still_png, cu], os.path.join(SHOT, "atm_%s.png" % name))
    else:
        import shutil
        shutil.copy(still_png, os.path.join(SHOT, "atm_%s.png" % name))
    if not still:
        mp4 = os.path.join(SHOT, "atm_%s.mp4" % name)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(fdir, "%04d.png"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", mp4], check=False)
        print("ATM_VIDEO", mp4)
    print("ATM_OK", name, "meshes=%s" % {k: MESH_INFO[k]["tris"] for k in MESH_INFO})


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    name = argv[0] if argv else "meshes"
    still = "--still" in argv
    sec = float(argv[argv.index("--sec") + 1]) if "--sec" in argv else None
    if name == "meshes":
        K.reset()
        build_meshes(ALL_MESHES)
        os.makedirs(JDIR, exist_ok=True)
        with open(os.path.join(JDIR, "_meshes.json"), "w", encoding="utf-8") as f:
            json.dump(MESH_INFO, f, ensure_ascii=False, indent=1)
        for k in CARDS:
            if k == "ember_lantern":
                with open(os.path.join(JDIR, k + ".json"), "w", encoding="utf-8") as f:
                    json.dump({"effect": k, **CARDS[k]}, f, ensure_ascii=False, indent=1)
        return
    run(name, still, sec)


main()
