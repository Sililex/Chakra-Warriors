# Raiton v2 kart 051-060 yardımcıları (yalnız geometri kurma araçları + önizleme; her tekniğin şekli kendi betiğinde).
# Köşe rengi (Raiton rehberi): R = kökten uca ilerleme, G = dal yoğunluğu (1 ana omurga, ~0.45 çatal, 0 ince lif), B = faz, A = çözülme sırası.
# Şimşek kanalı: kesişen iki dar şerit (kamera yana geçince kaybolmaz); UV.y şerit kesiti (0 / 1 kenar = koyu kontur, orta = beyaz çekirdek).
# Şimşek kanalları "sert_*" adlıdır: kırıklar keskin kalsın diye yumuşatılmaz (disa_aktar). Katı gövdeler (çubuk, sütun, bakla, bulut)
# kendi adıyla yumuşatılır; kırık yüzlü taş "kaya_*".
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import *
import bpy
from mathutils import Vector, Matrix, noise


class Y(Yap):
    """Yap + A (çözülme) kanalı"""
    def __init__(s):
        super().__init__()
        s.A = []

    def nokta(s, p, r, g, b, uv, a=1.0):
        s.A.append(a)
        return super().nokta(p, r, g, b, uv)

    def ekle(s, o):
        n = len(s.V)
        s.V += o.V; s.R += o.R; s.G += o.G; s.B += o.B; s.UV += o.UV
        s.A += getattr(o, "A", [1.0] * len(o.V))
        s.F += [tuple(i + n for i in f) for f in o.F]

    def kur(s, ad, sert=False):
        ob = nesne(ad, s.V, s.F, s.R, s.G, s.B, s.UV, s.A)
        if sert:
            ob["sert"] = 1
        return ob


def V3(*a):
    return Vector(a if len(a) == 3 else a[0])


def md_yol(p0, p1, derinlik=4, genlik=0.28, dik=None, sabit=True):
    """Orta nokta kaydırmalı kırık yol (şimşek): her adımda segment ortası yana kayar, genlik segment boyuyla orantılı (keskin kırık).
    dik: kaymayı bir düzleme kısıtla (ör. yere yatık ağ için Vector((0,0,1)) = yalnız yatay kayma)"""
    pts = [V3(p0), V3(p1)]
    for _ in range(derinlik):
        yeni = [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            m = (a + b) * 0.5
            t = (b - a)
            L = t.length
            t = t.normalized()
            r = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1)))
            if dik is not None:
                r -= dik * r.dot(dik)
            r -= t * r.dot(t)
            yeni += [m + r * genlik * L, b]
        pts = yeni
    return pts


def _cerceve(t, ref):
    n = ref - t * ref.dot(t)
    if n.length < 1e-4:
        n = Vector((1, 0, 0)) - t * t.x
    n.normalize()
    return n, t.cross(n).normalized()


def serit(pts, w_fn, g=1.0, faz=0.0, r0=0.0, r1=1.0, a_fn=None, kat=2, ref=Vector((0, 0, 1)), dik_oran=1.0, oran0=1.0):
    """Kırık yol boyunca kesişen 'kat' adet iki yüzlü şerit. w_fn(u) yarı genişlik. R kökten uca r0..r1 (yay boyu), G, B=faz, A=a_fn(u).
    kat=1: yalnız ref'e dik (yere yatık) şerit; dik_oran: ikinci şeridin genişlik oranı"""
    y = Y()
    L = [0.0]
    for a, b in zip(pts[:-1], pts[1:]):
        L.append(L[-1] + (b - a).length)
    top = max(L[-1], 1e-6)
    for kk in range(kat):
        aci = kk * math.pi / kat
        ilk = len(y.V)
        for i, p in enumerate(pts):
            u = L[i] / top
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            n, bn = _cerceve(t, ref)
            yon = n * math.cos(aci) + bn * math.sin(aci)
            if kat == 1:
                yon = bn
            w = w_fn(u) * (oran0 if kk == 0 else dik_oran)
            r = r0 + (r1 - r0) * u
            a = a_fn(u) if a_fn else 1.0
            y.nokta(p - yon * w, r, g, faz, (u, 0.0), a)
            y.nokta(p + yon * w, r, g, faz, (u, 1.0), a)
        for i in range(len(pts) - 1):
            q = ilk + i * 2
            y.F.append((q, q + 1, q + 3, q + 2))
    return y


