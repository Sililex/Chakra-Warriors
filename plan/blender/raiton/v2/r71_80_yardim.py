# Raiton v2 kartları 071-080 için yardımcı şekil araçları (yalnız geometri kurma; her tekniğin şekli kendi betiğinde).
# Elektrik kanalı: iki yüzlü dar şerit (çapraz iki şerit = yandan bakınca da görünür) ya da yere yatık tek şerit.
# Köşe rengi (rehber): R = kökten uca, G = dal yoğunluğu (1 ana omurga, 0 ince lif), B = faz, A = çözülme sırası (küçük önce söner).
# UV.y şeridin enine 0..1 (oyundaki gölgelendirici: kenar koyu kontur, orta ana renk, merkez açık çekirdek);
# tek_yan=True: UV.y 0..0.32 → açık kenar şeridin bir yanında (kara şimşek: mat koyu dolgu, tek taraflı açık kenar).
# Eksen: Blender +Y = ileri (Godot -Z), +Z = yukarı.
import sys, math, random, os
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import *
import bpy
from mathutils import Vector


class Y:
    """A (çözülme) kanalı da taşıyan kurucu"""
    def __init__(s):
        s.V, s.F, s.R, s.G, s.B, s.A, s.UV = [], [], [], [], [], [], []

    def n(s, p, r, g, b, a, uv):
        s.V.append(Vector(p)); s.R.append(r); s.G.append(g); s.B.append(b); s.A.append(a); s.UV.append(uv)
        return len(s.V) - 1

    def ekle(s, o):
        k = len(s.V)
        s.V += o.V; s.R += o.R; s.G += o.G; s.B += o.B; s.A += o.A; s.UV += o.UV
        s.F += [tuple(i + k for i in f) for f in o.F]

    def kur(s, ad, sert=True):
        ob = nesne(ad, s.V, s.F, s.R, s.G, s.B, s.UV, A=s.A)
        if sert:
            ob["sert"] = 1   # kırık köşeler keskin kalsın (ışıksız şerit: yüzey bölmek görünüşü değiştirmez)
        return ob


def kirik(p0, p1, n, sapma, tohum=None, yon_kisit=None):
    """p0 → p1 kırık çizgi: n parça, yanlara rastgele sapma (m); uçlar sabit. yon_kisit: sapmanın düzlem normali (yere yatık yol için UP)"""
    if tohum is not None:
        random.seed(tohum)
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    t = d.normalized()
    ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
    a1 = (ref - t * ref.dot(t)).normalized()
    a2 = t.cross(a1)
    pts = []
    for i in range(n + 1):
        u = i / n
        p = p0 + d * u
        if 0 < i < n:
            k = math.sin(u * math.pi) ** 0.6
            o = a1 * random.uniform(-1, 1) * sapma * k + a2 * random.uniform(-1, 1) * sapma * k
            if yon_kisit is not None:
                nz = Vector(yon_kisit).normalized()
                o -= nz * o.dot(nz)
            p += o
            p += t * random.uniform(-0.25, 0.25) * d.length / n
        pts.append(p)
    return pts


def serit(yol, gen, G=1.0, B=0.5, A=None, R0=0.0, R1=1.0, capraz=True, tek_yan=False, yatik=None):
    """yol boyunca iki yüzlü şerit. gen(u) -> yarı genişlik (m). A(u) -> çözülme sırası (varsayılan 1).
    capraz: birbirine dik iki şerit; yatik: verilen normal düzlemine yatık tek şerit (yer damarı)."""
    y = Y()
    n = len(yol)
    L = [0.0]
    for i in range(1, n):
        L.append(L[-1] + (yol[i] - yol[i - 1]).length)
    top = max(L[-1], 1e-6)
    v1 = 0.32 if tek_yan else 1.0
    duzlemler = []
    if yatik is not None:
        duzlemler = ["yatik"]
    else:
        duzlemler = ["a", "b"] if capraz else ["a"]
    for dz in duzlemler:
        ilk = len(y.V)
        for i in range(n):
            u = L[i] / top
            t = (yol[min(i + 1, n - 1)] - yol[max(i - 1, 0)]).normalized()
            if dz == "yatik":
                ac = t.cross(Vector(yatik)).normalized()
            else:
                ref = Vector((0, 0, 1)) if abs(t.z) < 0.85 else Vector((1, 0, 0))
                ac = (ref - t * ref.dot(t)).normalized()
                if dz == "b":
                    ac = t.cross(ac).normalized()
            w = gen(u)
            r = R0 + (R1 - R0) * u
            a = 1.0 if A is None else A(u)
            y.n(yol[i] - ac * w, r, G, B, a, (u, 0.0))
            y.n(yol[i] + ac * w, r, G, B, a, (u, v1))
        for i in range(n - 1):
            a0 = ilk + i * 2
            y.F.append((a0, a0 + 2, a0 + 3, a0 + 1))
    return y


