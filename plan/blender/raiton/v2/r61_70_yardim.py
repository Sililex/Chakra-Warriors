# Raiton v2 kart 061-070 yardımcıları (yalnız şekil kurma araçları; her tekniğin şekli kendi betiğinde).
# Eksen: Blender +Y = önü (Godot -Z), +Z = yukarı. Köşe rengi (raiton_v2/ortak.gd): R = kökten uca, G = dal yoğunluğu
# (1 ana omurga, 0 ince lif), B = faz, A = çözülme sırası (yüksek = en son söner). UV.y = şerit kesiti (0 kenar, 0.5 orta, 1 kenar).
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import *
from v2_kit import KOK
import bpy, bmesh
from mathutils import Vector, Quaternion, Matrix
from mathutils.bvhtree import BVHTree


class Y:
    def __init__(s):
        s.V, s.F, s.R, s.G, s.B, s.A, s.UV = [], [], [], [], [], [], []

    def n(s, p, r, g, b, a, uv):
        s.V.append(Vector(p)); s.R.append(r); s.G.append(g); s.B.append(b); s.A.append(a); s.UV.append(uv)
        return len(s.V) - 1

    def ekle(s, o):
        k = len(s.V)
        s.V += o.V; s.R += o.R; s.G += o.G; s.B += o.B; s.A += o.A; s.UV += o.UV
        s.F += [tuple(i + k for i in f) for f in o.F]

    def kur(s, ad):
        return nesne(ad, s.V, s.F, s.R, s.G, s.B, s.UV, A=s.A)