def dallar(ana_pts, adet, boy, aci, g=0.45, w=0.03, faz=0.0, r0=0.0, r1=1.0, derinlik=3, genlik=0.3, ince=0, a_fn=None,
           u_aralik=(0.1, 0.9), dik=None, yon_fn=None, kat=2, ref=Vector((0, 0, 1))):
    """Ana yoldan çıkan çatallar (ileri eğik); ince>0 ise her çataldan G=0 ince lifler. Dönüş: Y"""
    y = Y()
    n = len(ana_pts)
    for k in range(adet):
        u = random.uniform(*u_aralik)
        i = min(n - 2, max(0, int(u * (n - 1))))
        p0 = ana_pts[i]
        t = (ana_pts[i + 1] - ana_pts[i]).normalized()
        if yon_fn:
            d = yon_fn(u, t)
        else:
            r = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1)))
            if dik is not None:
                r -= dik * r.dot(dik)
            r -= t * r.dot(t)
            r.normalize()
            d = (t * math.cos(aci) + r * math.sin(aci)).normalized()
        b = boy(u) if callable(boy) else boy * random.uniform(0.6, 1.1)
        p1 = p0 + d * b
        yol = md_yol(p0, p1, derinlik, genlik, dik)
        ru = r0 + (r1 - r0) * u
        rb = min(1.0, ru + (r1 - r0) * 0.25)
        y.ekle(serit(yol, lambda q, w=w: w * (1.0 - 0.75 * q), g, faz + random.random() * 0.3, ru, rb, a_fn, kat=kat, ref=ref))
        for _ in range(ince):
            j = random.randint(1, len(yol) - 2)
            tt = (yol[j + 1] - yol[j]).normalized()
            rr = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1)))
            if dik is not None:
                rr -= dik * rr.dot(dik)
            rr -= tt * rr.dot(tt)
            dd = (tt + rr.normalized() * 0.9).normalized()
            yy = md_yol(yol[j], yol[j] + dd * b * random.uniform(0.25, 0.45), 2, 0.35, dik)
            y.ekle(serit(yy, lambda q, w=w: w * 0.4 * (1.0 - 0.8 * q), 0.0, faz + random.random(), ru, rb, a_fn, kat=kat, ref=ref))
    return y


def torna(profil, m=12, g_fn=None, r_fn=None, b=0.5, ofs=Vector((0, 0, 0)), ekseni="z", kapa=True, a_fn=None):
    """Dönel katı (çubuk / sütun gövdesi): profil = [(boy, yarıçap)] (eksen boyunca). g_fn(i_kenar, aci, u) sırt, r_fn(u) kök koyuluğu"""
    y = Y()
    halka = []
    for i, (h, rr) in enumerate(profil):
        u = i / max(1, len(profil) - 1)
        hk = []
        for j in range(m):
            a = j / m * math.tau
            if ekseni == "z":
                p = Vector((math.cos(a) * rr, math.sin(a) * rr, h))
            else:   # y ekseni (ileri)
                p = Vector((math.cos(a) * rr, h, -math.sin(a) * rr))   # dış yüz dışa baksın
            g = g_fn(j, a, u) if g_fn else 0.3
            r = r_fn(u) if r_fn else 1.0
            hk.append(y.nokta(p + ofs, r, g, b, (u, j / m), a_fn(u) if a_fn else 1.0))
        halka.append(hk)
    for i in range(len(halka) - 1):
        for j in range(m):
            y.F.append((halka[i][j], halka[i][(j + 1) % m], halka[i + 1][(j + 1) % m], halka[i + 1][j]))
    if kapa:
        for hk, ters in ((halka[0], True), (halka[-1], False)):
            c = sum((y.V[q] for q in hk), Vector()) / len(hk)
            ci = y.nokta(c, y.R[hk[0]], y.G[hk[0]], b, (0.5, 0.5), y.A[hk[0]])
            for j in range(m):
                f = (hk[j], hk[(j + 1) % m], ci)
                y.F.append(tuple(reversed(f)) if ters else f)
    return y


def tasi(y, M=None, kay=(0, 0, 0), olc=(1, 1, 1)):
    M = M or Matrix.Identity(3)
    for i, v in enumerate(y.V):
        y.V[i] = M @ Vector((v.x * olc[0], v.y * olc[1], v.z * olc[2])) + Vector(kay)
    if olc[0] * olc[1] * olc[2] < 0:
        y.F = [tuple(reversed(f)) for f in y.F]
    return y


def rot(ax, deg):
    return Matrix.Rotation(math.radians(deg), 3, ax)


