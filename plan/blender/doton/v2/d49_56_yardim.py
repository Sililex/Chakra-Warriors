# Doton v2 kart 049-056 yardımcıları (d0916_yardim.py kopyası + eklenenler): yalnız şekil kurma araçları + önizleme.
# Sert kaya: küp → birkaç düz düzlemle kesilir (geniş temiz yüzler) → kenarlar tek dilimle pahlanır → yüzler ayrılır (keskin normal).
#   Köşe rengi (rehber): R = yüzeye yakınlık (0 gömülü kök → 1 dış yüz), G = kırık kenar (pah yüzü 0.85 = ışık alan sırt), B = evre, A = çözülme.
#   Ad "tas*" ile başlarsa dışa aktarımda bölünmez (pahlar keskin kalır).
# Yumuşak toprak / çamur / kök: Yap ızgarası, dışa aktarımda bir kez yumuşak alt bölüm (köşeli görünmez).
# Önizleme: oyundaki taş gölgelendiricisinin kaba eşi (3 keskin ışık bandı × kök koyuluğu × sırt), 4 açı 2x2 ızgarada tek resim.
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import *          # basla, nesne, Yap, disa_aktar, KOK
import bpy, bmesh
from mathutils import Vector, Matrix, noise

PAL = {"T": ["D0A274", "90664B", "49362F"], "S": ["BA9268", "82604B", "3C302C"], "M": ["AE8052", "704C37", "392B28"],
       "Y": ["AE9574", "68503F", "302825"], "A": ["ABB2B9", "656779", "303039"], "D": ["C19668", "846349", "45372F"],
       "K": ["F3EDD3", "D9C8A5", "8E785F"]}


def _rot(don):
    return (Matrix.Rotation(math.radians(don[2]), 4, 'Z') @ Matrix.Rotation(math.radians(don[1]), 4, 'Y')
            @ Matrix.Rotation(math.radians(don[0]), 4, 'X'))


def kaya_bm(boyut, kesik=6, pah=0.05, tohum=0, alt_duz=True, kes_min=0.30, kes_max=0.44, egik=None):
    """Dışbükey kaya: boyut (x, y, z) kutu, 'kesik' düzlemle köşeleri kesilir, kenarlar tek dilimle pahlanır.
    egik: (dx, dy) üst yüzü yatırma (tabaka eğimi)."""
    rng = random.Random(tohum)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    sx, sy, sz = boyut
    for v in bm.verts:
        v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
        if egik and v.co.z > 0:
            v.co.z += v.co.x * egik[0] + v.co.y * egik[1]
    for i in range(kesik):
        while True:
            n = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.6 if alt_duz else -1, 1)))
            if n.length > 0.3:
                break
        n.normalize()
        ext = abs(n.x) * sx * 0.5 + abs(n.y) * sy * 0.5 + abs(n.z) * sz * 0.5
        d = ext * rng.uniform(kes_min, kes_max) * 2.0
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        r = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=n * d, plane_no=n, clear_outer=True)
        kes = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if kes:
            bmesh.ops.holes_fill(bm, edges=kes, sides=0)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1.0), verts=bm.verts[:], edges=bm.edges[:])
    bm.faces.ensure_lookup_table()
    pl = bm.faces.layers.int.new("pah")
    if pah > 0:
        r = bmesh.ops.bevel(bm, geom=bm.edges[:], offset=pah, offset_type='OFFSET', segments=1, profile=0.5,
                            affect='EDGES', clamp_overlap=True)
        for f in r["faces"]:
            f[pl] = 1
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    return bm


def bm_tasi(bm, olc=(1, 1, 1), don=(0, 0, 0), kay=(0, 0, 0)):
    M = Matrix.Translation(Vector(kay)) @ _rot(don) @ Matrix.Diagonal((olc[0], olc[1], olc[2], 1.0))
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts[:])
    return bm


def bm_ekle(hedef, kaynak):
    """kaynak bmesh'i hedefe kopyala (pah katmanı dahil)"""
    me = bpy.data.meshes.new("_g")
    kaynak.to_mesh(me)
    hedef.from_mesh(me)
    bpy.data.meshes.remove(me)
    return hedef


def bm_bos():
    bm = bmesh.new()
    bm.faces.layers.int.new("pah")
    return bm


