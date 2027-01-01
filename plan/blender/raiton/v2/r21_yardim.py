# Raiton v2 kart 021-030 yardımcıları (yalnız şekil kurma araçları + önizleme sahnesi; şekiller her tekniğin kendi betiğinde).
# Raiton ortak.gd köşe rengi: R = kökten uca ilerleyiş, G = dal yoğunluğu (1 ana omurga, 0.45 çatal, 0.18 ince lif), B = faz, A = çözülme sırası.
# Kanal kesiti: iki dik dar şerit (yandan da görünür), UV.y şerit boyunca 0..1 (oyunda: koyu kontur / ana / beyaz çekirdek).
# Şimşek kanalları "sert_" adıyla çıkar (pürüzsüzleştirme kırıkları yuvarlamasın); katı gövdeler (pars, metal, bulut) yumuşatılır.
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import *          # basla, nesne, disa_aktar, KOK, Vector, noise
import bpy
from mathutils import Vector, Matrix, Quaternion

ORAN = (1.0, 0.45, 0.18)      # rehber: ana / çatal / ince lif kalınlığı


class Y:
    """Köşe rengi + alfa + UV tutan kurucu"""
    def __init__(s):
        s.V, s.F, s.R, s.G, s.B, s.A, s.UV = [], [], [], [], [], [], []

    def n(s, p, r, g, b, a, uv):
        s.V.append(Vector(p)); s.R.append(r); s.G.append(g); s.B.append(b); s.A.append(a); s.UV.append(uv)
        return len(s.V) - 1

    def ekle(s, o):
        k = len(s.V)
        s.V += o.V; s.R += o.R; s.G += o.G; s.B += o.B; s.A += o.A; s.UV += o.UV
        s.F += [tuple(i + k for i in f) for f in o.F]
        return s

    def kur(s, ad, sert=None):
        ob = nesne(ad, s.V, s.F, s.R, s.G, s.B, s.UV, A=s.A)
        if sert:
            ob["sert"] = 1
        return ob

    def don(s, olc=(1, 1, 1), rot=(0, 0, 0), kay=(0, 0, 0)):
        R = (Matrix.Rotation(math.radians(rot[2]), 3, 'Z') @ Matrix.Rotation(math.radians(rot[1]), 3, 'Y')
             @ Matrix.Rotation(math.radians(rot[0]), 3, 'X'))
        for i, v in enumerate(s.V):
            s.V[i] = R @ Vector((v.x * olc[0], v.y * olc[1], v.z * olc[2])) + Vector(kay)
        if olc[0] * olc[1] * olc[2] < 0:
            s.F = [tuple(reversed(f)) for f in s.F]
        return s


def _dik(t):
    ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
    a = t.cross(ref).normalized()
    return a, t.cross(a).normalized()


def kanal(pts, gen, g=1.0, faz=0.0, r0=0.0, r1=1.0, a_fn=None, uc=0.35, kok=1.0, capraz=True, yon_bir=None, w_fn=None):
    """Kırık çizgi boyunca iki dik dar şerit. gen = ana kalınlık (m), uc = uçtaki kalınlık oranı, kok = kökteki oran.
    a_fn(u) -> çözülme sırası (A); varsayılan: ince lifler (düşük G) önce, uç kökten önce söner."""
    y = Y()
    n = len(pts)
    L = [0.0]
    for i in range(1, n):
        L.append(L[-1] + (pts[i] - pts[i - 1]).length)
    top = max(L[-1], 1e-6)
    eksen = [yon_bir] if yon_bir is not None else None
    for k in range(2 if capraz else 1):
        hk = []
        for i in range(n):
            u = L[i] / top
            t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
            a, b = _dik(t) if eksen is None else (eksen[0].cross(t).normalized(), None)
            s = a if k == 0 else (b if b is not None else t.cross(a).normalized())
            w = gen * (w_fn(u) if w_fn else (kok + (uc - kok) * u)) * 0.5
            al = a_fn(u) if a_fn else (0.35 + 0.65 * (1.0 - u)) * (0.6 + 0.4 * g)
            r = r0 + (r1 - r0) * u
            i0 = y.n(pts[i] - s * w, r, g, faz, al, (u, 0.0))
            i1 = y.n(pts[i] + s * w, r, g, faz, al, (u, 1.0))
            hk.append((i0, i1))
        for i in range(n - 1):
            a0, a1 = hk[i]; b0, b1 = hk[i + 1]
            y.F.append((a0, b0, b1, a1))
    return y


