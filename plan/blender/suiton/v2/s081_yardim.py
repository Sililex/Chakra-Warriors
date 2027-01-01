# Suiton v2 kart 081-090 yardımcıları (yalnız şekil kurma / dönüştürme / doku / önizleme; şekiller her tekniğin kendi betiğinde).
# Köşe rengi: R = kökten uca esneme, G = köpük / zar çizgisi, B = faz, A = çözülme sırası (düşük A önce çözülür).
# Eksen: Blender +Y = ön (Godot -Z), +Z = yukarı. Ölçüler metre.
import sys, math, random, os
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import *
from v2_kit import Yap, nesne, tup, KOK
import bpy
from mathutils import Vector, Matrix, noise


def a_ver(y, fn):
    """A (çözülme sırası) kanalı: fn(köşe, r) -> 0..1"""
    y.A = [max(0.0, min(1.0, fn(y.V[i], y.R[i]))) for i in range(len(y.V))]
    return y


def g_ver(y, fn):
    y.G = [max(0.0, min(1.0, fn(y.V[i], y.R[i]))) for i in range(len(y.V))]
    return y


def r_ver(y, fn):
    y.R = [max(0.0, min(1.0, fn(y.V[i], y.R[i]))) for i in range(len(y.V))]
    return y


def kur(y, ad, sert=False):
    A = getattr(y, "A", None)
    if A is not None and len(A) != len(y.V):
        A = (A + [1.0] * len(y.V))[:len(y.V)]
    ob = nesne(ad, y.V, y.F, y.R, y.G, y.B, y.UV, A)
    if sert:
        ob["sert"] = 1
    return ob


def birlestir(*ys):
    z = Yap()
    A = []
    for y in ys:
        A += getattr(y, "A", [1.0] * len(y.V))
        z.ekle(y)
    z.A = A
    return z


def donustur(y, olc=(1, 1, 1), don=(0, 0, 0), kay=(0, 0, 0)):
    R = (Matrix.Rotation(math.radians(don[2]), 3, 'Z') @ Matrix.Rotation(math.radians(don[1]), 3, 'Y')
         @ Matrix.Rotation(math.radians(don[0]), 3, 'X'))
    for i, v in enumerate(y.V):
        y.V[i] = R @ Vector((v.x * olc[0], v.y * olc[1], v.z * olc[2])) + Vector(kay)
    if olc[0] * olc[1] * olc[2] < 0:
        y.F = [tuple(reversed(f)) for f in y.F]
    return y


def kure(rx, ry, rz, m=24, n=14, bozul=0.0, evre=None, ton=0.5, sekil=None):
    """Elipsoit zar (kutup noktalı). u = çevre, v = enlem (0 tepe, 1 dip). sekil(yön, z01) -> yarıçap çarpanı"""
    y = Yap()
    evre = random.random() if evre is None else evre
    hal = []
    top = y.nokta((0, 0, rz * (sekil(Vector((0, 0, 1)), 1.0) if sekil else 1.0)), 0.0, 0.0, ton, (0.5, 0.0))
    for i in range(1, n):
        th = i / n * math.pi
        hk = []
        for j in range(m):
            ph = j / m * math.tau
            d = Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
            k = 1.0 + bozul * noise.noise(d * 1.7 + Vector((evre * 9, 0, 0)))
            if sekil:
                k *= sekil(d, (d.z + 1) * 0.5)
            p = Vector((d.x * rx, d.y * ry, d.z * rz)) * k
            hk.append(y.nokta(p, i / n, 0.0, ton, (j / m, i / n)))
        hal.append(hk)
    bot = y.nokta((0, 0, -rz * (sekil(Vector((0, 0, -1)), 0.0) if sekil else 1.0)), 1.0, 0.0, ton, (0.5, 1.0))
    for j in range(m):
        y.F.append((top, hal[0][j], hal[0][(j + 1) % m]))
    for i in range(n - 2):
        for j in range(m):
            y.F.append((hal[i][j], hal[i + 1][j], hal[i + 1][(j + 1) % m], hal[i][(j + 1) % m]))
    for j in range(m):
        y.F.append((hal[-1][(j + 1) % m], hal[-1][j], bot))
    return y