def kaya_nesne(ad, bm, renk=None, sert=True):
    """bmesh → nesne. renk(co, pah, normal, yuz_idx) -> (R, G, B, A); varsayılan: R yükseklikten, G pahtan.
    Yüzler ayrılır (her yüz kendi köşesi: düz normal, keskin pah)."""
    pl = bm.faces.layers.int.get("pah") or bm.faces.layers.int.new("pah")
    if sert:
        bmesh.ops.split_edges(bm, edges=bm.edges[:])
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    zs = [v.co.z for v in bm.verts]
    z0, z1 = min(zs), max(zs)
    col = [None] * len(bm.verts)
    uv = [(0.0, 0.0)] * len(bm.verts)
    rng = random.Random(len(bm.verts))
    for fi, f in enumerate(bm.faces):
        n = f.normal
        fa = rng.random()
        for v in f.verts:
            if renk:
                c = renk(v.co, f[pl], n, fi)
            else:
                rr = min(1.0, max(0.0, (v.co.z - z0) / max(1e-3, (z1 - z0) * 0.35)))
                c = (rr, 0.85 if f[pl] else 0.3, fa, 0.15 + 0.85 * fa)
            col[v.index] = c
            ax = max(range(3), key=lambda k: abs(n[k]))
            p = v.co
            uv[v.index] = (p.y, p.z) if ax == 0 else ((p.x, p.z) if ax == 1 else (p.x, p.y))
    V = [v.co.copy() for v in bm.verts]
    F = [tuple(v.index for v in f.verts) for f in bm.faces]
    ob = nesne(ad, V, F, [c[0] for c in col], [c[1] for c in col], [c[2] for c in col], uv, A=[c[3] for c in col])
    if sert:
        for p in ob.data.polygons:
            p.use_smooth = False
        ob["sert"] = 1
    bm.free()
    return ob


def yap_nesne(ad, y, A=None):
    return nesne(ad, y.V, y.F, y.R, y.G, y.B, y.UV, A=A)


def yumru(merkez, yari, lob=0.18, tohum=0.0, m=14, n=9, alt_kes=None, R_fn=None, basik=1.0):
    """Organik yumru (toprak topağı / çamur lobu): deforme küre, alt_kes: bu z'nin altı düzlenir (yere oturan taban).
    yari = (rx, ry, rz). R_fn(p_local, u) -> R (varsayılan: alt koyu → üst 1)."""
    y = Yap()
    rx, ry, rz = yari
    halka = []
    for i in range(n + 1):
        th = math.pi * i / n
        hk = []
        for j in range(m):
            ph = math.tau * j / m
            d = Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
            k = 1.0 + lob * noise.noise(d * 1.6 + Vector((tohum * 3.1, tohum * 1.7, 0.4))) \
                + lob * 0.5 * noise.noise(d * 3.3 + Vector((0, tohum * 2.3, 1.1)))
            p = Vector((d.x * rx * k, d.y * ry * k, d.z * rz * k * basik))
            if alt_kes is not None and p.z < alt_kes:
                p.z = alt_kes + (p.z - alt_kes) * 0.08
            u = i / n
            r = R_fn(p, u) if R_fn else min(1.0, max(0.0, (p.z + rz) / (rz * 1.2)))
            hk.append(y.nokta(Vector(merkez) + p, r, 0.3 if u > 0.3 else 0.1, tohum % 1.0, (j / m, u)))
        halka.append(hk)
    for i in range(n):
        for j in range(m):
            a, b, c, d = halka[i][j], halka[i][(j + 1) % m], halka[i + 1][(j + 1) % m], halka[i + 1][j]
            if i == 0:
                y.F.append((a, c, d))
            elif i == n - 1:
                y.F.append((a, b, d))
            else:
                y.F.append((a, b, c, d))
    return y


def yap_tasi(y, olc=(1, 1, 1), don=(0, 0, 0), kay=(0, 0, 0)):
    M = Matrix.Translation(Vector(kay)) @ _rot(don) @ Matrix.Diagonal((olc[0], olc[1], olc[2], 1.0))
    y.V = [M @ v for v in y.V]
    if olc[0] * olc[1] * olc[2] < 0:
        y.F = [tuple(reversed(f)) for f in y.F]
    return y


# ------------------------------------------------------------------ önizleme
def _hx(h):
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