def zikzak(a, b, n=10, sap=0.12, rng=None, uc_sabit=True, keskin=0.65):
    """a -> b arası kırık şimşek yolu: kırıklar yön değiştirerek, uçlar sabit. sap: yanal sapma (boyun oranı)"""
    rng = rng or random
    a = Vector(a); b = Vector(b)
    d = b - a
    L = d.length
    t = d.normalized()
    s1, s2 = _dik(t)
    pts = []
    yan = rng.choice((-1, 1))
    for i in range(n + 1):
        u = i / n
        p = a + d * u
        if 0 < i < n or not uc_sabit:
            yan = -yan if rng.random() < keskin else yan
            m = math.sin(math.pi * u) ** 0.7
            p += (s1 * yan * rng.uniform(0.4, 1.0) + s2 * rng.uniform(-0.7, 0.7)) * sap * L * m
            p += t * rng.uniform(-0.25, 0.25) * L / n
        pts.append(p)
    return pts


def dallar(ana, adet, boy, gen, g=0.45, faz=0.0, rng=None, ic=None, yay=0.9, r_kok=True, ince=True, aralik=(0.15, 0.85)):
    """Ana yoldan çatallar (+ çatallardan ince lifler). ic: tercih edilen yön (yoksa rastgele yan). Dönüş: Y"""
    rng = rng or random
    y = Y()
    n = len(ana)
    L = [0.0]
    for i in range(1, n):
        L.append(L[-1] + (ana[i] - ana[i - 1]).length)
    top = max(L[-1], 1e-6)
    for k in range(adet):
        i = rng.randint(max(1, int(n * aralik[0])), max(1, min(n - 2, int(n * aralik[1]))))
        p0 = ana[i]
        t = (ana[min(i + 1, n - 1)] - ana[i - 1]).normalized()
        s1, s2 = _dik(t)
        a = rng.uniform(0, math.tau)
        yan = s1 * math.cos(a) + s2 * math.sin(a)
        d = (t * (1.0 - yay * 0.5) + yan * yay + (ic or Vector()) ).normalized()
        bl = boy * rng.uniform(0.55, 1.0)
        yol = zikzak(p0, p0 + d * bl, n=max(3, int(5 * bl / max(boy, 1e-3)) + 2), sap=0.18, rng=rng)
        u0 = L[i] / top
        y.ekle(kanal(yol, gen * ORAN[1] / ORAN[0], g, faz, r0=u0 if r_kok else 0.0, r1=min(1.0, u0 + 0.25 * bl / max(top, 1e-3) + 0.05),
                     a_fn=lambda u, u0=u0: 0.25 + 0.4 * (1.0 - u) * (1.0 - u0 * 0.5)))
        if ince and len(yol) > 3:
            j = rng.randint(1, len(yol) - 2)
            q0 = yol[j]
            d2 = (d + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * 0.8).normalized()
            y2 = zikzak(q0, q0 + d2 * bl * 0.45, n=3, sap=0.25, rng=rng)
            y.ekle(kanal(y2, gen * ORAN[2] / ORAN[0], 0.18, faz, r0=min(1.0, u0 + 0.05), r1=min(1.0, u0 + 0.15),
                         a_fn=lambda u: 0.12 + 0.2 * (1.0 - u)))
    return y


