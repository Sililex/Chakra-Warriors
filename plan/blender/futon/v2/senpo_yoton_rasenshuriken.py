# Senpō: Yōton Rasenshuriken (Fūton rehberi kart 081, palet R + lav kabuğu): lav kabuklu sarmal disk.
# Koyu kaya göbeği (sıcak yarıklar oyunda gölgelendiriciyle açılır), çevresinde dört ayrı rüzgâr kanadı (uzun keskin ön lif + parçalı
# arka lifler), çekirdeğin çevresinde üç farklı eğimde akış çizgisi, dış çeperde kısa kesik halka; uçuşta savrulan lav damlası,
# disk arkasında ayrı kökten iz. Çarpma: önce yayılan kesme yayı, sonra kabarıp çöken lav kubbesi, yay çizen lav ipleri,
# dağılan kabuk taşları (sert, düz pahlı yüzler), soğuyan lav gölü.
# Eksen: Blender +Y = ileri (Godot -Z), +Z = yukarı. Disk Blender XY düzleminde (Godot XZ).
# Çalıştır: blender -b -t 3 --python plan/blender/futon/v2/senpo_yoton_rasenshuriken.py -- --onizle
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
import bpy, bmesh
from mathutils import Vector, Matrix, noise
from v2_kit import *

ID = "senpo_yoton_rasenshuriken"
basla(81)


def yuzey(ad, fn, nu, nv, renk, kapali_v=True, sert=False):
    """fn(u, v) -> (konum, R, G, B). u 0..1 (kutuptan kutba / merkezden kenara), v 0..1 çevre. Kutuplar tek noktada birleşir."""
    y = Yap()
    sat = []
    for i in range(nu + 1):
        u = i / nu
        s = []
        for j in range(nv):
            v = j / nv
            p, r, g, b = fn(u, v)
            s.append(y.nokta(p, r, g, b, (u, v)))
        sat.append(s)
    for i in range(nu):
        for j in range(nv if kapali_v else nv - 1):
            a, b_ = sat[i][j], sat[i][(j + 1) % nv]
            c, d = sat[i + 1][(j + 1) % nv], sat[i + 1][j]
            y.F.append((a, b_, c, d))
    ob = y.kur(ad)
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)   # kutuplar tek köşe (yumuşatmada sıkışma olmasın)
    bm.to_mesh(ob.data); bm.free()
    if sert:
        ob["sert"] = 1
    return ob


def gurul(p, olc, guc, tohum=0.0):
    return noise.noise(p * olc + Vector((tohum, tohum * 0.7, 3.1))) * guc


# ---------------------------------------------------------------- çekirdek: basık, topaklı kaya göbeği (yarıklar oyunda)
def cekirdek(u, v):
    th = u * math.pi
    ph = v * math.tau
    d = Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
    r = 0.30 * (1.0 + gurul(d, 2.3, 0.16, 1.0) + gurul(d, 5.0, 0.05, 4.0))
    p = Vector((d.x * r, d.y * r, d.z * r * 0.82))
    return p, 0.0, random.random() * 0.0 + 0.3, 1.0


yuzey("cekirdek", cekirdek, 14, 28, None)


