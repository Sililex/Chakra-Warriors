# Doton v2 kart 057-064 yardımcıları (yalnız şekil kurma + önizleme; her tekniğin şekli kendi betiğinde).
# Eksen: Blender +Y = tekniğin önü (Godot -Z), +Z = yukarı (Godot +Y).
# Köşe rengi (rehber): R = yüzeye yakınlık (0 kök / gömülü -> koyu bant), G = kırık kenar (>= 0.62 ışık alan sırt),
# B = hareket evresi, A = çözülme sırası (0 önce çözülür).
# Sert taş: Duz (yüz başına ayrı köşe: geniş, temiz düzlemler; pah yüzleri net). Yumuşak çamur / kum: Yum (ortak köşe + alt bölüm).
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import *
import bpy
from mathutils import Vector, Matrix, noise

PAL = {
    "T": ["D0A274", "90664B", "49362F"], "S": ["BA9268", "82604B", "3C302C"], "M": ["AE8052", "704C37", "392B28"],
    "Y": ["AE9574", "68503F", "302825"], "A": ["ABB2B9", "656779", "303039"], "D": ["C19668", "846349", "45372F"],
    "K": ["F3EDD3", "D9C8A5", "8E785F"],
}


class Duz:
    """Düz yüzlü sert parça: her yüz kendi köşeleriyle (normal = yüz normali)"""
    def __init__(s):
        s.V, s.F, s.R, s.G, s.B, s.A, s.UV = [], [], [], [], [], [], []

    def yuz(s, pts, r, g, b=0.5, a=1.0):
        n = len(s.V)
        pts = [Vector(p) for p in pts]
        nr = Vector((0, 0, 0))
        for i in range(len(pts)):
            p, q = pts[i], pts[(i + 1) % len(pts)]
            nr += Vector(((p.y - q.y) * (p.z + q.z), (p.z - q.z) * (p.x + q.x), (p.x - q.x) * (p.y + q.y)))
        ax = max(range(3), key=lambda k: abs(nr[k]))
        for p in pts:
            s.V.append(p); s.R.append(r); s.G.append(g); s.B.append(b); s.A.append(a)
            uu = [c for k, c in enumerate(p) if k != ax]
            s.UV.append((uu[0] * 0.5, uu[1] * 0.5))
        s.F.append(tuple(range(n, n + len(pts))))

    def ekle(s, o):
        n = len(s.V)
        s.V += o.V; s.R += o.R; s.G += o.G; s.B += o.B; s.A += o.A; s.UV += o.UV
        s.F += [tuple(i + n for i in f) for f in o.F]
        return s

    def don(s, olc=(1, 1, 1), rot=(0, 0, 0), kay=(0, 0, 0)):
        M = (Matrix.Rotation(math.radians(rot[2]), 3, 'Z') @ Matrix.Rotation(math.radians(rot[1]), 3, 'Y')
             @ Matrix.Rotation(math.radians(rot[0]), 3, 'X'))
        s.V = [M @ Vector((v.x * olc[0], v.y * olc[1], v.z * olc[2])) + Vector(kay) for v in s.V]
        if olc[0] * olc[1] * olc[2] < 0:
            s.F = [tuple(reversed(f)) for f in s.F]
        return s

    def kur(s, ad):
        ob = nesne(ad, s.V, s.F, s.R, s.G, s.B, s.UV, s.A)
        ob["sert"] = 1
        return ob


class Yum(Duz):
    """Ortak köşeli yumuşak parça (çamur / kum / kil): alt bölümle pürüzsüzleşir"""
    def nokta(s, p, r, g=0.3, b=0.5, a=1.0, uv=(0, 0)):
        s.V.append(Vector(p)); s.R.append(r); s.G.append(g); s.B.append(b); s.A.append(a); s.UV.append(uv)
        return len(s.V) - 1

    def kur(s, ad):
        return nesne(ad, s.V, s.F, s.R, s.G, s.B, s.UV, s.A)