def _mat(ad, pal):
    mat = bpy.data.materials.new(ad)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    L = nt.links.new
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "Col"
    sp = nt.nodes.new("ShaderNodeSeparateColor"); L(at.outputs["Color"], sp.inputs[0])
    kok = nt.nodes.new("ShaderNodeMath"); kok.operation = 'LESS_THAN'; L(sp.outputs[0], kok.inputs[0]); kok.inputs[1].default_value = 0.18
    kk = nt.nodes.new("ShaderNodeMath"); kk.operation = 'MULTIPLY'; L(kok.outputs[0], kk.inputs[0]); kk.inputs[1].default_value = 0.85
    sr = nt.nodes.new("ShaderNodeMath"); sr.operation = 'GREATER_THAN'; L(sp.outputs[1], sr.inputs[0]); sr.inputs[1].default_value = 0.62
    ss = nt.nodes.new("ShaderNodeMath"); ss.operation = 'MULTIPLY'; L(sr.outputs[0], ss.inputs[0]); ss.inputs[1].default_value = 0.55
    m1 = nt.nodes.new("ShaderNodeMix"); m1.data_type = 'RGBA'; L(kk.outputs[0], m1.inputs[0])
    m1.inputs[6].default_value = (*_hx(pal[1]), 1); m1.inputs[7].default_value = (*_hx(pal[2]), 1)
    m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = 'RGBA'; L(ss.outputs[0], m2.inputs[0])
    L(m1.outputs[2], m2.inputs[6]); m2.inputs[7].default_value = (*_hx(pal[0]), 1)
    df = nt.nodes.new("ShaderNodeBsdfDiffuse")
    s2r = nt.nodes.new("ShaderNodeShaderToRGB"); L(df.outputs[0], s2r.inputs[0])
    bw = nt.nodes.new("ShaderNodeRGBToBW"); L(s2r.outputs[0], bw.inputs[0])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
    el = cr.color_ramp.elements
    el[0].position = 0.0; el[0].color = (0.42, 0.42, 0.45, 1)
    el[1].position = 0.12; el[1].color = (0.8, 0.8, 0.8, 1)
    e3 = el.new(0.45); e3.color = (1.15, 1.12, 1.05, 1)
    L(bw.outputs[0], cr.inputs[0])
    mu = nt.nodes.new("ShaderNodeMix"); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1.0
    L(m2.outputs[2], mu.inputs[6]); L(cr.outputs[0], mu.inputs[7])
    em = nt.nodes.new("ShaderNodeEmission"); L(mu.outputs[2], em.inputs["Color"])
    out = nt.nodes.new("ShaderNodeOutputMaterial"); L(em.outputs[0], out.inputs[0])
    return mat


def onizle_d(id_, aile="T", acilar=None, renkler=None, zemin=True, gizle=()):
    """acilar: [(ad, kamera, hedef, ortho)] 4 adet → BLENDER_<id>_<ad>.png + BLENDER_<id>_izgara.png (2x2)"""
    renkler = renkler or {}
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH':
            continue
        if ob.name in gizle:
            ob.hide_render = True
            continue
        a = renkler.get(ob.name, aile)
        pal = PAL[a] if isinstance(a, str) else a
        ob.data.materials.clear()
        ob.data.materials.append(_mat("m_" + ob.name, pal))
    if zemin:
        bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -0.005))
        z = bpy.context.active_object
        zm = bpy.data.materials.new("zemin"); zm.use_nodes = True
        zm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.16, 0.2, 0.12, 1)
        zm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1.0
        z.data.materials.append(zm)
    sc = bpy.context.scene
    sun = bpy.data.objects.new("gunes", bpy.data.lights.new("gunes", 'SUN'))
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))
    sc.collection.objects.link(sun)
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 1000, 560
    sc.eevee.taa_render_samples = 8
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.32, 0.38, 0.48)
    sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam); sc.camera = cam
    kl = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    cikan = []
    for ad, loc, hedef, olcek in acilar:
        cam.location = loc
        f = (Vector(hedef) - Vector(loc)).normalized()
        cam.rotation_euler = f.to_track_quat('-Z', 'Y' if abs(f.z) < 0.97 else 'Z').to_euler()
        if abs(f.z) >= 0.97:
            cam.rotation_euler = (0, 0, 0)
        if olcek > 0:
            cam.data.type = 'ORTHO'; cam.data.ortho_scale = olcek
        else:
            cam.data.type = 'PERSP'; cam.data.lens = -olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc.render.filepath)
    try:
        import numpy as np
        ims = [np.array(bpy.data.images.load(p).pixels[:]).reshape(560, 1000, 4) for p in cikan[:4]]
        while len(ims) < 4:
            ims.append(np.zeros((560, 1000, 4)))
        ust = np.concatenate([ims[2], ims[3]], axis=1)
        alt = np.concatenate([ims[0], ims[1]], axis=1)
        g = np.concatenate([alt, ust], axis=0)
        im = bpy.data.images.new("izgara", 2000, 1120)
        im.pixels = g.ravel().tolist()
        im.filepath_raw = os.path.join(kl, "BLENDER_%s_izgara.png" % id_)
        im.file_format = 'PNG'
        im.save()
        print("IZGARA", im.filepath_raw)
    except Exception as e:
        print("izgara hatası", e)
    print("ONIZLEME", cikan)


