# Fūton v2 kart 001-010 yardımcıları (Fūton rehberi 2026-12-22). Yalnız şekil kurma + önizleme; her tekniğin şekli kendi betiğinde.
# Eksen: Blender +Y = tekniğin önü (Godot -Z), +Z = yukarı. Köşe rengi (futon_v2/ortak.gd akim): R = kökten uca (0..1), G = kenar yoğunluğu,
# B = faz, A = çözülme. UV: x = şerit boyunca (akış), y = şerit enine (0..1; orta = gövde, kenarlar incelir).
# Önizleme oyundaki akim gölgelendiricisinin eşi: kesik çizgi, uca incelme, 3 bant (koyu alt kenar / ana / açık ön kenar), alfa kesme.
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import *          # noqa: F401,F403  (basla, nesne, kutle, disa_aktar, PALET, KOK ...)
import bpy
from mathutils import Vector, Matrix, noise


def V(*a):
    return Vector(a if len(a) == 3 else a[0])


class Y2:
    """Köşe + yüz biriktirici (A kanallı)."""
    def __init__(s):
        s.V, s.F, s.R, s.G, s.B, s.A, s.UV = [], [], [], [], [], [], []

    def n(s, p, r, g, b, uv, a=1.0):
        s.V.append(Vector(p)); s.R.append(r); s.G.append(g); s.B.append(b); s.A.append(a); s.UV.append(uv)
        return len(s.V) - 1

    def ekle(s, o):
        k = len(s.V)
        s.V += o.V; s.R += o.R; s.G += o.G; s.B += o.B; s.A += o.A; s.UV += o.UV
        s.F += [tuple(i + k for i in f) for f in o.F]
        return s

    def kur(s, ad, sert=False):
        ob = nesne(ad, s.V, s.F, s.R, s.G, s.B, s.UV, s.A)
        if sert:
            ob["sert"] = 1
        return ob


def yumusat(pts, n):
    """Catmull-Rom ile n noktaya yeniden örnekle (eğri köşesiz)."""
    P = [Vector(p) for p in pts]
    if len(P) < 3:
        return [P[0].lerp(P[-1], i / (n - 1)) for i in range(n)]
    out = []
    for i in range(n):
        t = i / (n - 1) * (len(P) - 1)
        k = min(int(t), len(P) - 2)
        f = t - k
        p0 = P[max(k - 1, 0)]; p1 = P[k]; p2 = P[k + 1]; p3 = P[min(k + 2, len(P) - 1)]
        f2 = f * f; f3 = f2 * f
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f2 + (-p0 + 3 * p1 - 3 * p2 + p3) * f3))
    return out


def serit(yol, gen, yukari=None, kama=0.14, nv=2, R=None, G=None, B=None, A=None, uv_boy=1.0, kivrim=0.0):
    """Eğri boyunca kama kesitli şerit (ince bıçak / hava sırtı). Kesit düz değil: ortası 'yukari' yönünde kama kadar kabarık
    (yandan bakınca da kalınlığı var). gen(u) -> genişlik; yukari(u) -> şerit düzleminin normali (None: dünya +Z);
    kivrim: kesitin uçlarının normale doğru kıvrılması (C kesit, kıvrılan hava sırtı). R(u) varsayılan u; G(v, u); B sabit faz; A(u)."""
    y = Y2()
    n = len(yol)
    b = random.random() if B is None else B
    satirlar = []
    for i in range(n):
        u = i / (n - 1)
        t = (yol[min(i + 1, n - 1)] - yol[max(i - 1, 0)]).normalized()
        up = (yukari(u) if callable(yukari) else (yukari if yukari is not None else Vector((0, 0, 1)))).copy()
        up = (up - t * up.dot(t))
        if up.length < 1e-4:
            up = Vector((1, 0, 0)) - t * t.x
        up.normalize()
        yan = t.cross(up).normalized()
        w = gen(u) if callable(gen) else gen
        r = R(u) if R else u
        a = A(u) if A else 1.0
        sat = []
        for j in range(nv + 1):
            v = j / nv
            s = v - 0.5
            p = yol[i] + yan * s * w + up * (kama * w * (1.0 - abs(2 * s))) + up * (kivrim * w * (2 * s) ** 2)
            g = G(v, u) if G else max(0.0, 1.0 - v * 1.7)
            sat.append(y.n(p, r, g, b, (u * uv_boy, v), a))
        satirlar.append(sat)
    for i in range(n - 1):
        for j in range(nv):
            y.F.append((satirlar[i][j], satirlar[i][j + 1], satirlar[i + 1][j + 1], satirlar[i + 1][j]))
    return y