def ice(ol, d):
    """2B çokgeni d kadar içe kaydır (köşe açıortayı boyunca)"""
    n = len(ol)
    alan = sum(ol[i][0] * ol[(i + 1) % n][1] - ol[(i + 1) % n][0] * ol[i][1] for i in range(n))
    sg = 1.0 if alan > 0 else -1.0
    out = []
    for i in range(n):
        p0, p1, p2 = Vector(ol[i - 1]), Vector(ol[i]), Vector(ol[(i + 1) % n])
        e0 = (p1 - p0).normalized(); e1 = (p2 - p1).normalized()
        n0 = Vector((-e0.y, e0.x)) * sg; n1 = Vector((-e1.y, e1.x)) * sg
        bis = (n0 + n1)
        if bis.length < 1e-4:
            bis = n0
        bis.normalize()
        k = max(0.4, bis.dot(n0))
        out.append(p1 + bis * d / k)
    return [(p.x, p.y) for p in out]


def prizma(ol, kalinlik, pah, on_renk, arka_renk, kat=None, b=0.5, a_fn=None):
    """2B çerçeve (u,v) -> X,Z düzleminde, Y boyunca ±kalinlik/2 kalınlıkta pahlı prizma (ön yüz -Y? hayır: +Y ön).
    on_renk / arka_renk: (R, G) kapak renkleri; kat: kalınlık boyunca yan bantlar [(y_üst_oran 0..1, R, G)], yoksa tek bant (0.6, 0.3).
    pah yüzleri sırt (R 1, G 0.9). a_fn(p) -> A (çözülme sırası)."""
    y = Duz()
    t = kalinlik * 0.5
    kat = kat or [(1.0, 0.6, 0.3)]
    ic = ice(ol, pah) if pah > 0 else ol
    n = len(ol)
    af = a_fn or (lambda p: 1.0)
    P = lambda uv, yy: Vector((uv[0], yy, uv[1]))
    # derinlik halkaları: arka kapak (içe) -> arka tam -> bant sınırları -> ön tam -> ön kapak (içe)
    yb = -t + pah; yf = t - pah
    sinir = [yb] + [yb + (yf - yb) * k[0] for k in kat]
    for i in range(n):
        j = (i + 1) % n
        for kk in range(len(kat)):
            q = [P(ol[i], sinir[kk]), P(ol[j], sinir[kk]), P(ol[j], sinir[kk + 1]), P(ol[i], sinir[kk + 1])]
            y.yuz(q, kat[kk][1], kat[kk][2], b, af(sum(q, Vector()) / 4))
        if pah > 0:
            q = [P(ic[i], t), P(ic[j], t), P(ol[j], yf), P(ol[i], yf)]
            y.yuz(q, 1.0, 0.9, b, af(sum(q, Vector()) / 4))
            q = [P(ol[i], yb), P(ol[j], yb), P(ic[j], -t), P(ic[i], -t)]
            y.yuz(q, 0.9, 0.75, b, af(sum(q, Vector()) / 4))
    on = [P(p, t) for p in ic]
    y.yuz(list(reversed(on)), on_renk[0], on_renk[1], b, af(sum(on, Vector()) / n))
    ar = [P(p, -t) for p in ic]
    y.yuz(ar, arka_renk[0], arka_renk[1], b, af(sum(ar, Vector()) / n))
    _yon_duzelt(y)
    return y


def _newell(p):
    nr = Vector((0, 0, 0))
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]
        nr += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
    return nr


def _yon_duzelt(y):
    """yüz normalleri dışa baksın (merkezden uzağa): prizma kapalı, dışbükeye yakın"""
    mer = sum(y.V, Vector()) / max(1, len(y.V))
    yeni = []
    for f in y.F:
        p = [y.V[i] for i in f]
        nr = _newell(p)
        orta = sum(p, Vector()) / len(p)
        yeni.append(f if nr.dot(orta - mer) >= 0 else tuple(reversed(f)))
    y.F = yeni


def tirtik(u0, u1, v, adet, gen, tohum=0.0):
    """u0->u1 boyunca v çevresinde birkaç geniş kırık (çok sayıda küçük çentik değil)"""
    pts = []
    for i in range(adet + 1):
        u = u0 + (u1 - u0) * i / adet
        d = 0.0 if i in (0, adet) else gen * (0.5 * math.sin(i * 2.3 + tohum * 5) + 0.5 * noise.noise(Vector((i * 0.7, tohum, 0.3))))
        pts.append((u, v + d))
    return pts