def disk(R, halka=8, dilim=48, kenar=None, yuk=None, ton=0.5):
    """Yere serili düz disk (XY düzlemi, Z yukarı). kenar(açı) -> sınır çarpanı, yuk(x, y, rr) -> yükseklik. R kanalı = merkezden uzaklık"""
    y = Yap()
    c = y.nokta((0, 0, yuk(0, 0, 0) if yuk else 0), 0.0, 0.0, ton, (0.5, 0.5))
    hal = []
    for i in range(1, halka + 1):
        rr = i / halka
        hk = []
        for j in range(dilim):
            a = j / dilim * math.tau
            k = kenar(a) if kenar else 1.0
            x, yy = math.cos(a) * R * rr * k, math.sin(a) * R * rr * k
            hk.append(y.nokta((x, yy, yuk(x, yy, rr) if yuk else 0.0), rr, 0.0, ton, (0.5 + 0.5 * math.cos(a) * rr, 0.5 + 0.5 * math.sin(a) * rr)))
        hal.append(hk)
    for j in range(dilim):
        y.F.append((c, hal[0][j], hal[0][(j + 1) % dilim]))
    for i in range(halka - 1):
        for j in range(dilim):
            y.F.append((hal[i][j], hal[i + 1][j], hal[i + 1][(j + 1) % dilim], hal[i][(j + 1) % dilim]))
    return y


def halka(R, kalin, m=48, k=8, yassi=0.5, dalga=0.0, evre=0.0):
    """İnce düz halka (torus, XY düzlemi). kalin = kesit yarıçapı, yassi = dikey basıklık"""
    y = Yap()
    hal = []
    for i in range(m):
        a = i / m * math.tau
        rr = R * (1.0 + dalga * math.sin(a * 5 + evre * 7))
        c = Vector((math.cos(a) * rr, math.sin(a) * rr, 0))
        o = Vector((math.cos(a), math.sin(a), 0))
        hk = []
        for j in range(k):
            b = j / k * math.tau
            p = c + o * math.cos(b) * kalin + Vector((0, 0, 1)) * math.sin(b) * kalin * yassi
            hk.append(y.nokta(p, 0.5 + 0.5 * math.cos(b), 0.0, 0.5, (i / m, j / k)))
        hal.append(hk)
    for i in range(m):
        for j in range(k):
            y.F.append((hal[i][j], hal[(i + 1) % m][j], hal[(i + 1) % m][(j + 1) % k], hal[i][(j + 1) % k]))
    return y


def dil(kok, yon, boy, en, kalin=0.35, kivril=Vector((0, 0, 0)), n=9, m=8, evre=None, ton=0.5, uc=0.12):
    """Sıvı dili (taç / yelpaze kolu): kökten yöne uzanan, uca incelen yassı tüp; kivril = uca doğru ek eğrilik"""
    pts = []
    yon = Vector(yon).normalized()
    for i in range(n):
        u = i / (n - 1)
        pts.append(Vector(kok) + yon * boy * u + Vector(kivril) * u * u)
    return tup(pts, lambda u: (en * (1.0 - (1.0 - uc) * u ** 1.3) * (0.7 + 0.6 * math.sin(math.pi * min(1, u * 1.6 + 0.1))), en * kalin), m=m, bas=1.0, ton=ton, evre=evre)


def damla(r=0.06, boy=2.4, m=10, n=7):
    """Gözyaşı damlası (ucu +Z)"""
    def sek(d, z01):
        return 1.0 + (boy - 1.0) * max(0.0, d.z) ** 3
    y = kure(r, r, r, m=m, n=n, sekil=sek)
    return y


def yildiz(kol, uzun, en, kalin, sapma=0.25, evre=0.3):
    """Düz yıldız / sıçrama: merkezden kol sayısı kadar sivri dil (XY düzlemi), ortada dolgun gövde"""
    y = Yap()
    c = y.nokta((0, 0, kalin), 0.0, 0.0, 0.5, (0.5, 0.5))
    alt = y.nokta((0, 0, -kalin * 0.6), 0.0, 0.0, 0.5, (0.5, 0.5))
    nn = kol * 2
    ust, als = [], []
    for j in range(nn):
        a = j / nn * math.tau + evre
        if j % 2 == 0:
            L = uzun * (1.0 + sapma * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, evre * 9))) * 2)
            rr = 1.0
        else:
            L = en
            rr = 0.4
        p = Vector((math.cos(a) * L, math.sin(a) * L, 0))
        ust.append(y.nokta(p + Vector((0, 0, kalin * (1 - rr) * 0.5)), rr, 0.0, 0.5, (0.5 + 0.5 * math.cos(a), 0.5 + 0.5 * math.sin(a))))
    for j in range(nn):
        y.F.append((c, ust[j], ust[(j + 1) % nn]))
        y.F.append((alt, ust[(j + 1) % nn], ust[j]))
    return y


