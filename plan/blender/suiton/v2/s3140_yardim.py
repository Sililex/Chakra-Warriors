# Suiton v2 kart 031-040 yardımcıları: yalnız ızgara / gövde kurma, köşe kanalları ve önizleme. Şekiller her tekniğin kendi betiğinde.
# Köşe rengi (Suiton rehberi): R = kökten uca esneme, G = köpük (≥0.6 köpük: yalnız kırılan kenar), B = faz, A = çözülme sırası (düşük önce gider).
# Eksen: Blender +Y = tekniğin önü (Godot -Z), +Z yukarı. UV u = akış yönü.
import sys, math, random, os
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import *          # basla, nesne, disa_aktar, KOK ...
import bpy
from mathutils import Vector, Matrix, noise


def sm(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


class Y2:
    """Yap + A kanalı"""
    def __init__(s):
        s.V, s.F, s.R, s.G, s.B, s.A, s.UV = [], [], [], [], [], [], []

    def nokta(s, p, r, g, b, a, uv):
        s.V.append(Vector(p)); s.R.append(r); s.G.append(g); s.B.append(b); s.A.append(a); s.UV.append(tuple(uv))
        return len(s.V) - 1

    def ekle(s, o):
        n = len(s.V)
        s.V += [Vector(v) for v in o.V]; s.R += o.R; s.G += o.G; s.B += o.B; s.A += o.A; s.UV += o.UV
        s.F += [tuple(i + n for i in f) for f in o.F]
        return s

    def don(s, olc=(1, 1, 1), don=(0, 0, 0), kay=(0, 0, 0)):
        R = (Matrix.Rotation(math.radians(don[2]), 3, 'Z') @ Matrix.Rotation(math.radians(don[1]), 3, 'Y')
             @ Matrix.Rotation(math.radians(don[0]), 3, 'X'))
        for i, v in enumerate(s.V):
            s.V[i] = R @ Vector((v.x * olc[0], v.y * olc[1], v.z * olc[2])) + Vector(kay)
        if olc[0] * olc[1] * olc[2] < 0:
            s.F = [tuple(reversed(f)) for f in s.F]
        return s

    def kopya(s):
        z = Y2()
        return z.ekle(s)

    def kur(s, ad, sert=False):
        ob = nesne(ad, s.V, s.F, s.R, s.G, s.B, s.UV, A=s.A)
        if sert:
            ob["sert"] = 1
        return ob


def izgara(fn, nu, nv, kapali_v=False, b=0.5, ters=False):
    """Parametrik yüzey: fn(u, v) -> (p, r, g, a). u akış (0..1), v çevre / en (0..1). kapali_v: v ekseninde dolanır."""
    y = Y2()
    mv = nv if kapali_v else nv + 1
    idx = []
    for i in range(nu + 1):
        u = i / nu
        row = []
        for j in range(mv):
            v = j / nv
            p, r, g, a = fn(u, v)
            row.append(y.nokta(p, r, g, b, a, (u, v)))
        idx.append(row)
    for i in range(nu):
        for j in range(nv):
            j2 = (j + 1) % mv if kapali_v else j + 1
            q = (idx[i][j], idx[i + 1][j], idx[i + 1][j2], idx[i][j2])
            y.F.append(tuple(reversed(q)) if ters else q)
    return y


def cerceve(yol):
    """paralel taşıma çerçeveleri: [(t, yan, ust)]"""
    out = []
    t0 = (yol[1] - yol[0]).normalized()
    ref = Vector((0, 0, 1)) if abs(t0.z) < 0.9 else Vector((1, 0, 0))
    ust = (ref - t0 * ref.dot(t0)).normalized()
    n = len(yol)
    for i in range(n):
        t = (yol[min(i + 1, n - 1)] - yol[max(i - 1, 0)]).normalized()
        ust = (ust - t * ust.dot(t)).normalized()
        yan = t.cross(ust).normalized()
        out.append((t, yan, ust))
    return out


def govde(yol, kesit, m=16, b=0.5, uc_bas=True, uc_son=True, gfn=None, afn=None, rfn=None):
    """Omurga boyunca kapalı gövde (balık / diken / akıntı). kesit(u, a) -> (x yan, z üst) yerel kesit; a 0..2pi (0 = yan, pi/2 = üst).
    gfn(u, a) köpük, afn(u) çözülme sırası, rfn(u) esneme. Uçlar tek noktada kapanır (yumuşak burun / kuyruk)."""
    y = Y2()
    fr = cerceve(yol)
    n = len(yol)
    hal = []
    for i in range(n):
        u = i / (n - 1)
        t, yan, ust = fr[i]
        hk = []
        for j in range(m):
            a = j / m * math.tau
            x, z = kesit(u, a)
            p = yol[i] + yan * x + ust * z
            hk.append(y.nokta(p, rfn(u) if rfn else u, gfn(u, a) if gfn else 0.0, b, afn(u) if afn else 1.0 - 0.5 * u, (u, j / m)))
        hal.append(hk)
    for i in range(n - 1):
        for j in range(m):
            y.F.append((hal[i][j], hal[i][(j + 1) % m], hal[i + 1][(j + 1) % m], hal[i + 1][j]))
    if uc_bas:
        p = yol[0] - fr[0][0] * 0.02
        k = y.nokta(p, rfn(0) if rfn else 0.0, gfn(0, 0) if gfn else 0.0, b, afn(0) if afn else 1.0, (0, 0.5))
        for j in range(m):
            y.F.append((hal[0][(j + 1) % m], hal[0][j], k))
    if uc_son:
        p = yol[-1] + fr[-1][0] * 0.02
        k = y.nokta(p, rfn(1) if rfn else 1.0, gfn(1, 0) if gfn else 0.0, b, afn(1) if afn else 0.5, (1, 0.5))
        for j in range(m):
            y.F.append((hal[-1][j], hal[-1][(j + 1) % m], k))
    return y


def bicak(kok0, kok1, uc, kalin, n=7, m=8, gfn=None, r0=0.5, kivir=Vector((0, 0, 0))):
    """Yüzgeç: kökte kok0→kok1 kirişi, uca doğru daralır; kapalı ince kanat kesiti. kivir: uçta yana bükülme."""
    y = Y2()
    hal = []
    for i in range(n + 1):
        u = i / n
        a0 = kok0.lerp(uc, u ** 0.9)
        a1 = kok1.lerp(uc, u ** 0.7)
        orta = (a0 + a1) * 0.5 + kivir * u * u
        yari = (a1 - a0) * 0.5
        ek = (a1 - a0).normalized() if (a1 - a0).length > 1e-4 else Vector((0, 1, 0))
        nrm = ek.cross(Vector((0, 0, 1))).normalized() if abs(ek.z) < 0.9 else Vector((1, 0, 0))
        hk = []
        for j in range(m):
            a = j / m * math.tau
            # kanat kesiti: ön kenar kalın, arka kenar ince
            th = kalin * (1 - u) * (0.55 + 0.45 * math.cos(a)) * math.sin(a)
            p = orta + yari * math.cos(a) + nrm * th
            g = gfn(u, a) if gfn else (0.75 if math.cos(a) < -0.75 and u > 0.25 else 0.0)
            hk.append(y.nokta(p, r0 + (1 - r0) * u, g, 0.5, 1.0 - 0.6 * u, (u, j / m)))
        hal.append(hk)
    for i in range(n):
        for j in range(m):
            y.F.append((hal[i][j], hal[i][(j + 1) % m], hal[i + 1][(j + 1) % m], hal[i + 1][j]))
    tip = y.nokta(uc + kivir + (uc - (kok0 + kok1) * 0.5).normalized() * 0.03, 1.0, 0.7, 0.5, 0.4, (1, 0.5))
    for j in range(m):
        y.F.append((hal[n][j], hal[n][(j + 1) % m], tip))
    kb = y.nokta((kok0 + kok1) * 0.5, r0, 0.0, 0.5, 1.0, (0, 0.5))
    for j in range(m):
        y.F.append((hal[0][(j + 1) % m], hal[0][j], kb))
    return y


def kat(y, kalin=0.06):
    """Açık yüzeye kalınlık: normale göre arka yüz + kenar şeridi (kağıt gibi ince levha görünmesin)."""
    me = bpy.data.meshes.new("_t")
    me.from_pydata([tuple(v) for v in y.V], [], y.F)
    me.update()
    N = [Vector(v.normal) for v in me.vertices]
    bpy.data.meshes.remove(me)
    n = len(y.V)
    z = Y2()
    z.ekle(y)
    for i in range(n):
        z.nokta(y.V[i] - N[i] * kalin, y.R[i], y.G[i] * 0.5, y.B[i], y.A[i], y.UV[i])
    for f in y.F:
        z.F.append(tuple(reversed([i + n for i in f])))
    # sınır kenarları
    say = {}
    for f in y.F:
        for k in range(len(f)):
            e = (f[k], f[(k + 1) % len(f)])
            say[e] = say.get(e, 0) + 1
    for (a, b_), c in say.items():
        if (b_, a) not in say:
            z.F.append((b_, a, a + n, b_ + n))
    return z


def islak_doku(S, tohum, uzun=1.0, koyu=(0.10, 0.13, 0.15), alfa=(0.62, 0.48), damar=0.0):
    """Islak leke: düzensiz kesik sınır, iki ton (koyu orta, daha açık kenar), kenarda kopuk damlalar. uzun > 1: Y'de uzar.
    damar > 0: akış yönünde (Y) uzanan ince koyu çizgiler (sel yatağı)."""
    px = [0.0] * (S * S * 4)
    for yy in range(S):
        for xx in range(S):
            x = xx / S * 2 - 1; z = (yy / S * 2 - 1) / uzun
            r = math.hypot(x, z)
            a = math.atan2(z, x)
            sinir = 0.74 + 0.14 * noise.noise(Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, tohum))) + 0.06 * math.sin(a * 6 + tohum)
            n2 = noise.noise(Vector((x * 6, z * 6, 2.3 + tohum)))
            i = (yy * S + xx) * 4
            if r < sinir + 0.04 * n2:
                k = r / sinir
                ic = k < 0.62 + 0.18 * n2
                ton = 0.75 if ic else 1.0
                al = alfa[0] if ic else alfa[1]
                if damar > 0 and abs(math.sin(x * 23 + noise.noise(Vector((x * 2, z * 3, tohum))) * 4)) < damar * 0.25:
                    ton *= 0.7; al = min(0.8, al + 0.12)
                px[i:i + 4] = [koyu[0] * ton, koyu[1] * ton, koyu[2] * ton, al]
            elif r < sinir + 0.13 and n2 > 0.18:
                px[i:i + 4] = [koyu[0], koyu[1], koyu[2], alfa[1] * 0.85]
    return (S, px)


