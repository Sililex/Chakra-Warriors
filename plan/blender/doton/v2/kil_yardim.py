# Doton v2 / Bakuton kil kartları (073, 076-081, 083, 087) için yalnız ŞEKİL KURMA araçları (hazır şekil yok):
#   mb()    metatop (metaball) elemanlarından pürüzsüz organik gövde (kil figür, patlama lobu, toz duvarı) → köşe rengi colfn ile
#   kaya()  birkaç geniş, temiz pahlı düzlemli sert taş (dışbükey zarf + düzlem birleştirme + 2 dilimli pah; "tas" adı = bölünmez)
#   azalt() üçgen bütçesi için akıllı azaltma
#   onizle_isik()  sahne ışığı alan 3 bantlı önizleme (oyundaki ortak.tas gölgelendiricisinin kaba eşi); patlama gövdeleri sıcak rampa
#   kurum_dokusu() düzensiz is / yanık lekesi dokusu (her teknik kendi tohumu ve biçimiyle)
# Eksen (v2_kit): Blender +Y = ileri (Godot -Z), +Z = yukarı. Hareketli parçalar dönme noktası ORİJİNDE kurulur.
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import *
import bpy, bmesh
from mathutils import Vector, Matrix, Quaternion, noise


def _renk_ata(me, colfn):
    vc = me.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
    for i, v in enumerate(me.vertices):
        c = colfn(v.co.copy(), v.normal.copy())
        vc.data[i].color = (c[0], c[1], c[2], c[3] if len(c) > 3 else 1.0)
    uvl = me.uv_layers.new(name="UV")
    for lp in me.loops:
        co = me.vertices[lp.vertex_index].co
        uvl.data[lp.index].uv = (co.x * 0.5 + co.z * 0.25, co.y * 0.5 + co.z * 0.25)


def mb(ad, elems, res=0.08, esik=0.6, colfn=None, azalt_oran=1.0):
    """elems: [{"t": BALL/ELLIPSOID/CAPSULE, "p": (x,y,z), "r": yarıçap, "s": (sx,sy,sz), "q": Quaternion, "k": sertlik, "neg": bool}]"""
    md = bpy.data.metaballs.new("mbd_" + ad)
    md.resolution = res
    md.render_resolution = res
    md.threshold = esik
    ob = bpy.data.objects.new("mbo_" + ad.replace(".", "_"), md)
    bpy.context.scene.collection.objects.link(ob)
    for e in elems:
        el = md.elements.new()
        el.type = e.get("t", "BALL")
        el.co = Vector(e["p"])
        k = e.get("k", 8.0)
        # alan f = k (1 - d²/R²)³; tek başına görünen yarıçap r olsun: R = r / sqrt(1 - (eşik/k)^(1/3)). Sert (k 8) = loblar ayrı kalır
        el.radius = e["r"] / math.sqrt(max(0.05, 1.0 - (esik / k) ** (1.0 / 3.0)))
        if "s" in e:
            el.size_x, el.size_y, el.size_z = e["s"]
        if "q" in e:
            el.rotation = e["q"]
        el.stiffness = k
        el.use_negative = bool(e.get("neg", False))
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    bpy.data.metaballs.remove(md)
    me.name = ad
    yeni = bpy.data.objects.new(ad, me)
    bpy.context.scene.collection.objects.link(yeni)
    if azalt_oran < 1.0:
        azalt(yeni, azalt_oran)
    me = yeni.data
    for p in me.polygons:
        p.use_smooth = True
    _renk_ata(me, colfn or (lambda co, no: (1.0, 0.0, 0.5, 1.0)))
    return yeni


def azalt(ob, oran):
    bpy.context.view_layer.objects.active = ob
    md = ob.modifiers.new("az", 'DECIMATE')
    md.ratio = oran
    md.use_collapse_triangulate = True
    with bpy.context.temp_override(object=ob, active_object=ob):
        bpy.ops.object.modifier_apply(modifier="az")


def caps(a, b, r, k=8.0):
    """a→b arası kapsül metatop elemanı (kol / bacak / boyun)"""
    a, b = Vector(a), Vector(b)
    d = b - a
    q = Vector((1, 0, 0)).rotation_difference(d.normalized())
    return {"t": "CAPSULE", "p": tuple((a + b) * 0.5), "r": r, "s": (d.length * 0.5, 1, 1), "q": q, "k": k}


def elips(p, r, s, q=None, k=8.0):
    e = {"t": "ELLIPSOID", "p": tuple(p), "r": r, "s": tuple(s), "k": k}
    if q is not None:
        e["q"] = q
    return e


