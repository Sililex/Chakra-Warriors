# Suiton v2 kart 111-114 yardımcıları (yalnız şekil dönüştürme + ışıklı su önizlemesi; şekiller her tekniğin kendi betiğinde).
# Önizleme oyundaki suiton_v2/ortak.gd su gölgelendiricisinin kaba eşi: normal·ışık → 3 keskin bant, G > 0.6 → köpük rengi.
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
import bpy
from mathutils import Vector, Matrix, noise
from v2_kit import KOK

AILE = {
    "W": ["124667", "289BBF", "C3F4FA"], "D": ["143C60", "258BAA", "ADF4EF"], "J": ["126484", "40C5DE", "E1FFFF"],
    "B": ["5BAECC", "B9F4FF", "F2C7E0"], "K": ["425F73", "8BAFBF", "D9ECEE"], "Y": ["24586A", "5CA69C", "DAF7DA"],
    "R": ["511F39", "953954", "D88C93"], "G": ["085F55", "27BC8A", "C6FFDB"],
}


def donustur(y, olc=(1, 1, 1), don=(0, 0, 0), kay=(0, 0, 0)):
    R = (Matrix.Rotation(math.radians(don[2]), 3, 'Z') @ Matrix.Rotation(math.radians(don[1]), 3, 'Y')
         @ Matrix.Rotation(math.radians(don[0]), 3, 'X'))
    for i, v in enumerate(y.V):
        y.V[i] = R @ Vector((v.x * olc[0], v.y * olc[1], v.z * olc[2])) + Vector(kay)
    if olc[0] * olc[1] * olc[2] < 0:
        y.F = [tuple(reversed(f)) for f in y.F]
    return y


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


def _hx(h):
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


def _mat(ad, pal):
    c0, c1, c2 = (_hx(h) for h in pal)
    mat = bpy.data.materials.new("m_" + ad)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    L = nt.links.new
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = Vector((0.45, -0.55, 0.7)).normalized()
    L(geo.outputs["Normal"], dot.inputs[0])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
    el = cr.color_ramp.elements
    el[0].position = 0.0; el[0].color = (*c0, 1)
    el[1].position = 0.45; el[1].color = (*c1, 1)
    e3 = el.new(0.81); e3.color = (*[a * 0.55 + b * 0.45 for a, b in zip(c1, c2)], 1)
    mp = nt.nodes.new("ShaderNodeMapRange"); mp.inputs[1].default_value = -1; mp.inputs[2].default_value = 1
    L(dot.outputs["Value"], mp.inputs[0]); L(mp.outputs[0], cr.inputs[0])
    at = nt.nodes.new("ShaderNodeVertexColor"); at.layer_name = "Col"
    sp = nt.nodes.new("ShaderNodeSeparateColor"); L(at.outputs["Color"], sp.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.6
    L(sp.outputs[1], gt.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'
    L(gt.outputs[0], mx.inputs[0]); L(cr.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*c2, 1)
    # kenar çizgisi (koyu alt çizgi / kontur yerine ince kenar ışığı): fresnel > 0.8 → açık
    em = nt.nodes.new("ShaderNodeEmission"); L(mx.outputs[2], em.inputs["Color"])
    out = nt.nodes.new("ShaderNodeOutputMaterial"); L(em.outputs[0], out.inputs[0])
    return mat


def onizle_su(id_, aile="G", acilar=None, renkler=None, zemin=True, insan=None):
    """acilar: [(ad, kamera_konum, hedef, ortho_olcek)]; renkler: {nesne: aile}; insan: (x,y) 1.8 m ölçek kişisi"""
    renkler = renkler or {}
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH':
            continue
        a = renkler.get(ob.name, aile)
        ob.data.materials.clear()
        ob.data.materials.append(_mat(ob.name, AILE[a] if isinstance(a, str) else a))
    sc = bpy.context.scene
    if zemin:
        bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.01))
        z = bpy.context.object
        zm = bpy.data.materials.new("zemin"); zm.use_nodes = True
        zm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.09, 0.075, 0.06, 1)
        z.data.materials.append(zm)
    if insan:
        bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=1.8, location=(insan[0], insan[1], 0.9))
        h = bpy.context.object
        hm = bpy.data.materials.new("insan"); hm.use_nodes = True
        hm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.5, 0.3, 0.2, 1)
        h.data.materials.append(hm)
    sun = bpy.data.objects.new("gun", bpy.data.lights.new("gun", 'SUN'))
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(40), 0, math.radians(30))
    sc.collection.objects.link(sun)
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 1400, 800
    sc.eevee.taa_render_samples = 16
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.32, 0.36, 0.42)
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


