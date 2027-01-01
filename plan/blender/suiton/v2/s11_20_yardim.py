# Suiton v2 kart 011-020 yardımcıları (yalnız dönüştürme / kesit / önizleme; her tekniğin şekli kendi betiğinde).
# Köşe rengi: R = kökten uca esneme, G = köpük (≥0.6 kırılan kenar), B = faz, A = çözülme sırası (düşük önce gider).
# Eksen: Blender +Y = ileri (Godot -Z), +Z = yukarı.
import bpy, math, random, os, datetime
from mathutils import Vector, Matrix, noise

KOK = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))


class Su:
    """Yap gibi, A kanalı da var"""
    def __init__(s):
        s.V, s.F, s.R, s.G, s.B, s.A, s.UV = [], [], [], [], [], [], []

    def nokta(s, p, r, g, b, a, uv):
        s.V.append(Vector(p)); s.R.append(r); s.G.append(g); s.B.append(b); s.A.append(a); s.UV.append(uv)
        return len(s.V) - 1

    def ekle(s, o):
        n = len(s.V)
        s.V += o.V; s.R += o.R; s.G += o.G; s.B += o.B; s.A += o.A; s.UV += o.UV
        s.F += [tuple(i + n for i in f) for f in o.F]

    def kur(s, ad, sert=False):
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
        if sert:
            ob["sert"] = 1
        return ob


def donustur(y, olc=(1, 1, 1), don=(0, 0, 0), kay=(0, 0, 0)):
    R = (Matrix.Rotation(math.radians(don[2]), 3, 'Z') @ Matrix.Rotation(math.radians(don[1]), 3, 'Y')
         @ Matrix.Rotation(math.radians(don[0]), 3, 'X'))
    for i, v in enumerate(y.V):
        y.V[i] = R @ Vector((v.x * olc[0], v.y * olc[1], v.z * olc[2])) + Vector(kay)
    if olc[0] * olc[1] * olc[2] < 0:
        y.F = [tuple(reversed(f)) for f in y.F]
    return y


def bant(yol, yon_fn, rx_fn, ry_fn, m=8, g_fn=None, a_fn=None, b=0.5, kapa=True, kab=0.12, evre=0.0):
    """Yol boyunca kalın şerit: kesit elips, büyük eksen yon_fn(i,u) yönünde (rx), küçük eksen ona ve teğete dik (ry).
    g_fn(u, aci) köpük, a_fn(u, aci) çözülme. Kesitte hafif gürültü (organik, düzgün tüp görünmesin)."""
    y = Su()
    n = len(yol)
    halka = []
    for i in range(n):
        u = i / (n - 1)
        t = (yol[min(i + 1, n - 1)] - yol[max(i - 1, 0)]).normalized()
        w = Vector(yon_fn(i, u))
        w = (w - t * w.dot(t)).normalized()
        k = t.cross(w).normalized()
        rx, ry = rx_fn(u), ry_fn(u)
        hk = []
        for j in range(m):
            a = j / m * math.tau
            nz = 1.0 + kab * noise.noise(Vector((u * 6.0 + evre * 7, math.cos(a) * 1.3, math.sin(a) * 1.3)))
            p = yol[i] + (w * math.cos(a) * rx + k * math.sin(a) * ry) * nz
            g = g_fn(u, a) if g_fn else 0.0
            al = a_fn(u, a) if a_fn else 1.0
            hk.append(y.nokta(p, u, g, b, al, (u, j / m)))
        halka.append(hk)
    for i in range(n - 1):
        for j in range(m):
            y.F.append((halka[i][j], halka[i][(j + 1) % m], halka[i + 1][(j + 1) % m], halka[i + 1][j]))
    if kapa:
        for uc, hk, sgn in ((0, halka[0], -1), (1, halka[-1], 1)):
            mrk = sum((y.V[q] for q in hk), Vector()) / m
            ti = (yol[1] - yol[0]).normalized() if uc == 0 else (yol[-1] - yol[-2]).normalized()
            c = y.nokta(mrk + ti * sgn * min(rx_fn(uc), ry_fn(uc)) * 0.6, float(uc), y.G[hk[0]], b, y.A[hk[0]], (float(uc), 0.5))
            for j in range(m):
                if sgn < 0:
                    y.F.append((hk[(j + 1) % m], hk[j], c))
                else:
                    y.F.append((hk[j], hk[(j + 1) % m], c))
    return y


def yuzey(n_u, n_v, fn, kapali_v=True):
    """Parametrik yüzey: fn(u, v) -> (konum, r, g, b, a). v kapalı halka (0..1) ya da açık."""
    y = Su()
    idx = []
    nv = n_v if kapali_v else n_v + 1
    for i in range(n_u + 1):
        u = i / n_u
        sat = []
        for j in range(nv):
            v = j / n_v
            p, r, g, b, a = fn(u, v)
            sat.append(y.nokta(p, r, g, b, a, (u, v)))
        idx.append(sat)
    for i in range(n_u):
        for j in range(n_v if kapali_v else n_v):
            j2 = (j + 1) % nv if kapali_v else j + 1
            y.F.append((idx[i][j], idx[i][j2], idx[i + 1][j2], idx[i + 1][j]))
    return y


