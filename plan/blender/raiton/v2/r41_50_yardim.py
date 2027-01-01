# Raiton v2 kart 041-050 Blender yardımcıları (yalnız yapı taşı + önizleme; her tekniğin şekli kendi betiğinde kurulur).
# Eksen: Blender +Y = tekniğin önü (Godot -Z), +Z = yukarı (Godot +Y).
# Köşe rengi (raiton_v2/ortak.gd simsek): R = kökten uca, G = dal yoğunluğu (1 ana omurga, 0 ince lif), B = faz, A = çözülme sırası.
# Kanal kesiti: iki yüzlü, birbirine dik iki dar şerit (X kesit) — yandan bakınca kaybolmaz; UV.y şerit boyunca 0..1 (kesit).
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
import bpy
from mathutils import Vector, Matrix, noise
from v2_kit import nesne, KOK, basla, disa_aktar


class Y:
    """Yap + çözülme (A) kanalı"""
    def __init__(s):
        s.V, s.F, s.R, s.G, s.B, s.A, s.UV = [], [], [], [], [], [], []

    def nokta(s, p, r, g, b, uv, a=1.0):
        s.V.append(Vector(p)); s.R.append(r); s.G.append(g); s.B.append(b); s.UV.append(tuple(uv)); s.A.append(a)
        return len(s.V) - 1

    def ekle(s, o):
        n = len(s.V)
        s.V += [Vector(v) for v in o.V]; s.R += o.R; s.G += o.G; s.B += o.B; s.A += o.A; s.UV += o.UV
        s.F += [tuple(i + n for i in f) for f in o.F]
        return s

    def don(s, olc=(1, 1, 1), rot=(0, 0, 0), kay=(0, 0, 0)):
        M = (Matrix.Rotation(math.radians(rot[2]), 3, 'Z') @ Matrix.Rotation(math.radians(rot[1]), 3, 'Y')
             @ Matrix.Rotation(math.radians(rot[0]), 3, 'X'))
        s.V = [M @ Vector((v.x * olc[0], v.y * olc[1], v.z * olc[2])) + Vector(kay) for v in s.V]
        if olc[0] * olc[1] * olc[2] < 0:
            s.F = [tuple(reversed(f)) for f in s.F]
        return s

    def kur(s, ad, sert=False):
        ob = nesne(ad, s.V, s.F, s.R, s.G, s.B, s.UV, A=s.A)
        if sert:
            ob["sert"] = 1
        return ob


def kirik(a, b, n, sapma, tohum=0.0, uc_sabit=True, yuvarla=0.0):
    """a→b kırık şimşek yolu: n parça, yana sapma (m), kök ve uç sabit. yuvarla: sapmayı sinüsle kıvrım (yılan) yapar"""
    a, b = Vector(a), Vector(b)
    d = (b - a)
    L = d.length
    t = d.normalized()
    ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
    e1 = t.cross(ref).normalized(); e2 = t.cross(e1).normalized()
    pts = []
    for i in range(n + 1):
        u = i / n
        k = math.sin(math.pi * u) if uc_sabit else 1.0
        o1 = noise.noise(Vector((u * 3.7, tohum, 0.3))) + 0.6 * (random.random() - 0.5)
        o2 = noise.noise(Vector((u * 3.1, tohum + 7.0, 1.1))) + 0.6 * (random.random() - 0.5)
        p = a + d * u + (e1 * o1 + e2 * o2) * sapma * (0.35 + 0.65 * k)
        if i == 0:
            p = Vector(a)
        if i == n and uc_sabit:
            p = Vector(b)
        pts.append(p)
    return pts