def top(p, r, k=8.0, neg=False):
    return {"t": "BALL", "p": tuple(p), "r": r, "k": k, "neg": neg}


def kaya(ad, olcu, n=14, tohum=1, pah=0.05, duz_aci=7.0, sert_aci=26.0, basik=0.0, colfn=None, kes_alt=None):
    """Sert taş: elipsoit üstünde n nokta → dışbükey zarf → yakın düzlemler birleşir (geniş yüzler) → kenarlara 2 dilimli temiz pah.
    olcu: (x, y, z) yarı eksenler. kes_alt: z bu değerin altı düzlemle kesilir (zeminden kopan kırık taban).
    colfn(co, no, pah_mi) → (R, G, B, A). Keskin kenarlar ayrık köşe (düz düzlem gölgesi)."""
    random.seed(tohum)
    bm = bmesh.new()
    for i in range(n):
        while True:
            v = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1)))
            if 0.35 < v.length <= 1.0:
                break
        v.normalize()
        v *= random.uniform(0.82, 1.0)
        bm.verts.new((v.x * olcu[0], v.y * olcu[1], v.z * olcu[2] * (1.0 - basik * max(0.0, v.z))))
    bmesh.ops.convex_hull(bm, input=bm.verts)
    if kes_alt is not None:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, kes_alt), plane_no=(0, 0, 1), clear_inner=True)
        kenar = [e for e in bm.edges if e.is_boundary]
        if kenar:
            bmesh.ops.edgeloop_fill(bm, edges=kenar)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(duz_aci), verts=bm.verts, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 8])
    sonuc = bmesh.ops.bevel(bm, geom=list(bm.edges), offset=pah, segments=2, profile=0.6, affect='EDGES', clamp_overlap=True)
    pah_yuz = set(sonuc["faces"])
    for f in bm.faces:
        f.smooth = True
    pah_kose = set()
    for f in pah_yuz:
        for v in f.verts:
            pah_kose.add(v.index)
    bm.verts.index_update()
    pah_kose = set()
    for f in pah_yuz:
        for v in f.verts:
            pah_kose.add(v)
    keskin = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(sert_aci)]
    bmesh.ops.split_edges(bm, edges=keskin)
    # bölünme sonrası pah üyeliği yüzden
    me = bpy.data.meshes.new(ad)
    bm.normal_update()
    pah_v = set()
    for f in bm.faces:
        if f in pah_yuz:
            for v in f.verts:
                pah_v.add(v)
    bm.verts.index_update()
    pah_idx = {v.index for v in pah_v}
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(ad, me)
    bpy.context.scene.collection.objects.link(ob)
    ob["sert"] = 1
    for p in me.polygons:
        p.use_smooth = True
    fn = colfn or (lambda co, no, pm: (1.0, 0.8 if pm else 0.2, 0.5, 1.0))
    vc = me.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
    for i, v in enumerate(me.vertices):
        c = fn(v.co.copy(), v.normal.copy(), i in pah_idx)
        vc.data[i].color = (c[0], c[1], c[2], c[3] if len(c) > 3 else 1.0)
    uvl = me.uv_layers.new(name="UV")
    for lp in me.loops:
        co = me.vertices[lp.vertex_index].co
        uvl.data[lp.index].uv = (co.x * 0.5 + co.z * 0.3, co.y * 0.5 + co.z * 0.3)
    return ob


def ucgen(ob):
    ob.data.calc_loop_triangles()
    return len(ob.data.loop_triangles)


def kurum_dokusu(S, tohum, koyu=0.05, ic=0.55, isin=0, cekirdek_renk=(1.25, 0.85, 0.6)):
    """Düzensiz is / yanık lekesi (kenarı kesik, isin>0 ise ışınsal kollar). Blender alt satır önce, RGBA 0..1."""
    px = [0.0] * (S * S * 4)
    for yy in range(S):
        for xx in range(S):
            x = xx / S * 2 - 1
            z = yy / S * 2 - 1
            r = math.hypot(x, z)
            a = math.atan2(z, x)
            sinir = 0.7 + 0.14 * noise.noise(Vector((math.cos(a) * 1.6, math.sin(a) * 1.6, tohum * 0.37))) + 0.06 * math.sin(a * 7 + tohum)
            if isin:
                sinir += 0.22 * max(0.0, math.sin(a * isin + tohum)) ** 6
            n2 = noise.noise(Vector((x * 5, z * 5, tohum * 1.7)))
            i = (yy * S + xx) * 4
            if r < sinir + 0.05 * n2:
                k = r / sinir
                ton = koyu if k < ic + 0.15 * n2 else (koyu * 2.4 if k < 0.85 else koyu * 4.0)
                px[i:i + 4] = [ton * cekirdek_renk[0], ton * cekirdek_renk[1], ton * cekirdek_renk[2], 0.92 if k < 0.85 else 0.7]
            elif r < sinir + 0.12 and n2 > 0.1:
                px[i:i + 4] = [koyu * 4.4, koyu * 3.0, koyu * 2.0, 0.55]
    return (S, px)


