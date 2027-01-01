# Doton v2 kart 041-048 yardımcıları (d33_40_yardim kopyası + iz dokuları + enerji önizlemesi; şekiller her tekniğin kendi betiğinde).
# Köşe rengi (rehber): R = yüzeye yakınlık (0 gömülü kök → 1 dış yüz; R < 0.18 koyu kök bandı), G = kırık kenar (>= 0.62 ışık alan sırt),
# B = hareket evresi, A = çözülme sırası (0 önce çözülür).
# Sert kaya: dışbükey kabuk + tek kademeli pah (geniş düz yüzler, temiz pah şeridi = ışık alan sırt), her yüz kendi köşeleriyle (keskin
# normal); ad "tas"/"kaya"/"sert" ile başlar → disa_aktar alt bölüm uygulamaz. Yumuşak parça (çamur / tortu) Yap ile kurulur, bölünür.
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
import bpy, bmesh
from mathutils import Vector, Matrix, noise
from v2_kit import *   # noqa


def _ss(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a) if b != a else 0.0))
    return t * t * (3 - 2 * t)


def kaya(ad, pts, pah=0.05, kok_z=None, kok_bant=0.25, evre=None, a_fn=None, r_fn=None, uv_olcek=1.0, birles=14.0, keskin=38.0):
    """Dışbükey kabuk + pah. pts: Vector listesi (Blender ekseni, +Z yukarı). kok_z: bu yükseklikten aşağısı gömülü (R düşer).
    a_fn(p, merkez, boy) -> A; r_fn(p) -> R (verilmezse kok_z'ye göre). Döner: nesne."""
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(Vector(p))
    bmesh.ops.convex_hull(bm, input=bm.verts[:])
    # kabuk içinde kalan köşeleri at
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    # neredeyse düzlemdeş üçgenleri tek geniş yüze birleştir (birles derece)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(birles), verts=bm.verts[:], edges=bm.edges[:])
    pah_yuz = set()
    keskin_k = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(keskin)]
    if pah > 0 and keskin_k:
        # yalnız gerçek kırık kenarlar (keskin derece üstü) pahlanır: az sayıda, temiz ışık sırtı
        r = bmesh.ops.bevel(bm, geom=keskin_k + list({v for e in keskin_k for v in e.verts}), offset=pah, offset_type='OFFSET', segments=1, profile=0.5,
                            affect='EDGES', clamp_overlap=True)
        pah_yuz = set(r["faces"])
    bm.faces.ensure_lookup_table()
    mn = Vector((min(v.co.x for v in bm.verts), min(v.co.y for v in bm.verts), min(v.co.z for v in bm.verts)))
    mx = Vector((max(v.co.x for v in bm.verts), max(v.co.y for v in bm.verts), max(v.co.z for v in bm.verts)))
    merkez = (mn + mx) * 0.5
    boy = max((mx - mn).length * 0.5, 1e-3)
    ev = random.random() if evre is None else evre
    V, F, R, G, B, UV, A = [], [], [], [], [], [], []
    for f in bm.faces:
        sirt = f in pah_yuz
        idx = []
        for lp in f.loops:
            p = lp.vert.co.copy()
            if r_fn:
                rr = r_fn(p)
            elif kok_z is not None:
                rr = 0.05 + 0.95 * _ss(kok_z, kok_z + kok_bant, p.z)
            else:
                rr = 1.0
            aa = a_fn(p, merkez, boy) if a_fn else 1.0 - 0.75 * min(1.0, (p - merkez).length / boy) + 0.08 * noise.noise(p * 3.0)
            V.append(p); R.append(rr); G.append(1.0 if sirt else 0.0); B.append(ev)
            UV.append(((p.x + p.z * 0.3) * uv_olcek, (p.y + p.z * 0.7) * uv_olcek)); A.append(max(0.0, min(1.0, aa)))
            idx.append(len(V) - 1)
        F.append(tuple(idx))
    bm.free()
    ob = nesne(ad, V, F, R, G, B, UV, A)
    for p in ob.data.polygons:
        p.use_smooth = False
    ob["sert"] = 1
    return ob


def birlestir(ad, obs):
    """Aynı malzemeli sabit parçaları tek nesnede birleştir (rehber kural 1)"""
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = ad
    o.data.name = ad
    o["sert"] = 1
    return o


