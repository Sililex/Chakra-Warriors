# Suiton v2 kart 001-010 yardımcıları: şekil kurma (kesitli gövde, yüzgeç / yaprak), ve rehberin ilk önizleme düzeni:
# ön / yan / oyuncu omzu / tepe; gündüz ile gece yan yana; hareket şeridi normal hız ve %25 yavaş (60 kare/sn örnekli).
# Önizleme gölgelendiricisi oyundaki suiton_v2/ortak.gd su() ile aynı mantık: ışığa göre 3 keskin bant, köpük yalnız G yüksek
# köşelerde, çözülme A sırasıyla (alfa kesme), ince kenar ışığı. Görüntüler: Ekran görüntüleri/2026-12-22/BLENDER_<id>_*.png
import bpy, math, os, random
from mathutils import Vector, Matrix, noise

KOK = "D:/Naruto 3D Game"
GUN = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22")
GECICI = os.path.join(KOK, "_tmp", "suiton_v2_on")

SU = {   # rehber paletleri: koyu, ana, açık
    "W": ["124667", "289BBF", "C3F4FA"], "D": ["143C60", "258BAA", "ADF4EF"], "J": ["126484", "40C5DE", "E1FFFF"],
    "B": ["5BAECC", "B9F4FF", "F2C7E0"], "K": ["425F73", "8BAFBF", "D9ECEE"], "Y": ["24586A", "5CA69C", "DAF7DA"],
    "R": ["511F39", "953954", "D88C93"], "G": ["085F55", "27BC8A", "C6FFDB"],
    "Dk": ["081A2C", "0F2E4A", "1B5878"],   # ağız içi / göz çukuru (koyu)
}


