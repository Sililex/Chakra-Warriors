# Gufū Suika no Jutsu v2 (Suiton rehberi kart 123, palet K + su W): Fūton Rasengan su akıntısını yutar, savrulan yoğun buhar
# katı bir girdap bariyerine döner. Oyun: godot/scripts/combat/fx/suiton_v2/gufu_suika_no_jutsu.gd
# Parçalar (Blender +Y = ileri = Godot -Z, +Z = yukarı):
#   cekirdek_ruzgar  dönen rüzgâr çekirdeğinin hilal bıçakları (düz şerit, R = uç)
#   cekirdek_su      çekirdeğin dış çeperine sarılan su şeritleri;  cekirdek_ic  küçük loblu basınç düğümü
#   akinti           elden çekirdeğe uzanan burgulu su akıntısı (+Y boyunca 0..10 m, R = A = kökten uca: kökten yutulur)
#   duvar            11 sarmal buhar bandı (taban r 5.6 → tepe 6.4, boy 6.5; oyunun 6 m etki yarıçapı), A yüksek: en son çözülür
#   ic               ters dönen 6 iç buhar bandı (r 2.5-3.8), A düşük: önce çözülür (görüş merkezden dışa açılır)
#   serit            4 berrak su şeridi (önce gerilir; A = 1 - yükseklik: sönüm tersine oynatılınca tabandan büyür)
#   kiyi             tabanı yere oturtan 36°'lik çalkantı rulosu (oyunda 12 kopya, her biri kendi zemin yüksekliğinde)
#   bulut            içeriyi kapatan opak buhar öbeği (oyunda 6 kopya)
# Doku: "islak" (zeminde kısa koyu ıslak leke)
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import *
import bpy
from mathutils import Vector, noise

ID = "gufu_suika_no_jutsu"
UP = Vector((0, 0, 1))


def sweep(pts, yanlar, gen, kal, m=8, A=lambda u: 1.0, G=None, B=0.5, tirtik=0.0, tir_f=7.0, evre=0.0, uvx=1.0, gur=0.0):
    """Eğri boyunca yassı (elips kesitli) şerit: yanlar[i] = genişlik yönü. gen(u)/kal(u) = tam genişlik / kalınlık.
    tirtik: kenarı bulut gibi kabartan dalga (kesik kenarlı buhar). G(u, cos) köpük / ön kenar."""
    y = Yap()
    n = len(pts)
    halka = []
    for i in range(n):
        u = i / (n - 1)
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        s = yanlar[i] - t * yanlar[i].dot(t)
        s.normalize()
        nn = t.cross(s).normalized()
        w = gen(u) * 0.5
        k = kal(u) * 0.5
        hk = []
        for j in range(m):
            a = j / m * math.tau
            ca, sa = math.cos(a), math.sin(a)
            kab = 1.0 + tirtik * (0.5 + 0.5 * math.sin(u * tir_f * math.tau + evre * 11 + (1.7 if ca > 0 else 0.0))) * abs(ca) ** 3
            p = pts[i] + s * ca * w * kab + nn * sa * k
            if gur > 0:
                p += Vector((noise.noise(p * 0.9 + Vector((evre * 7, 0, 0))), noise.noise(p * 0.9 + Vector((0, evre * 5, 3))),
                             noise.noise(p * 0.9 + Vector((2, 1, evre * 3))))) * gur
            g = G(u, ca) if G else 0.0
            hk.append(y.nokta(p, u, g, B, (u * uvx, j / m)))
        halka.append(hk)
    for i in range(n - 1):
        for j in range(m):
            y.F.append((halka[i][j], halka[i][(j + 1) % m], halka[i + 1][(j + 1) % m], halka[i + 1][j]))
    # uçları kapat
    for idx, ters in ((0, True), (n - 1, False)):
        c = sum((y.V[v] for v in halka[idx]), Vector()) / m
        cv = y.nokta(c, 0.0 if idx == 0 else 1.0, 0.0, B, (0.0 if idx == 0 else uvx, 0.5))
        for j in range(m):
            a, b = halka[idx][j], halka[idx][(j + 1) % m]
            y.F.append((b, a, cv) if ters else (a, b, cv))
    y.A = [A(r) for r in y.R]
    return y


