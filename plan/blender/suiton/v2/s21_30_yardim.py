# Suiton v2 kart 021-030 yardımcıları (Suiton rehberi 2026-12-22). Yalnız şekil kurma araçları + su önizlemesi + iz dokusu;
# her tekniğin şekli kendi betiğinde kurulur (balık gövdesi bile her teknikte kendi ölçüsü / ağzı / yüzgeciyle).
# Eksen: Blender +Y = önü (Godot -Z), +Z = yukarı. Köşe rengi: R kökten uca esneme, G köpük (>=0.6 köpük), B faz, A çözülme (düşük önce gider).
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import *
import bpy, bmesh
from mathutils import Vector, Matrix, noise


class Y(Yap):
    """A (çözülme) kanallı Yap"""
    def __init__(s):
        super().__init__()
        s.A = []

    def nokta(s, p, r, g, b, uv, a=1.0):
        s.A.append(a)
        return super().nokta(p, r, g, b, uv)

    def ekle(s, o):
        A = list(getattr(o, "A", [])) or [1.0] * len(o.V)
        super().ekle(o)
        s.A += A

    def kur(s, ad, sert=False):
        ob = nesne(ad, s.V, s.F, s.R, s.G, s.B, s.UV, s.A)
        if sert:
            ob["sert"] = 1
        return ob

    def tasi(s, olc=(1, 1, 1), don=(0, 0, 0), kay=(0, 0, 0)):
        Rm = (Matrix.Rotation(math.radians(don[2]), 3, 'Z') @ Matrix.Rotation(math.radians(don[1]), 3, 'Y')
              @ Matrix.Rotation(math.radians(don[0]), 3, 'X'))
        for i, v in enumerate(s.V):
            s.V[i] = Rm @ Vector((v.x * olc[0], v.y * olc[1], v.z * olc[2])) + Vector(kay)
        if olc[0] * olc[1] * olc[2] < 0:
            s.F = [tuple(reversed(f)) for f in s.F]
        return s


def yuzey(fn, nu, nv, kutup=True, acik_v=False):
    """fn(u, v) -> (Vector, R, G, B, A). u ana eksen (kutup: u=0 ve 1 tek noktaya kapanır), v çevre [0,1). acik_v: şerit / perde."""
    y = Y()
    halka = []
    aralik = range(1, nu) if kutup else range(0, nu + 1)
    nvv = nv + 1 if acik_v else nv
    for i in aralik:
        u = i / nu
        hk = []
        for j in range(nvv):
            v = j / nv
            p, r, g, b, a = fn(u, v)
            hk.append(y.nokta(p, r, g, b, (u, v), a))
        halka.append(hk)
    for i in range(len(halka) - 1):
        for j in range(nv):
            j2 = j + 1 if acik_v else (j + 1) % nv
            y.F.append((halka[i][j], halka[i][j2], halka[i + 1][j2], halka[i + 1][j]))
    if kutup and not acik_v:
        p, r, g, b, a = fn(0.0, 0.0)
        k0 = y.nokta(p, r, g, b, (0.0, 0.5), a)
        p, r, g, b, a = fn(1.0, 0.0)
        k1 = y.nokta(p, r, g, b, (1.0, 0.5), a)
        for j in range(nv):
            y.F.append((halka[0][(j + 1) % nv], halka[0][j], k0))
            y.F.append((halka[-1][j], halka[-1][(j + 1) % nv], k1))
    return y


def kalin(fn, nu, nv, kal, acik_v=True):
    """İki yüzlü kalın yaprak: fn(u, v) -> (Vector, normal, R, G, B, A); üst yüz +normal*kal/2, alt yüz -; kenarlar dikilir."""
    y = Y()
    nvv = nv + 1 if acik_v else nv
    U, L = [], []
    for i in range(nu + 1):
        hu, hl = [], []
        for j in range(nvv):
            u, v = i / nu, j / nv
            p, n, r, g, b, a = fn(u, v)
            k = kal(u, v) * 0.5
            hu.append(y.nokta(p + n * k, r, g, b, (u, v), a))
            hl.append(y.nokta(p - n * k, r, g, b, (u, v), a))
        U.append(hu); L.append(hl)
    for i in range(nu):
        for j in range(nvv - (1 if acik_v else 0)):
            j2 = (j + 1) % nvv
            y.F.append((U[i][j], U[i][j2], U[i + 1][j2], U[i + 1][j]))
            y.F.append((L[i][j], L[i + 1][j], L[i + 1][j2], L[i][j2]))
    # kenar dikişi
    for i in range(nu):
        for j in ([0, nvv - 1] if acik_v else []):
            if j == 0:
                y.F.append((U[i][j], U[i + 1][j], L[i + 1][j], L[i][j]))
            else:
                y.F.append((U[i][j], L[i][j], L[i + 1][j], U[i + 1][j]))
    for j in range(nvv - (1 if acik_v else 0)):
        j2 = (j + 1) % nvv
        y.F.append((U[0][j2], U[0][j], L[0][j], L[0][j2]))
        y.F.append((U[nu][j], U[nu][j2], L[nu][j2], L[nu][j]))
    return y