# ------------------------------------------------------------------ şekil araçları
class Y2:
    """köşe + yüz + kanal biriktirici (v2_kit.Yap ile aynı alanlar, A dahil)"""
    def __init__(s):
        s.V, s.F, s.R, s.G, s.B, s.A, s.UV = [], [], [], [], [], [], []

    def n(s, p, r, g, b, a, uv):
        s.V.append(Vector(p)); s.R.append(r); s.G.append(g); s.B.append(b); s.A.append(a); s.UV.append(uv)
        return len(s.V) - 1

    def ekle(s, o):
        k = len(s.V)
        s.V += o.V; s.R += o.R; s.G += o.G; s.B += o.B; s.A += o.A; s.UV += o.UV
        s.F += [tuple(i + k for i in f) for f in o.F]
        return s

    def kur(s, ad):
        me = bpy.data.meshes.new(ad)
        me.from_pydata([tuple(v) for v in s.V], [], s.F)
        me.update()
        vc = me.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
        for i in range(len(s.V)):
            vc.data[i].color = (s.R[i], s.G[i], s.B[i], s.A[i])
        uvl = me.uv_layers.new(name="UV")
        for poly in me.polygons:
            for li in poly.loop_indices:
                uvl.data[li].uv = s.UV[me.loops[li].vertex_index]
            poly.use_smooth = True
        ob = bpy.data.objects.new(ad, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob

    def tasi(s, M=None, kay=(0, 0, 0)):
        M = M or Matrix.Identity(3)
        s.V = [M @ v + Vector(kay) for v in s.V]
        if M.determinant() < 0:
            s.F = [tuple(reversed(f)) for f in s.F]
        return s

    def kopya(s):
        z = Y2()
        z.V = [Vector(v) for v in s.V]; z.F = list(s.F); z.R = list(s.R); z.G = list(s.G); z.B = list(s.B); z.A = list(s.A); z.UV = list(s.UV)
        return z


def halkali(halkalar, kanal, kapa_on=True, kapa_arka=True):
    """halkalar: [[Vector, ...] * m] * n (aynı m). kanal(i, j, p) -> (r, g, b, a). Önde / arkada tek noktayla kapanır."""
    y = Y2()
    n = len(halkalar); m = len(halkalar[0])
    idx = []
    for i, hk in enumerate(halkalar):
        row = []
        for j, p in enumerate(hk):
            r, g, b, a = kanal(i, j, p)
            row.append(y.n(p, r, g, b, a, (i / (n - 1), j / m)))
        idx.append(row)
    for i in range(n - 1):
        for j in range(m):
            y.F.append((idx[i][j], idx[i][(j + 1) % m], idx[i + 1][(j + 1) % m], idx[i + 1][j]))
    if kapa_on:
        c = sum(halkalar[0], Vector()) / m
        r, g, b, a = kanal(0, 0, c)
        k = y.n(c, r, g, b, a, (0.0, 0.5))
        for j in range(m):
            y.F.append((idx[0][(j + 1) % m], idx[0][j], k))
    if kapa_arka:
        c = sum(halkalar[-1], Vector()) / m
        r, g, b, a = kanal(n - 1, 0, c)
        k = y.n(c, r, g, b, a, (1.0, 0.5))
        for j in range(m):
            y.F.append((idx[-1][j], idx[-1][(j + 1) % m], k))
    return y


def yaprak(kok_on, kok_arka, uc, kal=0.05, n=7, m=8, kivir=Vector((0, 0, 0)), kanal=None, yan=None):
    """İnce, uca doğru sivrilen ve geriye süpürülmüş yüzgeç / yaprak (kapalı, kalınlıklı).
    kok_on / kok_arka: kök kirişinin iki ucu, uc: uç noktası; kivir: uçta eğilme; kanal(u, v, p) -> (r,g,b,a) (u: kökten uca, v: kiriş)."""
    kok_on, kok_arka, uc = Vector(kok_on), Vector(kok_arka), Vector(uc)
    kanal = kanal or (lambda u, v, p: (u, 0.0, 0.5, 1.0))
    # yüzeyin normali (kalınlık yönü)
    yn = (kok_on - kok_arka).cross(uc - kok_arka)
    yn = yn.normalized() if yn.length > 1e-6 else Vector((1, 0, 0))
    if yan is not None:
        yn = Vector(yan).normalized()
    halkalar = []
    for i in range(n):
        u = i / (n - 1)
        a = kok_on.lerp(uc, u ** 0.9)          # ön kenar (dışbükey)
        b = kok_arka.lerp(uc, u ** 1.35)       # arka kenar (içbükey, süpürülmüş)
        a += kivir * u * u
        b += kivir * u * u
        hk = []
        for j in range(m):
            t = j / m * math.tau
            x = 0.5 - 0.5 * math.cos(t)           # 0 ön kenar → 1 arka kenar → 0
            p = a.lerp(b, x)
            th = kal * (1 - u * 0.85) * math.sin(t) * (1.0 - 0.6 * x)
            hk.append(p + yn * th)
        halkalar.append(hk)
    return halkali(halkalar, lambda i, j, p: kanal(i / (n - 1), 0.5 - 0.5 * math.cos(j / m * math.tau), p), kapa_on=False, kapa_arka=True)


def serit_tup(yol, yr, m=10, kanal=None, yassi=1.0, yukari=Vector((0, 0, 1))):
    """eğri boyunca kesitli tüp; yr(u)->(rx, rz); yukari: kesitin dikey ekseni için referans"""
    kanal = kanal or (lambda u, j, p: (u, 0.0, 0.5, 1.0))
    n = len(yol)
    halkalar = []
    for i in range(n):
        u = i / (n - 1)
        t = (yol[min(i + 1, n - 1)] - yol[max(i - 1, 0)]).normalized()
        up = (yukari - t * yukari.dot(t))
        up = up.normalized() if up.length > 1e-5 else Vector((1, 0, 0))
        sd = t.cross(up).normalized()
        rx, rz = yr(u)
        hk = [yol[i] + sd * math.cos(j / m * math.tau) * rx + up * math.sin(j / m * math.tau) * rz * yassi for j in range(m)]
        halkalar.append(hk)
    return halkali(halkalar, lambda i, j, p: kanal(i / (n - 1), j, p))


def cr(pts, n):
    """Catmull-Rom ile n noktaya"""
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


# ------------------------------------------------------------------ önizleme
def _hx(h):
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


KESIK_AD = set()   # kamera tarafı yerel incelmesi olan nesneler (omuz çekiminde açılır)
BANT = {}   # nesne adı -> (s_alt, s_üst, damar): göğüs hizası görüş bandı (oyundaki gölgelendiricideki kesimin aynısı)


def su_mat(ad, aile, isik_yon, gece, kopuk_esik=0.6, bant=None):
    """oyundaki su() gölgelendiricisinin Blender eşi (bantlar el ile hesaplanan ışık yönüyle; sahne ışığından bağımsız)"""
    pal = SU[aile] if isinstance(aile, str) else aile
    c0, c1, c2 = (_hx(h) for h in pal)
    mat = bpy.data.materials.new(ad)
    mat.use_nodes = True
    mat.surface_render_method = 'DITHERED'
    nt = mat.node_tree; nt.nodes.clear(); L = nt.links.new
    at = nt.nodes.new("ShaderNodeVertexColor"); at.layer_name = "Col"
    sp = nt.nodes.new("ShaderNodeSeparateColor"); L(at.outputs["Color"], sp.inputs[0])
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    dt = nt.nodes.new("ShaderNodeVectorMath"); dt.operation = 'DOT_PRODUCT'
    L(geo.outputs["Normal"], dt.inputs[0]); dt.inputs[1].default_value = Vector(isik_yon).normalized()
    # 3 bant: <-0.1 koyu, -0.1..0.62 ana, >0.62 açık (oyundaki light() eşikleri)
    cr_ = nt.nodes.new("ShaderNodeValToRGB"); cr_.color_ramp.interpolation = 'CONSTANT'
    e = cr_.color_ramp.elements
    e[0].position = 0.0; e[0].color = (*c0, 1)
    e[1].position = 0.45; e[1].color = (*c1, 1)
    e3 = e.new(0.81); e3.color = (*[a + (b - a) * 0.45 for a, b in zip(c1, c2)], 1)
    mp = nt.nodes.new("ShaderNodeMapRange"); mp.inputs["From Min"].default_value = -1; mp.inputs["From Max"].default_value = 1
    L(dt.outputs["Value"], mp.inputs["Value"]); L(mp.outputs["Result"], cr_.inputs[0])
    # köpük: G * gürültü (akan leke) > eşik
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 4.0; L(tc.outputs["Object"], nz.inputs["Vector"])
    kp = nt.nodes.new("ShaderNodeMath"); kp.operation = 'MULTIPLY_ADD'
    L(nz.outputs["Fac"], kp.inputs[0]); kp.inputs[1].default_value = 0.35; kp.inputs[2].default_value = -0.175
    kp2 = nt.nodes.new("ShaderNodeMath"); kp2.operation = 'ADD'; L(sp.outputs[1], kp2.inputs[0]); L(kp.outputs[0], kp2.inputs[1])
    kpe = nt.nodes.new("ShaderNodeMath"); kpe.operation = 'GREATER_THAN'; L(kp2.outputs[0], kpe.inputs[0]); kpe.inputs[1].default_value = kopuk_esik
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'
    L(kpe.outputs[0], mx.inputs[0]); L(cr_.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*c2, 1)
    # kenar ışığı (gece daha belirgin)
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    rim = nt.nodes.new("ShaderNodeMath"); rim.operation = 'GREATER_THAN'; L(lw.outputs["Facing"], rim.inputs[0]); rim.inputs[1].default_value = 0.8
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = 'GREATER_THAN'; L(dt.outputs["Value"], lt.inputs[0]); lt.inputs[1].default_value = -0.3
    rm = nt.nodes.new("ShaderNodeMath"); rm.operation = 'MULTIPLY'; L(rim.outputs[0], rm.inputs[0]); L(lt.outputs[0], rm.inputs[1])
    rm2 = nt.nodes.new("ShaderNodeMath"); rm2.operation = 'MULTIPLY'; L(rm.outputs[0], rm2.inputs[0]); rm2.inputs[1].default_value = 0.55 if gece else 0.35
    mx2 = nt.nodes.new("ShaderNodeMix"); mx2.data_type = 'RGBA'
    L(rm2.outputs[0], mx2.inputs[0]); L(mx.outputs[2], mx2.inputs[6]); mx2.inputs[7].default_value = (*c2, 1)
    # ortam: gece mavi ve koyu
    ort = nt.nodes.new("ShaderNodeMix"); ort.data_type = 'RGBA'; ort.blend_type = 'MULTIPLY'; ort.inputs[0].default_value = 1.0
    L(mx2.outputs[2], ort.inputs[6]); ort.inputs[7].default_value = (0.34, 0.42, 0.62, 1) if gece else (1, 1, 1, 1)
    em = nt.nodes.new("ShaderNodeEmission"); L(ort.outputs[2], em.inputs["Color"])
    # çözülme: A > sonum (alfa kesme)
    so = nt.nodes.new("ShaderNodeValue"); so.name = "sonum"; so.outputs[0].default_value = 0.0
    so2 = nt.nodes.new("ShaderNodeMath"); so2.operation = 'MULTIPLY'; L(so.outputs[0], so2.inputs[0]); so2.inputs[1].default_value = 1.15
    dd = nt.nodes.new("ShaderNodeMath"); dd.operation = 'SUBTRACT'; L(at.outputs["Alpha"], dd.inputs[0]); L(so2.outputs[0], dd.inputs[1])
    lek = nt.nodes.new("ShaderNodeMath"); lek.operation = 'MULTIPLY_ADD'; L(nz.outputs["Fac"], lek.inputs[0]); lek.inputs[1].default_value = 0.15; lek.inputs[2].default_value = -0.075
    dd2 = nt.nodes.new("ShaderNodeMath"); dd2.operation = 'ADD'; L(dd.outputs[0], dd2.inputs[0]); L(lek.outputs[0], dd2.inputs[1])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = 'GREATER_THAN'; L(dd2.outputs[0], gt.inputs[0]); gt.inputs[1].default_value = 0.0
    if bant:
        uvn = nt.nodes.new("ShaderNodeUVMap"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); L(uvn.outputs[0], sx.inputs[0])
        f1 = nt.nodes.new("ShaderNodeMath"); f1.operation = 'MULTIPLY'; L(sx.outputs[1], f1.inputs[0]); f1.inputs[1].default_value = math.tau * bant[2]
        f2 = nt.nodes.new("ShaderNodeMath"); f2.operation = 'MULTIPLY_ADD'; L(sx.outputs[0], f2.inputs[0]); f2.inputs[1].default_value = 1.4; L(f1.outputs[0], f2.inputs[2])
        f3 = nt.nodes.new("ShaderNodeMath"); f3.operation = 'SINE'; L(f2.outputs[0], f3.inputs[0])
        # bant içinde mercek biçimli aralık: eşik bandın ortasında -0.15, kenarlara doğru -1 (aralık kapanır)
        bu = nt.nodes.new("ShaderNodeMapRange"); bu.inputs["From Min"].default_value = bant[0]; bu.inputs["From Max"].default_value = bant[1]
        L(sx.outputs[0], bu.inputs["Value"])
        bs = nt.nodes.new("ShaderNodeMath"); bs.operation = 'MULTIPLY'; L(bu.outputs["Result"], bs.inputs[0]); bs.inputs[1].default_value = math.pi
        bs2 = nt.nodes.new("ShaderNodeMath"); bs2.operation = 'SINE'; L(bs.outputs[0], bs2.inputs[0])
        bs3 = nt.nodes.new("ShaderNodeMath"); bs3.operation = 'MULTIPLY_ADD'; L(bs2.outputs[0], bs3.inputs[0]); bs3.inputs[1].default_value = 0.85; bs3.inputs[2].default_value = -1.0
        gap = nt.nodes.new("ShaderNodeMath"); gap.operation = 'LESS_THAN'; L(f3.outputs[0], gap.inputs[0]); L(bs3.outputs[0], gap.inputs[1])
        b1 = nt.nodes.new("ShaderNodeMath"); b1.operation = 'GREATER_THAN'; L(sx.outputs[0], b1.inputs[0]); b1.inputs[1].default_value = bant[0]
        b2 = nt.nodes.new("ShaderNodeMath"); b2.operation = 'LESS_THAN'; L(sx.outputs[0], b2.inputs[0]); b2.inputs[1].default_value = bant[1]
        bb = nt.nodes.new("ShaderNodeMath"); bb.operation = 'MULTIPLY'; L(b1.outputs[0], bb.inputs[0]); L(b2.outputs[0], bb.inputs[1])
        bg = nt.nodes.new("ShaderNodeMath"); bg.operation = 'MULTIPLY'; L(bb.outputs[0], bg.inputs[0]); L(gap.outputs[0], bg.inputs[1])
        inv = nt.nodes.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; L(bg.outputs[0], inv.inputs[1])
        g2 = nt.nodes.new("ShaderNodeMath"); g2.operation = 'MULTIPLY'; L(gt.outputs[0], g2.inputs[0]); L(inv.outputs[0], g2.inputs[1])
        gt = g2
    if ad.split("_")[1] in KESIK_AD:
        tc2 = nt.nodes.new("ShaderNodeTexCoord"); sx2 = nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc2.outputs["Object"], sx2.inputs[0])
        cx = nt.nodes.new("ShaderNodeCombineXYZ"); L(sx2.outputs[0], cx.inputs[0]); L(sx2.outputs[1], cx.inputs[1])
        nm = nt.nodes.new("ShaderNodeVectorMath"); nm.operation = 'NORMALIZE'; L(cx.outputs[0], nm.inputs[0])
        kd = nt.nodes.new("ShaderNodeVectorMath"); kd.operation = 'DOT_PRODUCT'; L(nm.outputs[0], kd.inputs[0]); kd.inputs[1].default_value = (0, -1, 0)
        kd.name = "kesik_yon"
        k1 = nt.nodes.new("ShaderNodeMath"); k1.operation = 'GREATER_THAN'; L(kd.outputs["Value"], k1.inputs[0]); k1.inputs[1].default_value = 0.62
        k2 = nt.nodes.new("ShaderNodeMath"); k2.operation = 'GREATER_THAN'; L(sx2.outputs[2], k2.inputs[0]); k2.inputs[1].default_value = 0.7
        kv = nt.nodes.new("ShaderNodeValue"); kv.name = "kesik"; kv.outputs[0].default_value = 0.0
        k3 = nt.nodes.new("ShaderNodeMath"); k3.operation = 'MULTIPLY'; L(k1.outputs[0], k3.inputs[0]); L(k2.outputs[0], k3.inputs[1])
        k4 = nt.nodes.new("ShaderNodeMath"); k4.operation = 'MULTIPLY'; L(k3.outputs[0], k4.inputs[0]); L(kv.outputs[0], k4.inputs[1])
        k5 = nt.nodes.new("ShaderNodeMath"); k5.operation = 'SUBTRACT'; k5.inputs[0].default_value = 1.0; L(k4.outputs[0], k5.inputs[1])
        k6 = nt.nodes.new("ShaderNodeMath"); k6.operation = 'MULTIPLY'; L(gt.outputs[0], k6.inputs[0]); L(k5.outputs[0], k6.inputs[1])
        gt = k6
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    ms = nt.nodes.new("ShaderNodeMixShader"); L(gt.outputs[0], ms.inputs[0]); L(tr.outputs[0], ms.inputs[1]); L(em.outputs[0], ms.inputs[2])
    out = nt.nodes.new("ShaderNodeOutputMaterial"); L(ms.outputs[0], out.inputs[0])
    return mat