def yay_pts(merkez, r, a0, a1, n, eks_x=(1, 0, 0), eks_y=(0, 1, 0), dalga=0.0, evre=0.0, r_fn=None):
    """Düzlemde yay: merkez + r*(cos a * eks_x + sin a * eks_y)"""
    ex, ey = Vector(eks_x), Vector(eks_y)
    out = []
    for i in range(n):
        u = i / (n - 1)
        a = a0 + (a1 - a0) * u
        rr = (r_fn(u) if r_fn else r) * (1.0 + dalga * math.sin(u * 9 + evre * 7))
        out.append(Vector(merkez) + (ex * math.cos(a) + ey * math.sin(a)) * rr)
    return out


def sarmal_pts(r0, r1, h0, h1, a0, tur, n, merkez=(0, 0, 0)):
    out = []
    for i in range(n):
        u = i / (n - 1)
        a = a0 + u * tur * math.tau
        r = r0 + (r1 - r0) * u
        out.append(Vector(merkez) + Vector((math.cos(a) * r, math.sin(a) * r, h0 + (h1 - h0) * u)))
    return out


def iki_uc(u):
    """R ortadan uçlara 0 → 1 (iki ucu sivrilen yay)"""
    return abs(2 * u - 1)


def cekirdek(ad, r, m=28, n=18, burgu=1.6, kat=3, guc=0.07, basik=0.92, ton0=0.3, ton1=0.98):
    """Sarmal oluklu chakra çekirdeği (katon ALEV gölgelendiricisi için: R içten dışa sıfır, B ton): düz küre değil, kutuplarda
    burgulu loblar; B kutuptan ekvatora açık → koyu bant (2-3 net bant)."""
    y = Y2()
    halka = []
    for i in range(n + 1):
        v = i / n
        th = v * math.pi
        hk = []
        for j in range(m):
            a = j / m * math.tau
            rr = r * (1.0 + guc * math.sin(a * kat + th * burgu * 3.0) * math.sin(th))
            p = Vector((math.sin(th) * math.cos(a) * rr, math.sin(th) * math.sin(a) * rr, math.cos(th) * rr * basik))
            ton = ton1 - (ton1 - ton0) * (0.5 + 0.5 * math.sin(a * kat + th * burgu * 3.0 + 0.7)) * math.sin(th)
            hk.append(y.n(p, 0.0, random.random() * 0.2, ton, (v, j / m)))
        halka.append(hk)
    for i in range(n):
        for j in range(m):
            y.F.append((halka[i][j], halka[i][(j + 1) % m], halka[i + 1][(j + 1) % m], halka[i + 1][j]))
    return y.kur(ad)


def kaya(ad, boy, tohum, bas=0.7, pah=0.2):
    """Birkaç geniş, temiz pahlı düzlemli taş (sert: pürüzsüzleştirilmez)"""
    random.seed(tohum)
    bpy.ops.mesh.primitive_cube_add(size=boy)
    ob = bpy.context.active_object
    ob.name = ad
    for vx in ob.data.vertices:
        vx.co.x *= random.uniform(0.75, 1.2)
        vx.co.y *= random.uniform(0.75, 1.2)
        vx.co.z *= bas * random.uniform(0.8, 1.1)
    md = ob.modifiers.new("b", 'BEVEL')
    md.width = boy * pah
    md.segments = 1
    bpy.ops.object.modifier_apply(modifier="b")
    vc = ob.data.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
    for i in range(len(ob.data.vertices)):
        vc.data[i].color = (0.0, 0.0, 0.5, 1.0)
    ob["sert"] = 1
    return ob


# =================================================================== önizleme
def _hx(h):
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


