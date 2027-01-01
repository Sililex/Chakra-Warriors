"""Gedō Mazō (Dış Yol Heykeli) - kaynaktan, sıfırdan Blender modeli + iskelet + aksiyonlar.

Kaynaklar: refs/gedo_mazo/ (Narutopedia). Ortak tasarım:
- Uzun ince kollar (parmak uçları diz altına iner), eğik omuz, kalın gövde, kalın uyluk.
- Uzun kütük gibi kafa; alt yarıda dikey oval açık ağız, üst/alt diş sırası + köşelerde azı (Statue_eating_tools,
  Demonic_Statue_of_the_Outer_Path). Kafanın üst üçte birinde bez göz bağı (Statue_Summoned), altında 9 göz kapağı
  (kubbe), açılınca Rinnegan gözler (Gedo_Mazo_transformation, Statue_eating_tools).
- Sırttan yelpaze gibi açılan 9 kesik kütük (Demonic_Statue, Demonic_Statue_of_the_Outer_Path, NXB).
- Bilek/ayak bileğinde kalın koyu kelepçe (Gedo_Statue_appear, NXB), bilekte kopuk zincir (NXB).
- Kafanın iki yanında burgulu ip + silindir ağırlık (Statue_eating_tools).
- Ten: soluk mor-gri ağaç dokusu: boyuna lif çizgileri + koyu ara ton lekeler + sarmal düğüm izleri.

Çalıştır:  blender -b --python plan/blender/assets/gedo_mazo.py -- build     (model + glb + .blend)
           blender -b --python plan/blender/assets/gedo_mazo.py -- render    (.blend'den görüntüler)
           python plan/blender/assets/gedo_mazo.py compose                   (kaynak | model sayfaları, PIL)
Eksenler: Blender Z yukarı, ön +Y  -> glTF/Godot: +Y yukarı, ön -Z.  Ölçek metre, ayakta kafa tepesi ~48.7 m.
"""
import math, os, sys, random

ROOT_DIR = r"D:\Naruto 3D Game"
TMP = os.path.join(ROOT_DIR, "_tmp", "gedo")
OUT_GLB = os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "gedo")
SHOTS = os.path.join(ROOT_DIR, "Ekran görüntüleri", "2026-12-15", "gedo")
REFS = os.path.join(ROOT_DIR, "refs", "gedo_mazo")
REN = os.path.join(TMP, "render")
BLEND = os.path.join(OUT_GLB, "gedo_mazo.blend")
GLB = os.path.join(OUT_GLB, "gedo_mazo.glb")
TEXSIZE = 2048
FPS = 30
# ağız (kaynak: açıklık kafa önünün ~%55 eni, kafa boyunun ~%45 i)
MZ, MW, MH = 42.9, 1.40, 2.05
FY = 4.1          # ağız hizasında kafa ön yüzü (y)
EYE_PTS = []
# ağız açıklığı köşeli: süper elips üssü (kaynak ölçümü: Demonic_Statue_of_the_Outer_Path / Statue_eating_tools ağız
# açık kareleri; üst kenar düz, yanlar dik, köşe yarıçapı ~yarı enin %25-30'u, yükseklik/en 1.4-1.8 → n = 5)
MOUTH_N = 5.0


def sq_k(c, s_):
    """süper elips ölçeği: birim yön (c, s) → köşeli çerçeveye uzat"""
    return (abs(c) ** MOUTH_N + abs(s_) ** MOUTH_N) ** (-1.0 / MOUTH_N)


def squarify(verts, rx, rz, zc_fn):
    """elips kesitli köşeleri süper elips kesite çevir (x ve z, ağız eksenine göre)"""
    for v in verts:
        zc = zc_fn(v.co.y)
        u = v.co.x / rx; w = (v.co.z - zc) / rz
        rho = math.hypot(u, w)
        if rho < 1e-6:
            continue
        k = sq_k(u / rho, w / rho)
        v.co.x *= k; v.co.z = zc + (v.co.z - zc) * k

# sRGB renkler (kaynaktan göz damlası: Statue_Summoned / Demonic_Statue_of_the_Outer_Path)
C_BASE = (0.71, 0.62, 0.63)
C_MID = (0.57, 0.48, 0.53)
C_LINE = (0.30, 0.23, 0.28)
C_MOUTH = (0.20, 0.08, 0.11)
C_TEETH = (0.90, 0.86, 0.68)
C_CLOTH = (0.87, 0.86, 0.83)
C_IRON = (0.31, 0.31, 0.35)

try:
    import bpy, bmesh
    from mathutils import Vector, Matrix, Quaternion
    from mathutils.bvhtree import BVHTree
    HAVE_BPY = True
except ImportError:
    HAVE_BPY = False


def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def V(*a):
    return Vector(a)


# ====================================================================== geometri yardımcıları
def catmull(pts, sub):
    out = []
    n = len(pts)
    for i in range(n - 1):
        p0 = pts[max(i - 1, 0)]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[min(i + 2, n - 1)]
        for k in range(sub):
            t = k / sub
            t2 = t * t; t3 = t2 * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(pts[-1].copy())
    return out


def lerp_list(vals, sub):
    out = []
    for i in range(len(vals) - 1):
        a, b = vals[i], vals[i + 1]
        for k in range(sub):
            t = k / sub
            t = t * t * (3 - 2 * t)
            out.append(tuple(a[j] + (b[j] - a[j]) * t for j in range(len(a))))
    out.append(vals[-1])
    return out


def link(o, col=None):
    (col or bpy.context.scene.collection).objects.link(o)
    return o


def obj_from_bm(name, bm, mats=(), col=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    for m in mats:
        me.materials.append(m)
    return link(o, col)


def tube(name, pts, rads, ref=None, ring=24, sub=4, cap0=0.6, cap1=0.6, line_space=1.3, col=None, mat=None, ret_bm=False):
    """Kontrol noktaları boyunca elips kesitli kapalı tüp. rads: (rx, ry) her nokta için; rx 'ref' yönünde.
    UV: u = çevre / line_space (lif çizgisi sayısı), v = uzunluk / 3."""
    ref = ref if ref is not None else V(1, 0, 0)
    P = catmull([p.copy() for p in pts], sub)
    R = lerp_list(rads, sub)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    rings = []
    arcs = [0.0]
    for i in range(1, len(P)):
        arcs.append(arcs[-1] + (P[i] - P[i - 1]).length)
    circ = sum(math.pi * (r[0] + r[1]) for r in R) / len(R)
    usc = max(3.0, round(circ / line_space))
    for i, c in enumerate(P):
        if i == 0:
            T = (P[1] - P[0]).normalized()
        elif i == len(P) - 1:
            T = (P[-1] - P[-2]).normalized()
        else:
            T = (P[i + 1] - P[i - 1]).normalized()
        N = (ref - ref.dot(T) * T)
        if N.length < 1e-4:
            N = V(0, 0, 1) - V(0, 0, 1).dot(T) * T
        N.normalize()
        B = T.cross(N)
        rx, ry = R[i][0], R[i][1]
        rings.append([bm.verts.new(c + N * (rx * math.cos(2 * math.pi * j / ring)) + B * (ry * math.sin(2 * math.pi * j / ring))) for j in range(ring)])
    for i in range(len(P) - 1):
        for j in range(ring):
            j2 = (j + 1) % ring
            f = bm.faces.new((rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]))
            us = (j / ring * usc, (j + 1) / ring * usc)
            vs = (arcs[i] / 3.0, arcs[i + 1] / 3.0)
            for lp, uv in zip(f.loops, ((us[0], vs[0]), (us[1], vs[0]), (us[1], vs[1]), (us[0], vs[1]))):
                lp[uvl].uv = uv
    # kapaklar (yuvarlatılmış uç)
    for end, ext in ((0, cap0), (len(P) - 1, cap1)):
        if ext is None:
            continue
        T = (P[1] - P[0]).normalized() if end == 0 else (P[-1] - P[-2]).normalized()
        rr = min(R[end][0], R[end][1])
        cen = bm.verts.new(P[end] + T * (ext * rr if end else -ext * rr))
        rg = rings[end]
        for j in range(ring):
            j2 = (j + 1) % ring
            f = bm.faces.new((rg[j2], rg[j], cen) if end == 0 else (rg[j], rg[j2], cen))
            for lp in f.loops:
                lp[uvl].uv = (j / ring * usc, arcs[end] / 3.0)
    bm.normal_update()
    if ret_bm:
        return bm
    return obj_from_bm(name, bm, [mat] if mat else (), col)


def ellipsoid(name, c, r, mat=None, col=None, seg=24, rot=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1.0, calc_uvs=True)
    m = Matrix.Diagonal((r[0], r[1], r[2], 1.0))
    if rot is not None:
        m = rot.to_matrix().to_4x4() @ m
    bmesh.ops.transform(bm, matrix=Matrix.Translation(c) @ m, verts=bm.verts)
    uvl = bm.loops.layers.uv.active
    if uvl:   # lif çizgisi için u'yu çevreye ölçekle
        sc = max(3.0, round(math.pi * (r[0] + r[1]) / 1.3))
        for f in bm.faces:
            for lp in f.loops:
                lp[uvl].uv = (lp[uvl].uv[0] * sc, lp[uvl].uv[1] * 2)
    return obj_from_bm(name, bm, [mat] if mat else (), col)


