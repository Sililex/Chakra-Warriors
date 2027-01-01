# Doton v2 kart 065-072 yardımcıları (yalnız şekil kurma araçları; her tekniğin şekli kendi betiğinde).
# - sert(): dışbükey zarftan GENİŞ temiz düzlemli kaya + tek pah (bevel 1 bölüm) + kenar ayırma (düz normal) → "tas_" adlı, alt bölünmez
# - renk(): köşe rengi R (kök 0 → dış 1), G (pah / kırık sırt ≥0.62), B (evre), A (çözülme sırası)
# - onizle_d(): oyundaki taş / çamur gölgelendiricisinin kaba eşi (3 keskin ışık bandı + koyu kök + açık sırt), kamera yukarısı düzgün
import bpy, bmesh, math, random, os, datetime
from mathutils import Vector, Matrix, noise
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import KOK, PALET, nesne, Yap


def _yaz_renk(me, fn):
    """fn(köşe_konumu, yüz_normali, pah_mı) -> (r, g, b, a); köşe başına (POINT), kenar ayrılmış meshte yüz başına doğru"""
    if "Col" in me.color_attributes:
        me.color_attributes.remove(me.color_attributes["Col"])
    vc = me.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
    pah = me.attributes.get("pah")
    vyuz = {}
    for p in me.polygons:
        ph = bool(pah.data[p.index].value) if pah else False
        for vi in p.vertices:
            if vi not in vyuz or ph:
                vyuz[vi] = (p.normal.copy(), ph)
    for v in me.vertices:
        n, ph = vyuz.get(v.index, (v.normal, False))
        vc.data[v.index].color = fn(v.co.copy(), n, ph)


def sert(ad, noktalar, pah=0.06, renk_fn=None, birlestir_aci=4.0, ayir=True):
    """noktalar: Vector listesi (dışbükey zarf alınır). pah: kenar pahı (m). renk_fn(p, n, pah_mi) -> (r,g,b,a)"""
    bm = bmesh.new()
    for p in noktalar:
        bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts[:])
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(birlestir_aci), verts=bm.verts[:], edges=bm.edges[:])
    bm.normal_update()
    pl = bm.faces.layers.int.new("pah")
    if pah > 0:
        r = bmesh.ops.bevel(bm, geom=bm.edges[:] + bm.verts[:], offset=pah, offset_type='OFFSET', segments=1, profile=0.5, affect='EDGES', clamp_overlap=True)
        for f in r.get("faces", []):
            f[pl] = 1
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    me = bpy.data.meshes.new(ad)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(ad, me)
    bpy.context.scene.collection.objects.link(ob)
    ob["sert"] = 1
    if ayir:
        _kenar_ayir(ob)
    _yaz_renk(ob.data, renk_fn or varsayilan_renk(noktalar))
    for p in ob.data.polygons:
        p.use_smooth = False
    return ob


def sert_bm(ad, bm, pah=0.05, renk_fn=None, ayir=True, kenar=None):
    """hazır bmesh'ten (prizma vb.) pahlı sert parça. kenar: pahlanacak kenar listesi (None = hepsi)"""
    bm.normal_update()
    pl = bm.faces.layers.int.get("pah") or bm.faces.layers.int.new("pah")
    if pah > 0:
        ed = kenar if kenar is not None else bm.edges[:]
        r = bmesh.ops.bevel(bm, geom=ed, offset=pah, offset_type='OFFSET', segments=1, profile=0.5, affect='EDGES', clamp_overlap=True)
        for f in r.get("faces", []):
            f[pl] = 1
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    me = bpy.data.meshes.new(ad)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(ad, me)
    bpy.context.scene.collection.objects.link(ob)
    ob["sert"] = 1
    if ayir:
        _kenar_ayir(ob)
    pts = [v.co.copy() for v in ob.data.vertices]
    _yaz_renk(ob.data, renk_fn or varsayilan_renk(pts))
    for p in ob.data.polygons:
        p.use_smooth = False
    return ob


def _kenar_ayir(ob, aci=28.0):
    bpy.context.view_layer.objects.active = ob
    md = ob.modifiers.new("es", 'EDGE_SPLIT')
    md.split_angle = math.radians(aci)
    md.use_edge_sharp = False
    with bpy.context.temp_override(object=ob, active_object=ob):
        bpy.ops.object.modifier_apply(modifier="es")


def varsayilan_renk(noktalar, evre=None, a_fn=None):
    zs = [p.z for p in noktalar]
    z0, z1 = min(zs), max(zs)
    ev = random.random() if evre is None else evre
    def fn(p, n, ph):
        h = (p.z - z0) / max(1e-3, z1 - z0)
        r = min(1.0, 0.12 + h * 1.3)
        g = 0.82 if ph else (0.66 if n.z > 0.72 else 0.3)
        a = a_fn(p) if a_fn else 0.25 + 0.75 * (1.0 - h)
        return (r, g, ev, a)
    return fn


