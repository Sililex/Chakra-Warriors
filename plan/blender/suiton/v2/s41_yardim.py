# Suiton v2 kart 041-050 yardımcıları (Suiton rehberi 2026-12-22). Yalnız şekil kurma + su önizlemesi; her tekniğin şekli kendi betiğinde.
# Eksen: Blender +Y = önü (Godot -Z), +Z = yukarı. Köşe rengi: R kökten uca esneme, G köpük, B faz, A çözülme sırası (düşük önce gider).
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import *
import bpy, bmesh
from mathutils import Vector, noise


class Y(Yap):
    """A (çözülme) kanallı Yap"""
    def __init__(s):
        super().__init__()
        s.A = []

    def nokta(s, p, r, g, b, uv, a=1.0):
        s.A.append(a)
        return super().nokta(p, r, g, b, uv)

    def ekle(s, o):
        A = list(getattr(o, "A", [])) or [1.0] * len(o.V)
        super().ekle(o)
        s.A += A

    def kur(s, ad, kapali=False, sert=False):
        ob = nesne(ad, s.V, s.F, s.R, s.G, s.B, s.UV, s.A)
        if kapali:
            bm = bmesh.new()
            bm.from_mesh(ob.data)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(ob.data)
            bm.free()
            for p in ob.data.polygons:
                p.use_smooth = True
        if sert:
            ob["sert"] = 1
        return ob


def yuzey(fn, nu, nv, kutup=True, acik_v=False):
    """fn(u, v) -> (Vector, R, G, B, A). u ana eksen (kutup=True: u=0 ve 1 tek noktaya kapanır), v çevre [0,1).
    acik_v: v çevresi kapanmaz (şerit / perde)."""
    y = Y()
    halka = []
    aralik = range(1, nu) if kutup else range(0, nu + 1)
    nvv = nv + 1 if acik_v else nv
    for i in aralik:
        u = i / nu
        hk = []
        for j in range(nvv):
            v = j / nv
            p, r, g, b, a = fn(u, v)
            hk.append(y.nokta(p, r, g, b, (u, v), a))
        halka.append(hk)
    for i in range(len(halka) - 1):
        for j in range(nv):
            j2 = j + 1 if acik_v else (j + 1) % nv
            y.F.append((halka[i][j], halka[i][j2], halka[i + 1][j2], halka[i + 1][j]))
    if kutup and not acik_v:
        p, r, g, b, a = fn(0.0, 0.0)
        k0 = y.nokta(p, r, g, b, (0.0, 0.5), a)
        p, r, g, b, a = fn(1.0, 0.0)
        k1 = y.nokta(p, r, g, b, (1.0, 0.5), a)
        for j in range(nv):
            y.F.append((halka[0][(j + 1) % nv], halka[0][j], k0))
            y.F.append((halka[-1][j], halka[-1][(j + 1) % nv], k1))
    return y


def serit(yol, gen, kal=0.04, ton=0.5, g_fn=None, a_fn=None, yukari=Vector((0, 0, 1)), m=4):
    """Eğri boyunca yassı, kalınlığı olan şerit (perde / dil). gen(u) genişlik, g_fn(u, s) köpük, a_fn(u) çözülme. s: -1..1 kenar."""
    y = Y()
    n = len(yol)
    halka = []
    for i in range(n):
        u = i / (n - 1)
        t = (yol[min(i + 1, n - 1)] - yol[max(i - 1, 0)]).normalized()
        yan = t.cross(yukari)
        if yan.length < 1e-4:
            yan = t.cross(Vector((1, 0, 0)))
        yan.normalize()
        nr = yan.cross(t).normalized()
        w = gen(u)
        hk = []
        # kesit: yassı mercek (m*2 nokta)
        for j in range(m * 2):
            a = j / (m * 2) * math.tau
            s = math.cos(a)
            p = yol[i] + yan * s * w + nr * math.sin(a) * kal * (1 - u * 0.6) * (1 - abs(s) ** 3)
            g = g_fn(u, s) if g_fn else 0.0
            hk.append(y.nokta(p, u, g, ton, (u, j / (m * 2)), a_fn(u) if a_fn else 1.0 - 0.6 * u))
        halka.append(hk)
    M = m * 2
    for i in range(n - 1):
        for j in range(M):
            y.F.append((halka[i][j], halka[i][(j + 1) % M], halka[i + 1][(j + 1) % M], halka[i + 1][j]))
    return y


