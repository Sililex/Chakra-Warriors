# Doton v2 kart 001-008 yardımcıları (yalnız şekil kurma + ışıklı önizleme; her tekniğin şekli kendi betiğinde).
# Eksen (v2_kit ile aynı): Blender +Y = tekniğin önü (Godot -Z), +Z yukarı (Godot +Y).
# Köşe rengi (Doton rehberi): R = yüzeye yakınlık (0 gömülü kök -> 1 dış yüz; koyu kök bandı R < 0.18), G = kırık kenar (>= 0.62 ışık alan sırt),
# B = hareket evresi, A = çözülme sırası (0 önce çözülür).
# Sert taş: Duz yapıcı (her yüz kendi köşeleriyle -> düz, geniş, temiz pah düzlemleri; dışa aktarımda bölünmez: ad "tas*").
# Yumuşak çamur / kil / beden: YapA (v2_kit Yap + A), dışa aktarımda bir kez yumuşak alt bölüm.
import bpy, math, random, os
from mathutils import Vector, Matrix, noise
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import nesne, Yap, KOK


# ------------------------------------------------------------------ sert taş: düz yüzlü yapıcı
class Duz:
    def __init__(s):
        s.V, s.F, s.R, s.G, s.B, s.A, s.UV = [], [], [], [], [], [], []

    def yuz(s, pts, g=0.35, b=0.0, a=1.0, rfn=None):
        """pts: Vector listesi (dışa bakan yüz CCW). rfn(p) -> R (yoksa 1)."""
        idx = []
        for p in pts:
            p = Vector(p)
            s.V.append(p)
            s.R.append(1.0 if rfn is None else max(0.0, min(1.0, rfn(p))))
            s.G.append(g); s.B.append(b)
            s.A.append(a(p) if callable(a) else a)
            s.UV.append((p.x * 0.5 + p.y * 0.3, p.z * 0.5))
            idx.append(len(s.V) - 1)
        s.F.append(tuple(idx))

    def ekle(s, o):
        n = len(s.V)
        s.V += o.V; s.R += o.R; s.G += o.G; s.B += o.B; s.A += o.A; s.UV += o.UV
        s.F += [tuple(i + n for i in f) for f in o.F]

    def donustur(s, M, kay=(0, 0, 0)):
        for i, v in enumerate(s.V):
            s.V[i] = M @ v + Vector(kay)
        if M.determinant() < 0:
            s.F = [tuple(reversed(f)) for f in s.F]
        return s

    def kur(s, ad):
        ob = nesne(ad, s.V, s.F, s.R, s.G, s.B, s.UV, A=s.A)
        ob["sert"] = 1
        return ob


class YapA(Yap):
    """v2_kit Yap + A (çözülme sırası)"""
    def __init__(s):
        super().__init__()
        s.A = []

    def nokta(s, p, r, g, b, uv, a=1.0):
        s.A.append(a)
        return super().nokta(p, r, g, b, uv)

    def ekle(s, o):
        oa = list(o.A) if hasattr(o, "A") and len(o.A) == len(o.V) else [1.0] * len(o.V)
        super().ekle(o)
        s.A += oa

    def kur(s, ad):
        A = s.A if len(s.A) == len(s.V) else None
        return nesne(ad, s.V, s.F, s.R, s.G, s.B, s.UV, A=A)


def ofset(poly, d):
    """2B çokgen (CCW) içe d kadar (miter)"""
    n = len(poly)
    out = []
    for i in range(n):
        p0, p1, p2 = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        e1 = (p1 - p0).normalized(); e2 = (p2 - p1).normalized()
        n1 = Vector((-e1.y, e1.x)); n2 = Vector((-e2.y, e2.x))
        m = (n1 + n2)
        if m.length < 1e-6:
            m = n1
        m.normalize()
        k = d / max(0.3, m.dot(n1))
        out.append(p1 + m * k)
    return out


