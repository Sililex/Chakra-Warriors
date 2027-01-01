# Fūton v2 kart 011-020 yardımcıları (yalnız bu partinin betikleri kullanır; ortak kit değil).
# Şerit: oyundaki futon_v2/ortak.gd AKIM gölgelendiricisi için: UV.x kökten uca, UV.y şerit kesiti 0..1,
# R = kökten uca (uçta incelir + yuru ile açılır), G = keskin ön kenar, B = evre, A = çözülme.
import sys, math, os, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
import bpy
from mathutils import Vector, Matrix
from v2_kit import Yap, nesne, KOK, PALET


def V(*a):
    return Vector(a)


def serit(yol, gen, yan, R=None, G=None, B=0.5, kama=0.0, nk=3, A=None):
    """yol: Vector listesi; gen(u) -> genişlik (m); yan(i, u, t) -> şeridin kesit yönü (birim);
    R(u) varsayılan u; G(u, v) ön kenar (v=1 tarafı); kama: kesitin ortası normal yönde kabarır (ince kama)."""
    y = Yap()
    y.A = []
    n = len(yol)
    R = R or (lambda u: u)
    G = G or (lambda u, v: v)
    sat = []
    for i in range(n):
        u = i / (n - 1)
        t = (yol[min(i + 1, n - 1)] - yol[max(i - 1, 0)]).normalized()
        s = yan(i, u, t).normalized()
        nr = t.cross(s).normalized()
        w = gen(u)
        row = []
        for j in range(nk):
            v = j / (nk - 1)
            p = yol[i] + s * (v - 0.5) * w + nr * kama * w * (1.0 - abs(2 * v - 1))
            row.append(y.nokta(p, R(u), G(u, v), B, (u, v)))
            y.A.append(1.0 if A is None else A(u))
        sat.append(row)
    for i in range(n - 1):
        for j in range(nk - 1):
            y.F.append((sat[i][j], sat[i + 1][j], sat[i + 1][j + 1], sat[i][j + 1]))
    return y


def birles(*ys):
    o = Yap()
    o.A = []
    for y in ys:
        o.ekle(y)
        o.A += getattr(y, "A", [1.0] * len(y.V))
    return o


def kur(y, ad, sert=False):
    ob = nesne(ad, y.V, y.F, y.R, y.G, y.B, y.UV, A=getattr(y, "A", None))
    if sert:
        ob["sert"] = 1
    return ob


def yay(merkez, r, a0, a1, eks_x, eks_y, n=24, dalga=0.0, yukseklik=None):
    """düzlemde yay: eks_x, eks_y düzlem eksenleri; yukseklik(u) -> düzleme dik ofset (eks_x x eks_y yönünde)"""
    nz = eks_x.cross(eks_y).normalized()
    pts = []
    for i in range(n):
        u = i / (n - 1)
        a = a0 + (a1 - a0) * u
        rr = r * (1.0 + dalga * math.sin(u * 9.0 + a0))
        p = merkez + eks_x * math.cos(a) * rr + eks_y * math.sin(a) * rr
        if yukseklik:
            p += nz * yukseklik(u)
        pts.append(p)
    return pts


def sarmal(r0, r1, h0, h1, a0, tur, n, eks=None):
    """+Z ekseni etrafında sarmal (Blender koordinatı)"""
    pts = []
    for i in range(n):
        u = i / (n - 1)
        a = a0 + tur * math.tau * u
        r = r0 + (r1 - r0) * u
        pts.append(V(math.cos(a) * r, math.sin(a) * r, h0 + (h1 - h0) * u))
    return pts


def kutle_kure(ad, r, m=20, n=14, bant=4, burgu=1.5, ton0=0.35, ton1=0.95):
    """Sıkı chakra çekirdeği: küre değil hafif burgulu, B tonu enlem + burgu bantları (oyunda kutle() 6 tonlu bantlar)."""
    y = Yap()
    sat = []
    for i in range(n + 1):
        th = math.pi * i / n
        row = []
        for j in range(m):
            ph = j / m * math.tau
            rr = r * (1.0 + 0.04 * math.sin(ph * 3 + th * 4))
            p = V(math.sin(th) * math.cos(ph) * rr, math.sin(th) * math.sin(ph) * rr, math.cos(th) * rr)
            k = 0.5 + 0.5 * math.sin(ph * bant + th * burgu * 4)
            ton = ton0 + (ton1 - ton0) * (0.55 * k + 0.45 * (1 - abs(math.cos(th))))
            row.append(y.nokta(p, 0.0, 0.0, ton, (j / m, i / n)))
        sat.append(row)
    for i in range(n):
        for j in range(m):
            a, b = sat[i][j], sat[i][(j + 1) % m]
            c, d = sat[i + 1][(j + 1) % m], sat[i + 1][j]
            y.F.append((a, d, c, b))
    return y