def balik(boy, gen, yuk, ag=0.0, dis=True, yuzgec=1.0, kuyruk=1.0, m=14, n=26, tohum=0.0, a_fn=None):
    """Köpekbalığı gövdesi (kesintisiz omurga, Blender +Y = burun): elips kesitli loft + sırt / göğüs / kuyruk yüzgeçleri tek parça.
    ag: ağız yarığı derinliği (0 kapalı), boy/gen/yuk: m. R = burundan kuyruğa (0 burun), G köpük = yüzgeç ucu + ağız kenarı."""
    y = Y()
    halka = []
    for i in range(n + 1):
        u = i / n                     # 0 burun ... 1 kuyruk sapı
        yy = boy * (0.5 - u)
        # profil: sivri burun, göğüste kalın, kuyruğa incelir
        if u < 0.28:
            pr = math.sin(u / 0.28 * math.pi / 2) ** 0.75
        else:
            pr = 1.0 - 0.86 * ((u - 0.28) / 0.72) ** 1.35
        hk = []
        for j in range(m):
            a = j / m * math.tau
            ca, sa = math.cos(a), math.sin(a)
            rx = gen * 0.5 * pr
            rz = yuk * 0.5 * pr * (1.0 + 0.12 * sa)       # sırt biraz dolgun
            z = sa * rz - (0.1 * yuk * (1 - u) * (1 - u) if sa < 0 else 0.0)   # karın burna doğru düz
            # ağız yarığı: burunun altında yatay kesik (ön %18)
            if ag > 0 and u < 0.2 and -0.85 < sa < -0.05:
                z -= ag * yuk * (1.0 - u / 0.2) * max(0.0, 1 - abs(sa + 0.45) * 2.2) * 0.12
            p = Vector((ca * rx, yy, z + yuk * 0.05 * u))
            p += Vector((noise.noise(p * 3 + Vector((tohum, 0, 0))), 0, 0)) * 0.01 * boy
            g = 0.0
            if ag > 0 and u < 0.2 and -0.6 < sa < -0.1:
                g = 0.7
            a_ = a_fn(u) if a_fn else 1.0 - 0.5 * u
            hk.append(y.nokta(p, u, g, 0.3 + 0.2 * (sa > 0), (u, j / m), a_))
        halka.append(hk)
    for i in range(n):
        for j in range(m):
            y.F.append((halka[i][j], halka[i][(j + 1) % m], halka[i + 1][(j + 1) % m], halka[i + 1][j]))
    bp = y.nokta(Vector((0, boy * 0.5 + 0.02 * boy, -yuk * 0.02)), 0.0, 0.0, 0.3, (0, 0.5), 1.0)
    for j in range(m):
        y.F.append((halka[0][(j + 1) % m], halka[0][j], bp))
    # kuyruk sapını kapat
    kp = y.nokta(Vector((0, -boy * 0.5 - 0.01 * boy, yuk * 0.05)), 1.0, 0.0, 0.3, (1, 0.5), a_fn(1.0) if a_fn else 0.5)
    for j in range(m):
        y.F.append((halka[n][j], halka[n][(j + 1) % m], kp))

    def kanat(kok, uc1, uc2, kal, ad_g=0.75):
        """üçgen yüzgeç: kökten iki uca kavisli, kalınlıklı (kalin ile)"""
        def fn(u, v):
            # u: kökten uca, v: ön kenar (0) .. arka kenar (1)
            a = kok[0].lerp(kok[1], v)
            b = uc1.lerp(uc2, v)
            p = a.lerp(b, u)
            # arka kenar içe kıvrık
            p += (uc2 - uc1).normalized() * (-0.15 * math.sin(v * math.pi) * u) * (uc1 - kok[0]).length
            nrm = (kok[1] - kok[0]).cross(uc1 - kok[0]).normalized()
            g = ad_g if u > 0.72 else 0.0
            return p, nrm, u * 0.6 + 0.4, g, 0.6, 1.0 - 0.4 * u
        return kalin(fn, 4, 4, lambda u, v: kal * (1.0 - 0.8 * u))

    if yuzgec > 0:
        H = yuk * 0.5
        # sırt yüzgeci (yüksek, geriye yatık)
        sy = kanat((Vector((0, boy * 0.1, H * 0.55)), Vector((0, -boy * 0.12, H * 0.5))),
                   Vector((0, -boy * 0.06, H + yuk * 0.75 * yuzgec)), Vector((0, -boy * 0.13, H + yuk * 0.68 * yuzgec)), gen * 0.1)
        y.ekle(sy)
        # göğüs yüzgeçleri
        for s in (1, -1):
            gy = kanat((Vector((s * gen * 0.28, boy * 0.16, -H * 0.3)), Vector((s * gen * 0.26, -boy * 0.02, -H * 0.3))),
                       Vector((s * (gen * 0.5 + gen * 0.75 * yuzgec), -boy * 0.06, -H * 0.95)),
                       Vector((s * (gen * 0.5 + gen * 0.7 * yuzgec), -boy * 0.1, -H * 0.95)), gen * 0.06)
            y.ekle(gy)
    if kuyruk > 0:
        k0 = Vector((0, -boy * 0.47, yuk * 0.05))
        kk = (k0 + Vector((0, boy * 0.07, 0)), k0 + Vector((0, -boy * 0.04, 0)))
        uk = kanat(kk, k0 + Vector((0, -boy * 0.1, yuk * 0.95 * kuyruk)),
                   k0 + Vector((0, -boy * 0.26, yuk * 0.72 * kuyruk)), gen * 0.09)
        y.ekle(uk)
        ak = kanat(kk, k0 + Vector((0, -boy * 0.06, -yuk * 0.6 * kuyruk)),
                   k0 + Vector((0, -boy * 0.17, -yuk * 0.45 * kuyruk)), gen * 0.09)
        y.ekle(ak)
    return y


