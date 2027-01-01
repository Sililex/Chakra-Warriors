# Raiton v2, kartlar 031-040 için Blender yardımcıları (yalnız bu partinin betikleri kullanır).
# Şekil kurucu: elektrik kanalı (iki dik şerit = "+" kesit; yandan bakınca kaybolmaz), yumuşak canlı gövde loftu,
# Lichtenberg yanık dokusu, oyundaki gölgelendiricinin kaba eşi olan önizleme.
# Köşe rengi (Raiton rehberi): R = kökten uca, G = dal yoğunluğu (1 ana omurga, 0 ince lif), B = faz, A = çözülme sırası.
# UV: u = boy, v = kesit (0..1; oyunda 3 bant: koyu kontur / ana / beyaz çekirdek).
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import *
from mathutils import Vector, Matrix, noise


def V(x, y, z):
    return Vector((x, y, z))


class Y:
    """Alfa (A) taşıyan yapıcı."""
    def __init__(s):
        s.V, s.F, s.R, s.G, s.B, s.A, s.UV = [], [], [], [], [], [], []

    def nokta(s, p, r, g, b, a, uv):
        s.V.append(Vector(p)); s.R.append(r); s.G.append(g); s.B.append(b); s.A.append(a); s.UV.append(uv)
        return len(s.V) - 1

    def ekle(s, o):
        n = len(s.V)
        s.V += o.V; s.R += o.R; s.G += o.G; s.B += o.B; s.A += o.A; s.UV += o.UV
        s.F += [tuple(i + n for i in f) for f in o.F]

    def kur(s, ad, sert=False):
        ob = nesne(ad, s.V, s.F, s.R, s.G, s.B, s.UV, A=s.A)
        if sert:
            ob["sert"] = 1
        return ob

    def tasi(s, m):
        s.V = [m @ v for v in s.V]
        return s


def _dik(t):
    ref = V(0, 0, 1) if abs(t.z) < 0.9 else V(1, 0, 0)
    a = t.cross(ref).normalized()
    return a, t.cross(a).normalized()


def simsek_yol(p0, p1, seviye=4, kaba=0.28, tohum=None, yan=None):
    """Orta nokta kaydırma ile kırık şimşek yolu (2^seviye + 1 nokta). yan: kırıkların tercih edilen düzlem ekseni (yoksa iki eksen)."""
    rnd = random.Random(tohum)
    pts = [Vector(p0), Vector(p1)]
    for lv in range(seviye):
        yeni = [pts[0]]
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            d = b - a
            L = d.length
            t = d.normalized() if L > 1e-6 else V(0, 1, 0)
            ax, bx = _dik(t)
            if yan is not None:
                ax = (Vector(yan) - t * Vector(yan).dot(t)).normalized()
                bx = t.cross(ax).normalized()
            m = (a + b) * 0.5 + (ax * rnd.uniform(-1, 1) + bx * rnd.uniform(-1, 1) * (0.25 if yan is not None else 0.8)) * L * kaba
            yeni += [m, b]
        pts = yeni
    return pts


def yay_boyu(pts):
    s = [0.0]
    for i in range(1, len(pts)):
        s.append(s[-1] + (pts[i] - pts[i - 1]).length)
    T = s[-1] if s[-1] > 0 else 1.0
    return [x / T for x in s]