def duz_serit(pts, yanlar, gen, nv=3, B=0.5, G=0.0):
    """Tek katlı düz şerit (rüzgâr bıçağı): UV.y = 0..1 enine (akım gölgelendiricisi kesiti buradan inceltir)."""
    y = Yap()
    n = len(pts)
    sat = []
    for i in range(n):
        u = i / (n - 1)
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        s = (yanlar[i] - t * yanlar[i].dot(t)).normalized()
        w = gen(u)
        sat.append([y.nokta(pts[i] + s * (v / (nv - 1) - 0.5) * w, u, G, B, (u, v / (nv - 1))) for v in range(nv)])
    for i in range(n - 1):
        for v in range(nv - 1):
            y.F.append((sat[i][v], sat[i][v + 1], sat[i + 1][v + 1], sat[i + 1][v]))
    y.A = [1.0] * len(y.V)
    return y


def kur(ad, parcalar):
    V, F, R, G, B, UV, A = [], [], [], [], [], [], []
    for y in parcalar:
        n = len(V)
        V += y.V; R += y.R; G += y.G; B += y.B; UV += y.UV; A += y.A
        F += [tuple(i + n for i in f) for f in y.F]
    return nesne(ad, V, F, R, G, B, UV, A)


def ss(a, b, x):
    x = max(0.0, min(1.0, (x - a) / (b - a)))
    return x * x * (3 - 2 * x)


basla(123)

# ---------------------------------------------------------------- girdap duvarı: 11 sarmal buhar bandı
bant = []
NB = 11
for k in range(NB):
    a0 = k * math.tau / NB + random.uniform(-0.12, 0.12)
    ev = random.random()
    pts, yan = [], []
    N = 22
    for i in range(N):
        u = i / (N - 1)
        an = a0 + u * 1.45
        r = 5.6 + 0.55 * u ** 1.5 + 0.22 * math.sin(u * 5.0 + k) + 0.7 * ss(0.84, 1.0, u)
        z = -0.25 + u * 6.6 - 0.35 * ss(0.9, 1.0, u)
        p = Vector((math.cos(an) * r, math.sin(an) * r, z))
        pts.append(p)
    for i in range(N):
        t = (pts[min(i + 1, N - 1)] - pts[max(i - 1, 0)]).normalized()
        rad = Vector((pts[i].x, pts[i].y, 0)).normalized()
        s = rad.cross(t)
        if s.z < 0:
            s = -s
        yan.append(s)
    bant.append(sweep(pts, yan, lambda u: 2.35 * (0.45 + 0.55 * math.sin(math.pi * (0.06 + 0.88 * u))),
                      lambda u: 0.42 * (0.5 + 0.5 * math.sin(math.pi * (0.05 + 0.9 * u))), m=8,
                      A=lambda r, k=k: 0.62 + 0.3 * (k % 3) / 2.0 + 0.06 * r,
                      G=lambda u, ca: ss(0.55, 0.95, ca), B=ev, tirtik=0.22, tir_f=4.0, evre=ev, uvx=3.0, gur=0.12))
kur("duvar", bant)

# ---------------------------------------------------------------- iç girdap: ters yönde 6 band, daha alçak
ic = []
for k in range(6):
    a0 = k * math.tau / 6 + 0.3
    ev = random.random()
    pts, yan = [], []
    N = 18
    for i in range(N):
        u = i / (N - 1)
        an = a0 - u * 1.9
        r = 2.5 + 1.3 * u + 0.2 * math.sin(u * 6 + k * 2)
        z = -0.1 + u * 5.0
        pts.append(Vector((math.cos(an) * r, math.sin(an) * r, z)))
    for i in range(N):
        t = (pts[min(i + 1, N - 1)] - pts[max(i - 1, 0)]).normalized()
        rad = Vector((pts[i].x, pts[i].y, 0)).normalized()
        s = rad.cross(t)
        if s.z < 0:
            s = -s
        yan.append(s)
    ic.append(sweep(pts, yan, lambda u: 1.7 * (0.4 + 0.6 * math.sin(math.pi * (0.05 + 0.9 * u))),
                    lambda u: 0.36 * (0.5 + 0.5 * math.sin(math.pi * u)), m=8,
                    A=lambda r, k=k: 0.14 + 0.05 * (k % 3) + 0.05 * r,
                    G=lambda u, ca: ss(0.6, 0.97, ca), B=ev, tirtik=0.25, tir_f=3.0, evre=ev, uvx=2.5, gur=0.1))