def dallar(y, ana, adet, boy, gen0, G=0.35, B=0.5, ileri=None, tohum=None, A=None, R_uzat=0.25, sapma=0.25, n=5, capraz=True, alt_dal=0, aralik=(0.12, 0.92), yatik=None):
    """ana yol üstünden çatallar: kökü ana yolun bir noktası, yönü ana yönden sapar (ileri: zorunlu ileri bileşen)."""
    if tohum is not None:
        random.seed(tohum)
    m = len(ana)
    for k in range(adet):
        u = random.uniform(*aralik)
        i = min(m - 2, int(u * (m - 1)))
        p0 = ana[i].lerp(ana[i + 1], random.random())
        t = (ana[i + 1] - ana[i]).normalized()
        yan = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1)))
        yan -= t * yan.dot(t)
        if yatik is not None:
            nz = Vector(yatik).normalized()
            yan -= nz * yan.dot(nz)
        yan = yan.normalized()
        f = ileri if ileri is not None else 0.55
        d = (t * f + yan * (1 - f)).normalized()
        b = boy * random.uniform(0.6, 1.1)
        yol = kirik(p0, p0 + d * b, n, b * sapma, yon_kisit=yatik)
        uu = u
        y.ekle(serit(yol, lambda q, g=gen0: g * (1 - q) ** 0.8 + g * 0.12, G=G, B=B + random.uniform(-0.2, 0.2),
                     A=A, R0=uu, R1=uu + R_uzat, capraz=capraz, yatik=yatik))
        for _ in range(alt_dal):
            j = random.randint(1, len(yol) - 2)
            q0 = yol[j]
            d2 = (d + Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))) * 0.7)
            if yatik is not None:
                nz = Vector(yatik).normalized()
                d2 -= nz * d2.dot(nz)
            d2 = d2.normalized()
            yol2 = kirik(q0, q0 + d2 * b * 0.45, 3, b * 0.12, yon_kisit=yatik)
            y.ekle(serit(yol2, lambda q, g=gen0: g * 0.5 * (1 - q) + g * 0.06, G=G * 0.3, B=B, A=A,
                         R0=uu + R_uzat * j / len(yol), R1=uu + R_uzat * 1.2, capraz=capraz, yatik=yatik))
    return y


def iz_dokusu(S=128, tohum=3, koyu=0.06, kol=9):
    """yanık izi: koyu çekirdek + dışa kırık ince damarlar (kenar kesik)"""
    random.seed(tohum)
    px = [0.0] * (S * S * 4)
    kollar = [(random.uniform(0, math.tau), random.uniform(0.55, 0.95)) for _ in range(kol)]
    for yy in range(S):
        for xx in range(S):
            x = xx / S * 2 - 1; z = yy / S * 2 - 1
            r = math.hypot(x, z)
            a = math.atan2(z, x)
            i = (yy * S + xx) * 4
            sinir = 0.36 + 0.08 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 0.5)))
            if r < sinir:
                ton = koyu if r < sinir * 0.6 else koyu * 1.8
                px[i:i + 4] = [ton, ton * 1.05, ton * 1.3, 0.85 if r < sinir * 0.6 else 0.6]
                continue
            for ka, kb in kollar:
                da = abs((a - ka + math.pi) % math.tau - math.pi)
                kiv = 0.06 * math.sin(r * 17 + ka * 5)
                if r < kb and abs(da - kiv) < 0.05 * (1.0 - r / kb) + 0.008:
                    px[i:i + 4] = [koyu * 1.5, koyu * 1.6, koyu * 2.0, 0.7]
                    break
    return (S, px)