def kanal(pts, gen, G=1.0, B=0.0, A=None, R=(0.0, 1.0), kollar=2, eksen=None):
    """Elektrik kanalı: yol boyunca 'kollar' kadar birbirine dik iki yüzlü şerit ('+' kesit). gen(u) -> genişlik (m).
    A(u) -> çözülme sırası (yoksa 1 - 0.3u: uç önce söner). eksen: ilk şeridin sabit yönü (yere yatan şerit için V(0,0,1))."""
    y = Y()
    n = len(pts)
    s = yay_boyu(pts)
    t0 = (pts[1] - pts[0]).normalized()
    a0, _ = _dik(t0)
    if eksen is not None:
        a0 = (Vector(eksen) - t0 * Vector(eksen).dot(t0)).normalized()
    cer = []
    ax = a0
    for i in range(n):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        if eksen is not None:
            ax2 = Vector(eksen) - t * Vector(eksen).dot(t)
            ax = ax2.normalized() if ax2.length > 1e-4 else ax
        else:
            ax = (ax - t * ax.dot(t)).normalized()
        cer.append((ax, t.cross(ax).normalized()))
    for k in range(kollar):
        bas = len(y.V)
        for i in range(n):
            u = s[i]
            w = gen(u) * 0.5
            e = cer[i][k % 2]
            r = R[0] + (R[1] - R[0]) * u
            al = A(u) if A else 1.0 - 0.3 * u
            y.nokta(pts[i] - e * w, r, G, B, al, (u, 0.0))
            y.nokta(pts[i] + e * w, r, G, B, al, (u, 1.0))
        for i in range(n - 1):
            q = bas + i * 2
            y.F.append((q, q + 1, q + 3, q + 2))
    return y


def dallar(ana, adet, boy, kaba=0.3, G=0.45, gen0=0.03, tohum=1, B=0.0, R=None, yon_karis=0.9, aralik=(0.15, 0.85), seviye=3, A=None, alt_dal=0):
    """Ana yoldan çıkan yan çatallar (kısalıp incelir). R: (r0, r1) ana yoldaki kök konumundan başlar."""
    rnd = random.Random(tohum)
    y = Y()
    s = yay_boyu(ana)
    for k in range(adet):
        u0 = rnd.uniform(*aralik)
        i = min(len(ana) - 2, int(u0 * (len(ana) - 1)))
        p0 = ana[i]
        t = (ana[i + 1] - ana[i]).normalized()
        ax, bx = _dik(t)
        yan = (ax * rnd.uniform(-1, 1) + bx * rnd.uniform(-1, 1)).normalized()
        d = (t * (1.0 - yon_karis * 0.5) + yan * yon_karis).normalized()
        L = boy * rnd.uniform(0.55, 1.1)
        yol = simsek_yol(p0, p0 + d * L, seviye, kaba, rnd.random())
        r0 = s[i] if R is None else R[0] + (R[1] - R[0]) * s[i]
        r1 = min(1.0, r0 + 0.12)
        y.ekle(kanal(yol, lambda u, g=gen0: g * (1.0 - 0.8 * u) + 0.003, G=G, B=B + rnd.random() * 0.2, R=(r0, r1), A=A))
        if alt_dal:
            y.ekle(dallar(yol, alt_dal, L * 0.45, kaba, G * 0.4, gen0 * 0.5, rnd.random(), B, (r0, r1), 0.9, (0.3, 0.8), 2, A))
    return y


def _cr(a, b, c, d, t):
    return 0.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t * t * t)


def ara_istasyon(ist, ara):
    """Catmull-Rom ile istasyonlar arasını doldurur (merkez ve yarıçaplar yumuşak geçer)."""
    if ara <= 1:
        return ist
    n = len(ist)
    out = []
    for i in range(n - 1):
        a, b, c, d = ist[max(i - 1, 0)], ist[i], ist[i + 1], ist[min(i + 2, n - 1)]
        for k in range(ara):
            t = k / ara
            ce = _cr(Vector(a[0]), Vector(b[0]), Vector(c[0]), Vector(d[0]), t)
            rx = max(0.002, _cr(a[1], b[1], c[1], d[1], t))
            rz = max(0.002, _cr(a[2], b[2], c[2], d[2], t))
            out.append((ce, rx, rz))
    out.append(ist[-1])
    return out


