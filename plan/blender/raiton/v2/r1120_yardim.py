# Raiton v2 kart 011-020 yardımcıları (yalnız şekil kurma / köşe rengi / önizleme; her tekniğin şekli kendi betiğinde).
# Köşe rengi (rehber): R = kökten uca (0 kök, 1 uç), G = dal yoğunluğu (1 ana omurga, 0 ince lif), B = faz, A = çözülme sırası.
# Kanal kesiti: çapraz iki yüzlü dar şerit ("X" kesit; yandan da görünür). UV.y şerit boyunca 0..1 (kenar koyu kontur, orta çekirdek).
# Kanallar alt bölüme GİRMEZ (ob["sert"] = 1): kırıklar keskin kalır, örnekleme betikte yeterince sık yapılır.
# Eksen: Blender +Y = tekniğin önü (Godot -Z), +Z yukarı (Godot +Y).
import bpy, math, random, os, sys
from mathutils import Vector, Matrix, noise
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/doton/v2")
from v2_kit import *          # basla, nesne, Yap, disa_aktar, KOK, PALET
import d17_24_ortak as DO      # kaya() (dışbükey zarf + tek pah, düz yüzler), izgara_yuzey(), _tas_mat()

RAI = {   # ortak.gd AILE: [koyu dış, ana, açık çekirdek]
    "E": ["225BD7", "64CFFF", "E8FCFF"], "A": ["224CB8", "4FAFFF", "CBF9FF"], "J": ["335978", "6AD4FF", "EDFAFF"],
    "B": ["090B16", "202344", "B9E6FF"], "V": ["482184", "AC61FF", "F5DFFF"], "G": ["263C67", "559CED", "D9F5FF"],
    "D": ["1656A4", "40C9EF", "D6FFFF"], "F": ["303856", "8497BF", "DDEBFF"], "L": ["B87117", "FFD647", "FFF6D0"],
}


def kirik_yol(p0, p1, derin=4, sapma=0.18, rnd=None, yukari=None, duz=None):
    """İki nokta arası kırık şimşek yolu (orta nokta kaydırma: büyük kırıklar önce, küçükler sonra). Uçlar sabit.
    sapma: boy oranı. yukari: yanal sapma düzlemi için referans (None: serbest 3B). duz: (x,y,z) çarpanı (ör. zemine yatık (1,1,0.15))."""
    rnd = rnd or random
    p0, p1 = Vector(p0), Vector(p1)
    pts = [p0, p1]
    L = (p1 - p0).length
    s = sapma * L
    t = (p1 - p0).normalized()
    ref = Vector(yukari) if yukari else (Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0)))
    a1 = t.cross(ref).normalized()
    a2 = t.cross(a1).normalized()
    for _ in range(derin):
        yeni = [pts[0]]
        for i in range(len(pts) - 1):
            m = (pts[i] + pts[i + 1]) * 0.5
            o = a1 * rnd.uniform(-s, s) + a2 * rnd.uniform(-s, s) * (0.35 if yukari else 1.0)
            if duz:
                o = Vector((o.x * duz[0], o.y * duz[1], o.z * duz[2]))
            yeni += [m + o, pts[i + 1]]
        pts = yeni
        s *= 0.5
    return pts


def kanal(y, pts, gen, g=1.0, b=0.0, r0=0.0, r1=1.0, a=1.0, capraz=True, sivri=0.25, kok_kalin=1.0, yatik=None):
    """Kırık yol boyunca çapraz iki yüzlü şerit. gen: yarı genişlik (sayı ya da fn(u)). R: r0..r1 boy boyunca.
    a: A (sayı ya da fn(u)). sivri: uçtaki incelme payı. yatik: verilirse tek şerit bu normalle (zemine yatık)."""
    n = len(pts)
    L = [0.0]
    for i in range(1, n):
        L.append(L[-1] + (pts[i] - pts[i - 1]).length)
    T = max(L[-1], 1e-6)
    gfn = gen if callable(gen) else (lambda u, _g=gen: _g)
    afn = a if callable(a) else (lambda u, _a=a: _a)
    t0 = (pts[1] - pts[0]).normalized()
    ref = Vector((0, 0, 1)) if abs(t0.z) < 0.9 else Vector((1, 0, 0))
    n1 = t0.cross(ref).normalized()
    eksen = [n1, t0.cross(n1).normalized()] if capraz else [n1]
    if yatik is not None:
        eksen = [None]
    halkalar = [[] for _ in eksen]
    for i in range(n):
        u = L[i] / T
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        n1 = (n1 - t * n1.dot(t)).normalized()
        n2 = t.cross(n1).normalized()
        w = gfn(u) * (1.0 if sivri <= 0 or u < 1 - sivri else max(0.08, (1 - u) / sivri)) * (kok_kalin if u < 0.05 else 1.0)
        r = r0 + (r1 - r0) * u
        for k, ax in enumerate(([Vector(yatik).cross(t).normalized()] if yatik is not None else [n1, n2][:len(eksen)])):
            i0 = y.nokta(pts[i] - ax * w, r, g, b, (u, 0.0))
            i1 = y.nokta(pts[i] + ax * w, r, g, b, (u, 1.0))
            y.A.append(afn(u)); y.A.append(afn(u))
            halkalar[k].append((i0, i1))
    for hk in halkalar:
        for i in range(n - 1):
            a0, a1 = hk[i]
            b0, b1 = hk[i + 1]
            y.F.append((a0, b0, b1, a1))
    return y