PAL = {
    "W": ["124667", "289BBF", "C3F4FA"], "D": ["143C60", "258BAA", "ADF4EF"], "J": ["126484", "40C5DE", "E1FFFF"],
    "B": ["5BAECC", "B9F4FF", "F2C7E0"], "K": ["425F73", "8BAFBF", "D9ECEE"], "Y": ["24586A", "5CA69C", "DAF7DA"],
    "R": ["511F39", "953954", "D88C93"], "G": ["085F55", "27BC8A", "C6FFDB"], "TAS": ["3A3530", "6E655A", "A39886"],
    "BEYAZ": ["B8C4CC", "EEF3F5", "FFFFFF"],
}


def onizle_su(id_, aile="W", yerlesim=None, acilar=None, renkler=None, isik=(0.6, -0.5, 0.8)):
    """Oyundaki su gölgelendiricisinin kaba eşi: güneş ışığına göre 3 keskin bant + G köpüğü (≥0.6 açık renk).
    acilar: [(ad, kamera, hedef, ortho_olcek)] → Ekran görüntüleri/2026-12-22/BLENDER_<id>_<ad>.png"""
    def hx(h):
        return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4)) + (1.0,)
    renkler = renkler or {}
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH' or "Col" not in ob.data.color_attributes:
            continue
        pal = PAL[renkler.get(ob.name, aile)]
        mat = bpy.data.materials.new("m_" + ob.name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        L = nt.links.new
        df = nt.nodes.new("ShaderNodeBsdfDiffuse")
        s2 = nt.nodes.new("ShaderNodeShaderToRGB"); L(df.outputs[0], s2.inputs[0])
        cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
        el = cr.color_ramp.elements
        el[0].position = 0.0; el[0].color = hx(pal[0])
        el[1].position = 0.12; el[1].color = hx(pal[1])
        e3 = el.new(0.55); e3.color = tuple(a * 0.55 + b * 0.45 for a, b in zip(hx(pal[1]), hx(pal[2])))
        L(s2.outputs[0], cr.inputs[0])
        at = nt.nodes.new("ShaderNodeVertexColor"); at.layer_name = "Col"
        sp = nt.nodes.new("ShaderNodeSeparateColor"); L(at.outputs["Color"], sp.inputs[0])
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 4.0
        ad = nt.nodes.new("ShaderNodeMath"); ad.operation = 'MULTIPLY_ADD'; L(nz.outputs["Fac"], ad.inputs[0]); ad.inputs[1].default_value = 0.35; ad.inputs[2].default_value = -0.175
        a2 = nt.nodes.new("ShaderNodeMath"); a2.operation = 'ADD'; L(sp.outputs[1], a2.inputs[0]); L(ad.outputs[0], a2.inputs[1])
        gt = nt.nodes.new("ShaderNodeMath"); gt.operation = 'GREATER_THAN'; L(a2.outputs[0], gt.inputs[0]); gt.inputs[1].default_value = 0.6
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'
        L(gt.outputs[0], mx.inputs[0]); L(cr.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = hx(pal[2])
        em = nt.nodes.new("ShaderNodeEmission"); L(mx.outputs[2], em.inputs["Color"])
        out = nt.nodes.new("ShaderNodeOutputMaterial"); L(em.outputs[0], out.inputs[0])
        ob.data.materials.clear()
        ob.data.materials.append(mat)
    for ad_, p in (yerlesim or {}).items():
        if ad_ in bpy.data.objects:
            bpy.data.objects[ad_].location = p
    sc = bpy.context.scene
    sun = bpy.data.objects.new("gunes", bpy.data.lights.new("gunes", 'SUN'))
    sc.collection.objects.link(sun)
    sun.data.energy = 3.0
    sun.rotation_euler = (-Vector(isik)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 1600, 800
    sc.eevee.taa_render_samples = 16
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.16, 0.17, 0.15)
    sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'
    kl = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    cikan = []
    for ad_, loc, hedef, olcek in acilar:
        cam.location = loc
        d = Vector(hedef) - Vector(loc)
        cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad_))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc.render.filepath)
    print("ONIZLEME", cikan)