def tas_noktalari(rx, ry, rz, n=12, puruz=0.18, tohum=None, alt_duz=None):
    """Elipsoid üstünde düzensiz nokta bulutu (geniş düzlemli kaya için az nokta). alt_duz: z bu değerde kesilir (yerde oturan taban)"""
    if tohum is not None:
        random.seed(tohum)
    pts = []
    altin = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        y = 1 - (i + 0.5) / n * 2
        rr = math.sqrt(max(0.0, 1 - y * y))
        a = i * altin + random.uniform(-0.35, 0.35)
        k = 1.0 + random.uniform(-puruz, puruz)
        p = Vector((math.cos(a) * rr * rx * k, math.sin(a) * rr * ry * k, y * rz * k))
        if alt_duz is not None:
            p.z = max(p.z, alt_duz)
        pts.append(p)
    return pts


def ucgen_say(ob):
    ob.data.calc_loop_triangles()
    return len(ob.data.loop_triangles)


def yap_kur(y, ad, A=None):
    """Yap → nesne (isteğe bağlı A listesi / fonksiyonu)"""
    if callable(A):
        A = [A(i, y.V[i]) for i in range(len(y.V))]
    return nesne(ad, y.V, y.F, y.R, y.G, y.B, y.UV, A)


def halka_yuzey(fn, nu, nv, kapali_v=True, ton_fn=None):
    """Parametrik yüzey: fn(u, v) -> (p, r, g, b). u 0..1 (nu+1 halka), v 0..1 çevre (kapalıysa nv köşe). Döner Yap."""
    y = Yap()
    sat = []
    nvv = nv if kapali_v else nv + 1
    for i in range(nu + 1):
        u = i / nu
        s = []
        for j in range(nvv):
            v = j / nv
            p, r, g, b = fn(u, v)
            s.append(y.nokta(p, r, g, b, (u, v)))
        sat.append(s)
    for i in range(nu):
        for j in range(nv):
            j2 = (j + 1) % nvv if kapali_v else j + 1
            y.F.append((sat[i][j], sat[i][j2], sat[i + 1][j2], sat[i + 1][j]))
    return y


# ---------------------------------------------------------------- önizleme (oyundaki 3 bantlı ışıklı taş / çamur gölgelendiricisinin kaba eşi)
PAL = {"T": ["D0A274", "90664B", "49362F"], "S": ["BA9268", "82604B", "3C302C"], "M": ["AE8052", "704C37", "392B28"],
       "Y": ["AE9574", "68503F", "302825"], "A": ["ABB2B9", "656779", "303039"], "D": ["C19668", "846349", "45372F"],
       "K": ["F3EDD3", "D9C8A5", "8E785F"]}


def _hx(h):
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


def _malzeme(ad, pal, camur=False):
    c0, c1, c2 = (_hx(x) for x in PAL[pal])
    mat = bpy.data.materials.new("m_" + ad)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    L = nt.links.new
    at = nt.nodes.new("ShaderNodeVertexColor"); at.layer_name = "Col"
    sp = nt.nodes.new("ShaderNodeSeparateColor"); L(at.outputs["Color"], sp.inputs[0])
    # taban renk: kök (R < eşik) koyu, sırt (G >= 0.62) açık
    kok = nt.nodes.new("ShaderNodeMath"); kok.operation = 'LESS_THAN'; L(sp.outputs[0], kok.inputs[0]); kok.inputs[1].default_value = 0.2 if camur else 0.18
    m1 = nt.nodes.new("ShaderNodeMix"); m1.data_type = 'RGBA'; L(kok.outputs[0], m1.inputs[0])
    m1.inputs[6].default_value = (*c1, 1); m1.inputs[7].default_value = (*c2, 1)
    srt = nt.nodes.new("ShaderNodeMath"); srt.operation = 'GREATER_THAN'; L(sp.outputs[1], srt.inputs[0]); srt.inputs[1].default_value = 0.62
    sm = nt.nodes.new("ShaderNodeMath"); sm.operation = 'MULTIPLY'; L(srt.outputs[0], sm.inputs[0]); sm.inputs[1].default_value = 0.0 if camur else 0.55
    m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = 'RGBA'; L(sm.outputs[0], m2.inputs[0]); L(m1.outputs[2], m2.inputs[6]); m2.inputs[7].default_value = (*c0, 1)
    # ışık bandı: diffuse → RGB → sabit rampa (gölge / ana / ışık)
    df = nt.nodes.new("ShaderNodeBsdfDiffuse"); df.inputs["Color"].default_value = (1, 1, 1, 1)
    s2r = nt.nodes.new("ShaderNodeShaderToRGB"); L(df.outputs[0], s2r.inputs[0])
    bw = nt.nodes.new("ShaderNodeRGBToBW"); L(s2r.outputs[0], bw.inputs[0])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
    el = cr.color_ramp.elements
    el[0].position = 0.0; el[0].color = (0.42, 0.42, 0.42, 1)
    el[1].position = 0.12; el[1].color = (0.85, 0.85, 0.85, 1)
    e3 = el.new(0.45); e3.color = (1.2, 1.2, 1.2, 1)
    L(bw.outputs[0], cr.inputs[0])
    mm = nt.nodes.new("ShaderNodeMix"); mm.data_type = 'RGBA'; mm.blend_type = 'MULTIPLY'; mm.inputs[0].default_value = 1.0
    L(m2.outputs[2], mm.inputs[6]); L(cr.outputs[0], mm.inputs[7])
    em = nt.nodes.new("ShaderNodeEmission"); L(mm.outputs[2], em.inputs["Color"])
    out = nt.nodes.new("ShaderNodeOutputMaterial"); L(em.outputs[0], out.inputs[0])
    return mat


