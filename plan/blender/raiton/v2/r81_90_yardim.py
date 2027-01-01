# Raiton v2 kart 081-090 yardımcıları (yalnız şekil kurma: kırık kanal, kesitli şerit, metatop gövde, pahlı taş, önizleme).
# Şekillerin kendisi her tekniğin kendi betiğinde (plan/blender/raiton/v2/<id>.py). v2_kit üzerine kurulur.
# Eksen: Blender +Y = tekniğin önü (Godot -Z), +Z = yukarı (Godot +Y).
# Köşe rengi (Raiton ortak.gd şimşek malzemesi): R = kökten uca (0..1), G = dal yoğunluğu (1 ana omurga, 0 ince lif), B = faz, A = çözülme sırası.
# Kanal kesiti: iki dik şerit (X kesit) → yandan bakınca da görünür; UV.y şerit boyunca 0..1 (orta = beyaz çekirdek, kenar = koyu kontur).
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
import bpy, bmesh
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree
from v2_kit import *   # noqa


class Y2:
    """Yap + A (çözülme) kanalı"""
    def __init__(s):
        s.V, s.F, s.R, s.G, s.B, s.A, s.UV = [], [], [], [], [], [], []

    def nokta(s, p, r, g, b, a, uv):
        s.V.append(Vector(p)); s.R.append(r); s.G.append(g); s.B.append(b); s.A.append(a); s.UV.append(uv)
        return len(s.V) - 1

    def ekle(s, o):
        n = len(s.V)
        s.V += [Vector(v) for v in o.V]; s.R += o.R; s.G += o.G; s.B += o.B; s.A += o.A; s.UV += o.UV
        s.F += [tuple(i + n for i in f) for f in o.F]

    def donustur(s, M):
        s.V = [M @ v for v in s.V]
        return s

    def kur(s, ad, sert=False):
        ob = nesne(ad, s.V, s.F, s.R, s.G, s.B, s.UV, A=s.A)
        if sert:
            ob["sert"] = 1
        return ob


def kirik(a, b, n, sapma, rnd, uc_sabit=True, yukari=None):
    """a'dan b'ye n parçalı kırık şimşek yolu: ara noktalar yola dik sapar (uçlar sabit). sapma: yol boyuna oranla"""
    a, b = Vector(a), Vector(b)
    d = b - a
    L = d.length
    t = d.normalized()
    ref = Vector(yukari) if yukari else (Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0)))
    n1 = (ref - t * ref.dot(t)).normalized()
    n2 = t.cross(n1)
    pts = []
    for i in range(n + 1):
        u = i / n
        p = a + d * u
        if 0 < i < n or not uc_sabit:
            s = sapma * L * (0.35 + 0.65 * math.sin(u * math.pi))
            p += n1 * rnd.uniform(-s, s) + n2 * rnd.uniform(-s, s) * 0.8
            p += t * rnd.uniform(-0.25, 0.25) * L / n
        pts.append(p)
    return pts


def kanal(y, pts, w0, w1, G=1.0, B=0.0, A=None, r0=0.0, r1=1.0, yassi=None, tek=False):
    """pts boyunca X kesitli şerit (iki dik şerit). w0 kök, w1 uç genişliği. A: None (=1) ya da (a0, a1).
    yassi: tek şerit normali (yere yatık çizgi için Vector((0,0,1))); tek=True yalnız bir şerit."""
    n = len(pts)
    o = Y2()
    if n < 2:
        return o
    for kat in ([0] if (tek or yassi) else [0, 1]):
        ilk = len(o.V)
        for i, p in enumerate(pts):
            u = i / (n - 1)
            t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
            if yassi is not None:
                yan = t.cross(Vector(yassi)).normalized()
            else:
                ref = Vector((0, 0, 1)) if abs(t.z) < 0.85 else Vector((1, 0, 0))
                yan = t.cross(ref).normalized()
                if kat == 1:
                    yan = t.cross(yan).normalized()
            w = (w0 + (w1 - w0) * u) * 0.5
            a = 1.0 if A is None else A[0] + (A[1] - A[0]) * u
            r = r0 + (r1 - r0) * u
            o.nokta(p - yan * w, r, G, B, a, (u, 0.0))
            o.nokta(p + yan * w, r, G, B, a, (u, 1.0))
        for i in range(n - 1):
            k = ilk + i * 2
            o.F.append((k, k + 1, k + 3, k + 2))
    return o