def _hx(h):
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


PAL_D = {
    "T": ["D0A274", "90664B", "49362F"], "S": ["BA9268", "82604B", "3C302C"], "M": ["AE8052", "704C37", "392B28"],
    "Y": ["AE9574", "68503F", "302825"], "A": ["ABB2B9", "656779", "303039"], "D": ["C19668", "846349", "45372F"],
    "K": ["F3EDD3", "D9C8A5", "8E785F"], "DUMAN": ["A8A29B", "6E6863", "3A3634"],
    "PAT": ["FFFFF4", "FFE9A0", "FFB04A"], "KOYU": ["5A5550", "34302E", "1C1A1A"],
}


def onizle_isik(id_, renkler=None, varsayilan="K", yerlesim=None, acilar=None, gizle=None):
    """Işıklı 3 bantlı önizleme. renkler: {nesne: aile}; aile "PAT" → sıcak patlama rampası (R: 0 çekirdek → 1 kenar)."""
    renkler = renkler or {}
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH':
            continue
        if gizle and ob.name in gizle:
            ob.hide_render = True
            continue
        al = renkler.get(ob.name, varsayilan)
        pal = PAL_D[al] if isinstance(al, str) else al
        mat = bpy.data.materials.new("m_" + ob.name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        L = nt.links.new
        at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "Col"
        sp = nt.nodes.new("ShaderNodeSeparateColor"); L(at.outputs["Color"], sp.inputs[0])
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
        el = cr.color_ramp.elements
        if al == "PAT":
            el[0].position = 0.0; el[0].color = (*_hx(pal[0]), 1)
            el[1].position = 0.4; el[1].color = (*_hx(pal[1]), 1)
            e3 = el.new(0.75); e3.color = (*_hx(pal[2]), 1)
            L(sp.outputs[0], cr.inputs[0])
            L(cr.outputs[0], em.inputs["Color"])
            em.inputs["Strength"].default_value = 1.0
        else:
            df = nt.nodes.new("ShaderNodeBsdfDiffuse")
            s2r = nt.nodes.new("ShaderNodeShaderToRGB"); L(df.outputs[0], s2r.inputs[0])
            bw = nt.nodes.new("ShaderNodeRGBToBW"); L(s2r.outputs[0], bw.inputs[0])
            el[0].position = 0.0; el[0].color = (*_hx(pal[2]), 1)
            el[1].position = 0.12; el[1].color = (*_hx(pal[1]), 1)
            e3 = el.new(0.55); e3.color = (*_hx(pal[0]), 1)
            L(bw.outputs[0], cr.inputs[0])
            # kök bandı (R < 0.18) koyu, sırt (G > 0.62) açık
            lt = nt.nodes.new("ShaderNodeMath"); lt.operation = 'LESS_THAN'; L(sp.outputs[0], lt.inputs[0]); lt.inputs[1].default_value = 0.18
            gt = nt.nodes.new("ShaderNodeMath"); gt.operation = 'GREATER_THAN'; L(sp.outputs[1], gt.inputs[0]); gt.inputs[1].default_value = 0.62
            m1 = nt.nodes.new("ShaderNodeMix"); m1.data_type = 'RGBA'; m1.inputs[7].default_value = (*_hx(pal[2]), 1)
            mm = nt.nodes.new("ShaderNodeMath"); mm.operation = 'MULTIPLY'; L(lt.outputs[0], mm.inputs[0]); mm.inputs[1].default_value = 0.85
            L(mm.outputs[0], m1.inputs[0]); L(cr.outputs[0], m1.inputs[6])
            m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = 'RGBA'; m2.inputs[7].default_value = (*_hx(pal[0]), 1)
            mg = nt.nodes.new("ShaderNodeMath"); mg.operation = 'MULTIPLY'; L(gt.outputs[0], mg.inputs[0]); mg.inputs[1].default_value = 0.55
            L(mg.outputs[0], m2.inputs[0]); L(m1.outputs[2], m2.inputs[6])
            L(m2.outputs[2], em.inputs["Color"])
        L(em.outputs[0], out.inputs[0])
        ob.data.materials.clear()
        ob.data.materials.append(mat)
    for ad, p in (yerlesim or {}).items():
        if ad in bpy.data.objects:
            bpy.data.objects[ad].location = p
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 1600, 800
    sc.eevee.taa_render_samples = 16
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.05, 0.06, 0.09)
    sc.view_settings.view_transform = 'Standard'
    gun = bpy.data.objects.new("gunes", bpy.data.lights.new("gunes", 'SUN'))
    gun.data.energy = 3.0
    gun.rotation_euler = (math.radians(50), math.radians(15), math.radians(-35))
    sc.collection.objects.link(gun)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'
    kl = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    cikan = []
    for ad, loc, hedef, olcek in (acilar or [("on", (0, 12, 2), (0, 0, 1), 8.0), ("yan", (12, 0.01, 2), (0, 0, 1), 8.0), ("capraz", (-7, 7, 5), (0, 0, 0.8), 8.0)]):
        cam.location = loc
        d = Vector(hedef) - Vector(loc)
        cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc.render.filepath)
    print("ONIZLEME", cikan)