def halka_yol(r, n=36, z=0.0, sap=0.0, rng=None, yay=1.0, bas=0.0):
    rng = rng or random
    pts = []
    for i in range(n + 1):
        a = bas + i / n * math.tau * yay
        rr = r * (1.0 + rng.uniform(-sap, sap))
        pts.append(Vector((math.cos(a) * rr, math.sin(a) * rr, z + rng.uniform(-sap, sap) * r * 0.3)))
    return pts


def katı(ad, V, F, A=None, r=None, g=None, b=0.5):
    """Katı gövde (tas / govde malzemesi): R = yüzeye yakınlık (1 dış), G = sırt (ışık alan kenar)"""
    y = Y()
    for i, v in enumerate(V):
        y.n(v, 1.0 if r is None else r[i], 0.0 if g is None else g[i], b, 1.0 if A is None else A[i], (0.0, 0.0))
    y.F = list(F)
    return y


def loft(halkalar, kapat=True, r_fn=None, g_fn=None, a_fn=None):
    """Kesit halkaları (her biri aynı sayıda Vector) arasında kapalı gövde; r/g/a(i_halka_oranı, j_oranı, p)"""
    y = Y()
    H = len(halkalar); M = len(halkalar[0])
    idx = []
    for i, hk in enumerate(halkalar):
        u = i / (H - 1)
        row = []
        for j, p in enumerate(hk):
            v = j / M
            row.append(y.n(p, r_fn(u, v, p) if r_fn else 1.0, g_fn(u, v, p) if g_fn else 0.0, 0.5, a_fn(u, v, p) if a_fn else 1.0, (u, v)))
        idx.append(row)
    for i in range(H - 1):
        for j in range(M):
            y.F.append((idx[i][j], idx[i][(j + 1) % M], idx[i + 1][(j + 1) % M], idx[i + 1][j]))
    if kapat:
        for row, ters in ((idx[0], True), (idx[-1], False)):
            c = sum((y.V[k] for k in row), Vector()) / M
            ci = y.n(c, 1.0, 0.0, 0.5, 1.0, (0.5, 0.5))
            for j in range(M):
                f = (row[j], row[(j + 1) % M], ci)
                y.F.append(tuple(reversed(f)) if ters else f)
    return y


def elips_halka(mrk, rx, rz, M=12, yon=Vector((0, 1, 0)), ust=Vector((0, 0, 1)), bozul=None):
    """yon eksenine dik elips kesit (rx yana, rz yukarı)"""
    yon = Vector(yon).normalized()
    yan = yon.cross(Vector(ust)).normalized()
    up = yan.cross(yon).normalized()
    out = []
    for j in range(M):
        a = j / M * math.tau
        k = bozul(a) if bozul else 1.0
        out.append(Vector(mrk) + (yan * math.cos(a) * rx + up * math.sin(a) * rz) * k)
    return out