def lob_disk(R0, h, n=40, m=6, lob=6, lob_g=0.12, tohum=0.0, alt=-0.05, a_fn=None, r_ust=1.0, b=0.5, kenar=0.75):
    """Yumuşak loblu yassı yama (çamur gölü / kum örtüsü / kil yaması): ortası hafif kubbe, kenarı yuvarlak dudakla yere iner.
    R: üst yüz r_ust, kenar altı koyu (0.05); A merkezden kenara azalır (kenar önce çözülür) ya da a_fn(u, açı)."""
    y = Yum()
    rings = []
    for i in range(1, m + 1):
        u = i / m
        ring = []
        for j in range(n):
            a = j / n * math.tau
            rr = R0 * (1 + lob_g * math.sin(a * lob + tohum * 7) + 0.6 * lob_g * noise.noise(Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, tohum))))
            if u >= 1.0:
                z = alt
            else:
                k = 0.0 if u < kenar else ((u - kenar) / (1 - kenar)) ** 2
                z = h * (0.75 + 0.25 * (1 - u * u)) * (1 - k) + alt * k
            af = a_fn(u, a) if a_fn else 1.0 - 0.85 * u
            ring.append(y.nokta((math.cos(a) * rr * u, math.sin(a) * rr * u, z), r_ust if u < 1 else 0.05, 0.3, b, af, (u, j / n)))
        rings.append(ring)
    c = y.nokta((0, 0, h), r_ust, 0.3, b, a_fn(0.0, 0.0) if a_fn else 1.0, (0, 0))
    for j in range(n):
        y.F.append((c, rings[0][j], rings[0][(j + 1) % n]))
    for i in range(m - 1):
        for j in range(n):
            y.F.append((rings[i][j], rings[i + 1][j], rings[i + 1][(j + 1) % n], rings[i][(j + 1) % n]))
    _yuzey_yukari(y)
    return y


def _radyal_duzelt(y, mer=(0, 0, 0)):
    """kapalı topak / damla: yüz normali eksenden dışa (yan yüz) ya da merkezden dışa (kapak)"""
    yeni = []
    m = Vector(mer)
    for f in y.F:
        p = [y.V[i] for i in f]
        nr = (p[1] - p[0]).cross(p[2] - p[0])
        if nr.length < 1e-12 and len(p) > 3:
            nr = (p[2] - p[0]).cross(p[3] - p[0])
        o = sum(p, Vector()) / len(p)
        rad = Vector((o.x - m.x, o.y - m.y, 0))
        ref = rad if rad.length > 0.25 * max(1e-6, (o - m).length) else (o - m)
        yeni.append(f if nr.dot(ref) >= 0 else tuple(reversed(f)))
    y.F = yeni


def _yuzey_yukari(y):
    yeni = []
    for f in y.F:
        p = [y.V[i] for i in f]
        nr = (p[1] - p[0]).cross(p[2] - p[0])
        yeni.append(f if nr.z >= 0 else tuple(reversed(f)))
    y.F = yeni


