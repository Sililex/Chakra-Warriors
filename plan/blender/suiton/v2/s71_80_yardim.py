# Suiton v2 kart 071-080 yardımcıları (yalnız şekil kurma araçları + önizleme; her tekniğin şekli kendi betiğinde).
# Köşe rengi (Suiton rehberi): R = kökten uca esneme, G = köpük (≥0.6 köpük, yalnız kırılan kenar), B = faz, A = çözülme sırası (düşük önce gider).
# Eksen: Blender +Y = Godot -Z (ileri), +Z = yukarı.
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
import bpy
from mathutils import Vector, Matrix, noise
from v2_kit import basla, nesne, disa_aktar, KOK, PALET


class YapA:
    """Yap + A kanalı"""
    def __init__(s):
        s.V, s.F, s.R, s.G, s.B, s.A, s.UV = [], [], [], [], [], [], []

    def nokta(s, p, r, g, b, a, uv):
        s.V.append(Vector(p)); s.R.append(r); s.G.append(g); s.B.append(b); s.A.append(a); s.UV.append(uv)
        return len(s.V) - 1

    def ekle(s, o):
        n = len(s.V)
        s.V += [Vector(v) for v in o.V]; s.R += o.R; s.G += o.G; s.B += o.B; s.A += o.A; s.UV += o.UV
        s.F += [tuple(i + n for i in f) for f in o.F]
        return s

    def donustur(s, olc=(1, 1, 1), don=(0, 0, 0), kay=(0, 0, 0)):
        R = (Matrix.Rotation(math.radians(don[2]), 3, 'Z') @ Matrix.Rotation(math.radians(don[1]), 3, 'Y')
             @ Matrix.Rotation(math.radians(don[0]), 3, 'X'))
        for i, v in enumerate(s.V):
            s.V[i] = R @ Vector((v.x * olc[0], v.y * olc[1], v.z * olc[2])) + Vector(kay)
        if olc[0] * olc[1] * olc[2] < 0:
            s.F = [tuple(reversed(f)) for f in s.F]
        return s

    def kur(s, ad, sert=False):
        ob = nesne(ad, s.V, s.F, s.R, s.G, s.B, s.UV, s.A)
        if sert:
            ob["sert"] = 1
        return ob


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


def boru(yol, yaricap, renk, m=10, kapa_bas=True, kapa_son=True, ref=None, bukum=None):
    """Eğri boyunca tüp. yaricap(u, a) -> (rx, ry) ya da r. renk(u, a, p) -> (R, G, B, A). bukum(u) -> ek açı.
    Uçlar yuvarlak kapaklı (küre / koni değil: son halkadan kısa bir çıkıntı)."""
    y = YapA()
    n = len(yol)
    t0 = (yol[1] - yol[0]).normalized()
    ref = Vector(ref) if ref else (Vector((0, 0, 1)) if abs(t0.z) < 0.9 else Vector((1, 0, 0)))
    nrm = (ref - t0 * ref.dot(t0)).normalized()
    halka = []
    for i in range(n):
        u = i / (n - 1)
        t = (yol[min(i + 1, n - 1)] - yol[max(i - 1, 0)]).normalized()
        nrm = (nrm - t * nrm.dot(t)).normalized()
        bn = t.cross(nrm).normalized()
        hk = []
        for j in range(m):
            a = j / m * math.tau + (bukum(u) if bukum else 0.0)
            rr = yaricap(u, a)
            rx, ry = (rr, rr) if not isinstance(rr, tuple) else rr
            p = yol[i] + nrm * math.cos(a) * rx + bn * math.sin(a) * ry
            hk.append(y.nokta(p, *renk(u, a, p), (u, j / m)))
        halka.append(hk)
    for i in range(n - 1):
        for j in range(m):
            y.F.append((halka[i][j], halka[i][(j + 1) % m], halka[i + 1][(j + 1) % m], halka[i + 1][j]))
    if kapa_son:
        d = (yol[-1] - yol[-2]).normalized()
        rr = yaricap(1.0, 0.0)
        rr = rr if not isinstance(rr, tuple) else min(rr)
        p = yol[-1] + d * max(rr, 0.004) * 0.7
        uc = y.nokta(p, *renk(1.0, 0.0, p), (1.0, 0.5))
        for j in range(m):
            y.F.append((halka[-1][j], halka[-1][(j + 1) % m], uc))
    if kapa_bas:
        d = (yol[1] - yol[0]).normalized()
        rr = yaricap(0.0, 0.0)
        rr = rr if not isinstance(rr, tuple) else min(rr)
        p = yol[0] - d * max(rr, 0.004) * 0.6
        kb = y.nokta(p, *renk(0.0, 0.0, p), (0.0, 0.5))
        for j in range(m):
            y.F.append((halka[0][(j + 1) % m], halka[0][j], kb))
    return y


