# Raiton v2 kart 091-100 yardımcıları (yalnız geometri kurma / önizleme; her tekniğin şekli kendi betiğinde).
# Kullanım: sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2"); sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
#           from v2_kit import *; from r91_yardim import *
# Eksen: Blender +Y = ileri (Godot -Z), +Z = yukarı. Köşe rengi (Raiton rehberi): R kökten uca, G dal yoğunluğu (1 ana, 0 lif), B faz, A çözülme.
# Elektrik kanalı: iki dik, iki yüzlü dar şerit (yandan bakınca kaybolmaz); UV.y şerit kesiti (0..1: kontur / ana / çekirdek).
import bpy, math, random, os
from mathutils import Vector, Matrix, noise
import v2_kit


class Y2:
    """Yap + A (çözülme) kanalı"""
    def __init__(s):
        s.V, s.F, s.R, s.G, s.B, s.A, s.UV = [], [], [], [], [], [], []

    def nokta(s, p, r, g, b, a, uv):
        s.V.append(Vector(p)); s.R.append(r); s.G.append(g); s.B.append(b); s.A.append(a); s.UV.append(uv)
        return len(s.V) - 1

    def ekle(s, o):
        n = len(s.V)
        s.V += o.V; s.R += o.R; s.G += o.G; s.B += o.B; s.A += o.A; s.UV += o.UV
        s.F += [tuple(i + n for i in f) for f in o.F]
        return s

    def kur(s, ad, sert=False):
        ob = v2_kit.nesne(ad, s.V, s.F, s.R, s.G, s.B, s.UV, A=s.A)
        if sert:
            ob["sert"] = 1
        return ob

    def tasi(s, M=None, kay=(0, 0, 0)):
        M = M or Matrix.Identity(3)
        s.V = [M @ v + Vector(kay) for v in s.V]
        if M.determinant() < 0:
            s.F = [tuple(reversed(f)) for f in s.F]
        return s


def don(x=0, y=0, z=0):
    return (Matrix.Rotation(math.radians(z), 3, 'Z') @ Matrix.Rotation(math.radians(y), 3, 'Y') @ Matrix.Rotation(math.radians(x), 3, 'X'))


def uzunluk(yol):
    L = [0.0]
    for i in range(1, len(yol)):
        L.append(L[-1] + (yol[i] - yol[i - 1]).length)
    return L


def cr(pts, n):
    """Catmull-Rom: az anahtardan yumuşak eğri (n nokta)"""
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


def kirik(p0, p1, n, sapma, egim=None, uc_sabit=True):
    """Kırık şimşek yolu: p0→p1 arası n nokta, ana kırıklar dik yönde (uçlar sabit). egim: tercih edilen yan yön"""
    p0, p1 = Vector(p0), Vector(p1)
    d = (p1 - p0)
    t = d.normalized()
    ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
    s1 = t.cross(ref).normalized()
    s2 = t.cross(s1).normalized()
    out = []
    for i in range(n):
        u = i / (n - 1)
        p = p0 + d * u
        if 0 < i < n - 1 or not uc_sabit:
            zarf = math.sin(u * math.pi) ** 0.6
            a = random.uniform(-1, 1) * sapma * zarf
            b = random.uniform(-1, 1) * sapma * zarf
            p = p + s1 * a + s2 * b
            if egim is not None:
                p = p + Vector(egim) * sapma * zarf * 0.6
        out.append(p)
    return out


def kanal(yol, gen, g=1.0, faz=0.0, a=1.0, r0=0.0, r1=1.0, uc=0.35, kok=1.0, capraz=True, af=None):
    """Elektrik kanalı: yol boyunca iki dik dar şerit (X kesit). gen: kökteki genişlik, uca doğru 'uc' oranına incelir.
    af(u) -> A (çözülme sırası) isteğe bağlı."""
    y = Y2()
    n = len(yol)
    L = uzunluk(yol)
    T = L[-1] or 1.0
    t0 = (yol[1] - yol[0]).normalized()
    ref = Vector((0, 0, 1)) if abs(t0.z) < 0.9 else Vector((1, 0, 0))
    nrm = (ref - t0 * ref.dot(t0)).normalized()
    satir = []
    for i in range(n):
        u = L[i] / T
        t = (yol[min(i + 1, n - 1)] - yol[max(i - 1, 0)]).normalized()
        nrm = (nrm - t * nrm.dot(t)).normalized()
        bn = t.cross(nrm).normalized()
        w = gen * (kok + (uc - kok) * u) * 0.5
        R = r0 + (r1 - r0) * u
        A = af(u) if af else a
        k = []
        for s in ((nrm, bn) if capraz else (nrm,)):
            k.append((y.nokta(yol[i] - s * w, R, g, faz, A, (u, 0.0)), y.nokta(yol[i] + s * w, R, g, faz, A, (u, 1.0))))
        satir.append(k)
    for i in range(n - 1):
        for j in range(len(satir[i])):
            a0, b0 = satir[i][j]
            a1, b1 = satir[i + 1][j]
            y.F.append((a0, b0, b1, a1))
    return y