def damla(ad_y, uzun, kalin, boyun=0.0, n=12, m=10, tohum=0.0, b=0.5, sark=0.0):
    """Ağır damla / topak (Yum): üstte ince boyun (boyun > 0), altta şişkin gövde; Z ekseni boyunca uzun, merkez 0.
    R: boyun kökü 0.1 (koyu), gövde 1; A: aşağıdan yukarı (önce boyun çözülür)."""
    y = ad_y or Yum()
    halkalar = []
    for i in range(m + 1):
        u = i / m                      # 0 alt uç, 1 üst
        z = -uzun * 0.5 + uzun * u
        if boyun > 0:
            gov = math.sqrt(max(0.0, 1 - ((u - 0.28) / 0.28) ** 2))
            boy_ = boyun * (1 - 0.45 * max(0.0, u - 0.5) / 0.5) if u > 0.4 else 0.0
            prof = max(gov, boy_)
        else:
            prof = math.sin(u * math.pi) ** 0.7
        r = kalin * prof
        hk = []
        for j in range(n):
            a = j / n * math.tau
            k = 1 + 0.08 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, u * 3 + tohum * 4)))
            p = Vector((math.cos(a) * r * k, math.sin(a) * r * k, z))
            hk.append(y.nokta(p, 0.25 + 0.75 * (1 - u) if boyun > 0 else 1.0, 0.3, b, 0.2 + 0.8 * (1 - u) if boyun > 0 else 1.0, (u, j / n)))
        halkalar.append(hk)
    alt = y.nokta((0, 0, -uzun * 0.5 - kalin * 0.05), 1.0, 0.3, b, 1.0, (0, 0.5))
    ust = y.nokta((0, 0, uzun * 0.5 + 0.01), 0.2, 0.3, b, 0.1, (1, 0.5))
    for i in range(m):
        for j in range(n):
            y.F.append((halkalar[i][j], halkalar[i][(j + 1) % n], halkalar[i + 1][(j + 1) % n], halkalar[i + 1][j]))
    for j in range(n):
        y.F.append((halkalar[0][(j + 1) % n], halkalar[0][j], alt))
        y.F.append((halkalar[m][j], halkalar[m][(j + 1) % n], ust))
    _radyal_duzelt(y)
    return y


def topak(r, n=10, m=8, tohum=0.0, basik=1.0, g=0.18, b=0.5, R=1.0):
    """yumuşak topak (Yum): düşük frekanslı lob, alt bölümle pürüzsüz"""
    y = Yum()
    hal = []
    for i in range(1, m):
        th = math.pi * i / m
        hk = []
        for j in range(n):
            ph = j / n * math.tau
            d = Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
            k = 1 + g * noise.noise(d * 1.4 + Vector((tohum * 3, 0, 0)))
            p = d * r * k
            p.z *= basik
            hk.append(y.nokta(p, R * (0.3 + 0.7 * (d.z * 0.5 + 0.5)), 0.3, b, 0.3 + 0.7 * (d.z * 0.5 + 0.5), (j / n, i / m)))
        hal.append(hk)
    ust = y.nokta((0, 0, r * basik), R, 0.3, b, 1.0)
    alt = y.nokta((0, 0, -r * basik), R * 0.3, 0.3, b, 0.3)
    for j in range(n):
        y.F.append((ust, hal[0][j], hal[0][(j + 1) % n]))
        y.F.append((alt, hal[-1][(j + 1) % n], hal[-1][j]))
    for i in range(len(hal) - 1):
        for j in range(n):
            y.F.append((hal[i][j], hal[i + 1][j], hal[i + 1][(j + 1) % n], hal[i][(j + 1) % n]))
    _radyal_duzelt(y)
    return y


def serit(yol, gen, kal, r_fn=None, a_fn=None, b=0.5):
    """Yol boyunca yassı şerit (kum perdesi / çizgisi): gen(u) genişlik (Z yönünde), kal kalınlık; uçlar sivri.
    Kesit 4 köşe (kalın yassı elips gibi, alt bölümle yuvarlanır)."""
    y = Yum()
    n = len(yol)
    hal = []
    for i in range(n):
        u = i / (n - 1)
        t = (yol[min(i + 1, n - 1)] - yol[max(i - 1, 0)]).normalized()
        up = Vector((0, 0, 1))
        sag = t.cross(up).normalized()
        w = gen(u); k = kal * min(1.0, w / max(1e-4, gen(0.5)) + 0.2)
        r = r_fn(u) if r_fn else 0.8
        a = a_fn(u) if a_fn else 1.0
        P = yol[i]
        hk = [y.nokta(P + up * w * 0.5, r, 0.7, b, a, (u, 0)), y.nokta(P + sag * k, r, 0.3, b, a, (u, 0.25)),
              y.nokta(P - up * w * 0.5, r * 0.4, 0.2, b, a, (u, 0.5)), y.nokta(P - sag * k, r, 0.3, b, a, (u, 0.75))]
        hal.append(hk)
    for i in range(n - 1):
        for j in range(4):
            y.F.append((hal[i][j], hal[i][(j + 1) % 4], hal[i + 1][(j + 1) % 4], hal[i + 1][j]))
    y.F.append(tuple(reversed(hal[0])))
    y.F.append(tuple(hal[-1]))
    return y


