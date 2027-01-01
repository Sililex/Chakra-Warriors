# Raiton v2 kart 001-010 yardımcıları (yalnız şekil kurma araçları + önizleme; her tekniğin şekli kendi betiğinde kurulur).
# Eksen (v2_kit ile aynı): Blender +Y = tekniğin önü (Godot -Z), +Z yukarı (Godot +Y).
# Köşe rengi (Raiton rehberi): R = kökten uca (gölgelendiricide yuru ile açılır), G = dal yoğunluğu (1 ana omurga, 0.45 çatal, 0 ince lif),
# B = faz (kırık titreşiminin tohumu), A = çözülme sırası (düşük önce söner).
# Kanal kesiti: üçgen prizma; her yüz ayrı şerit (UV.y 0 → 1 kesit: koyu kontur / ana / beyaz çekirdek), orta sıra dışa sırt.
# Kanal nesneleri "sert_*" adlı: dışa aktarımda bölünmez (kırıklar keskin kalır); düzgünlük kendi sık kesitiyle.
import bpy, math, random, os
from mathutils import Vector, Matrix, noise
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import nesne, KOK


class YapA:
    def __init__(s):
        s.V, s.F, s.R, s.G, s.B, s.A, s.UV = [], [], [], [], [], [], []

    def nokta(s, p, r, g, b, uv, a=1.0):
        s.V.append(Vector(p)); s.R.append(r); s.G.append(g); s.B.append(b); s.UV.append(uv); s.A.append(a)
        return len(s.V) - 1

    def ekle(s, o):
        n = len(s.V)
        s.V += o.V; s.R += o.R; s.G += o.G; s.B += o.B; s.A += o.A; s.UV += o.UV
        s.F += [tuple(i + n for i in f) for f in o.F]

    def donustur(s, M, kay=(0, 0, 0)):
        M = Matrix(M) if not isinstance(M, Matrix) else M
        for i, v in enumerate(s.V):
            s.V[i] = M @ v + Vector(kay)
        if M.determinant() < 0:
            s.F = [tuple(reversed(f)) for f in s.F]
        return s

    def kur(s, ad, sert=True):
        ob = nesne(ad, s.V, s.F, s.R, s.G, s.B, s.UV, A=s.A)
        if sert:
            ob["sert"] = 1
        return ob


def don(x=0.0, y=0.0, z=0.0):
    """derece: X, Y, Z sırasıyla"""
    return (Matrix.Rotation(math.radians(z), 3, 'Z') @ Matrix.Rotation(math.radians(y), 3, 'Y')
            @ Matrix.Rotation(math.radians(x), 3, 'X'))


def dik_cift(t):
    t = Vector(t).normalized()
    ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
    a = t.cross(ref).normalized()
    return a, t.cross(a).normalized()


def zikzak(p0, p1, kirik=6, sapma=0.12, tohum=0, ara=3, yan=None, duzlem=None):
    """Kök ve uç sabit kırık yol. kirik: ana kırık sayısı, sapma: boyun oranı olarak yana kaçış (işaret dönüşümlü: zikzak),
    ara: kırıklar arası düz ara nokta. duzlem: verilirse sapma yalnız bu yönde (yere yatık kanal)."""
    rnd = random.Random(tohum)
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    L = d.length
    a, b = dik_cift(d)
    if yan is not None:
        a = Vector(yan).normalized()
        b = d.normalized().cross(a).normalized()
    keys = [p0]
    isaret = 1.0 if rnd.random() < 0.5 else -1.0
    for i in range(1, kirik):
        u = (i + rnd.uniform(-0.28, 0.28)) / kirik
        zarf = math.sin(math.pi * u) ** 0.6
        sa = isaret * rnd.uniform(0.45, 1.0)
        sb = rnd.uniform(-0.6, 0.6) if duzlem is None else 0.0
        keys.append(p0 + d * u + (a * sa + b * sb) * sapma * L * zarf)
        isaret = -isaret
    keys.append(p1)
    pts = []
    for k in range(len(keys) - 1):
        for j in range(ara):
            pts.append(keys[k].lerp(keys[k + 1], j / ara))
    pts.append(p1)
    return pts