# ---------------------------------------------------------------- yer izi dokusu: Lichtenberg dallı yanık (her teknik kendi parametresiyle)
def lichtenberg(S, tohum, kollar=7, boy=0.9, kalin=0.035, cekirdek=0.18, uzun=1.0, renk=(0.07, 0.075, 0.09), cizgi_a=0.92, sapma=0.5):
    random.seed(tohum)
    px = [0.0] * (S * S * 4)

    def boya(x, z, r, a, ton):
        cx, cz = (x * 0.5 + 0.5) * S, (z * 0.5 + 0.5) * S
        rp = max(0.6, r * S * 0.5)
        for yy in range(max(0, int(cz - rp - 1)), min(S, int(cz + rp + 2))):
            for xx in range(max(0, int(cx - rp - 1)), min(S, int(cx + rp + 2))):
                d = math.hypot(xx + 0.5 - cx, yy + 0.5 - cz)
                if d <= rp:
                    i = (yy * S + xx) * 4
                    k = min(1.0, (rp - d) / 1.2)   # kenar yumuşatma (1 piksel)
                    aa = a * k
                    if aa > px[i + 3]:
                        px[i:i + 4] = [renk[0] * ton, renk[1] * ton, renk[2] * ton, aa]

    # merkez: düzensiz sınırlı koyu leke (3 ton)
    for yy in range(S):
        for xx in range(S):
            x = xx / S * 2 - 1; z = (yy / S * 2 - 1) / uzun
            r = math.hypot(x, z); a = math.atan2(z, x)
            sinir = cekirdek * (1.0 + 0.35 * noise.noise(Vector((math.cos(a) * 1.4, math.sin(a) * 1.4, tohum * 0.37))))
            if r < sinir:
                i = (yy * S + xx) * 4
                k = r / sinir
                px[i:i + 4] = [renk[0] * (0.6 if k < 0.6 else 1.0), renk[1] * (0.6 if k < 0.6 else 1.0), renk[2] * (0.6 if k < 0.6 else 1.0), 0.9]

    def kol(x, z, a, uz, w, derin):
        adim = 0.02
        n = int(uz / adim)
        for s in range(n):
            a += random.uniform(-sapma, sapma)
            x += math.cos(a) * adim; z += math.sin(a) * adim * uzun
            if abs(x) > 0.98 or abs(z) > 0.98:
                return
            ww = w * (1.0 - 0.7 * s / n)
            boya(x, z, ww, cizgi_a * (1.0 - 0.35 * s / n), 1.0)
            if derin < 3 and random.random() < 0.06:
                kol(x, z, a + random.choice((-1, 1)) * random.uniform(0.5, 1.0), uz * random.uniform(0.3, 0.5), ww * 0.7, derin + 1)

    for k in range(kollar):
        a = k / kollar * math.tau + random.uniform(-0.3, 0.3)
        kol(math.cos(a) * cekirdek * 0.8, math.sin(a) * cekirdek * 0.8 * uzun, a, boy * random.uniform(0.6, 1.0), kalin, 0)
    return (S, px)


# ---------------------------------------------------------------- önizleme (oyundaki iki malzemenin kaba eşi)
PAL = {
    "E": ["225BD7", "64CFFF", "E8FCFF"], "A": ["224CB8", "4FAFFF", "CBF9FF"], "J": ["335978", "6AD4FF", "EDFAFF"],
    "G": ["263C67", "559CED", "D9F5FF"], "V": ["482184", "AC61FF", "F5DFFF"],
}


def _hx(h):
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


def _mat_simsek(ad, pal):
    mat = bpy.data.materials.new(ad)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear(); L = nt.links.new
    uv = nt.nodes.new("ShaderNodeUVMap"); uv.uv_map = "UV"
    sx = nt.nodes.new("ShaderNodeSeparateXYZ"); L(uv.outputs[0], sx.inputs[0])
    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY_ADD'; L(sx.outputs[1], m1.inputs[0]); m1.inputs[1].default_value = 2; m1.inputs[2].default_value = -1
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'ABSOLUTE'; L(m1.outputs[0], m2.inputs[0])
    m3 = nt.nodes.new("ShaderNodeMath"); m3.operation = 'SUBTRACT'; m3.inputs[0].default_value = 1; L(m2.outputs[0], m3.inputs[1])
    va = nt.nodes.new("ShaderNodeVertexColor"); va.layer_name = "Col"
    sp = nt.nodes.new("ShaderNodeSeparateColor"); L(va.outputs[0], sp.inputs[0])
    # eşik: ana 0.22, çekirdek 0.62 - 0.12 G
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = 'MULTIPLY_ADD'; L(sp.outputs[1], gt.inputs[0]); gt.inputs[1].default_value = -0.12; gt.inputs[2].default_value = 0.62
    c1 = nt.nodes.new("ShaderNodeMath"); c1.operation = 'GREATER_THAN'; L(m3.outputs[0], c1.inputs[0]); c1.inputs[1].default_value = 0.22
    c2 = nt.nodes.new("ShaderNodeMath"); c2.operation = 'GREATER_THAN'; L(m3.outputs[0], c2.inputs[0]); L(gt.outputs[0], c2.inputs[1])
    x1 = nt.nodes.new("ShaderNodeMix"); x1.data_type = 'RGBA'; L(c1.outputs[0], x1.inputs[0]); x1.inputs[6].default_value = (*_hx(pal[0]), 1); x1.inputs[7].default_value = (*_hx(pal[1]), 1)
    x2 = nt.nodes.new("ShaderNodeMix"); x2.data_type = 'RGBA'; L(c2.outputs[0], x2.inputs[0]); L(x1.outputs[2], x2.inputs[6]); x2.inputs[7].default_value = (*_hx(pal[2]), 1)
    em = nt.nodes.new("ShaderNodeEmission"); L(x2.outputs[2], em.inputs[0]); em.inputs[1].default_value = 1.4
    out = nt.nodes.new("ShaderNodeOutputMaterial"); L(em.outputs[0], out.inputs[0])
    return mat