def simsek(y, a, b, w, rnd, n=7, sapma=0.18, G=1.0, B=None, dal=2, dal_boy=0.4, dal_w=0.45, r0=0.0, r1=1.0, A=None, derin=1):
    """Ana kanal + yan çatallar (rehber 1 / 0.45 / 0.18 kalınlık). Yan dallar kısalıp incelir, G düşer (önce söner)."""
    B = rnd.random() if B is None else B
    pts = kirik(a, b, n, sapma, rnd)
    y.ekle(kanal(y, pts, w, w * 0.35, G, B, A, r0, r1))
    if derin <= 0:
        return pts
    L = (Vector(b) - Vector(a)).length
    for k in range(dal):
        i = rnd.randint(1, max(1, n - 2))
        p0 = pts[i]
        t = (pts[i + 1] - pts[i]).normalized()
        yan = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
        yan = (yan - t * yan.dot(t)).normalized()
        q = p0 + (t * 0.6 + yan * 0.8).normalized() * L * dal_boy * rnd.uniform(0.6, 1.0)
        u0 = r0 + (r1 - r0) * i / n
        simsek(y, p0, q, w * dal_w, rnd, n=max(3, n // 2), sapma=sapma * 1.2, G=G * 0.4, B=B, dal=1 if derin > 1 else 0,
               dal_boy=dal_boy * 0.6, dal_w=0.4, r0=u0, r1=min(1.0, u0 + (r1 - r0) * dal_boy), A=A, derin=derin - 1)
    return pts


# ------------------------------------------------------------------ metatop gövde (yumuşak, kapalı canlı formu)
def metatop(ad, ogeler, cozunurluk=0.05, renk_fn=None, sert=True):
    """ogeler: [(merkez, (rx, ry, rz), dönme_derece(x,y,z) ya da None)] elipsoidler. Yumuşak birleşik gövde → mesh.
    renk_fn(p, n) -> (R, G, B, A). Zaten sık örgü: sert=True (alt bölüm yok)."""
    mb = bpy.data.metaballs.new(ad + "_mb")
    mb.resolution = cozunurluk
    mb.render_resolution = cozunurluk
    mb.threshold = 0.6
    for c, r, don in ogeler:
        e = mb.elements.new()
        e.type = 'ELLIPSOID'
        e.co = Vector(c)
        e.radius = 1.0
        e.size_x, e.size_y, e.size_z = r[0] * 1.8, r[1] * 1.8, r[2] * 1.8   # görünen yarıçap ≈ boyut x 0.56 (ölçüldü)
        e.stiffness = 2.0
        if don:
            e.rotation = (Matrix.Rotation(math.radians(don[2]), 3, 'Z') @ Matrix.Rotation(math.radians(don[1]), 3, 'Y')
                          @ Matrix.Rotation(math.radians(don[0]), 3, 'X')).to_quaternion()
    ob = bpy.data.objects.new(ad + "_mbo", mb)
    bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev)
    bpy.data.objects.remove(ob)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    V = [v.co.copy() for v in me.vertices]
    me.calc_normals_split() if hasattr(me, "calc_normals_split") else None
    N = [v.normal.copy() for v in me.vertices]
    F = [tuple(p.vertices) for p in me.polygons]
    bpy.data.meshes.remove(me)
    R, G, B, A, UV = [], [], [], [], []
    for p, n in zip(V, N):
        r, g, b, a = renk_fn(p, n) if renk_fn else (1.0, 0.3, 0.5, 1.0)
        R.append(r); G.append(g); B.append(b); A.append(a); UV.append((p.x, p.y))
    ob2 = nesne(ad, V, F, R, G, B, UV, A=A)
    if sert:
        ob2["sert"] = 1
    return ob2


def yuzey_yolu(ob, pts, kabar=0.015):
    """noktaları nesnenin yüzeyine (en yakın nokta) yapıştırır, normal yönünde kabar kadar dışarı"""
    bvh = BVHTree.FromPolygons([v.co for v in ob.data.vertices], [p.vertices for p in ob.data.polygons])
    out = []
    for p in pts:
        loc, nrm, _i, _d = bvh.find_nearest(Vector(p))
        out.append(loc + nrm * kabar if loc else Vector(p))
    return out