def iz_dokusu(S, tohum, renk=(0.10, 0.16, 0.20), uzun=1.0, lob=0.16, kenar_alfa=0.55):
    """Islak zemin izi (koyulaşmış toprak): düzensiz sınır, 2 keskin ton (koyu iç, daha açık kenar), kopuk kenar lekeleri.
    Dokuda alfa = koyulaşma miktarı (oyunda çarpımlı Decal)."""
    px = [0.0] * (S * S * 4)
    for yy_ in range(S):
        for xx in range(S):
            x = xx / S * 2 - 1
            z = (yy_ / S * 2 - 1) / uzun
            r = math.hypot(x, z)
            a = math.atan2(z, x)
            sinir = 0.74 + lob * noise.noise(Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, tohum))) + 0.05 * math.sin(a * 6 + tohum)
            n2 = noise.noise(Vector((x * 6, z * 6, 2.3 + tohum)))
            i = (yy_ * S + xx) * 4
            if r < sinir + 0.04 * n2:
                k = r / sinir
                al = 0.62 if k < 0.7 + 0.1 * n2 else kenar_alfa * 0.75
                px[i:i + 4] = [renk[0], renk[1], renk[2], al]
            elif r < sinir + 0.13 and n2 > 0.18:
                px[i:i + 4] = [renk[0], renk[1], renk[2], kenar_alfa * 0.5]
    return (S, px)


def dort(merkez, uzak, olcek):
    """on (-Y'den, önüne bakan), yan (+X), omuz (arkadan yukarıdan), ust"""
    m = Vector(merkez)
    return [("on", tuple(m + Vector((0, uzak, uzak * 0.25))), tuple(m), olcek),
            ("yan", tuple(m + Vector((uzak, 0, uzak * 0.2))), tuple(m), olcek),
            ("omuz", tuple(m + Vector((uzak * 0.35, -uzak * 0.9, uzak * 0.55))), tuple(m + Vector((0, uzak * 0.3, 0))), olcek * 1.15),
            ("ust", tuple(m + Vector((0, -0.01, uzak * 1.5))), tuple(m), olcek)]


def hx(h):
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


