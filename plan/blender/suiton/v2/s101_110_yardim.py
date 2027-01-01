# Suiton v2 kart 101-110 yardımcıları (Suiton rehberi 2026-12-22). Yalnız şekil kurma araçları; her tekniğin şekli kendi betiğinde.
# Köşe rengi (Suiton ortak.gd): R = kökten uca esneme (dalga / salınım), G = köpük (>=0.6 kesik beyaz; yalnız kırılan kenar),
# B = faz, A = çözülme sırası (düşük A önce kaybolur). UV.x = akış yönü.
# Eksen: Blender +Y = ileri (Godot -Z), +Z = yukarı.
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import *          # basla, nesne, disa_aktar, KOK, PALET
import bpy
from mathutils import Vector, Matrix, noise


class YA:
    """Köşe başına R G B A + UV taşıyan kurucu"""
    def __init__(s):
        s.V, s.F, s.R, s.G, s.B, s.A, s.UV = [], [], [], [], [], [], []

    def n(s, p, r=0.0, g=0.0, b=0.5, a=1.0, uv=(0, 0)):
        s.V.append(Vector(p)); s.R.append(r); s.G.append(g); s.B.append(b); s.A.append(a); s.UV.append(tuple(uv))
        return len(s.V) - 1

    def ekle(s, o):
        k = len(s.V)
        s.V += [Vector(v) for v in o.V]; s.R += o.R; s.G += o.G; s.B += o.B; s.A += o.A; s.UV += o.UV
        s.F += [tuple(i + k for i in f) for f in o.F]
        return s

    def kur(s, ad, sert=False):
        ob = nesne(ad, s.V, s.F, s.R, s.G, s.B, s.UV, A=s.A)
        if sert:
            ob["sert"] = 1
        return ob

    def donustur(s, olc=(1, 1, 1), don=(0, 0, 0), kay=(0, 0, 0)):
        R = (Matrix.Rotation(math.radians(don[2]), 3, 'Z') @ Matrix.Rotation(math.radians(don[1]), 3, 'Y')
             @ Matrix.Rotation(math.radians(don[0]), 3, 'X'))
        for i, v in enumerate(s.V):
            s.V[i] = R @ Vector((v.x * olc[0], v.y * olc[1], v.z * olc[2])) + Vector(kay)
        if olc[0] * olc[1] * olc[2] < 0:
            s.F = [tuple(reversed(f)) for f in s.F]
        return s

    def ucgen(s):
        return sum(len(f) - 2 for f in s.F)


def yuzey(fn, nu, nv, kapali_v=False, kapali_u=False):
    """Parametrik yüzey: fn(u, v) -> (konum, r, g, b, a). u = akış (UV.x), v = çevre / en."""
    y = YA()
    mu = nu if kapali_u else nu + 1
    mv = nv if kapali_v else nv + 1
    idx = []
    for i in range(mu):
        u = i / nu
        sat = []
        for j in range(mv):
            v = j / nv
            p, r, g, b, a = fn(u, v)
            sat.append(y.n(p, r, g, b, a, (u, v)))
        idx.append(sat)
    for i in range(nu):
        i2 = (i + 1) % mu
        for j in range(nv):
            j2 = (j + 1) % mv
            y.F.append((idx[i][j], idx[i2][j], idx[i2][j2], idx[i][j2]))
    return y


def cubuk(yol, yaricap, m=8, foam=lambda u, a: 0.0, alfa=lambda u: 1.0, b=0.5, bas=1.0, uc=True):
    """Eğri boyunca kesitli gövde (yaricap(u) -> (rx, ry)); paralel taşıma çerçevesi. foam(u, açı) köpük."""
    y = YA()
    n = len(yol)
    t0 = (yol[1] - yol[0]).normalized()
    ref = Vector((0, 0, 1)) if abs(t0.z) < 0.9 else Vector((1, 0, 0))
    nr = (ref - t0 * ref.dot(t0)).normalized()
    hal = []
    for i in range(n):
        u = i / (n - 1)
        t = (yol[min(i + 1, n - 1)] - yol[max(i - 1, 0)]).normalized()
        nr = (nr - t * nr.dot(t)).normalized()
        bn = t.cross(nr).normalized()
        rx, ry = yaricap(u)
        hk = []
        for j in range(m):
            a = j / m * math.tau
            p = yol[i] + nr * math.cos(a) * rx + bn * math.sin(a) * ry * bas
            hk.append(y.n(p, u, foam(u, a), b, alfa(u), (u, j / m)))
        hal.append(hk)
    for i in range(n - 1):
        for j in range(m):
            y.F.append((hal[i][j], hal[i][(j + 1) % m], hal[i + 1][(j + 1) % m], hal[i + 1][j]))
    if uc:
        e = y.n(yol[-1] + (yol[-1] - yol[-2]) * 0.5, 1.0, foam(1.0, 0), b, alfa(1.0), (1.0, 0.5))
        for j in range(m):
            y.F.append((hal[-1][j], hal[-1][(j + 1) % m], e))
        s0 = y.n(yol[0] - (yol[1] - yol[0]) * 0.3, 0.0, foam(0.0, 0), b, alfa(0.0), (0.0, 0.5))
        for j in range(m):
            y.F.append((hal[0][(j + 1) % m], hal[0][j], s0))
    return y


