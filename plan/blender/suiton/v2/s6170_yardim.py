# Suiton v2 kartları 061-070 için Blender yardımcıları (Suiton rehberi 2026-12-22).
# Yalnız şekil kurma araçları + ışık bantlı önizleme; her tekniğin şekli kendi betiğinde (plan/blender/suiton/v2/<id>.py).
# Eksen: Blender +Y = tekniğin önü (Godot -Z), +Z = yukarı (Godot +Y).
# Köşe rengi (suiton_v2/ortak.gd): R = kökten uca esneme (0 kök, 1 uç), G = köpük (>=0.6 yalnız kırılan / kesik kenar), B = faz, A = çözülme sırası
# (A küçük olan önce dağılır). UV: u = akış yönü, v = çevre.
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import nesne, disa_aktar, KOK, PALET, basla   # noqa: F401
import bpy
from mathutils import Vector, Matrix, noise


class S:
    """Suiton köşe yapıcı: V F R G B A UV"""
    def __init__(s):
        s.V, s.F, s.R, s.G, s.B, s.A, s.UV = [], [], [], [], [], [], []

    def n(s, p, r=0.0, g=0.0, b=0.0, a=1.0, uv=(0.0, 0.0)):
        s.V.append(Vector(p)); s.R.append(r); s.G.append(g); s.B.append(b); s.A.append(a); s.UV.append(uv)
        return len(s.V) - 1

    def ekle(s, o):
        k = len(s.V)
        s.V += [Vector(v) for v in o.V]; s.R += o.R; s.G += o.G; s.B += o.B; s.A += o.A; s.UV += o.UV
        s.F += [tuple(i + k for i in f) for f in o.F]
        return s

    def don(s, fn):
        s.V = [Vector(fn(Vector(v))) for v in s.V]
        return s

    def renk(s, fn):
        """fn(p, r, g, b, a) -> (r, g, b, a)"""
        for i, p in enumerate(s.V):
            s.R[i], s.G[i], s.B[i], s.A[i] = fn(p, s.R[i], s.G[i], s.B[i], s.A[i])
        return s

    def kur(s, ad, sert=False):
        ob = nesne(ad, s.V, s.F, s.R, s.G, s.B, s.UV, s.A)
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)   # yüz yönleri tutarlı, dışa (ışık bantları doğru düşsün)
        bm.to_mesh(ob.data)
        bm.free()
        for p in ob.data.polygons:
            p.use_smooth = True
        if sert:
            ob["sert"] = 1
        return ob


def supur(yol, kesit, m=10, renk=None, kapa=(True, True), b=None, ilk_nrm=None, nrm_fn=None):
    """Eğri boyunca süpürülen gövde. yol: Vector listesi; kesit(u, a) -> (x, y) (paralel taşıma çerçevesinde; a 0..2pi);
    renk(u, a, p) -> (g, a) (köpük, çözülme). R = u. Uçlar kapanır (sivri uç / küt kök)."""
    y = S()
    n = len(yol)
    b = random.random() if b is None else b
    t0 = (yol[1] - yol[0]).normalized()
    ref = Vector(ilk_nrm) if ilk_nrm else (Vector((0, 0, 1)) if abs(t0.z) < 0.9 else Vector((1, 0, 0)))
    nrm = (ref - t0 * ref.dot(t0)).normalized()
    hl = []
    for i in range(n):
        u = i / (n - 1)
        t = (yol[min(i + 1, n - 1)] - yol[max(i - 1, 0)]).normalized()
        if nrm_fn:
            nrm = Vector(nrm_fn(u, yol[i]))
        nrm = (nrm - t * nrm.dot(t)).normalized()
        bn = t.cross(nrm).normalized()
        hk = []
        for j in range(m):
            a = j / m * math.tau
            x, z = kesit(u, a)
            p = yol[i] + nrm * x + bn * z
            g, al = renk(u, a, p) if renk else (0.0, 1.0)
            hk.append(y.n(p, u, g, b, al, (u, j / m)))
        hl.append(hk)
    for i in range(n - 1):
        for j in range(m):
            y.F.append((hl[i][j], hl[i][(j + 1) % m], hl[i + 1][(j + 1) % m], hl[i + 1][j]))
    if kapa[1]:
        g, al = renk(1.0, 0.0, yol[-1]) if renk else (0.0, 1.0)
        uc = y.n(yol[-1] + (yol[-1] - yol[-2]) * 0.35, 1.0, g, b, al, (1.0, 0.5))
        for j in range(m):
            y.F.append((hl[-1][j], hl[-1][(j + 1) % m], uc))
    if kapa[0]:
        g, al = renk(0.0, 0.0, yol[0]) if renk else (0.0, 1.0)
        kb = y.n(yol[0] - (yol[1] - yol[0]) * 0.35, 0.0, g, b, al, (0.0, 0.5))
        for j in range(m):
            y.F.append((hl[0][(j + 1) % m], hl[0][j], kb))
    return y