def sonum_ayarla(ob, v):
    for m in ob.data.materials:
        if m and m.node_tree and "sonum" in m.node_tree.nodes:
            m.node_tree.nodes["sonum"].outputs[0].default_value = v


def _zemin_mat(gece):
    m = bpy.data.materials.new("zemin_" + ("gece" if gece else "gun"))
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.05, 0.055, 0.065, 1) if gece else (0.42, 0.37, 0.29, 1)
    b.inputs["Roughness"].default_value = 1.0
    return m


def sahne_kur(aileler, gece, zemin=True, olcek=(0, 0, 0)):
    """aileler: {nesne_adı: aile kodu}; kalanlar "W". Işık yönü: gündüz önden-soldan-üstten güneş, gece arkadan-sağdan ay."""
    sc = bpy.context.scene
    for ob in list(sc.objects):
        if ob.get("_onizle"):
            bpy.data.objects.remove(ob, do_unlink=True)
    iy = Vector((-0.5, 0.6, 0.75)) if not gece else Vector((0.6, -0.7, 0.45))
    for ob in list(sc.objects):
        if ob.type != 'MESH' or "Col" not in ob.data.color_attributes:
            continue
        ob.data.materials.clear()
        ob.data.materials.append(su_mat("m_%s_%d" % (ob.name, gece), aileler.get(ob.name, "W"), iy, gece, bant=BANT.get(ob.name)))
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.016, 0.035, 1) if gece else (0.42, 0.58, 0.8, 1)
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    ld = bpy.data.lights.new("gunes", 'SUN'); ld.energy = 0.6 if gece else 3.5
    ld.color = (0.6, 0.7, 1.0) if gece else (1.0, 0.95, 0.85)
    lo = bpy.data.objects.new("gunes", ld); sc.collection.objects.link(lo); lo["_onizle"] = 1
    lo.rotation_euler = (-iy).to_track_quat('-Z', 'Y').to_euler()
    if zemin:
        bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, -0.01))
        z = bpy.context.active_object; z.name = "zemin_on"; z["_onizle"] = 1
        z.data.materials.append(_zemin_mat(gece))
    if olcek is not None:   # ölçek için insan boyu (1.75 m) koyu kukla: yapan / hedef
        for k, p in enumerate([olcek] if not isinstance(olcek[0], (tuple, list)) else olcek):
            bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=1.3, location=(p[0], p[1], p[2] + 0.65))
            g = bpy.context.active_object; g["_onizle"] = 1; g.name = "kukla%d" % k
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.17, location=(p[0], p[1], p[2] + 1.52))
            h = bpy.context.active_object; h["_onizle"] = 1; h.name = "kafa%d" % k
            mm = bpy.data.materials.new("kukla"); mm.use_nodes = True
            mm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.08, 0.07, 0.07, 1) if not gece else (0.02, 0.02, 0.025, 1)
            g.data.materials.append(mm); h.data.materials.append(mm)
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.eevee.taa_render_samples = 12
    sc.view_settings.view_transform = 'Standard'
    sc.render.film_transparent = False


