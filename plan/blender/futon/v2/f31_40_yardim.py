# Fūton v2 kart 031-040 yardımcıları: yalnız geometri kurma (şerit / kama kesit / halka) ve önizleme.
# Şekiller her tekniğin kendi betiğinde kurulur; burada hazır efekt yok.
# Eksen (v2_kit ile aynı): Blender +Y = tekniğin önü (Godot -Z), +Z = yukarı (Godot +Y).
# Fūton akım gölgelendiricisi (futon_v2/ortak.gd AKIM_SH): UV.x = kökten uca (kesik çizgi akışı), UV.y = şerit kesiti (0..1),
# köşe rengi R = kökten uca (yürüme / incelme), G = kenar yoğunluğu (açık çekirdek), B = faz, A = çözülme sırası.
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import *
import bpy
from mathutils import Vector, Matrix, noise


class YapA(Yap):
    """Yap + köşe alfası (A = çözülme sırası; düşük A önce erir)."""
    def __init__(s):
        super().__init__()
        s.A = []

    def nokta(s, p, r, g, b, uv, a=1.0):
        s.A.append(a)
        return super().nokta(p, r, g, b, uv)

    def ekle(s, o):
        s.A += getattr(o, "A", [1.0] * len(o.V))
        super().ekle(o)

    def kur(s, ad, sert=False):
        ob = nesne(ad, s.V, s.F, s.R, s.G, s.B, s.UV, A=s.A)
        if sert:
            ob["sert"] = 1
        return ob


def serit(pts, gen, yan, G=None, faz=None, A=None, kalin=0.0, nrm=None, u0=0.0, u1=1.0):
    """Eğri boyunca şerit. pts: Vector listesi; gen(u) yarı genişlik; yan(u, i) genişlik yönü (birim);
    G(u, v) kenar yoğunluğu; A(u) çözülme; kalin: orta sırt yüksekliği (kama kesit, nrm(u, i) yönünde).
    Kesit 3 sıra: v = 0, 0.5, 1 (UV.y). UV.x = u0..u1, R = u."""
    y = YapA()
    n = len(pts)
    faz = random.random() if faz is None else faz
    G = G or (lambda u, v: 0.0)
    A = A or (lambda u: 1.0)
    sira = []
    for i in range(n):
        u = i / (n - 1)
        w = gen(u)
        s_ = yan(u, i)
        h = []
        for v in (0.0, 0.5, 1.0):
            p = pts[i] + s_ * w * (v * 2 - 1)
            if v == 0.5 and kalin and nrm:
                p = p + nrm(u, i) * kalin * w
            h.append(y.nokta(p, u, G(u, v), faz, (u0 + (u1 - u0) * u, v), A(u)))
        sira.append(h)
    for i in range(n - 1):
        for j in range(2):
            y.F.append((sira[i][j], sira[i][j + 1], sira[i + 1][j + 1], sira[i + 1][j]))
    return y