def donel(profil, m=16, renk=None, b=None, kapa_ust=True, kapa_alt=False, dalga=None):
    """Z ekseni çevresinde döndürülmüş profil. profil: [(r, z)] yukarıdan aşağı; dalga(a, i) -> r çarpanı (taraklı kenar).
    renk(i_oran, a, p) -> (r, g, a)."""
    y = S()
    b = random.random() if b is None else b
    hl = []
    np_ = len(profil)
    for i, (r, z) in enumerate(profil):
        w = i / (np_ - 1)
        hk = []
        for j in range(m):
            a = j / m * math.tau
            rr = r * (dalga(a, w) if dalga else 1.0)
            p = Vector((math.cos(a) * rr, math.sin(a) * rr, z))
            rv, g, al = renk(w, a, p) if renk else (w, 0.0, 1.0)
            hk.append(y.n(p, rv, g, b, al, (w, j / m)))
        hl.append(hk)
    for i in range(np_ - 1):
        for j in range(m):
            y.F.append((hl[i][j], hl[i + 1][j], hl[i + 1][(j + 1) % m], hl[i][(j + 1) % m]))
    if kapa_ust and profil[0][0] > 1e-4:
        c = y.n((0, 0, profil[0][1]), 0.0, 0.0, b, 1.0, (0, 0.5))
        for j in range(m):
            y.F.append((hl[0][(j + 1) % m], hl[0][j], c))
    if kapa_alt and profil[-1][0] > 1e-4:
        c = y.n((0, 0, profil[-1][1]), 1.0, 0.0, b, 1.0, (1, 0.5))
        for j in range(m):
            y.F.append((hl[-1][j], hl[-1][(j + 1) % m], c))
    return y


def levha(w0, w1, boy, kal, nu=6, nv=4, renk=None, b=None, kivir=0.0, sivri=1.0):
    """Kalın, sivrilen yaprak / pul / dil: kök (y=0) genişliği w0, uç w1, boy Y boyunca, kalınlık kal (Z). Çift yüzlü kapalı kutu.
    kivir: uca doğru yukarı (+Z) kıvrılma. renk(u, v, p) -> (g, a)"""
    y = S()
    b = random.random() if b is None else b
    ust, alt = [], []
    for i in range(nu + 1):
        u = i / nu
        w = (w0 + (w1 - w0) * u ** sivri) * 0.5
        ru, ra = [], []
        for j in range(nv + 1):
            v = j / nv * 2 - 1
            x = v * w
            zc = kivir * u * u - 0.15 * kal * 0  # orta çizgi
            th = kal * 0.5 * (1 - v * v) ** 0.5 * (1 - 0.7 * u)
            p0 = Vector((x, boy * u, zc + th))
            p1 = Vector((x, boy * u, zc - th))
            g, al = renk(u, v, p0) if renk else (0.0, 1.0)
            ru.append(y.n(p0, u, g, b, al, (u, (v + 1) / 4)))
            if j in (0, nv):
                ra.append(ru[-1])   # kenar ortak köşe: dikiş yok
            else:
                ra.append(y.n(p1, u, g, b, al, (u, 0.5 + (v + 1) / 4)))
        ust.append(ru); alt.append(ra)
    for i in range(nu):
        for j in range(nv):
            y.F.append((ust[i][j], ust[i + 1][j], ust[i + 1][j + 1], ust[i][j + 1]))
            y.F.append((alt[i][j], alt[i][j + 1], alt[i + 1][j + 1], alt[i + 1][j]))
    for i in (0, nu):   # kök ve uç kapağı
        for j in range(1, nv - 1):
            if i == 0:
                y.F.append((ust[0][j], ust[0][j + 1], alt[0][j + 1], alt[0][j]))
            else:
                y.F.append((ust[nu][j + 1], ust[nu][j], alt[nu][j], alt[nu][j + 1]))
        if i == 0:
            y.F.append((ust[0][0], ust[0][1], alt[0][1]))
            y.F.append((ust[0][nv - 1], ust[0][nv], alt[0][nv - 1]))
        else:
            y.F.append((ust[nu][1], ust[nu][0], alt[nu][1]))
            y.F.append((ust[nu][nv], ust[nu][nv - 1], alt[nu][nv - 1]))
    return y


def puruz(y, guc=0.03, olcek=3.0, ev=0.0):
    """organik yüzey kıpırtısı (yumuşak, gürültü sisi değil: geniş dalga)"""
    def f(p):
        return p + Vector((noise.noise(p * olcek + Vector((ev, 0, 0))), noise.noise(p * olcek + Vector((0, ev + 3.1, 0))),
                           noise.noise(p * olcek + Vector((1.7, 0, ev + 4.4))))) * guc
    return y.don(f)