def yay_yolu(merkez, yaricap, a0, a1, n=40, kirik_sapma=0.0, tohum=0, z_fn=None, ara=2):
    """Yatay (XY düzlemi) yay; kirik_sapma > 0 ise yarıçap kırık kırık oynar"""
    rnd = random.Random(tohum)
    keys = []
    k = max(3, n // ara)
    isaret = 1.0
    for i in range(k + 1):
        u = i / k
        a = a0 + (a1 - a0) * u
        r = yaricap * (1.0 + (isaret * rnd.uniform(0.3, 1.0) * kirik_sapma if 0 < i < k else 0.0))
        isaret = -isaret
        z = z_fn(u) if z_fn else 0.0
        keys.append(Vector(merkez) + Vector((math.cos(a) * r, math.sin(a) * r, z)))
    pts = []
    for i in range(len(keys) - 1):
        for j in range(ara):
            pts.append(keys[i].lerp(keys[i + 1], j / ara))
    pts.append(keys[-1])
    return pts


def prizma(pts, gen, G=1.0, B=0.0, r0=0.0, r1=1.0, A=None, kenar=3, sirt=0.32, yassi=1.0, uc=0.0, kapa=True, yan=None):
    """pts boyunca üçgen (kenar) kesitli kanal. gen(u) -> yarı genişlik (m). Her yüz ayrı şerit: UV.y 0 kenar → 0.5 sırt → 1 kenar.
    R = r0 → r1 (kökten uca), A(u) ya da sabit (çözülme sırası). yassi < 1: kesit yatık (yere yakın şerit).
    uc > 0: uç noktası bu kadar ileri uzar ve sivrilir. yan: kesitin sabit yan ekseni (yatay halkalarda yukarı)."""
    y = YapA()
    n = len(pts)
    if n < 2:
        return y
    rows = []
    t0 = (pts[1] - pts[0]).normalized()
    if yan is not None:
        nrm = Vector(yan).normalized()
    else:
        ref = Vector((0, 0, 1)) if abs(t0.z) < 0.9 else Vector((1, 0, 0))
        nrm = (ref - t0 * ref.dot(t0)).normalized()
    for i in range(n):
        u = i / (n - 1)
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        if yan is None:
            nrm = (nrm - t * nrm.dot(t)).normalized()
        else:
            nrm = (Vector(yan) - t * Vector(yan).dot(t)).normalized()
        bn = t.cross(nrm).normalized()
        w = gen(u)
        rr = r0 + (r1 - r0) * u
        aa = A(u) if callable(A) else (1.0 if A is None else A)
        ring = []
        for k in range(kenar):
            q0 = k / kenar * math.tau + math.pi / 2
            q1 = (k + 1) / kenar * math.tau + math.pi / 2
            qm = (q0 + q1) * 0.5
            c0 = pts[i] + (nrm * math.sin(q0) * yassi + bn * math.cos(q0)) * w
            c1 = pts[i] + (nrm * math.sin(q1) * yassi + bn * math.cos(q1)) * w
            cm = pts[i] + (nrm * math.sin(qm) * yassi + bn * math.cos(qm)) * w * (math.cos(math.pi / kenar) + sirt)
            ring.append((y.nokta(c0, rr, G, B, (u, 0.0), aa), y.nokta(cm, rr, G, B, (u, 0.5), aa), y.nokta(c1, rr, G, B, (u, 1.0), aa)))
        rows.append(ring)
    for i in range(n - 1):
        for k in range(kenar):
            a, b = rows[i][k], rows[i + 1][k]
            y.F.append((a[0], b[0], b[1], a[1]))
            y.F.append((a[1], b[1], b[2], a[2]))
    if kapa:
        # uç: her yüzün üç köşesi tek sivri noktada birleşir (yüz başına ayrı köşe: kesit bantları uca kadar sürer)
        tn = (pts[-1] - pts[-2]).normalized()
        aa = A(1.0) if callable(A) else (1.0 if A is None else A)
        for k in range(kenar):
            uc_p = y.nokta(pts[-1] + tn * max(uc, gen(1.0) * 1.5), r1, G, B, (1.0, 0.5), aa)
            a = rows[-1][k]
            y.F.append((a[0], uc_p, a[1]))
            y.F.append((a[1], uc_p, a[2]))
        t0 = (pts[1] - pts[0]).normalized()
        aa0 = A(0.0) if callable(A) else (1.0 if A is None else A)
        for k in range(kenar):
            kb = y.nokta(pts[0] - t0 * gen(0.0) * 1.2, r0, G, B, (0.0, 0.5), aa0)
            a = rows[0][k]
            y.F.append((a[1], kb, a[0]))
            y.F.append((a[2], kb, a[1]))
    return y


def sivri(kalin, uc_oran=0.12, kok_oran=0.75):
    """Kalınlık profili: kökte kok_oran, ortada 1, uca doğru incelir (uçta uc_oran)"""
    def f(u):
        if u < 0.15:
            return kalin * (kok_oran + (1.0 - kok_oran) * u / 0.15)
        return kalin * (1.0 - (1.0 - uc_oran) * ((u - 0.15) / 0.85) ** 1.3)
    return f


def dallar(y, ana, adet, boy, kalin, tohum, G=0.45, B=0.3, u_ara=(0.15, 0.85), ac=(25, 60), r_ana=(0.0, 1.0), kirik=3,
           sapma=0.18, yon_fn=None, alt_lif=0, A=None):
    """ana yol (pts) üstünden çatallar: her çatalın R'si ana yoldaki doğuş noktasından başlar (ana kanal o noktaya varınca açılır).
    yon_fn(p, t, rnd) -> çatal yönü (yoksa teğete göre ac derece açıyla rastgele). alt_lif: her çatalın ince lif sayısı (G=0)."""
    rnd = random.Random(tohum)
    n = len(ana)
    for i in range(adet):
        u = rnd.uniform(*u_ara)
        k = min(n - 2, int(u * (n - 1)))
        p = ana[k]
        t = (ana[k + 1] - ana[k]).normalized()
        if yon_fn:
            d = Vector(yon_fn(p, t, rnd)).normalized()
        else:
            a, b = dik_cift(t)
            q = rnd.uniform(0, math.tau)
            yanv = a * math.cos(q) + b * math.sin(q)
            ang = math.radians(rnd.uniform(*ac))
            d = (t * math.cos(ang) + yanv * math.sin(ang)).normalized()
        L = boy * rnd.uniform(0.6, 1.0)
        yol = zikzak(p, p + d * L, kirik=kirik, sapma=sapma, tohum=rnd.randint(0, 99999), ara=3)
        rk = r_ana[0] + (r_ana[1] - r_ana[0]) * u
        re = min(1.0, rk + 0.25 * L / max(boy, 1e-3))
        y.ekle(prizma(yol, sivri(kalin, 0.1, 0.9), G=G, B=B + rnd.random() * 0.4, r0=rk, r1=re,
                      A=(lambda uu, a0=(A if A is not None else 0.0): a0 + 0.6 * (1.0 - uu))))
        for j in range(alt_lif):
            u2 = rnd.uniform(0.3, 0.8)
            k2 = min(len(yol) - 2, int(u2 * (len(yol) - 1)))
            p2 = yol[k2]
            a, b = dik_cift(d)
            q = rnd.uniform(0, math.tau)
            d2 = (d * 0.6 + (a * math.cos(q) + b * math.sin(q)) * 0.8).normalized()
            L2 = L * rnd.uniform(0.25, 0.45)
            yol2 = zikzak(p2, p2 + d2 * L2, kirik=2, sapma=0.2, tohum=rnd.randint(0, 99999), ara=2)
            y.ekle(prizma(yol2, sivri(kalin * 0.4, 0.1, 1.0), G=0.0, B=B + rnd.random() * 0.4, r0=rk + (re - rk) * u2, r1=re,
                          A=lambda uu: 0.2 * (1.0 - uu)))
    return y


# ------------------------------------------------------------------ zemin izi dokusu (Lichtenberg dalları)
def lichtenberg(S, kollar, tohum, koyu=(0.05, 0.06, 0.09), kenar=(0.13, 0.16, 0.24), damar=(0.55, 0.78, 1.0), kalin=2.2, damar_oran=0.35):
    """S x S RGBA: kollar = [(x0, y0, x1, y1, dal_sayisi)] (0..1 uv). Koyu yanık çizgi + içinde ince açık cam damar; kenar tek ton.
    Üç keskin ton, yumuşak geçiş yok."""
    rnd = random.Random(tohum)
    seg = []

    def kol(x0, y0, x1, y1, w, derin, dal):
        pts = [(x0, y0)]
        n = 7
        for i in range(1, n + 1):
            u = i / n
            jx = (rnd.random() - 0.5) * 0.06 * (1 - u * 0.3)
            jy = (rnd.random() - 0.5) * 0.06 * (1 - u * 0.3)
            pts.append((x0 + (x1 - x0) * u + jx, y0 + (y1 - y0) * u + jy))
        for i in range(n):
            seg.append((pts[i], pts[i + 1], w * (1.0 - 0.6 * i / n)))
        if derin < 3:
            for _ in range(dal):
                i = rnd.randint(1, n - 1)
                px, py = pts[i]
                dx, dy = x1 - x0, y1 - y0
                L = math.hypot(dx, dy) * rnd.uniform(0.25, 0.45)
                q = math.atan2(dy, dx) + rnd.choice((-1, 1)) * rnd.uniform(0.4, 1.0)
                kol(px, py, px + math.cos(q) * L, py + math.sin(q) * L, w * 0.6, derin + 1, max(0, dal - 1))
    for k in kollar:
        kol(k[0], k[1], k[2], k[3], kalin, 0, k[4])
    px = [0.0] * (S * S * 4)
    for (a, b, w) in seg:
        ax, ay = a[0] * S, a[1] * S
        bx, by = b[0] * S, b[1] * S
        x0, x1 = int(max(0, min(ax, bx) - w - 2)), int(min(S - 1, max(ax, bx) + w + 2))
        y0, y1 = int(max(0, min(ay, by) - w - 2)), int(min(S - 1, max(ay, by) + w + 2))
        dx, dy = bx - ax, by - ay
        LL = max(1e-6, dx * dx + dy * dy)
        for yy in range(y0, y1 + 1):
            for xx in range(x0, x1 + 1):
                t = max(0.0, min(1.0, ((xx - ax) * dx + (yy - ay) * dy) / LL))
                d = math.hypot(xx - ax - dx * t, yy - ay - dy * t)
                i = (yy * S + xx) * 4
                if d <= w * damar_oran and w > 1.2:
                    px[i:i + 4] = [damar[0], damar[1], damar[2], 1.0]
                elif d <= w:
                    if px[i + 3] < 0.99 or px[i] < damar[0] * 0.9:
                        px[i:i + 4] = [koyu[0], koyu[1], koyu[2], 0.95]
                elif d <= w + 1.6 and px[i + 3] < 0.5:
                    px[i:i + 4] = [kenar[0], kenar[1], kenar[2], 0.6]
    return (S, px)


# ------------------------------------------------------------------ önizleme (oyundaki simsek gölgelendiricisinin kaba eşi)
def _hx(h):
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


PAL = {
    "E": ["225BD7", "64CFFF", "E8FCFF"], "A": ["224CB8", "4FAFFF", "CBF9FF"], "J": ["335978", "6AD4FF", "EDFAFF"],
    "B": ["090B16", "202344", "B9E6FF"], "V": ["482184", "AC61FF", "F5DFFF"], "G": ["263C67", "559CED", "D9F5FF"],
    "D": ["1656A4", "40C9EF", "D6FFFF"], "F": ["303856", "8497BF", "DDEBFF"], "L": ["B87117", "FFD647", "FFF6D0"],
}


def simsek_mat(ad, pal):
    """bant: m = 1-|2v-1|; m<0.22 koyu kontur, sonra ana, m > 0.62-G*0.12 beyaz çekirdek (HDR 1.6). Değerler YURU / SONUM düğümlerinden:
    R > yuru ya da A + G*0.6 < sonum*1.6 kesilir (saydam)."""
    c0, c1, c2 = [_hx(h) for h in (PAL[pal] if isinstance(pal, str) else pal)]
    mat = bpy.data.materials.new("s_" + ad)
    mat.use_nodes = True
    try:
        mat.surface_render_method = 'DITHERED'
    except Exception:
        pass
    nt = mat.node_tree
    nt.nodes.clear()
    L = nt.links.new
    M = lambda op, a=None, b=None: _mth(nt, op, a, b)
    uv = nt.nodes.new("ShaderNodeUVMap"); uv.uv_map = "UV"
    sx = nt.nodes.new("ShaderNodeSeparateXYZ"); L(uv.outputs[0], sx.inputs[0])
    vc = nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"
    sc = nt.nodes.new("ShaderNodeSeparateColor"); L(vc.outputs["Color"], sc.inputs[0])
    v2 = M('MULTIPLY_ADD', sx.outputs[1], None); v2.inputs[1].default_value = 2.0; v2.inputs[2].default_value = -1.0
    ab = M('ABSOLUTE', v2.outputs[0])
    m = M('SUBTRACT', None, ab.outputs[0]); m.inputs[0].default_value = 1.0
    ana = M('GREATER_THAN', m.outputs[0]); ana.inputs[1].default_value = 0.2
    # oyundaki r01 gölgelendiricisi: beyaz çekirdek yerel (kökte geniş, uca doğru daralır, uçta yalnız mavi)
    e0 = M('MULTIPLY_ADD', sc.outputs[1]); e0.inputs[1].default_value = -0.1; e0.inputs[2].default_value = 0.55
    esik = M('MULTIPLY_ADD', sc.outputs[0]); esik.inputs[1].default_value = 0.32; L(e0.outputs[0], esik.inputs[2])
    cek = M('GREATER_THAN', m.outputs[0], esik.outputs[0])
    mx1 = nt.nodes.new("ShaderNodeMix"); mx1.data_type = 'RGBA'
    L(ana.outputs[0], mx1.inputs[0]); mx1.inputs[6].default_value = (*c0, 1); mx1.inputs[7].default_value = (*c1, 1)
    mx2 = nt.nodes.new("ShaderNodeMix"); mx2.data_type = 'RGBA'
    L(cek.outputs[0], mx2.inputs[0]); L(mx1.outputs[2], mx2.inputs[6]); mx2.inputs[7].default_value = (c2[0] * 1.6, c2[1] * 1.6, c2[2] * 1.6, 1)
    em = nt.nodes.new("ShaderNodeEmission"); L(mx2.outputs[2], em.inputs["Color"])
    # kesme: yuru - R >= 0 ve A + 0.6G - 1.6 sonum >= 0
    yv = nt.nodes.new("ShaderNodeValue"); yv.name = "YURU"; yv.outputs[0].default_value = 2.0
    sv = nt.nodes.new("ShaderNodeValue"); sv.name = "SONUM"; sv.outputs[0].default_value = 0.0
    d1 = M('SUBTRACT', yv.outputs[0], sc.outputs[0])
    aa = nt.nodes.new("ShaderNodeVertexColor"); aa.layer_name = "Col"
    g6 = M('MULTIPLY_ADD', sc.outputs[1]); g6.inputs[1].default_value = 0.6; L(aa.outputs["Alpha"], g6.inputs[2])
    s16 = M('MULTIPLY', sv.outputs[0]); s16.inputs[1].default_value = 1.6
    d2 = M('SUBTRACT', g6.outputs[0], s16.outputs[0])
    dm = M('MINIMUM', d1.outputs[0], d2.outputs[0])
    gor = M('GREATER_THAN', dm.outputs[0]); gor.inputs[1].default_value = 0.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader"); L(gor.outputs[0], mix.inputs[0]); L(tr.outputs[0], mix.inputs[1]); L(em.outputs[0], mix.inputs[2])
    out = nt.nodes.new("ShaderNodeOutputMaterial"); L(mix.outputs[0], out.inputs[0])
    return mat


def _mth(nt, op, a=None, b=None):
    n = nt.nodes.new("ShaderNodeMath"); n.operation = op
    if a is not None:
        nt.links.new(a, n.inputs[0])
    if b is not None:
        nt.links.new(b, n.inputs[1])
    return n


def duz_mat(ad, renk, isik=True):
    mat = bpy.data.materials.new("d_" + ad)
    mat.use_nodes = True
    nt = mat.node_tree
    bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*_hx(renk), 1)
    bs.inputs["Roughness"].default_value = 0.85
    return mat


