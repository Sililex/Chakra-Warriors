# Doton v2 kart 025-032 yardımcıları (yalnız şekil kurma + önizleme; her tekniğin şekli kendi betiğinde).
# v2_kit üzerine:
#   sert(ad, noktalar)      : dışbükey kabuktan geniş, temiz pahlı SERT taş (her yüz kendi köşeleri: düz normal, keskin pah).
#                             R = tabandan yüksekliğe (0 gömülü kök, 1 üst), G = üste bakan yüz / kırık sırt (0.75), B = evre, A = 1.
#   izgara(...)             : fn(u, v) -> (konum, R, G, B, A) ızgara yüzey (yumuşak; dışa aktarmada alt bölünür).
#   onizle_d(id, renkler)   : oyundaki tas()/camur() gölgelendiricisinin kaba eşi (güneş ışığına göre 3 keskin bant + kök bandı +
#                             sırt bandı), 4 açı: on / yan / omuz / ust (dönmeyen kamera).
import bpy, bmesh, math, random, os, datetime
from mathutils import Vector, Matrix, noise
from v2_kit import nesne, Yap, KOK, PALET


def sert(ad, P, b=0.5, sirt_esik=0.55, kok_alt=None, A=None):
    """P: Vector listesi; dışbükey kabuk → yüz başına ayrı köşe (keskin pahlar). kok_alt: R=0 yüksekliği (yoksa en alt nokta)."""
    bm = bmesh.new()
    for p in P:
        bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=list(bm.verts))
    bm.faces.ensure_lookup_table()
    zs = [p.z for p in P]
    z0 = min(zs) if kok_alt is None else kok_alt
    z1 = max(zs)
    V, F, R, G, B, UV, AA = [], [], [], [], [], [], []
    for f in bm.faces:
        n = f.normal
        idx = []
        for v in f.verts:
            p = v.co.copy()
            V.append(p)
            R.append(max(0.0, min(1.0, (p.z - z0) / max(1e-4, z1 - z0))))
            G.append(0.75 if n.z > sirt_esik else (0.45 if n.z > 0.0 else 0.25))
            B.append(b)
            UV.append((p.x, p.y))
            AA.append(1.0 if A is None else A(p))
            idx.append(len(V) - 1)
        F.append(tuple(idx))
    bm.free()
    ob = nesne(ad, V, F, R, G, B, UV, AA)
    for pl in ob.data.polygons:
        pl.use_smooth = False
    ob["sert"] = 1
    return ob


def tas_nokta(rx, ry, rz, n=12, tohum=0.0, alt=0.0, basik=1.0):
    """Elips çevresinde az sayıda nokta (az sayıda geniş yüz): alt = taban kesimi (z >= -rz*alt)"""
    P = []
    altin = 2.399963
    for i in range(n):
        zz = 1 - 2 * (i + 0.5) / n
        r = math.sqrt(max(0.0, 1 - zz * zz))
        a = i * altin + tohum
        k = 1.0 + 0.18 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, zz * 2 + tohum)))
        p = Vector((math.cos(a) * r * rx * k, math.sin(a) * r * ry * k, zz * rz * (basik if zz > 0 else 1.0)))
        if alt > 0:
            p.z = max(p.z, -rz * alt)
        P.append(p)
    return P


def izgara(ad, nu, nv, fn, kapali_v=False):
    """fn(u, v) -> (Vector, R, G, B, A); u 0..1 (nu+1 nokta), v 0..1 (kapali_v: v çevresel)"""
    V, F, R, G, B, UV, A = [], [], [], [], [], [], []
    mv = nv if kapali_v else nv + 1
    for i in range(nu + 1):
        for j in range(mv):
            u, v = i / nu, j / nv
            p, r, g, b, a = fn(u, v)
            V.append(Vector(p)); R.append(r); G.append(g); B.append(b); A.append(a); UV.append((u, v))
    for i in range(nu):
        for j in range(nv):
            j2 = (j + 1) % mv if kapali_v else j + 1
            F.append((i * mv + j, i * mv + j2, (i + 1) * mv + j2, (i + 1) * mv + j))
    return nesne(ad, V, F, R, G, B, UV, A)


def _hx(h):
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