def kutu_bm(x0, x1, y0, y1, z0, z1, ust_daral=0.0):
    """eksen hizalı kutu (bmesh); ust_daral: üst yüzün X / Y'de içe çekilmesi (m)"""
    bm = bmesh.new()
    d = ust_daral
    P = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
         (x0 + d, y0 + d, z1), (x1 - d, y0 + d, z1), (x1 - d, y1 - d, z1), (x0 + d, y1 - d, z1)]
    v = [bm.verts.new(p) for p in P]
    for f in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
        bm.faces.new([v[i] for i in f])
    return bm


def prizma_bm(halka_alt, halka_ust):
    """iki halka (aynı köşe sayısı, Vector) arası kapalı prizma"""
    bm = bmesh.new()
    n = len(halka_alt)
    a = [bm.verts.new(p) for p in halka_alt]
    b = [bm.verts.new(p) for p in halka_ust]
    bm.faces.new(list(reversed(a)))
    bm.faces.new(b)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([a[i], a[j], b[j], b[i]])
    return bm


def say(ob):
    ob.data.calc_loop_triangles()
    return len(ob.data.loop_triangles)


# ------------------------------------------------------------------ önizleme
def _hx(h):
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


def _mat(ad, pal, camur=False):
    c0, c1, c2 = [_hx(h) for h in pal]
    m = bpy.data.materials.new(ad)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    L = nt.links.new
    df = nt.nodes.new("ShaderNodeBsdfDiffuse"); df.inputs["Color"].default_value = (1, 1, 1, 1)
    s2r = nt.nodes.new("ShaderNodeShaderToRGB"); L(df.outputs[0], s2r.inputs[0])
    bw = nt.nodes.new("ShaderNodeRGBToBW"); L(s2r.outputs[0], bw.inputs[0])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
    el = cr.color_ramp.elements
    el[0].position = 0.0; el[0].color = (*c2, 1)
    el[1].position = 0.12; el[1].color = (*c1, 1)
    e3 = el.new(0.62 if not camur else 0.7); e3.color = (*c0, 1)
    L(bw.outputs[0], cr.inputs[0])
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "Col"
    sp = nt.nodes.new("ShaderNodeSeparateColor"); L(at.outputs["Color"], sp.inputs[0])
    # kök: R < 0.18 → koyu
    kk = nt.nodes.new("ShaderNodeMath"); kk.operation = 'LESS_THAN'; L(sp.outputs[0], kk.inputs[0]); kk.inputs[1].default_value = 0.18
    k2 = nt.nodes.new("ShaderNodeMath"); k2.operation = 'MULTIPLY'; L(kk.outputs[0], k2.inputs[0]); k2.inputs[1].default_value = 0.7
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; L(k2.outputs[0], mx.inputs[0]); L(cr.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*c2, 1)
    son = mx
    if not camur:
        sg = nt.nodes.new("ShaderNodeMath"); sg.operation = 'GREATER_THAN'; L(sp.outputs[1], sg.inputs[0]); sg.inputs[1].default_value = 0.62
        s2 = nt.nodes.new("ShaderNodeMath"); s2.operation = 'MULTIPLY'; L(sg.outputs[0], s2.inputs[0]); s2.inputs[1].default_value = 0.45
        m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = 'RGBA'; L(s2.outputs[0], m2.inputs[0]); L(mx.outputs[2], m2.inputs[6]); m2.inputs[7].default_value = (*c0, 1)
        son = m2
    em = nt.nodes.new("ShaderNodeEmission"); L(son.outputs[2], em.inputs["Color"])
    out = nt.nodes.new("ShaderNodeOutputMaterial"); L(em.outputs[0], out.inputs[0])
    return m


def onizle_d(id_, aile="dT", acilar=None, renkler=None, camurlar=(), zemin=True, ek=""):
    """renkler: {nesne_adı: palet kodu ("dM"...)}; camurlar: çamur malzemesi alacak nesne adları. acilar: [(ad, konum, hedef, ortho)]"""
    renkler = renkler or {}
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH':
            continue
        pk = renkler.get(ob.name, aile)
        ob.data.materials.clear()
        ob.data.materials.append(_mat("m_" + ob.name, PALET[pk], ob.name in camurlar))
    sc = bpy.context.scene
    if zemin:
        bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -0.002))
        z = bpy.context.active_object
        zm = bpy.data.materials.new("zemin"); zm.use_nodes = True
        bs = zm.node_tree.nodes["Principled BSDF"]; bs.inputs["Base Color"].default_value = (0.09, 0.11, 0.07, 1); bs.inputs["Roughness"].default_value = 1
        z.data.materials.append(zm)
    sun = bpy.data.objects.new("gunes", bpy.data.lights.new("gunes", 'SUN'))
    sun.data.energy = 4.0
    sun.rotation_euler = (math.radians(50), math.radians(15), math.radians(-35))
    sc.collection.objects.link(sun)
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 1600, 800
    sc.eevee.taa_render_samples = 16
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.02, 0.025, 0.03)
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
        sc.render.filepath = os.path.join(kl, "BLENDER_%s%s_%s.png" % (id_, ek, ad))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc.render.filepath)
    print("ONIZLEME", cikan)