def pah_kose(poly, c):
    """Her köşeyi iki noktayla kes (dikey pah düzlemi). Döner: (yeni çokgen, her kenarın pah mı olduğu listesi)"""
    n = len(poly)
    out, pah = [], []
    for i in range(n):
        p0, p1, p2 = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        a = p1 + (p0 - p1).normalized() * min(c, (p0 - p1).length * 0.3)
        b = p1 + (p2 - p1).normalized() * min(c, (p2 - p1).length * 0.3)
        out += [a, b]
        pah += [True, False]   # a->b pah, b->(sonraki a) ana yüz
    return out, pah


def prizma(d, poly, z0, z1, pah=0.12, kose=0.0, rfn=None, g_ana=0.32, g_pah=0.9, b=0.0, a=1.0, ust_g=0.45, alt_kapak=False, egim=None):
    """Düz yüzlü pahlı prizma: poly (XY, CCW) z0..z1. Üst kenar pah bandı (içe pah), dikey köşeler pahlı (kose).
    egim(p2) -> üst yüz z kayması (kırık üst yüz için; düz yürüyüş yüzeyinde None)."""
    if kose > 0:
        poly, pk = pah_kose(poly, kose)
    else:
        pk = [False] * len(poly)
    n = len(poly)
    ic = ofset(poly, pah) if pah > 0 else poly
    zt = lambda p, z: z + (egim(p) if egim else 0.0)
    for i in range(n):
        j = (i + 1) % n
        p, q = Vector(poly[i]), Vector(poly[j])
        g = g_pah if pk[i] else g_ana
        d.yuz([Vector((p.x, p.y, z0)), Vector((q.x, q.y, z0)), Vector((q.x, q.y, zt(q, z1 - pah))), Vector((p.x, p.y, zt(p, z1 - pah)))], g, b, a, rfn)
        if pah > 0:
            pi_, qi = Vector(ic[i]), Vector(ic[j])
            d.yuz([Vector((p.x, p.y, zt(p, z1 - pah))), Vector((q.x, q.y, zt(q, z1 - pah))), Vector((qi.x, qi.y, zt(qi, z1))), Vector((pi_.x, pi_.y, zt(pi_, z1)))], g_pah, b, a, rfn)
    d.yuz([Vector((p.x, p.y, zt(p, z1))) for p in map(Vector, ic)], ust_g, b, a, rfn)
    if alt_kapak:
        d.yuz([Vector((p.x, p.y, z0)) for p in reversed([Vector(x) for x in poly])], g_ana, b, a, rfn)


def loft_duz(d, halkalar, pk=None, rfn=None, g_ana=0.32, g_pah=0.9, b=0.0, a=1.0, uc=None, alt_kapak=True, g_bant=None):
    """Düz yüzlü halka loft'u: halkalar = [[Vector3...], ...] eşit sayıda nokta, CCW (yukarıdan). pk[i]: i->i+1 kenarı pah mı.
    uc: son halkanın üstünde tek sivri nokta (Vector3) ya da None (düz kapak)."""
    n = len(halkalar[0])
    pk = pk or [False] * n
    for k in range(len(halkalar) - 1):
        A_, B_ = halkalar[k], halkalar[k + 1]
        for i in range(n):
            j = (i + 1) % n
            if g_bant is not None:
                g = min(1.0, g_bant[k] + (0.1 if pk[i] else 0.0))
            else:
                g = g_pah if pk[i] else g_ana
            d.yuz([A_[i], A_[j], B_[j], B_[i]], g, b, a, rfn)
    son = halkalar[-1]
    if uc is not None:
        for i in range(n):
            j = (i + 1) % n
            d.yuz([son[i], son[j], uc], g_pah if pk[i] else 0.75, b, a, rfn)
    else:
        d.yuz(list(son), 0.5, b, a, rfn)
    if alt_kapak:
        d.yuz(list(reversed(halkalar[0])), g_ana, b, a, rfn)