def leke_dokusu(S, tohum, tonlar, alfalar, uzun=1.0, kol=0, sicrama=True):
    """Yer lekesi dokusu (Decal): düzensiz sınır, 2-3 keskin ton, isteğe bağlı sivri kollar ve kopuk damlalar. tonlar: [(r,g,b)...] içten dışa"""
    px = [0.0] * (S * S * 4)
    rnd = random.Random(tohum)
    dam = [(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0.03, 0.08)) for _ in range(14)] if sicrama else []
    for yy_ in range(S):
        for xx in range(S):
            x = xx / S * 2 - 1
            z = (yy_ / S * 2 - 1) / uzun
            r = math.hypot(x, z)
            a = math.atan2(z, x)
            sinir = 0.62 + 0.12 * noise.noise(Vector((math.cos(a) * 1.6, math.sin(a) * 1.6, tohum))) + 0.05 * math.sin(a * 7 + tohum)
            if kol:
                sinir += 0.3 * max(0.0, math.cos(a * kol + tohum)) ** 6
            i = (yy_ * S + xx) * 4
            n2 = noise.noise(Vector((x * 5, z * 5, 1.7 + tohum)))
            if r < sinir + 0.04 * n2:
                k = r / sinir
                b = 0 if k < 0.5 + 0.12 * n2 else (1 if k < 0.85 or len(tonlar) < 3 else 2)
                b = min(b, len(tonlar) - 1)
                px[i:i + 4] = [*tonlar[b], alfalar[b]]
            else:
                for (dx, dz, dr) in dam:
                    if math.hypot(x - dx, z - dz) < dr and abs(dx) + abs(dz) > 0.75:
                        px[i:i + 4] = [*tonlar[-1], alfalar[-1]]
                        break
    return (S, px)


# ------------------------------------------------------------------ önizleme (oyundaki malzemelerin kaba eşi)
def _hx(h):
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


def _mat_su(ad, pal):
    mat = bpy.data.materials.new(ad)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    L = nt.links.new
    df = nt.nodes.new("ShaderNodeBsdfDiffuse")
    df.inputs["Color"].default_value = (1, 1, 1, 1)
    s2 = nt.nodes.new("ShaderNodeShaderToRGB"); L(df.outputs[0], s2.inputs[0])
    bw = nt.nodes.new("ShaderNodeRGBToBW"); L(s2.outputs[0], bw.inputs[0])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
    el = cr.color_ramp.elements
    el[0].position = 0.0; el[0].color = (*_hx(pal[0]), 1)
    el[1].position = 0.25; el[1].color = (*_hx(pal[1]), 1)
    e3 = el.new(0.75); e3.color = (*_hx(pal[2]), 1)
    L(bw.outputs[0], cr.inputs[0])
    at = nt.nodes.new("ShaderNodeVertexColor"); at.layer_name = "Col"
    sp = nt.nodes.new("ShaderNodeSeparateColor"); L(at.outputs["Color"], sp.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = 'GREATER_THAN'; L(sp.outputs[1], gt.inputs[0]); gt.inputs[1].default_value = 0.6
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'
    L(gt.outputs[0], mx.inputs[0]); L(cr.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*_hx(pal[2]), 1)
    em = nt.nodes.new("ShaderNodeEmission"); L(mx.outputs[2], em.inputs["Color"])
    out = nt.nodes.new("ShaderNodeOutputMaterial"); L(em.outputs[0], out.inputs[0])
    return mat


def _mat_zar(ad, pal):
    mat = bpy.data.materials.new(ad)
    mat.use_nodes = True
    mat.surface_render_method = 'DITHERED'
    nt = mat.node_tree
    nt.nodes.clear()
    L = nt.links.new
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = 0.5
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
    el = cr.color_ramp.elements
    el[0].position = 0.0; el[0].color = (0, 0, 0, 0)
    el[1].position = 0.55; el[1].color = (*_hx(pal[1]), 1)
    e3 = el.new(0.8); e3.color = (*_hx(pal[0]), 1)
    L(lw.outputs["Facing"], cr.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission"); L(cr.outputs[0], em.inputs["Color"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader"); L(cr.outputs["Alpha"], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2])
    out = nt.nodes.new("ShaderNodeOutputMaterial"); L(mx.outputs[0], out.inputs[0])
    return mat