def doku_yanik(S, tohum, cizgi=10, uzun=1.0, koyu=(0.05, 0.09, 0.15), mavi=False, oluk=False):
    """Şimşek yanığı: orta koyu leke + dışa uzanan kırık çatlak çizgileri (dallanır), 3 keskin ton; oluk: uzun dar dağlanmış iz"""
    rng = random.Random(tohum)
    px = [0.0] * (S * S * 4)
    def koy(x, y, ton, a):
        if 0 <= x < S and 0 <= y < S:
            i = (y * S + x) * 4
            if px[i + 3] < a:
                px[i:i + 4] = [ton * 0.95, ton * 1.0, ton * 1.15, a]
    for yy in range(S):
        for xx in range(S):
            x = xx / S * 2 - 1; z = (yy / S * 2 - 1) / uzun
            if oluk:
                gen = 0.22 + 0.06 * noise.noise(Vector((z * 6, 0.3, tohum)))
                if abs(x) < gen and abs(z * uzun) < 0.97:
                    k = abs(x) / gen
                    koy(xx, yy, koyu[0] if k < 0.45 else koyu[1], 0.92 if k < 0.75 else 0.65)
                continue
            r = math.hypot(x, z)
            a = math.atan2(z, x)
            sinir = 0.32 + 0.08 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, tohum)))
            if r < sinir:
                k = r / sinir
                koy(xx, yy, koyu[0] if k < 0.6 else koyu[1], 0.9 if k < 0.85 else 0.7)
    if not oluk:
        for c in range(cizgi):     # kırık çatlaklar (çatallı)
            a = c / cizgi * math.tau + rng.uniform(-0.2, 0.2)
            yol = [(0.25 * math.cos(a), 0.25 * math.sin(a), a, 1.0)]
            while yol:
                x, z, a2, w = yol.pop()
                for st in range(int(28 * w)):
                    a2 += rng.uniform(-0.45, 0.45)
                    x += math.cos(a2) * 0.025; z += math.sin(a2) * 0.025
                    if math.hypot(x, z) > 0.97:
                        break
                    kal = max(1, int(3 * w * (1 - st / 30)))
                    px_x = int((x + 1) / 2 * S); px_y = int((z * uzun + 1) / 2 * S)
                    for dx in range(-kal, kal + 1):
                        for dy in range(-kal, kal + 1):
                            koy(px_x + dx, px_y + dy, koyu[0] if abs(dx) + abs(dy) < kal else koyu[2], 0.85)
                    if w > 0.5 and rng.random() < 0.06:
                        yol.append((x, z, a2 + rng.choice((-0.8, 0.8)), w * 0.55))
    return (S, px)


# ======================================================================== ÖNİZLEME (oyundaki iki malzemenin kaba eşi)
PAL = {"E": ["225BD7", "64CFFF", "E8FCFF"], "A": ["224CB8", "4FAFFF", "CBF9FF"], "J": ["335978", "6AD4FF", "EDFAFF"],
       "B": ["090B16", "202344", "B9E6FF"], "V": ["482184", "AC61FF", "F5DFFF"], "G": ["263C67", "559CED", "D9F5FF"],
       "D": ["1656A4", "40C9EF", "D6FFFF"]}


def hx(h):
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