def _akim_mat(ad, pal):
    """oyundaki AKIM_SH'nin node eşi. Değer düğümleri: yuru, sonum, bosluk, akis, zaman"""
    mat = bpy.data.materials.new(ad)
    mat.use_nodes = True
    try:
        mat.surface_render_method = 'DITHERED'
    except Exception:
        mat.blend_method = 'CLIP'
    nt = mat.node_tree
    nt.nodes.clear()
    L = nt.links.new
    N = nt.nodes.new

    def deger(isim, v):
        d = N("ShaderNodeValue"); d.name = isim; d.label = isim; d.outputs[0].default_value = v
        return d.outputs[0]

    def mt(op, a, b=None, c=None):
        m = N("ShaderNodeMath"); m.operation = op
        for k, x in enumerate((a, b, c)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                m.inputs[k].default_value = x
            else:
                L(x, m.inputs[k])
        return m.outputs[0]

    at = N("ShaderNodeAttribute"); at.attribute_name = "Col"
    sp = N("ShaderNodeSeparateColor"); L(at.outputs["Color"], sp.inputs[0])
    R, G, B = sp.outputs[0], sp.outputs[1], sp.outputs[2]
    A = at.outputs["Alpha"]
    tc = N("ShaderNodeUVMap")
    sx = N("ShaderNodeSeparateXYZ"); L(tc.outputs[0], sx.inputs[0])
    u, v = sx.outputs[0], sx.outputs[1]
    yuru = deger("yuru", 2.0); sonum = deger("sonum", 0.0); bosluk = deger("bosluk", 0.45); akis = deger("akis", 4.0); zaman = deger("zaman", 0.0)
    m = mt('SUBTRACT', 1.0, mt('ABSOLUTE', mt('MULTIPLY_ADD', v, 2.0, -1.0)))
    d1 = mt('ADD', mt('MULTIPLY_ADD', R, -0.55, m), 0.05)
    d2 = mt('SUBTRACT', yuru, R)
    s = mt('SUBTRACT', mt('MULTIPLY', u, 6.0), mt('MULTIPLY', mt('MULTIPLY_ADD', B, 5.0, zaman), akis))
    f = mt('FRACT', s)
    d3 = mt('SUBTRACT', mt('ADD', mt('MULTIPLY', mt('SUBTRACT', 0.65, f), 0.6), mt('SUBTRACT', 1.0, bosluk)), 0.55)
    d4 = mt('SUBTRACT', mt('MULTIPLY_ADD', G, 0.4, A), mt('MULTIPLY', sonum, 1.4))
    d = mt('MINIMUM', mt('MINIMUM', d1, d2), mt('MINIMUM', d3, d4))
    alfa = mt('GREATER_THAN', d, 0.0)
    b1 = mt('GREATER_THAN', m, 0.25)
    on = mt('GREATER_THAN', mt('MULTIPLY', mt('ADD', G, 0.25), m), 0.6)
    mx1 = N("ShaderNodeMix"); mx1.data_type = 'RGBA'; L(b1, mx1.inputs[0]); mx1.inputs[6].default_value = (*_hx(pal[2]), 1); mx1.inputs[7].default_value = (*_hx(pal[1]), 1)
    mx2 = N("ShaderNodeMix"); mx2.data_type = 'RGBA'; L(on, mx2.inputs[0]); L(mx1.outputs[2], mx2.inputs[6]); mx2.inputs[7].default_value = (*_hx(pal[0]), 1)
    em = N("ShaderNodeEmission"); L(mx2.outputs[2], em.inputs["Color"])
    tr = N("ShaderNodeBsdfTransparent")
    ms = N("ShaderNodeMixShader"); L(alfa, ms.inputs[0]); L(tr.outputs[0], ms.inputs[1]); L(em.outputs[0], ms.inputs[2])
    out = N("ShaderNodeOutputMaterial"); L(ms.outputs[0], out.inputs[0])
    return mat


def _kutle_mat(ad, renk6):
    """oyundaki ALEV_SH (kutle) bantlarının eşi: ton = B + gürültü - 0.45 R + 0.12; 6 bant"""
    mat = bpy.data.materials.new(ad)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    L = nt.links.new
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "Col"
    sp = nt.nodes.new("ShaderNodeSeparateColor"); L(at.outputs["Color"], sp.inputs[0])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 5.0; L(tc.outputs["Object"], nz.inputs["Vector"])
    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY_ADD'; L(nz.outputs["Fac"], m1.inputs[0]); m1.inputs[1].default_value = 0.42; m1.inputs[2].default_value = -0.21 + 0.12
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY_ADD'; L(sp.outputs[0], m2.inputs[0]); m2.inputs[1].default_value = -0.45; L(m1.outputs[0], m2.inputs[2])
    m3 = nt.nodes.new("ShaderNodeMath"); m3.operation = 'ADD'; L(m2.outputs[0], m3.inputs[0]); L(sp.outputs[2], m3.inputs[1])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
    el = cr.color_ramp.elements
    el[0].position = 0.0; el[0].color = (*_hx(renk6[5]), 1)
    el[1].position = 0.30; el[1].color = (*_hx(renk6[4]), 1)
    for k, p in enumerate((0.44, 0.58, 0.72, 0.86)):
        e = el.new(p); e.color = (*_hx(renk6[3 - k]), 1)
    L(m3.outputs[0], cr.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission"); L(cr.outputs[0], em.inputs["Color"]); em.inputs["Strength"].default_value = 1.0
    out = nt.nodes.new("ShaderNodeOutputMaterial"); L(em.outputs[0], out.inputs[0])
    return mat


def _duz_mat(ad, hx, isikli=True):
    mat = bpy.data.materials.new(ad)
    mat.use_nodes = True
    bs = mat.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*_hx(hx), 1)
    bs.inputs["Roughness"].default_value = 0.85
    return mat


def malzeme_ver(renkler):
    """renkler: {nesne: ("akim","fH") | ("kutle",[6 hex]) | ("duz","HEX")}; verilmeyen mesh nesneleri gizlenir"""
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH' or ob.name.startswith("_"):
            continue
        r = renkler.get(ob.name)
        if r is None:
            ob.hide_render = True
            continue
        ob.visible_shadow = r[0] == "duz"
        if r[0] == "akim":
            mat = _akim_mat("m_" + ob.name, PALET[r[1]] if isinstance(r[1], str) else r[1])
        elif r[0] == "kutle":
            mat = _kutle_mat("m_" + ob.name, r[1])
        else:
            mat = _duz_mat("m_" + ob.name, r[1])
        ob.data.materials.clear()
        ob.data.materials.append(mat)


def prm(ob_ad, **kw):
    """önizlemede nesnenin malzeme değerleri (yuru, sonum, bosluk, akis, zaman)"""
    ob = bpy.data.objects.get(ob_ad)
    if ob is None or not ob.data.materials:
        return
    nt = ob.data.materials[0].node_tree
    for k, v in kw.items():
        nd = nt.nodes.get(k)
        if nd:
            nd.outputs[0].default_value = v


def sahne_kur(isik="gunduz", yer_boy=80.0, merkez=(0, 10, 0)):
    """gündüz açık taş zemin / gece koyu orman + çıplak toprak; ölçek için 1.75 m oyuncu kuklası (orijinde, +Y'ye bakar)"""
    sc = bpy.context.scene
    for ob in list(bpy.data.objects):
        if ob.name.startswith("_"):
            bpy.data.objects.remove(ob, do_unlink=True)
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.eevee.taa_render_samples = 12
    sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new("_w"); sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    gunduz = isik == "gunduz"
    bg.inputs[0].default_value = (0.42, 0.55, 0.72, 1) if gunduz else (0.012, 0.016, 0.03, 1)
    bg.inputs[1].default_value = 1.0
    bpy.ops.mesh.primitive_plane_add(size=yer_boy, location=(merkez[0], merkez[1], 0))
    yer = bpy.context.active_object; yer.name = "_yer"
    m = bpy.data.materials.new("_yer_m"); m.use_nodes = True
    nt = m.node_tree; bs = nt.nodes.get("Principled BSDF")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.9
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (*_hx("A9A399" if gunduz else "1A1D16"), 1)
    cr.color_ramp.elements[1].color = (*_hx("CBC6BB" if gunduz else "2A271E"), 1)
    nt.links.new(nz.outputs["Fac"], cr.inputs[0]); nt.links.new(cr.outputs[0], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.95
    yer.data.materials.append(m)
    bpy.ops.object.light_add(type='SUN', location=(0, 0, 20))
    gn = bpy.context.active_object; gn.name = "_gunes"
    gn.data.energy = 3.2 if gunduz else 0.25
    gn.data.color = (1.0, 0.96, 0.9) if gunduz else (0.6, 0.7, 1.0)
    gn.rotation_euler = (math.radians(50), 0, math.radians(35))
    if not gunduz:   # koyu orman kenarı: gövdeler ve koyu taç kütleleri
        random.seed(5)
        tm = bpy.data.materials.new("_agac_m"); tm.use_nodes = True
        tm.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (*_hx("15130F"), 1)
        km = bpy.data.materials.new("_tac_m"); km.use_nodes = True
        km.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (*_hx("0E1A10"), 1)
        for k in range(14):
            sx = random.choice((-1, 1))
            x = sx * random.uniform(9, 22) + merkez[0]
            yy = merkez[1] + random.uniform(-18, 22)
            bpy.ops.mesh.primitive_cylinder_add(radius=random.uniform(0.25, 0.45), depth=9, location=(x, yy, 4.5), vertices=10)
            g = bpy.context.active_object; g.name = "_agac%d" % k; g.data.materials.append(tm)
            bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(2.5, 3.5), location=(x, yy, 9.5), subdivisions=2)
            g = bpy.context.active_object; g.name = "_tac%d" % k; g.data.materials.append(km)
            g.scale.z = 0.8
    # oyuncu kuklası (gri, ölçek için)
    km2 = bpy.data.materials.new("_kukla_m"); km2.use_nodes = True
    km2.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (*_hx("6B6F78"), 1)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=1.2, location=(0, 0, 0.6 + 0.25), vertices=12)
    g = bpy.context.active_object; g.name = "_kukla_g"; g.data.materials.append(km2)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16, location=(0, 0, 1.58), segments=12, ring_count=8)
    g = bpy.context.active_object; g.name = "_kukla_b"; g.data.materials.append(km2)
    cam = bpy.data.objects.get("_cam")
    if cam is None:
        cam = bpy.data.objects.new("_cam", bpy.data.cameras.new("_cam"))
        sc.collection.objects.link(cam)
    sc.camera = cam
    return cam