# ---- şekil yardımcıları (A = çözülme sırası; Yap'a .A listesi eklenir)
from v2_kit import Yap, nesne


def kur(y, ad):
    A = getattr(y, "A", None)
    if A is not None and len(A) != len(y.V):
        A = None
    ob = nesne(ad, y.V, y.F, y.R, y.G, y.B, y.UV, A=A)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data); bm.free()
    for pl in ob.data.polygons:
        pl.use_smooth = True
    return ob


def birles(*ys):
    z = Yap(); z.A = []
    for y in ys:
        z.ekle(y)
        z.A += list(getattr(y, "A", [1.0] * len(y.V)))
    return z


def dondur(profil, m=16, eks=(0, 1, 0), fn=None, kapa=True):
    """Dönel gövde: profil = [(eksen_konumu, yaricap, (r,g,b,a))...] eksen boyunca; fn(p, u, a) -> p (biçim bozma).
    UV: u = profil sırası (akış), v = çevre."""
    y = Yap(); y.A = []
    E = Vector(eks).normalized()
    ref = Vector((0, 0, 1)) if abs(E.z) < 0.9 else Vector((1, 0, 0))
    X = (ref - E * ref.dot(E)).normalized(); Z = E.cross(X)
    n = len(profil)
    halka = []
    for i, (t, r, c) in enumerate(profil):
        u = i / (n - 1)
        hk = []
        for j in range(m):
            a = j / m * math.tau
            p = E * t + (X * math.cos(a) + Z * math.sin(a)) * r
            if fn:
                p = fn(p, u, a)
            hk.append(y.nokta(p, c[0], c[1], c[2], (u, j / m))); y.A.append(c[3])
        halka.append(hk)
    for i in range(n - 1):
        for j in range(m):
            y.F.append((halka[i][j], halka[i][(j + 1) % m], halka[i + 1][(j + 1) % m], halka[i + 1][j]))
    if kapa:
        for k, hk in ((0, halka[0]), (n - 1, halka[-1])):
            t, r, c = profil[k]
            o = y.nokta(E * t, c[0], c[1], c[2], (k / (n - 1), 0.5)); y.A.append(c[3])
            for j in range(m):
                y.F.append((hk[(j + 1) % m], hk[j], o) if k == 0 else (hk[j], hk[(j + 1) % m], o))
    return y


def serit(yol, gen, kal, n_ic=3, renk=None):
    """Yassı şerit (kalınlıklı): yol boyunca genişlik gen(u), kalınlık kal(u); renk(u, s) -> (r,g,b,a), s = -1..1 kenar.
    Kesit yassı elips (n_ic*2+2 köşe)."""
    y = Yap(); y.A = []
    n = len(yol)
    m = n_ic * 2 + 2
    t0 = (yol[1] - yol[0]).normalized()
    ref = Vector((0, 0, 1)) if abs(t0.z) < 0.9 else Vector((1, 0, 0))
    nrm = (ref - t0 * ref.dot(t0)).normalized()
    halka = []
    for i in range(n):
        u = i / (n - 1)
        t = (yol[min(i + 1, n - 1)] - yol[max(i - 1, 0)]).normalized()
        nrm = (nrm - t * nrm.dot(t)).normalized()
        bn = t.cross(nrm).normalized()
        hk = []
        for j in range(m):
            a = j / m * math.tau
            s = math.cos(a)
            p = yol[i] + bn * s * gen(u) * 0.5 + nrm * math.sin(a) * kal(u) * 0.5
            c = renk(u, s) if renk else (u, 0.0, 0.5, 1.0)
            hk.append(y.nokta(p, c[0], c[1], c[2], (u, j / m))); y.A.append(c[3])
        halka.append(hk)
    for i in range(n - 1):
        for j in range(m):
            y.F.append((halka[i][j], halka[i][(j + 1) % m], halka[i + 1][(j + 1) % m], halka[i + 1][j]))
    for k, hk in ((0, halka[0]), (n - 1, halka[-1])):
        c = renk(float(k == n - 1), 0) if renk else (0, 0, 0.5, 1)
        o = y.nokta(yol[0 if k == 0 else -1], c[0], c[1], c[2], (float(k > 0), 0.5)); y.A.append(c[3])
        for j in range(m):
            y.F.append((hk[(j + 1) % m], hk[j], o) if k == 0 else (hk[j], hk[(j + 1) % m], o))
    return y