def onizle_f(id_, aile="fH", yerlesim=None, acilar=None, renkler=None):
    """AKIM gölgelendiricisinin kaba eşi: kesit bantları (koyu kenar / ana / G ön kenar), uçta R ile incelme (kesme).
    ob['kutle'] = 1 olanlar B tonuyla bantlanır (çekirdek), ob['zemin'] gri yer düzlemi."""
    def hx(h):
        return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))
    renkler = renkler or {}
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH' or "Col" not in ob.data.color_attributes:
            continue
        pal = renkler.get(ob.name, aile)
        pal = PALET[pal] if isinstance(pal, str) else pal
        mat = bpy.data.materials.new("m_" + ob.name)
        mat.use_nodes = True
        mat.surface_render_method = 'DITHERED'
        nt = mat.node_tree
        nt.nodes.clear()
        L = nt.links.new
        at = nt.nodes.new("ShaderNodeVertexColor"); at.layer_name = "Col"
        sp = nt.nodes.new("ShaderNodeSeparateColor"); L(at.outputs["Color"], sp.inputs[0])
        cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
        el = cr.color_ramp.elements
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        if ob.get("kutle"):
            el[0].position = 0.0; el[0].color = (*hx(pal[2]), 1)
            el[1].position = 0.5; el[1].color = (*hx(pal[1]), 1)
            e3 = el.new(0.78); e3.color = (*hx(pal[0]), 1)
            L(sp.outputs[2], cr.inputs[0])
            L(cr.outputs[0], em.inputs["Color"]); L(em.outputs[0], out.inputs[0])
        else:
            uv = nt.nodes.new("ShaderNodeUVMap")
            su = nt.nodes.new("ShaderNodeSeparateXYZ"); L(uv.outputs[0], su.inputs[0])
            m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY_ADD'; L(su.outputs[1], m1.inputs[0]); m1.inputs[1].default_value = 2.0; m1.inputs[2].default_value = -1.0
            m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'ABSOLUTE'; L(m1.outputs[0], m2.inputs[0])
            m = nt.nodes.new("ShaderNodeMath"); m.operation = 'SUBTRACT'; m.inputs[0].default_value = 1.0; L(m2.outputs[0], m.inputs[1])
            # ton: m<0.25 koyu; G*m + 0.25m > 0.6 açık
            g1 = nt.nodes.new("ShaderNodeMath"); g1.operation = 'ADD'; L(sp.outputs[1], g1.inputs[0]); g1.inputs[1].default_value = 0.25
            g2 = nt.nodes.new("ShaderNodeMath"); g2.operation = 'MULTIPLY'; L(g1.outputs[0], g2.inputs[0]); L(m.outputs[0], g2.inputs[1])
            c1 = nt.nodes.new("ShaderNodeMath"); c1.operation = 'GREATER_THAN'; L(m.outputs[0], c1.inputs[0]); c1.inputs[1].default_value = 0.25
            c2 = nt.nodes.new("ShaderNodeMath"); c2.operation = 'GREATER_THAN'; L(g2.outputs[0], c2.inputs[0]); c2.inputs[1].default_value = 0.6
            s = nt.nodes.new("ShaderNodeMath"); s.operation = 'ADD'; L(c1.outputs[0], s.inputs[0]); L(c2.outputs[0], s.inputs[1])
            s2 = nt.nodes.new("ShaderNodeMath"); s2.operation = 'DIVIDE'; L(s.outputs[0], s2.inputs[0]); s2.inputs[1].default_value = 2.0
            el[0].position = 0.0; el[0].color = (*hx(pal[2]), 1)
            el[1].position = 0.4; el[1].color = (*hx(pal[1]), 1)
            e3 = el.new(0.9); e3.color = (*hx(pal[0]), 1)
            L(s2.outputs[0], cr.inputs[0])
            # incelme: m - R*0.55 + 0.05 > 0 (+ A)
            r1 = nt.nodes.new("ShaderNodeMath"); r1.operation = 'MULTIPLY_ADD'; L(sp.outputs[0], r1.inputs[0]); r1.inputs[1].default_value = -0.55; r1.inputs[2].default_value = 0.05
            r2 = nt.nodes.new("ShaderNodeMath"); r2.operation = 'ADD'; L(m.outputs[0], r2.inputs[0]); L(r1.outputs[0], r2.inputs[1])
            r3 = nt.nodes.new("ShaderNodeMath"); r3.operation = 'GREATER_THAN'; L(r2.outputs[0], r3.inputs[0]); r3.inputs[1].default_value = 0.0
            tr = nt.nodes.new("ShaderNodeBsdfTransparent")
            mx = nt.nodes.new("ShaderNodeMixShader")
            L(cr.outputs[0], em.inputs["Color"])
            L(r3.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2])
            L(mx.outputs[0], out.inputs[0])
        ob.data.materials.clear()
        ob.data.materials.append(mat)
    for ad, p in (yerlesim or {}).items():
        if ad in bpy.data.objects:
            bpy.data.objects[ad].location = p
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 1600, 800
    sc.eevee.taa_render_samples = 16
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.16, 0.18, 0.2)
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
        up = Vector((0, 0, 1)) if abs(d.z) < 0.98 else Vector((0, 1, 0))
        # yuvarlanmasız kamera: -Z bakış, +Y yukarıya en yakın
        z = -d
        x = up.cross(z).normalized()
        yv = z.cross(x)
        cam.matrix_world = Matrix((
            (x.x, yv.x, z.x, loc[0]), (x.y, yv.y, z.y, loc[1]), (x.z, yv.z, z.z, loc[2]), (0, 0, 0, 1)))
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc.render.filepath)
    print("ONIZLEME", cikan)