def _cek(cam, loc, hedef, ortho=None, lens=30.0):
    cam.location = loc
    cam.rotation_euler = (Vector(hedef) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if ortho and abs(Vector(hedef).z - Vector(loc).z) > 0.9 * (Vector(hedef) - Vector(loc)).length:
        cam.rotation_euler = (0.0, 0.0, math.pi / 2)   # üstten: ileri (+Y) görüntüde sağa
    if ortho:
        cam.data.type = 'ORTHO'; cam.data.ortho_scale = ortho
    else:
        cam.data.type = 'PERSP'; cam.data.lens = lens


def klasor():
    kl = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    return kl


def standart_acilar(L, yuk=1.2, gen=None):
    """ön / yan / oyuncu omzu / üst (tekniğin boyu L m, +Y yönünde)"""
    gen = gen or L
    return [
        ("on", (0.0, L * 1.9 + 6.0, yuk + 1.2), (0.0, L * 0.4, yuk), None),
        ("yan", (max(L, gen) * 0.95 + 3.0, L * 0.45, yuk + 1.0), (0.0, L * 0.45, yuk), None),
        ("omuz", (0.65, -2.6, 2.05), (0.0, L * 0.6, yuk), None),
        ("ust", (0.0, L * 0.5, 50.0), (0.0, L * 0.5 + 0.001, 0.0), max(L, gen) * 1.25),
    ]


def cek_hepsi(id_, durum, t, acilar, isik, res=(960, 540)):
    """tek an (t) için her açıdan çekim"""
    sc = bpy.context.scene
    cam = sahne_kur(isik)
    durum(t)
    sc.render.resolution_x, sc.render.resolution_y = res
    cikan = []
    for ad, loc, hedef, orth in acilar:
        _cek(cam, loc, hedef, orth)
        sc.render.filepath = os.path.join(klasor(), "BLENDER_%s_%s_%s.png" % (id_, isik, ad))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc.render.filepath)
    print("ONIZLEME", cikan)


