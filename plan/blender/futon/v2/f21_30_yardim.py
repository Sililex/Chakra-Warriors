# Fūton v2 kart 021-030 yardımcıları (yalnız şerit / kesit kurma ve önizleme; her tekniğin ŞEKLİ kendi betiğinde).
# Eksen (v2_kit): Blender +Y = tekniğin önü (Godot -Z), +Z = yukarı. Köşe rengi (futon_v2/ortak.gd akım gölgelendiricisi):
# R = kökten uca (uçta incelir / söner), G = kenar yoğunluğu (1 = açık ön bant), B = faz, A = çözülme. UV.x = akış, UV.y = kesit 0..1.
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
import bpy, os
from mathutils import Vector, Matrix, noise
from v2_kit import Yap, KOK, PALET, nesne


def yumusak(pts, n):
    """Catmull-Rom: az anahtar noktadan n noktalık yumuşak eğri"""
    P = [Vector(p) for p in pts]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    seg = len(P) - 3
    for i in range(n):
        u = i / (n - 1) * seg
        k = min(int(u), seg - 1)
        t = u - k
        p0, p1, p2, p3 = P[k], P[k + 1], P[k + 2], P[k + 3]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return out


def serit(pts, gen, yan=None, r=None, g=0.6, b=None, kama=0.18, uv_boy=1.0, kapali=False):
    """Eğri boyunca kama kesitli şerit (3 sıra: kenar - sırt - kenar). gen(u) genişlik; yan(i, u, teğet) -> genişlik yönü
    (yoksa teğet x yukarı); r(u) -> R (yoksa u); g sabit ya da g(u); kama: sırtın kesit normali boyunca kabarması (oran)."""
    y = Yap()
    n = len(pts)
    b = random.random() if b is None else b
    L = [0.0]
    for i in range(1, n):
        L.append(L[-1] + (pts[i] - pts[i - 1]).length)
    if kapali:
        L.append(L[-1] + (pts[0] - pts[-1]).length)
    top = max(L[-1], 1e-6)
    sira = []
    for i in range(n):
        u = L[i] / top
        if kapali:
            t = (pts[(i + 1) % n] - pts[i - 1]).normalized()
        else:
            t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        if yan:
            s = Vector(yan(i, u, t))
        else:
            s = t.cross(Vector((0, 0, 1)))
            if s.length < 1e-4:
                s = t.cross(Vector((1, 0, 0)))
        s = (s - t * s.dot(t)).normalized()
        nr = t.cross(s).normalized()
        w = gen(u)
        rr = r(u) if r else u
        gg = g(u) if callable(g) else g
        ux = u * uv_boy
        a = y.nokta(pts[i] - s * w * 0.5, rr, gg, b, (ux, 0.0))
        m = y.nokta(pts[i] + nr * w * kama, rr, gg, b, (ux, 0.5))
        c = y.nokta(pts[i] + s * w * 0.5, rr, gg, b, (ux, 1.0))
        sira.append((a, m, c))
    son = n if kapali else n - 1
    for i in range(son):
        a0, m0, c0 = sira[i]
        a1, m1, c1 = sira[(i + 1) % n]
        y.F.append((a0, a1, m1, m0))
        y.F.append((m0, m1, c1, c0))
    return y


def yay(merkez, R_, a0, a1, n, eksen="z", yukseklik=None):
    """Çember yayı noktaları (eksen 'z': XY düzleminde, 'y': XZ, 'x': YZ). yukseklik(u) eksen boyunca kayma."""
    out = []
    for i in range(n):
        u = i / (n - 1)
        a = a0 + (a1 - a0) * u
        h = yukseklik(u) if yukseklik else 0.0
        if eksen == "z":
            p = Vector((math.cos(a) * R_, math.sin(a) * R_, h))
        elif eksen == "y":
            p = Vector((math.cos(a) * R_, h, math.sin(a) * R_))
        else:
            p = Vector((h, math.cos(a) * R_, math.sin(a) * R_))
        out.append(Vector(merkez) + p)
    return out


def tasi(y, olc=(1, 1, 1), don=(0, 0, 0), kay=(0, 0, 0)):
    R = (Matrix.Rotation(math.radians(don[2]), 3, 'Z') @ Matrix.Rotation(math.radians(don[1]), 3, 'Y')
         @ Matrix.Rotation(math.radians(don[0]), 3, 'X'))
    for i, v in enumerate(y.V):
        y.V[i] = R @ Vector((v.x * olc[0], v.y * olc[1], v.z * olc[2])) + Vector(kay)
    if olc[0] * olc[1] * olc[2] < 0:
        y.F = [tuple(reversed(f)) for f in y.F]
    return y


def kaya(ad, boy, tohum, bas=0.7, pah=0.22):
    """Temiz pahlı kaya / iri kum topağı: birkaç geniş düzlem (gürültülü düşük çokgen değil). Ad 'tas'/'kaya' ile başlar:
    disa_aktar bölmez; kenarlar pah kırma ile yumuşar."""
    random.seed(tohum)
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    ob = bpy.context.active_object
    ob.name = ad
    for v in ob.data.vertices:
        v.co.x *= boy * random.uniform(0.8, 1.2)
        v.co.y *= boy * random.uniform(0.8, 1.25)
        v.co.z *= boy * bas * random.uniform(0.85, 1.15)
    md = ob.modifiers.new("b", 'BEVEL')
    md.width = boy * pah
    md.segments = 2
    md.limit_method = 'NONE'
    bpy.ops.object.modifier_apply(modifier="b")
    for p in ob.data.polygons:
        p.use_smooth = False
    vc = ob.data.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
    for i, v in enumerate(ob.data.vertices):
        vc.data[i].color = (0.0, 0.0, 0.45 + 0.4 * max(0.0, v.co.z / (boy * bas)), 1.0)
    uvl = ob.data.uv_layers.new(name="UV")
    return ob


