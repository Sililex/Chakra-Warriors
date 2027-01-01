# Suiton v2 kart 051-060 yardımcıları (yalnız kanal yazma, dönüştürme, önizleme; şekiller her tekniğin kendi betiğinde).
# Suiton köşe rengi (oyundaki suiton_v2/ortak.gd su()): R = kökten uca esneme, G = köpük (>=0.6 kırılan kenar), B = faz, A = çözülme sırası
# (düşük A önce söner). v2_kit tup / kutle Katon kanallarıyla kurar (G = evre, B = ton): burada Suiton'a çevrilir.
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import *
import bpy
from mathutils import Vector, Matrix, noise


def kanal(y, G=None, B=None, A=None, R=None):
    """fn(p, r, uv) -> değer ya da sabit. Verilmeyen kanal: G 0, B evre (eski G), A 1, R aynı."""
    n = len(y.V)
    eskiG = list(y.G)
    def hesap(f, i, vars_):
        return f(y.V[i], y.R[i], y.UV[i]) if callable(f) else f
    yR = [hesap(R, i, 0) if R is not None else y.R[i] for i in range(n)]
    yG = [hesap(G, i, 0) if G is not None else 0.0 for i in range(n)]
    yB = [hesap(B, i, 0) if B is not None else eskiG[i] for i in range(n)]
    yA = [hesap(A, i, 0) if A is not None else 1.0 for i in range(n)]
    y.R, y.G, y.B = yR, yG, yB
    y.A = yA
    return y


def kur(y, ad, sert=False):
    A = getattr(y, "A", None) or [1.0] * len(y.V)
    ob = nesne(ad, y.V, y.F, y.R, y.G, y.B, y.UV, A=A)
    if sert:
        ob["sert"] = 1
    return ob


def birlestir(*ys):
    z = Yap()
    z.A = []
    for y in ys:
        z.ekle(y)
        z.A += list(getattr(y, "A", None) or [1.0] * len(y.V))
    return z


def donustur(y, olc=(1, 1, 1), don=(0, 0, 0), kay=(0, 0, 0)):
    Rm = (Matrix.Rotation(math.radians(don[2]), 3, 'Z') @ Matrix.Rotation(math.radians(don[1]), 3, 'Y')
          @ Matrix.Rotation(math.radians(don[0]), 3, 'X'))
    for i, v in enumerate(y.V):
        y.V[i] = Rm @ Vector((v.x * olc[0], v.y * olc[1], v.z * olc[2])) + Vector(kay)
    if olc[0] * olc[1] * olc[2] < 0:
        y.F = [tuple(reversed(f)) for f in y.F]
    return y


def kopya(y):
    z = Yap()
    z.V = [Vector(v) for v in y.V]; z.F = list(y.F); z.R = list(y.R); z.G = list(y.G); z.B = list(y.B); z.UV = list(y.UV)
    if hasattr(y, "A"):
        z.A = list(y.A)
    return z


def crr(pts, n):
    """Catmull-Rom: az anahtar noktadan n noktalı yumuşak eğri"""
    P = [Vector(p) for p in pts]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    seg = len(P) - 3
    for i in range(n):
        u = i / (n - 1) * seg
        k = min(int(u), seg - 1)
        t = u - k
        p0, p1, p2, p3 = P[k], P[k + 1], P[k + 2], P[k + 3]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return out


def serit(yol, gen, kal, ton_evre=0.0, m_kal=1):
    """Yol boyunca kalınlıklı yassı şerit (yaprak / kırbaç / yüzgeç). gen(u) yarı genişlik, kal(u) yarı kalınlık.
    Kesit: 6 köşeli mercek (kenarları ince, ortası dolgun). R = u, UV (u, v)."""
    y = Yap()
    n = len(yol)
    t0 = (yol[1] - yol[0]).normalized()
    ref = Vector((0, 0, 1)) if abs(t0.z) < 0.9 else Vector((1, 0, 0))
    nrm = (ref - t0 * ref.dot(t0)).normalized()
    halka = []
    K = [(1.0, 0.0), (0.5, 1.0), (-0.5, 1.0), (-1.0, 0.0), (-0.5, -1.0), (0.5, -1.0)]
    for i in range(n):
        u = i / (n - 1)
        t = (yol[min(i + 1, n - 1)] - yol[max(i - 1, 0)]).normalized()
        nrm = (nrm - t * nrm.dot(t)).normalized()
        bn = t.cross(nrm).normalized()
        g, k = gen(u), kal(u)
        hk = []
        for j, (a, b) in enumerate(K):
            p = yol[i] + bn * a * g + nrm * b * k
            hk.append(y.nokta(p, u, ton_evre, 0.5, (u, j / len(K))))
        halka.append(hk)
    m = len(K)
    for i in range(n - 1):
        for j in range(m):
            y.F.append((halka[i][j], halka[i][(j + 1) % m], halka[i + 1][(j + 1) % m], halka[i + 1][j]))
    # uç kapakları
    for hk, ters in ((halka[0], True), (halka[-1], False)):
        c = sum((y.V[q] for q in hk), Vector()) / m
        ci = y.nokta(c, y.R[hk[0]], ton_evre, 0.5, (y.UV[hk[0]][0], 0.5))
        for j in range(m):
            f = (hk[j], hk[(j + 1) % m], ci)
            y.F.append(tuple(reversed(f)) if ters else f)
    return y