def tas_topak(d, merkez, boyut, tohum, kesim=7, basik=0.7, g=0.32, b=0.0, a=1.0, rfn=None):
    """Kırık taş topağı: kutunun köşelerinden birkaç geniş düzlemle kesilmiş dışbükey gövde (az sayıda temiz pah).
    Dışbükey gövde düzlem kesişiminden değil, köşeleri kesilmiş prizma loft'undan kurulur."""
    rnd = random.Random(tohum)
    sx, sy, sz = boyut
    m = 6
    taban = []
    for i in range(m):
        an = i / m * math.tau + rnd.uniform(-0.25, 0.25)
        rr = 1.0 + rnd.uniform(-0.18, 0.12)
        taban.append(Vector((math.cos(an) * sx * rr, math.sin(an) * sy * rr)))
    poly, pk = pah_kose(taban, min(sx, sy) * 0.22)
    zs = [0.0, sz * 0.55, sz * basik + sz * 0.3]
    olc = [0.88, 1.0, 0.55 + rnd.uniform(-0.1, 0.1)]
    egik = Vector((rnd.uniform(-0.15, 0.15) * sx, rnd.uniform(-0.15, 0.15) * sy))
    halk = []
    for k, z in enumerate(zs):
        h = []
        for p in poly:
            q = p * olc[k] + egik * (k / 2.0)
            h.append(Vector((q.x, q.y, z + (rnd.uniform(-0.08, 0.08) * sz if k == 2 else 0.0))) + Vector(merkez))
        halk.append(h)
    # yan pahlar ana yüzle aynı tonda (çizgili görünmesin); üst eğik bant ışık alan sırt
    loft_duz(d, halk, pk, rfn, g_ana=g, b=b, a=a, g_bant=[min(0.5, g + 0.05), 0.78])


# ------------------------------------------------------------------ ışıklı önizleme (oyundaki 3 bant gölgelendiricinin Blender eşi)
def _hx(h):
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


PAL = {
    "T": ["D0A274", "90664B", "49362F"], "S": ["BA9268", "82604B", "3C302C"], "M": ["AE8052", "704C37", "392B28"],
    "Y": ["AE9574", "68503F", "302825"], "A": ["ABB2B9", "656779", "303039"], "D": ["C19668", "846349", "45372F"],
    "K": ["F3EDD3", "D9C8A5", "8E785F"], "CIM": ["8FB05A", "5E7F3A", "2F4424"], "INSAN": ["9AA0AA", "5E6470", "2A2E36"],
    "ZEMIN": ["7E9A55", "5C7440", "34442A"], "DAMAR": ["E8FFF8", "BFF2EA", "7FD9D0"], "SICAK": ["FFD98A", "F08A3C", "8A3A1C"],
}