def serit(yol, gen_fn, yan_fn, g=1.0, faz=0.0, af=None, r0=0.0, r1=1.0):
    """Tek yassı bant (savurma izi, hız şeridi): yan_fn(i, u) -> yan birim vektör; UV.y bant enine (0 iç kenar, 1 dış kenar)"""
    y = Y2()
    n = len(yol)
    L = uzunluk(yol)
    T = L[-1] or 1.0
    satir = []
    for i in range(n):
        u = L[i] / T
        s = Vector(yan_fn(i, u)).normalized()
        w = gen_fn(u)
        R = r0 + (r1 - r0) * u
        A = af(u) if af else 1.0
        satir.append((y.nokta(yol[i], R, g, faz, A, (u, 0.0)), y.nokta(yol[i] + s * w, R, g, faz, A, (u, 1.0))))
    for i in range(n - 1):
        a0, b0 = satir[i]
        a1, b1 = satir[i + 1]
        y.F.append((a0, b0, b1, a1))
    return y


def dallar(ana, adet, boy, sapma, gen, g=0.45, tohum=None, n=6, u0=0.15, u1=0.85, faz=None, r_ana=(0.0, 1.0), af=None):
    """Ana yoldan kısa kırık dallar (uca doğru kısalır). R ana yoldaki yerden devam eder."""
    y = Y2()
    L = uzunluk(ana)
    T = L[-1] or 1.0
    for k in range(adet):
        u = random.uniform(u0, u1)
        i = min(len(ana) - 2, max(1, int(u * (len(ana) - 1))))
        p = ana[i]
        t = (ana[i + 1] - ana[i - 1]).normalized()
        yan = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1)))
        yan = (yan - t * yan.dot(t)).normalized()
        d = (t * 0.7 + yan * 0.8).normalized()
        b = boy * (1.0 - 0.5 * u) * random.uniform(0.6, 1.1)
        yol = kirik(p, p + d * b, n, sapma * b, uc_sabit=False)
        yol[0] = p
        ru = r_ana[0] + (r_ana[1] - r_ana[0]) * L[i] / T
        y.ekle(kanal(yol, gen, g=g, faz=random.random() if faz is None else faz, r0=ru, r1=min(1.0, ru + 0.25), uc=0.2, af=af))
    return y


def kesek(ad, r, tohum, basik=0.7, pah=0.22):
    """Temiz pahlı kesek / taş (az ve geniş düzlem; bölünmez, ad 'sert' bayraklı). G = ışık alan sırt, R = 1 dış yüz"""
    random.seed(tohum)
    bpy.ops.mesh.primitive_cube_add(size=2.0 * r)
    ob = bpy.context.active_object
    ob.name = ad
    ob.data.name = ad
    for v in ob.data.vertices:
        v.co.x *= random.uniform(0.7, 1.25)
        v.co.y *= random.uniform(0.7, 1.25)
        v.co.z *= basik * random.uniform(0.75, 1.15)
    md = ob.modifiers.new("b", 'BEVEL')
    md.width = r * pah
    md.segments = 1
    md.limit_method = 'NONE'
    bpy.ops.object.modifier_apply(modifier="b")
    ob.rotation_euler = (random.uniform(-0.3, 0.3), random.uniform(-0.3, 0.3), random.uniform(0, 6.28))
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    me = ob.data
    vc = me.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
    for i, v in enumerate(me.vertices):
        g = 1.0 if v.normal.z > 0.35 else 0.0
        vc.data[i].color = (1.0, g, random.random(), 1.0)
    for p in me.polygons:
        p.use_smooth = False
    ob["sert"] = 1
    return ob