def kaya(ad, boyut, tohum, yassi=0.7):
    """temiz pahlı geniş düzlemli taş parçası (ikosahedronun köşeleri itilir, yüzey bölünmez: 'kaya' adı)"""
    random.seed(tohum)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=boyut)
    ob = bpy.context.active_object
    ob.name = ad
    ob.data.name = ad
    for v in ob.data.vertices:
        v.co *= random.uniform(0.75, 1.2)
        v.co.z *= yassi
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.bevel(offset=boyut * 0.08, segments=1, affect='EDGES')
    bpy.ops.object.mode_set(mode='OBJECT')
    me = ob.data
    vc = me.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
    for i, v in enumerate(me.vertices):
        vc.data[i].color = (1.0, 0.3, random.random(), 1.0)
    for p in me.polygons:
        p.use_smooth = False
    return ob


def onizle_r(id_, renkler, acilar, varsayilan="E"):
    """şimşek kesiti önizlemesi (oyundaki gölgelendiricinin eşi): UV.y kesit → kontur / ana / çekirdek. renkler {nesne: 3 hex}"""
    from v2_kit import PALET
    def hx(h):
        return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH':
            continue
        pal = renkler.get(ob.name, varsayilan)
        if isinstance(pal, str):
            p = PALET["r" + pal]
            pal = [p[2], p[1], p[0]]
        mat = bpy.data.materials.new("m_" + ob.name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        L = nt.links.new
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        if ob.name.startswith("kaya"):
            bs = nt.nodes.new("ShaderNodeBsdfDiffuse"); bs.inputs[0].default_value = (*hx(pal[1]), 1)
            L(bs.outputs[0], out.inputs[0])
        else:
            uv = nt.nodes.new("ShaderNodeUVMap"); uv.uv_map = "UV"
            sp = nt.nodes.new("ShaderNodeSeparateXYZ"); L(uv.outputs[0], sp.inputs[0])
            m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY_ADD'; L(sp.outputs[1], m1.inputs[0]); m1.inputs[1].default_value = 2.0; m1.inputs[2].default_value = -1.0
            m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'ABSOLUTE'; L(m1.outputs[0], m2.inputs[0])
            m3 = nt.nodes.new("ShaderNodeMath"); m3.operation = 'SUBTRACT'; m3.inputs[0].default_value = 1.0; L(m2.outputs[0], m3.inputs[1])
            cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
            el = cr.color_ramp.elements
            el[0].position = 0.0; el[0].color = (*hx(pal[0]), 1)
            el[1].position = 0.22; el[1].color = (*hx(pal[1]), 1)
            e3 = el.new(0.58); e3.color = (*hx(pal[2]), 1)
            L(m3.outputs[0], cr.inputs[0])
            em = nt.nodes.new("ShaderNodeEmission"); L(cr.outputs[0], em.inputs["Color"])
            L(em.outputs[0], out.inputs[0])
        ob.data.materials.clear()
        ob.data.materials.append(mat)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 1400, 800
    sc.eevee.taa_render_samples = 16
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.55, 0.6, 0.66)
    sc.view_settings.view_transform = 'Standard'
    gn = bpy.data.objects.new("gunes", bpy.data.lights.new("gunes", 'SUN'))
    sc.collection.objects.link(gn); gn.rotation_euler = (0.7, 0.2, 0.5)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'
    kl = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    for ad, loc, hedef, olcek in acilar:
        cam.location = loc
        d = (Vector(hedef) - Vector(loc)).normalized()
        up = Vector((0, 0, 1)) if abs(d.z) < 0.99 else Vector((0, 1, 0))
        cam.rotation_euler = d.to_track_quat('-Z', 'Y' if abs(d.z) < 0.99 else 'Y').to_euler()
        if abs(d.z) >= 0.99:
            cam.rotation_euler = (0, 0, 0)
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
    print("ONIZLEME tamam", id_)