def toon_mat(ad, pal, isik=True):
    c0, c1, c2 = [_hx(h) for h in PAL[pal]] if isinstance(pal, str) else [_hx(h) for h in pal]
    mat = bpy.data.materials.new("t_" + ad)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    L = nt.links.new
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    if not isik:
        em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*c1, 1)
        L(em.outputs[0], out.inputs[0])
        return mat
    df = nt.nodes.new("ShaderNodeBsdfDiffuse"); df.inputs["Color"].default_value = (1, 1, 1, 1)
    s2r = nt.nodes.new("ShaderNodeShaderToRGB"); L(df.outputs[0], s2r.inputs[0])
    bw = nt.nodes.new("ShaderNodeRGBToBW"); L(s2r.outputs[0], bw.inputs[0])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
    el = cr.color_ramp.elements
    el[0].position = 0.0; el[0].color = (*c2, 1)
    el[1].position = 0.16; el[1].color = (*c1, 1)
    e3 = el.new(0.95); e3.color = (*c0, 1)
    L(bw.outputs[0], cr.inputs[0])
    # ışık rengi / şiddeti: Shader-to-RGB rengi ile çarp (gece mavi, gündüz beyaz)
    nrm = nt.nodes.new("ShaderNodeMix"); nrm.data_type = 'RGBA'; nrm.blend_type = 'MULTIPLY'; nrm.inputs[0].default_value = 1.0
    L(cr.outputs[0], nrm.inputs[6])
    ton = nt.nodes.new("ShaderNodeRGB"); ton.name = "ISIK_TON"; ton.outputs[0].default_value = (1, 1, 1, 1)
    L(ton.outputs[0], nrm.inputs[7])
    # köşe rengi: kök (R < 0.18) koyu, sırt (G > 0.62) açık
    at = nt.nodes.new("ShaderNodeVertexColor"); at.layer_name = "Col"
    sp = nt.nodes.new("ShaderNodeSeparateColor"); L(at.outputs["Color"], sp.inputs[0])
    kok = nt.nodes.new("ShaderNodeMath"); kok.operation = 'LESS_THAN'; L(sp.outputs[0], kok.inputs[0]); kok.inputs[1].default_value = 0.18
    srt = nt.nodes.new("ShaderNodeMath"); srt.operation = 'GREATER_THAN'; L(sp.outputs[1], srt.inputs[0]); srt.inputs[1].default_value = 0.62
    m1 = nt.nodes.new("ShaderNodeMix"); m1.data_type = 'RGBA'; m1.inputs[7].default_value = (*c2, 1)
    km = nt.nodes.new("ShaderNodeMath"); km.operation = 'MULTIPLY'; L(kok.outputs[0], km.inputs[0]); km.inputs[1].default_value = 0.85
    L(km.outputs[0], m1.inputs[0]); L(nrm.outputs[2], m1.inputs[6])
    m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = 'RGBA'; m2.inputs[7].default_value = (*c0, 1)
    sm = nt.nodes.new("ShaderNodeMath"); sm.operation = 'MULTIPLY'; L(srt.outputs[0], sm.inputs[0]); sm.inputs[1].default_value = 0.45
    L(sm.outputs[0], m2.inputs[0]); L(m1.outputs[2], m2.inputs[6])
    em = nt.nodes.new("ShaderNodeEmission"); L(m2.outputs[2], em.inputs["Color"])
    L(em.outputs[0], out.inputs[0])
    return mat


def malzeme_ver(eslem):
    """eslem: {ad_öneki: palet}. Önek eşleşmeyen nesne T alır."""
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH':
            continue
        pal = "T"
        for on, p in eslem.items():
            if ob.name.startswith(on):
                pal = p
        ob.data.materials.clear()
        ob.data.materials.append(toon_mat(ob.name, pal))


def sahne_ek(zemin=True, insan=None, zemin_boy=60.0):
    """Ölçek için zemin düzlemi ve 1.8 m insan silueti (kapsül)"""
    obs = []
    if zemin:
        bpy.ops.mesh.primitive_plane_add(size=zemin_boy, location=(0, 0, -0.002))
        z = bpy.context.active_object; z.name = "_zemin"
        z.data.materials.append(toon_mat("_zemin", "ZEMIN"))
        obs.append(z)
    if insan is not None:
        bpy.ops.mesh.primitive_cylinder_add(radius=0.28, depth=1.25, location=(insan[0], insan[1], 0.78), vertices=16)
        g = bpy.context.active_object; g.name = "_insan"
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.17, location=(insan[0], insan[1], 1.58), segments=16, ring_count=8)
        h = bpy.context.active_object; h.name = "_insan_bas"
        for o in (g, h):
            o.data.materials.append(toon_mat(o.name, "INSAN"))
            obs.append(o)
    return obs


def isik_kur(gece=False):
    sc = bpy.context.scene
    for ob in list(sc.objects):
        if ob.type == 'LIGHT':
            bpy.data.objects.remove(ob)
    ld = bpy.data.lights.new("gunes", 'SUN')
    ld.energy = 1.4 if gece else 3.6
    ld.color = (0.55, 0.65, 1.0) if gece else (1.0, 0.95, 0.86)
    ld.angle = math.radians(1.0)
    lo = bpy.data.objects.new("gunes", ld)
    sc.collection.objects.link(lo)
    lo.rotation_euler = (math.radians(48), math.radians(-8), math.radians(-35 if not gece else 140))
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.03, 0.04, 0.08, 1) if gece else (0.42, 0.52, 0.66, 1)
    bg.inputs[1].default_value = 0.35 if gece else 0.55
    sc.world = w
    ton = (0.52, 0.6, 0.85, 1) if gece else (1, 1, 1, 1)
    for m in bpy.data.materials:
        if m.node_tree and "ISIK_TON" in m.node_tree.nodes:
            m.node_tree.nodes["ISIK_TON"].outputs[0].default_value = ton