def damla_govde(boy, r, m=10, n=8, kuyruk=0.35):
    """Yassı olmayan, kuyruklu iri damla (-Y kuyruk, +Y ön); küre değil: önü dolgun, arkası incelen"""
    def f(u, v):
        a = v * math.tau
        # u: 0 ön uç, 1 kuyruk ucu
        pr = math.sin(min(1.0, u / 0.35) * math.pi / 2) ** 0.7 if u < 0.35 else (1.0 - (u - 0.35) / 0.65) ** 1.4
        pr = max(pr, 0.0)
        p = Vector((math.cos(a) * r * pr, boy * (0.35 - u), math.sin(a) * r * pr * 0.9))
        return p, u, 0.0, 0.5, 1.0
    return yuzey(n, m, f)


def islak_dokusu(S, tohum, uzun=1.0):
    """Islak zemin lekesi: düzensiz sınır, iki keskin koyu ton (alfa ile), kenarda kopuk lekeler"""
    px = [0.0] * (S * S * 4)
    for yy in range(S):
        for xx in range(S):
            x = xx / S * 2 - 1; z = (yy / S * 2 - 1) / uzun
            r = math.hypot(x, z); a = math.atan2(z, x)
            sinir = 0.7 + 0.17 * noise.noise(Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, tohum))) + 0.06 * math.sin(a * 6 + tohum)
            n2 = noise.noise(Vector((x * 4.5, z * 4.5, 2.3 + tohum)))
            i = (yy * S + xx) * 4
            if r < sinir + 0.05 * n2:
                k = r / sinir
                ic = k < 0.62 + 0.15 * n2
                px[i:i + 4] = [0.05, 0.08, 0.11, 0.62 if ic else 0.48]
            elif r < sinir + 0.12 and n2 > 0.15:
                px[i:i + 4] = [0.06, 0.09, 0.12, 0.4]
    return (S, px)


SPAL = {"W": ["124667", "289BBF", "C3F4FA"], "D": ["143C60", "258BAA", "ADF4EF"], "J": ["126484", "40C5DE", "E1FFFF"],
        "B": ["5BAECC", "B9F4FF", "F2C7E0"], "K": ["425F73", "8BAFBF", "D9ECEE"], "Y": ["24586A", "5CA69C", "DAF7DA"],
        "R": ["511F39", "953954", "D88C93"], "G": ["085F55", "27BC8A", "C6FFDB"]}


def _bak(cam, loc, hedef):
    cam.location = Vector(loc)
    f = (Vector(hedef) - Vector(loc)).normalized()
    up = Vector((0, 0, 1)) if abs(f.z) < 0.98 else Vector((0, 1, 0))
    r = f.cross(up).normalized()
    u = r.cross(f).normalized()
    M = Matrix((r, u, -f)).transposed()
    cam.rotation_euler = M.to_euler()


def onizle_su(id_, aile="W", acilar=None, renkler=None, gizle=()):
    """Oyundaki su gölgelendiricisinin kaba eşi: ışık alan 3 keskin bant + G ≥ 0.6 köpük. Kamera yuvarlanmaz."""
    def hx(h):
        return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))
    renkler = renkler or {}
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH':
            continue
        if ob.name in gizle:
            ob.hide_render = True
            continue
        pal = SPAL[renkler.get(ob.name, aile)]
        mat = bpy.data.materials.new("m_" + ob.name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        L = nt.links.new
        df = nt.nodes.new("ShaderNodeBsdfDiffuse"); df.inputs["Color"].default_value = (1, 1, 1, 1)
        sr = nt.nodes.new("ShaderNodeShaderToRGB"); L(df.outputs[0], sr.inputs[0])
        bw = nt.nodes.new("ShaderNodeRGBToBW"); L(sr.outputs["Color"], bw.inputs[0])
        cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
        el = cr.color_ramp.elements
        el[0].position = 0.0; el[0].color = (*hx(pal[0]), 1)
        el[1].position = 0.18; el[1].color = (*hx(pal[1]), 1)
        e3 = el.new(0.75); e3.color = (*[0.5 * a + 0.5 * b for a, b in zip(hx(pal[1]), hx(pal[2]))], 1)
        L(bw.outputs[0], cr.inputs[0])
        at = nt.nodes.new("ShaderNodeVertexColor"); at.layer_name = "Col"
        sp = nt.nodes.new("ShaderNodeSeparateColor"); L(at.outputs["Color"], sp.inputs[0])
        gt = nt.nodes.new("ShaderNodeMath"); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.6; L(sp.outputs[1], gt.inputs[0])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'
        L(gt.outputs[0], mx.inputs[0]); L(cr.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*hx(pal[2]), 1)
        em = nt.nodes.new("ShaderNodeEmission"); L(mx.outputs[2], em.inputs["Color"])
        out = nt.nodes.new("ShaderNodeOutputMaterial"); L(em.outputs[0], out.inputs[0])
        ob.data.materials.clear()
        ob.data.materials.append(mat)
    sc = bpy.context.scene
    sun = bpy.data.objects.new("gunes", bpy.data.lights.new("gunes", 'SUN'))
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(40), math.radians(10), math.radians(-35))
    sc.collection.objects.link(sun)
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 1400, 800
    sc.eevee.taa_render_samples = 16
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.06, 0.07, 0.09)
    sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'
    kl = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    cikan = []
    for ad, loc, hedef, olcek in acilar:
        _bak(cam, loc, hedef)
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc.render.filepath)
    print("ONIZLEME", cikan)