def mat_flat(name, rgb, rough=1.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*[lin(x) for x in rgb], 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.15
    return m


def mat_tex(name, path, rough=1.0, glow=0.0):
    """glow>0: ağız içi gibi gölgede kalan yüzeyler kendi renginin bir payıyla parlar (hacim okunur)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.15
    im = bpy.data.images.load(path, check_existing=True)
    n = nt.nodes.new("ShaderNodeTexImage"); n.image = im
    nt.links.new(n.outputs["Color"], b.inputs["Base Color"])
    if glow > 0:
        nt.links.new(n.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = glow
    return m


# ====================================================================== yüksek parça boyası (lif + leke)
def mat_bark():
    """Kaynaktaki ağaç-taş ten: açık taban, koyu ara ton lekeler, ince koyu lif çizgileri (UV u boyunca)."""
    m = bpy.data.materials.new("M_hp_bark")
    m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N["Principled BSDF"]
    uv = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(uv.outputs["UV"], sep.inputs[0])

    def math_(op, a, bb=None, v1=None):
        n = N.new("ShaderNodeMath"); n.operation = op
        if isinstance(a, (int, float)):
            n.inputs[0].default_value = a
        else:
            L.new(a, n.inputs[0])
        if bb is not None:
            if isinstance(bb, (int, float)):
                n.inputs[1].default_value = bb
            else:
                L.new(bb, n.inputs[1])
        return n.outputs[0]

    def comb(x, y, z=0.0):
        c = N.new("ShaderNodeCombineXYZ")
        for i, s in enumerate((x, y, z)):
            if isinstance(s, (int, float)):
                c.inputs[i].default_value = s
            else:
                L.new(s, c.inputs[i])
        return c.outputs[0]

    def noise(vec, scale, detail=2.0):
        n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail
        L.new(vec, n.inputs["Vector"])
        return n.outputs["Fac"]

    u, v = sep.outputs[0], sep.outputs[1]
    # lif: u + gürültü kayması, ince bant
    nz = noise(comb(math_('MULTIPLY', u, 0.35), math_('MULTIPLY', v, 0.9)), 1.6)
    ph = math_('ADD', u, math_('MULTIPLY', math_('SUBTRACT', nz, 0.5), 1.4))
    fr = math_('FRACT', ph)
    line = math_('LESS_THAN', fr, 0.075)
    # çizgiyi kesik uzun vuruşlara böl
    gate_n = noise(comb(math_('MULTIPLY', u, 1.0), math_('MULTIPLY', v, 0.55), 7.0), 2.2)
    gate = math_('GREATER_THAN', gate_n, 0.47)
    line = math_('MULTIPLY', line, gate)
    # ara ton lekeler (boyuna uzamış)
    pn = noise(comb(math_('MULTIPLY', u, 0.30), math_('MULTIPLY', v, 0.45), 3.0), 1.4, 1.0)
    patch = math_('GREATER_THAN', pn, 0.60)
    # renk karışımı
    def mix(fac, a, bcol):
        n = N.new("ShaderNodeMix"); n.data_type = 'RGBA'
        L.new(fac, n.inputs[0])
        if isinstance(a, tuple):
            n.inputs[6].default_value = (*[lin(x) for x in a], 1)
        else:
            L.new(a, n.inputs[6])
        n.inputs[7].default_value = (*[lin(x) for x in bcol], 1)
        return n.outputs[2]
    c1 = mix(patch, C_BASE, C_MID)
    c2 = mix(line, c1, C_LINE)
    L.new(c2, b.inputs["Base Color"])
    return m


def mat_spiral():
    """Sarmal düğüm izi (omuz/diz/kalça; Demonic_Statue_of_the_Outer_Path, Gedo_Statue_appear)."""
    m = bpy.data.materials.new("M_hp_spiral")
    m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N["Principled BSDF"]
    uv = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(uv.outputs["UV"], sep.inputs[0])

    def mth(op, a, bb=None):
        n = N.new("ShaderNodeMath"); n.operation = op
        for i, s in enumerate((a, bb)):
            if s is None:
                continue
            if isinstance(s, (int, float)):
                n.inputs[i].default_value = s
            else:
                L.new(s, n.inputs[i])
        return n.outputs[0]
    x = mth('SUBTRACT', sep.outputs[0], 0.5); y = mth('SUBTRACT', sep.outputs[1], 0.5)
    r = mth('SQRT', mth('ADD', mth('MULTIPLY', x, x), mth('MULTIPLY', y, y)))
    th = mth('DIVIDE', mth('ARCTAN2', y, x), 2 * math.pi)
    f = mth('FRACT', mth('SUBTRACT', mth('MULTIPLY', r, 7.0), th))
    lineb = mth('MULTIPLY', mth('LESS_THAN', f, 0.16), mth('LESS_THAN', r, 0.44))
    mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'
    L.new(lineb, mx.inputs[0])
    mx.inputs[6].default_value = (*[lin(c) for c in C_BASE], 1)
    mx.inputs[7].default_value = (*[lin(c) for c in C_LINE], 1)
    L.new(mx.outputs[2], b.inputs["Base Color"])
    return m


# ====================================================================== iskelet tanımı (dinlenme, ön +Y, sağ +X)
def rig_def():
    B = []   # (ad, baş, kuyruk, ebeveyn)
    B += [("root", V(0, 0, 0), V(0, 3, 0), None),
          ("hips", V(0, 0, 23.5), V(0, 0, 27.5), "root"),
          ("spine1", V(0, 0, 27.5), V(0, 0, 31.0), "hips"),
          ("spine2", V(0, 0, 31.0), V(0, -0.2, 34.8), "spine1"),
          ("chest", V(0, -0.2, 34.8), V(0, 0.3, 38.6), "spine2"),
          ("neck", V(0, 0.3, 38.6), V(0, 1.0, 40.8), "chest"),
          ("head", V(0, 1.0, 40.8), V(0, 1.0, 48.7), "neck"),
          ("jaw", V(0, -0.6, 42.4), V(0, 3.6, 40.2), "head")]
    a22 = math.radians(22)
    B += [("tongue_1", V(0, FY - 2.8, MZ - 1.45), V(0, FY - 2.05, MZ - 1.5), "jaw"),
          ("tongue_2", V(0, FY - 2.05, MZ - 1.5), V(0, FY - 1.4, MZ - 1.55), "tongue_1"),
          ("tongue_3", V(0, FY - 1.4, MZ - 1.55), V(0, FY - 0.95, MZ - 1.58), "tongue_2")]
    for s, sx in (("R", 1), ("L", -1)):
        def X(v):
            return V(v.x * sx, v.y, v.z)
        sh = V(6.0, -0.2, 36.4)
        d1 = V(math.sin(a22), 0, -math.cos(a22)).normalized()
        el = sh + d1 * 11.0
        d2 = V(math.sin(a22), 0.06, -math.cos(a22)).normalized()
        wr = el + d2 * 10.5
        kn = wr + d2 * 3.2
        B += [("clavicle." + s, X(V(1.0, 0.2, 37.8)), X(sh), "chest"),
              ("upper_arm." + s, X(sh), X(el), "clavicle." + s),
              ("forearm." + s, X(el), X(wr), "upper_arm." + s),
              ("hand." + s, X(wr), X(kn), "forearm." + s)]
        # 4 parmak (avuç içe bakar: parmak dizisi ön-arka yönünde açılır)
        for i, oy in enumerate((1.05, 0.36, -0.36, -1.0)):
            spread = V(0, oy * 0.18, 0)
            base = kn + V(0, oy, 0)
            dd = (d2 + spread).normalized()
            l1, l2 = (2.2, 1.8) if i in (1, 2) else (2.0, 1.6)
            j1 = base + dd * l1
            j2 = j1 + dd * l2
            B += [("finger%d_1.%s" % (i + 1, s), X(base), X(j1), "hand." + s),
                  ("finger%d_2.%s" % (i + 1, s), X(j1), X(j2), "finger%d_1.%s" % (i + 1, s))]
        tb = wr + d2 * 1.0 + V(-0.45, 1.2, 0)
        td = V(-0.15, 0.75, -0.65).normalized()
        t1 = tb + td * 1.7
        t2 = t1 + td * 1.45
        B += [("thumb_1." + s, X(tb), X(t1), "hand." + s), ("thumb_2." + s, X(t1), X(t2), "thumb_1." + s)]
        B += [("thigh." + s, X(V(3.0, 0, 23.0)), X(V(3.3, 0.4, 12.8)), "hips"),
              ("shin." + s, X(V(3.3, 0.4, 12.8)), X(V(3.5, -0.1, 2.4)), "thigh." + s),
              ("foot." + s, X(V(3.5, -0.1, 2.4)), X(V(3.6, 3.6, 0.55)), "shin." + s),
              ("toe." + s, X(V(3.6, 3.6, 0.55)), X(V(3.6, 5.6, 0.5)), "foot." + s)]
        # kopuk zincir (bilek kelepçesinin altından) + kafa yanı ağırlık ipi
        lat = V(d2.z * -1, 0, d2.x).normalized()          # ön kola dik, dışa
        if lat.x < 0:
            lat = -lat
        cw = wr - d2 * 0.9 + lat * 1.55 + V(0, 0, -0.35)
        prevn = "forearm." + s
        for k in (1, 2, 3):
            nm = "chain_wrist.%s_%d" % (s, k)
            B.append((nm, X(cw + V(0, 0, -1.25 * (k - 1))), X(cw + V(0, 0, -1.25 * k)), prevn))
            prevn = nm
        ea = V(3.0, 1.15, 44.9)
        B += [("ear." + s + "_1", X(ea), X(ea + V(0.05, 0, -0.9)), "head"),
              ("ear." + s + "_2", X(ea + V(0.05, 0, -0.9)), X(ea + V(0.1, 0, -1.8)), "ear." + s + "_1"),
              ("ear." + s + "_3", X(ea + V(0.1, 0, -1.8)), X(ea + V(0.12, 0, -4.4)), "ear." + s + "_2")]
    return B


# ====================================================================== YÜKSEK PARÇALAR
def build_high(bdef, col, m_bark, m_mouth, m_sp):
    bone = {b[0]: b for b in bdef}
    H = lambda n: bone[n][1]
    T = lambda n: bone[n][2]
    parts = []   # (obj, [kemikler])

    def add(o, bones):
        parts.append((o, bones))
        return o
    # gövde
    tp = [V(0, 0.1, 20.6), V(0, 0.2, 22.5), V(0, 0.1, 25.0), V(0, 0.0, 28.0), V(0, -0.1, 31.0), V(0, -0.2, 34.0), V(0, -0.2, 36.6), V(0, 0.0, 38.4)]
    tr = [(3.6, 3.0), (5.6, 4.3), (6.0, 4.6), (5.4, 4.3), (6.2, 4.9), (7.2, 5.4), (6.8, 5.0), (4.6, 3.8)]
    add(tube("hp_torso", tp, tr, ring=32, col=col, mat=m_bark, cap0=0.8, cap1=0.5), ["hips", "spine1", "spine2", "chest"])
    # boyun (kalın, öne eğik)
    add(tube("hp_neck", [V(0, -0.3, 36.0), V(0, 0.4, 38.6), V(0, 0.7, 40.5)], [(3.6, 3.4), (2.9, 2.9), (2.4, 2.4)], ring=24, col=col, mat=m_bark), ["neck"])
    # kafa: üstten aşağı genişler, yanlardan basık (rx < ry), alın öne çıkık (Statue_Summoned, Demonic_Statue_of_the_Outer_Path)
    # kafa biçimi kaynaktan (Demonic_Statue_of_the_Outer_Path önden, Statue_sumoned tam önden): en / boy ~0.58,
    # en geniş yer bant hizası (alın), aşağı çeneye doğru daralır, tepe yuvarlak kubbe (bant üstünden ~%12 boy)
    #     yumurta: en geniş z 45.3, üstü elips çeyreği (dik yan yüz yok), altı çeneye kavisli daralır
    hz = [40.0, 41.3, 42.7, 44.0, 45.3, 46.2, 47.0, 47.7, 48.3, 48.75, 49.05]
    up_ = lambda z, r0: r0 * math.sqrt(max(0.0, 1 - ((z - 45.3) / 3.95) ** 2))
    hrx = [2.3, 2.55, 2.76, 2.9, 2.98] + [max(0.35, up_(z, 2.98)) for z in hz[5:]]
    hry = [3.0, 3.08, 3.1, 3.05, 3.02] + [max(0.35, up_(z, 3.02)) for z in hz[5:]]
    hyc = [0.9, 1.0, 1.0, 1.08, 1.3, 1.38, 1.35, 1.25, 1.12, 1.02, 0.97]
    head = tube("hp_head", [V(0, y, z) for y, z in zip(hyc, hz)], list(zip(hrx, hry)), ring=36, sub=5, col=col, mat=m_bark, cap1=0.3)
    head.data.materials.append(m_mouth)
    # 9 göz yuvası (4 + 3 + 2), kafanın gerçek yüzeyine ışınla
    hb = BVHTree.FromPolygons([v.co for v in head.data.vertices], [p.vertices for p in head.data.polygons])
    EYE_PTS.clear()
    for z, angs in ((47.25, (-52, -18, 18, 52)), (46.45, (-35, 0, 35)), (45.65, (-18, 18))):
        for ang in angs:
            a = math.radians(ang)
            o = V(math.sin(a) * 12, 1.3 + math.cos(a) * 12, z)
            p, n = ray_surface(hb, o, V(0, 1.3, z))
            if p is not None:
                EYE_PTS.append((p.copy(), n.copy()))
    cut = ellipsoid("cut_mouth", V(0, FY - 1.2, MZ), (MW / 0.917 + 0.05, 3.0, MH / 0.917 + 0.07), mat=m_mouth, col=col, seg=48)
    squarify(cut.data.vertices, MW, MH, lambda y: MZ)
    bm = bmesh.new()
    for p, n in EYE_PTS:
        t = bmesh.new()
        bmesh.ops.create_uvsphere(t, u_segments=16, v_segments=10, radius=0.56)
        bmesh.ops.translate(t, vec=p - n * 0.12, verts=t.verts)
        me = bpy.data.meshes.new("t"); t.to_mesh(me); t.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    sock = obj_from_bm("cut_sockets", bm, [m_bark], col)
    for c in (cut, sock):
        md = head.modifiers.new("b", 'BOOLEAN'); md.object = c; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
        try:
            md.material_mode = 'TRANSFER'
        except Exception:
            pass
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(head.evaluated_get(dg))
    head.modifiers.clear()
    old = head.data; head.data = me; bpy.data.meshes.remove(old)
    bpy.data.objects.remove(cut); bpy.data.objects.remove(sock)
    add(head, ["head"])
    # çene çıkıntısı (alt çene; çene kemiğine)
    add(ellipsoid("hp_chin", V(0, FY - 1.25, MZ - MH - 1.15), (2.1, 1.4, 1.0), mat=m_bark, col=col), ["jaw"])
    # omuzlar / kollar / eller
    for s, sx in (("R", 1), ("L", -1)):
        ref = V(0, 1, 0)
        add(tube("hp_clav." + s, [H("clavicle." + s) + V(0, -0.2, -0.3), (H("clavicle." + s) + T("clavicle." + s)) / 2 + V(0, -0.3, 0.2), T("clavicle." + s)],
                 [(2.8, 3.0), (2.9, 2.9), (2.6, 2.6)], ref=V(0, 1, 0), ring=20, col=col, mat=m_bark), ["clavicle." + s])
        add(ellipsoid("hp_delt." + s, T("clavicle." + s) + V(0.3 * sx, 0, -0.3), (2.9, 3.0, 3.2), mat=m_bark, col=col), ["upper_arm." + s])
        add(ellipsoid("hp_pec." + s, V(3.6 * sx, 1.6, 33.8), (3.4, 3.0, 3.4), mat=m_bark, col=col), ["chest"])
        add(ellipsoid("hp_trap." + s, V(3.2 * sx, -1.8, 36.6), (3.4, 3.0, 2.6), mat=m_bark, col=col), ["chest"])
        a, b_ = H("upper_arm." + s), T("upper_arm." + s)
        d = (b_ - a).normalized()
        add(tube("hp_uarm." + s, [a - d * 0.5, a + d * 3.0, a + d * 6.5, b_ + d * 0.4], [(2.0, 2.0), (1.95, 1.85), (1.65, 1.55), (1.3, 1.3)], ref=ref, ring=20, col=col, mat=m_bark), ["upper_arm." + s])
        a, b_ = H("forearm." + s), T("forearm." + s)
        d = (b_ - a).normalized()
        add(tube("hp_farm." + s, [a - d * 0.4, a + d * 2.5, a + d * 6.0, b_ + d * 0.2], [(1.35, 1.3), (1.7, 1.45), (1.35, 1.1), (1.05, 0.85)], ref=ref, ring=20, col=col, mat=m_bark), ["forearm." + s])
        a, b_ = H("hand." + s), T("hand." + s)
        d = (b_ - a).normalized()
        add(tube("hp_palm." + s, [a - d * 0.2, a + d * 1.2, b_ + d * 0.15], [(1.25, 0.72), (1.75, 0.72), (1.8, 0.62)], ref=ref, ring=18, col=col, mat=m_bark), ["hand." + s])
        for i in range(1, 5):
            for k in (1, 2):
                n = "finger%d_%d.%s" % (i, k, s)
                a, b_ = H(n), T(n)
                d = (b_ - a).normalized()
                r0, r1 = (0.5, 0.43) if k == 1 else (0.43, 0.33)
                add(tube("hp_" + n, [a - d * 0.15, (a + b_) / 2, b_], [(r0, r0 * 0.9), (r0 * 0.92, r0 * 0.85), (r1, r1 * 0.9)], ref=ref, ring=12, sub=3, col=col, mat=m_bark,
                         cap1=0.9 if k == 2 else 0.4), [n])
        for k in (1, 2):
            n = "thumb_%d.%s" % (k, s)
            a, b_ = H(n), T(n)
            d = (b_ - a).normalized()
            r0 = 0.58 if k == 1 else 0.47
            add(tube("hp_" + n, [a - d * 0.3, (a + b_) / 2, b_], [(r0, r0), (r0 * 0.95, r0 * 0.9), (r0 * 0.8, r0 * 0.75)], ref=V(1, 0, 0), ring=12, sub=3, col=col, mat=m_bark,
                     cap1=0.9 if k == 2 else 0.4), [n])
        # bacaklar
        a, b_ = H("thigh." + s), T("thigh." + s)
        d = (b_ - a).normalized()
        add(tube("hp_thigh." + s, [a + V(0, 0, 1.2), a + d * 3.0, a + d * 7.0, b_ + d * 0.3], [(3.5, 3.5), (3.3, 3.1), (2.6, 2.5), (1.85, 1.9)], ref=V(1, 0, 0), ring=24, col=col, mat=m_bark), ["thigh." + s])
        add(ellipsoid("hp_knee." + s, b_ + V(0, 0.35, 0), (1.8, 1.6, 1.9), mat=m_bark, col=col), ["shin." + s])
        a, b_ = H("shin." + s), T("shin." + s)
        d = (b_ - a).normalized()
        add(tube("hp_shin." + s, [a - d * 0.3, a + d * 3.0 + V(0, -0.35, 0), a + d * 7.5, b_ + d * 0.3], [(1.85, 1.85), (2.1, 2.35), (1.5, 1.55), (1.12, 1.15)], ref=V(1, 0, 0), ring=20, col=col, mat=m_bark), ["shin." + s])
        add(ellipsoid("hp_ankle." + s, H("foot." + s) + V(0, 0, -0.75), (1.3, 1.45, 1.15), mat=m_bark, col=col), ["foot." + s])
        fx = H("foot." + s).x
        add(tube("hp_foot." + s, [V(fx, -1.5, 1.0), V(fx, 0.2, 1.15), V(fx + 0.1 * sx, 2.4, 0.85), V(fx + 0.12 * sx, 4.2, 0.6)],
                 [(1.05, 0.95), (1.35, 1.05), (1.6, 0.72), (1.75, 0.5)], ref=V(1, 0, 0), ring=20, col=col, mat=m_bark, cap0=0.9, cap1=0.3), ["foot." + s])
        for i, (ox, ln, r) in enumerate(((-1.25, 1.4, 0.42), (-0.6, 1.55, 0.36), (0.0, 1.45, 0.34), (0.55, 1.3, 0.32), (1.05, 1.1, 0.3))):
            oxs = ox * sx   # baş parmak içte (orta çizgiye yakın)
            bx = fx + oxs
            add(tube("hp_toe%d.%s" % (i, s), [V(bx, 3.9, 0.55), V(bx, 3.9 + ln * 0.5, 0.48), V(bx, 3.9 + ln, 0.4)], [(r, r * 0.85), (r * 0.95, r * 0.8), (r * 0.85, r * 0.7)],
                     ref=V(1, 0, 0), ring=10, sub=3, col=col, mat=m_bark, cap1=0.9), ["toe." + s])
    # sırttaki 9 kesik kütük: omuz + üst sırttan taç gibi açılır, kalın, düzensiz (Demonic_Statue*, NXB)
    rnd = random.Random(7)
    specs = ((0, 15.0, 2.9), (24, 13.0, 2.7), (-22, 13.8, 2.6), (47, 12.0, 2.8), (-50, 11.2, 2.7),
             (70, 10.5, 2.6), (-73, 11.5, 2.5), (95, 8.5, 2.4), (-92, 9.0, 2.5))
    for i, (ang, ln, r0) in enumerate(specs):
        a = math.radians(ang + rnd.uniform(-5, 5))
        base = V(math.sin(a) * 3.6, -2.4 - 0.6 * math.cos(a), 34.0 + math.cos(a) * 1.6)
        back = 0.30 + rnd.uniform(-0.08, 0.12)
        d = V(math.sin(a), -back, math.cos(a) * 0.95 + 0.12).normalized()
        out = V(math.sin(a), rnd.uniform(-0.3, 0.2), math.cos(a))
        bend = rnd.uniform(0.4, 1.4)
        p1 = base + d * (ln * 0.35)
        p2 = base + d * (ln * 0.7) + out * (bend * 0.5)
        p3 = base + d * ln + out * bend
        add(tube("hp_stump%d" % i, [base, p1, p2, p3], [(r0, r0 * 0.92), (r0 * 0.84, r0 * 0.8), (r0 * 0.76, r0 * 0.74), (r0 * 0.8, r0 * 0.77)],
                 ref=V(0, 1, 0), ring=18, col=col, mat=m_bark, cap0=0.3, cap1=0.08), ["chest"])
    return parts


def ray_surface(bvh, origin, target):
    d = (target - origin).normalized()
    hit = bvh.ray_cast(origin, d, 200.0)
    return hit[0], hit[1]


def spiral_decals(bvh, bdef, col, m_sp):
    """Kaynaktaki sarmal izler: omuz, diz, kalça, üst kol, göğüs yanları, sırt."""
    bone = {b[0]: b for b in bdef}
    items = []
    for s, sx in (("R", 1), ("L", -1)):
        sh = bone["clavicle." + s][2]
        kn = bone["thigh." + s][2]
        items += [(sh + V(2.2 * sx, 1.5, 0.6), sh, 1.5), (kn + V(0.3 * sx, 5, 0.6), kn, 1.2),
                  (bone["thigh." + s][1] + V(3 * sx, 5, -3), bone["thigh." + s][1] + V(0, 0, -3), 1.5),
                  (V(4.5 * sx, 8, 31), V(2.0 * sx, 0, 31), 1.6), (V(6 * sx, -8, 33), V(2.2 * sx, 0, 33), 1.7),
                  ((bone["upper_arm." + s][1] + bone["upper_arm." + s][2]) / 2 + V(3 * sx, 2, 0), (bone["upper_arm." + s][1] + bone["upper_arm." + s][2]) / 2, 0.9)]
    objs = []
    for k, (o, t, r) in enumerate(items):
        o = t + (o - t).normalized() * 20.0
        p, n = ray_surface(bvh, o, t)
        if p is None:
            continue
        bm = bmesh.new()
        bmesh.ops.create_circle(bm, cap_ends=True, segments=24, radius=r)
        uvl = bm.loops.layers.uv.new("UVMap")
        for f in bm.faces:
            for lp in f.loops:
                lp[uvl].uv = (lp.vert.co.x / (2 * r) + 0.5, lp.vert.co.y / (2 * r) + 0.5)
        q = V(0, 0, 1).rotation_difference(n)
        bmesh.ops.transform(bm, matrix=Matrix.Translation(p + n * 0.08) @ q.to_matrix().to_4x4(), verts=bm.verts)
        objs.append(obj_from_bm("hp_spiral%d" % k, bm, [m_sp], col))
    return objs


# ====================================================================== BUILD
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    for d in (TMP, OUT_GLB, REN, os.path.join(TMP, "tex")):
        os.makedirs(d, exist_ok=True)
    hcol = bpy.data.collections.new("gedo_high"); sc.collection.children.link(hcol)
    gcol = bpy.data.collections.new("gedo_mazo"); sc.collection.children.link(gcol)
    m_bark = mat_bark(); m_sp = mat_spiral(); m_mouth = mat_flat("M_hp_mouth", C_MOUTH)
    bdef = rig_def()
    parts = build_high(bdef, hcol, m_bark, m_mouth, m_sp)
    print("GEDO parts", len(parts))
    # birleşik yüksek mesh -> voksel remesh -> yumuşat -> sadeleştir
    bm = bmesh.new()
    for o, _ in parts:
        bm.from_mesh(o.data)
    uni = obj_from_bm("gedo_union", bm, (), hcol)
    bvh_hi = BVHTree.FromObject(uni, bpy.context.evaluated_depsgraph_get())
    spir = spiral_decals(bvh_hi, bdef, hcol, m_sp)
    mr = uni.modifiers.new("rm", 'REMESH'); mr.mode = 'VOXEL'; mr.voxel_size = 0.11; mr.adaptivity = 0.0
    ms = uni.modifiers.new("sm", 'SMOOTH'); ms.factor = 0.5; ms.iterations = 4
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(uni.evaluated_get(dg))
    nt = sum(len(p.vertices) - 2 for p in me.polygons)
    print("GEDO remesh tris", nt)
    body = bpy.data.objects.new("Gedo_body", me); gcol.objects.link(body)
    md = body.modifiers.new("dec", 'DECIMATE'); md.ratio = 52000.0 / nt; md.use_symmetry = True; md.symmetry_axis = 'X'
    md2 = body.modifiers.new("tri", 'TRIANGULATE')
    dg = bpy.context.evaluated_depsgraph_get()
    me2 = bpy.data.meshes.new_from_object(body.evaluated_get(dg))
    body.modifiers.clear(); body.data = me2; bpy.data.meshes.remove(me)
    for p in body.data.polygons:
        p.use_smooth = True
    print("GEDO body tris", len(body.data.polygons))
    bpy.data.objects.remove(uni)
    # UV
    bpy.context.view_layer.objects.active = body
    for o in bpy.context.view_layer.objects:
        o.select_set(o == body)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.003)
    bpy.ops.object.mode_set(mode='OBJECT')
    # pişirme
    tex_path = bake_body(body, [o for o, _ in parts] + spir)
    m_body = mat_tex("M_gedo_body", tex_path)
    body.data.materials.clear(); body.data.materials.append(m_body)
    # aksesuar parçaları
    bvh_lo = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
    acc = build_accessories(bdef, gcol, bvh_lo)
    # iskelet
    arm = build_armature(bdef, gcol)
    skin_body(body, arm, parts, bdef)
    for o, bone_name in acc:
        skin_rigid(o, arm, bone_name)
    # yüksek parçaları sil
    for o in list(hcol.objects):
        bpy.data.objects.remove(o)
    bpy.data.collections.remove(hcol)
    # aksiyonlar
    make_actions(arm, bdef)
    export(gcol, arm)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    tris = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in gcol.objects if o.type == 'MESH'}
    print("GEDO_OK", GLB, tris, "total", sum(tris.values()))


def bake_body(body, sources):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 4
    w = bpy.data.worlds.new("w"); sc.world = w
    w.use_nodes = True
    w.light_settings.distance = 4.0
    img = bpy.data.images.new("gedo_diffuse", TEXSIZE, TEXSIZE, alpha=False)
    ao = bpy.data.images.new("gedo_ao", TEXSIZE, TEXSIZE, alpha=False, float_buffer=True)
    m = bpy.data.materials.new("M_bake"); m.use_nodes = True
    nt = m.node_tree
    n = nt.nodes.new("ShaderNodeTexImage"); n.image = img
    nt.nodes.active = n
    body.data.materials.clear(); body.data.materials.append(m)
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in sources:
        o.select_set(True)
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, use_selected_to_active=True, cage_extrusion=0.35,
                        max_ray_distance=1.6, margin=12)
    print("GEDO bake diffuse ok")
    n.image = ao
    for o in sources:
        o.select_set(False)
    sc.cycles.samples = 48
    bpy.ops.object.bake(type='AO', use_selected_to_active=False, margin=12)
    print("GEDO bake ao ok")
    import numpy as np
    a = np.array(img.pixels[:], dtype=np.float32).reshape(TEXSIZE, TEXSIZE, 4)
    o_ = np.array(ao.pixels[:], dtype=np.float32).reshape(TEXSIZE, TEXSIZE, 4)[..., 0]
    # 2 kademeli boyalı gölge: kıvrım içleri tek koyu ton (yumuşak geçiş dar)
    t = np.clip((o_ - 0.50) / 0.12, 0, 1)
    shade = 0.78 + 0.22 * t
    a[..., :3] *= shade[..., None]
    img.pixels = a.ravel()
    p = os.path.join(TMP, "tex", "gedo_body.png")
    img.filepath_raw = p; img.file_format = 'PNG'; img.save()
    return p


# ====================================================================== aksesuarlar
def build_accessories(bdef, col, bvh):
    bone = {b[0]: b for b in bdef}
    out = []
    m_teeth = mat_flat("M_gedo_teeth", C_TEETH)
    m_iron = mat_flat("M_gedo_iron", C_IRON, 0.8)
    m_lid = mat_flat("M_gedo_lid", (0.66, 0.57, 0.60))
    eye_tex = rinnegan_tex()
    m_eye = mat_tex("M_gedo_rinnegan", eye_tex)
    # --- ağız: gerçek oyuk (iç kese), kalın dişeti/dudak halkası, ayrı ayrı uzun sivri dişler
    m_gum = mat_flat("M_gedo_gum", (0.46, 0.36, 0.40))
    m_in = mat_tex("M_gedo_mouth_in", mouth_tex(), glow=0.55)

    def rim_y(x):
        return 1.0 + 3.1 * math.sqrt(max(0.0, 1 - (x / 2.74) ** 2))
    # iç kese: ön halkadan geriye daralan elips tüp, iç yüze bakar
    bm = tube("x", [V(0, FY - 0.15, MZ), V(0, FY - 1.2, MZ - 0.1), V(0, FY - 2.3, MZ - 0.2), V(0, FY - 3.0, MZ - 0.3)],
              [(MW * 0.97, MH * 0.97), (MW * 0.9, MH * 0.92), (MW * 0.72, MH * 0.75), (MW * 0.45, MH * 0.5)],
              ref=V(1, 0, 0), ring=40, sub=3, cap0=None, cap1=0.5, line_space=100, ret_bm=True)
    squarify(bm.verts, MW, MH, lambda y: MZ - 0.1 * max(0.0, min(3.0, FY - 0.15 - y)))
    # ön kapağı sil (ağız deliği), yüzleri içe çevir
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum((f.calc_center_median() - V(0, FY - 1.5, MZ)).dot(f.normal) for f in bm.faces) > 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)      # iç yüze baksın
    uvl = bm.loops.layers.uv.active
    for f in bm.faces:
        for lp in f.loops:
            c = lp.vert.co
            lp[uvl].uv = ((math.atan2(c.z - MZ, c.x) / (2 * math.pi)) % 1.0, min(1.0, (FY - 0.15 - c.y) / 3.2))
    sack = obj_from_bm("Gedo_mouth_in", bm, [m_in], col)
    for p in sack.data.polygons:
        p.use_smooth = True
    out.append((sack, "MOUTH_SPLIT"))
    # dişeti/dudak halkası (kapalı döngü tüp)
    bm = bmesh.new()
    NR, NS = 64, 10
    rings = []
    for i in range(NR):
        a = 2 * math.pi * i / NR
        k = sq_k(math.cos(a), math.sin(a))
        cu, su = math.cos(a) * k, math.sin(a) * k
        x = cu * (MW + 0.08); z = MZ + su * (MH + 0.08)
        c = V(x, rim_y(x) - 0.18, z)
        radial = V(math.copysign(abs(cu) ** (MOUTH_N - 1), cu) / MW, 0, math.copysign(abs(su) ** (MOUTH_N - 1), su) / MH).normalized()
        fwd = V(0, 1, 0)
        rings.append([bm.verts.new(c + radial * (0.30 * math.cos(2 * math.pi * j / NS)) + fwd * (0.42 * math.sin(2 * math.pi * j / NS))) for j in range(NS)])
    for i in range(NR):
        for j in range(NS):
            bm.faces.new((rings[i][j], rings[(i + 1) % NR][j], rings[(i + 1) % NR][(j + 1) % NS], rings[i][(j + 1) % NS]))
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    gum = obj_from_bm("Gedo_gum", bm, [m_gum], col)
    for p in gum.data.polygons:
        p.use_smooth = True
    out.append((gum, "MOUTH_SPLIT"))
    # dişler: üst 8 (aşağı bakar), alt 7 (yukarı bakar); dik, sivri, aralıklı; kök dişetinde
    rnd = random.Random(3)

    def tooth(bm, root, tip_dir, ln, wd):
        side = V(1, 0, 0)
        fw = tip_dir.cross(side).normalized()
        side = fw.cross(tip_dir).normalized()
        rings = []
        prof = ((-0.22, 0.85), (0.0, 1.0), (0.35, 0.82), (0.65, 0.5), (0.88, 0.2))
        for t, w in prof:
            c = root + tip_dir * (ln * t) + fw * (-0.12 * ln * max(t, 0) ** 2)   # uç hafif içe kıvrık
            rings.append([bm.verts.new(c + side * (math.cos(2 * math.pi * k / 8) * wd * w) + fw * (math.sin(2 * math.pi * k / 8) * wd * w * 0.62)) for k in range(8)])
        for i in range(len(rings) - 1):
            for k in range(8):
                bm.faces.new((rings[i][k], rings[i][(k + 1) % 8], rings[i + 1][(k + 1) % 8], rings[i + 1][k]))
        tip = bm.verts.new(root + tip_dir * ln + fw * (-0.12 * ln))
        bot = bm.verts.new(root - tip_dir * (ln * 0.27))
        for k in range(8):
            bm.faces.new((rings[-1][k], rings[-1][(k + 1) % 8], tip))
            bm.faces.new((rings[0][(k + 1) % 8], rings[0][k], bot))
    for row, bname, n in (("up", "head", 8), ("lo", "jaw", 7)):
        bm = bmesh.new()
        sgn = 1 if row == "up" else -1
        for i in range(n):
            ux = -0.86 + 1.72 * i / (n - 1)                   # düz sıra: üst / alt kenar boyunca eşit aralık
            uz = (1 - abs(ux) ** MOUTH_N) ** (1 / MOUTH_N)
            x = ux * MW * 0.93; z = MZ + sgn * uz * MH * 0.93
            root = V(x, rim_y(x) - 0.28, z)
            vert = V(0, 0, -sgn)
            inward = V(-x * 0.3, 0, MZ - z).normalized()
            tip_dir = (vert * 0.9 + inward * 0.1 + V(0, -0.12, 0)).normalized()
            edge = 1 - abs(ux) * 0.75                         # orta dişler uzun, köşeler kısa
            ln = (1.05 + 0.45 * edge) * rnd.uniform(0.9, 1.08) * (1.0 if row == "up" else 0.92)
            if i in (1, n - 2):
                ln *= 1.12                                    # köşe yanı azılar
            tooth(bm, root, tip_dir, ln, 0.27 + 0.05 * edge)
        bm.normal_update()
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        o = obj_from_bm("Gedo_teeth_" + row, bm, [m_teeth], col)
        for p in o.data.polygons:
            p.use_smooth = True
        out.append((o, bname))
    # --- 9 göz: yuvada şişkin göz küresi (Rinnegan), yuva kenarında kabarık halka, üst + alt kapak yarıkta buluşur
    #     (Statue_eating_tools: kapalı kubbe kapaklar; Gedo_Mazo_transformation: açıkken dışa taşan küreler + halka kenar)
    bm_e = bmesh.new(); bm_l = bmesh.new(); bm_r = bmesh.new()
    lid_open = []
    er, lr = 0.44, 0.50
    for p, nrm in EYE_PTS:
        upv = V(0, 0, 1) - nrm * nrm.z
        upv = upv.normalized() if upv.length > 1e-3 else V(0, 1, 0)
        side = upv.cross(nrm).normalized()
        Mf = Matrix((side, upv, nrm)).transposed().to_4x4()      # yerel x=yan, y=yukarı, z=dışa
        cen = p + nrm * 0.02
        M = Matrix.Translation(cen) @ Mf
        tmp = bmesh.new()
        bmesh.ops.create_uvsphere(tmp, u_segments=20, v_segments=12, radius=er, calc_uvs=True)
        bmesh.ops.transform(tmp, matrix=M, verts=tmp.verts)
        me = bpy.data.meshes.new("t"); tmp.to_mesh(me); tmp.free(); bm_e.from_mesh(me); bpy.data.meshes.remove(me)
        # yuva kenarı halkası (yuvarlak kesitli simit, yüzeye oturur)
        tmp = bmesh.new()
        bmesh.ops.create_cone(tmp, cap_ends=False, segments=20, radius1=1, radius2=1, depth=1)   # yer tutucu
        bmesh.ops.delete(tmp, geom=list(tmp.verts), context='VERTS')
        R1, R2, NA, NB = 0.60, 0.13, 24, 8
        rg = []
        for i in range(NA):
            a = 2 * math.pi * i / NA
            row = []
            for j in range(NB):
                b = 2 * math.pi * j / NB
                rr = R1 + R2 * math.cos(b)
                row.append(tmp.verts.new(V(math.cos(a) * rr, math.sin(a) * rr, 0.10 + R2 * math.sin(b) * 0.8)))
            rg.append(row)
        for i in range(NA):
            for j in range(NB):
                tmp.faces.new((rg[i][j], rg[(i + 1) % NA][j], rg[(i + 1) % NA][(j + 1) % NB], rg[i][(j + 1) % NB]))
        bmesh.ops.transform(tmp, matrix=Matrix.Translation(p) @ Mf, verts=tmp.verts)
        me = bpy.data.meshes.new("t"); tmp.to_mesh(me); tmp.free(); bm_r.from_mesh(me); bpy.data.meshes.remove(me)
        # kapaklar: küre parçası; üst kapak alpha 2..100 derece, alt kapak -2..-80 (yatay eksen etrafında)
        for lo_, hi_, rot_open in ((3.0, 100.0, 72.0), (-80.0, -3.0, -58.0)):
            tmp = bmesh.new()
            NBETA, NALPHA = 14, 8
            grid = []
            for ia in range(NALPHA + 1):
                al = math.radians(lo_ + (hi_ - lo_) * ia / NALPHA)
                row = []
                for ib in range(NBETA + 1):
                    be = math.radians(-82 + 164 * ib / NBETA)
                    thick = lr * (1.0 + (0.06 if ia in ((0,) if lo_ > 0 else (NALPHA,)) else 0.0))   # kapak kenarı şişkin
                    row.append(V(math.sin(be) * thick, math.cos(be) * math.sin(al) * thick, math.cos(be) * math.cos(al) * thick))
                grid.append(row)
            vv = [[tmp.verts.new(c) for c in row] for row in grid]
            for ia in range(NALPHA):
                for ib in range(NBETA):
                    tmp.faces.new((vv[ia][ib], vv[ia][ib + 1], vv[ia + 1][ib + 1], vv[ia + 1][ib]))
            qo = Matrix.Rotation(math.radians(-rot_open), 3, 'X')   # açık: kapak yuvaya geri katlanır
            lid_open += [M @ (qo @ c) for row in grid for c in row]
            bmesh.ops.transform(tmp, matrix=M, verts=tmp.verts)
            me = bpy.data.meshes.new("t"); tmp.to_mesh(me); tmp.free(); bm_l.from_mesh(me); bpy.data.meshes.remove(me)
    eyes = obj_from_bm("Gedo_eyes", bm_e, [m_eye], col)
    uvl_ = eyes.data.uv_layers.new(name="UVMap")
    cens = [(p + n * 0.02, n) for p, n in EYE_PTS]
    for lp in eyes.data.loops:
        co_ = eyes.data.vertices[lp.vertex_index].co
        c_, n_ = min(cens, key=lambda cn: (cn[0] - co_).length)
        uvl_.data[lp.index].uv = (0.5, 0.5 + 0.5 * max(-1.0, min(1.0, (co_ - c_).dot(n_) / er)))
    lids = obj_from_bm("Gedo_eyelids", bm_l, [m_lid], col)
    rims = obj_from_bm("Gedo_eye_rims", bm_r, [m_lid], col)
    for o in (eyes, lids, rims):
        for p in o.data.polygons:
            p.use_smooth = True
    bmesh_fix_normals(lids); bmesh_fix_normals(rims)
    lids.shape_key_add(name="Basis")
    sk = lids.shape_key_add(name="eyes_open")
    for i, c in enumerate(lid_open):
        sk.data[i].co = c
    out += [(eyes, "head"), (lids, "head"), (rims, "head")]
    # --- gözleri gömme anahtarı: bağ takılıyken (eyes_hidden=1) göz küresi, kapak ve yuva halkası kafanın içine çekilir
    cens_h = [(p_.copy(), n_.copy()) for p_, n_ in EYE_PTS]
    for o_ in (eyes, lids, rims):
        if not o_.data.shape_keys:
            o_.shape_key_add(name="Basis")
        kh = o_.shape_key_add(name="eyes_hidden")
        for i_, v in enumerate(o_.data.vertices):
            c_, n_ = min(cens_h, key=lambda cn: (cn[0] - v.co).length)
            kh.data[i_].co = c_ + (v.co - c_) * 0.55 - n_ * 1.0     # küçülüp yuvanın dibine çekilir
    # --- göz bağı: kaynak (Demonic_Statue_of_the_Outer_Path, Statue_Summoned): kafanın ön-üstünü yatay saran tek, düz,
    #     yüzeye yapışık bant; ölçü: bant yüksekliği kafa boyunun ~%25'i, üst kenarı tepeden ~%12 aşağıda, hafif eğik.
    #     Burada 45.0-48.0 m (gömülü göz yuvalarının çukurlarını da örtmek için kaynaktan biraz yüksek), yüzeyden 4 cm dışarıda.
    # --- göz bağı (kullanıcının seçtiği sürüm, refs/gedo_band_user.png): kafayı üç tur saran, katmanlı, şerit dokulu sargı;
    #     her kat ayrı, eğik, kenarı kıvrık. Gözler gömülü olduğu için kafa yüzeyine (yumurta kafa) oturur.
    m_cloth = mat_tex("M_gedo_cloth", cloth_tex())
    nseg = 56
    LAYERS = ((45.7, 1.4, 3.0, 0.22), (46.7, 1.4, -4.0, 0.36), (47.55, 1.1, 2.0, 0.48))
    BAND_Z = []
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    for layer, (zc, hgt, tilt, off) in enumerate(LAYERS):
        rows = 6
        rad = []
        for r_ in range(rows + 1):
            tv = r_ / rows
            rr = []
            for k in range(nseg):
                a = 2 * math.pi * k / nseg
                dirv = V(math.sin(a), math.cos(a), 0)
                z = zc + (tv - 0.5) * hgt + math.sin(a) * math.radians(tilt) * 2.6
                p = drape_point(bvh, V(0, 1.2, z), dirv)
                rr.append((z, (p - V(0, 1.2, z)).length))
            rad.append(rr)
        # gömülü gözlerin yuva çukurlarına sarkmasın: komşu en büyüğü (gergin bez)
        sm = [[max(rad[rr_][(k + dk) % nseg][1] for rr_ in range(max(0, r_ - 1), min(rows, r_ + 1) + 1) for dk in (-2, -1, 0, 1, 2))
               for k in range(nseg)] for r_ in range(rows + 1)]
        grid = []
        for r_ in range(rows + 1):
            tv = r_ / rows
            rg = []
            for k in range(nseg):
                a = 2 * math.pi * k / nseg
                dirv = V(math.sin(a), math.cos(a), 0)
                z = rad[r_][k][0]
                edge = math.sin(math.pi * tv)
                crease = 0.07 * math.sin(a * 9 + layer * 1.7) * edge
                roll = 0.10 * (1 - edge) ** 4                          # kenar kıvrımı kalın
                rg.append(bm.verts.new(V(0, 1.2, z) + dirv * (sm[r_][k] + off + 0.08 * edge + crease + roll)))
            grid.append(rg)
        BAND_Z.append((zc, hgt, tilt))
        for r_ in range(rows):
            for k in range(nseg):
                f = bm.faces.new((grid[r_][k], grid[r_][(k + 1) % nseg], grid[r_ + 1][(k + 1) % nseg], grid[r_ + 1][k]))
                for lp, uv in zip(f.loops, ((k / nseg * 6, r_ / rows), ((k + 1) / nseg * 6, r_ / rows), ((k + 1) / nseg * 6, (r_ + 1) / rows), (k / nseg * 6, (r_ + 1) / rows))):
                    lp[uvl].uv = uv
    bm.normal_update()
    for f in bm.faces:
        c_ = f.calc_center_median()
        if f.normal.dot(V(c_.x, c_.y - 1.2, 0)) < 0:
            f.normal_flip()
    bf = obj_from_bm("Gedo_blindfold", bm, [m_cloth], col)
    sm_ = bf.modifiers.new("s", 'SOLIDIFY'); sm_.thickness = 0.16; sm_.offset = 1.0
    apply_mods(bf)

    def zb_of(a):
        return min(zc + -0.5 * hgt + math.sin(a) * math.radians(tilt) * 2.6 for zc, hgt, tilt in BAND_Z)

    def zt_of(a):
        return max(zc + 0.5 * hgt + math.sin(a) * math.radians(tilt) * 2.6 for zc, hgt, tilt in BAND_Z)
    for p in bf.data.polygons:
        p.use_smooth = True
    # ölçüm (eyes_hidden = 1): her göz/kapak/halka köşesi için kafa ekseninden ışın; köşe bandın iç yüzünün ya da
    # kafa yüzeyinin içinde mi (işaretli uzaklık, + = içeride)
    bvb = BVHTree.FromPolygons([v.co for v in bf.data.vertices], [pl.vertices for pl in bf.data.polygons])
    res_ = {}
    for oname, o_ in (("goz", eyes), ("kapak", lids), ("halka", rims)):
        kd = o_.data.shape_keys.key_blocks["eyes_hidden"].data
        dmin, neg, n_, under_band = 9.0, 0, 0, 0
        for v in kd:
            org = V(0, 1.2, v.co.z)
            d = v.co - org; d.z = 0
            r = d.length
            if r < 1e-4:
                continue
            n_ += 1
            hb_ = bvb.ray_cast(org, d / r, 8.0)
            hs_ = bvh.ray_cast(org, d / r, 8.0)
            cands = []
            if hb_[0] is not None:
                cands.append(hb_[3] - r)
                if hb_[3] - r > 0:
                    under_band += 1
            if hs_[0] is not None:
                cands.append(hs_[3] - r)
            sd = max(cands) if cands else -9.0
            dmin = min(dmin, sd)
            if sd < 0:
                neg += 1
        res_[oname] = (n_, round(dmin, 3), neg, under_band)
    with open(os.path.join(TMP, "blindfold_check.txt"), "w", encoding="utf8") as fh:
        fh.write("bag takili (gozler gomulu, eyes_hidden=1)\n")
        for k_, (n_, dmin, neg, ub) in res_.items():
            fh.write("%s: %d kose, en yakin %.3f m, disarida %d, bant altinda %d\n" % (k_, n_, dmin, neg, ub))
        fh.write("bant: 3 kat sargi (z %.2f-%.2f m), kafa yuzeyinden 22/36/48 cm + 16 cm kalinlik\n" % (zb_of(0), zt_of(0)))
        # göz yuvası çukurlarının kenarı (0.58 m halka) bandın z aralığında mı
        out_s, n_s = 0, 0
        for p_, n_ in EYE_PTS:
            up_ = (V(0, 0, 1) - n_ * n_.z).normalized(); sd_ = up_.cross(n_).normalized()
            for k in range(24):
                t_ = 2 * math.pi * k / 24
                q = p_ + (up_ * math.cos(t_) + sd_ * math.sin(t_)) * 0.58
                a_ = math.atan2(q.x, q.y - 1.2)
                n_s += 1
                if not (zb_of(a_) <= q.z <= zt_of(a_)):
                    out_s += 1
                    print("SOCK_OUT", round(q.z, 2), round(math.degrees(a_)), round(zb_of(a_), 2))
        fh.write("yuva cukuru kenari: %d nokta, bant disinda %d\n" % (n_s, out_s))
    print("BF_CHECK", res_)
    out.append((bf, "head"))
    # --- kelepçeler (bilek + ayak bileği), dikey parçalı kalın halka
    def cuff(name, c, axis, r, h, bname):
        bm = bmesh.new()
        q = V(0, 0, 1).rotation_difference(axis)
        seg = 20
        ro, ri = r + 0.38, r + 0.02
        vs = []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            bulge = 0.0 if k % 2 == 0 else 0.06
            for rr, zz in ((ri, -h / 2), (ro + bulge, -h / 2 + 0.1), (ro + bulge, h / 2 - 0.1), (ri, h / 2)):
                vs.append(bm.verts.new(c + q @ V(math.cos(a) * rr, math.sin(a) * rr, zz)))
        for k in range(seg):
            k2 = (k + 1) % seg
            for j in range(4):
                j2 = (j + 1) % 4
                bm.faces.new((vs[k * 4 + j], vs[k2 * 4 + j], vs[k2 * 4 + j2], vs[k * 4 + j2]))
        bm.normal_update()
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return obj_from_bm(name, bm, [m_iron], col)
    for s in ("R", "L"):
        a, b_ = bone["forearm." + s][1], bone["forearm." + s][2]
        d = (b_ - a).normalized()
        out.append((cuff("Gedo_cuff_wrist." + s, b_ - d * 0.9, d, 1.08, 1.8, "forearm." + s), "forearm." + s))
        a, b_ = bone["shin." + s][1], bone["shin." + s][2]
        d = (b_ - a).normalized()
        out.append((cuff("Gedo_cuff_ankle." + s, b_ - d * 0.7, d, 1.25, 1.6, "shin." + s), "shin." + s))
    # --- kopuk zincirler: kelepçe yanındaki köprü halkasından sarkar, yuvarlak kesitli oval halkalar, 3 kemik x 2 halka
    def link_ring(bm, c, ax_long, ax_side, L_, W_, rr):
        nrm = ax_long.cross(ax_side).normalized()
        NA, NB = 18, 8
        rg = []
        for i in range(NA):
            a = 2 * math.pi * i / NA
            ca, sa = math.cos(a), math.sin(a)
            # stadyum biçimi: düz kenarlı oval
            pc = c + ax_long * (ca * L_ * 0.5) + ax_side * (sa * W_ * 0.5)
            tg = (ax_long * (-sa * L_) + ax_side * (ca * W_)).normalized()
            out_ = tg.cross(nrm).normalized()
            rg.append([bm.verts.new(pc + out_ * (math.cos(2 * math.pi * j / NB) * rr) + nrm * (math.sin(2 * math.pi * j / NB) * rr)) for j in range(NB)])
        for i in range(NA):
            for j in range(NB):
                bm.faces.new((rg[i][j], rg[(i + 1) % NA][j], rg[(i + 1) % NA][(j + 1) % NB], rg[i][(j + 1) % NB]))
    for s, sx in (("R", 1), ("L", -1)):
        names = ["chain_wrist.%s_%d" % (s, k) for k in (1, 2, 3)]
        # köprü (U) halka: ön kola sabit
        bm = bmesh.new()
        a0 = bone[names[0]][1]
        link_ring(bm, a0 + V(0, 0, 0.1), V(0, 0, 1), V(0, 1, 0), 0.75, 0.55, 0.12)
        o = obj_from_bm("Gedo_chain_staple." + s, bm, [m_iron], col)
        out.append((o, "forearm." + s))
        for k, nm in enumerate(names):
            h, t = bone[nm][1], bone[nm][2]
            d = (t - h).normalized()
            for li in range(2):
                bm = bmesh.new()
                c = h + d * (0.33 + 0.62 * li) * (t - h).length
                side = V(0, 1, 0) if (k * 2 + li) % 2 == 0 else V(1, 0, 0)
                link_ring(bm, c, d, side, 0.78, 0.46, 0.1)
                o = obj_from_bm("Gedo_chain.%s_%d%d" % (s, k, li), bm, [m_iron], col)
                out.append((o, nm))
    # --- kafa yanı küpeler: iki telli burgulu ip (2 kemik) + torna metal çubuk (bağlantı halkası, bilezikler, uç topuzu)
    m_w = mat_flat("M_gedo_weight", (0.66, 0.66, 0.70), 0.6)
    m_cord = mat_flat("M_gedo_cord", (0.58, 0.57, 0.60), 0.9)
    for s in ("R", "L"):
        for k in (1, 2):
            nm = "ear.%s_%d" % (s, k)
            h, t = bone[nm][1], bone[nm][2]
            d = (t - h); ln = d.length; d.normalize()
            sd = V(1, 0, 0) if abs(d.x) < 0.9 else V(0, 1, 0)
            u1 = d.cross(sd).normalized(); u2 = d.cross(u1).normalized()
            bm = bmesh.new()
            for strand in (0, 1):
                pts = []
                for i in range(25):
                    tt = i / 24
                    ang = tt * ln / 0.42 * 2 * math.pi + strand * math.pi
                    pts.append(h + d * (tt * ln) + u1 * (math.cos(ang) * 0.1) + u2 * (math.sin(ang) * 0.1))
                sb = tube("x", pts, [(0.1, 0.1)] * len(pts), ref=u1, ring=8, sub=1, cap0=0.5, cap1=0.5, ret_bm=True)
                me = bpy.data.meshes.new("t"); sb.to_mesh(me); sb.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
            o = obj_from_bm("Gedo_cord.%s_%d" % (s, k), bm, [m_cord], col)
            out.append((o, nm))
        nm = "ear.%s_3" % s
        h, t = bone[nm][1], bone[nm][2]
        d = (t - h); ln = d.length; d.normalize()
        # torna profili (eksen boyunca mesafe, yarıçap) - Statue_eating_tools'taki çubuk: üstte halka + topuz, iki bilezik, gövde, alt bilezik + uç
        prof = [(0.0, 0.05), (0.06, 0.16), (0.16, 0.18), (0.2, 0.24), (0.24, 0.36), (0.36, 0.36), (0.4, 0.3), (0.46, 0.31),
                (ln * 0.55, 0.30), (ln - 0.62, 0.29), (ln - 0.58, 0.36), (ln - 0.44, 0.36), (ln - 0.40, 0.22), (ln - 0.22, 0.2),
                (ln - 0.18, 0.28), (ln - 0.08, 0.28), (ln - 0.04, 0.16), (ln, 0.04)]
        sd = V(1, 0, 0) if abs(d.x) < 0.9 else V(0, 1, 0)
        u1 = d.cross(sd).normalized(); u2 = d.cross(u1).normalized()
        bm = bmesh.new()
        NS = 16
        rings = [[bm.verts.new(h + d * z + u1 * (math.cos(2 * math.pi * j / NS) * r) + u2 * (math.sin(2 * math.pi * j / NS) * r)) for j in range(NS)] for z, r in prof]
        for i in range(len(rings) - 1):
            for j in range(NS):
                bm.faces.new((rings[i][j], rings[i][(j + 1) % NS], rings[i + 1][(j + 1) % NS], rings[i + 1][j]))
        top = bm.verts.new(h - d * 0.01); bot = bm.verts.new(h + d * (ln + 0.01))
        for j in range(NS):
            bm.faces.new((rings[0][(j + 1) % NS], rings[0][j], top))
            bm.faces.new((rings[-1][j], rings[-1][(j + 1) % NS], bot))
        o = obj_from_bm("Gedo_weight." + s, bm, [m_w], col)
        bmesh_fix_normals(o)
        out.append((o, nm))
        # ip ile çubuk arası bağlantı halkası
        bm = bmesh.new()
        link_ring(bm, h - d * 0.05, d, u1, 0.38, 0.3, 0.06)
        out.append((obj_from_bm("Gedo_weight_ring." + s, bm, [m_w], col), nm))
    # --- ağız içi: dil (3 kemik, çeneye bağlı)
    m_tongue = mat_tex("M_gedo_tongue", tongue_tex(), glow=0.35)
    tp = [bone["tongue_1"][1], bone["tongue_2"][1], bone["tongue_3"][1], bone["tongue_3"][2]]
    bm = tube("x", tp, [(0.9, 0.4), (0.92, 0.38), (0.8, 0.33), (0.5, 0.25)], ref=V(1, 0, 0), ring=20, sub=4, cap0=0.4, cap1=0.9, ret_bm=True)
    uvl = bm.loops.layers.uv.active
    for f in bm.faces:
        for lp in f.loops:
            c = lp.vert.co
            lp[uvl].uv = (0.5 + 0.5 * max(-1, min(1, c.x / 0.95)), 0.5)
    # dilin orta oluğu: üst orta köşeleri biraz bastır
    for v in bm.verts:
        if v.co.z > tp[1].z - 0.05 and abs(v.co.x) < 0.25:
            v.co.z -= 0.12 * (1 - abs(v.co.x) / 0.25)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    tg = obj_from_bm("Gedo_tongue", bm, [m_tongue], col)
    for p in tg.data.polygons:
        p.use_smooth = True
    out.append((tg, ["SEG", ["tongue_1", "tongue_2", "tongue_3"]]))
    # tek tek nesneleri gruplara birleştir (az çizim çağrısı): zincir/ip/ağırlık -> Gedo_props
    return merge_groups(out, col)


def merge_groups(items, col):
    """Aynı malzemeli küçük parçaları tek nesnede topla; kemik bilgisi köşe grubunda kalır."""
    groups = {"Gedo_teeth": [], "Gedo_props": []}
    keep = []
    for o, bn in items:
        if o.name.startswith("Gedo_teeth"):
            groups["Gedo_teeth"].append((o, bn))
        elif o.name.startswith(("Gedo_chain", "Gedo_cord", "Gedo_weight", "Gedo_cuff")):
            groups["Gedo_props"].append((o, bn))
        else:
            keep.append((o, bn))
    res = list(keep)
    for gname, lst in groups.items():
        if not lst:
            continue
        bm = bmesh.new()
        mats = []
        vg_assign = []   # (başlangıç, son, kemik)
        for o, bn in lst:
            n0 = len(bm.verts)
            me = o.data
            mi_off = len(mats)
            for m in me.materials:
                if m not in mats:
                    mats.append(m)
            tmp = me.copy()
            for p in tmp.polygons:
                p.material_index = mats.index(me.materials[p.material_index])
            bm.from_mesh(tmp)
            bpy.data.meshes.remove(tmp)
            vg_assign.append((n0, len(bm.verts), bn))
            bpy.data.objects.remove(o)
        no = obj_from_bm(gname, bm, mats, col)
        for p in no.data.polygons:
            p.use_smooth = True
        res.append((no, vg_assign))
    return res


def drape_point(bvh, c, dirv):
    """Kafa merkezinden dışa ışın: ilk yüzeyden sonra 0.9 m içindeki en dış yüzey (göz / kapak tümseği) = bezin oturduğu yer."""
    hit = bvh.ray_cast(c, dirv, 6.0)
    if hit[0] is None:
        return c + dirv * 2.6
    p = hit[0]
    far = p
    while True:
        h2 = bvh.ray_cast(p + dirv * 0.01, dirv, 0.9 - (p - hit[0]).length)
        if h2[0] is None:
            break
        p = h2[0]; far = p
    return far


def apply_mods(o):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear()
    old = o.data; o.data = me; bpy.data.meshes.remove(old)


def bmesh_fix_normals(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free()


def _save_img(name, W, Hh, fn):
    p = os.path.join(TMP, "tex", name + ".png")
    img = bpy.data.images.new(name, W, Hh, alpha=False)
    px = []
    for y in range(Hh):
        for x in range(W):
            c = fn(x / (W - 1), y / (Hh - 1))
            px += [lin(c[0]), lin(c[1]), lin(c[2]), 1.0]
    img.pixels = px
    img.filepath_raw = p; img.file_format = 'PNG'; img.save()
    return p


def mouth_tex():
    """Ağız içi (u = kesit açısı, v = derinlik): koyu kırmızı-mor 3 ton, üstte damak sırtları, boğaza doğru kararır."""
    def f(u, v):
        top = 0.08 < u < 0.42                       # damak (üst)
        c = (0.48, 0.20, 0.26) if v < 0.4 else ((0.34, 0.13, 0.19) if v < 0.75 else (0.18, 0.07, 0.11))
        if top and v < 0.75 and (v * 9.0) % 1.0 < 0.28:
            c = tuple(min(1, x * 1.35) for x in c)  # damak sırtı açık bant
        if 0.6 < u < 0.9 and v < 0.6:
            c = tuple(x * 0.85 for x in c)          # ağız tabanı biraz koyu (dil gölgesi)
        return c
    return _save_img("gedo_mouth_in", 64, 128, f)


def tongue_tex():
    def f(u, v):
        if abs(u - 0.5) < 0.05:
            return (0.32, 0.12, 0.17)               # orta oluk
        return (0.58, 0.26, 0.32) if abs(u - 0.5) < 0.32 else (0.45, 0.19, 0.25)
    return _save_img("gedo_tongue", 64, 8, f)


def cloth_tex():
    """Bez: açık taban + kırışık gölge bantları + kenar çizgisi (u çevre, v en)."""
    def f(u, v):
        if v < 0.07 or v > 0.93:
            return (0.62, 0.61, 0.60)
        if (u * 5.0 + 0.3 * math.sin(v * 6.0)) % 1.0 < 0.1:
            return (0.79, 0.78, 0.76)
        if abs(v - 0.5) < 0.03 and (u * 3) % 1.0 < 0.6:
            return (0.76, 0.75, 0.73)
        return (0.90, 0.89, 0.86)
    return _save_img("gedo_cloth", 128, 32, f)


def band_tex():
    """Bant: düz açık gri bez (kaynak), önde 3 çapraz yumuşak kıvrım gölgesi + alt kenarda ince gölge. u = çevre açısı 0..1 (0 = ön), v = en."""
    folds_ = ((-0.5, 0.42, 0.35), (0.08, 0.6, 0.0), (0.55, 0.40, -0.35))   # (açı, v, eğim): kısa, kesişmeyen gerilme çizgileri

    def f(u, v):
        a = (u * 2 * math.pi + math.pi) % (2 * math.pi) - math.pi
        if v < 0.06:
            return (0.70, 0.70, 0.70)
        for ac, v0, sl in folds_:
            da = a - ac
            if abs(da) < 0.3 and abs(v - (v0 + da * sl)) < 0.03 * math.cos(da / 0.3 * math.pi / 2) + 0.004:
                return (0.72, 0.72, 0.72)
        if v < 0.22:
            return (0.80, 0.80, 0.79)
        return (0.87, 0.87, 0.86)
    return _save_img("gedo_band", 512, 64, f)


def rinnegan_tex():
    """Rinnegan: lavanta zemin, eş merkezli koyu halkalar, küçük göz bebeği. v=1 bakış kutbu."""
    p = os.path.join(TMP, "tex", "gedo_rinnegan.png")
    W, Hh = 8, 256
    img = bpy.data.images.new("rinn", W, Hh, alpha=False)
    px = []
    base = [lin(c) for c in (0.90, 0.88, 0.96)]
    ring = [lin(c) for c in (0.40, 0.36, 0.50)]
    for y in range(Hh):
        v = y / (Hh - 1)
        c = base
        if v > 0.965:
            c = ring
        for rv in (0.905, 0.84, 0.775, 0.71):
            if abs(v - rv) < 0.018:
                c = ring
        for x in range(W):
            px += [c[0], c[1], c[2], 1.0]
    img.pixels = px
    img.filepath_raw = p; img.file_format = 'PNG'; img.save()
    return p


# ====================================================================== iskelet + deri
def build_armature(bdef, col):
    ad = bpy.data.armatures.new("Gedo_rig")
    arm = bpy.data.objects.new("Gedo_rig", ad)
    col.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    for o in bpy.context.view_layer.objects:
        o.select_set(o == arm)
    bpy.ops.object.mode_set(mode='EDIT')
    for n, h, t, p in bdef:
        eb = ad.edit_bones.new(n)
        eb.head = h; eb.tail = t; eb.roll = 0
        if p:
            eb.parent = ad.edit_bones[p]
            eb.use_connect = False
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'
    return arm


def seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
    return (p - (a + ab * t)).length


def skin_body(body, arm, parts, bdef):
    bone = {b[0]: b for b in bdef}
    bvhs = []
    for o, bones in parts:
        bvhs.append((BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons]), bones))
    vg = {}
    for n, *_ in bdef:
        vg[n] = body.vertex_groups.new(name=n)
    mc_z = MZ
    for v in body.data.vertices:
        p = v.co
        ds = []
        for bv, bones in bvhs:
            r = bv.find_nearest(p, 6.0)
            if r[0] is not None:
                ds.append((r[3], bones))
        if not ds:
            continue
        dmin = min(d for d, _ in ds)
        acc = {}
        for d, bones in ds:
            if d - dmin > 1.4:
                continue
            wp = math.exp(-(d - dmin) / 0.32)
            if len(bones) == 1:
                sub = {bones[0]: 1.0}
            else:
                bd = [(seg_dist(p, bone[b][1], bone[b][2]), b) for b in bones]
                bmn = min(x for x, _ in bd)
                sub = {b: math.exp(-(x - bmn) / 1.6) for x, b in bd}
                s_ = sum(sub.values()); sub = {k: w / s_ for k, w in sub.items()}
            for b, w in sub.items():
                acc[b] = acc.get(b, 0.0) + wp * w
        # ağız çevresi boyun ağırlığı almaz: kafaya geçer (sonra çene payı ayrılır)
        if p.z > 39.6 and p.y > 0.5 and "neck" in acc:
            acc["head"] = acc.get("head", 0.0) + acc.pop("neck")
        # çene: kafa ağırlığının ağız altı + önündeki payı
        if "head" in acc:
            fz = min(1.0, max(0.0, (mc_z + 0.35 - p.z) / 0.7))      # ağız parçalarıyla aynı bölme
            fy = min(1.0, max(0.0, (p.y + 0.6) / 1.2))
            fz2 = min(1.0, max(0.0, (p.z - 39.4) / 0.7))   # boyun altına inme
            j = fz * fy * fz2
            if j > 0:
                acc["jaw"] = acc.get("jaw", 0.0) + acc["head"] * j
                acc["head"] *= (1 - j)
        top = sorted(acc.items(), key=lambda x: -x[1])[:4]
        s_ = sum(w for _, w in top)
        for b, w in top:
            if w / s_ > 0.01:
                vg[b].add([v.index], w / s_, 'REPLACE')
    md = body.modifiers.new("Armature", 'ARMATURE'); md.object = arm
    body.parent = arm


def skin_rigid(o, arm, bone_name):
    if bone_name == "MOUTH_SPLIT":
        gh = o.vertex_groups.new(name="head"); gj = o.vertex_groups.new(name="jaw")
        for v in o.data.vertices:
            t = min(1.0, max(0.0, (MZ + 0.35 - v.co.z) / 0.7))
            if t < 1:
                gh.add([v.index], 1 - t, 'REPLACE')
            if t > 0:
                gj.add([v.index], t, 'REPLACE')
    elif isinstance(bone_name, list) and bone_name and bone_name[0] == "SEG":
        bl = [(n, arm.data.bones[n].head_local, arm.data.bones[n].tail_local) for n in bone_name[1]]
        gs = {n: o.vertex_groups.new(name=n) for n, _, _ in bl}
        for v in o.data.vertices:
            ds = [(seg_dist(v.co, a, b), n) for n, a, b in bl]
            dm = min(d for d, _ in ds)
            ws = {n: math.exp(-(d - dm) / 0.25) for d, n in ds}
            sm = sum(ws.values())
            for n, w in ws.items():
                if w / sm > 0.02:
                    gs[n].add([v.index], w / sm, 'REPLACE')
    elif isinstance(bone_name, list):
        for n0, n1, bn in bone_name:
            g = o.vertex_groups.get(bn) or o.vertex_groups.new(name=bn)
            g.add(list(range(n0, n1)), 1.0, 'REPLACE')
    else:
        g = o.vertex_groups.new(name=bone_name)
        g.add([v.index for v in o.data.vertices], 1.0, 'REPLACE')
    md = o.modifiers.new("Armature", 'ARMATURE'); md.object = arm
    o.parent = arm


# ====================================================================== animasyon (kendi FK/IK'mız, açılar iskelet ekseninde)
class Rig:
    def __init__(self, arm, bdef):
        self.arm = arm
        self.order = [b[0] for b in bdef]
        self.par = {b[0]: b[3] for b in bdef}
        self.rest = {b.name: b.matrix_local.copy() for b in arm.data.bones}
        self.head = {b[0]: b[1].copy() for b in bdef}
        self.dir0 = {b[0]: (b[2] - b[1]).normalized() for b in bdef}
        self.len = {b[0]: (b[2] - b[1]).length for b in bdef}
        self.clamps = 0

    def fk(self, R, Tr):
        M = {}
        for b in self.order:
            p = self.par[b]
            Ap = M[p] @ self.rest[p].inverted() if p else Matrix.Identity(4)
            h = self.head[b]
            r = R.get(b, Quaternion()).to_matrix().to_4x4()
            M[b] = Matrix.Translation(Tr.get(b, V(0, 0, 0))) @ Ap @ Matrix.Translation(h) @ r @ Matrix.Translation(-h) @ self.rest[b]
        return M

    def acc(self, M, b):
        return (M[b] @ self.rest[b].inverted()).to_quaternion()

    def aim(self, R, Tr, b, target_dir):
        M = self.fk(R, Tr)
        p = self.par[b]
        Qp = self.acc(M, p)
        cur = Qp @ self.dir0[b]
        R[b] = Qp.inverted() @ cur.rotation_difference(target_dir.normalized()) @ Qp

    def orient(self, R, Tr, b, Qt):
        M = self.fk(R, Tr)
        Qp = self.acc(M, self.par[b])
        R[b] = Qp.inverted() @ Qt

    def ik2(self, R, Tr, b1, b2, target, pole):
        M = self.fk(R, Tr)
        Hh = M[b1].translation.copy()
        l1, l2 = self.len[b1], self.len[b2]
        dv = target - Hh
        d = dv.length
        if d > (l1 + l2) * 0.999:
            d = (l1 + l2) * 0.999; self.clamps += 1
        u = dv.normalized()
        a = (l1 * l1 + d * d - l2 * l2) / (2 * d)
        hh = math.sqrt(max(l1 * l1 - a * a, 0.0))
        pv = (pole - pole.dot(u) * u).normalized()
        K = Hh + u * a + pv * hh
        self.aim(R, Tr, b1, K - Hh)
        self.aim(R, Tr, b2, (Hh + u * d) - K)

    def key(self, R, Tr, frame):
        M = self.fk(R, Tr)
        for b in self.order:
            pb = self.arm.pose.bones[b]
            p = self.par[b]
            if p:
                basis = (M[p] @ self.rest[p].inverted() @ self.rest[b]).inverted() @ M[b]
            else:
                basis = self.rest[b].inverted() @ M[b]
            pb.rotation_quaternion = basis.to_quaternion()
            pb.location = basis.to_translation()
            pb.keyframe_insert("rotation_quaternion", frame=frame)
            pb.keyframe_insert("location", frame=frame)
        return M


def qx(d):
    return Quaternion((1, 0, 0), math.radians(d))


def qy(d):
    return Quaternion((0, 1, 0), math.radians(d))


def qz(d):
    return Quaternion((0, 0, 1), math.radians(d))


def ss(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def base_pose(o):
    """Kaynaktaki duruş: öne kambur gövde, öne uzanan kafa, aşağı-öne sarkan uzun kollar, kıvrık parmaklar.
    o: ayar sözlüğü (lean, head, arm_fwd_R/L, arm_out, elbow, curl, jaw, breathe)."""
    R = {}
    lean = o.get("lean", 0.0)
    R["hips"] = qx(-12 - lean * 0.2) @ qz(o.get("yaw", 0.0)) @ qy(o.get("roll", 0.0))
    R["spine1"] = qx(-12 - lean * 0.3 + o.get("breathe", 0) * 0.5) @ qz(-o.get("yaw", 0.0) * 0.5)
    R["spine2"] = qx(-10 - lean * 0.3 + o.get("breathe", 0)) @ qz(-o.get("yaw", 0.0) * 0.4) @ qy(-o.get("roll", 0.0) * 0.6)
    R["chest"] = qx(-6 - lean * 0.2 + o.get("breathe", 0)) @ qz(-o.get("yaw", 0.0) * 0.3)
    R["neck"] = qx(16 + o.get("neck", 0.0) + lean * 0.35)
    R["head"] = qx(6 + o.get("head", 0.0) + lean * 0.25) @ qz(o.get("head_yaw", 0.0))
    R["jaw"] = qx(-o.get("jaw", 4.0))
    for s, sx in (("R", 1), ("L", -1)):
        fwd = o.get("arm_fwd_" + s, 22.0)
        out = o.get("arm_out", 4.0)
        R["clavicle." + s] = qy(-sx * o.get("shrug", 0.0)) @ qx(o.get("clav_fwd", 4.0))
        R["upper_arm." + s] = qx(fwd) @ qy(sx * -out) @ qz(sx * 8)
        R["forearm." + s] = qx(o.get("elbow_" + s, o.get("elbow", 18.0)))
        R["hand." + s] = qx(o.get("wrist", 10.0)) @ qy(sx * 6)
        c = o.get("curl", 22.0)
        for i in range(1, 5):
            R["finger%d_1.%s" % (i, s)] = qy(sx * c * 0.9) @ qx((i - 2.5) * -3)
            R["finger%d_2.%s" % (i, s)] = qy(sx * c * 1.1)
        R["thumb_1." + s] = qy(sx * c * 0.4)
        R["thumb_2." + s] = qy(sx * c * 0.5)
        R["toe." + s] = qx(o.get("toe_" + s, 0.0))
    return R


def place_legs(rig, R, Tr, feet, pitch=None, roll_out=0.0):
    """feet: {'R': ayak bileği hedefi, 'L': ...}. Diz öne-dışa bakar. Ayak tabanı düz (ya da pitch)."""
    pitch = pitch or {}
    for s, sx in (("R", 1), ("L", -1)):
        rig.ik2(R, Tr, "thigh." + s, "shin." + s, feet[s], V(sx * 0.25, 1, 0))
        rig.orient(R, Tr, "foot." + s, qx(pitch.get(s, 0.0)) @ qz(sx * -roll_out))


def place_hand(rig, R, Tr, s, target, pole, Qhand):
    rig.ik2(R, Tr, "upper_arm." + s, "forearm." + s, target, pole)
    rig.orient(R, Tr, "hand." + s, Qhand)


CHAINS = [["chain_wrist.%s_%d" % (s, k) for k in (1, 2, 3)] for s in ("R", "L")] + \
         [["ear.%s_%d" % (s, k) for k in (1, 2, 3)] for s in ("R", "L")]


def sim_and_key(rig, frames, loop):
    """İkincil hareket: zincir ve küpe kemikleri verlet sarkacı (yerçekimi + sönüm + gecikme).
    Döngü aksiyonlarında 3 tur ısınır, son tur kaydedilir (dikişsiz döngü)."""
    dt = 1.0 / FPS
    SUB = 4
    g = V(0, 0, -9.8) * (dt / SUB) ** 2
    damp = 0.975
    state = None
    passes = 3 if loop else 1
    for ps in range(passes):
        for f, (R, Tr) in enumerate(frames):
            M = rig.fk(R, Tr)
            if state is None:
                state = []
                for ch in CHAINS:
                    a = M[ch[0]].translation.copy()
                    pts = [a]
                    for nm in ch:
                        pts.append(pts[-1] + V(0, 0, -rig.len[nm]))
                    state.append([pts, [q.copy() for q in pts]])
            for ci, ch in enumerate(CHAINS):
                pts, prv = state[ci]
                a_new = M[ch[0]].translation.copy()
                a_old = pts[0].copy()
                for sb in range(SUB):
                    pts[0] = a_old.lerp(a_new, (sb + 1) / SUB)
                    for i in range(1, len(pts)):
                        v = (pts[i] - prv[i]) * damp
                        prv[i] = pts[i].copy()
                        pts[i] = pts[i] + v + g
                    for it in range(6):
                        for i in range(1, len(pts)):
                            L_ = rig.len[ch[i - 1]]
                            d = pts[i] - pts[i - 1]
                            if d.length > 1e-6:
                                pts[i] = pts[i - 1] + d.normalized() * L_
                prv[0] = pts[0].copy()
            if ps == passes - 1:
                for ci, ch in enumerate(CHAINS):
                    pts = state[ci][0]
                    for i, nm in enumerate(ch):
                        rig.aim(R, Tr, nm, pts[i + 1] - pts[i])
                rig.key(R, Tr, f)


def chain_hang(rig, R, Tr, prev_dirs, lag=0.82):
    """Zincir / ip kemikleri: yerçekimine sarkar, önceki kareye göre gecikir (ikincil hareket)."""
    out = {}
    for s in ("R", "L"):
        for nm in ("chain_wrist.%s_1" % s, "chain_wrist.%s_2" % s, "ear.%s_1" % s, "ear.%s_2" % s):
            M = rig.fk(R, Tr)
            anchor = M[nm].translation.copy()
            want = V(0, 0, -1)
            if prev_dirs and nm in prev_dirs:
                pv, pa = prev_dirs[nm]
                # önceki ucun dünyadaki yeri kayan çapadan geride kalır
                tip_prev = pa + pv * rig.len[nm]
                d = (tip_prev - anchor).normalized()
                want = (d * lag + V(0, 0, -1) * (1 - lag)).normalized()
            rig.aim(R, Tr, nm, want)
            out[nm] = (want, anchor)
    return out


STAND_FEET_X = 4.2
ANKLE_Z = 2.4


def stand_feet(dy=0.3):
    return {"R": V(STAND_FEET_X, dy, ANKLE_Z), "L": V(-STAND_FEET_X, dy, ANKLE_Z)}


def new_action(arm, name, nframes):
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    arm.animation_data_create()
    arm.animation_data.action = act
    bpy.context.scene.frame_start = 0
    bpy.context.scene.frame_end = nframes
    return act


def finish_action(arm, act, cyclic=False):
    for fc in act.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    tr = arm.animation_data.nla_tracks.new()
    tr.name = act.name
    st = tr.strips.new(act.name, 0, act)
    tr.mute = True
    arm.animation_data.action = None


def make_actions(arm, bdef):
    rig = Rig(arm, bdef)
    bpy.context.scene.render.fps = FPS
    report = {}
    # ---------------- idle (4 sn döngü: ağır nefes, ağırlık aktarımı)
    n = 120
    act = new_action(arm, "idle", n)
    prev = None
    frames = []
    for f in range(n + 1):
        t = f / n
        br = math.sin(2 * math.pi * t)
        sw = math.sin(2 * math.pi * t + 0.6)
        o = {"breathe": 2.2 * br, "jaw": 5 + 2.0 * (0.5 + 0.5 * br), "arm_fwd_R": 22 + 2.0 * sw, "arm_fwd_L": 22 - 2.0 * sw,
             "head": -1.5 * br, "roll": 1.2 * math.sin(2 * math.pi * t), "shrug": 1.5 * br}
        R = base_pose(o)
        Tr = {"hips": V(0.35 * math.sin(2 * math.pi * t), 0.0, -1.7 - 0.25 * (0.5 + 0.5 * br))}
        place_legs(rig, R, Tr, stand_feet())
        frames.append((R, Tr))
    sim_and_key(rig, frames, True)
    finish_action(arm, act, True)
    # ---------------- walk (ağır yürüme döngüsü, yerinde; basan ayak geriye sabit hızla kayar = oyunda ileri hız)
    n = 96          # 3.2 sn
    T_ = n / FPS
    stance = 0.56
    a_half = 5.6    # basan ayak +a'dan -a'ya
    speed = 2 * a_half / (stance * T_)
    report["walk_speed_mps"] = round(speed, 3)
    act = new_action(arm, "walk", n)
    prev = None
    frames = []
    slip = 0.0
    for f in range(n + 1):
        t = f / n
        feet = {}; pitch = {}
        for s, off in (("L", 0.0), ("R", 0.5)):
            p = (t - off) % 1.0
            sx = 1 if s == "R" else -1
            if p < stance:
                k = p / stance
                y = a_half - 2 * a_half * k
                z = ANKLE_Z
                pt = 0.0
            else:
                k = (p - stance) / (1 - stance)
                e = ss(k)
                y = -a_half + 2 * a_half * e
                z = ANKLE_Z + 3.0 * math.sin(math.pi * k) ** 0.85
                pt = -24 * math.sin(math.pi * min(1, k * 1.6)) if k < 0.6 else 10 * math.sin(math.pi * (k - 0.6) / 0.4)
            feet[s] = V(sx * STAND_FEET_X, y, z)
            pitch[s] = pt
        # temas anında çöküş (iki temas: t=0 ve 0.5), ağırlık basan ayağa
        pk = max((0.5 + 0.5 * math.cos(4 * math.pi * (t - 0.06))) ** 5, 0)
        hip_z = -1.9 - 1.1 * pk
        hip_x = -0.9 * math.cos(2 * math.pi * (t - 0.25))
        o = {"lean": 4 + 3 * pk, "yaw": 5 * math.cos(2 * math.pi * t), "roll": 3 * math.cos(2 * math.pi * (t - 0.25)),
             "arm_fwd_R": 22 + 15 * math.cos(2 * math.pi * (t - 0.08)), "arm_fwd_L": 22 - 15 * math.cos(2 * math.pi * (t - 0.08)),
             "elbow_R": 18 + 8 * max(0, math.cos(2 * math.pi * (t - 0.08))), "elbow_L": 18 + 8 * max(0, -math.cos(2 * math.pi * (t - 0.08))),
             "head": -3 * pk, "jaw": 6 + 4 * pk, "neck": 2 * pk}
        R = base_pose(o)
        Tr = {"hips": V(hip_x, 0.0, hip_z)}
        place_legs(rig, R, Tr, feet, pitch)
        frames.append((R, Tr))
        M = rig.fk(R, Tr)
        # kayma ölçümü: basan ayak bileği gerçekten hedefte mi (IK erişimi)
        for s in ("R", "L"):
            err = (M["foot." + s].translation - feet[s]).length
            slip = max(slip, err)
    report["walk_ankle_err_m"] = round(slip, 4)
    sim_and_key(rig, frames, True)
    finish_action(arm, act, True)
    # ---------------- land (çağrılıp yere iniş: düşüş -> çöküş, eller yere -> doğrulma)
    n = 84
    act = new_action(arm, "land", n)
    prev = None
    frames = []
    fc = 14  # temas karesi
    for f in range(n + 1):
        if f <= fc:
            k = f / fc
            drop = 14.0 * (1 - k * k)             # serbest düşüş
            comp = 0.0
            o = {"lean": -6, "arm_out": 40 - 10 * k, "arm_fwd_R": 30, "arm_fwd_L": 30, "elbow": 25, "jaw": 10, "head": 8, "neck": 4}
            feet = {"R": V(STAND_FEET_X + 0.8, 1.5, ANKLE_Z + drop - 0.3 * (1 - k)), "L": V(-STAND_FEET_X - 0.8, 1.5, ANKLE_Z + drop - 0.3 * (1 - k))}
            hz = drop - 1.9
        else:
            drop = 0.0
            if f <= fc + 10:
                comp = ss((f - fc) / 10.0) ** 0.6
            elif f <= 46:
                comp = 1.0 - 0.06 * math.sin((f - fc - 10) / 22 * math.pi)
            else:
                comp = 1.0 - ss((f - 46) / (n - 46))
            o = {"lean": 4 + 34 * comp, "arm_out": 30 - 20 * comp, "arm_fwd_R": 30 + 40 * comp, "arm_fwd_L": 30 + 40 * comp,
                 "elbow": 25 - 10 * comp, "jaw": 8 + 16 * comp, "head": 8 + 18 * comp, "neck": 6 + 10 * comp}
            feet = {"R": V(STAND_FEET_X + 0.8, 1.5, ANKLE_Z), "L": V(-STAND_FEET_X - 0.8, 1.5, ANKLE_Z)}
            hz = -1.9 - 8.5 * comp
        R = base_pose(o)
        Tr = {"hips": V(0, -2.5 * (comp if f > fc else 0), hz)}
        place_legs(rig, R, Tr, feet)
        # eller yere (çöküşte): IK hedefi önde, avuç aşağı
        if f > fc:
            hw = ss((f - fc - 3) / 6.0) * (1 - ss((f - 52) / 14.0))
            if hw > 0:
                Rf = dict(R)
                for s, sx in (("R", 1), ("L", -1)):
                    tgt = V(sx * 10.5, 10.5, 1.9)
                    place_hand(rig, Rf, Tr, s, tgt, V(sx * 1, -0.6, 0.4), qz(sx * 12) @ qy(-sx * 90) @ qx(90))
                    for i in range(1, 5):
                        Rf["finger%d_1.%s" % (i, s)] = qy(sx * 8) @ qx((i - 2.5) * -6)
                        Rf["finger%d_2.%s" % (i, s)] = qy(sx * 16)
                for b in Rf:
                    R[b] = R.get(b, Quaternion()).slerp(Rf[b], hw)
        frames.append((R, Tr))
    sim_and_key(rig, frames, False)
    finish_action(arm, act)
    # ---------------- mouth_open (kükreme: kafa geri, çene açılır, göğüs açılır)
    n = 66
    act = new_action(arm, "mouth_open", n)
    prev = None
    frames = []
    for f in range(n + 1):
        k = ss(f / 14) * (1 - ss((f - 46) / 20))
        trem = 0.6 * math.sin(f * 2.1) * k
        o = {"jaw": 4 + 26 * k + trem, "head": 6 + 24 * k, "neck": 10 * k, "lean": -14 * k, "breathe": 4 * k,
             "arm_out": 4 + 18 * k, "arm_fwd_R": 22 - 6 * k, "arm_fwd_L": 22 - 6 * k, "curl": 22 + 18 * k, "shrug": 6 * k}
        R = base_pose(o)
        R["tongue_2"] = qx(-8 * k); R["tongue_3"] = qx(14 * k)
        Tr = {"hips": V(0, -0.6 * k, -1.7 - 0.8 * k)}
        place_legs(rig, R, Tr, stand_feet())
        frames.append((R, Tr))
    sim_and_key(rig, frames, False)
    finish_action(arm, act)
    # ---------------- soul_pull (ruh çekme: ağız sonuna kadar açılır, dil dışarı uzanır, çekerken titrer, geri çekilir)
    n = 120
    act = new_action(arm, "soul_pull", n)
    frames = []
    for f in range(n + 1):
        k_open = ss(f / 16) * (1 - ss((f - 100) / 18))
        k_tng = ss((f - 12) / 14) * (1 - ss((f - 86) / 16))
        pull = ss((f - 26) / 6) * (1 - ss((f - 84) / 6))
        trem = pull * (0.9 * math.sin(f * 2.3) + 0.5 * math.sin(f * 3.7))
        o = {"jaw": 4 + 30 * k_open + trem * 0.6, "head": 6 - 10 * k_open + trem * 0.4, "neck": 2 * k_open, "lean": 8 * k_open,
             "breathe": 5 * pull + 1.5 * trem, "arm_out": 4 + 14 * k_open, "arm_fwd_R": 22 + 18 * k_open, "arm_fwd_L": 22 + 18 * k_open,
             "elbow": 18 + 20 * k_open, "curl": 22 + 25 * pull, "shrug": 5 * pull}
        R = base_pose(o)
        # dil: kökten aşağı-öne, uç dışarı (kemikler kopuk: uzama = konum kayması, araya düşen ağ gerilir)
        R["tongue_1"] = qx(-6 * k_tng)
        R["tongue_2"] = qx(-14 * k_tng + 3 * trem)
        R["tongue_3"] = qx(-10 * k_tng - 4 * trem) @ qz(3 * trem)
        Tr = {"hips": V(0, -0.8 * k_open, -1.9 - 1.2 * k_open)}
        place_legs(rig, R, Tr, stand_feet())
        M = rig.fk(R, Tr)
        Qj = rig.acc(M, "jaw")
        ext = 3.4 * k_tng
        Tr["tongue_2"] = Qj @ V(0, ext * 0.45, -0.25 * k_tng)
        Tr["tongue_3"] = Qj @ V(0, ext * 0.55, -0.35 * k_tng)
        frames.append((R, Tr))
    sim_and_key(rig, frames, False)
    finish_action(arm, act)
    # dinlenme pozu: hiçbir aksiyon etkin değil
    for pb in arm.pose.bones:
        pb.rotation_quaternion = Quaternion(); pb.location = V(0, 0, 0)
    report["ik_clamps"] = rig.clamps
    print("GEDO_ANIM", report)
    with open(os.path.join(TMP, "anim_report.txt"), "w") as fh:
        fh.write(repr(report))


def export(gcol, arm):
    lc = bpy.context.view_layer.layer_collection.children[gcol.name]
    bpy.context.view_layer.active_layer_collection = lc
    kw = dict(filepath=GLB, export_format="GLB", use_active_collection=True, export_apply=False, export_yup=True,
              export_animations=True, export_skins=True, export_morph=True, export_def_bones=False,
              export_animation_mode='ACTIONS', export_force_sampling=True, export_frame_step=1)
    try:
        bpy.ops.export_scene.gltf(**kw)
    except TypeError as e:
        print("GEDO export kw fallback", e)
        kw.pop("export_animation_mode", None)
        bpy.ops.export_scene.gltf(**kw)


# ====================================================================== RUH KÜTLESİ (ruh çekme efekt parçası)
SOUL_GLB = os.path.join(OUT_GLB, "gedo_soul.glb")
SOUL_BLEND = os.path.join(OUT_GLB, "gedo_soul.blend")


def soul_mat(name, rgb, alpha, emit):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*[lin(c) for c in rgb], 1)
    b.inputs["Emission Color"].default_value = (*[lin(c) for c in rgb], 1)
    b.inputs["Emission Strength"].default_value = emit
    b.inputs["Alpha"].default_value = alpha
    b.inputs["Roughness"].default_value = 1.0
    m.blend_method = 'BLEND'
    try:
        m.surface_render_method = 'BLENDED'
    except Exception:
        pass
    return m


def build_soul():
    """Kaynak: Gedo_Mazo_soul_removal - bedenden sökülen insan biçimli, yarı saydam beyaz-lavanta ruh; kenarı parlak beyaz çizgi,
    ağzı/gözleri kara delik, uzayarak çekilir. Köken = hedefin ayak dibi, çekiş yönü +Y (Godot -Z).
    Şekil anahtarları: 'pull' (bedenden öne uzanıp yatay gerilir), 'stream' (ince uzun akıntı, 12 m; oyun Y ölçeğiyle boyu ayarlar)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    col = bpy.data.collections.new("gedo_soul"); bpy.context.scene.collection.children.link(col)
    bm = bmesh.new()
    def addt(pts, rads, ring=14):
        t = tube("x", pts, rads, ring=ring, sub=3, ret_bm=True)
        me = bpy.data.meshes.new("t"); t.to_mesh(me); t.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    addt([V(0, 0, 0.92), V(0, 0.02, 1.15), V(0, 0, 1.42)], [(0.17, 0.12), (0.16, 0.11), (0.2, 0.12)])     # gövde
    addt([V(0, 0.01, 1.42), V(0, 0.02, 1.52)], [(0.06, 0.06), (0.06, 0.06)])                              # boyun
    addt([V(0, 0.0, 1.5), V(0, 0.02, 1.62), V(0, 0, 1.76)], [(0.1, 0.11), (0.11, 0.12), (0.06, 0.06)])     # kafa
    for sx in (1, -1):
        addt([V(0.2 * sx, 0, 1.4), V(0.32 * sx, 0.02, 1.15), V(0.38 * sx, 0.08, 0.9)], [(0.055, 0.055), (0.045, 0.045), (0.035, 0.035)])
        addt([V(0.09 * sx, 0, 0.95), V(0.11 * sx, 0.02, 0.5), V(0.12 * sx, 0, 0.05)], [(0.08, 0.08), (0.06, 0.06), (0.045, 0.045)])
    tmp = obj_from_bm("soul_tmp", bm, (), col)
    # yüzde ağız + iki göz çukuru (kaynaktaki kara delikler)
    cb = bmesh.new()
    for c, r in ((V(0, 0.12, 1.6), (0.035, 0.05, 0.05)), (V(0.04, 0.1, 1.67), (0.02, 0.04, 0.02)), (V(-0.04, 0.1, 1.67), (0.02, 0.04, 0.02))):
        t = bmesh.new(); bmesh.ops.create_uvsphere(t, u_segments=10, v_segments=6, radius=1)
        bmesh.ops.transform(t, matrix=Matrix.Translation(c) @ Matrix.Diagonal((*r, 1)), verts=t.verts)
        me = bpy.data.meshes.new("t"); t.to_mesh(me); t.free(); cb.from_mesh(me); bpy.data.meshes.remove(me)
    cut = obj_from_bm("soul_cut", cb, (), col)
    rm = tmp.modifiers.new("r", 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.018
    bo = tmp.modifiers.new("b", 'BOOLEAN'); bo.object = cut; bo.solver = 'EXACT'
    smo = tmp.modifiers.new("s", 'SMOOTH'); smo.iterations = 3; smo.factor = 0.5
    de = tmp.modifiers.new("d", 'DECIMATE'); de.ratio = 0.2
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp); bpy.data.objects.remove(cut)
    # çekirdek + ters kabuk (parlak kenar) tek mesh, iki malzeme
    core = bmesh.new(); core.from_mesh(me)
    shell = bmesh.new(); shell.from_mesh(me)
    for v in shell.verts:
        v.co += v.normal * 0.025
    bmesh.ops.reverse_faces(shell, faces=shell.faces)
    for f in shell.faces:
        f.material_index = 1
    me2 = bpy.data.meshes.new("t"); shell.to_mesh(me2); shell.free(); core.from_mesh(me2); bpy.data.meshes.remove(me2)
    o = obj_from_bm("Gedo_soul", core, [soul_mat("M_soul_core", (0.70, 0.66, 0.92), 0.38, 0.25), soul_mat("M_soul_rim", (0.96, 0.95, 1.0), 0.85, 0.8)], col)
    o.data.materials[1].use_backface_culling = True
    o.data.materials[0].use_backface_culling = False
    for p in o.data.polygons:
        p.use_smooth = True
    o.shape_key_add(name="Basis")
    k1 = o.shape_key_add(name="pull")
    k2 = o.shape_key_add(name="stream")
    def lean(c, ang_deg, stretch, thin, trail, wave):
        t = max(0.0, min(1.0, c.z / 1.76))
        arm_ = 1.0 if abs(c.x) > 0.2 and c.z > 0.8 else 0.0
        q = V(c.x * thin, c.y, c.z * stretch)
        q.y -= trail * arm_ * t                                   # kollar geride sürüklenir
        q.y -= trail * 0.5 * (1 - t) ** 2                         # bacaklar bedende kalmak ister
        q.x += wave * math.sin(t * 7.0)
        R_ = Matrix.Rotation(math.radians(-ang_deg), 3, 'X')      # +Y (çekiş) yönüne yatar
        return R_ @ q
    for i, v in enumerate(o.data.vertices):
        c = v.co.copy()
        k1.data[i].co = lean(c, 50, 1.45, 0.85, 0.35, 0.04)       # pull: bedenden öne yatıp gerilir (Gedo_Mazo_soul_removal)
        k2.data[i].co = lean(c, 82, 4.8, 0.6, 0.9, 0.12)          # stream: ince uzun, kafa önde ~8 m
    lc = bpy.context.view_layer.layer_collection.children[col.name]
    bpy.context.view_layer.active_layer_collection = lc
    bpy.ops.export_scene.gltf(filepath=SOUL_GLB, export_format="GLB", use_active_collection=True, export_yup=True, export_morph=True)
    bpy.ops.wm.save_as_mainfile(filepath=SOUL_BLEND)
    print("SOUL_OK", SOUL_GLB, "tris", sum(len(p.vertices) - 2 for p in o.data.polygons))


def render_soul():
    bpy.ops.wm.open_mainfile(filepath=SOUL_BLEND)
    sc, co = render_setup()
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.25, 0.22, 0.32, 1)
    bpy.data.objects["_ground"].data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.2, 0.18, 0.26, 1)
    o = bpy.data.objects["Gedo_soul"]
    kb = o.data.shape_keys.key_blocks
    sc.view_settings.view_transform = 'Standard'
    for i, (a, b) in enumerate(((0, 0), (0.5, 0), (1, 0), (0.5, 0.5), (0, 1))):
        kb["pull"].value = a; kb["stream"].value = b
        tgt = V(0, 0.9 * a + 3.8 * b, 0.9 - 0.2 * b)
        dist = 4.2 + 7.0 * b
        shoot(sc, co, os.path.join(REN, "soul_%d.png" % i), tuple(tgt + V(dist * 0.85, -dist * 0.25, dist * 0.3)), tuple(tgt), 35)
    print("SOUL_RENDER_OK")


