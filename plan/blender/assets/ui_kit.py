"""Arayüz parçaları (2026-12-15, kullanıcı: "arayüz Naruto'ya uygun, Blender'dan yap").
Kaynaklar refs/ui_tema: Kurbağa sözleşme parşömeni (yeşil gövde, kırmızı uç, altın halka), Storm Connections parşömeni,
patlayıcı mühür kâğıtları, alın koruyucu levhası, Bingo Kitabı.
Blender'da modellenip ortografik, saydam arka planlı, anime (2-3 ton) gölgeyle çizilir -> godot/assets/ui_bl/*.png
Kullanım: blender -b --python ui_kit.py"""
import bpy, math, os, bmesh
from mathutils import Vector

ROOT = r"D:\Naruto 3D Game"
OUT = os.path.join(ROOT, "godot", "assets", "ui_bl")
os.makedirs(OUT, exist_ok=True)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "Standard"
    sc.render.filter_size = 1.2
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.0
    return sc


def toon(name, base, shade=0.62, rim=0.0, spec=0.0):
    """anime gölge: diffuse -> shader to RGB -> sabit eşikli renk rampası (2 ton + isteğe bağlı parlak şerit)"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    dif = nt.nodes.new("ShaderNodeBsdfDiffuse")
    s2r = nt.nodes.new("ShaderNodeShaderToRGB")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(dif.outputs[0], s2r.inputs[0])
    nt.links.new(s2r.outputs[0], ramp.inputs[0])
    cr = ramp.color_ramp
    cr.interpolation = "CONSTANT"
    dark = tuple(c * shade for c in base[:3]) + (1,)
    cr.elements[0].color = dark
    cr.elements[1].position = 0.18
    cr.elements[1].color = tuple(base[:3]) + (1,)
    if spec > 0:
        e = cr.elements.new(0.62)
        e.color = tuple(min(1, c + spec) for c in base[:3]) + (1,)
    nt.links.new(ramp.outputs[0], em.inputs[0])
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def cam_ortho(sc, scale, loc, rot, res):
    c = bpy.data.cameras.new("c")
    c.type = "ORTHO"
    c.ortho_scale = scale
    o = bpy.data.objects.new("c", c)
    sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    sc.camera = o
    sc.render.resolution_x, sc.render.resolution_y = res
    return o


def sun(sc, rot):
    l = bpy.data.lights.new("s", "SUN")
    l.energy = 3.0
    o = bpy.data.objects.new("s", l)
    sc.collection.objects.link(o)
    o.rotation_euler = rot


def outline(obj, w=0.012):
    """mürekkep çizgisi: ters kabuk (solidify + arka yüz siyah)"""
    m = bpy.data.materials.new("ink")
    m.use_nodes = True
    m.use_backface_culling = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    m.node_tree.nodes.remove(bsdf)
    em = m.node_tree.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (0.05, 0.035, 0.03, 1)
    m.node_tree.links.new(em.outputs[0], m.node_tree.nodes["Material Output"].inputs[0])
    obj.data.materials.append(m)
    sd = obj.modifiers.new("ol", "SOLIDIFY")
    sd.thickness = w
    sd.offset = 1
    sd.use_flip_normals = True
    sd.material_offset = len(obj.data.materials) - 1


def render(sc, name):
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("UI", name)


# ---------------------------------------------------------------- parşömen sopası (yatay)
def roller():
    sc = reset()
    body = toon("body", (0.2, 0.42, 0.3), 0.6, spec=0.12)      # yeşil gövde (Kurbağa sözleşmesi)
    cap = toon("cap", (0.74, 0.2, 0.17), 0.6, spec=0.12)        # kırmızı uç
    gold = toon("gold", (0.92, 0.72, 0.3), 0.58, spec=0.2)
    parts = []
    def cyl(x0, x1, r, mat):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r, depth=x1 - x0, location=((x0 + x1) / 2, 0, 0), rotation=(0, math.pi / 2, 0))
        o = bpy.context.object
        o.data.materials.append(mat)
        bpy.ops.object.shade_smooth()
        outline(o, 0.008)
        parts.append(o)
    L = 2.0
    cyl(-L / 2 + 0.14, L / 2 - 0.14, 0.1, body)
    for s in (-1, 1):
        cyl(s * (L / 2 - 0.14) - 0.02 * (s > 0) , s * (L / 2 - 0.14) + 0.02 * (s < 0), 0.112, gold) if False else None
        a, b = sorted((s * (L / 2 - 0.16), s * (L / 2 - 0.12)))
        cyl(a, b, 0.114, gold)
        a, b = sorted((s * (L / 2 - 0.12), s * (L / 2)))
        cyl(a, b, 0.108, cap)
        a, b = sorted((s * (L / 2 - 0.01), s * (L / 2 + 0.015)))
        cyl(a, b, 0.07, gold)
    sun(sc, (math.radians(-35), 0, 0))
    cam_ortho(sc, 2.12, (0, -5, 0), (math.pi / 2, 0, 0), (1024, 128))
    render(sc, "scroll_roller")


# ---------------------------------------------------------------- shuriken (yükleme simgesi)
def shuriken():
    sc = reset()
    metal = toon("metal", (0.55, 0.57, 0.62), 0.55, spec=0.25)
    bm = bmesh.new()
    pts = []
    for i in range(8):
        a = i * math.pi / 4 + math.pi / 4
        r = 1.0 if i % 2 == 0 else 0.3
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r, 0)))
    # kanatlar biraz kıvrık: dış uç noktasından sonra iç noktayı döndür
    vs = [bm.verts.new(p) for p in pts]
    f = bm.faces.new(vs)
    bm.normal_update()
    me = bpy.data.meshes.new("sh")
    bm.to_mesh(me)
    o = bpy.data.objects.new("sh", me)
    sc.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    sd = o.modifiers.new("t", "SOLIDIFY")
    sd.thickness = 0.06
    bv = o.modifiers.new("b", "BEVEL")
    bv.width = 0.05
    bv.segments = 1
    bv.limit_method = "ANGLE"
    o.data.materials.append(metal)
    # orta delik
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.11, depth=0.5)
    h = bpy.context.object
    bo = o.modifiers.new("h", "BOOLEAN")
    bo.object = h
    bo.operation = "DIFFERENCE"
    h.hide_render = True
    outline(o, 0.03)
    sun(sc, (math.radians(30), math.radians(-25), 0))
    cam_ortho(sc, 2.2, (0, 0, 5), (0, 0, 0), (256, 256))
    render(sc, "shuriken")


# ---------------------------------------------------------------- alın koruyucu levhası (Konoha simgesi)
def hitai():
    sc = reset()
    metal = toon("plate", (0.72, 0.74, 0.78), 0.62, spec=0.2)
    ink = toon("eng", (0.32, 0.33, 0.37), 0.8)
    bpy.ops.mesh.primitive_cube_add(size=1)
    p = bpy.context.object
    p.scale = (1.6, 0.06, 0.62)
    bpy.ops.object.transform_apply(scale=True)
    bv = p.modifiers.new("b", "BEVEL")
    bv.width = 0.05
    bv.segments = 3
    p.data.materials.append(metal)
    outline(p, 0.015)
    # perçinler
    for x in (-0.68, 0.68):
        for z in (-0.2, 0.2):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.04, location=(x, -0.06, z))
            r = bpy.context.object
            r.data.materials.append(metal)
            bpy.ops.object.shade_smooth()
    # yaprak simgesi: sarmal + sivri uç (eğri), kazınmış koyu çizgi
    cu = bpy.data.curves.new("leaf", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.022
    sp = cu.splines.new("POLY")
    pts = []
    turns = 1.6
    n = 70
    for i in range(n + 1):
        t = i / n
        a = math.pi * 0.5 + t * turns * 2 * math.pi
        r = 0.02 + t * 0.2
        pts.append((math.cos(a) * r, -0.07, math.sin(a) * r))
    # sarmalın dışından aşağı-sağa sivri yaprak ucu
    last = pts[-1]
    pts += [(last[0] + 0.06, -0.07, last[2] - 0.06), (0.25, -0.07, -0.25), (0.05, -0.07, -0.2)]
    sp.points.add(len(pts) - 1)
    for i, q in enumerate(pts):
        sp.points[i].co = (q[0], q[1], q[2], 1)
    lo = bpy.data.objects.new("leaf", cu)
    sc.collection.objects.link(lo)
    lo.data.materials.append(ink)
    sun(sc, (math.radians(-60), math.radians(20), 0))
    cam_ortho(sc, 3.5, (0, -5, 0), (math.pi / 2, 0, 0), (640, 256))
    render(sc, "hitai_plate")


roller()
shuriken()
hitai()
print("UI_KIT_DONE")