def yildiz_tabak(n_kol, r_ic, r_dis, kal, cukur=0.0, sivri=0.9, halka=3, evre=0.0, duzensiz=0.25, seg=6):
    """Düz yıldız / taç (XZ düzleminde, +Y yönüne çukur açılır): merkez dolgun disk, n_kol sivri kol. Kalınlıklı (iki yüz + kenar).
    R = merkezden dışa 0..1, G = kol ucuna doğru köpük."""
    y = Yap()
    M = n_kol * seg
    ust, alt = [], []
    rnd = random.Random(int(evre * 1000) + n_kol)
    kol_boy = [1.0 - duzensiz * rnd.random() for _ in range(n_kol)]
    halkalar_u, halkalar_a = [], []
    for h in range(halka + 1):
        s = h / halka
        hu, ha = [], []
        for j in range(M):
            a = j / M * math.tau
            kk = j // seg
            f = (j % seg) / seg                     # kol içindeki konum
            tepe = max(0.0, math.cos((f - 0.5) * math.pi)) ** (1.0 + 6.0 * sivri)   # kol ortasında 1, aralarda 0
            r_kenar = r_ic + (r_dis * kol_boy[kk] - r_ic) * tepe
            r = r_kenar * s if h > 0 else 0.0
            yuk = cukur * (r / r_dis) ** 2
            kk_ = kal * (1.0 - 0.8 * s)
            p_u = Vector((math.cos(a) * r, yuk + kk_, math.sin(a) * r))
            p_a = Vector((math.cos(a) * r, yuk - kk_, math.sin(a) * r))
            uu = r / r_dis
            hu.append(y.nokta(p_u, uu, evre, 0.5, (uu, j / M)))
            ha.append(y.nokta(p_a, uu, evre, 0.5, (uu, j / M)))
        halkalar_u.append(hu); halkalar_a.append(ha)
    for h in range(halka):
        for j in range(M):
            j2 = (j + 1) % M
            y.F.append((halkalar_u[h][j], halkalar_u[h + 1][j], halkalar_u[h + 1][j2], halkalar_u[h][j2]))
            y.F.append((halkalar_a[h][j2], halkalar_a[h + 1][j2], halkalar_a[h + 1][j], halkalar_a[h][j]))
    for j in range(M):
        j2 = (j + 1) % M
        y.F.append((halkalar_u[halka][j], halkalar_a[halka][j], halkalar_a[halka][j2], halkalar_u[halka][j2]))
    return y


# ---------------------------------------------------------------- önizleme (oyundaki su gölgelendiricisinin kaba eşi: ışık bantları + G köpük)
SPAL = {"W": ["124667", "289BBF", "C3F4FA"], "D": ["143C60", "258BAA", "ADF4EF"], "J": ["126484", "40C5DE", "E1FFFF"],
        "B": ["5BAECC", "B9F4FF", "F2C7E0"], "K": ["425F73", "8BAFBF", "D9ECEE"], "Y": ["24586A", "5CA69C", "DAF7DA"],
        "R": ["511F39", "953954", "D88C93"], "G": ["085F55", "27BC8A", "C6FFDB"], "YAG": ["14121A", "282433", "7E6FA0"],
        "BUZ": ["5E7F95", "B7D3E0", "F4FCFF"]}


def onizle_su(id_, aile="W", yerlesim=None, acilar=None, renkler=None, isik=(0.35, -0.55, 0.75)):
    def hx(h):
        return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))
    renkler = renkler or {}
    L = Vector(isik).normalized()
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH' or "Col" not in ob.data.color_attributes:
            continue
        pal = SPAL[renkler.get(ob.name, aile)]
        mat = bpy.data.materials.new("m_" + ob.name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        Ln = nt.links.new
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        dv = nt.nodes.new("ShaderNodeVectorMath"); dv.operation = 'DOT_PRODUCT'
        Ln(geo.outputs["Normal"], dv.inputs[0]); dv.inputs[1].default_value = tuple(L)
        mp = nt.nodes.new("ShaderNodeMath"); mp.operation = 'MULTIPLY_ADD'; mp.inputs[1].default_value = 0.5; mp.inputs[2].default_value = 0.5
        Ln(dv.outputs["Value"], mp.inputs[0])
        cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
        el = cr.color_ramp.elements
        el[0].position = 0.0; el[0].color = (*hx(pal[0]), 1)
        el[1].position = 0.45; el[1].color = (*hx(pal[1]), 1)
        c3 = [a * 0.55 + b * 0.45 for a, b in zip(hx(pal[1]), hx(pal[2]))]
        e3 = el.new(0.81); e3.color = (*c3, 1)
        Ln(mp.outputs[0], cr.inputs[0])
        at = nt.nodes.new("ShaderNodeVertexColor"); at.layer_name = "Col"
        sp = nt.nodes.new("ShaderNodeSeparateColor"); Ln(at.outputs["Color"], sp.inputs[0])
        gt = nt.nodes.new("ShaderNodeMath"); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.6
        Ln(sp.outputs[1], gt.inputs[0])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'
        Ln(gt.outputs[0], mx.inputs["Factor"]); Ln(cr.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*hx(pal[2]), 1)
        em = nt.nodes.new("ShaderNodeEmission"); Ln(mx.outputs[2], em.inputs["Color"])
        out = nt.nodes.new("ShaderNodeOutputMaterial"); Ln(em.outputs[0], out.inputs[0])
        ob.data.materials.clear()
        ob.data.materials.append(mat)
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
    for ad, loc, hedef, olcek in (acilar or [("ust", (0, -0.5, 12), (0, 0, 0), 8.0), ("capraz", (-5, -6, 3.5), (0, 0, 0.5), 6.0)]):
        cam.location = loc
        cam.rotation_euler = (Vector(hedef) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc.render.filepath)
    print("ONIZLEME", cikan)


def ucgen_say():
    t = 0
    for ob in bpy.context.scene.objects:
        if ob.type == 'MESH':
            ob.data.calc_loop_triangles()
            t += len(ob.data.loop_triangles)
    return t