# ---------------------------------------------------------------- kabuk plakaları: göbeğe yapışık koyu kaya adaları (sert, pahlı)
def sert_parca(ad, merkezler, olcek, yassi, tohum):
    """her merkezde rastgele noktalardan dışbükey gövde → tek pah (geniş, temiz düzlemler), sert gölgeleme için köşeler ayrılır"""
    me = bpy.data.meshes.new(ad)
    bm = bmesh.new()
    rnd = random.Random(tohum)
    for (c, nrm, s) in merkezler:
        nrm = Vector(nrm).normalized()
        t1 = nrm.orthogonal().normalized()
        t2 = nrm.cross(t1)
        pts = []
        for k in range(11):
            a = rnd.uniform(0, math.tau)
            rr = rnd.uniform(0.55, 1.0)
            h = rnd.uniform(-1, 1) * yassi
            pts.append(Vector(c) + (t1 * math.cos(a) * rr + t2 * math.sin(a) * rr * rnd.uniform(0.6, 1.0)) * s * olcek + nrm * h * s * olcek)
        vs = [bm.verts.new(p) for p in pts]
        bmesh.ops.convex_hull(bm, input=vs)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    # tek kademeli pah: geniş temiz düzlemler, gürültülü köşeli görüntü değil
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.12 * olcek, segments=1, affect='EDGES', profile=0.5, clamp_overlap=True)
    bmesh.ops.split_edges(bm, edges=list(bm.edges))
    bm.to_mesh(me)
    bm.free()
    vc = me.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
    for i, vx in enumerate(me.vertices):
        vc.data[i].color = (0.0, rnd.random(), 0.0, 1.0)   # B = 0: katı kaya (yarık yok, yalnız ince kızıl damar)
    uvl = me.uv_layers.new(name="UV")
    for lp in me.loops:
        co = me.vertices[lp.vertex_index].co
        uvl.data[lp.index].uv = (co.x * 2 + 0.5, co.y * 2 + 0.5)
    for pl in me.polygons:
        pl.use_smooth = False
    me.update()
    me.calc_normals_split() if hasattr(me, "calc_normals_split") else None
    ob = bpy.data.objects.new(ad, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


pl = []
for k in range(7):
    th = math.acos(random.uniform(-0.7, 0.9))
    ph = k * math.tau / 7 + random.uniform(-0.3, 0.3)
    d = Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th) * 0.82))
    pl.append((d * 0.30, d, random.uniform(0.8, 1.2)))
sert_parca("kaya_kabuk", pl, 0.11, 0.35, 5)


# ---------------------------------------------------------------- rüzgâr kanatları (unshaded şerit: köşe sayısı yeterli, bölünmez)
def serit(y, nokta_fn, n, en_fn, g_fn, ton, evre, kalin=0.0, yukari=Vector((0, 0, 1)), uv_tekrar=1.0):
    """nokta_fn(u) merkez çizgi; en_fn(u) yarı genişlik (düzlemde); kesit 5 köşe: arka kenar → orta (hafif kabarık) → ön kenar.
    R = u (kökten uca), G = kenar (1 = keskin ön kenar), UV.x = akış, UV.y = kesit."""
    sat = []
    for i in range(n):
        u = i / (n - 1)
        p = nokta_fn(u)
        t = (nokta_fn(min(1.0, u + 0.01)) - nokta_fn(max(0.0, u - 0.01))).normalized()
        yan = t.cross(yukari).normalized()   # ön kenar tarafı
        w = en_fn(u)
        s = []
        for j, (q, g) in enumerate(((-1.0, 0.0), (-0.5, 0.0), (0.0, 0.35), (0.5, 0.95), (1.0, 1.0))):
            z = kalin * (1.0 - q * q) * (1.0 - 0.7 * u)
            s.append(y.nokta(p + yan * q * w + yukari * z, u, g_fn(g, u), ton, (u * uv_tekrar, j / 4.0)))
        sat.append(s)
    for i in range(n - 1):
        for j in range(4):
            y.F.append((sat[i][j], sat[i][j + 1], sat[i + 1][j + 1], sat[i + 1][j]))


def kanat_yolu(a0, r0, r1, sup, z0=0.0, zeg=0.0):
    def f(u):
        a = a0 - sup * u ** 1.25            # uç geride kalır (dönüş +açı yönünde)
        r = r0 + (r1 - r0) * u
        return Vector((math.cos(a) * r, math.sin(a) * r, z0 + zeg * u))
    return f