def deger(ob, yuru=None, sonum=None):
    for m in ob.data.materials:
        if m and m.node_tree:
            if yuru is not None and "YURU" in m.node_tree.nodes:
                m.node_tree.nodes["YURU"].outputs[0].default_value = yuru
            if sonum is not None and "SONUM" in m.node_tree.nodes:
                m.node_tree.nodes["SONUM"].outputs[0].default_value = sonum


def boya(eslem, varsayilan="E"):
    """eslem: {ad_öneki: palet}"""
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH' or ob.name.startswith("_"):
            continue
        pal = varsayilan
        for on, p in eslem.items():
            if ob.name.startswith(on):
                pal = p
        ob.data.materials.clear()
        ob.data.materials.append(simsek_mat(ob.name, pal))


def ucgen_say(onek=None):
    t = {}
    for ob in bpy.context.scene.objects:
        if ob.type == 'MESH' and not ob.name.startswith("_") and (onek is None or ob.name.startswith(onek)):
            ob.data.calc_loop_triangles()
            t[ob.name] = len(ob.data.loop_triangles)
    return t


# ------------------------------------------------------------------ sahne: zemin, kaba insan (ölçek), gündüz / gece
def _kapsul(ad, a, b, r, mat):
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, location=(a + b) * 0.5, vertices=14)
    o = bpy.context.active_object
    o.name = ad
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    o.data.materials.append(mat)
    for p in (a, b):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=p, segments=14, ring_count=7)
        s = bpy.context.active_object
        s.name = ad + "_e"
        s.data.materials.append(mat)
    return o


