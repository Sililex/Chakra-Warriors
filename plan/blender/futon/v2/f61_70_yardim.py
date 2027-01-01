# Fūton v2 kart 061-070 yardımcıları: yalnız şekil kurma araçları (şerit, halka yolu, sarmal yolu) ve önizleme.
# Her tekniğin şekli kendi betiğinde (plan/blender/futon/v2/<id>.py) kurulur; burada hazır şekil yok.
# Eksen: Blender +Y = tekniğin önü (Godot -Z), +Z yukarı (Godot +Y).
# Köşe rengi (futon_v2/ortak.gd akim gölgelendiricisi): R = kökten uca (0..1), G = kenar parlaklığı, B = faz, A = çözülme.
# UV: x = şerit boyunca (uzunluk / uvx metre), y = kesit 0..1 (ortası 0.5).
import sys, math, random, os
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
import bpy
from v2_kit import Yap, nesne, KOK
from mathutils import Vector, Matrix, noise


def V(x, y, z):
    return Vector((x, y, z))


def _cerceve(yol, yukari=None):
    """Her nokta için (teğet, yan, normal). yukari verilirse yan = teğet x yukari (yataya yakın şerit), yoksa paralel taşıma."""
    n = len(yol)
    out = []
    t0 = (yol[1] - yol[0]).normalized()
    ref = V(0, 0, 1) if abs(t0.z) < 0.9 else V(1, 0, 0)
    nr = (ref - t0 * ref.dot(t0)).normalized()
    for i in range(n):
        t = (yol[min(i + 1, n - 1)] - yol[max(i - 1, 0)]).normalized()
        if yukari is not None:
            up = yukari(i / (n - 1)) if callable(yukari) else Vector(yukari)
            yan = t.cross(up)
            if yan.length < 1e-4:
                yan = t.cross(V(1, 0, 0))
            yan.normalize()
            nr2 = yan.cross(t).normalized()
            out.append((t, yan, nr2))
        else:
            nr = (nr - t * nr.dot(t)).normalized()
            out.append((t, t.cross(nr).normalized(), nr))
    return out


def serit(yol, gen, yukari=None, kama=0.22, G=0.8, B=0.0, uvx=2.0, A=None, R=None, burgu=0.0):
    """Yol boyunca ince kama kesitli şerit (3 köşe: sol, kabarık orta, sağ). gen(u) = tam genişlik (m).
    G: sabit ya da fn(u); A: fn(u) (çözülme sırası), R: fn(u) (varsayılan u); burgu: kesitin boyunca dönmesi (radyan)."""
    y = Yap()
    fr = _cerceve(yol, yukari)
    n = len(yol)
    L = 0.0
    sira = []
    aa = []
    for i in range(n):
        if i:
            L += (yol[i] - yol[i - 1]).length
        u = i / (n - 1)
        t, yan, nr = fr[i]
        if burgu:
            q = Matrix.Rotation(burgu * u, 3, t)
            yan = q @ yan; nr = q @ nr
        w = gen(u) * 0.5
        g = G(u) if callable(G) else G
        r = R(u) if R else u
        p0 = yol[i] - yan * w
        p1 = yol[i] + nr * (w * kama)
        p2 = yol[i] + yan * w
        a = A(u) if A else 1.0
        k0 = y.nokta(p0, r, g, B, (L / uvx, 0.0))
        k1 = y.nokta(p1, r, g, B, (L / uvx, 0.5))
        k2 = y.nokta(p2, r, g, B, (L / uvx, 1.0))
        aa += [a, a, a]
        sira.append((k0, k1, k2))
    for i in range(n - 1):
        a0, a1, a2 = sira[i]
        b0, b1, b2 = sira[i + 1]
        y.F.append((a0, b0, b1, a1))
        y.F.append((a1, b1, b2, a2))
    y.A = aa
    return y


def birles(*parcalar):
    y = Yap()
    y.A = []
    for p in parcalar:
        y.ekle(p)
        y.A += getattr(p, "A", None) or [1.0] * len(p.V)
    return y


def kur(y, ad, sert=False):
    ob = nesne(ad, y.V, y.F, y.R, y.G, y.B, y.UV, getattr(y, "A", None) if getattr(y, "A", None) and len(y.A) == len(y.V) else None)
    if sert:
        ob["sert"] = 1
    return ob


def sarmal(r0, r1, y0, y1, a0, tur, n, eks="y"):
    """Y (ya da Z) ekseni çevresinde yarıçapı r0 -> r1 incelen sarmal yol"""
    out = []
    for i in range(n):
        u = i / (n - 1)
        a = a0 + tur * math.tau * u
        r = r0 + (r1 - r0) * u
        h = y0 + (y1 - y0) * u
        if eks == "y":
            out.append(V(math.cos(a) * r, h, math.sin(a) * r))
        else:
            out.append(V(math.cos(a) * r, math.sin(a) * r, h))
    return out