on = Yap()      # uzun keskin ön lif (tek parça, dolu)
arka = Yap()    # parçalı arka lifler (çapraz, aralarında koyu boşluk)
for k in range(4):
    a0 = k * math.tau / 4
    ev = k * 0.25
    # kök çekirdeğin içinden incecik çıkar (küt kesik kök görünmesin), %25'te tam en, uca doğru incelir
    serit(on, kanat_yolu(a0, 0.22, 1.16, 1.05), 24, lambda u: (0.03 + 0.2 * math.sin(min(1.0, u / 0.25) * math.pi * 0.5)) * (1 - 0.62 * u),
          lambda g, u: g, 1.0, ev, kalin=0.035)
    for m, (da, r1, zeg) in enumerate(((-0.22, 1.02, 0.05), (-0.40, 0.88, -0.05))):
        serit(arka, kanat_yolu(a0 + da, 0.28, r1, 0.95 + 0.1 * m, 0.0, zeg), 18, lambda u: (0.012 + 0.07 * math.sin(min(1.0, u / 0.2) * math.pi * 0.5)) * (1 - 0.6 * u),
              lambda g, u: g * 0.6, 0.7, ev + 0.1 * m, kalin=0.015, uv_tekrar=1.6)
o1 = on.kur("kanat"); o1["sert"] = 1
o2 = arka.kur("kanat_arka"); o2["sert"] = 1


# ---------------------------------------------------------------- çekirdek akış çizgileri: üç farklı eğim düzleminde kesik halka
cz = Yap()
for k, (ex, ey) in enumerate(((0, 0), (62, 20), (-58, -35))):
    M = Matrix.Rotation(math.radians(ey), 3, 'Y') @ Matrix.Rotation(math.radians(ex), 3, 'X')
    yk = M @ Vector((0, 0, 1))
    rr = 0.40 + 0.03 * k
    serit(cz, lambda u, M=M, rr=rr: M @ Vector((math.cos(u * math.tau) * rr, math.sin(u * math.tau) * rr, 0)), 40,
          lambda u: 0.022, lambda g, u: g, 0.6, k * 0.3, yukari=yk, uv_tekrar=2.0)
for i in range(len(cz.R)):
    cz.R[i] = 0.15    # halka: uç incelmesi yok
o = cz.kur("cizgi"); o["sert"] = 1

# dış çeper: kısa ve kesintili çevre çizgisi (hızda kanatlar kaybolmasın, ters dönüş hissi olmasın)
hl = Yap()
serit(hl, lambda u: Vector((math.cos(u * math.tau) * 1.22, math.sin(u * math.tau) * 1.22, 0)), 72, lambda u: 0.03,
      lambda g, u: g, 0.5, 0.0, uv_tekrar=3.0)
for i in range(len(hl.R)):
    hl.R[i] = 0.1
o = hl.kur("halka"); o["sert"] = 1


# ---------------------------------------------------------------- iz (ayrı kök): disk arkasında iki aralıklı sarmal şerit
iz = Yap()
for k in range(2):
    def yolf(u, k=k):
        a = k * math.pi + u * math.tau * 1.3
        r = 0.55 * (1.0 - 0.6 * u)
        return Vector((math.cos(a) * r, -u * 3.2, math.sin(a) * r * 0.45))
    serit(iz, yolf, 30, lambda u: 0.05 * (1 - u) + 0.015, lambda g, u: g, 0.6, k * 0.5, yukari=Vector((0, 1, 0)), uv_tekrar=1.5)
o = iz.kur("iz"); o["sert"] = 1


# ---------------------------------------------------------------- savrulan lav damlası (gözyaşı, ileri +Y)
dm = tup([Vector((0, 0.06 * i, 0)) for i in range(6)], lambda u: (0.055 * (1 - u) ** 0.7 + 0.008, 0.055 * (1 - u) ** 0.7 + 0.008),
         m=8, ton=1.0, kapa_bas=True)
dm.B = [1.0] * len(dm.B)
dm.R = [0.0] * len(dm.R)
dm.kur("damla")