SU_PAL = {
    "W": ["124667", "289BBF", "C3F4FA"], "D": ["143C60", "258BAA", "ADF4EF"], "J": ["126484", "40C5DE", "E1FFFF"],
    "B": ["5BAECC", "B9F4FF", "F2C7E0"], "K": ["425F73", "8BAFBF", "D9ECEE"], "Y": ["24586A", "5CA69C", "DAF7DA"],
    "R": ["511F39", "953954", "D88C93"], "G": ["085F55", "27BC8A", "C6FFDB"], "A": ["5C6A2E", "A7B84F", "C5D77A"],
}


def onizle(id_, aile="W", acilar=None, renkler=None, yerlesim=None, kopuk_esik=0.6, zemin=True):
    """Oyundaki su gölgelendiricisinin kaba eşi: güneş → 3 keskin bant, G ≥ eşik → köpük. Dönmeyen kamera (ufuk düz)."""
    renkler = renkler or {}
    for ad, p in (yerlesim or {}).items():
        if ad in bpy.data.objects:
            bpy.data.objects[ad].location = p
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH' or "Col" not in ob.data.color_attributes:
            continue
        pal = SU_PAL[renkler.get(ob.name, aile)]
        mat = bpy.data.materials.new("m_" + ob.name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        L = nt.links.new
        df = nt.nodes.new("ShaderNodeBsdfDiffuse")
        s2r = nt.nodes.new("ShaderNodeShaderToRGB"); L(df.outputs[0], s2r.inputs[0])
        bw = nt.nodes.new("ShaderNodeRGBToBW"); L(s2r.outputs[0], bw.inputs[0])
        cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
        el = cr.color_ramp.elements
        el[0].position = 0.0; el[0].color = (*hx(pal[0]), 1)
        el[1].position = 0.12; el[1].color = (*hx(pal[1]), 1)
        e3 = el.new(0.55); e3.color = tuple(0.55 * a + 0.45 * b for a, b in zip(hx(pal[1]), hx(pal[2]))) + (1,)
        L(bw.outputs[0], cr.inputs[0])
        at = nt.nodes.new("ShaderNodeVertexColor"); at.layer_name = "Col"
        sp = nt.nodes.new("ShaderNodeSeparateColor"); L(at.outputs["Color"], sp.inputs[0])
        gt = nt.nodes.new("ShaderNodeMath"); gt.operation = 'GREATER_THAN'; L(sp.outputs[1], gt.inputs[0]); gt.inputs[1].default_value = kopuk_esik
        mx = nt.nodes.new("ShaderNodeMixRGB")
        L(gt.outputs[0], mx.inputs["Fac"]); L(cr.outputs[0], mx.inputs["Color1"]); mx.inputs["Color2"].default_value = (*hx(pal[2]), 1)
        em = nt.nodes.new("ShaderNodeEmission"); L(mx.outputs["Color"], em.inputs["Color"])
        out = nt.nodes.new("ShaderNodeOutputMaterial"); L(em.outputs[0], out.inputs[0])
        ob.data.materials.clear()
        ob.data.materials.append(mat)
    sc = bpy.context.scene
    if zemin:
        bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.01))
        zm = bpy.context.active_object
        zm.name = "_zemin"
        mz = bpy.data.materials.new("zemin")
        mz.use_nodes = True
        mz.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.25, 0.2, 0.14, 1)
        zm.data.materials.append(mz)
    gun = bpy.data.objects.new("gunes", bpy.data.lights.new("gunes", 'SUN'))
    gun.data.energy = 3.0
    gun.rotation_euler = (math.radians(40), math.radians(20), math.radians(30))
    sc.collection.objects.link(gun)
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 1400, 800
    sc.render.film_transparent = False
    sc.eevee.taa_render_samples = 12
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.16, 0.17, 0.2)
    sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'
    kl = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    cikan = []
    for ad, loc, hedef, olcek in acilar:
        d = (Vector(hedef) - Vector(loc)).normalized()
        yuk = Vector((0, 0, 1)) if abs(d.z) < 0.98 else Vector((0, 1, 0))
        x = d.cross(yuk).normalized()
        yv = x.cross(d).normalized()
        cam.matrix_world = Matrix(((x.x, yv.x, -d.x, loc[0]), (x.y, yv.y, -d.y, loc[1]), (x.z, yv.z, -d.z, loc[2]), (0, 0, 0, 1)))
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc.render.filepath)
    print("ONIZLEME", cikan)


def onizle_mi():
    return "--onizle" in sys.argv