# ====================================================================== RENDER (doğrulama)
def toonify():
    """Yalnız görüntü için: taban renk x 2 kademe ışık (oyundaki toon ışığın yerine) + ters kabuk çizgi."""
    for m in bpy.data.materials:
        if not m.use_nodes or m.name.startswith("_"):
            continue
        nt = m.node_tree; N = nt.nodes; L = nt.links
        b = N.get("Principled BSDF")
        out = N.get("Material Output")
        if b is None or out is None:
            continue
        src = None
        for l in nt.links:
            if l.to_socket == b.inputs["Base Color"]:
                src = l.from_socket
        dif = N.new("ShaderNodeBsdfDiffuse")
        s2r = N.new("ShaderNodeShaderToRGB"); L.new(dif.outputs[0], s2r.inputs[0])
        ramp = N.new("ShaderNodeValToRGB")
        ramp.color_ramp.interpolation = 'CONSTANT'
        ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.50, 0.47, 0.56, 1)
        ramp.color_ramp.elements[1].position = 0.18; ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
        L.new(s2r.outputs[0], ramp.inputs[0])
        mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
        if src:
            L.new(src, mx.inputs[6])
        else:
            mx.inputs[6].default_value = b.inputs["Base Color"].default_value
        L.new(ramp.outputs[0], mx.inputs[7])
        em = N.new("ShaderNodeEmission"); L.new(mx.outputs[2], em.inputs[0])
        gl = b.inputs["Emission Strength"].default_value
        if gl > 0 and src:
            em2 = N.new("ShaderNodeEmission"); L.new(src, em2.inputs[0]); em2.inputs[1].default_value = gl
            ad = N.new("ShaderNodeAddShader"); L.new(em.outputs[0], ad.inputs[0]); L.new(em2.outputs[0], ad.inputs[1])
            L.new(ad.outputs[0], out.inputs[0])
        else:
            L.new(em.outputs[0], out.inputs[0])
    ol = bpy.data.materials.new("_outline"); ol.use_nodes = True
    ol.use_backface_culling = True
    ob = ol.node_tree.nodes["Principled BSDF"]
    ol.node_tree.nodes.remove(ob)
    em = ol.node_tree.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (0.03, 0.02, 0.03, 1)
    ol.node_tree.links.new(em.outputs[0], ol.node_tree.nodes["Material Output"].inputs[0])
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.name.startswith("_"):
            continue
        if o.name in ("Gedo_mouth_in",):
            continue
        thick = 0.09 if o.name == "Gedo_body" else 0.03
        o.data.materials.append(ol)
        sm = o.modifiers.new("ol", 'SOLIDIFY'); sm.thickness = thick; sm.offset = 1; sm.use_flip_normals = True
        sm.material_offset = len(o.data.materials) - 1
        sm.use_rim = False