# ---------------------------------------------------------------- çarpma: lav kubbesi (birim yarıçap, taşan dudak)
def kubbe(u, v):
    # u 0 tepe → 1 taban dudağı (dışa taşar)
    ph = v * math.tau
    th = u * math.pi * 0.5
    d = Vector((math.cos(ph), math.sin(ph), 0))
    r = math.sin(th) * (1.0 + 0.18 * max(0.0, (u - 0.75) / 0.25) ** 2)
    z = math.cos(th) * 0.92
    p = Vector((d.x * r, d.y * r, z))
    p += Vector((gurul(p, 2.0, 0.09, 2.0), gurul(p, 2.0, 0.09, 7.0), gurul(p, 2.4, 0.07, 9.0)))
    p.z = max(p.z, 0.0) if u > 0.95 else p.z
    return p, u, 0.5, 1.0


yuzey("kubbe", kubbe, 12, 32, None)


# ---------------------------------------------------------------- soğuyan lav gölü (loblu, yassı, yuvarlak kenar)
def gol(u, v):
    ph = v * math.tau
    kr = 1.0 + 0.16 * math.sin(ph * 5 + 0.7) + 0.08 * math.sin(ph * 9 + 2.0) + 0.05 * math.sin(ph * 13)
    r = u * kr
    z = 0.10 * (1.0 - u ** 6) + 0.012 * noise.noise(Vector((math.cos(ph) * r * 3, math.sin(ph) * r * 3, 1.3)))
    return Vector((math.cos(ph) * r, math.sin(ph) * r, z)), u, 0.5, 1.0


yuzey("gol", gol, 8, 40, None)


# ---------------------------------------------------------------- yay çizen lav ipi (kökten 6.5 m öteye, 2.6 m tepe)
yolp = []
for i in range(14):
    u = i / 13
    yolp.append(Vector((0.12 * math.sin(u * 3.0), 6.5 * u, 2.6 * 4 * u * (1 - u) + 0.1)))
ip = tup(yolp, lambda u: (0.20 * (1 - u * 0.65), 0.20 * (1 - u * 0.65)), m=8, ton=1.0)
ip.B = [1.0] * len(ip.B)
ip.kur("ip")


# ---------------------------------------------------------------- kabuk taşları (sert, düz pahlı)
for k in range(3):
    sert_parca("kaya%d" % k, [((0, 0, 0), (random.uniform(-0.3, 0.3), random.uniform(-0.3, 0.3), 1), 1.0)], 0.6, 0.55, 20 + k)


# ---------------------------------------------------------------- kesme yayı: üç hilal (birim yarıçap), uçlar ince
ks = Yap()
for k in range(3):
    a0 = k * math.tau / 3
    serit(ks, lambda u, a0=a0: Vector((math.cos(a0 + u * 1.75), math.sin(a0 + u * 1.75), 0)), 30,
          lambda u: 0.07 * math.sin(u * math.pi) + 0.01, lambda g, u: g, 1.0, k * 0.3, kalin=0.02)
# R: hilalin ortası kök (0), iki ucu uç (1) → ortadan açılır, uçlar ince
for i in range(len(ks.R)):
    ks.R[i] = abs(ks.UV[i][0] * 2.0 - 1.0)
o = ks.kur("kesme"); o["sert"] = 1


disa_aktar(ID)