def onizle_isikli(id_, pal="T", yerlesim=None, acilar=None, renkler=None, camurlar=(), zemin=True, ek="", enerjiler=None):
    """Işıklı bantlı önizleme. acilar: [(ad, kamera, hedef, ortho_olcek)]; renkler: {nesne: palet}; camurlar: çamur malzemeli nesneler"""
    renkler = renkler or {}
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH' or "Col" not in ob.data.color_attributes:
            continue
        ob.data.materials.clear()
        if enerjiler and ob.name in enerjiler:
            ob.data.materials.append(_enerji_malzeme(ob.name, enerjiler[ob.name]))
        else:
            ob.data.materials.append(_malzeme(ob.name, renkler.get(ob.name, pal), ob.name in camurlar))
    for ad, p in (yerlesim or {}).items():
        if ad in bpy.data.objects:
            if len(p) == 2:
                bpy.data.objects[ad].location = p[0]
                bpy.data.objects[ad].rotation_euler = p[1]
            else:
                bpy.data.objects[ad].location = p
    sc = bpy.context.scene
    if zemin:
        bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -0.005))
        zp = bpy.context.active_object
        zp.name = "_zemin"
        zm = bpy.data.materials.new("zemin"); zm.use_nodes = True
        zm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.16, 0.2, 0.12, 1)
        zm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1.0
        zp.data.materials.append(zm)
    sun = bpy.data.objects.new("gunes", bpy.data.lights.new("gunes", 'SUN'))
    sun.data.energy = 3.5
    sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(35))
    sc.collection.objects.link(sun)
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.eevee.taa_render_samples = 16
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.35, 0.4, 0.48)
    sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam); sc.camera = cam
    kl = os.path.join("D:/Naruto 3D Game", "Ekran görüntüleri", "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    cikan = []
    for ad, loc, hedef, olcek in acilar:
        cam.location = Vector(loc)
        f = (Vector(hedef) - Vector(loc)).normalized()
        up = Vector((0, 0, 1)) if abs(f.z) < 0.98 else Vector((0, 1, 0))
        x = f.cross(up).normalized()
        y = x.cross(f).normalized()
        cam.matrix_world = Matrix((
            (x.x, y.x, -f.x, loc[0]), (x.y, y.y, -f.y, loc[1]), (x.z, y.z, -f.z, loc[2]), (0, 0, 0, 1)))
        if olcek > 0:
            cam.data.type = 'ORTHO'
            cam.data.ortho_scale = olcek
        else:
            cam.data.type = 'PERSP'
            cam.data.lens = -olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s%s.png" % (id_, ek, ad))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc.render.filepath)
    print("ONIZLEME", cikan)


def _enerji_malzeme(ad, renk):
    """Parlayan enerji (oyundaki kendi gölgelendiricisinin kaba eşi): G >= 0.5 öz (açık), altı kenar (koyu); ışıktan bağımsız"""
    c0, c1 = _hx(renk[0]), _hx(renk[1])
    mat = bpy.data.materials.new("e_" + ad)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    L = nt.links.new
    at = nt.nodes.new("ShaderNodeVertexColor"); at.layer_name = "Col"
    sp = nt.nodes.new("ShaderNodeSeparateColor"); L(at.outputs["Color"], sp.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = 'GREATER_THAN'; L(sp.outputs[1], gt.inputs[0]); gt.inputs[1].default_value = 0.5
    m1 = nt.nodes.new("ShaderNodeMix"); m1.data_type = 'RGBA'; L(gt.outputs[0], m1.inputs[0])
    m1.inputs[6].default_value = (*c1, 1); m1.inputs[7].default_value = (*c0, 1)
    em = nt.nodes.new("ShaderNodeEmission"); L(m1.outputs[2], em.inputs["Color"]); em.inputs["Strength"].default_value = 1.6
    out = nt.nodes.new("ShaderNodeOutputMaterial"); L(em.outputs[0], out.inputs[0])
    return mat


# ---------------------------------------------------------------- yer izi dokuları (Godot'ta Decal: eğimli / engebeli zemine kendiliğinden oturur)
def _px(S):
    return [0.0] * (S * S * 4)


def doku_catlak(S, tohum, kol=7, ic=0.12, dal=2, renk=(0.11, 0.08, 0.065), kalin=0.022, halka=0.0):
    """Işınsal kırık yıldızı: merkezden kol sayısı kadar kırık çizgi (her biri 3-4 kırılma noktalı), uçlarda çatallanır.
    Kesik kenarlı opak çizgi (bulanık değil). halka > 0: o yarıçapta kırık çevre halkası."""
    random.seed(tohum)
    px = _px(S)
    hatlar = []
    for k in range(kol):
        a = k / kol * math.tau + random.uniform(-0.25, 0.25)
        p = Vector((math.cos(a) * ic, math.sin(a) * ic))
        yol = [p]
        uz = random.uniform(0.6, 0.95)
        adim = 4
        for i in range(adim):
            a += random.uniform(-0.45, 0.45)
            p = p + Vector((math.cos(a), math.sin(a))) * (uz - ic) / adim
            yol.append(p)
        hatlar.append((yol, kalin))
        for d in range(dal):
            j = random.randint(1, len(yol) - 2)
            b = a + random.choice((-1, 1)) * random.uniform(0.5, 0.9)
            q = yol[j]
            y2 = [q, q + Vector((math.cos(b), math.sin(b))) * random.uniform(0.1, 0.22)]
            hatlar.append((y2, kalin * 0.6))
    if halka > 0:
        n = 28
        yol = []
        for i in range(n + 1):
            a = i / n * math.tau
            r = halka * (1 + random.uniform(-0.06, 0.06))
            yol.append(Vector((math.cos(a) * r, math.sin(a) * r)))
        hatlar.append((yol, kalin * 0.8))
    _ciz(px, S, hatlar, renk)
    return (S, px)


def _ciz(px, S, hatlar, renk, alfa=0.95):
    for yol, kal in hatlar:
        for i in range(len(yol) - 1):
            a, b = yol[i], yol[i + 1]
            u0 = i / max(1, len(yol) - 1)
            n = int((b - a).length * S * 1.5) + 2
            for k in range(n + 1):
                t = k / n
                p = a.lerp(b, t)
                w = kal * (1.0 - 0.6 * (u0 + t / max(1, len(yol) - 1)))   # uca doğru incelir
                rpx = max(1, int(w * S * 0.5))
                cx = int((p.x * 0.5 + 0.5) * S); cy = int((p.y * 0.5 + 0.5) * S)
                for yy in range(cy - rpx, cy + rpx + 1):
                    for xx in range(cx - rpx, cx + rpx + 1):
                        if 0 <= xx < S and 0 <= yy < S and (xx - cx) ** 2 + (yy - cy) ** 2 <= rpx * rpx:
                            i4 = (yy * S + xx) * 4
                            px[i4:i4 + 4] = [renk[0], renk[1], renk[2], alfa]


def doku_leke(S, tohum, sinir=0.8, renk=(0.07, 0.055, 0.05), alfa=0.85, ic_renk=None, ic=0.5, kenar=0.06):
    """Düzensiz koyu leke (çukur, delik, gölge): kesik kenar, iki ton (iç daha koyu)"""
    random.seed(tohum)
    px = _px(S)
    t = random.uniform(0, 9)
    for yy in range(S):
        for xx in range(S):
            x = xx / S * 2 - 1; z = yy / S * 2 - 1
            r = math.hypot(x, z)
            a = math.atan2(z, x)
            sn = sinir * (1 + 0.1 * noise.noise(Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, t))) + 0.05 * math.sin(a * 5 + t))
            if r < sn:
                i4 = (yy * S + xx) * 4
                c = ic_renk if (ic_renk and r < sn * ic) else renk
                px[i4:i4 + 4] = [c[0], c[1], c[2], alfa]
            elif kenar > 0 and r < sn + kenar and noise.noise(Vector((x * 6, z * 6, t))) > 0.15:
                i4 = (yy * S + xx) * 4
                px[i4:i4 + 4] = [renk[0] * 1.5, renk[1] * 1.5, renk[2] * 1.5, alfa * 0.7]
    return (S, px)