def kirik(p0, p1, n, genlik, uc=True, yan=None):
    """p0 -> p1 kırık çizgi (n parça). Ana kırıklar seyrek ve keskin; uçlar sabit."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    t = d.normalized()
    ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
    a = t.cross(ref).normalized()
    b = t.cross(a).normalized()
    pts = []
    for i in range(n + 1):
        u = i / n
        p = p0 + d * u
        if 0 < i < n or not uc:
            z = genlik * (0.35 + 0.65 * math.sin(math.pi * u))
            p = p + a * random.uniform(-1, 1) * z + b * random.uniform(-1, 1) * z * (yan if yan is not None else 1.0)
        pts.append(p)
    return pts


def _cerceve(pts):
    n = len(pts)
    T = []
    for i in range(n):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)])
        T.append(t.normalized() if t.length > 1e-6 else Vector((0, 1, 0)))
    ref = Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((1, 0, 0))
    nr = (ref - T[0] * ref.dot(T[0])).normalized()
    N = []
    for i in range(n):
        nr = (nr - T[i] * nr.dot(T[i]))
        nr = nr.normalized() if nr.length > 1e-6 else T[i].orthogonal().normalized()
        N.append(nr.copy())
    return T, N


def serit(y, pts, w, g=1.0, b=0.0, a=1.0, r0=0.0, r1=1.0, kat=2, sivri=(0.35, 0.15), aci0=0.0):
    """Kırık çizgi boyunca kesişen iki yüzlü dar şeritler (yandan da görünür). w: genişlik ya da w(u).
    sivri: (kök inceliği, uç inceliği) oranı; a: sabit ya da a(u)."""
    pts = [Vector(p) for p in pts]
    L = [0.0]
    for i in range(1, len(pts)):
        L.append(L[-1] + (pts[i] - pts[i - 1]).length)
    T, N = _cerceve(pts)
    for k in range(kat):
        ang = aci0 + k * math.pi / kat
        sira = []
        for i, p in enumerate(pts):
            u = L[i] / max(L[-1], 1e-6)
            bn = T[i].cross(N[i])
            yan = N[i] * math.cos(ang) + bn * math.sin(ang)
            ww = w(u) if callable(w) else w
            if sivri:
                ww *= min(1.0, sivri[0] + (1 - sivri[0]) * min(1.0, u / 0.12)) * min(1.0, sivri[1] + (1 - sivri[1]) * min(1.0, (1 - u) / 0.2))
            r = r0 + (r1 - r0) * u
            aa = a(u) if callable(a) else a
            i0 = y.n(p - yan * ww * 0.5, r, g, b, aa, (u, 0.0))
            i1 = y.n(p + yan * ww * 0.5, r, g, b, aa, (u, 1.0))
            sira.append((i0, i1))
        for i in range(len(sira) - 1):
            a0, a1 = sira[i]
            b0, b1 = sira[i + 1]
            y.F.append((a0, b0, b1, a1))
    return y


def dal(y, ana, adet, boy, w, r_ana=(0.0, 1.0), g=0.35, b=None, a=0.4, ileri=0.6, acik=0.9, parca=4, genlik=0.25, aralik=(0.12, 0.9), geri=False):
    """Ana çizgiden çıkan kısa yan çatallar (incelen). geri=True: çatal geriye (köke) doğru açılır."""
    ana = [Vector(p) for p in ana]
    L = [0.0]
    for i in range(1, len(ana)):
        L.append(L[-1] + (ana[i] - ana[i - 1]).length)
    T, N = _cerceve(ana)
    for _ in range(adet):
        u = random.uniform(*aralik)
        s = u * L[-1]
        i = max(1, min(len(ana) - 1, next((j for j in range(len(L)) if L[j] >= s), len(L) - 1)))
        f = (s - L[i - 1]) / max(L[i] - L[i - 1], 1e-6)
        p = ana[i - 1].lerp(ana[i], f)
        t = T[i]
        bn = t.cross(N[i])
        th = random.uniform(0, math.tau)
        yan = N[i] * math.cos(th) + bn * math.sin(th)
        d = (t * (ileri * (-1 if geri else 1)) + yan * acik).normalized()
        q = kirik(p, p + d * boy * random.uniform(0.7, 1.2), parca, genlik * boy)
        r = r_ana[0] + (r_ana[1] - r_ana[0]) * u
        serit(y, q, w, g=g, b=random.random() if b is None else b, a=a, r0=r, r1=min(1.0, r + 0.08), sivri=(0.6, 0.05))
    return y


def metatop(ad, ogeler, cozunurluk=0.035, esik=0.6):
    """Kapalı organik gövde: metaball öğeleri [(tip, konum, boyut(x,y,z) ya da (yarı_boy, yarıçap), dönüş(Quaternion|None), sertlik)]
    -> pürüzsüz tek mesh (kendi çözünürlüğü, alt bölümsüz)."""
    mb = bpy.data.metaballs.new(ad + "_mb")
    mb.resolution = cozunurluk
    mb.render_resolution = cozunurluk
    mb.threshold = esik
    ob = bpy.data.objects.new(ad + "_mbo", mb)
    bpy.context.scene.collection.objects.link(ob)
    for o in ogeler:
        tip, loc, sz = o[0], o[1], o[2]
        rot = o[3] if len(o) > 3 and o[3] is not None else None
        st = o[4] if len(o) > 4 else 2.0
        e = mb.elements.new()
        e.co = Vector(loc)
        e.stiffness = st
        if tip == "E":
            e.type = 'ELLIPSOID'
            e.radius = 1.0
            e.size_x, e.size_y, e.size_z = sz
        else:
            e.type = 'CAPSULE'
            e.size_x = sz[0]
            e.radius = sz[1]
        if rot is not None:
            e.rotation = rot
    for o2 in bpy.context.view_layer.objects:
        o2.select_set(False)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    yeni = bpy.data.objects.new(ad, me)
    bpy.context.scene.collection.objects.link(yeni)
    for p in me.polygons:
        p.use_smooth = True
    return yeni


def kapsul_yon(a, b):
    """a -> b doğrultusunda kapsül: (merkez, (yarı_boy, -), dönüş)"""
    a, b = Vector(a), Vector(b)
    d = b - a
    q = Vector((1, 0, 0)).rotation_difference(d.normalized())
    return (a + b) * 0.5, d.length * 0.5, q


def kap(a, b, r, st=2.0):
    m, h, q = kapsul_yon(a, b)
    return ("C", m, (h, r), q, st)


def seyrelt(ob, hedef_ucgen):
    me = ob.data
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    if n <= hedef_ucgen:
        return n
    bpy.context.view_layer.objects.active = ob
    md = ob.modifiers.new("dc", 'DECIMATE')
    md.ratio = hedef_ucgen / n
    bpy.ops.object.modifier_apply(modifier="dc")
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.data.calc_loop_triangles()
    return len(ob.data.loop_triangles)


def renk_yaz(ob, fn):
    """fn(konum, normal) -> (R, G, B, A); kapalı gövdeye köşe rengi + UV (u = R)"""
    me = ob.data
    if "Col" in me.color_attributes:
        me.color_attributes.remove(me.color_attributes["Col"])
    vc = me.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
    for i, v in enumerate(me.vertices):
        vc.data[i].color = fn(v.co, v.normal)
    if not me.uv_layers:
        me.uv_layers.new(name="UV")


def yuzeye(ob, pts, dis=0.015):
    """Noktaları gövde yüzeyine oturt (en yakın nokta + normal yönünde biraz dışarı): damarlar deriye yapışık"""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bvh = BVHTree.FromBMesh(bm)
    out = []
    for p in pts:
        loc, nrm, _, _ = bvh.find_nearest(Vector(p))
        out.append(loc + nrm * dis if loc is not None else Vector(p))
    bm.free()
    return out


def hx(h):
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


def onizle3(id_, simsek_pal, govde_pal=None, acilar=None, gizle=(), ozel=None):
    """Önizleme: elektrik şeritleri oyundaki gibi UV.y kesitiyle 3 keskin bant (koyu kenar / ana / beyaz çekirdek, G'ye göre);
    'govde' / 'bacak' / 'kunai' adlı katılar ışık alan 3 bant. simsek_pal: [koyu, ana, açık] HEX. ozel: {nesne: pal}"""
    ozel = ozel or {}
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH':
            continue
        if ob.name in gizle:
            ob.hide_render = True
            continue
        mat = bpy.data.materials.new("m_" + ob.name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        L = nt.links.new
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        katı = any(k in ob.name for k in ("govde", "bacak", "kunai", "metal"))
        if katı:
            pal = ozel.get(ob.name, govde_pal or ["B0B8D0", "505870", "202430"])
            df = nt.nodes.new("ShaderNodeBsdfDiffuse"); df.inputs["Color"].default_value = (1, 1, 1, 1)
            s2r = nt.nodes.new("ShaderNodeShaderToRGB"); L(df.outputs[0], s2r.inputs[0])
            bw = nt.nodes.new("ShaderNodeRGBToBW"); L(s2r.outputs[0], bw.inputs[0])
            cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
            el = cr.color_ramp.elements
            el[0].position = 0.0; el[0].color = (*hx(pal[2]), 1)
            el[1].position = 0.12; el[1].color = (*hx(pal[1]), 1)
            e3 = el.new(0.55); e3.color = (*hx(pal[0]), 1)
            L(bw.outputs[0], cr.inputs[0])
            em = nt.nodes.new("ShaderNodeEmission"); L(cr.outputs[0], em.inputs["Color"])
            L(em.outputs[0], out.inputs[0])
        else:
            pal = ozel.get(ob.name, simsek_pal)
            uv = nt.nodes.new("ShaderNodeUVMap"); uv.uv_map = "UV"
            sp = nt.nodes.new("ShaderNodeSeparateXYZ"); L(uv.outputs[0], sp.inputs[0])
            # m = 1 - |2v - 1|
            m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY_ADD'; L(sp.outputs[1], m1.inputs[0]); m1.inputs[1].default_value = 2.0; m1.inputs[2].default_value = -1.0
            m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'ABSOLUTE'; L(m1.outputs[0], m2.inputs[0])
            m3 = nt.nodes.new("ShaderNodeMath"); m3.operation = 'SUBTRACT'; m3.inputs[0].default_value = 1.0; L(m2.outputs[0], m3.inputs[1])
            cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
            el = cr.color_ramp.elements
            el[0].position = 0.0; el[0].color = (*hx(pal[0]), 1)
            el[1].position = 0.22; el[1].color = (*hx(pal[1]), 1)
            e3 = el.new(0.58); e3.color = tuple(min(1.0, c * 1.0) for c in hx(pal[2])) + (1,)
            L(m3.outputs[0], cr.inputs[0])
            em = nt.nodes.new("ShaderNodeEmission"); L(cr.outputs[0], em.inputs["Color"])
            L(em.outputs[0], out.inputs[0])
        ob.data.materials.clear()
        ob.data.materials.append(mat)
    sc = bpy.context.scene
    sun = bpy.data.objects.new("gunes", bpy.data.lights.new("gunes", 'SUN'))
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(40), math.radians(-25), math.radians(35))
    sun.data.energy = 3.0
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 1600, 800
    sc.eevee.taa_render_samples = 16
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.05, 0.06, 0.09)
    sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'
    kl = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    for ad, loc, hedef, olcek in acilar:
        cam.location = loc
        cam.rotation_euler = (Vector(hedef) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
    print("ONIZLEME tamam", id_)


def yumusat(ob, hedef_ucgen, tekrar=6, guc=0.5):
    """Gövde: seyrelt + Laplace düzleme (düzensiz üçgen gölgesi kalkar). disa_aktar ayrıca bir kez alt böler (ad 'sert' ile başlamamalı)."""
    n = seyrelt(ob, hedef_ucgen)
    bpy.context.view_layer.objects.active = ob
    md = ob.modifiers.new("sm", 'SMOOTH')
    md.factor = guc
    md.iterations = tekrar
    bpy.ops.object.modifier_apply(modifier="sm")
    # alt bölümü burada uygula (damarlar son yüzeye otursun) ve 'sert_' adıyla dışa aktarmada yeniden bölünmesin
    md = ob.modifiers.new("ss", 'SUBSURF')
    md.levels = 1
    md.render_levels = 1
    bpy.ops.object.modifier_apply(modifier="ss")
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.name = "sert_" + ob.name
    ob.data.calc_loop_triangles()
    return len(ob.data.loop_triangles)


def boru(ad, yol, yaricap, m=10):
    """Düzgün tüp (kuyruk, uzuv): yol boyunca halkalar, yaricap(u); iki ucu kapalı. Köşe rengi sonradan renk_yaz ile."""
    y = Y()
    T, N = _cerceve([Vector(p) for p in yol])
    hal = []
    for i, p in enumerate(yol):
        u = i / (len(yol) - 1)
        bn = T[i].cross(N[i])
        r = yaricap(u)
        hal.append([y.n(Vector(p) + (N[i] * math.cos(j / m * math.tau) + bn * math.sin(j / m * math.tau)) * r, u, 0.3, 0.5, 1.0, (u, j / m)) for j in range(m)])
    for i in range(len(hal) - 1):
        for j in range(m):
            y.F.append((hal[i][j], hal[i][(j + 1) % m], hal[i + 1][(j + 1) % m], hal[i + 1][j]))
    a = y.n(Vector(yol[0]) - T[0] * yaricap(0) * 0.6, 0.0, 0.3, 0.5, 1.0, (0, 0.5))
    b = y.n(Vector(yol[-1]) + T[-1] * yaricap(1) * 0.8, 1.0, 0.3, 0.5, 1.0, (1, 0.5))
    for j in range(m):
        y.F.append((hal[0][(j + 1) % m], hal[0][j], a))
        y.F.append((hal[-1][j], hal[-1][(j + 1) % m], b))
    return y.kur(ad)