def mat_simsek(ad, pal):
    """Kanal: kesit bantları (UV.y), yuru (R ile kırp), sonum (A + G*0.6 - sonum*1.6) → nesne özelliği"""
    c = PAL[pal] if isinstance(pal, str) else pal
    m = bpy.data.materials.new(ad)
    m.use_nodes = True
    m.surface_render_method = 'DITHERED'
    nt = m.node_tree; nt.nodes.clear(); L = nt.links.new; N = nt.nodes.new
    uv = N("ShaderNodeUVMap"); sp = N("ShaderNodeSeparateXYZ"); L(uv.outputs[0], sp.inputs[0])
    m1 = N("ShaderNodeMath"); m1.operation = 'MULTIPLY_ADD'; L(sp.outputs[1], m1.inputs[0]); m1.inputs[1].default_value = 2; m1.inputs[2].default_value = -1
    m2 = N("ShaderNodeMath"); m2.operation = 'ABSOLUTE'; L(m1.outputs[0], m2.inputs[0])
    m3 = N("ShaderNodeMath"); m3.operation = 'SUBTRACT'; m3.inputs[0].default_value = 1; L(m2.outputs[0], m3.inputs[1])
    cr = N("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'; el = cr.color_ramp.elements
    el[0].position = 0; el[0].color = (*hx(c[0]), 1); el[1].position = 0.22; el[1].color = (*hx(c[1]), 1)
    e3 = el.new(0.55); e3.color = (*hx(c[2]), 1)
    L(m3.outputs[0], cr.inputs[0])
    em = N("ShaderNodeEmission"); L(cr.outputs[0], em.inputs[0]); em.inputs[1].default_value = 2.2
    # görünürlük: R <= yuru ve A + G*0.6 - 1.6*sonum >= 0
    va = N("ShaderNodeVertexColor"); va.layer_name = "Col"; sc = N("ShaderNodeSeparateColor"); L(va.outputs[0], sc.inputs[0])
    oy = N("ShaderNodeAttribute"); oy.attribute_type = 'OBJECT'; oy.attribute_name = "yuru"
    os_ = N("ShaderNodeAttribute"); os_.attribute_type = 'OBJECT'; os_.attribute_name = "sonum"
    k1 = N("ShaderNodeMath"); k1.operation = 'GREATER_THAN'; L(sc.outputs[0], k1.inputs[0]); L(oy.outputs[2], k1.inputs[1])
    g6 = N("ShaderNodeMath"); g6.operation = 'MULTIPLY_ADD'; L(sc.outputs[1], g6.inputs[0]); g6.inputs[1].default_value = 0.6; L(va.outputs[1], g6.inputs[2])
    s16 = N("ShaderNodeMath"); s16.operation = 'MULTIPLY'; L(os_.outputs[2], s16.inputs[0]); s16.inputs[1].default_value = 1.6
    d2 = N("ShaderNodeMath"); d2.operation = 'SUBTRACT'; L(g6.outputs[0], d2.inputs[0]); L(s16.outputs[0], d2.inputs[1])
    k2 = N("ShaderNodeMath"); k2.operation = 'LESS_THAN'; L(d2.outputs[0], k2.inputs[0]); k2.inputs[1].default_value = 0.0
    gz = N("ShaderNodeMath"); gz.operation = 'MAXIMUM'; L(k1.outputs[0], gz.inputs[0]); L(k2.outputs[0], gz.inputs[1])
    tr = N("ShaderNodeBsdfTransparent"); mx = N("ShaderNodeMixShader")
    L(gz.outputs[0], mx.inputs[0]); L(em.outputs[0], mx.inputs[1]); L(tr.outputs[0], mx.inputs[2])
    out = N("ShaderNodeOutputMaterial"); L(mx.outputs[0], out.inputs[0])
    return m


def mat_kati(ad, c3, emis=0.0):
    """Işık alan 3 keskin bantlı katı (koyu kök, ana, ışık alan); sonum ile A sırasına göre kesik çözülme"""
    m = bpy.data.materials.new(ad)
    m.use_nodes = True
    m.surface_render_method = 'DITHERED'
    nt = m.node_tree; nt.nodes.clear(); L = nt.links.new; N = nt.nodes.new
    df = N("ShaderNodeBsdfDiffuse"); s2r = N("ShaderNodeShaderToRGB"); L(df.outputs[0], s2r.inputs[0])
    bw = N("ShaderNodeRGBToBW"); L(s2r.outputs[0], bw.inputs[0])
    cr = N("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'; el = cr.color_ramp.elements
    el[0].position = 0; el[0].color = (*hx(c3[2]), 1); el[1].position = 0.08; el[1].color = (*hx(c3[1]), 1)
    e3 = el.new(0.45); e3.color = (*hx(c3[0]), 1)
    L(bw.outputs[0], cr.inputs[0])
    va = N("ShaderNodeVertexColor"); va.layer_name = "Col"; sc = N("ShaderNodeSeparateColor"); L(va.outputs[0], sc.inputs[0])
    os_ = N("ShaderNodeAttribute"); os_.attribute_type = 'OBJECT'; os_.attribute_name = "sonum"
    s1 = N("ShaderNodeMath"); s1.operation = 'MULTIPLY'; L(os_.outputs[2], s1.inputs[0]); s1.inputs[1].default_value = 1.02
    d = N("ShaderNodeMath"); d.operation = 'LESS_THAN'; L(va.outputs[1], d.inputs[0]); L(s1.outputs[0], d.inputs[1])
    em = N("ShaderNodeEmission"); L(cr.outputs[0], em.inputs[0]); em.inputs[1].default_value = 1.0
    tr = N("ShaderNodeBsdfTransparent"); mx = N("ShaderNodeMixShader")
    L(d.outputs[0], mx.inputs[0]); L(em.outputs[0], mx.inputs[1]); L(tr.outputs[0], mx.inputs[2])
    out = N("ShaderNodeOutputMaterial"); L(mx.outputs[0], out.inputs[0])
    return m


def boya(ob, mat):
    ob.data.materials.clear(); ob.data.materials.append(mat)
    if "yuru" not in ob:
        ob["yuru"] = 2.0
    if "sonum" not in ob:
        ob["sonum"] = 0.0


def zemin(boyut=60.0, renk=("6E7F4A", "4E5E36", "2E3824")):
    bpy.ops.mesh.primitive_plane_add(size=boyut)
    z = bpy.context.active_object; z.name = "ONZ_zemin"
    m = mat_kati("m_zemin", renk)
    z.data.materials.append(m)
    z["sonum"] = 0.0
    return z


def karakter(poz=None, yer=(0, 0, 0), don=0.0, ad="ONK"):
    """Oyunun karakteri (masc_vroid.glb), +Y'ye bakar; poz: {kemik: (dünya yönü)} — kemikten çocuğuna giden yön"""
    once = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(KOK, "godot", "assets", "vrm", "masc_vroid.glb"))
    yeni = [o for o in bpy.data.objects if o not in once]
    arm = next(o for o in yeni if o.type == 'ARMATURE')
    for o in yeni:
        if o.type == 'MESH' and o.name.startswith("Icosphere"):
            bpy.data.objects.remove(o)
    yeni = [o for o in bpy.data.objects if o not in once]
    m = mat_kati("m_kar", ("B9B3A6", "6F6A62", "34312E"))
    for o in yeni:
        if o.type == 'MESH':
            for i in range(len(o.data.materials)):
                o.data.materials[i] = m
            o["sonum"] = 0.0
    if poz:
        bpy.context.view_layer.objects.active = arm
        bpy.ops.object.mode_set(mode='POSE')
        cocuk = {}
        for b in arm.data.bones:
            if b.parent:
                cocuk.setdefault(b.parent.name, b.name)
        J = "J_Bip_"
        cocuk.update({J + "R_UpperArm": J + "R_LowerArm", J + "R_LowerArm": J + "R_Hand", J + "R_Hand": J + "R_Middle1",
                      J + "L_UpperArm": J + "L_LowerArm", J + "L_LowerArm": J + "L_Hand", J + "L_Hand": J + "L_Middle1",
                      J + "R_UpperLeg": J + "R_LowerLeg", J + "R_LowerLeg": J + "R_Foot", J + "L_UpperLeg": J + "L_LowerLeg", J + "L_LowerLeg": J + "L_Foot",
                      J + "C_Spine": J + "C_Chest", J + "C_Chest": J + "C_UpperChest", J + "C_UpperChest": J + "C_Neck"})
        for kemik, yon in poz:
            pb = arm.pose.bones[J + kemik]
            ch = arm.pose.bones[cocuk[J + kemik]]
            bpy.context.view_layer.update()
            simdi = (ch.head - pb.head).normalized()
            q = simdi.rotation_difference(Vector(yon).normalized())
            M = pb.matrix.copy()
            h = M.translation.copy()
            R = q.to_matrix().to_4x4() @ Matrix.Translation(-h)
            pb.matrix = Matrix.Translation(h) @ R @ M
            bpy.context.view_layer.update()
        bpy.ops.object.mode_set(mode='OBJECT')
    arm.location = yer
    arm.rotation_euler = (0, 0, math.radians(don))
    bpy.context.view_layer.update()
    return arm


def kemik_dunya(arm, ad):
    bpy.context.view_layer.update()
    pb = arm.pose.bones["J_Bip_" + ad]
    return arm.matrix_world @ pb.head


def sahne_isik(gece):
    sc = bpy.context.scene
    for o in list(bpy.data.objects):
        if o.name.startswith("ONI_"):
            bpy.data.objects.remove(o)
    sc.world = sc.world or bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.012, 0.016, 0.035, 1) if gece else (0.42, 0.58, 0.85, 1)
    bg.inputs[1].default_value = 1.0
    gl = bpy.data.lights.new("ONI_g", 'SUN')
    gl.energy = 0.35 if gece else 3.2
    gl.color = (0.55, 0.65, 1.0) if gece else (1.0, 0.96, 0.88)
    go = bpy.data.objects.new("ONI_g", gl); sc.collection.objects.link(go)
    go.rotation_euler = (math.radians(50), 0, math.radians(35))


