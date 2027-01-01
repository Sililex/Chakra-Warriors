# Doton v2 kart 017-024 yardımcıları (yalnız şekil kurma / köşe rengi / önizleme; şekiller her tekniğin kendi betiğinde).
# v2_kit üzerine:
#   kaya(ad, noktalar, pah)  : dışbükey zarf → geniş düzlemler (yakın düzlemler birleşir) → TEK pah (temiz sırt) → yüz başına ayrık
#                              köşe (düz gölge, keskin bant). G: pah yüzü 0.85 (ışık alan sırt), ana yüz 0.3. R: fn(konum) (kök bandı),
#                              A: fn(konum) (çözülme sırası). İsteğe bağlı yatay tortu çizgileri (ince koyu bant, geometriyle kesilir).
#   serit(...)               : zemine yatık ince koyu şerit (yarık / damar / iz); A = boy boyunca açılma sırası.
#   izgara_yuzey(...)        : yumuşak organik yüzey (çukur, sırt, çanak); alt bölümle pürüzsüzleşir.
#   onizle_d(...)            : oyundaki taş gölgelendiricisinin kaba eşi: güneş ışığı → 3 keskin bant, kök bandı koyu, sırt açık.
# Eksen: Blender +Y = tekniğin önü (Godot -Z), +Z yukarı (Godot +Y).
import bpy, bmesh, math, random, os, sys
from mathutils import Vector, Matrix, noise
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import *          # basla, nesne, Yap, disa_aktar, KOK, PALET


def _sabit(x):
    return (lambda p: x) if not callable(x) else x


def kaya(ad, pts, pah=0.05, R=1.0, A=1.0, B=0.5, sirt_g=0.85, yuz_g=0.3, tortu=None, tortu_kal=0.035, birlestir=3.0, pah_min=0.0):
    """Dışbükey zarf kaya / blok / levha. pts: Vector listesi. R, A: sayı ya da fn(konum).
    tortu: yatay tortu yükseklikleri (z) listesi → o yükseklikte tortu_kal kalınlığında koyu çizgi (yalnız ana yüzlerde)."""
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(Vector(p))
    bmesh.ops.convex_hull(bm, input=list(bm.verts))
    for v in [v for v in bm.verts if not v.link_faces]:
        bm.verts.remove(v)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(birlestir), verts=list(bm.verts), edges=list(bm.edges))
    return _bitir(bm, ad, pah, R, A, B, sirt_g, yuz_g, tortu, tortu_kal, pah_min)