def kanal(pts, w0, w1, g=1.0, b=0.0, a0=1.0, a1=None, r0=0.0, r1=1.0, capraz=True, egim=0.0, wfn=None):
    """Kırık yol boyunca X kesitli iki dar şerit. w0/w1 kök / uç genişliği. R kökten uca (r0..r1), A çözülme (a0..a1).
    egim: şeritlerin dönüşü (derece) — kanal yandan da okunur."""
    y = Y()
    a1 = a0 if a1 is None else a1
    n = len(pts)
    boy = [0.0]
    for i in range(1, n):
        boy.append(boy[-1] + (pts[i] - pts[i - 1]).length)
    T = max(boy[-1], 1e-5)
    t0 = (pts[1] - pts[0]).normalized()
    ref = Vector((0, 0, 1)) if abs(t0.z) < 0.9 else Vector((1, 0, 0))
    nr = (ref - t0 * ref.dot(t0)).normalized()
    serit = [0.0, 90.0] if capraz else [0.0]
    for si, aci in enumerate(serit):
        sir = []
        nn = Vector(nr)
        for i in range(n):
            u = boy[i] / T
            t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
            nn = (nn - t * nn.dot(t)).normalized()
            bn = t.cross(nn).normalized()
            q = math.radians(aci + egim)
            yan = nn * math.cos(q) + bn * math.sin(q)
            w = (wfn(u) if wfn else (w0 + (w1 - w0) * u)) * 0.5
            r = r0 + (r1 - r0) * u
            aa = a0 + (a1 - a0) * u
            i0 = y.nokta(pts[i] - yan * w, r, g, b, (u, 0.0), aa)
            i1 = y.nokta(pts[i] + yan * w, r, g, b, (u, 1.0), aa)
            sir.append((i0, i1))
        for i in range(n - 1):
            a_, b_ = sir[i]; c_, d_ = sir[i + 1]
            y.F.append((a_, b_, d_, c_))
    return y


def dal_kur(ana_pts, adet, boy, w, g=0.45, b=0.3, a=0.6, sapma=0.25, yon=None, tohum=1.0, aralik=(0.15, 0.85), parca=4):
    """Ana yoldan yana ayrılan kısa dallar (ince, uca doğru incelir). yon: dalın genel yönüne eklenen vektör"""
    y = Y()
    n = len(ana_pts)
    for k in range(adet):
        u = aralik[0] + (aralik[1] - aralik[0]) * (k + random.random() * 0.7) / adet
        i = min(n - 2, int(u * (n - 1)))
        p0 = ana_pts[i].lerp(ana_pts[i + 1], random.random())
        t = (ana_pts[i + 1] - ana_pts[i]).normalized()
        r = Vector((random.random() - 0.5, random.random() - 0.5, random.random() - 0.5))
        yan = (r - t * r.dot(t)).normalized()
        d = (t * 0.7 + yan * 1.0 + (Vector(yon) if yon else Vector())).normalized()
        bb = boy * (0.6 + 0.6 * random.random())
        pts = kirik(p0, p0 + d * bb, parca, sapma * bb, tohum + k * 3.3, uc_sabit=False)
        pts[0] = Vector(p0)
        y.ekle(kanal(pts, w, w * 0.25, g=g, b=b, a0=a, a1=a * 0.4, r0=u, r1=min(1.0, u + 0.25)))
    return y