# ---------------------------------------------------------------- kil figür köşe rengi + patlama lobu (kil kartları)
def kil_renk(dikis=0.0, dikis_olcek=3.0, alt_koyu=0.0, tohum=0.0, a_olcek=3.0):
    """R: yüzey (1) / alt-kıvrım koyusu, G: kabuk dikişi (|gürültü| küçükse ince açık çizgi = tetikte açılan kabuk), B: evre, A: çözülme."""
    def fn(co, no):
        r = 1.0 - alt_koyu * max(0.0, -no.z) ** 2
        g = 0.2
        if dikis > 0.0:
            n = abs(noise.noise(co * dikis_olcek + Vector((tohum, 0.0, 0.0))))
            if n < dikis:
                g = 0.95
        b = 0.5 + 0.5 * noise.noise(co * 0.8 + Vector((0, tohum, 0)))
        a = 0.5 + 0.5 * noise.noise(co * a_olcek + Vector((0, 0, tohum)))
        return (r, g, b, max(0.02, min(1.0, a)))
    return fn


def patlama(ad, R0=1.0, loblar=7, basik=(1.0, 1.0, 1.0), tohum=1, res=None, yukari=0.0, lob_r=(0.34, 0.5), ic=0.55, azalt_oran=1.0, lob_d=(0.72, 0.98)):
    """Kabaran kil patlaması gövdesi: merkez top + dışa itilmiş lob topları (kümülüs). R: çukur (lob arası) 1, lob tepesi 0.
    A: merkeze uzaklık (lob tepeleri en son çözülür). basik: (x, y, z) ölçek; yukari: lobların yukarı eğilimi."""
    random.seed(tohum)
    el = [top((0, 0, 0), R0 * ic)]
    for i in range(loblar):
        while True:
            d = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1) + yukari))
            if 0.3 < d.length:
                break
        d.normalize()
        rr = R0 * random.uniform(*lob_r)
        p = d * R0 * random.uniform(*lob_d)
        el.append(top((p.x * basik[0], p.y * basik[1], p.z * basik[2]), rr))
    maxd = [R0 * 1.5]

    def fn(co, no):
        q = Vector((co.x / basik[0], co.y / basik[1], co.z / basik[2]))
        d = q.length / maxd[0]
        n = noise.noise(co * 2.2 / R0 + Vector((tohum, 0, 0)))
        r = max(0.0, min(1.0, 1.15 - d * 1.2 + 0.15 * n))
        return (r, 0.2, 0.5 + 0.5 * n, max(0.02, min(1.0, d * 1.1 + 0.2 * n)))
    return mb(ad, el, res=res or R0 * 0.16, colfn=fn, azalt_oran=azalt_oran)


def ayna_x_ob(ob, ad):
    """X'e göre ayna kopya (sargı sırası düzeltilmiş: arka yüz ayıklaması bozulmaz)"""
    me = ob.data.copy()
    me.name = ad
    bm = bmesh.new(); bm.from_mesh(me)
    for v in bm.verts:
        v.co.x = -v.co.x
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    yeni = bpy.data.objects.new(ad, me)
    bpy.context.scene.collection.objects.link(yeni)
    for k in ob.keys():
        yeni[k] = ob[k]
    return yeni