kur("ic", ic)

# ---------------------------------------------------------------- berrak su şeritleri (önce gerilen)
sr = []
for k in range(4):
    a0 = k * math.tau / 4 + 0.5
    pts, yan = [], []
    N = 24
    for i in range(N):
        u = i / (N - 1)
        an = a0 + u * 2.3
        r = 5.85 + 0.25 * math.sin(u * 7 + k) + 0.5 * u
        pts.append(Vector((math.cos(an) * r, math.sin(an) * r, -0.1 + u * 6.9)))
    for i in range(N):
        t = (pts[min(i + 1, N - 1)] - pts[max(i - 1, 0)]).normalized()
        rad = Vector((pts[i].x, pts[i].y, 0)).normalized()
        s = rad.cross(t)
        yan.append(s if s.z > 0 else -s)
    sr.append(sweep(pts, yan, lambda u: 0.62 * (1.0 - 0.6 * u), lambda u: 0.16 * (1.0 - 0.5 * u), m=6,
                    A=lambda r: 1.0 - r * 0.92, G=lambda u, ca: 0.9 * ss(0.7, 1.0, ca) * ss(0.2, 0.6, u), B=random.random(), uvx=4.0, gur=0.03))
kur("serit", sr)

# ---------------------------------------------------------------- kıyı rulosu: 36° yay, yere oturan çalkantı (yerel: merkez (0,0), yarıçap 6)
pts, yan = [], []
N = 14
for i in range(N):
    u = i / (N - 1)
    an = math.radians(-18 + 36 * u)
    r = 6.0 + 0.15 * math.sin(u * 9.0)
    pts.append(Vector((math.cos(an) * r, math.sin(an) * r, 0.32 + 0.06 * math.sin(u * 11))))
    yan.append(UP.copy())
ky = sweep(pts, yan, lambda u: 0.95 * (0.55 + 0.45 * math.sin(math.pi * u)), lambda u: 1.35 * (0.6 + 0.4 * math.sin(math.pi * u)), m=10,
           A=lambda r: 0.9, G=lambda u, ca: ss(0.35, 0.9, ca), B=0.4, tirtik=0.35, tir_f=3.0, evre=0.3, uvx=2.0, gur=0.07)
kur("kiyi", [ky])

# ---------------------------------------------------------------- iç buhar öbeği (kısa kalın bulut bandı)
pts = [Vector((-1.0 + 2.0 * i / 9, 0.25 * math.sin(i * 0.8), 0.18 * math.sin(i * 1.1))) for i in range(10)]
bl = sweep(pts, [UP.copy() for _ in pts], lambda u: 1.4 * (0.35 + 0.65 * math.sin(math.pi * u)), lambda u: 1.0 * (0.4 + 0.6 * math.sin(math.pi * u)),
           m=10, A=lambda r: 0.3, G=lambda u, ca: ss(0.4, 0.95, ca), B=0.7, tirtik=0.4, tir_f=2.0, evre=0.6, uvx=1.5, gur=0.12)
kur("bulut", [bl])

# ---------------------------------------------------------------- çekirdek: rüzgâr hilalleri + sarılan su + basınç düğümü
bic = []
for k in range(5):
    eks = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))).normalized()
    ref = Vector((0, 0, 1)) if abs(eks.z) < 0.9 else Vector((1, 0, 0))
    e1 = eks.cross(ref).normalized()
    e2 = eks.cross(e1).normalized()
    pts, yan = [], []
    N = 14
    rr = 0.42 + 0.04 * k
    for i in range(N):
        u = i / (N - 1)
        a = k * 1.3 + u * math.radians(210)
        pts.append((e1 * math.cos(a) + e2 * math.sin(a)) * rr * (1.0 + 0.12 * u))
        yan.append(eks.copy())
    bic.append(duz_serit(pts, yan, lambda u: 0.16 * math.sin(math.pi * min(1.0, u * 1.15)) + 0.01, nv=3, B=random.random(), G=0.8))
kur("cekirdek_ruzgar", bic)