def yay(r, a0, a1, n, z=0.0, merkez=(0, 0, 0)):
    """XY düzleminde (yatay) a0 -> a1 yay"""
    m = Vector(merkez)
    return [m + V(math.cos(a0 + (a1 - a0) * i / (n - 1)) * r, math.sin(a0 + (a1 - a0) * i / (n - 1)) * r, z) for i in range(n)]


def kure_kutle(R0, m=28, n=16, ton=lambda la, lo: 0.6, r_fn=lambda la, lo: 0.15, puruz=0.0, evre=0.0, basik=1.0):
    """Katon v2 bantlı kütle gölgelendiricisine (ortak.kutle) giden yuvarlak kütle: R = yırtılma (düşük tut), G = evre,
    B = ton (1 en açık). UV x = boylam (akış dönme gibi görünür), y = enlem."""
    y = Yap()
    hk = []
    for i in range(n + 1):
        la = -math.pi / 2 + math.pi * i / n
        satir = []
        for j in range(m):
            lo = math.tau * j / m
            rr = R0 * (1.0 + puruz * noise.noise(V(math.cos(lo) * 1.7, math.sin(lo) * 1.7, la * 1.7 + evre * 5)))
            p = V(math.cos(la) * math.cos(lo) * rr, math.cos(la) * math.sin(lo) * rr, math.sin(la) * rr * basik)
            satir.append(y.nokta(p, r_fn(la, lo), evre, ton(la, lo), (j / m, i / n)))
        hk.append(satir)
    for i in range(n):
        for j in range(m):
            y.F.append((hk[i][j], hk[i][(j + 1) % m], hk[i + 1][(j + 1) % m], hk[i + 1][j]))
    return y


def donustur(y, olc=(1, 1, 1), don=(0, 0, 0), kay=(0, 0, 0)):
    Rm = (Matrix.Rotation(math.radians(don[2]), 3, 'Z') @ Matrix.Rotation(math.radians(don[1]), 3, 'Y')
          @ Matrix.Rotation(math.radians(don[0]), 3, 'X'))
    for i, v in enumerate(y.V):
        y.V[i] = Rm @ V(v.x * olc[0], v.y * olc[1], v.z * olc[2]) + Vector(kay)
    return y


# ---------------------------------------------------------------- önizleme (oyundaki gölgelendiricilerin kaba eşi, kamera yukarısı düzgün)
def _hx(h):
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


def onizle(id_, modlar, yerlesim=None, acilar=None, cozunurluk=(1600, 800)):
    """modlar: {nesne_adı: ("akim", [koyu, ana, açık]) | ("ton", [açık, orta, koyu]) | ("renk",)}; eşleşmeyen nesne gizlenir.
    acilar: [(ad, kamera_konum, hedef, ortho_olcek)]"""
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH':
            continue
        md = modlar.get(ob.name)
        if md is None:
            ob.hide_render = True
            continue
        me = ob.data
        src = me.color_attributes["Col"].data
        pal = me.color_attributes.new("Pal", 'FLOAT_COLOR', 'CORNER')
        uvl = me.uv_layers[0].data
        for lp in me.loops:
            r, g, b, a = src[lp.vertex_index].color
            if md[0] == "akim":
                v = uvl[lp.index].uv[1]
                mm = 1.0 - abs(v * 2.0 - 1.0)
                if mm - r * 0.55 + 0.05 < 0.0:
                    col = (0.05, 0.06, 0.09)   # şeridin incelen ucu (oyunda kesilir)
                else:
                    k, an, ac = md[1]
                    col = _hx(ac) if (g * mm + 0.25 * mm) > 0.6 else (_hx(an) if mm > 0.25 else _hx(k))
            elif md[0] == "ton":
                co = me.vertices[lp.vertex_index].co
                ton = b + 0.15 * math.sin(co.x * 7 + co.y * 5 + co.z * 3) - 0.45 * r + 0.12
                p3 = md[1]
                col = _hx(p3[0]) if ton > 0.72 else (_hx(p3[1]) if ton > 0.44 else _hx(p3[2]))
            else:
                col = (r, g, b)
            pal.data[lp.index].color = (*col, 1.0)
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
    sc.render.resolution_x, sc.render.resolution_y = cozunurluk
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
        loc = Vector(loc); hedef = Vector(hedef)
        f = (hedef - loc).normalized()
        sag = f.cross(V(0, 0, 1))
        if sag.length < 1e-3:
            sag = V(1, 0, 0)
        sag.normalize()
        ust = sag.cross(f).normalized()
        cam.matrix_world = Matrix((
            (sag.x, ust.x, -f.x, loc.x),
            (sag.y, ust.y, -f.y, loc.y),
            (sag.z, ust.z, -f.z, loc.z),
            (0, 0, 0, 1)))
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc.render.filepath)
    print("ONIZLEME", cikan)