def blok(ad, boy, kesimler=(), pah=0.05, R=1.0, A=1.0, B=0.5, sirt_g=0.85, yuz_g=0.3, tortu=None, tortu_kal=0.035, merkez=(0, 0, 0), pah_min=0.0):
    """Kesik blok: kutu (boy = (x, y, z) tam boy, merkez) → her kesim düzlemi (nokta, normal: dışarı) ile yontulur.
    Yüzler tam düzlem (geniş temiz yüzler), kenarlar tek pahlı."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * boy[0] + merkez[0], v.co.y * boy[1] + merkez[1], v.co.z * boy[2] + merkez[2]))
    for co, no in kesimler:
        geo = list(bm.verts) + list(bm.edges) + list(bm.faces)
        r = bmesh.ops.bisect_plane(bm, geom=geo, dist=1e-5, plane_co=Vector(co), plane_no=Vector(no).normalized(), clear_outer=True)
        kesik = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if kesik:
            bmesh.ops.edgeloop_fill(bm, edges=kesik)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1.0), verts=list(bm.verts), edges=list(bm.edges))
    return _bitir(bm, ad, pah, R, A, B, sirt_g, yuz_g, tortu, tortu_kal, pah_min)


def _bitir(bm, ad, pah, R, A, B, sirt_g, yuz_g, tortu, tortu_kal, pah_min):
    R = _sabit(R); A = _sabit(A)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    pah_yuz = set()
    if pah > 0:
        kenar = [e for e in bm.edges if e.calc_length() > pah_min]
        r = bmesh.ops.bevel(bm, geom=kenar, offset=pah, offset_type='OFFSET', segments=1, profile=0.5,
                            affect='EDGES', clamp_overlap=True)
        pah_yuz = set(r["faces"])
    pah_duz = [(f.normal.copy(), f.calc_center_median()) for f in pah_yuz]
    if tortu:
        for h in tortu:
            for z in (h, h + tortu_kal):
                geo = list(bm.verts) + list(bm.edges) + list(bm.faces)
                bmesh.ops.bisect_plane(bm, geom=geo, dist=1e-5, plane_co=(0, 0, z), plane_no=(0, 0, 1))
    V, F, Rr, G, Bb, UV, Aa = [], [], [], [], [], [], []
    bm.faces.ensure_lookup_table()
    for f in bm.faces:
        c = f.calc_center_median()
        sirt = any(f.normal.dot(n) > 0.999 and abs((c - q).dot(n)) < 1e-3 for n, q in pah_duz)
        bant = False
        if tortu and not sirt and abs(f.normal.z) < 0.7:
            bant = any(h < c.z < h + tortu_kal for h in tortu)
        idx = []
        for v in f.verts:
            idx.append(len(V))
            V.append(v.co.copy())
            Rr.append(0.06 if bant else R(v.co))
            G.append(sirt_g if sirt else yuz_g)
            Bb.append(B)
            Aa.append(A(v.co))
            UV.append((v.co.x + v.co.y * 0.3, v.co.z))
        F.append(tuple(idx))
    bm.free()
    return nesne(ad, V, F, Rr, G, Bb, UV, A=Aa)


def kesim_rastgele(n, boy, derin=(0.15, 0.35), tohum=0):
    """kutu köşelerini / kenarlarını yontan n rastgele düzlem (kırık köşe)"""
    rnd = random.Random(tohum)
    out = []
    for _ in range(n):
        d = Vector((rnd.choice((-1, 1)) * rnd.uniform(0.4, 1), rnd.choice((-1, 1)) * rnd.uniform(0.4, 1), rnd.choice((-1, 1)) * rnd.uniform(0.2, 1))).normalized()
        h = 0.5 * (abs(d.x) * boy[0] + abs(d.y) * boy[1] + abs(d.z) * boy[2])
        out.append((d * h * (1 - rnd.uniform(*derin)), d))
    return out


def yukari(ob):
    """yüzlerin ortalama normali aşağı bakıyorsa çevir (zemine serili yüzey yukarı baksın)"""
    me = ob.data
    me.update()
    nz = sum(p.normal.z * p.area for p in me.polygons)
    if nz < 0:
        for p in me.polygons:
            p.flip()
        me.update()
    return ob


def ucgen_say(ob):
    ob.data.calc_loop_triangles()
    return len(ob.data.loop_triangles)


def elips_nokta(n, rx, ry, rz, z0=0.0, tohum=0.0, puruz=0.12, ust_kes=None, alt_kes=None):
    """elipsoit üstünde n düzensiz nokta (kaya zarfı için)"""
    out = []
    altin = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        r = math.sqrt(max(0, 1 - z * z))
        a = i * altin + tohum * 7
        k = 1 + puruz * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, z * 2 + tohum * 3)))
        p = Vector((math.cos(a) * r * rx * k, math.sin(a) * r * ry * k, z * rz * k + z0))
        if ust_kes is not None:
            p.z = min(p.z, ust_kes)
        if alt_kes is not None:
            p.z = max(p.z, alt_kes)
        out.append(p)
    return out


def serit(ad, yol, gen, R=0.04, G=0.3, B=0.5, A=None, kal=0.04, yuk=0.0, sivri=True):
    """Zemine yatık ince şerit (XY düzleminde yol, z = yuk). gen: sayı ya da fn(u). A: fn(u) (varsayılan u: baştan uca açılır).
    Üstü hafif kabarık (kal), kenarı zemine iner: ışıkta kenar okunur."""
    gen = _sabit(gen)
    A = A or (lambda u: u)
    y = Yap()
    n = len(yol)
    L = [0.0]
    for i in range(1, n):
        L.append(L[-1] + (Vector(yol[i]) - Vector(yol[i - 1])).length)
    halka = []
    for i in range(n):
        u = L[i] / max(L[-1], 1e-6)
        t = (Vector(yol[min(i + 1, n - 1)]) - Vector(yol[max(i - 1, 0)]))
        t.z = 0
        t.normalize()
        s = Vector((-t.y, t.x, 0))
        w = gen(u) * (math.sin(math.pi * min(1, u * 6)) if sivri and u < 0.17 else 1) * (math.sin(math.pi * min(1, (1 - u) * 6)) if sivri and u > 0.83 else 1)
        p = Vector(yol[i]); p.z = yuk
        hk = []
        for j, (o, z) in enumerate([(-1.0, -0.02), (-0.5, kal), (0.5, kal), (1.0, -0.02)]):
            q = p + s * o * w * 0.5 + Vector((0, 0, z))
            y.nokta(q, R, G, B, (u, j / 3))
            hk.append(len(y.V) - 1)
        halka.append((hk, A(u)))
    Aa = []
    for hk, a in halka:
        Aa += [a] * len(hk)
    for i in range(n - 1):
        for j in range(3):
            a, b = halka[i][0][j], halka[i][0][j + 1]
            c, d = halka[i + 1][0][j + 1], halka[i + 1][0][j]
            y.F.append((a, d, c, b))
    return yukari(nesne(ad, y.V, y.F, y.R, y.G, y.B, y.UV, A=Aa))


def izgara_yuzey(ad, nu, nv, fn, renk, kapali_u=False, cevir=True):
    """(u, v) ∈ [0,1]² → konum; renk(u, v, konum) → (R, G, B, A). Yumuşak organik yüzey (disa_aktar alt bölümle pürüzsüzleştirir)."""
    V, F, Rr, G, Bb, UV, Aa = [], [], [], [], [], [], []
    mu = nu if kapali_u else nu + 1
    for j in range(nv + 1):
        for i in range(mu):
            u, v = i / nu, j / nv
            p = fn(u, v)
            r, g, b, a = renk(u, v, p)
            V.append(p); Rr.append(r); G.append(g); Bb.append(b); Aa.append(a); UV.append((u, v))
    for j in range(nv):
        for i in range(nu):
            i2 = (i + 1) % mu if kapali_u else i + 1
            F.append((j * mu + i, j * mu + i2, (j + 1) * mu + i2, (j + 1) * mu + i))
    ob = nesne(ad, V, F, Rr, G, Bb, UV, A=Aa)
    return yukari(ob) if cevir else ob


# ---------------------------------------------------------------- önizleme
def _hx(h):
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


def _tas_mat(ad, pal):
    """oyundaki TAS_SH'nin kaba eşi: güneş diffüz → 3 keskin bant; R < 0.18 koyu kök, G > 0.62 açık sırt"""
    mat = bpy.data.materials.new(ad)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    L = nt.links.new
    df = nt.nodes.new("ShaderNodeBsdfDiffuse"); df.inputs["Color"].default_value = (1, 1, 1, 1)
    s2r = nt.nodes.new("ShaderNodeShaderToRGB"); L(df.outputs[0], s2r.inputs[0])
    bw = nt.nodes.new("ShaderNodeRGBToBW"); L(s2r.outputs[0], bw.inputs[0])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
    el = cr.color_ramp.elements
    el[0].position = 0.0; el[0].color = (*_hx(pal[2]), 1)
    el[1].position = 0.03; el[1].color = (*_hx(pal[1]), 1)
    e3 = el.new(0.62); e3.color = (*_hx(pal[0]), 1)
    L(bw.outputs[0], cr.inputs[0])
    at = nt.nodes.new("ShaderNodeVertexColor"); at.layer_name = "Col"
    sp = nt.nodes.new("ShaderNodeSeparateColor"); L(at.outputs["Color"], sp.inputs[0])
    # kök: R < 0.18 → koyu
    kk = nt.nodes.new("ShaderNodeMath"); kk.operation = 'LESS_THAN'; L(sp.outputs[0], kk.inputs[0]); kk.inputs[1].default_value = 0.18
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'
    L(kk.outputs[0], mx.inputs[0]); L(cr.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*_hx(pal[2]), 1)
    # sırt: G > 0.62 → açık
    sr = nt.nodes.new("ShaderNodeMath"); sr.operation = 'GREATER_THAN'; L(sp.outputs[1], sr.inputs[0]); sr.inputs[1].default_value = 0.62
    sm = nt.nodes.new("ShaderNodeMath"); sm.operation = 'MULTIPLY'; L(sr.outputs[0], sm.inputs[0]); sm.inputs[1].default_value = 0.55
    mx2 = nt.nodes.new("ShaderNodeMix"); mx2.data_type = 'RGBA'
    L(sm.outputs[0], mx2.inputs[0]); L(mx.outputs[2], mx2.inputs[6]); mx2.inputs[7].default_value = (*_hx(pal[0]), 1)
    em = nt.nodes.new("ShaderNodeEmission"); L(mx2.outputs[2], em.inputs["Color"])
    out = nt.nodes.new("ShaderNodeOutputMaterial"); L(em.outputs[0], out.inputs[0])
    return mat


