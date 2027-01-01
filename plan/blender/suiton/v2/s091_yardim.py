# Suiton v2 kart 091-100 yardımcıları: yalnız şekil kurma (yüzey ızgarası), köşe kanalları (R esneme, G köpük, B faz, A çözülme),
# ıslak iz dokusu ve önizleme (oyundaki 3 bantlı su gölgelendiricisinin kaba eşi + düzgün kamera). Şekiller her tekniğin kendi betiğinde.
# Eksen: Blender +Y = ileri (Godot -Z), +Z = yukarı. Çıkış v2_kit.disa_aktar ile (tas*/kaya*/sert* dışındakiler bir kez yumuşatılır).
import sys, math, random, os
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import *          # basla, nesne, disa_aktar, PALET, KOK
import bpy
from mathutils import Vector, Matrix, noise


class Su:
    """Köşe + A kanallı yapıcı"""
    def __init__(s):
        s.V, s.F, s.R, s.G, s.B, s.A, s.UV = [], [], [], [], [], [], []

    def nokta(s, p, r, g, b, a, uv):
        s.V.append(Vector(p)); s.R.append(r); s.G.append(g); s.B.append(b); s.A.append(a); s.UV.append(uv)
        return len(s.V) - 1

    def ekle(s, o):
        n = len(s.V)
        s.V += [Vector(v) for v in o.V]; s.R += o.R; s.G += o.G; s.B += o.B; s.A += o.A; s.UV += o.UV
        s.F += [tuple(i + n for i in f) for f in o.F]
        return s

    def donustur(s, olc=(1, 1, 1), don=(0, 0, 0), kay=(0, 0, 0)):
        M = (Matrix.Rotation(math.radians(don[2]), 3, 'Z') @ Matrix.Rotation(math.radians(don[1]), 3, 'Y')
             @ Matrix.Rotation(math.radians(don[0]), 3, 'X'))
        s.V = [M @ Vector((v.x * olc[0], v.y * olc[1], v.z * olc[2])) + Vector(kay) for v in s.V]
        if olc[0] * olc[1] * olc[2] < 0:
            s.F = [tuple(reversed(f)) for f in s.F]
        return s

    def kur(s, ad, sert=False):
        ob = nesne(ad, s.V, s.F, s.R, s.G, s.B, s.UV, A=s.A)
        if sert:
            ob["sert"] = 1
        return ob


def yuzey(fn, nu, nv, kapali=True, kutup=True, ters=False):
    """fn(u, v) -> (p, r, g, b, a). u 0..1 boy, v 0..1 çevre. kutup: u=0 / u=1 tek noktada kapanır (kütle), değilse açık tüp / levha.
    kapali: v sarar (tüp / kütle); False: açık levha (cull_disabled malzeme iki yandan görünür)."""
    y = Su()
    satir = []
    i0, i1 = (1, nu - 1) if kutup else (0, nu)
    mv = nv if kapali else nv + 1
    for i in range(i0, i1 + 1):
        u = i / nu
        hk = []
        for j in range(mv):
            v = j / nv
            p, r, g, b, a = fn(u, v)
            hk.append(y.nokta(p, r, g, b, a, (u, v)))
        satir.append(hk)
    for a_ in range(len(satir) - 1):
        for j in range(nv):
            j2 = (j + 1) % mv if kapali else j + 1
            q = (satir[a_][j], satir[a_][j2], satir[a_ + 1][j2], satir[a_ + 1][j])
            y.F.append(tuple(reversed(q)) if ters else q)
    if kutup:
        p, r, g, b, a = fn(0.0, 0.0)
        k0 = y.nokta(p, r, g, b, a, (0.0, 0.5))
        p, r, g, b, a = fn(1.0, 0.0)
        k1 = y.nokta(p, r, g, b, a, (1.0, 0.5))
        for j in range(nv):
            j2 = (j + 1) % mv if kapali else j + 1
            f0 = (satir[0][j2], satir[0][j], k0)
            f1 = (satir[-1][j], satir[-1][j2], k1)
            y.F.append(tuple(reversed(f0)) if ters else f0)
            y.F.append(tuple(reversed(f1)) if ters else f1)
    return y


def n3(x, y, z):
    return noise.noise(Vector((x, y, z)))


def egri_nokta(pts, u):
    """Catmull-Rom eğri üstünde nokta (pts: Vector listesi, u 0..1)"""
    P = [Vector(p) for p in pts]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    seg = len(P) - 3
    x = min(max(u, 0.0), 1.0) * seg
    k = min(int(x), seg - 1)
    t = x - k
    p0, p1, p2, p3 = P[k], P[k + 1], P[k + 2], P[k + 3]
    return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)