def insan(eklemler, mat=None):
    """eklemler: {ad: (x,y,z)} — kaba ölçek mankeni (dışa aktarılmaz; adlar '_' ile başlar).
    Gerekli: bas, boyun, kalca, omuz_R/L, dirsek_R/L, el_R/L, diz_R/L, ayak_R/L"""
    mat = mat or duz_mat("_insan", "5E6470")
    e = {k: Vector(v) for k, v in eklemler.items()}
    _kapsul("_govde", e["kalca"], e["boyun"], 0.16, mat)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.13, location=e["bas"], segments=16, ring_count=8)
    bpy.context.active_object.name = "_bas"
    bpy.context.active_object.data.materials.append(mat)
    for s in ("R", "L"):
        _kapsul("_ukol" + s, e["omuz_" + s], e["dirsek_" + s], 0.055, mat)
        _kapsul("_akol" + s, e["dirsek_" + s], e["el_" + s], 0.045, mat)
        _kapsul("_ubac" + s, e["kalca"] + Vector((0.1 if s == "R" else -0.1, 0, 0)), e["diz_" + s], 0.075, mat)
        _kapsul("_abac" + s, e["diz_" + s], e["ayak_" + s], 0.06, mat)
        _kapsul("_omuz" + s, e["boyun"] + Vector((0, 0, -0.05)), e["omuz_" + s], 0.06, mat)