def onizle_f(id_, aile="fH", yerlesim=None, acilar=None, renkler=None, kati=()):
    """Oyundaki akım gölgelendiricisinin eşi: kesit bantları (koyu alt / ana / açık ön), uçta incelme (alfa kesme).
    kati: opak kütle nesneleri (kum topağı / kaya), B tonuna göre 3 bant."""
    def hx(h):
        return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))
    renkler = renkler or {}
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH':
            continue
        pal = renkler.get(ob.name, aile)
        pal = PALET[pal] if isinstance(pal, str) else pal
        mat = bpy.data.materials.new("m_" + ob.name)
        mat.use_nodes = True
        mat.blend_method = 'HASHED'
        nt = mat.node_tree
        nt.nodes.clear()
        L = nt.links.new
        N = nt.nodes.new
        at = N("ShaderNodeAttribute"); at.attribute_name = "Col"
        sp = N("ShaderNodeSeparateColor"); L(at.outputs["Color"], sp.inputs[0])
        out = N("ShaderNodeOutputMaterial")
        em = N("ShaderNodeEmission")
        if ob.name in kati or ob.name.startswith(("tas", "kaya", "sert_kum", "kum")):
            cr = N("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
            el = cr.color_ramp.elements
            el[0].position = 0.0; el[0].color = (*hx(pal[2]), 1)
            el[1].position = 0.5; el[1].color = (*hx(pal[1]), 1)
            e3 = el.new(0.75); e3.color = (*hx(pal[0]), 1)
            L(sp.outputs[2], cr.inputs[0]); L(cr.outputs[0], em.inputs["Color"]); L(em.outputs[0], out.inputs[0])
        else:
            uv = N("ShaderNodeUVMap")
            sx = N("ShaderNodeSeparateXYZ"); L(uv.outputs[0], sx.inputs[0])
            # m = 1 - |2v - 1|
            a1 = N("ShaderNodeMath"); a1.operation = 'MULTIPLY_ADD'; L(sx.outputs[1], a1.inputs[0]); a1.inputs[1].default_value = 2.0; a1.inputs[2].default_value = -1.0
            a2 = N("ShaderNodeMath"); a2.operation = 'ABSOLUTE'; L(a1.outputs[0], a2.inputs[0])
            m = N("ShaderNodeMath"); m.operation = 'SUBTRACT'; m.inputs[0].default_value = 1.0; L(a2.outputs[0], m.inputs[1])
            # renk: m > 0.25 ana, (G + 0.25) * m > 0.6 açık
            s1 = N("ShaderNodeMath"); s1.operation = 'GREATER_THAN'; L(m.outputs[0], s1.inputs[0]); s1.inputs[1].default_value = 0.25
            g1 = N("ShaderNodeMath"); g1.operation = 'ADD'; L(sp.outputs[1], g1.inputs[0]); g1.inputs[1].default_value = 0.25
            g2 = N("ShaderNodeMath"); g2.operation = 'MULTIPLY'; L(g1.outputs[0], g2.inputs[0]); L(m.outputs[0], g2.inputs[1])
            s2 = N("ShaderNodeMath"); s2.operation = 'GREATER_THAN'; L(g2.outputs[0], s2.inputs[0]); s2.inputs[1].default_value = 0.6
            mx1 = N("ShaderNodeMix"); mx1.data_type = 'RGBA'; L(s1.outputs[0], mx1.inputs[0]); mx1.inputs[6].default_value = (*hx(pal[2]), 1); mx1.inputs[7].default_value = (*hx(pal[1]), 1)
            mx2 = N("ShaderNodeMix"); mx2.data_type = 'RGBA'; L(s2.outputs[0], mx2.inputs[0]); L(mx1.outputs[2], mx2.inputs[6]); mx2.inputs[7].default_value = (*hx(pal[0]), 1)
            L(mx2.outputs[2], em.inputs["Color"])
            # alfa: m - 0.55 R + 0.05 > 0 (uca incelme)
            r1 = N("ShaderNodeMath"); r1.operation = 'MULTIPLY_ADD'; L(sp.outputs[0], r1.inputs[0]); r1.inputs[1].default_value = -0.55; r1.inputs[2].default_value = 0.05
            r2 = N("ShaderNodeMath"); r2.operation = 'ADD'; L(m.outputs[0], r2.inputs[0]); L(r1.outputs[0], r2.inputs[1])
            r3 = N("ShaderNodeMath"); r3.operation = 'GREATER_THAN'; L(r2.outputs[0], r3.inputs[0]); r3.inputs[1].default_value = 0.0
            tr = N("ShaderNodeBsdfTransparent")
            ms = N("ShaderNodeMixShader"); L(r3.outputs[0], ms.inputs[0]); L(tr.outputs[0], ms.inputs[1]); L(em.outputs[0], ms.inputs[2])
            L(ms.outputs[0], out.inputs[0])
        ob.data.materials.clear()
        ob.data.materials.append(mat)
    for ad, p in (yerlesim or {}).items():
        if ad in bpy.data.objects:
            bpy.data.objects[ad].location = p
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 1400, 700
    sc.eevee.taa_render_samples = 8
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.20, 0.22, 0.24)
    sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'
    kl = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    cikan = []
    for ad, loc, hedef, olcek in (acilar or [("ust", (0, 0, 14), (0, 0.01, 0), 10.0), ("yan", (12, 0, 1), (0, 0, 1), 8.0)]):
        cam.location = loc
        d = (Vector(hedef) - Vector(loc)).normalized()
        cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc.render.filepath)
    print("ONIZLEME", cikan)