# ------------------------------------------------------------------------------------------------- önizleme
def _hx(h):
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


def onizle_d(id_, aile="T", yerlesim=None, acilar=None, renkler=None, camur=None, zemin=True):
    """Oyundaki tas / camur gölgelendiricisinin kaba eşi: albedo = R kök koyu (c2), G sırt açık (c0), ana c1;
    güneş ışığı 3 keskin banda bölünür (Shader to RGB). renkler: {nesne: aile}; camur: çamur gibi boyanacak nesne adları."""
    renkler = renkler or {}
    camur = set(camur or [])
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH' or "Col" not in ob.data.color_attributes:
            continue
        pal = PAL[renkler.get(ob.name, aile)]
        c0, c1, c2 = (_hx(p) for p in pal)
        me = ob.data
        me.color_attributes.new("Pal", 'FLOAT_COLOR', 'POINT')
        src = me.color_attributes["Col"].data
        dst = me.color_attributes["Pal"].data
        Lg = Vector((0.45, -0.55, 0.7)).normalized()
        rat = lambda c: tuple(min(3.0, c[q] / max(0.02, c1[q])) for q in range(3))
        bant = [tuple(x * 0.8 for x in rat(c2)), (1.0, 1.0, 1.0), tuple(1 + (x - 1) * 0.85 for x in rat(c0))]
        mw = ob.matrix_world.to_3x3()
        for i in range(len(me.vertices)):
            r, g, b, a = src[i].color
            if ob.name in camur:
                col = c1 if r > 0.2 else c2
            else:
                k = 0.85 if r < 0.18 else 0.0
                col = tuple(c1[q] * (1 - k) + c2[q] * k for q in range(3))
                s = 0.55 if g >= 0.62 else 0.0
                col = tuple(col[q] * (1 - s) + c0[q] * s for q in range(3))
            nl = (mw @ me.vertices[i].normal).normalized().dot(Lg)
            bb = bant[0] if nl < -0.12 else (bant[1] if nl < 0.48 else bant[2])
            dst[i].color = (*tuple(min(1.0, col[q] * bb[q]) for q in range(3)), 1.0)
        mat = bpy.data.materials.new("m_" + ob.name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        L = nt.links.new
        at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "Pal"
        em = nt.nodes.new("ShaderNodeEmission"); L(at.outputs["Color"], em.inputs["Color"])
        out = nt.nodes.new("ShaderNodeOutputMaterial"); L(em.outputs[0], out.inputs[0])
        me.materials.clear(); me.materials.append(mat)
    for ad, p in (yerlesim or {}).items():
        if ad in bpy.data.objects:
            ob = bpy.data.objects[ad]
            if len(p) == 2:
                ob.location = p[0]; ob.rotation_euler = [math.radians(x) for x in p[1]]
            else:
                ob.location = p
    sc = bpy.context.scene
    if zemin:
        bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -0.01))
        zp = bpy.context.active_object; zp.name = "_zemin"
        zm = bpy.data.materials.new("zm"); zm.use_nodes = True
        bs = zm.node_tree.nodes.get("Principled BSDF")
        bs.inputs["Base Color"].default_value = (0.16, 0.2, 0.12, 1); bs.inputs["Roughness"].default_value = 1.0
        zp.data.materials.append(zm)
    sun = bpy.data.objects.new("gunes", bpy.data.lights.new("gunes", 'SUN'))
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))
    sc.collection.objects.link(sun)
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 1600, 800
    sc.eevee.taa_render_samples = 16
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.32, 0.38, 0.46)
    sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'
    kl = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    cikan = []
    for ad, loc, hedef, olcek in acilar:
        loc = Vector(loc); f = (Vector(hedef) - loc).normalized()
        sag = f.cross(Vector((0, 0, 1)))
        if sag.length < 1e-3:
            sag = Vector((1, 0, 0))
        sag.normalize(); yuk = sag.cross(f)
        cam.matrix_world = Matrix((
            (sag.x, yuk.x, -f.x, loc.x), (sag.y, yuk.y, -f.y, loc.y), (sag.z, yuk.z, -f.z, loc.z), (0, 0, 0, 1)))
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc.render.filepath)
    print("ONIZLEME", cikan)