# ------------------------------------------------------------------ 049-056 ekleri
def plaka_bm(a0, a1, z0, z1, rx, ry, kal, seg=3, pah=0.012, sis=0.0, egik=0.0, alt_dis=0.0):
    """Eğri zırh plakası: elips (rx, ry) üzerinde a0..a1 (derece, +X'ten +Y'ye) açı, z0..z1 boy, kal kalınlık; seg geniş düz yüz.
    sis: ortası dışa kabarır (m); egik: üst kenar içe yatar (m); alt_dis: alt kenar dışa açılır (m). Dış kenarlar tek dilim pahlı."""
    bm = bmesh.new()
    pl = bm.faces.layers.int.new("pah")
    a0, a1 = math.radians(a0), math.radians(a1)
    dis, ic = [], []
    for j in range(seg + 1):
        u = j / seg
        a = a0 + (a1 - a0) * u
        kab = sis * math.sin(math.pi * u)
        for (z, d_ek) in ((z0, alt_dis), (z1, -egik)):
            ro = Vector((math.cos(a) * (rx + kal + kab + d_ek), math.sin(a) * (ry + kal + kab + d_ek), z))
            ri = Vector((math.cos(a) * (rx + d_ek * 0.5), math.sin(a) * (ry + d_ek * 0.5), z))
            dis.append(bm.verts.new(ro))
            ic.append(bm.verts.new(ri))
    def q(L, j, k):
        return L[j * 2 + k]
    for j in range(seg):
        bm.faces.new((q(dis, j, 0), q(dis, j + 1, 0), q(dis, j + 1, 1), q(dis, j, 1)))     # dış
        bm.faces.new((q(ic, j, 1), q(ic, j + 1, 1), q(ic, j + 1, 0), q(ic, j, 0)))         # iç
        bm.faces.new((q(dis, j, 1), q(dis, j + 1, 1), q(ic, j + 1, 1), q(ic, j, 1)))       # üst kenar
        bm.faces.new((q(ic, j, 0), q(ic, j + 1, 0), q(dis, j + 1, 0), q(dis, j, 0)))       # alt kenar
    bm.faces.new((q(dis, 0, 1), q(ic, 0, 1), q(ic, 0, 0), q(dis, 0, 0)))                   # yan uçlar
    bm.faces.new((q(dis, seg, 0), q(ic, seg, 0), q(ic, seg, 1), q(dis, seg, 1)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if pah > 0:
        # dış yüzün çevre kenarları (dış yüz ile kenar yüzleri arasındaki) pahlanır; dış yüzler arası iç kırımlar keskin kalır
        dis_s = set(dis)
        kenar = [e for e in bm.edges if all(v in dis_s for v in e.verts) and
                 sum(1 for f in e.link_faces if all(v in dis_s for v in f.verts)) == 1]
        r = bmesh.ops.bevel(bm, geom=kenar, offset=pah, offset_type='OFFSET', segments=1, profile=0.5, affect='EDGES', clamp_overlap=True)
        for f in r["faces"]:
            f[pl] = 1
    return bm


def renk_plaka(sira, toplam):
    """zırh plakası renk işlevi: R dış yüz 1 / iç yüz 0.1 (koyu kök), G pah, B evre, A = plaka sırası (birer birer belirir / çözülür)"""
    def f(co, pah, n, fi):
        disa = Vector((co.x, co.y, 0))
        rr = 1.0 if (disa.length < 1e-4 or n.dot(disa.normalized()) > -0.2) else 0.1
        return (rr, 0.85 if pah else 0.3, sira / max(1, toplam), 0.06 + 0.9 * sira / max(1, toplam))
    return f


def birlestir(ad, obs):
    """ayrı kurulmuş nesneleri tek nesnede birleştir (malzeme başına tek parça); köşe renkleri korunur, sert kalır"""
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = ad
    ob.data.name = ad
    ob["sert"] = 1
    return ob