def render_setup():
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.eevee.taa_render_samples = 16
    sc.view_settings.view_transform = 'Standard'
    w = sc.world or bpy.data.worlds.new("w"); sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.58, 0.64, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    sd = bpy.data.lights.new("_sun", 'SUN'); sd.energy = 4.0
    so = bpy.data.objects.new("_sun", sd); sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(55), math.radians(-15), math.radians(150))
    gm = bpy.data.materials.new("_ground"); gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.25, 0.24, 0.22, 1)
    bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 0, 0))
    g = bpy.context.object; g.name = "_ground"; g.data.materials.append(gm)
    cd = bpy.data.cameras.new("_cam")
    co = bpy.data.objects.new("_cam", cd); sc.collection.objects.link(co)
    sc.camera = co
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    sc.render.image_settings.file_format = 'PNG'
    return sc, co


def shoot(sc, co, path, loc, target, lens=35):
    co.location = V(*loc)
    co.rotation_euler = (V(*target) - co.location).to_track_quat('-Z', 'Y').to_euler()
    co.data.lens = lens
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def mouth_center():
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.objects["Gedo_gum"].evaluated_get(dg).to_mesh()
    c = sum((v.co for v in me.vertices), V(0, 0, 0)) / len(me.vertices)
    return c


def set_action(arm, name, frame):
    arm.animation_data.action = bpy.data.actions[name] if name else None
    if not name:
        for pb in arm.pose.bones:
            pb.rotation_quaternion = Quaternion(); pb.location = V(0, 0, 0)
    bpy.context.scene.frame_set(frame)