def boru(yol, yaricap, m=12, g=0.5, b=0.5, a=1.0, kapa=True, bas=1.0, rfn=None):
    """Kapalı organik gövde: eğri boyunca yuvarlak kesit (canlı formun gövdesi). yaricap(u) -> (rx, ry). UV.x boy, UV.y çevre.
    R = boy, G (sırt yoğunluğu) rfn ile köşe başına verilebilir: rfn(u, aci) -> g"""
    y = Y()
    n = len(yol)
    t0 = (yol[1] - yol[0]).normalized()
    ref = Vector((0, 0, 1)) if abs(t0.z) < 0.9 else Vector((1, 0, 0))
    nrm = (ref - t0 * ref.dot(t0)).normalized()
    hal = []
    for i in range(n):
        u = i / (n - 1)
        t = (yol[min(i + 1, n - 1)] - yol[max(i - 1, 0)]).normalized()
        nrm = (nrm - t * nrm.dot(t)).normalized()
        bn = t.cross(nrm).normalized()
        rx, ry = yaricap(u)
        hk = []
        for j in range(m):
            q = j / m * math.tau
            p = yol[i] + (nrm * math.cos(q) * ry * bas + bn * math.sin(q) * rx)
            gg = rfn(u, q) if rfn else g
            hk.append(y.nokta(p, u, gg, b, (u, j / m), a))
        hal.append(hk)
    for i in range(n - 1):
        for j in range(m):
            y.F.append((hal[i][j], hal[i][(j + 1) % m], hal[i + 1][(j + 1) % m], hal[i + 1][j]))
    if kapa:
        k0 = y.nokta(yol[0] - t0 * min(yaricap(0.0)) * 0.6, 0.0, g, b, (0.0, 0.5), a)
        tl = (yol[-1] - yol[-2]).normalized()
        k1 = y.nokta(yol[-1] + tl * min(yaricap(1.0)) * 0.6, 1.0, g, b, (1.0, 0.5), a)
        for j in range(m):
            y.F.append((hal[0][(j + 1) % m], hal[0][j], k0))
            y.F.append((hal[-1][j], hal[-1][(j + 1) % m], k1))
    return y


def egri(*pts, n=16):
    """Catmull-Rom: az anahtar noktadan yumuşak yol"""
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
    "E": ["225BD7", "64CFFF", "E8FCFF"], "A": ["224CB8", "4FAFFF", "CBF9FF"], "J": ["335978", "6AD4FF", "EDFAFF"],
    "B": ["090B16", "202344", "B9E6FF"], "V": ["482184", "AC61FF", "F5DFFF"], "G": ["263C67", "559CED", "D9F5FF"],
    "D": ["1656A4", "40C9EF", "D6FFFF"], "F": ["303856", "8497BF", "DDEBFF"], "L": ["B87117", "FFD647", "FFF6D0"],
    "METAL": ["1B2733", "4A5D6E", "B9C8D4"], "BULUT": ["14182A", "262E4A", "46557E"], "TOPRAK": ["3A2E28", "6B5646", "A08670"],
}


def _hx(h):
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