def _mat(ad, pal, camur=False):
    mat = bpy.data.materials.new("m_" + ad)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    L = nt.links.new
    df = nt.nodes.new("ShaderNodeBsdfDiffuse"); df.inputs["Color"].default_value = (1, 1, 1, 1)
    s2r = nt.nodes.new("ShaderNodeShaderToRGB"); L(df.outputs[0], s2r.inputs[0])
    bw = nt.nodes.new("ShaderNodeRGBToBW"); L(s2r.outputs["Color"], bw.inputs[0])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
    el = cr.color_ramp.elements
    el[0].position = 0.0; el[0].color = (*_hx(pal[2]), 1)
    el[1].position = 0.12; el[1].color = (*_hx(pal[1]), 1)
    e3 = el.new(0.55); e3.color = (*_hx(pal[0]), 1)
    L(bw.outputs[0], cr.inputs[0])
    at = nt.nodes.new("ShaderNodeVertexColor"); at.layer_name = "Col"
    sp = nt.nodes.new("ShaderNodeSeparateColor"); L(at.outputs["Color"], sp.inputs[0])
    # kök bandı: R < 0.18 → koyu
    k1 = nt.nodes.new("ShaderNodeMath"); k1.operation = 'LESS_THAN'; L(sp.outputs[0], k1.inputs[0]); k1.inputs[1].default_value = 0.18 if not camur else 0.2
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; L(k1.outputs[0], mx.inputs[0])
    L(cr.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*_hx(pal[2]), 1)
    out_c = mx.outputs[2]
    if not camur:
        s1 = nt.nodes.new("ShaderNodeMath"); s1.operation = 'GREATER_THAN'; L(sp.outputs[1], s1.inputs[0]); s1.inputs[1].default_value = 0.62
        s2 = nt.nodes.new("ShaderNodeMath"); s2.operation = 'MULTIPLY'; L(s1.outputs[0], s2.inputs[0]); s2.inputs[1].default_value = 0.45
        mx2 = nt.nodes.new("ShaderNodeMix"); mx2.data_type = 'RGBA'; L(s2.outputs[0], mx2.inputs[0])
        L(out_c, mx2.inputs[6]); mx2.inputs[7].default_value = (*_hx(pal[0]), 1)
        out_c = mx2.outputs[2]
    em = nt.nodes.new("ShaderNodeEmission"); L(out_c, em.inputs["Color"])
    out = nt.nodes.new("ShaderNodeOutputMaterial"); L(em.outputs[0], out.inputs[0])
    return mat


def onizle_d(id_, aile="dT", renkler=None, camurlar=(), yerlesim=None, acilar=None, gizle=()):
    """renkler: {nesne: aile}; camurlar: camur gibi (sırt bandı yok) boyanacak nesneler. acilar: [(ad, konum, hedef, olcek)]"""
    renkler = renkler or {}
    for ad, p in (yerlesim or {}).items():
        if ad in bpy.data.objects:
            bpy.data.objects[ad].location = p
    for ad in gizle:
        if ad in bpy.data.objects:
            bpy.data.objects[ad].hide_render = True
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH':
            continue
        pal = PALET[renkler.get(ob.name, aile)]
        ob.data.materials.clear()
        ob.data.materials.append(_mat(ob.name, pal, ob.name in camurlar or ob.name.startswith("camur")))
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 1400, 800
    sc.eevee.taa_render_samples = 16
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.05, 0.06, 0.09)
    sc.view_settings.view_transform = 'Standard'
    gn = bpy.data.objects.new("gunes", bpy.data.lights.new("gunes", 'SUN'))
    sc.collection.objects.link(gn)
    gn.data.energy = 4.0
    gn.rotation_euler = (math.radians(50), math.radians(10), math.radians(35))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'
    kl = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    cikan = []
    for ad, loc, hedef, olcek in acilar:
        cam.location = loc
        d = (Vector(hedef) - Vector(loc)).normalized()
        yuk = Vector((0, 0, 1)) if abs(d.z) < 0.98 else Vector((0, 1, 0))
        x = d.cross(yuk).normalized()
        y = x.cross(d).normalized()
        cam.matrix_world = Matrix((
            (x.x, y.x, -d.x, loc[0]),
            (x.y, y.y, -d.y, loc[1]),
            (x.z, y.z, -d.z, loc[2]),
            (0, 0, 0, 1)))
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc.render.filepath)
    print("ONIZLEME", cikan)


def dort_aci(merkez, uzak, olcek):
    """on (-Y'den), yan (+X'ten), omuz (arkadan yukarıdan), ust"""
    m = Vector(merkez)
    return [("on", tuple(m + Vector((0, -uzak, uzak * 0.25))), tuple(m), olcek),
            ("yan", tuple(m + Vector((uzak, 0, uzak * 0.2))), tuple(m), olcek),
            ("omuz", tuple(m + Vector((uzak * 0.35, -uzak * 0.9, uzak * 0.55))), tuple(m + Vector((0, uzak * 0.3, 0))), olcek * 1.2),
            ("ust", tuple(m + Vector((0, -0.01, uzak * 1.5))), tuple(m), olcek)]