def izgara(nu, nv, konum, renk, kapali_v=False):
    """konum(u, v) -> Vector; renk(u, v, p) -> (R,G,B,A). Açık ya da v yönünde kapalı yüzey."""
    y = YapA()
    idx = []
    mv = nv if kapali_v else nv + 1
    for i in range(nu + 1):
        row = []
        for j in range(mv):
            u, v = i / nu, j / nv
            p = konum(u, v)
            row.append(y.nokta(p, *renk(u, v, p), (u, v)))
        idx.append(row)
    for i in range(nu):
        for j in range(nv):
            j2 = (j + 1) % mv if kapali_v else j + 1
            y.F.append((idx[i][j], idx[i + 1][j], idx[i + 1][j2], idx[i][j2]))
    return y


def nz(p, s=1.0, o=0.0):
    return noise.noise(Vector(p) * s + Vector((o, o * 1.7, o * 0.3)))


# ------------------------------------------------------------------ önizleme (oyundaki SU_SH'in kaba eşi: ışıkla 3 bant + G köpük)
def onizle(id_, aile="sW", yerlesim=None, acilar=None, renkler=None, zemin=True):
    def hx(h):
        return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))
    renkler = renkler or {}
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH' or "Col" not in ob.data.color_attributes:
            continue
        pal = PALET[renkler.get(ob.name, aile)]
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
        el[0].position = 0.0; el[0].color = (*hx(pal[2]), 1)
        el[1].position = 0.12; el[1].color = (*hx(pal[1]), 1)
        e3 = el.new(0.5); e3.color = (*hx(pal[0]), 1)
        L(bw.outputs[0], cr.inputs[0])
        at = nt.nodes.new("ShaderNodeVertexColor"); at.layer_name = "Col"
        sp = nt.nodes.new("ShaderNodeSeparateColor"); L(at.outputs["Color"], sp.inputs[0])
        gt = nt.nodes.new("ShaderNodeMath"); gt.operation = 'GREATER_THAN'; L(sp.outputs[1], gt.inputs[0]); gt.inputs[1].default_value = 0.6
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'
        L(gt.outputs[0], mx.inputs[0]); L(cr.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*hx(pal[0]), 1)
        em = nt.nodes.new("ShaderNodeEmission"); L(mx.outputs[2], em.inputs["Color"])
        out = nt.nodes.new("ShaderNodeOutputMaterial"); L(em.outputs[0], out.inputs[0])
        ob.data.materials.clear()
        ob.data.materials.append(mat)
    for ad, p in (yerlesim or {}).items():
        if ad in bpy.data.objects:
            bpy.data.objects[ad].location = p
    sc = bpy.context.scene
    sun = bpy.data.objects.new("gunes", bpy.data.lights.new("gunes", 'SUN'))
    sun.data.energy = 1.3
    sun.rotation_euler = (math.radians(40), math.radians(15), math.radians(30))
    sc.collection.objects.link(sun)
    if zemin:
        bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -0.01))
        zm = bpy.context.active_object
        zm.name = "_zemin"
        mz = bpy.data.materials.new("zemin")
        mz.use_nodes = True
        mz.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.16, 0.14, 0.11, 1)
        zm.data.materials.append(mz)
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 1600, 800
    sc.eevee.taa_render_samples = 16
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.35, 0.4, 0.48)
    sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'
    kl = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    cikan = []
    for ad, loc, hedef, olcek in acilar:
        cam.location = loc
        d = (Vector(hedef) - Vector(loc)).normalized()
        cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc.render.filepath)
    print("ONIZLEME", cikan)


def supur(nu, profil, renk, kapali=True):
    """Kesit süpürme: profil(u) -> [Vector(x,y,z), ...] (her istasyonda aynı sayıda nokta, kapalı halka).
    renk(u, k, p) -> (R,G,B,A), k = kesit içi oran. Uçlar düz kapak (komşu parçalar üst üste biner)."""
    y = YapA()
    hk = []
    m = None
    for i in range(nu + 1):
        u = i / nu
        pts = profil(u)
        m = len(pts)
        hk.append([y.nokta(p, *renk(u, j / m, p), (u, j / m)) for j, p in enumerate(pts)])
    for i in range(nu):
        for j in range(m if kapali else m - 1):
            j2 = (j + 1) % m
            y.F.append((hk[i][j], hk[i][j2], hk[i + 1][j2], hk[i + 1][j]))
    if kapali:
        for ring, ters in ((hk[0], True), (hk[-1], False)):
            c = sum((y.V[k] for k in ring), Vector()) / len(ring)
            u0 = y.UV[ring[0]][0]
            ci = y.nokta(c, y.R[ring[0]], y.G[ring[0]], y.B[ring[0]], y.A[ring[0]], (u0, 0.5))
            for j in range(m):
                a, b = ring[j], ring[(j + 1) % m]
                y.F.append((b, a, ci) if ters else (a, b, ci))
    return y