def render():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    os.makedirs(REN, exist_ok=True)
    arm = bpy.data.objects["Gedo_rig"]
    for t in arm.animation_data.nla_tracks:
        t.mute = True
    toonify()
    sc, co = render_setup()
    lids = bpy.data.objects["Gedo_eyelids"]
    bf = bpy.data.objects["Gedo_blindfold"]
    P = lambda n: os.path.join(REN, n + ".png")

    def hide_eyes(v):
        for nm in ("Gedo_eyes", "Gedo_eyelids", "Gedo_eye_rims"):
            bpy.data.objects[nm].data.shape_keys.key_blocks["eyes_hidden"].value = v
    hide_eyes(1.0)
    # dinlenme / duruş açıları
    set_action(arm, "idle", 0)
    shoot(sc, co, P("idle_front"), (0, 95, 26), (0, 0, 24))
    shoot(sc, co, P("idle_side"), (95, 0, 26), (0, 0, 24))
    shoot(sc, co, P("idle_34"), (-62, 70, 30), (0, 0, 25))
    shoot(sc, co, P("idle_back"), (30, -90, 34), (0, 0, 28))
    shoot(sc, co, P("idle_low"), (-12, 55, 4), (0, 0, 32), 28)      # Statue_Summoned benzeri alt açı
    set_action(arm, None, 0)
    shoot(sc, co, P("rest_front"), (0, 100, 26), (0, 0, 26))
    # kafa yakın: göz bağı / gözler kapalı / gözler açık
    set_action(arm, "idle", 0)
    hc = mouth_center() + V(0, -1.0, 2.6)
    shoot(sc, co, P("head_blindfold"), tuple(hc + V(0, 24, 2)), tuple(hc), 50)
    hb_ = hc + V(0, 0, 1.6)
    for i in range(8):                                    # göz bağı denetimi: 8 açı + yakın
        a = math.radians(45 * i)
        shoot(sc, co, P("bf_%d" % i), tuple(hb_ + V(math.sin(a) * 20, math.cos(a) * 20, 4)), tuple(hb_), 50)
    shoot(sc, co, P("bf_close"), tuple(hb_ + V(-5, 8, 1.5)), tuple(hb_ + V(0, 2.5, 0)), 40)
    bf.hide_render = True
    hide_eyes(0.0)
    lids.data.shape_keys.key_blocks["eyes_open"].value = 0.0
    shoot(sc, co, P("head_closed"), tuple(hc + V(0, 24, 2)), tuple(hc), 50)
    lids.data.shape_keys.key_blocks["eyes_open"].value = 1.0
    shoot(sc, co, P("head_open"), tuple(hc + V(0, 24, 2)), tuple(hc), 50)
    shoot(sc, co, P("head_open_34"), tuple(hc + V(-16, 16, 3)), tuple(hc), 50)
    lids.data.shape_keys.key_blocks["eyes_open"].value = 0.0
    bf.hide_render = False
    hide_eyes(1.0)
    # ağız açık
    set_action(arm, "mouth_open", 28)
    hc = mouth_center() + V(0, -1.0, 1.2)
    shoot(sc, co, P("mouth_open_close"), tuple(hc + V(0, 17, 0)), tuple(hc), 45)
    shoot(sc, co, P("mouth_open_full"), (-40, 80, 22), (0, 0, 28))
    # bilek kelepçesi + zincir
    w = arm.matrix_world @ arm.pose.bones["hand.L"].head
    shoot(sc, co, P("cuff_close"), tuple(w + V(-10, 8, 3)), tuple(w + V(0, 0, -0.5)), 40)
    # pozlar: yürüme 6 kare yan, iniş 6 kare ön, ağız 3 kare
    for i, f in enumerate((0, 16, 32, 48, 64, 80)):
        set_action(arm, "walk", f)
        shoot(sc, co, P("walk_%d" % i), (100, 6, 22), (0, 6, 20))
    for i, f in enumerate((0, 10, 16, 22, 40, 70)):
        set_action(arm, "land", f)
        shoot(sc, co, P("land_%d" % i), (-30, 95, 16), (0, 0, 16))
    set_action(arm, "land", 30)
    shoot(sc, co, P("land_front_match"), (0, 70, 12), (0, 0, 14), 30)   # Demonic_Statue_of_the_Outer_Path
    for i, f in enumerate((0, 14, 30)):
        set_action(arm, "mouth_open", f)
        shoot(sc, co, P("mouth_%d" % i), (-45, 80, 26), (0, 0, 28))
    # ağız içi yakın (açık): ön, yan-ön, alttan
    set_action(arm, "mouth_open", 30)
    mc = mouth_center()
    for nm, off in (("mouth_in_front", V(0, 14, 1)), ("mouth_in_34", V(-9, 10, 2)), ("mouth_in_low", V(2, 11, -6))):
        shoot(sc, co, P(nm), tuple(mc + off), tuple(mc), 45)
    for i, f in enumerate((0, 20, 34, 60, 100, 120)):
        set_action(arm, "soul_pull", f)
        shoot(sc, co, P("soul_pull_%d" % i), (-38, 70, 24), (0, 6, 26))
    set_action(arm, "soul_pull", 60)
    mc = mouth_center()
    shoot(sc, co, P("soul_pull_close"), tuple(mc + V(-9, 13, 1)), tuple(mc + V(0, 1.5, -0.5)), 40)
    print("GEDO_RENDER_OK")


