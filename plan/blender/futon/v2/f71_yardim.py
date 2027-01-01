# Fūton v2 kart 071-078 yardımcıları (yalnız geometri aracı + önizleme; her tekniğin şekli kendi betiğinde kurulur).
# Köşe rengi (futon_v2/ortak.gd akım gölgelendiricisi): R = kökten uca (0 kök, 1 uç; uca doğru incelir, yuru ile açılır),
# G = kenar / parlaklık, B = faz (kütle gölgelendiricisinde ton), A = çözülme. UV: u = şerit boyunca (kesik çizgi akışı), v = enine 0..1.
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
import bpy
from mathutils import Vector, Matrix, noise
from v2_kit import Yap, nesne, KOK
import os


def serit(pts, gen, nrm, kama=0.25, g=lambda u: 0.5, b=0.5, uv_boy=1.0, r=lambda u: u, a=None, kesit=3):
    """Eğri boyunca kama kesitli şerit (rüzgâr lifi / bıçak). pts: Vector listesi; gen(u) = yarı genişlik;
    nrm(i, u, t) = şeridin düzlem normali (kama sırtı bu yöne kalkar); kesit 5 köşe: kenar - yan - sırt - yan - kenar."""
    y = Yap()
    n = len(pts)
    satir = []
    for i in range(n):
        u = i / (n - 1)
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        nn = nrm(i, u, t)
        yan = t.cross(nn).normalized()
        nn = yan.cross(t).normalized()
        w = gen(u)
        sat = []
        ks = ((-1.0, 0.0), (0.0, 1.0), (1.0, 0.0)) if kesit == 3 else ((-1.0, 0.0), (-0.5, 0.75), (0.0, 1.0), (0.5, 0.75), (1.0, 0.0))
        for j, (s, h) in enumerate(ks):
            p = pts[i] + yan * (s * w) + nn * (h * kama * w)
            v = (s + 1.0) * 0.5
            sat.append(y.nokta(p, r(u), g(u), b, (u * uv_boy, v)))
        satir.append(sat)
    for i in range(n - 1):
        for j in range(len(satir[i]) - 1):
            y.F.append((satir[i][j], satir[i][j + 1], satir[i + 1][j + 1], satir[i + 1][j]))
    if a is not None:
        y.A = a
    return y


def kure(r0, n_lat=16, n_lon=28, sekil=None, rfn=None, bfn=None, gfn=None, olc=(1, 1, 1)):
    """Kütle (gölgelendirici ton bantları B ile döner): sekil(p_birim) -> yarıçap çarpanı; rfn/bfn/gfn(p_birim) -> kanal"""
    y = Yap()
    idx = []
    for i in range(n_lat + 1):
        th = math.pi * i / n_lat
        sat = []
        for j in range(n_lon):
            ph = math.tau * j / n_lon
            d = Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
            k = sekil(d) if sekil else 1.0
            p = Vector((d.x * olc[0], d.y * olc[1], d.z * olc[2])) * r0 * k
            sat.append(y.nokta(p, rfn(d) if rfn else 0.1, gfn(d) if gfn else 0.5, bfn(d) if bfn else 0.6, (j / n_lon, i / n_lat)))
            if i == 0 or i == n_lat:
                break
        idx.append(sat)
    for j in range(n_lon):
        y.F.append((idx[0][0], idx[1][(j + 1) % n_lon], idx[1][j]))
        y.F.append((idx[n_lat][0], idx[n_lat - 1][j], idx[n_lat - 1][(j + 1) % n_lon]))
    for i in range(1, n_lat - 1):
        for j in range(n_lon):
            y.F.append((idx[i][j], idx[i][(j + 1) % n_lon], idx[i + 1][(j + 1) % n_lon], idx[i + 1][j]))
    return y


def birlestir(*ys):
    z = Yap()
    A = []
    for y in ys:
        z.ekle(y)
        A += getattr(y, "A", None) or [1.0] * len(y.V)
    z.A = A
    return z