def render_ayar(x=1600, y=900):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = x, y
    sc.render.film_transparent = False
    sc.eevee.taa_render_samples = 24
    try:
        sc.eevee.use_shadows = True
    except Exception:
        pass
    sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.get("cam")
    if cam is None:
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        sc.collection.objects.link(cam)
    sc.camera = cam
    return cam


def kamera(cam, loc, hedef, persp=True, olcek=10.0, lens=35.0):
    cam.location = loc
    cam.rotation_euler = (Vector(hedef) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'PERSP' if persp else 'ORTHO'
    cam.data.lens = lens
    cam.data.ortho_scale = olcek
    cam.data.clip_end = 500


def klasor():
    kl = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    return kl


def cek(ad):
    sc = bpy.context.scene
    sc.render.filepath = os.path.join(klasor(), ad + ".png")
    bpy.ops.render.render(write_still=True)
    return sc.render.filepath


def serit(ad, dosyalar, sutun=None):
    """Kare görüntülerini yan yana / ızgara halinde tek görüntüde birleştir (numpy)"""
    import numpy as np
    imgs = []
    for f in dosyalar:
        im = bpy.data.images.load(f)
        w, h = im.size
        px = np.empty(w * h * 4, dtype=np.float32)
        im.pixels.foreach_get(px)
        imgs.append(px.reshape(h, w, 4))
        bpy.data.images.remove(im)
    n = len(imgs)
    sutun = sutun or n
    satir = (n + sutun - 1) // sutun
    h, w = imgs[0].shape[:2]
    tuval = np.ones((satir * h, sutun * w, 4), dtype=np.float32)
    for k, im in enumerate(imgs):
        r, c = k // sutun, k % sutun
        # Blender pikselleri alt satır önce: üst satır = son satır
        y0 = (satir - 1 - r) * h
        tuval[y0:y0 + h, c * w:(c + 1) * w] = im
        # kare arası ince koyu çizgi
        tuval[y0:y0 + h, c * w:c * w + 3] = (0.05, 0.05, 0.05, 1)
    out = bpy.data.images.new(ad, sutun * w, satir * h, alpha=True)
    out.pixels.foreach_set(tuval.ravel())
    out.filepath_raw = os.path.join(klasor(), ad + ".png")
    out.file_format = 'PNG'
    out.save()
    for f in dosyalar:
        try:
            os.remove(f)
        except OSError:
            pass
    return out.filepath_raw


def kareler(id_, kur_t, sure, kamera_fn, yavas=False, n=8, x=560, y=560, sutun=None):
    """Hareket şeridi, 60 kare/sn örnek. Normal hız: hareket sure sn, 60 kare/sn kareleri arasından eşit aralıklı n tanesi.
    %25 hız: aynı hareket 4 kat yavaş oynar (60 kare/sn'de sure*240 kare); bunlardan eşit aralıklı n tanesi (gerçek zamanda 1/240 sn adım)."""
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = x, y
    hiz = 240.0 if yavas else 60.0
    toplam = int(round(sure * hiz))
    secim = sorted(set(int(round(i * toplam / (n - 1))) for i in range(n)))
    dosyalar = []
    kl = klasor()
    for k, f in enumerate(secim):
        kur_t(f / hiz)
        kamera_fn()
        sc.render.filepath = os.path.join(kl, "_k_%s_%d.png" % (id_, k))
        bpy.ops.render.render(write_still=True)
        dosyalar.append(sc.render.filepath)
    return serit("BLENDER_%s_kareler_%s" % (id_, "yuzde25" if yavas else "normal"), dosyalar, sutun)


def ucgen_say(onek=None):
    t = 0
    for ob in bpy.context.scene.objects:
        if ob.type == 'MESH' and not ob.name.startswith("_") and (onek is None or ob.name.startswith(onek)):
            ob.data.calc_loop_triangles()
            t += len(ob.data.loop_triangles)
    return t