def loft(istasyon, m=14, kapa=True, G_fn=None, A_fn=None, R_fn=None, B=0.0, ara=2):
    """Yumuşak canlı gövde: istasyon = [(merkez Vector, rx, rz)] (Y ekseni boyunca). Elips kesit, uçlar kapalı.
    G_fn(u, aci) sırt vurgu; A_fn(u) çözülme; R_fn(u). ara: istasyonlar arası Catmull-Rom ara kesit sayısı."""
    istasyon = ara_istasyon(istasyon, ara)
    y = Y()
    n = len(istasyon)
    halka = []
    for i, (c, rx, rz, *ek) in enumerate(istasyon):
        u = i / (n - 1)
        c = Vector(c)
        t = (Vector(istasyon[min(i + 1, n - 1)][0]) - Vector(istasyon[max(i - 1, 0)][0])).normalized()
        sag = V(1, 0, 0)
        ust = t.cross(sag).normalized() * -1.0
        if ust.z < 0:
            ust = -ust
        sag = ust.cross(t).normalized() * -1.0
        if sag.x < 0:
            sag = -sag
        hk = []
        for j in range(m):
            a = j / m * math.tau
            p = c + sag * math.cos(a) * rx + ust * math.sin(a) * rz
            g = G_fn(u, a) if G_fn else 0.3
            hk.append(y.nokta(p, R_fn(u) if R_fn else 0.5, g, B, A_fn(u) if A_fn else 1.0, (u, j / m)))
        halka.append(hk)
    for i in range(n - 1):
        for j in range(m):
            y.F.append((halka[i][j], halka[i][(j + 1) % m], halka[i + 1][(j + 1) % m], halka[i + 1][j]))
    if kapa:
        for ucu, hk, yon in ((0, halka[0], -1), (1, halka[-1], 1)):
            c = Vector(istasyon[0 if ucu == 0 else -1][0])
            t = (Vector(istasyon[1][0]) - Vector(istasyon[0][0])).normalized() if ucu == 0 else (Vector(istasyon[-1][0]) - Vector(istasyon[-2][0])).normalized()
            r = min(istasyon[0 if ucu == 0 else -1][1:3]) * 0.35
            u = float(ucu)
            cp = y.nokta(c + t * r * yon * -1 if ucu == 0 else c + t * r, R_fn(u) if R_fn else 0.5, 0.3, B, A_fn(u) if A_fn else 1.0, (u, 0.5))
            for j in range(m):
                if ucu == 0:
                    y.F.append((hk[(j + 1) % m], hk[j], cp))
                else:
                    y.F.append((hk[j], hk[(j + 1) % m], cp))
    return y


def halka_yol(merkez, r, n=24, kaba=0.0, tohum=0, z=0.0, aci0=0.0, aci1=math.tau, eksen="z"):
    rnd = random.Random(tohum)
    pts = []
    for i in range(n + 1):
        a = aci0 + (aci1 - aci0) * i / n
        rr = r * (1.0 + kaba * rnd.uniform(-1, 1))
        if eksen == "z":
            pts.append(Vector(merkez) + V(math.cos(a) * rr, math.sin(a) * rr, z))
        else:   # y ekseni çevresinde (önden bakan halka)
            pts.append(Vector(merkez) + V(math.cos(a) * rr, z, math.sin(a) * rr))
    return pts