def kur(y, ad, sert=False):
    ob = nesne(ad, y.V, y.F, y.R, y.G, y.B, y.UV, getattr(y, "A", None))
    if sert:
        ob["sert"] = 1
    return ob


def don(y, eksen, aci, merkez=(0, 0, 0)):
    M = Matrix.Rotation(aci, 3, eksen)
    m = Vector(merkez)
    y.V = [M @ (v - m) + m for v in y.V]
    return y


def tasi(y, d):
    d = Vector(d)
    y.V = [v + d for v in y.V]
    return y


def olcekle(y, s):
    s = Vector(s) if not isinstance(s, (int, float)) else Vector((s, s, s))
    y.V = [Vector((v.x * s.x, v.y * s.y, v.z * s.z)) for v in y.V]
    return y


def egri_ara(pts, n):
    """Catmull-Rom ile n noktaya yumuşat"""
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


PAL = {
    "R": ["E0FCFF", "65CCED", "236AA3"], "H": ["E8FAFA", "B4D7DB", "658993"], "V": ["DBF4F1", "94C3C4", "4D727F"],
    "T": ["E8FFFC", "7FE3E0", "1F7A8C"], "KARA": ["5A5478", "2A2340", "171320"], "AK": ["FFFFFF", "E8ECF5", "7C7A90"],
    "MUR": ["7C88C0", "22264A", "0A0B14"],
}


def onizle(id_, acilar, renkler=None, varsayilan="R"):
    """Basit bantlı önizleme: B + G ile 3 ton (oyundaki akım / kütle gölgelendiricilerinin kaba eşi). Kamera rulo yapmaz."""
    def hx(h):
        return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))
    renkler = renkler or {}
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH':
            continue
        pal = PAL[renkler.get(ob.name, varsayilan)]
        mat = bpy.data.materials.new("m_" + ob.name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        L = nt.links.new
        at = nt.nodes.new("ShaderNodeVertexColor"); at.layer_name = "Col"
        sp = nt.nodes.new("ShaderNodeSeparateColor"); L(at.outputs["Color"], sp.inputs[0])
        m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY_ADD'; L(sp.outputs[1], m1.inputs[0]); m1.inputs[1].default_value = 0.45; L(sp.outputs[2], m1.inputs[2])
        cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
        el = cr.color_ramp.elements
        el[0].position = 0.0; el[0].color = (*hx(pal[2]), 1)
        el[1].position = 0.5; el[1].color = (*hx(pal[1]), 1)
        e3 = el.new(0.85); e3.color = (*hx(pal[0]), 1)
        L(m1.outputs[0], cr.inputs[0])
        em = nt.nodes.new("ShaderNodeEmission"); L(cr.outputs[0], em.inputs["Color"])
        out = nt.nodes.new("ShaderNodeOutputMaterial"); L(em.outputs[0], out.inputs[0])
        ob.data.materials.clear()
        ob.data.materials.append(mat)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 1200, 800
    sc.eevee.taa_render_samples = 16
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.16, 0.17, 0.2)
    sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'
    kl = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    for ad, loc, hedef, olcek in acilar:
        cam.location = loc
        d = (Vector(hedef) - Vector(loc)).normalized()
        up = Vector((0, 0, 1)) if abs(d.z) < 0.95 else Vector((0, 1, 0))
        z = -d
        x = up.cross(z).normalized()
        yv = z.cross(x)
        cam.rotation_euler = Matrix((x, yv, z)).transposed().to_euler()
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
    print("ONIZLEME tamam", id_)


def ust_on_capraz(merkez=(0, 0, 0), olcek=4.0, uz=10.0):
    m = Vector(merkez)
    return [("ust", tuple(m + Vector((0, -0.01, uz))), tuple(m), olcek),
            ("yan", tuple(m + Vector((0, -uz, 0.0))), tuple(m), olcek),
            ("capraz", tuple(m + Vector((-uz * 0.6, -uz * 0.6, uz * 0.45))), tuple(m), olcek)]