def zemin(boy=40.0, renk="6F8A52"):
    bpy.ops.mesh.primitive_plane_add(size=boy, location=(0, 0, -0.002))
    z = bpy.context.active_object
    z.name = "_zemin"
    z.data.materials.append(duz_mat("_zemin", renk))
    return z


def isik_kur(gece=False, el_isik=None):
    sc = bpy.context.scene
    for ob in list(sc.objects):
        if ob.type == 'LIGHT':
            bpy.data.objects.remove(ob)
    ld = bpy.data.lights.new("gunes", 'SUN')
    ld.energy = 0.25 if gece else 3.4
    ld.color = (0.55, 0.65, 1.0) if gece else (1.0, 0.95, 0.86)
    lo = bpy.data.objects.new("gunes", ld)
    sc.collection.objects.link(lo)
    lo.rotation_euler = (math.radians(50), math.radians(-8), math.radians(-35 if not gece else 140))
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.012, 0.016, 0.035, 1) if gece else (0.42, 0.52, 0.66, 1)
    bg.inputs[1].default_value = 0.5 if gece else 0.6
    sc.world = w
    if el_isik is not None:
        pl = bpy.data.lights.new("el_isik", 'POINT')
        pl.energy = 60.0 if gece else 25.0
        pl.color = (0.45, 0.75, 1.0)
        pl.shadow_soft_size = 0.05
        po = bpy.data.objects.new("el_isik", pl)
        sc.collection.objects.link(po)
        po.location = el_isik


def render_ayar(x=1280, y=720):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = x, y
    sc.render.film_transparent = False
    sc.eevee.taa_render_samples = 16
    sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.get("cam")
    if cam is None:
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        sc.collection.objects.link(cam)
    sc.camera = cam
    return cam


def kamera(cam, loc, hedef, persp=True, olcek=6.0, lens=40.0):
    cam.location = loc
    cam.rotation_euler = (Vector(hedef) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'PERSP' if persp else 'ORTHO'
    cam.data.lens = lens
    cam.data.ortho_scale = olcek
    cam.data.clip_start = 0.02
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


def serit(ad, dosyalar, sutun=None, etiket=None):
    """Kareleri tek ızgara görüntüde birleştir (numpy)"""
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
        y0 = (satir - 1 - r) * h
        tuval[y0:y0 + h, c * w:(c + 1) * w] = im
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