def teget(pts, i):
    n = len(pts)
    return (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()


def yay_noktalari(r, a0, a1, n, z=0.0, merkez=(0, 0, 0), dalga=0.0, evre=0.0):
    """XY düzleminde yay (a açısı X'ten, saat tersine). dalga: yükseklik kıpırtısı"""
    c = Vector(merkez)
    out = []
    for i in range(n):
        u = i / (n - 1)
        a = a0 + (a1 - a0) * u
        out.append(c + Vector((math.cos(a) * r, math.sin(a) * r, z + dalga * math.sin(u * 7 + evre * 6))))
    return out


def catmull(pts, n):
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


def katı(ad, V, F, renk, sert=False):
    """Katı parça (yaprak, metal, kum topağı): köşe rengi = boya rengi (R,G,B 0..1), UV yok"""
    y = YapA()
    for i, p in enumerate(V):
        c = renk(i, p) if callable(renk) else renk
        y.nokta(p, c[0], c[1], c[2], (0.0, 0.0), 1.0)
    y.F = list(F)
    return y.kur(ad, sert)


# ------------------------------------------------------------------ önizleme (oyundaki akım gölgelendiricisinin kaba eşi)
def _hx(h):
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


def onizle2(id_, aile="fB", acilar=None, kati=(), yerlesim=None, renkler=None, zemin=True, cozunurluk=(1400, 800)):
    """aile: v2_kit PALET kodu (fH fB fV fR fS fD); kati: köşe rengi boya olan nesne adları (ışık alır).
    akım parçaları: UV.y kesitinden m = 1-|2v-1|; m<0.25 koyu kenar, G*m+0.25m>0.6 açık çekirdek, arası ana renk."""
    renkler = renkler or {}
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH':
            continue
        mat = bpy.data.materials.new("m_" + ob.name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        L = nt.links.new
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        at = nt.nodes.new("ShaderNodeVertexColor"); at.layer_name = "Col"
        if ob.name in kati or ob.get("kati"):
            bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
            L(at.outputs["Color"], bs.inputs["Base Color"])
            bs.inputs["Roughness"].default_value = 0.45
            if ob.get("metal"):
                bs.inputs["Metallic"].default_value = 0.85
            L(bs.outputs[0], out.inputs[0])
        else:
            pal = PALET[renkler.get(ob.name, aile)]
            uv = nt.nodes.new("ShaderNodeUVMap"); uv.uv_map = "UV"
            sp = nt.nodes.new("ShaderNodeSeparateXYZ"); L(uv.outputs["UV"], sp.inputs[0])
            sc = nt.nodes.new("ShaderNodeSeparateColor"); L(at.outputs["Color"], sc.inputs[0])
            a1 = nt.nodes.new("ShaderNodeMath"); a1.operation = 'MULTIPLY_ADD'; L(sp.outputs["Y"], a1.inputs[0]); a1.inputs[1].default_value = 2.0; a1.inputs[2].default_value = -1.0
            a2 = nt.nodes.new("ShaderNodeMath"); a2.operation = 'ABSOLUTE'; L(a1.outputs[0], a2.inputs[0])
            m = nt.nodes.new("ShaderNodeMath"); m.operation = 'SUBTRACT'; m.inputs[0].default_value = 1.0; L(a2.outputs[0], m.inputs[1])
            g = nt.nodes.new("ShaderNodeMath"); g.operation = 'ADD'; L(sc.outputs[1], g.inputs[0]); g.inputs[1].default_value = 0.25
            f = nt.nodes.new("ShaderNodeMath"); f.operation = 'MULTIPLY'; L(m.outputs[0], f.inputs[0]); L(g.outputs[0], f.inputs[1])
            cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
            el = cr.color_ramp.elements
            el[0].position = 0.0; el[0].color = (*_hx(pal[2]), 1)
            el[1].position = 0.0625; el[1].color = (*_hx(pal[1]), 1)
            e3 = el.new(0.6); e3.color = (*_hx(pal[0]), 1)
            L(f.outputs[0], cr.inputs[0])
            em = nt.nodes.new("ShaderNodeEmission"); L(cr.outputs[0], em.inputs["Color"])
            L(em.outputs[0], out.inputs[0])
        ob.data.materials.clear()
        ob.data.materials.append(mat)
    for ad, p in (yerlesim or {}).items():
        if ad in bpy.data.objects:
            bpy.data.objects[ad].location = p
    sc_ = bpy.context.scene
    if zemin:
        bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -0.02))
        zp = bpy.context.active_object
        zm = bpy.data.materials.new("zemin"); zm.use_nodes = True
        zm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.16, 0.15, 0.13, 1)
        zp.data.materials.append(zm)
    sun = bpy.data.objects.new("gunes", bpy.data.lights.new("gunes", 'SUN'))
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(50), math.radians(15), math.radians(30))
    sc_.collection.objects.link(sun)
    sc_.render.engine = 'BLENDER_EEVEE_NEXT'
    sc_.render.resolution_x, sc_.render.resolution_y = cozunurluk
    sc_.eevee.taa_render_samples = 16
    sc_.world = bpy.data.worlds.new("w"); sc_.world.color = (0.05, 0.06, 0.09)
    sc_.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc_.collection.objects.link(cam); sc_.camera = cam
    cam.data.type = 'ORTHO'
    kl = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    cikan = []
    for ad, loc, hedef, olcek in acilar:
        cam.location = loc
        d = Vector(hedef) - Vector(loc)
        if abs(d.normalized().z) > 0.98:   # tepeden: Y ileri ekranın üstü
            cam.rotation_euler = (0, 0, 0)
        else:
            cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = olcek
        sc_.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc_.render.filepath)
    print("ONIZLEME", cikan)