def boru(pts, yaricap, nu=16, nv=10, foam=lambda u, v: 0.0, alfa=lambda u, v: 1.0, faz=0.3, uc=True, bas=1.0):
    """Eğri boyunca kalınlığı değişen boru / dil (kökten uca). yaricap(u) -> m; bas: kesit yassılığı. R = u (kökten uca)."""
    def fn(u, v):
        c = egri_nokta(pts, u)
        t = (egri_nokta(pts, min(1, u + 0.01)) - egri_nokta(pts, max(0, u - 0.01)))
        t = t.normalized() if t.length > 1e-6 else Vector((0, 1, 0))
        ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
        nn = (ref - t * ref.dot(t)).normalized()
        bn = t.cross(nn)
        a = v * math.tau
        rr = yaricap(u)
        p = c + (nn * math.cos(a) * bas + bn * math.sin(a)) * rr
        return p, u, foam(u, v), faz, alfa(u, v)
    return yuzey(fn, nu, nv, True, uc)


def islak_doku(S, tohum, uzun=1.0, kol=0, golcuk=True):
    """Islak zemin izi (Decal): koyulaşmış toprak, 3 keskin ton, kesik kenar; kol > 0: ışınsal akıntı dilleri; golcuk: içte açık yansıyan lekeler"""
    px = [0.0] * (S * S * 4)
    for yy in range(S):
        for xx in range(S):
            x = xx / S * 2 - 1; z = (yy / S * 2 - 1) / uzun
            r = math.hypot(x, z)
            a = math.atan2(z, x)
            sinir = 0.62 + 0.14 * n3(math.cos(a) * 1.7, math.sin(a) * 1.7, tohum) + 0.05 * math.sin(a * 6 + tohum)
            if kol:
                sinir += 0.3 * max(0.0, math.cos(a * kol + tohum * 3)) ** 6
            n2 = n3(x * 6, z * 6, 2.3 + tohum)
            i = (yy * S + xx) * 4
            if r < sinir + 0.04 * n2:
                k = r / sinir
                if golcuk and k < 0.7 and n3(x * 3.2, z * 3.2, 5.1 + tohum) > 0.22:
                    px[i:i + 4] = [0.16, 0.32, 0.40, 0.8]           # ince su gölcüğü (gök yansıması, koyu camgöbeği)
                elif k > 0.86:
                    px[i:i + 4] = [0.05, 0.065, 0.07, 0.62]          # ıslak kıyı: en koyu
                else:
                    px[i:i + 4] = [0.08, 0.10, 0.11, 0.5]            # koyulaşmış toprak
            elif r < sinir + 0.1 and n2 > 0.15:
                px[i:i + 4] = [0.07, 0.085, 0.09, 0.4]               # kopuk damla lekeleri
    return (S, px)


# ---------------------------------------------------------------- önizleme: su gölgelendiricisinin kaba eşi (3 bant ışık + G köpük), kamera dik
def onizle_su(id_, aile="sW", yerlesim=None, acilar=None, renkler=None, isik=(0.35, -0.45, 0.82)):
    def hx(h):
        return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))
    L = Vector(isik).normalized()
    renkler = renkler or {}
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH' or "Col" not in ob.data.color_attributes:
            continue
        me = ob.data
        pal = PALET[renkler.get(ob.name, aile)]
        me.color_attributes.new("Pal", 'FLOAT_COLOR', 'POINT')
        src = me.color_attributes["Col"].data
        dst = me.color_attributes["Pal"].data
        for i, vx in enumerate(me.vertices):
            r, g, b, a = src[i].color
            nl = vx.normal.dot(L)
            col = hx(pal[2]) if nl < -0.1 else (hx(pal[1]) if nl < 0.62 else tuple((x + y) * 0.5 for x, y in zip(hx(pal[1]), hx(pal[0]))))
            lek = n3(vx.co.x * 3, vx.co.y * 3, vx.co.z * 3) * 0.35
            if g + lek > 0.6:
                col = hx(pal[0])
            dst[i].color = (*col, 1.0)
        mat = bpy.data.materials.new("m_" + ob.name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "Pal"
        em = nt.nodes.new("ShaderNodeEmission")
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(at.outputs["Color"], em.inputs["Color"])
        nt.links.new(em.outputs[0], out.inputs[0])
        me.materials.clear()
        me.materials.append(mat)
    for ad, p in (yerlesim or {}).items():
        if ad in bpy.data.objects:
            bpy.data.objects[ad].location = p
    sc = bpy.context.scene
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
        cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler() if abs(d.z) < 0.98 else (0.0, 0.0, 0.0)
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc.render.filepath)
    print("ONIZLEME", cikan)