def _mat_govde(ad, pal3):
    """pal3 = [ışık alan sırt, ana, koyu kök] (oyundaki govde() gibi): G>0.62 sırt, R<0.18 kök; diffuse + güneş"""
    mat = bpy.data.materials.new(ad)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear(); L = nt.links.new
    va = nt.nodes.new("ShaderNodeVertexColor"); va.layer_name = "Col"
    sp = nt.nodes.new("ShaderNodeSeparateColor"); L(va.outputs[0], sp.inputs[0])
    c1 = nt.nodes.new("ShaderNodeMath"); c1.operation = 'LESS_THAN'; L(sp.outputs[0], c1.inputs[0]); c1.inputs[1].default_value = 0.18
    c2 = nt.nodes.new("ShaderNodeMath"); c2.operation = 'GREATER_THAN'; L(sp.outputs[1], c2.inputs[0]); c2.inputs[1].default_value = 0.62
    x1 = nt.nodes.new("ShaderNodeMix"); x1.data_type = 'RGBA'; L(c1.outputs[0], x1.inputs[0]); x1.inputs[6].default_value = (*_hx(pal3[1]), 1); x1.inputs[7].default_value = (*_hx(pal3[2]), 1)
    x2 = nt.nodes.new("ShaderNodeMix"); x2.data_type = 'RGBA'; L(c2.outputs[0], x2.inputs[0]); L(x1.outputs[2], x2.inputs[6]); x2.inputs[7].default_value = (*_hx(pal3[0]), 1)
    df = nt.nodes.new("ShaderNodeBsdfDiffuse"); L(x2.outputs[2], df.inputs[0])
    out = nt.nodes.new("ShaderNodeOutputMaterial"); L(df.outputs[0], out.inputs[0])
    return mat


def onizle2(id_, aile="E", yerlesim=None, acilar=None, govdeler=None, zemin=True):
    """govdeler: {nesne_adı: [sırt, ana, kök]}; diğer meshler şimşek malzemesi (aile)."""
    govdeler = govdeler or {}
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH':
            continue
        mat = _mat_govde("g_" + ob.name, govdeler[ob.name]) if ob.name in govdeler else _mat_simsek("s_" + ob.name, PAL[aile])
        ob.data.materials.clear(); ob.data.materials.append(mat)
    for ad, p in (yerlesim or {}).items():
        if ad in bpy.data.objects:
            bpy.data.objects[ad].location = p
    sc = bpy.context.scene
    if zemin:
        bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -0.01))
        pl = bpy.context.active_object
        pm = bpy.data.materials.new("zemin"); pm.use_nodes = True
        pm.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (0.16, 0.15, 0.13, 1)
        pl.data.materials.append(pm)
    sun = bpy.data.objects.new("gunes", bpy.data.lights.new("gunes", 'SUN'))
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(35))
    sc.collection.objects.link(sun)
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
    cikan = []
    for ad, loc, hedef, olcek in acilar:
        cam.location = loc
        d = (Vector(hedef) - Vector(loc)).normalized()
        up = Vector((0, 0, 1)) if abs(d.z) < 0.98 else Vector((0, 1, 0))
        z = -d; x = up.cross(z).normalized(); yv = z.cross(x)
        cam.matrix_world = Matrix((x, yv, z)).transposed().to_4x4()
        cam.location = loc
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc.render.filepath)
    print("ONIZLEME", cikan)