# ====================================================================== sayfa birleştirme (PIL, Blender dışı)
def compose():
    from PIL import Image, ImageDraw
    os.makedirs(SHOTS, exist_ok=True)

    def fit(p, w, h):
        im = Image.open(p).convert("RGB")
        im.thumbnail((w, h))
        bg = Image.new("RGB", (w, h), (30, 30, 30))
        bg.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
        return bg

    def sheet(name, pairs, w=960, h=540):
        rows = len(pairs)
        sh = Image.new("RGB", (w * 2, (h + 26) * rows), (16, 16, 16))
        d = ImageDraw.Draw(sh)
        for i, (a, b, la, lb) in enumerate(pairs):
            y = i * (h + 26)
            d.text((6, y + 6), "KAYNAK: " + la, fill=(255, 255, 255))
            d.text((w + 6, y + 6), "MODEL: " + lb, fill=(255, 255, 255))
            sh.paste(fit(a, w, h), (0, y + 26))
            sh.paste(fit(b, w, h), (w, y + 26))
        out = os.path.join(SHOTS, name + ".png")
        try:
            sh.save(out)
        except OSError:                                   # dosya açık / kilitli: yanına yaz
            out = os.path.join(SHOTS, name + "_yeni.png")
            sh.save(out)
        print("SHEET", out)

    R = lambda n: os.path.join(REN, n + ".png")
    F = lambda n: os.path.join(REFS, n)
    sheet("gedo_karsilastirma_govde", [
        (F("Demonic_Statue_of_the_Outer_Path.PNG"), R("land_front_match"), "on, cokmus (Demonic_Statue_of_the_Outer_Path)", "on, inis aksiyonu kare 30"),
        (F("Statue_Summoned.png"), R("idle_low"), "alt aci, one egik (Statue_Summoned)", "alt aci, durus"),
        (F("Gedo_Mazo_NXB.png"), R("idle_34"), "3/4 (NXB)", "3/4 durus"),
        (F("Demonic_Statue.png"), R("idle_back"), "sirt kutukleri (Demonic_Statue)", "arka 3/4"),
    ])
    sheet("gedo_karsilastirma_kafa", [
        (F("Statue_Summoned.png"), R("head_blindfold"), "goz bagi (Statue_Summoned)", "kafa, goz bagi"),
        (F("Statue_eating_tools.png"), R("head_closed"), "kapali goz kapaklari + agiz + yan agirliklar", "goz bagi yok, kapaklar kapali"),
        (F("Gedo_Mazo_transformation.png"), R("head_open"), "gozler acik (Gedo_Mazo_transformation)", "gozler acik (Rinnegan)"),
        (F("Demonic_Statue_of_the_Outer_Path.PNG"), R("mouth_open_close"), "agiz + disler", "agiz acma aksiyonu kare 28"),
        (F("Gedo_Mazo_transformation.png"), R("head_open_34"), "gozler acik, yandan", "gozler acik 3/4"),
        (F("Gedo_Statue_appear.png"), R("cuff_close"), "bilek kelepcesi (Gedo_Statue_appear)", "bilek kelepcesi + kopuk zincir"),
        (os.path.join(TMP, "crop_mouth1.png"), R("mouth_in_front"), "kose agiz onden (Demonic_Statue_of_the_Outer_Path)", "agiz acik onden"),
        (os.path.join(TMP, "crop_mouth2.png"), R("mouth_in_34"), "kose agiz 3/4 (Statue_eating_tools)", "agiz acik 3/4"),
    ])
    # model açıları + pozlar
    def grid(name, files, cols=3, w=640, h=360):
        rows = (len(files) + cols - 1) // cols
        sh = Image.new("RGB", (w * cols, (h + 22) * rows), (16, 16, 16))
        d = ImageDraw.Draw(sh)
        for i, (p, lab) in enumerate(files):
            x = (i % cols) * w; y = (i // cols) * (h + 22)
            d.text((x + 4, y + 4), lab, fill=(255, 255, 255))
            sh.paste(fit(p, w, h), (x, y + 22))
        out = os.path.join(SHOTS, name + ".png")
        try:
            sh.save(out)
        except OSError:                                   # dosya açık / kilitli: yanına yaz
            out = os.path.join(SHOTS, name + "_yeni.png")
            sh.save(out)
        print("SHEET", out)
    grid("gedo_acilar", [(R("idle_front"), "on"), (R("idle_side"), "yan"), (R("idle_34"), "3/4"), (R("idle_back"), "arka"),
                         (R("rest_front"), "dinlenme pozu (iskelet)"), (R("head_open_34"), "kafa 3/4 gozler acik")])
    chk = os.path.join(TMP, "blindfold_check.txt")
    txt = open(chk, encoding="utf8").read() if os.path.exists(chk) else "olcum yok"
    tp = os.path.join(TMP, "bf_text.png")
    im = Image.new("RGB", (640, 360), (24, 24, 24)); dd = ImageDraw.Draw(im)
    dd.text((12, 12), "Goz bagi / goz kesisme olcumu\n(kafa ekseninden koseye isin;\n+ = bezin icinde kalir)\n\n" + txt, fill=(255, 255, 255))
    im.save(tp)
    sheet("gedo_karsilastirma_goz_bagi", [
        (os.path.join(TMP, "crop_bf3.png"), R("head_blindfold"), "ince bant, onden (Demonic_Statue_of_the_Outer_Path)", "bag takili, onden"),
        (F("Statue_Summoned.png"), R("bf_1"), "bant, yandan-ust (Statue_Summoned)", "bag takili, 45 derece"),
        (os.path.join(TMP, "crop_bf3.png"), R("bf_close"), "bant yakin", "bag yakin"),
    ])
    grid("gedo_goz_bagi_kontrol", [(R("bf_%d" % i), "goz bagi %d derece" % (45 * i)) for i in range(8)] +
         [(R("bf_close"), "goz bagi yakin"), (tp, "sayisal olcum"), (R("head_closed"), "bag yok: kapaklar kapali"),
          (R("head_open"), "bag yok: gozler acik")], cols=4)
    grid("gedo_poz_yurume", [(R("walk_%d" % i), "yurume kare %d" % f) for i, f in enumerate((0, 16, 32, 48, 64, 80))])
    grid("gedo_poz_inis", [(R("land_%d" % i), "inis kare %d" % f) for i, f in enumerate((0, 10, 16, 22, 40, 70))])
    grid("gedo_poz_agiz", [(R("mouth_%d" % i), "agiz acma kare %d" % f) for i, f in enumerate((0, 14, 30))], cols=3)
    sheet("gedo_karsilastirma_agiz_ici", [
        (F("Statue_eating_tools.png"), R("mouth_in_front"), "agiz ici (Statue_eating_tools)", "agiz acik, on yakin"),
        (F("Demonic_Statue_of_the_Outer_Path.PNG"), R("mouth_in_34"), "acik agiz + disler", "agiz acik, 3/4 yakin"),
        (F("Gedo_Statue_appear.png"), R("mouth_in_low"), "alttan agiz", "agiz acik, alttan"),
    ])
    sheet("gedo_karsilastirma_ruh_cekme", [
        (F("Gedo_Mazo_soul_removal.png"), R("soul_pull_close"), "ruh cekme (Gedo_Mazo_soul_removal)", "ruh cekme kare 60, dil disarida"),
        (F("Gedo_Mazo_soul_removal.png"), os.path.join(REN, "soul_2.png"), "bedenden sokulen ruh", "ruh kutlesi: pull=1"),
        (F("Gedo_Mazo_soul_removal.png"), os.path.join(REN, "soul_4.png"), "ruhlar agza akar", "ruh kutlesi: stream=1"),
    ])
    grid("gedo_poz_ruh_cekme", [(R("soul_pull_%d" % i), "ruh cekme kare %d" % f) for i, f in enumerate((0, 20, 34, 60, 100, 120))])
    grid("gedo_ruh_kutlesi", [(os.path.join(REN, "soul_%d.png" % i), lab) for i, lab in enumerate(
        ("temel (bedende)", "pull 0.5", "pull 1", "pull 1 + stream 0.5", "stream 1"))], cols=3)


if __name__ == "__main__":
    if not HAVE_BPY:
        compose()
    else:
        argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["build"]
        if argv[0] == "build":
            build()
        elif argv[0] == "render":
            render()
        elif argv[0] == "soul":
            build_soul()
            render_soul()