def mavi_isik(p, guc=150.0, ad="ONI_m"):
    l = bpy.data.lights.new(ad, 'POINT'); l.energy = guc; l.color = (0.45, 0.75, 1.0); l.shadow_soft_size = 0.05
    o = bpy.data.objects.new(ad, l); bpy.context.scene.collection.objects.link(o); o.location = p
    return o


def kamera(loc, hedef, lens=35.0, ortho=None):
    sc = bpy.context.scene
    cam = sc.camera
    if cam is None:
        cam = bpy.data.objects.new("ONcam", bpy.data.cameras.new("ONcam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = loc
    d = Vector(hedef) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    if ortho:
        cam.data.type = 'ORTHO'; cam.data.ortho_scale = ortho
    else:
        cam.data.type = 'PERSP'; cam.data.lens = lens
    cam.data.clip_start = 0.05; cam.data.clip_end = 500


def ayar(gx=1280, gy=720):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = gx, gy
    sc.eevee.taa_render_samples = 16
    sc.view_settings.view_transform = 'Standard'
    sc.render.film_transparent = False
    # parlama (oyundaki hafif ışıma payı); tam ekran flaş yok
    sc.use_nodes = True
    nt = sc.node_tree
    nt.nodes.clear()
    rl = nt.nodes.new("CompositorNodeRLayers"); gl = nt.nodes.new("CompositorNodeGlare"); co = nt.nodes.new("CompositorNodeComposite")
    gl.glare_type = 'FOG_GLOW'; gl.quality = 'MEDIUM'; gl.threshold = 1.2; gl.size = 6; gl.mix = -0.55
    nt.links.new(rl.outputs[0], gl.inputs[0]); nt.links.new(gl.outputs[0], co.inputs[0])


def cek(yol):
    sc = bpy.context.scene
    sc.render.filepath = yol
    bpy.ops.render.render(write_still=True)
    return yol


def klasor():
    k = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22")
    os.makedirs(k, exist_ok=True)
    return k


def tmp(ad):
    k = os.path.join(KOK, "_tmp", "raiton_v2_on", ad)
    os.makedirs(k, exist_ok=True)
    return k


def hizli_onizle(id_, pal="E", yerlesim=None, kati=None, acilar=None, karakter_poz=None, ek=None):
    """Kısa önizleme: parçalar yan yana (yerlesim {ad: konum}), gece + gündüz; kati {ad: 3 HEX} katı gövde (sahne ışığı)."""
    K = klasor()
    kati = kati or {}
    for o in list(bpy.data.objects):
        if o.type != 'MESH':
            continue
        if o.name in kati:
            boya(o, mat_kati("m_" + o.name, kati[o.name]))
        else:
            boya(o, mat_simsek("m_" + o.name, pal if isinstance(pal, str) else pal.get(o.name, "E")))
    for ad, p in (yerlesim or {}).items():
        if ad in bpy.data.objects:
            bpy.data.objects[ad].location = p
    zemin(40)
    if karakter_poz is not None:
        karakter(karakter_poz)
    if ek:
        ek()
    ayar(1280, 720)
    for gece in (False, True):
        sahne_isik(gece)
        mavi_isik((0, -1, 2.5), 80 if gece else 20)
        for ad, loc, hd, lens in (acilar or [("on", (0, -6, 2.0), (0, 0, 1.0), 30)]):
            kamera(loc, hd, lens=lens)
            cek(os.path.join(K, "BLENDER_%s_%s_%s.png" % (id_, ad, "gece" if gece else "gunduz")))
    print("ONIZLEME_HAZIR", id_)