def lichtenberg(S, tohum, kol=7, dal=3, koyu=(0.03, 0.05, 0.09), kenar=(0.16, 0.2, 0.3), yuvarlak=0.55, uzun=1.0):
    """Elektrik yanığı dokusu: merkezden kırık dallanan koyu Lichtenberg izi + ortada yanık leke. RGBA 0..1 (alt satır önce)."""
    rnd = random.Random(tohum)
    px = [0.0] * (S * S * 4)
    segs = []

    def buyu(p, aci, L, w, d):
        q = p
        adim = max(3, int(L / 6))
        for k in range(adim):
            aci += rnd.uniform(-0.55, 0.55)
            q2 = (q[0] + math.cos(aci) * L / adim, q[1] + math.sin(aci) * L / adim * uzun)
            segs.append((q, q2, w * (1.0 - 0.6 * k / adim)))
            if d > 0 and rnd.random() < 0.28:
                buyu(q2, aci + rnd.choice((-1, 1)) * rnd.uniform(0.5, 1.1), L * 0.5, w * 0.6, d - 1)
            q = q2

    c = (S / 2, S / 2)
    for k in range(kol):
        buyu(c, k / kol * math.tau + rnd.uniform(-0.3, 0.3), S * rnd.uniform(0.32, 0.46), S * 0.018, dal)
    img = [[0.0] * S for _ in range(S)]
    for (a, b, w) in segs:
        x0, y0 = a; x1, y1 = b
        L = max(1e-3, math.hypot(x1 - x0, y1 - y0))
        n = int(L) + 1
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n; yv = y0 + (y1 - y0) * i / n
            rr = int(w) + 1
            for dx in range(-rr, rr + 1):
                for dy in range(-rr, rr + 1):
                    xi, yi = int(x + dx), int(yv + dy)
                    if 0 <= xi < S and 0 <= yi < S:
                        dd = math.hypot(dx, dy)
                        if dd <= w:
                            img[yi][xi] = max(img[yi][xi], 1.0 if dd < w * 0.55 else 0.6)
    for yy in range(S):
        for xx in range(S):
            x = xx / S * 2 - 1; z = yy / S * 2 - 1
            r = math.hypot(x, z)
            lek = r < yuvarlak * (0.75 + 0.2 * noise.noise(V(x * 3, z * 3, tohum * 0.37)))
            v = img[yy][xx]
            i = (yy * S + xx) * 4
            if lek and r < yuvarlak * 0.5:
                px[i:i + 4] = [koyu[0], koyu[1], koyu[2], 0.9]
            elif v >= 1.0 or (lek and v > 0):
                px[i:i + 4] = [koyu[0], koyu[1], koyu[2], 0.85]
            elif v > 0 or lek:
                px[i:i + 4] = [kenar[0], kenar[1], kenar[2], 0.55]
    return px


PAL = {"E": ["225BD7", "64CFFF", "E8FCFF"], "A": ["224CB8", "4FAFFF", "CBF9FF"], "J": ["335978", "6AD4FF", "EDFAFF"],
       "B": ["090B16", "202344", "B9E6FF"], "V": ["482184", "AC61FF", "F5DFFF"], "G": ["263C67", "559CED", "D9F5FF"],
       "D": ["1656A4", "40C9EF", "D6FFFF"], "F": ["303856", "8497BF", "DDEBFF"], "L": ["B87117", "FFD647", "FFF6D0"],
       "P": ["F5DFFF", "FF9BE8", "FFFFFF"]}