cs = []
for k in range(2):
    eks = Vector((0.3 * (1 if k else -1), 0.2, 1.0)).normalized()
    e1 = eks.cross(Vector((1, 0, 0))).normalized()
    e2 = eks.cross(e1).normalized()
    pts, yan = [], []
    N = 18
    for i in range(N):
        u = i / (N - 1)
        a = k * math.pi + u * math.radians(300)
        pts.append((e1 * math.cos(a) + e2 * math.sin(a)) * 0.36 + eks * 0.06 * math.sin(u * 6))
        yan.append(eks.copy())
    cs.append(sweep(pts, yan, lambda u: 0.26 * math.sin(math.pi * (0.05 + 0.9 * u)), lambda u: 0.09, m=6,
                    G=lambda u, ca: ss(0.75, 1.0, abs(ca)) * 0.9, B=random.random(), uvx=2.0, gur=0.0))
kur("cekirdek_su", cs)

# basınç düğümü: üç kısa kıvrık lob (küre değil)
dg = []
for k in range(3):
    a = k * math.tau / 3
    pts = [Vector((math.cos(a + u * 2.2) * 0.12 * (1 - u * 0.3), math.sin(a + u * 2.2) * 0.12, (u - 0.5) * 0.18)) for u in [i / 6 for i in range(7)]]
    dg.append(sweep(pts, [UP.copy() for _ in pts], lambda u: 0.2 * math.sin(math.pi * (0.1 + 0.8 * u)), lambda u: 0.16 * math.sin(math.pi * (0.1 + 0.8 * u)),
                    m=6, G=lambda u, ca: 0.0, B=0.5))
kur("cekirdek_ic", dg)

# ---------------------------------------------------------------- akıntı: +Y boyunca 10 m, iki iplik burgulu su
ak = []
N = 40
L = 10.0
pts = [Vector((0.05 * math.sin(i * 0.9), L * i / (N - 1), 0.05 * math.cos(i * 0.7))) for i in range(N)]
ak.append(sweep(pts, [UP.copy() for _ in pts], lambda u: 0.34 * (0.75 + 0.25 * math.sin(u * 37)) * (1.0 - 0.45 * u),
                lambda u: 0.3 * (0.8 + 0.2 * math.cos(u * 29)) * (1.0 - 0.45 * u), m=8, A=lambda r: 0.05 + r * 0.95,
                G=lambda u, ca: 0.0, B=0.2, uvx=10.0))
for k in range(2):
    pts = []
    for i in range(N):
        u = i / (N - 1)
        a = k * math.pi + u * 34.0
        pts.append(Vector((math.cos(a) * 0.19 * (1 - 0.4 * u), L * u, math.sin(a) * 0.19 * (1 - 0.4 * u))))
    ak.append(sweep(pts, [Vector((0, 0, 1)) for _ in pts], lambda u: 0.11 * (1 - 0.5 * u), lambda u: 0.07 * (1 - 0.5 * u), m=5,
                    A=lambda r: 0.05 + r * 0.95, G=lambda u, ca: 0.85 * ss(0.5, 1.0, ca), B=0.6 + 0.2 * k, uvx=10.0))
kur("akinti", ak)

# ---------------------------------------------------------------- ıslak leke dokusu
S = 128
px = []
for yy in range(S):
    for xx in range(S):
        x = (xx + 0.5) / S * 2 - 1
        z = (yy + 0.5) / S * 2 - 1
        r = math.hypot(x, z)
        an = math.atan2(z, x)
        kenar = 0.78 + 0.1 * math.sin(an * 5 + 1.0) + 0.07 * math.sin(an * 11 + 2.0) + 0.06 * noise.noise(Vector((x * 3, z * 3, 0.5)))
        ic_ = r < kenar
        a = 0.0
        if ic_:
            a = 0.55 + 0.25 * (1.0 if r > kenar - 0.08 else 0.0)   # kenarda biraz daha koyu çizgi (kurumaya başlayan kıyı)
        px += [0.12, 0.17, 0.2, a]

disa_aktar(ID, dokular={"islak": (S, px)}, seviye=1)