class YapA(Yap):
    """A (çözülme) kanallı Yap"""
    def __init__(s):
        super().__init__()
        s.A = []

    def ekle(s, o):
        super().ekle(o)
        s.A += getattr(o, "A", [1.0] * len(o.V))

    def kur(s, ad, sert=True):
        if len(s.A) < len(s.V):
            s.A += [1.0] * (len(s.V) - len(s.A))
        ob = nesne(ad, s.V, s.F, s.R, s.G, s.B, s.UV, A=s.A)
        if sert:
            ob["sert"] = 1
        return ob


def dallar(y, ana, adet, boy, gen, rnd, g=0.0, b0=0.0, r_ana=(0.0, 1.0), aci=50.0, yukari=None, derin=3, egim=None, a=1.0, u_ar=(0.1, 0.85)):
    """Ana yolun rastgele noktalarından çıkan ince yan dallar (çatallar). R, ana yoldaki yerinden devam eder."""
    n = len(ana)
    for k in range(adet):
        u = rnd.uniform(*u_ar)
        i = min(n - 2, int(u * (n - 1)))
        p = ana[i]
        t = (ana[i + 1] - ana[i]).normalized()
        yan = t.cross(Vector(yukari) if yukari else Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))).normalized()
        if yan.length < 0.5:
            yan = Vector((1, 0, 0))
        if rnd.random() < 0.5:
            yan = -yan
        d = (t * math.cos(math.radians(aci)) + yan * math.sin(math.radians(aci))).normalized()
        if egim is not None:
            d = egim(d)
        L = boy * rnd.uniform(0.55, 1.0)
        q = kirik_yol(p, p + d * L, derin=derin, sapma=0.22, rnd=rnd, yukari=yukari)
        r_bas = r_ana[0] + (r_ana[1] - r_ana[0]) * u
        kanal(y, q, gen * rnd.uniform(0.7, 1.0), g=g, b=b0 + rnd.random() * 0.5, r0=r_bas, r1=min(1.0, r_bas + 0.25), a=a, sivri=0.6)
    return y


# ---------------------------------------------------------------- önizleme
def _hx(h):
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