def kamera(loc, hedef, lens=None, ortho=None):
    sc = bpy.context.scene
    cam = sc.camera
    if cam is None:
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        sc.collection.objects.link(cam); sc.camera = cam
    cam.location = loc
    d = Vector(hedef) - Vector(loc)
    up = 'Y' if abs(d.normalized().z) < 0.97 else 'Z'
    q = d.to_track_quat('-Z', 'Y')
    if abs(d.normalized().z) > 0.97:   # tepeden: yukarısı +Y (tekniğin önü ekranın üstü)
        q = Matrix(((1, 0, 0), (0, 1, 0), (0, 0, 1))).to_quaternion()
    cam.rotation_euler = q.to_euler()
    cam.rotation_euler.y = 0.0 if abs(d.normalized().z) < 0.97 else cam.rotation_euler.y   # yuvarlanma yok
    if ortho:
        cam.data.type = 'ORTHO'; cam.data.ortho_scale = ortho
    else:
        cam.data.type = 'PERSP'; cam.data.lens = lens or 35
    cam.data.clip_end = 500


def _render(yol, w, h):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.filepath = yol
    bpy.ops.render.render(write_still=True)


def _birlestir(parcalar, satir_say, hedef):
    """parcalar: dosya yolları (satır satır); numpy ile ızgara yapar"""
    import numpy as np
    ims = []
    for p in parcalar:
        im = bpy.data.images.load(p)
        w, h = im.size
        a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
        ims.append(a)
        bpy.data.images.remove(im)
    sut = len(ims) // satir_say
    rows = []
    for r in range(satir_say):
        rr = ims[r * sut:(r + 1) * sut]
        sep = np.ones((rr[0].shape[0], 4, 4), dtype=np.float32)
        x = []
        for i, a in enumerate(rr):
            x.append(a)
            if i < len(rr) - 1:
                x.append(sep)
        rows.append(np.concatenate(x, axis=1))
    sepr = np.ones((4, rows[0].shape[1], 4), dtype=np.float32)
    y = []
    for i, r in enumerate(rows):
        y.append(r)
        if i < len(rows) - 1:
            y.append(sepr)
    A = np.concatenate(list(reversed(y)), axis=0)   # Blender pikselleri alttan üste
    H, W = A.shape[:2]
    out = bpy.data.images.new("birles", W, H, alpha=True)
    out.pixels = A.ravel().tolist()
    out.filepath_raw = hedef
    out.file_format = 'PNG'
    out.save()
    bpy.data.images.remove(out)
    print("GORUNTU", hedef)