def dondur_profil(profil, m=24, foam=lambda u, a: 0.0, alfa=lambda u, a: 1.0, b=0.5, burgu=0.0, kapa=False):
    """Profil (r, z) noktalarını Z ekseni çevresinde döndürür (u = profil boyunca 0..1 = UV.x). burgu: u boyunca açı kayması."""
    def fn(u, v):
        k = u * (len(profil) - 1)
        i = min(int(k), len(profil) - 2)
        t = k - i
        r = profil[i][0] * (1 - t) + profil[i + 1][0] * t
        z = profil[i][1] * (1 - t) + profil[i + 1][1] * t
        a = v * math.tau + burgu * u
        return (Vector((math.cos(a) * r, math.sin(a) * r, z)), u, foam(u, a), b, alfa(u, a))
    y = yuzey(fn, (len(profil) - 1) * 3, m, kapali_v=True)
    return y


def gn(p, s=1.0, e=0.0):
    return noise.noise(Vector(p) * s + Vector((e * 7.1, e * 3.3, e * 1.7)))


def islak_doku(S, tohum, uzun=1.0, ton=(0.16, 0.2, 0.18), alfa=0.55):
    """Islak leke dokusu (koyulaşan toprak): düzensiz sınır, iki keskin ton, kenarda kopuk damlalar. Renk koyu, alfa sabit (kesik)."""
    px = [0.0] * (S * S * 4)
    for yy in range(S):
        for xx in range(S):
            x = xx / S * 2 - 1
            z = (yy / S * 2 - 1) / uzun
            r = math.hypot(x, z)
            a = math.atan2(z, x)
            sinir = 0.7 + 0.15 * noise.noise(Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, tohum))) + 0.06 * math.sin(a * 6 + tohum)
            n2 = noise.noise(Vector((x * 6, z * 6, 2.3 + tohum)))
            i = (yy * S + xx) * 4
            if r < sinir + 0.04 * n2:
                k = r / sinir
                c = 0.75 if k < 0.6 + 0.15 * n2 else 1.0
                px[i:i + 4] = [ton[0] * c, ton[1] * c, ton[2] * c, alfa if k < 0.85 else alfa * 0.8]
            elif r < sinir + 0.16 and n2 > 0.25:
                px[i:i + 4] = [ton[0], ton[1], ton[2], alfa * 0.7]
    return (S, px)


def _hx(h):
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


def goster(id_, aile="sG", acilar=None, renkler=None, gizle=None):
    """Oyundaki su gölgelendiricisinin kaba eşi: ışığa göre 3 keskin bant (Shader to RGB) + G >= 0.6 köpük. Kamera dönmez."""
    renkler = renkler or {}
    gizle = gizle or []
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH':
            continue
        if ob.name in gizle:
            ob.hide_render = True
            continue
        pal = PALET[renkler.get(ob.name, aile)] if isinstance(renkler.get(ob.name, aile), str) else renkler[ob.name]
        mat = bpy.data.materials.new("m_" + ob.name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        L = nt.links.new
        df = nt.nodes.new("ShaderNodeBsdfDiffuse"); df.inputs["Color"].default_value = (1, 1, 1, 1)
        s2r = nt.nodes.new("ShaderNodeShaderToRGB"); L(df.outputs[0], s2r.inputs[0])
        bw = nt.nodes.new("ShaderNodeRGBToBW"); L(s2r.outputs[0], bw.inputs[0])
        cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
        el = cr.color_ramp.elements
        el[0].position = 0.0; el[0].color = (*_hx(pal[2]), 1)
        el[1].position = 0.18; el[1].color = (*_hx(pal[1]), 1)
        e3 = el.new(0.75); e3.color = (*_hx(pal[0]), 1)
        L(bw.outputs[0], cr.inputs[0])
        at = nt.nodes.new("ShaderNodeVertexColor"); at.layer_name = "Col"
        sp = nt.nodes.new("ShaderNodeSeparateColor"); L(at.outputs["Color"], sp.inputs[0])
        gt = nt.nodes.new("ShaderNodeMath"); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.6; L(sp.outputs[1], gt.inputs[0])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'
        L(gt.outputs[0], mx.inputs[0]); L(cr.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (1, 1, 1, 1)
        em = nt.nodes.new("ShaderNodeEmission"); L(mx.outputs[2], em.inputs["Color"])
        out = nt.nodes.new("ShaderNodeOutputMaterial"); L(em.outputs[0], out.inputs[0])
        ob.data.materials.clear()
        ob.data.materials.append(mat)
    sc = bpy.context.scene
    sun = bpy.data.objects.new("gunes", bpy.data.lights.new("gunes", 'SUN'))
    sun.data.energy = 1.6
    sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))
    sc.collection.objects.link(sun)
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 1200, 700
    sc.eevee.taa_render_samples = 16
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.33, 0.36, 0.33)
    sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'
    kl = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    cikan = []
    for ad, loc, hedef, olcek in acilar:
        cam.location = loc
        d = Vector(hedef) - Vector(loc)
        cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc.render.filepath)
    print("ONIZLEME", cikan)