def islak_doku(S_=128, tohum=1.0, koyu=(0.10, 0.16, 0.20)):
    """kısa ıslak leke dokusu (düzensiz kenar, ortası koyu)"""
    px = [0.0] * (S_ * S_ * 4)
    for yy in range(S_):
        for xx in range(S_):
            x = xx / S_ * 2 - 1; z = yy / S_ * 2 - 1
            r = math.hypot(x, z); a = math.atan2(z, x)
            sinir = 0.7 + 0.15 * noise.noise(Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, tohum))) + 0.06 * math.sin(a * 6 + tohum)
            i = (yy * S_ + xx) * 4
            if r < sinir:
                k = r / sinir
                px[i:i + 4] = [koyu[0], koyu[1], koyu[2], 0.75 if k < 0.8 else 0.5]
            elif r < sinir + 0.14 and noise.noise(Vector((x * 7, z * 7, tohum + 2))) > 0.15:
                px[i:i + 4] = [koyu[0], koyu[1], koyu[2], 0.45]
    return (S_, px)


def _hx(h):
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


def onizle_su(id_, aile="sW", yerlesim=None, acilar=None, renkler=None, isik=(0.45, -0.35, 0.82), zemin=None):
    """Oyundaki su gölgelendiricisinin kaba eşi: N·L'den 3 keskin bant + G >= 0.6 köpük. Kamera dönmez (yukarı ekseni sabit)."""
    renkler = renkler or {}
    L = Vector(isik).normalized()
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH' or "Col" not in ob.data.color_attributes:
            continue
        pal = PALET[renkler.get(ob.name, aile)]   # açık, ana, koyu
        mat = bpy.data.materials.new("m_" + ob.name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        lk = nt.links.new
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        dt = nt.nodes.new("ShaderNodeVectorMath"); dt.operation = 'DOT_PRODUCT'
        dt.inputs[1].default_value = tuple(L)
        lk(geo.outputs["Normal"], dt.inputs[0])
        mp = nt.nodes.new("ShaderNodeMapRange")
        mp.inputs["From Min"].default_value = -1.0; mp.inputs["From Max"].default_value = 1.0
        lk(dt.outputs["Value"], mp.inputs["Value"])
        cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
        el = cr.color_ramp.elements
        el[0].position = 0.0; el[0].color = (*_hx(pal[2]), 1)
        el[1].position = 0.45; el[1].color = (*_hx(pal[1]), 1)
        e3 = el.new(0.81)
        c2 = _hx(pal[0]); c1 = _hx(pal[1])
        e3.color = (*(c1[k] * 0.55 + c2[k] * 0.45 for k in range(3)), 1)
        lk(mp.outputs["Result"], cr.inputs[0])
        at = nt.nodes.new("ShaderNodeVertexColor"); at.layer_name = "Col"
        sp = nt.nodes.new("ShaderNodeSeparateColor"); lk(at.outputs["Color"], sp.inputs[0])
        gt = nt.nodes.new("ShaderNodeMath"); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.6
        lk(sp.outputs[1], gt.inputs[0])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'
        lk(gt.outputs[0], mx.inputs["Factor"])
        lk(cr.outputs["Color"], mx.inputs[6])
        mx.inputs[7].default_value = (*c2, 1)
        em = nt.nodes.new("ShaderNodeEmission"); lk(mx.outputs[2], em.inputs["Color"])
        out = nt.nodes.new("ShaderNodeOutputMaterial"); lk(em.outputs[0], out.inputs[0])
        ob.data.materials.clear()
        ob.data.materials.append(mat)
    for ad, p in (yerlesim or {}).items():
        if ad in bpy.data.objects:
            bpy.data.objects[ad].location = p
    sc = bpy.context.scene
    if zemin is not None:
        bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, zemin))
        zp = bpy.context.active_object
        zm = bpy.data.materials.new("zemin"); zm.use_nodes = True
        zm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.09, 0.08, 0.06, 1)
        zp.data.materials.append(zm)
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
    for ad, loc, hedef, olcek in (acilar or [("yan", (0, -12, 1.5), (0, 0, 1.0), 6.0), ("capraz", (-6, -6, 4), (0, 0, 0.5), 6.0)]):
        d = (Vector(hedef) - Vector(loc)).normalized()
        up = Vector((0, 0, 1)) if abs(d.z) < 0.95 else Vector((0, 1, 0))
        z = -d
        x = up.cross(z).normalized()
        yv = z.cross(x)
        cam.matrix_world = Matrix((
            (x.x, yv.x, z.x, loc[0]), (x.y, yv.y, z.y, loc[1]), (x.z, yv.z, z.z, loc[2]), (0, 0, 0, 1)))
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc.render.filepath)
    print("ONIZLEME", cikan)