def kesik_ayarla(v):
    for ob in bpy.context.scene.objects:
        if ob.type == 'MESH' and ob.data.materials:
            for m in ob.data.materials:
                if m and m.node_tree and "kesik" in m.node_tree.nodes:
                    m.node_tree.nodes["kesik"].outputs[0].default_value = v


def onizle_tam(id_, aileler, acilar, poz=None, seridler=None, olcek=(0, 0, 0)):
    """acilar: [(ad, loc, hedef, lens|None, ortho|None)] → BLENDER_<id>_<ad>.png (sol gündüz | sağ gece)
    poz(t): sahneyi oyun zamanı t'ye getirir (hareket şeridi için)
    seridler: [(ad, t0, t1)] → BLENDER_<id>_serit_<ad>.png: üst 2 satır normal hız (8 kare, her 4. 60 kare/sn karesi),
    alt 2 satır %25 yavaş (8 kare, yavaşlatılmış 60 kare/sn akışın her 4. karesi = 1/60 sn oyun adımı); satırlarda gündüz / gece"""
    os.makedirs(GUN, exist_ok=True)
    gd = os.path.join(GECICI, id_)
    os.makedirs(gd, exist_ok=True)
    taban = {}
    for ad, loc, hd, lens, orth in acilar:
        taban[ad] = []
    for gece in (False, True):
        sahne_kur(aileler, gece, olcek=olcek)
        if poz:
            poz(None)
        for ad, loc, hd, lens, orth in acilar:
            kamera(loc, hd, lens, orth)
            kesik_ayarla(1.0 if ad == "omuz" else 0.0)
            p = os.path.join(gd, "%s_%d.png" % (ad, gece))
            _render(p, 960, 540)
            taban[ad].append(p)
        kesik_ayarla(0.0)
    for ad in taban:
        _birlestir(taban[ad], 1, os.path.join(GUN, "BLENDER_%s_%s.png" % (id_, ad)))
    for sad, t0, kam in (seridler or []):
        loc, hd, lens, orth = kam
        dosya = []
        for yavas in (False, True):
            for gece in (False, True):
                sahne_kur(aileler, gece, olcek=olcek)
                kamera(loc, hd, lens, orth)
                for i in range(8):
                    t = t0 + i * (4.0 / 60.0 if not yavas else 1.0 / 60.0)
                    poz(t)
                    p = os.path.join(gd, "s_%s_%d_%d_%d.png" % (sad, yavas, gece, i))
                    _render(p, 400, 300)
                    dosya.append(p)
        _birlestir(dosya, 4, os.path.join(GUN, "BLENDER_%s_serit_%s.png" % (id_, sad)))
        if poz:
            poz(None)