def onizle_r(id_, renkler, yerlesim=None, acilar=None, cozunurluk=(1400, 700)):
    """Raiton önizlemesi: elektrik nesneleri UV.y kesitiyle 3 keskin bant (oyundaki kanal gölgelendiricisinin eşi),
    katı nesneler ışık alan 3 bant. renkler: {nesne: (["koyu","ana","açık"], 'e'|'k')}; listede olmayan 'e' + ilk palet."""
    def hx(h):
        return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))
    vars_ = renkler.get("*")
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH':
            continue
        pal, tur = renkler.get(ob.name, vars_)
        mat = bpy.data.materials.new("m_" + ob.name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        L = nt.links.new
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        cr_ = nt.nodes.new("ShaderNodeValToRGB"); cr_.color_ramp.interpolation = 'CONSTANT'
        el = cr_.color_ramp.elements
        el[0].position = 0.0; el[0].color = (*hx(pal[0]), 1)
        el[1].position = 0.22; el[1].color = (*hx(pal[1]), 1)
        e3 = el.new(0.6); e3.color = (*hx(pal[2]), 1)
        if tur == 'e':
            uvn = nt.nodes.new("ShaderNodeUVMap")
            sp = nt.nodes.new("ShaderNodeSeparateXYZ"); L(uvn.outputs[0], sp.inputs[0])
            m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY_ADD'; L(sp.outputs[1], m1.inputs[0]); m1.inputs[1].default_value = 2.0; m1.inputs[2].default_value = -1.0
            m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'ABSOLUTE'; L(m1.outputs[0], m2.inputs[0])
            m3 = nt.nodes.new("ShaderNodeMath"); m3.operation = 'SUBTRACT'; m3.inputs[0].default_value = 1.0; L(m2.outputs[0], m3.inputs[1])
            L(m3.outputs[0], cr_.inputs[0])
            em = nt.nodes.new("ShaderNodeEmission"); L(cr_.outputs[0], em.inputs["Color"])
            L(em.outputs[0], out.inputs[0])
            mat.use_backface_culling = False
        else:
            df = nt.nodes.new("ShaderNodeBsdfDiffuse"); df.inputs["Color"].default_value = (*hx(pal[1]), 1)
            s2r = nt.nodes.new("ShaderNodeShaderToRGB"); L(df.outputs[0], s2r.inputs[0])
            bw = nt.nodes.new("ShaderNodeRGBToBW"); L(s2r.outputs[0], bw.inputs[0])
            cr2 = nt.nodes.new("ShaderNodeValToRGB"); cr2.color_ramp.interpolation = 'CONSTANT'
            e = cr2.color_ramp.elements
            e[0].position = 0.0; e[0].color = (*hx(pal[2]), 1)
            e[1].position = 0.05; e[1].color = (*hx(pal[1]), 1)
            e4 = e.new(0.25); e4.color = (*hx(pal[0]), 1)
            L(bw.outputs[0], cr2.inputs[0])
            em = nt.nodes.new("ShaderNodeEmission"); L(cr2.outputs[0], em.inputs["Color"])
            L(em.outputs[0], out.inputs[0])
        ob.data.materials.clear()
        ob.data.materials.append(mat)
    for ad, p in (yerlesim or {}).items():
        if ad in bpy.data.objects:
            bpy.data.objects[ad].location = p
    sc = bpy.context.scene
    sun = bpy.data.objects.new("gunes", bpy.data.lights.new("gunes", 'SUN'))
    sun.data.energy = 3.0
    sun.rotation_euler = (0.7, 0.2, 0.6)
    sc.collection.objects.link(sun)
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = cozunurluk
    sc.eevee.taa_render_samples = 8
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.05, 0.06, 0.09)
    sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'
    kl = os.path.join(v2_kit.KOK, "Ekran görüntüleri", "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    cikan = []
    for ad, loc, hedef, olcek in acilar:
        cam.location = loc
        f = (Vector(hedef) - Vector(loc)).normalized()
        up = Vector((0, 0, 1)) if abs(f.z) < 0.95 else Vector((0, 1, 0))
        x = f.cross(up).normalized()
        yv = x.cross(f).normalized()
        cam.matrix_world = Matrix((
            (x.x, yv.x, -f.x, loc[0]), (x.y, yv.y, -f.y, loc[1]), (x.z, yv.z, -f.z, loc[2]), (0, 0, 0, 1)))
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc.render.filepath)
    print("ONIZLEME", cikan)