def simsek_mat(ad, pal):
    """oyundaki SIMSEK_SH kesitinin kaba eşi: UV.y → m = 1-|2v-1|; m<0.22 koyu kontur, m>0.5 (ana) / 0.62 (lif) açık çekirdek"""
    mat = bpy.data.materials.new(ad)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    L = nt.links.new
    uv = nt.nodes.new("ShaderNodeUVMap"); uv.uv_map = "UV"
    sp = nt.nodes.new("ShaderNodeSeparateXYZ"); L(uv.outputs[0], sp.inputs[0])
    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY_ADD'; L(sp.outputs[1], m1.inputs[0]); m1.inputs[1].default_value = 2.0; m1.inputs[2].default_value = -1.0
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'ABSOLUTE'; L(m1.outputs[0], m2.inputs[0])
    m3 = nt.nodes.new("ShaderNodeMath"); m3.operation = 'SUBTRACT'; m3.inputs[0].default_value = 1.0; L(m2.outputs[0], m3.inputs[1])
    vc = nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"
    sc = nt.nodes.new("ShaderNodeSeparateColor"); L(vc.outputs["Color"], sc.inputs[0])
    # eşik: 0.62 - 0.12 G
    e1 = nt.nodes.new("ShaderNodeMath"); e1.operation = 'MULTIPLY_ADD'; L(sc.outputs[1], e1.inputs[0]); e1.inputs[1].default_value = -0.12; e1.inputs[2].default_value = 0.62
    cek = nt.nodes.new("ShaderNodeMath"); cek.operation = 'GREATER_THAN'; L(m3.outputs[0], cek.inputs[0]); L(e1.outputs[0], cek.inputs[1])
    ana = nt.nodes.new("ShaderNodeMath"); ana.operation = 'GREATER_THAN'; L(m3.outputs[0], ana.inputs[0]); ana.inputs[1].default_value = 0.22
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'
    L(ana.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = (*_hx(pal[0]), 1); mx.inputs[7].default_value = (*_hx(pal[1]), 1)
    mx2 = nt.nodes.new("ShaderNodeMix"); mx2.data_type = 'RGBA'
    L(cek.outputs[0], mx2.inputs[0]); L(mx.outputs[2], mx2.inputs[6]); mx2.inputs[7].default_value = (*[c * 1.0 for c in _hx(pal[2])], 1)
    em = nt.nodes.new("ShaderNodeEmission"); L(mx2.outputs[2], em.inputs["Color"]); em.inputs["Strength"].default_value = 1.6
    out = nt.nodes.new("ShaderNodeOutputMaterial"); L(em.outputs[0], out.inputs[0])
    mat.use_backface_culling = False
    return mat


def kopya(ad, loc=(0, 0, 0), rot=(0, 0, 0), olc=(1, 1, 1), yeni=None):
    """önizleme yerleşimi (dışa aktarmadan SONRA çağır)"""
    src = bpy.data.objects[ad]
    ob = src.copy()
    ob.name = yeni or (ad + "_k")
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = tuple(math.radians(r) for r in rot)
    ob.scale = olc
    return ob


def onizle_r(id_, aile="E", acilar=None, kati=None, zemin=True, zemin_boy=40.0, gizle=(), gece=True):
    """Kanal nesneleri SIMSEK bantlarıyla (kendi ışığı), kati={nesne_adı_öneki: palet adı (PALET) ya da 3 HEX [açık, ana, koyu]} lit 3 bant.
    acilar: [(ad, kamera_konum, hedef, ortho_olcek)] ortho. Çıktı: Ekran görüntüleri/2026-12-22/BLENDER_<id>_<ad>.png"""
    kati = kati or {}
    pal = RAI[aile] if isinstance(aile, str) else aile
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH':
            continue
        if any(ob.name.startswith(g) for g in gizle):
            ob.hide_render = True
            continue
        if "Col" not in ob.data.color_attributes:
            continue
        k = next((v for kk, v in kati.items() if ob.name.startswith(kk)), None)
        if k is not None:
            mat = DO._tas_mat("m_" + ob.name, PALET[k] if isinstance(k, str) else k)
        else:
            mat = simsek_mat("m_" + ob.name, pal)
        ob.data.materials.clear()
        ob.data.materials.append(mat)
    sc = bpy.context.scene
    if zemin:
        bpy.ops.mesh.primitive_plane_add(size=zemin_boy, location=(0, 0, -0.01))
        zp = bpy.context.active_object
        zm = bpy.data.materials.new("zemin"); zm.use_nodes = True
        b = zm.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.13, 0.17, 0.1, 1) if not gece else (0.05, 0.06, 0.07, 1); b.inputs["Roughness"].default_value = 1
        zp.data.materials.append(zm)
    sun = bpy.data.objects.new("gunes", bpy.data.lights.new("gunes", 'SUN'))
    sun.data.energy = math.pi
    sun.rotation_euler = (math.radians(48), 0, math.radians(-150))
    sc.collection.objects.link(sun)
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 1600, 800
    sc.eevee.taa_render_samples = 16
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.03, 0.035, 0.05) if gece else (0.35, 0.42, 0.5)
    sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'
    kl = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    cikan = []
    for ad, loc, hedef, olcek in (acilar or [("yan", (0, -14, 2), (0, 0, 1.5), 8.0)]):
        cam.location = loc
        d = Vector(hedef) - Vector(loc)
        if abs(d.normalized().z) > 0.98:
            cam.rotation_euler = (0, 0, 0)
        else:
            cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc.render.filepath)
    print("ONIZLEME", cikan)