def _mat(ad, pal, tur):
    """tur: 'kanal' (UV.y kesiti 3 bant, kendi ışığı), 'govde' (ışık alan 3 bant), 'canli' (kenar koyu, orta açık; kendi ışığı)"""
    c = PAL[pal] if isinstance(pal, str) else pal
    mat = bpy.data.materials.new("m_" + ad)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    L = nt.links.new
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
    el = cr.color_ramp.elements
    if tur == "kanal":
        uv = nt.nodes.new("ShaderNodeUVMap")
        sp = nt.nodes.new("ShaderNodeSeparateXYZ"); L(uv.outputs[0], sp.inputs[0])
        m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY_ADD'; L(sp.outputs[1], m1.inputs[0]); m1.inputs[1].default_value = 2; m1.inputs[2].default_value = -1
        m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'ABSOLUTE'; L(m1.outputs[0], m2.inputs[0])
        m3 = nt.nodes.new("ShaderNodeMath"); m3.operation = 'SUBTRACT'; m3.inputs[0].default_value = 1; L(m2.outputs[0], m3.inputs[1])
        el[0].position = 0.0; el[0].color = (*_hx(c[0]), 1)
        el[1].position = 0.22; el[1].color = (*_hx(c[1]), 1)
        e3 = el.new(0.58); e3.color = (*[x * 1.4 for x in _hx(c[2])], 1)
        L(m3.outputs[0], cr.inputs[0])
        em = nt.nodes.new("ShaderNodeEmission"); L(cr.outputs[0], em.inputs[0]); L(em.outputs[0], out.inputs[0])
    elif tur == "canli":
        lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = 0.45
        # oyundaki gibi: gövde ana renk, kenar koyu kontur, sırt / omurga (G yüksek) açık çizgi
        ca = nt.nodes.new("ShaderNodeVertexColor"); ca.layer_name = "Col"
        sp = nt.nodes.new("ShaderNodeSeparateColor"); L(ca.outputs[0], sp.inputs[0])
        gk = nt.nodes.new("ShaderNodeMath"); gk.operation = 'GREATER_THAN'; L(sp.outputs[1], gk.inputs[0]); gk.inputs[1].default_value = 0.8
        fm = nt.nodes.new("ShaderNodeMath"); fm.operation = 'MULTIPLY_ADD'; L(gk.outputs[0], fm.inputs[0]); fm.inputs[1].default_value = -0.5; L(lw.outputs["Facing"], fm.inputs[2])
        el[0].position = 0.0; el[0].color = (*[x * 1.3 for x in _hx(c[2])], 1)
        el[1].position = 0.02; el[1].color = (*_hx(c[1]), 1)
        e3 = el.new(0.62); e3.color = (*_hx(c[0]), 1)
        L(fm.outputs[0], cr.inputs[0])
        em = nt.nodes.new("ShaderNodeEmission"); L(cr.outputs[0], em.inputs[0]); L(em.outputs[0], out.inputs[0])
    else:
        df = nt.nodes.new("ShaderNodeBsdfDiffuse"); df.inputs[0].default_value = (1, 1, 1, 1)
        s2r = nt.nodes.new("ShaderNodeShaderToRGB"); L(df.outputs[0], s2r.inputs[0])
        el[0].position = 0.0; el[0].color = (*_hx(c[0]), 1)
        el[1].position = 0.12; el[1].color = (*_hx(c[1]), 1)
        e3 = el.new(0.55); e3.color = (*_hx(c[2]), 1)
        L(s2r.outputs[0], cr.inputs[0])
        L(cr.outputs[0], out.inputs[0])
    return mat


def onizle(id_, renkler, acilar, yerlesim=None, gizle=(), boyut=(1600, 800), arka=(0.05, 0.06, 0.09), zemin=None):
    """renkler: {nesne_adı: (palet, tur)}; adı listede olmayan nesne gizlenir. acilar: [(ad, konum, hedef, ortho_olcek)].
    zemin: (z, renk_hex) önizleme zemini (yalnız görüntü)."""
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH':
            continue
        if ob.name not in renkler or ob.name in gizle:
            ob.hide_render = True
            continue
        pal, tur = renkler[ob.name]
        ob.data.materials.clear()
        ob.data.materials.append(_mat(ob.name, pal, tur))
    for ad, p in (yerlesim or {}).items():
        if ad in bpy.data.objects:
            bpy.data.objects[ad].location = p
    sc = bpy.context.scene
    if zemin:
        bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, zemin[0]))
        zp = bpy.context.active_object
        zm = bpy.data.materials.new("zemin"); zm.use_nodes = True
        zm.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (*_hx(zemin[1]), 1)
        zp.data.materials.append(zm)
    sun = bpy.data.objects.new("gunes", bpy.data.lights.new("gunes", 'SUN'))
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(30))
    sc.collection.objects.link(sun)
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = boyut
    sc.eevee.taa_render_samples = 16
    sc.world = bpy.data.worlds.new("w"); sc.world.color = arka
    sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'
    kl = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    for ad, loc, hedef, olcek in acilar:
        cam.location = loc
        v = Vector(hedef) - Vector(loc)
        # yuvarlanmayan kamera: yukarı = dünya Z (tam dikeyde Y)
        up = Vector((0, 0, 1)) if abs(v.normalized().z) < 0.98 else Vector((0, 1, 0))
        z = -v.normalized(); x = up.cross(z).normalized(); yv = z.cross(x)
        cam.matrix_world = Matrix((x, yv, z)).transposed().to_4x4() @ Matrix.Identity(4)
        cam.location = loc
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
        print("ONIZLEME", sc.render.filepath)