# ---------------------------------------------------------------- önizleme (oyundaki gölgelendiricilerin kaba eşi)
if "--onizle" in sys.argv:
    def hx(h):
        return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))

    def lav_mat(ad, katı=False):
        mat = bpy.data.materials.new(ad)
        mat.use_nodes = True
        nt = mat.node_tree; nt.nodes.clear(); L = nt.links.new
        tc = nt.nodes.new("ShaderNodeTexCoord")
        vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs["Scale"].default_value = 9.0
        L(tc.outputs["Object"], vo.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
        el = cr.color_ramp.elements
        el[0].position = 0.0; el[0].color = (*hx("FFC24A"), 1)
        el[1].position = 0.03 if not katı else 0.0; el[1].color = (*hx("FF7828"), 1)
        e3 = el.new(0.07 if not katı else 0.02); e3.color = (*hx("492A2B"), 1)
        L(vo.outputs["Distance"], cr.inputs[0])
        bs = nt.nodes.new("ShaderNodeBsdfDiffuse"); L(cr.outputs[0], bs.inputs["Color"])
        em = nt.nodes.new("ShaderNodeEmission"); L(cr.outputs[0], em.inputs["Color"])
        mx = nt.nodes.new("ShaderNodeMixShader")
        sr = nt.nodes.new("ShaderNodeSeparateColor"); L(cr.outputs[0], sr.inputs[0])
        L(sr.outputs[0], mx.inputs[0]); L(bs.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2])
        out = nt.nodes.new("ShaderNodeOutputMaterial"); L(mx.outputs[0], out.inputs[0])
        return mat

    def akim_mat(ad, pal):
        mat = bpy.data.materials.new(ad)
        mat.use_nodes = True
        nt = mat.node_tree; nt.nodes.clear(); L = nt.links.new
        at = nt.nodes.new("ShaderNodeVertexColor"); at.layer_name = "Col"
        sp = nt.nodes.new("ShaderNodeSeparateColor"); L(at.outputs["Color"], sp.inputs[0])
        cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
        el = cr.color_ramp.elements
        el[0].position = 0.0; el[0].color = (*hx(pal[0]), 1)
        el[1].position = 0.3; el[1].color = (*hx(pal[1]), 1)
        e3 = el.new(0.8); e3.color = (*hx(pal[2]), 1)
        L(sp.outputs[1], cr.inputs[0])
        em = nt.nodes.new("ShaderNodeEmission"); L(cr.outputs[0], em.inputs["Color"])
        out = nt.nodes.new("ShaderNodeOutputMaterial"); L(em.outputs[0], out.inputs[0])
        return mat

    R_ = ["236AA3", "65CCED", "E0FCFF"]
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH':
            continue
        if ob.name in ("kanat", "kanat_arka", "cizgi", "halka", "iz", "kesme"):
            m = akim_mat("m_" + ob.name, R_)
        else:
            m = lav_mat("m_" + ob.name, ob.name.startswith("kaya"))
        ob.data.materials.clear(); ob.data.materials.append(m)
    yer = {"cekirdek": (0, 0, 0), "kaya_kabuk": (0, 0, 0), "kanat": (0, 0, 0), "kanat_arka": (0, 0, 0), "cizgi": (0, 0, 0),
           "halka": (0, 0, 0), "iz": (0, 0, 0), "damla": (1.5, 0.6, 0.2),
           "kubbe": (5, 0, 0), "gol": (5, 4, 0), "ip": (8.5, -3, 0), "kaya0": (3.5, 3, 0), "kaya1": (4, 3, 0), "kaya2": (4.5, 3, 0),
           "kesme": (5, -4, 0.1)}
    for ad, p in yer.items():
        bpy.data.objects[ad].location = p
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.eevee.taa_render_samples = 16
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.32, 0.36, 0.42)
    sc.view_settings.view_transform = 'Standard'
    sun = bpy.data.objects.new("gunes", bpy.data.lights.new("gunes", 'SUN'))
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(40), 0, math.radians(30))
    sc.collection.objects.link(sun)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'
    kl = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    for ad, loc, hedef, olc in (("disk_ust", (0, -0.01, 8), (0, 0, 0), 3.0),
                                ("disk_capraz", (3.2, -3.2, 2.2), (0, -0.3, 0), 3.4),
                                ("disk_yan", (0, -8, 0.0), (0, 0, 0), 3.0),
                                ("carpma", (5, -14, 9), (5.5, 0, 0.5), 15.0)):
        cam.location = loc
        d = (Vector(hedef) - Vector(loc)).normalized()
        cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = olc
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (ID, ad))
        bpy.ops.render.render(write_still=True)
    print("ONIZLEME tamam")