def kopya(ad, loc=(0, 0, 0), rot=(0, 0, 0), olc=(1, 1, 1), yeni=None):
    """önizleme için yerleştirilmiş kopya (dışa aktarmadan SONRA çağır)"""
    src = bpy.data.objects[ad]
    ob = src.copy()
    ob.name = yeni or (ad + "_k")
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = tuple(math.radians(r) for r in rot)
    ob.scale = olc
    return ob


def onizle_d(id_, aile="dT", acilar=None, renkler=None, zemin=True, zemin_boy=30.0):
    """3 bantlı taş önizlemesi. acilar: [(ad, kamera_konum, hedef, ortho_olcek)]. Çıktı: Ekran görüntüleri/2026-12-22/BLENDER_<id>_<ad>.png"""
    renkler = renkler or {}
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH' or "Col" not in ob.data.color_attributes:
            continue
        a = renkler.get(ob.name, renkler.get(ob.name.split("_k")[0], aile))
        mat = _tas_mat("m_" + ob.name, PALET[a] if isinstance(a, str) else a)
        ob.data.materials.clear()
        ob.data.materials.append(mat)
    sc = bpy.context.scene
    if zemin:
        bpy.ops.mesh.primitive_plane_add(size=zemin_boy, location=(0, 0, -0.005))
        zp = bpy.context.active_object
        zm = bpy.data.materials.new("zemin"); zm.use_nodes = True
        b = zm.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.2, 0.3, 0.12, 1); b.inputs["Roughness"].default_value = 1
        zp.data.materials.append(zm)
    sun = bpy.data.objects.new("gunes", bpy.data.lights.new("gunes", 'SUN'))
    sun.data.energy = math.pi
    sun.rotation_euler = (math.radians(48), math.radians(0), math.radians(-150))
    sc.collection.objects.link(sun)
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 1600, 800
    sc.eevee.taa_render_samples = 16
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.14, 0.14, 0.15)
    sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'
    kl = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    cikan = []
    for ad, loc, hedef, olcek in (acilar or [("capraz", (6, -7, 4), (0, 0, 0.8), 7.0), ("ust", (0, 0, 15), (0, 0.01, 0), 9.0)]):
        cam.location = loc
        d = (Vector(hedef) - Vector(loc)).normalized()
        cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc.render.filepath)
    print("ONIZLEME", cikan)


def yaz_say(id_):
    print("UCGEN", id_, {ob.name: ucgen_say(ob) for ob in bpy.context.scene.objects if ob.type == 'MESH'})