# ---------------------------------------------------------------- önizleme (ışık alan 3 bant; oyundaki gölgelendiricinin kaba eşi)
if "--onizle" in sys.argv:
    import datetime

    def hx(h):
        return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))

    PAL = {"K": ["425F73", "8BAFBF", "D9ECEE"], "W": ["124667", "289BBF", "C3F4FA"], "R": ["236AA3", "65CCED", "E0FCFF"], "J": ["126484", "40C5DE", "E1FFFF"]}
    REN = {"duvar": "K", "ic": "K", "bulut": "K", "serit": "W", "kiyi": "W", "akinti": "W", "cekirdek_su": "W", "cekirdek_ruzgar": "R", "cekirdek_ic": "J"}
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH':
            continue
        p = PAL[REN.get(ob.name, "K")]
        mat = bpy.data.materials.new("m_" + ob.name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        L_ = nt.links.new
        df = nt.nodes.new("ShaderNodeBsdfDiffuse")
        s2 = nt.nodes.new("ShaderNodeShaderToRGB"); L_(df.outputs[0], s2.inputs[0])
        cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
        el = cr.color_ramp.elements
        el[0].position = 0.0; el[0].color = (*hx(p[0]), 1)
        el[1].position = 0.12; el[1].color = (*hx(p[1]), 1)
        e3 = el.new(0.55); e3.color = (*hx(p[2]), 1)
        bw = nt.nodes.new("ShaderNodeRGBToBW"); L_(s2.outputs[0], bw.inputs[0]); L_(bw.outputs[0], cr.inputs[0])
        at = nt.nodes.new("ShaderNodeVertexColor"); at.layer_name = "Col"
        sp = nt.nodes.new("ShaderNodeSeparateColor"); L_(at.outputs["Color"], sp.inputs[0])
        gt = nt.nodes.new("ShaderNodeMath"); gt.operation = 'GREATER_THAN'; L_(sp.outputs[1], gt.inputs[0]); gt.inputs[1].default_value = 0.6
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; L_(gt.outputs[0], mx.inputs[0]); L_(cr.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*hx(p[2]), 1)
        em = nt.nodes.new("ShaderNodeEmission"); L_(mx.outputs[2], em.inputs["Color"])
        out = nt.nodes.new("ShaderNodeOutputMaterial"); L_(em.outputs[0], out.inputs[0])
        ob.data.materials.clear()
        ob.data.materials.append(mat)
    sc = bpy.context.scene
    # kopyalar: kıyı halkası 10 parça (36° x 10), 6 bulut; çekirdek + akıntı ayrı köşede
    kob = bpy.data.objects["kiyi"]
    for i in range(1, 10):
        c = kob.copy(); c.rotation_euler = (0, 0, math.radians(36 * i)); sc.collection.objects.link(c)
    bob = bpy.data.objects["bulut"]
    for i in range(6):
        c = bob.copy() if i else bob
        a = i * math.tau / 6
        c.location = (math.cos(a) * 2.2, math.sin(a) * 2.2, 1.0 + (i % 3) * 1.1)
        c.rotation_euler = (0, 0, a + 1.6)
        if i:
            sc.collection.objects.link(c)
    for ad in ("cekirdek_ruzgar", "cekirdek_su", "cekirdek_ic"):
        bpy.data.objects[ad].location = (14, 0, 2)
        bpy.data.objects[ad].scale = (3, 3, 3)
    bpy.data.objects["akinti"].location = (12, -5, 0.5)
    sun = bpy.data.objects.new("gunes", bpy.data.lights.new("gunes", 'SUN'))
    sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(30))
    sc.collection.objects.link(sun)
    # (Diffuse→ShaderToRGB yalnız ışıkla çalışır; emisyon bantları ondan türetilir)
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.eevee.taa_render_samples = 16
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.05, 0.06, 0.09)
    sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'
    kl = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    from mathutils import Euler
    for ad, loc, rot, olc in [("yan", (3, -30, 3.5), (90, 0, 0), 22.0), ("ust", (3, 0, 30), (0, 0, 0), 22.0),
                              ("capraz", (-16, -18, 13), (62, 0, -42), 20.0), ("cekirdek", (14, -10, 2), (90, 0, 0), 4.0),
                              ("akinti", (12, -12, 4), (70, 0, 0), 7.0)]:
        cam.location = loc
        cam.rotation_euler = Euler(tuple(math.radians(v) for v in rot))
        cam.data.ortho_scale = olc
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (ID, ad))
        bpy.ops.render.render(write_still=True)
    print("ONIZLEME bitti")