def onizle_r(id_, simsek=None, govde=None, yerlesim=None, acilar=None, gizle=()):
    """Önizleme: simsek = {nesne: aile} (oyundaki kanal kesiti: UV.v üç bant, ışıksız); govde = {nesne: [açık, ana, koyu]} (3 bant toon).
    Diğer nesneler gri. Ekran görüntüleri/2026-12-22/BLENDER_<id>_<açı>.png"""
    def hx(h):
        return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))
    simsek = simsek or {}
    govde = govde or {}
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH':
            continue
        if ob.name in gizle:
            ob.hide_render = True
            continue
        mat = bpy.data.materials.new("m_" + ob.name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        L = nt.links.new
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        if ob.name in simsek:
            pal = PAL[simsek[ob.name]]
            uv = nt.nodes.new("ShaderNodeUVMap")
            sp = nt.nodes.new("ShaderNodeSeparateXYZ"); L(uv.outputs[0], sp.inputs[0])
            m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY_ADD'; L(sp.outputs[1], m1.inputs[0]); m1.inputs[1].default_value = 2.0; m1.inputs[2].default_value = -1.0
            m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'ABSOLUTE'; L(m1.outputs[0], m2.inputs[0])
            m3 = nt.nodes.new("ShaderNodeMath"); m3.operation = 'SUBTRACT'; m3.inputs[0].default_value = 1.0; L(m2.outputs[0], m3.inputs[1])
            cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
            el = cr.color_ramp.elements
            el[0].position = 0.0; el[0].color = (*hx(pal[0]), 1)
            el[1].position = 0.22; el[1].color = (*hx(pal[1]), 1)
            e3 = el.new(0.6); e3.color = (*[c * 1.4 for c in hx(pal[2])], 1)
            L(m3.outputs[0], cr.inputs[0])
            em = nt.nodes.new("ShaderNodeEmission"); L(cr.outputs[0], em.inputs["Color"])
            L(em.outputs[0], out.inputs[0])
        else:
            pal = govde.get(ob.name, ["B8B8B8", "7A7A7A", "3A3A3A"])
            df = nt.nodes.new("ShaderNodeBsdfDiffuse")
            df.inputs["Color"].default_value = (1, 1, 1, 1)
            s2r = nt.nodes.new("ShaderNodeShaderToRGB"); L(df.outputs[0], s2r.inputs[0])
            cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
            el = cr.color_ramp.elements
            el[0].position = 0.0; el[0].color = (*hx(pal[2]), 1)
            el[1].position = 0.12; el[1].color = (*hx(pal[1]), 1)
            e3 = el.new(0.5); e3.color = (*hx(pal[0]), 1)
            bw = nt.nodes.new("ShaderNodeRGBToBW"); L(s2r.outputs[0], bw.inputs[0]); L(bw.outputs[0], cr.inputs[0])
            em = nt.nodes.new("ShaderNodeEmission"); L(cr.outputs[0], em.inputs["Color"])
            L(em.outputs[0], out.inputs[0])
        ob.data.materials.clear()
        ob.data.materials.append(mat)
    for ad, p in (yerlesim or {}).items():
        if ad in bpy.data.objects:
            bpy.data.objects[ad].location = p
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 1400, 800
    sc.eevee.taa_render_samples = 16
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.05, 0.06, 0.09)
    sc.view_settings.view_transform = 'Standard'
    gun = bpy.data.objects.new("gunes", bpy.data.lights.new("gunes", 'SUN'))
    gun.data.energy = 3.0
    gun.rotation_euler = (math.radians(40), math.radians(-10), math.radians(30))
    sc.collection.objects.link(gun)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'
    kl = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    for ad, loc, hedef, olcek in (acilar or [("yan", (8, 0, 1), (0, 0, 1), 5.0)]):
        cam.location = loc
        d = Vector(hedef) - Vector(loc)
        if abs(d.normalized().z) > 0.99:
            cam.rotation_euler = (0, 0, 0) if d.z < 0 else (math.pi, 0, 0)
        else:
            cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
        print("ONIZLEME", sc.render.filepath)


def onizle_sira(id_, aile, govde=None, aile_ayri=None, yukseklik=2.0):
    """Bütün nesneleri X boyunca yan yana dizer, yandan ve çaprazdan çeker (hızlı denetim)."""
    obs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    x = 0.0
    yer = {}
    for o in obs:
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        mn = min(v.x for v in bb); mx = max(v.x for v in bb)
        yer[o.name] = V(x - mn, 0, 0)
        x += (mx - mn) + 0.6
    sim = {o.name: (aile_ayri or {}).get(o.name, aile) for o in obs if o.name not in (govde or {})}
    orta = x * 0.5
    onizle_r(id_, simsek=sim, govde=govde, yerlesim=yer,
             acilar=[("yan", (orta, -30, yukseklik), (orta, 0, yukseklik), x * 0.6 + 1), ("capraz", (orta + 8, -14, 12), (orta, 0, 0.5), x * 0.6 + 1)])