def serit_kareler(id_, durum, zamanlar, aci, isik, ad, res=(480, 270), sutun=4):
    """hareket şeridi: zamanlar (60 kare/sn'nin katları) tek görüntüde ızgara"""
    import numpy as np
    sc = bpy.context.scene
    cam = sahne_kur(isik)
    _cek(cam, aci[1], aci[2], aci[3])
    sc.render.resolution_x, sc.render.resolution_y = res
    kl = klasor()
    gecici = []
    for k, t in enumerate(zamanlar):
        durum(t)
        p = os.path.join(KOK, "_tmp", "f0110_kare_%s_%d.png" % (id_, k))
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        gecici.append(p)
    satir = (len(gecici) + sutun - 1) // sutun
    W, H = res
    tam = np.zeros((satir * H, sutun * W, 4), dtype=np.float32)
    for k, p in enumerate(gecici):
        im = bpy.data.images.load(p)
        a = np.array(im.pixels[:], dtype=np.float32).reshape(H, W, 4)
        r = satir - 1 - k // sutun   # Blender pikselleri alttan üste
        c = k % sutun
        a[:3, :, :3] = 1.0; a[:, :3, :3] = 1.0   # kare çizgisi
        tam[r * H:(r + 1) * H, c * W:(c + 1) * W] = a
        bpy.data.images.remove(im)
        os.remove(p)
    out = bpy.data.images.new("serit", sutun * W, satir * H, alpha=True)
    out.pixels = tam.ravel()
    out.filepath_raw = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
    out.file_format = 'PNG'
    out.save()
    print("SERIT", out.filepath_raw, ["%.3f" % z for z in zamanlar])