# ------------------------------------------------------------------ pahlı taş (birkaç temiz geniş düzlem)
def tas(ad, boyut, rnd, basik=0.7, pah=0.18, renk_g=0.5):
    """düzensiz kutu → geniş pahlı kenarlar (temiz düzlemler, gürültü yok). sert (alt bölünmez)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= boyut[0] * rnd.uniform(0.85, 1.15)
        v.co.y *= boyut[1] * rnd.uniform(0.85, 1.15)
        v.co.z *= boyut[2] * rnd.uniform(0.8, 1.2) * basik
    # bir köşeyi kesik düzlemle kırp (kırık yüz)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-4,
                           plane_co=Vector((boyut[0] * 0.25, boyut[1] * 0.2, boyut[2] * 0.2 * basik)),
                           plane_no=Vector((rnd.uniform(0.4, 1), rnd.uniform(0.2, 1), rnd.uniform(0.4, 1))).normalized(), clear_outer=True)
    bmesh.ops.contextual_create(bm, geom=[e for e in bm.edges if e.is_boundary])
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(boyut) * pah, segments=1, affect='EDGES', profile=0.5)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    # düz yüzler: keskin kenarda köşeler ayrılır (oyun köşe normali okur; yoksa taş yumuşak top gibi görünür)
    bmesh.ops.split_edges(bm, edges=[e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(25)])
    me = bpy.data.meshes.new(ad)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = False
    V = [v.co.copy() for v in me.vertices]
    F = [tuple(p.vertices) for p in me.polygons]
    bpy.data.meshes.remove(me)
    zmax = max(v.z for v in V); zmin = min(v.z for v in V)
    R = [1.0] * len(V)
    G = [0.75 if (v.z - zmin) / max(1e-4, zmax - zmin) > 0.7 else renk_g * 0.6 for v in V]
    B = [rnd.random()] * len(V)
    A = [rnd.uniform(0.3, 1.0)] * len(V)
    UV = [(v.x, v.y) for v in V]
    ob = nesne(ad, V, F, R, G, B, UV, A=A)
    ob["sert"] = 1
    for p in ob.data.polygons:
        p.use_smooth = False
    return ob


# ------------------------------------------------------------------ zemin izi dokusu (kırık ışınsal çatlak + kavruk leke)
def catlak_dokusu(S, tohum, kol=7, leke=0.45, renk=(0.07, 0.08, 0.1)):
    rnd = random.Random(tohum)
    kollar = []
    for k in range(kol):
        a = k / kol * math.tau + rnd.uniform(-0.3, 0.3)
        pts = [(0.0, 0.0)]
        r = 0.0
        while r < 0.95:
            r += rnd.uniform(0.08, 0.16)
            a += rnd.uniform(-0.35, 0.35)
            pts.append((math.cos(a) * r, math.sin(a) * r))
        kollar.append(pts)
    px = [0.0] * (S * S * 4)
    for yy in range(S):
        for xx in range(S):
            x = xx / S * 2 - 1; z = yy / S * 2 - 1
            rr = math.hypot(x, z)
            i = (yy * S + xx) * 4
            al = 0.0
            if rr < leke * (1.0 + 0.2 * noise.noise(Vector((x * 3, z * 3, tohum)))):
                al = 0.8
            # çatlak çizgilerine uzaklık
            dmin = 9.0
            for pts in kollar:
                for j in range(len(pts) - 1):
                    ax, az = pts[j]; bx, bz = pts[j + 1]
                    vx, vz = bx - ax, bz - az
                    L2 = vx * vx + vz * vz
                    t = max(0.0, min(1.0, ((x - ax) * vx + (z - az) * vz) / max(L2, 1e-6)))
                    dx, dz = x - (ax + vx * t), z - (az + vz * t)
                    dd = math.hypot(dx, dz) / (1.0 - 0.7 * (j / len(pts)))
                    dmin = min(dmin, dd)
            if dmin < 0.022:
                al = max(al, 0.95)
            if al > 0:
                k = 0.6 if al < 0.9 else 1.0
                px[i:i + 4] = [renk[0] * k, renk[1] * k, renk[2] * k, al]
    return (S, px)


# ------------------------------------------------------------------ önizleme (oyundaki gölgelendiricinin kaba eşi; kamera yuvarlanmaz)
def _hx(h):
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


RPAL = {"E": ["225BD7", "64CFFF", "E8FCFF"], "A": ["224CB8", "4FAFFF", "CBF9FF"], "J": ["335978", "6AD4FF", "EDFAFF"],
        "B": ["090B16", "202344", "B9E6FF"], "V": ["482184", "AC61FF", "F5DFFF"], "G": ["263C67", "559CED", "D9F5FF"],
        "D": ["1656A4", "40C9EF", "D6FFFF"], "L": ["B87117", "FFD647", "FFF6D0"], "F": ["303856", "8497BF", "DDEBFF"]}


def _mat_kanal(ad, pal):
    mat = bpy.data.materials.new(ad)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear(); L = nt.links.new
    uv = nt.nodes.new("ShaderNodeUVMap")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ"); L(uv.outputs[0], sp.inputs[0])
    # m = 1 - |2y - 1|
    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY_ADD'; L(sp.outputs[1], m1.inputs[0]); m1.inputs[1].default_value = 2; m1.inputs[2].default_value = -1
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'ABSOLUTE'; L(m1.outputs[0], m2.inputs[0])
    m3 = nt.nodes.new("ShaderNodeMath"); m3.operation = 'SUBTRACT'; m3.inputs[0].default_value = 1; L(m2.outputs[0], m3.inputs[1])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
    el = cr.color_ramp.elements
    el[0].position = 0.0; el[0].color = (*_hx(pal[0]), 1)
    el[1].position = 0.22; el[1].color = (*_hx(pal[1]), 1)
    e3 = el.new(0.6); e3.color = tuple(c * 1.6 for c in _hx(pal[2])) + (1,)
    L(m3.outputs[0], cr.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission"); L(cr.outputs[0], em.inputs["Color"])
    out = nt.nodes.new("ShaderNodeOutputMaterial"); L(em.outputs[0], out.inputs[0])
    return mat


def _mat_govde(ad, renk3):
    """3 bant (ışık / ana / gölge) toon: diffuse → shader to rgb → sabit rampa"""
    mat = bpy.data.materials.new(ad)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear(); L = nt.links.new
    df = nt.nodes.new("ShaderNodeBsdfDiffuse"); df.inputs["Color"].default_value = (1, 1, 1, 1)
    s2r = nt.nodes.new("ShaderNodeShaderToRGB"); L(df.outputs[0], s2r.inputs[0])
    bw = nt.nodes.new("ShaderNodeRGBToBW"); L(s2r.outputs[0], bw.inputs[0])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
    el = cr.color_ramp.elements
    el[0].position = 0.0; el[0].color = (*_hx(renk3[2]), 1)
    el[1].position = 0.12; el[1].color = (*_hx(renk3[1]), 1)
    e3 = el.new(0.55); e3.color = (*_hx(renk3[0]), 1)
    L(bw.outputs[0], cr.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission"); L(cr.outputs[0], em.inputs["Color"])
    out = nt.nodes.new("ShaderNodeOutputMaterial"); L(em.outputs[0], out.inputs[0])
    return mat


def onizle2(id_, aile="E", yerlesim=None, acilar=None, govde=None, kanal_aile=None):
    """govde: {nesne_adı: [açık, ana, koyu]} ışık alan katı; geri kalanı şimşek kanalı (aile paleti, kanal_aile ile ayrı).
    acilar: [(ad, kamera_konum, hedef, ortho_ölçek)]"""
    govde = govde or {}
    kanal_aile = kanal_aile or {}
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH':
            continue
        ob.data.materials.clear()
        if ob.name in govde:
            ob.data.materials.append(_mat_govde("g_" + ob.name, govde[ob.name]))
        else:
            ob.data.materials.append(_mat_kanal("k_" + ob.name, RPAL[kanal_aile.get(ob.name, aile)]))
    for ad, p in (yerlesim or {}).items():
        if ad in bpy.data.objects:
            bpy.data.objects[ad].location = p
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 1600, 800
    sc.eevee.taa_render_samples = 16
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.16, 0.17, 0.2)
    sc.view_settings.view_transform = 'Standard'
    gun = bpy.data.objects.new("gun", bpy.data.lights.new("gun", 'SUN'))
    gun.data.energy = 3.0
    gun.rotation_euler = (math.radians(40), math.radians(10), math.radians(-35))
    sc.collection.objects.link(gun)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'
    import os
    kl = os.path.join("D:/Naruto 3D Game", "Ekran görüntüleri", "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    cikan = []
    for ad, loc, hedef, olcek in acilar:
        cam.location = Vector(loc)
        f = (Vector(hedef) - Vector(loc)).normalized()
        up = Vector((0, 0, 1)) if abs(f.z) < 0.95 else Vector((0, 1, 0))
        r = f.cross(up).normalized()
        u = r.cross(f)
        cam.matrix_world = Matrix((
            (r.x, u.x, -f.x, loc[0]), (r.y, u.y, -f.y, loc[1]), (r.z, u.z, -f.z, loc[2]), (0, 0, 0, 1)))
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc.render.filepath)
    print("ONIZLEME", cikan)