def _mat_oz(ad, renk):
    mat = bpy.data.materials.new(ad)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*_hx(renk), 1); em.inputs["Strength"].default_value = 1.5
    out = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], out.inputs[0])
    return mat


PAL = {"W": ["124667", "289BBF", "C3F4FA"], "J": ["126484", "40C5DE", "E1FFFF"], "B": ["5BAECC", "B9F4FF", "F2C7E0"],
       "K": ["425F73", "8BAFBF", "D9ECEE"], "Y": ["24586A", "5CA69C", "DAF7DA"], "INK": ["0C0B12", "24202E", "5A5470"],
       "SAB": ["7FB9CC", "D8F4FA", "F7FDFF"], "GRI": ["3A3E44", "7D838C", "B8BEC6"]}


def onizle(id_, turler, acilar, yerlesim=None, cozunurluk=(1400, 800)):
    """turler: {nesne_adı: ("su", palet) | ("zar", palet) | ("oz", hex)}; acilar: [(ad, kamera, hedef, odak_mm)] (perspektif, yukarı = Z)"""
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH':
            continue
        t = turler.get(ob.name, ("su", "W"))
        if t[0] == "su":
            m = _mat_su("m_" + ob.name, PAL[t[1]])
        elif t[0] == "zar":
            m = _mat_zar("m_" + ob.name, PAL[t[1]])
        else:
            m = _mat_oz("m_" + ob.name, t[1])
        ob.data.materials.clear()
        ob.data.materials.append(m)
    for ad, p in (yerlesim or {}).items():
        if ad in bpy.data.objects:
            bpy.data.objects[ad].location = p
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = cozunurluk
    sc.eevee.taa_render_samples = 16
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.16, 0.17, 0.2, 1)
    sc.view_settings.view_transform = 'Standard'
    gun = bpy.data.objects.new("gunes", bpy.data.lights.new("gunes", 'SUN'))
    gun.data.energy = 3.0
    gun.rotation_euler = (math.radians(40), math.radians(20), math.radians(30))
    sc.collection.objects.link(gun)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    kl = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    cikan = []
    for ad, loc, hedef, odak in acilar:
        loc, hedef = Vector(loc), Vector(hedef)
        f = (hedef - loc).normalized()
        up = Vector((0, 0, 1))
        if abs(f.dot(up)) > 0.99:
            up = Vector((0, 1, 0))
        r = f.cross(up).normalized()
        u = r.cross(f)
        cam.matrix_world = Matrix((
            (r.x, u.x, -f.x, loc.x),
            (r.y, u.y, -f.y, loc.y),
            (r.z, u.z, -f.z, loc.z),
            (0, 0, 0, 1)))
        cam.data.lens = odak
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc.render.filepath)
    print("ONIZLEME", cikan)


def manken(ad="manken", boy=1.8, kay=(0, 0, 0)):
    """ölçek için gri insan kabuğu (yalnız önizleme; dışa aktarmadan ÖNCE silinmeli ya da sonra eklenmeli)"""
    y = Yap()
    parca = [((0, 0, boy * 0.93), 0.11, 0.13), ((0, 0, boy * 0.66), 0.2, 0.26), ((0, 0, boy * 0.42), 0.17, 0.15),
             ((0.1, 0, boy * 0.22), 0.08, 0.22), ((-0.1, 0, boy * 0.22), 0.08, 0.22)]
    for (p, r, h) in parca:
        k = kure(r, r * 0.8, h, m=12, n=8, evre=0.1)
        donustur(k, kay=(p[0] + kay[0], p[1] + kay[1], p[2] + kay[2]))
        y.ekle(k)
    return kur(y, ad)