def hx(h):
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


SU_PAL = {
    "W": ["124667", "289BBF", "C3F4FA"], "D": ["143C60", "258BAA", "ADF4EF"], "J": ["126484", "40C5DE", "E1FFFF"],
    "B": ["5BAECC", "B9F4FF", "F2C7E0"], "K": ["425F73", "8BAFBF", "D9ECEE"], "Y": ["24586A", "5CA69C", "DAF7DA"],
    "R": ["511F39", "953954", "D88C93"], "G": ["085F55", "27BC8A", "C6FFDB"],
}


def onizle_su(id_, aile="W", yerlesim=None, acilar=None, renkler=None, kopuk_esik=0.6, dondur=None):
    """Oyundaki su gölgelendiricisinin kaba eşi: güneş ışığı → 3 keskin bant (koyu / ana / açık), G ≥ eşik → köpük rengi."""
    renkler = renkler or {}
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH' or "Col" not in ob.data.color_attributes:
            continue
        pal = SU_PAL[renkler.get(ob.name, aile)]
        mat = bpy.data.materials.new("m_" + ob.name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        L = nt.links.new
        df = nt.nodes.new("ShaderNodeBsdfDiffuse")
        s2r = nt.nodes.new("ShaderNodeShaderToRGB"); L(df.outputs[0], s2r.inputs[0])
        bw = nt.nodes.new("ShaderNodeRGBToBW"); L(s2r.outputs[0], bw.inputs[0])
        cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
        el = cr.color_ramp.elements
        el[0].position = 0.0; el[0].color = (*hx(pal[0]), 1)
        el[1].position = 0.12; el[1].color = (*hx(pal[1]), 1)
        e3 = el.new(0.55); e3.color = tuple(0.55 * a + 0.45 * b for a, b in zip(hx(pal[1]), hx(pal[2]))) + (1,)
        L(bw.outputs[0], cr.inputs[0])
        at = nt.nodes.new("ShaderNodeVertexColor"); at.layer_name = "Col"
        sp = nt.nodes.new("ShaderNodeSeparateColor"); L(at.outputs["Color"], sp.inputs[0])
        gt = nt.nodes.new("ShaderNodeMath"); gt.operation = 'GREATER_THAN'; L(sp.outputs[1], gt.inputs[0]); gt.inputs[1].default_value = kopuk_esik
        mx = nt.nodes.new("ShaderNodeMixRGB")
        L(gt.outputs[0], mx.inputs["Fac"]); L(cr.outputs[0], mx.inputs["Color1"]); mx.inputs["Color2"].default_value = (*hx(pal[2]), 1)
        em = nt.nodes.new("ShaderNodeEmission"); L(mx.outputs["Color"], em.inputs["Color"])
        out = nt.nodes.new("ShaderNodeOutputMaterial"); L(em.outputs[0], out.inputs[0])
        ob.data.materials.clear()
        ob.data.materials.append(mat)
    for ad, p in (yerlesim or {}).items():
        if ad in bpy.data.objects:
            bpy.data.objects[ad].location = p
    for ad, r in (dondur or {}).items():
        if ad in bpy.data.objects:
            bpy.data.objects[ad].rotation_euler = r
    sc = bpy.context.scene
    gun = bpy.data.objects.new("gunes", bpy.data.lights.new("gunes", 'SUN'))
    gun.data.energy = 3.0
    gun.rotation_euler = (math.radians(40), math.radians(20), math.radians(30))
    sc.collection.objects.link(gun)
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 1600, 800
    sc.render.film_transparent = False
    sc.eevee.taa_render_samples = 16
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.16, 0.15, 0.13)
    sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'
    kl = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    cikan = []
    for ad, loc, hedef, olcek in (acilar or [("capraz", (-6, 6, 4), (0, 0, 0.5), 8.0)]):
        cam.location = loc
        cam.rotation_euler = (Vector(hedef) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc.render.filepath)
    print("ONIZLEME", cikan)
