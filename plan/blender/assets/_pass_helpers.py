"""Geçiş parçaları (merdiven / köprü / teras / çatı yolu) için küçük yardımcılar. asset_kit'in üstüne kurulur,
onu değiştirmez. Adı "nb_" ile başlayan nesneler pah almaz (taş, boru, kalas: üçgen bütçesi)."""
import math, bpy, bmesh
from mathutils import Vector, Matrix
import asset_kit as K


def empty(parent, name, loc=(0, 0, 0), rot_z=0.0):
    """Alt düğüm (yerel çerçeve): bir kolu yerel +Y'de kurup döndürmek için."""
    e = bpy.data.objects.new(name, None)
    K._link(e, parent)
    e.location = loc
    e.rotation_euler = (0, 0, rot_z)
    return e


def ctx_root(name):
    """Yalnız görüntü bağlamı: ayrı koleksiyon, glb'ye girmez. Ad "_ctx_" ile başlar."""
    return K.root("_ctx_" + name)


def pipe(parent, name, p0, p1, r, material, segs=8, col=False):
    p0 = Vector(p0); p1 = Vector(p1)
    d = p1 - p0
    o = K.cyl(parent, name, (0, 0, 0), r, d.length, material, segs=segs, col=col)
    o.location = (p0 + p1) / 2
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    return o


def beam(parent, name, p0, p1, w, h, material, col=False):
    """İki nokta arasında dikdörtgen kesitli kiriş (w yatay, h dikey kesit)."""
    p0 = Vector(p0); p1 = Vector(p1)
    d = p1 - p0
    o = K.box(parent, name, (0, 0, 0), (w, d.length, h), material, col=col)
    o.location = (p0 + p1) / 2
    yaw = math.atan2(-d.x, d.y)
    pitch = math.atan2(d.z, math.hypot(d.x, d.y))
    o.rotation_euler = (pitch, 0, yaw)   # XYZ sırası: önce eğim (X), sonra yön (Z)
    return o


def front_prism(parent, name, pts_xz, y0, y1, material, col=False):
    """XZ düzleminde profil, Y0..Y1 kalınlığında (X yönünde uzanan eğimli duvar)."""
    bm = bmesh.new()
    vs = [bm.verts.new((x, y0, z)) for x, z in pts_xz]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    top = [g for g in r["geom"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(0, y1 - y0, 0), verts=top)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return K.mesh_obj(parent, name, bm, material, col)


def stair_mass(parent, name, n, R, T, x0, x1, z0, material, fill_to=0.0, y0=0.0):
    """Dolu beton kol: testere dişi YZ profil (yerel +Y'de çıkar), altı fill_to'ya kadar dolu."""
    pts = [(y0, fill_to)]
    for i in range(n):
        pts.append((y0 + i * T, z0 + (i + 1) * R))
        pts.append((y0 + (i + 1) * T, z0 + (i + 1) * R))
    pts.append((y0 + n * T, fill_to))
    return K.side_prism(parent, name, pts, x0, x1, material)


def rail(parent, tag, path, material, h=1.1, spacing=1.2, r_top=0.035, r_post=0.03, mids=(0.55,), col=True):
    """Boru korkuluk: path = taban çizgisi noktaları (x,y,z). Dikmeler köşelerde + aralarda; üst + orta boru."""
    path = [Vector(p) for p in path]
    k = 0
    for a, b in zip(path[:-1], path[1:]):
        seg = b - a
        n = max(1, int(math.ceil(Vector((seg.x, seg.y)).length / spacing)))
        for i in range(n + (1 if b is path[-1] else 0)):
            p = a + seg * (i / n)
            pipe(parent, "nb_%s_post%d" % (tag, k), p, p + Vector((0, 0, h)), r_post, material, segs=6)
            k += 1
        up = Vector((0, 0, h))
        pipe(parent, "nb_%s_top%d" % (tag, k), a + up, b + up, r_top, material, segs=8, col=col)
        for j, mh in enumerate(mids):
            m = Vector((0, 0, mh))
            pipe(parent, "nb_%s_mid%d_%d" % (tag, k, j), a + m, b + m, r_top * 0.8, material, segs=6)


def rail_col(parent, name, path, h=1.1, t=0.08):
    """Korkuluk düzlemine ince katı (dikme + boru arası ≤0,55 m: karakter zaten geçemez). Dikey kenarlı paralelkenar."""
    path = [Vector(p) for p in path]
    for i, (a, b) in enumerate(zip(path[:-1], path[1:])):
        d = b - a
        hz = Vector((d.x, d.y)).normalized()
        nrm = Vector((-hz.y, hz.x, 0)) * (t / 2)
        bm = bmesh.new()
        q = [a - nrm, b - nrm, b + nrm, a + nrm]
        v = [bm.verts.new(p) for p in q] + [bm.verts.new(p + Vector((0, 0, h))) for p in q]
        for f in [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]:
            bm.faces.new([v[j] for j in f])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new("%s_%d-colonly" % (name, i), me)
        K._link(o, parent)


def no_bevel(prefix="nb_"):
    for o in bpy.data.objects:
        if o.name.startswith(prefix) or "_nb_" in o.name:
            for m in list(o.modifiers):
                if m.type == 'BEVEL':
                    o.modifiers.remove(m)


def eval_tris(root_obj):
    dg = bpy.context.evaluated_depsgraph_get()
    t = 0
    for o in root_obj.children_recursive:
        if o.type != 'MESH' or o.name.endswith("-colonly"):
            continue
        me = o.evaluated_get(dg).to_mesh()
        me.calc_loop_triangles()
        t += len(me.loop_triangles)
        o.evaluated_get(dg).to_mesh_clear()
    print("EVAL_TRIS", root_obj.name, t)
    return t


def ground_at(z, fig_xy=None):
    """Görüntüdeki yeşil zemini z'ye indir (çatı yolu gibi yüksekte duran parçalar için; glb'yi etkilemez).
    fig_xy: ölçek figürünü (asset kotunda, z=0) bu noktaya taşı (ör. çatının üstü)."""
    orig = K._scene_for_render

    def patched(r):
        sc, lo, hi = orig(r)
        bpy.data.objects["_scale_ground"].location.z = z
        if fig_xy:
            for n in ("_scale_body", "_scale_head"):
                o = bpy.data.objects[n]; o.location.x, o.location.y = fig_xy
        return sc, lo, hi
    K._scene_for_render = patched


# ------------------------------------------------------------------ asılı / esnek parçalar (döngü animasyonu)
LOOP_F = 240          # 4 sn @ 60 FPS; kare 1 ile kare 1+LOOP_F aynı poz → kusursuz döngü


class Swing:
    """Tek iskelet + tek aksiyon ("<asset>_loop"): her asılı parça bir kemiğe bağlanır, kemik asılma noktasında döner.
    add() ile kemik ekle, build() ile iskeleti kur + anahtarları yaz. Dalgalar tam sayı devirli → ilk / son kare aynı."""

    def __init__(self, root_obj, asset):
        self.root = root_obj; self.asset = asset; self.items = []

    def add(self, name, pivot, objs, amp=(6.0, 0.0), cycles=(1, 1), phase=(0.0, 0.0), parent=None, length=0.25):
        """pivot: dünya noktası; amp: (X ekseni, Y ekseni) derece; cycles: 4 sn'de tam devir sayısı (tam sayı)."""
        self.items.append(dict(name=name, pivot=Vector(pivot), objs=objs, amp=amp, cycles=cycles, phase=phase,
                               parent=parent, length=length))

    def build(self):
        sc = bpy.context.scene
        arm = bpy.data.armatures.new(self.asset + "_rig")
        ao = bpy.data.objects.new(self.asset + "_rig", arm)
        K._link(ao, self.root)
        bpy.context.view_layer.objects.active = ao
        bpy.ops.object.mode_set(mode='EDIT')
        for it in self.items:
            b = arm.edit_bones.new(it["name"])
            b.head = it["pivot"]; b.tail = it["pivot"] + Vector((0, 0, -it["length"]))
            if it["parent"]:
                b.parent = arm.edit_bones[it["parent"]]
        bpy.ops.object.mode_set(mode='OBJECT')
        bpy.context.view_layer.update()
        for it in self.items:
            for o in it["objs"]:
                mw = o.matrix_world.copy()
                o.parent = ao; o.parent_type = 'BONE'; o.parent_bone = it["name"]
                bpy.context.view_layer.update()
                o.matrix_world = mw
        act = bpy.data.actions.new(self.asset + "_loop")
        ao.animation_data_create(); ao.animation_data.action = act
        sc.frame_start = 1; sc.frame_end = LOOP_F
        for it in self.items:
            pb = ao.pose.bones[it["name"]]
            pb.rotation_mode = 'XYZ'
            for f in range(0, LOOP_F + 1, 4):
                t = f / LOOP_F
                ax = math.radians(it["amp"][0]) * math.sin(2 * math.pi * (it["cycles"][0] * t) + it["phase"][0])
                ay = math.radians(it["amp"][1]) * math.sin(2 * math.pi * (it["cycles"][1] * t) + it["phase"][1])
                pb.rotation_euler = (ax, 0.0, ay)   # kemik yerel: X = öne-arkaya, Z (kemik ekseni -Z dünya) yerine Y ile yanal
                pb.keyframe_insert("rotation_euler", frame=1 + f)
        for fc in act.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'
        return ao


def lantern(parent, name, top, m_paper, m_black, m_cord, r=0.17, h=0.42, cord=0.25):
    """Kağıt fener (chōchin): siyah üst / alt halka, şişkin gövde (iki kesik koni) + ince kaburga halkaları, ip.
    top = ipin asıldığı nokta. Döndürür: nesne listesi."""
    x, y, z = top
    zc = z - cord - h / 2
    out = []
    out.append(K.cyl(parent, "nb_%s_cord" % name, (x, y, z - cord / 2), 0.008, cord, m_cord, segs=4))
    out.append(K.cyl(parent, "nb_%s_cap_t" % name, (x, y, zc + h / 2 + 0.02), r * 0.62, 0.05, m_black, segs=12))
    # şişkin gövde: üst yarı r→0,6r, alt yarı 0,6r→r (iki kesik koni)
    out.append(K.cyl(parent, "nb_%s_body_t" % name, (x, y, zc + h / 4), r, h / 2, m_paper, segs=12, r2=r * 0.6))
    out.append(K.cyl(parent, "nb_%s_body_b" % name, (x, y, zc - h / 4), r * 0.6, h / 2, m_paper, segs=12, r2=r))
    for k, dz in enumerate((-0.12, 0.0, 0.12)):
        rr = r * (1.0 - 0.4 * abs(dz) / (h / 2)) + 0.004
        out.append(K.cyl(parent, "nb_%s_rib%d" % (name, k), (x, y, zc + dz * h / 0.42), rr, 0.012, m_black, segs=12, cap=False))
    out.append(K.cyl(parent, "nb_%s_cap_b" % name, (x, y, zc - h / 2 - 0.02), r * 0.62, 0.05, m_black, segs=12))
    # iç ışık: alt halkaya oturan mum (ışık saçan çekirdek; kağıt da hafif öz-ışıklı malzemeyle verilir)
    m_light = K.mat("M_lantern_light", (1.0, 0.82, 0.55), emit=(1.0, 0.72, 0.38))
    out.append(K.cyl(parent, "nb_%s_candle" % name, (x, y, zc - h / 2 + 0.06), 0.035, 0.12, m_light, segs=6))
    # ip üst ucu: kancaya geçen küçük halka
    out.append(K.cyl(parent, "nb_%s_loop" % name, (x, y, z - 0.01), 0.02, 0.02, m_cord, segs=6))
    return out


def cloth_strip(parent, name, top, m_cloth, w=0.14, seg_len=0.18, n=3, thick=0.012, axis='X'):
    """Korkuluğa bağlı bez şerit: n parça (her biri bir zincir kemiğine bağlanır, gecikmeli dalga). Döndürür: [(pivot, obj)]."""
    x, y, z = top
    res = []
    for i in range(n):
        zt = z - i * seg_len
        sz = (w, thick, seg_len + 0.01) if axis == 'X' else (thick, w, seg_len + 0.01)
        o = K.box(parent, "nb_%s_%d" % (name, i), (x, y, zt - seg_len / 2), sz, m_cloth)
        res.append(((x, y, zt), o))
    return res


def bracket(parent, name, wall_pt, out_dir, m_metal, reach=0.55):
    """Duvara / dikmeye çakılı fener dirseği: yatay kol + çapraz payanda + uçta kanca. Döndürür: asılma noktası."""
    p0 = Vector(wall_pt); d = Vector(out_dir).normalized()
    p1 = p0 + d * reach
    beam(parent, "nb_%s_arm" % name, p0, p1, 0.04, 0.04, m_metal)
    beam(parent, "nb_%s_brace" % name, p0 + Vector((0, 0, -0.35)), p0 + d * (reach * 0.6), 0.03, 0.03, m_metal)
    K.box(parent, "nb_%s_plate" % name, p0 + Vector((0, 0, -0.15)) - d * 0.01, (0.12 if abs(d.x) < 0.5 else 0.02,
          0.12 if abs(d.y) < 0.5 else 0.02, 0.45), m_metal)
    pipe(parent, "nb_%s_hook" % name, p1 - d * 0.03, p1 - d * 0.03 + Vector((0, 0, -0.05)), 0.01, m_metal, segs=4)
    return p1 - d * 0.03 + Vector((0, 0, -0.05))


def hang_cloth(sw, parent, name, top, m_cloth, m_knot, n=3, seg_len=0.18, w=0.14, axis='Y', amp=7.0, cycles=2, lag=0.7, off=(0, 0)):
    """Korkuluk borusuna düğümlü bez şerit + zincir kemik (gecikmeli dalga, uca doğru genlik artar).
    off: şeridin borudan dışarı kayması (x, y) — ara çubuklardan geçmesin; düğüm boruyu sarıp şeride uzanır."""
    ox, oy = off
    K.box(parent, "nb_%s_knot" % name, (top[0] + ox / 2, top[1] + oy / 2, top[2]),
          (0.06 + abs(ox), 0.06 + abs(oy), 0.07), m_knot)
    segs = cloth_strip(parent, name, (top[0] + ox, top[1] + oy, top[2] - 0.03), m_cloth, w=w, seg_len=seg_len, n=n, axis=axis)
    prev = None
    for i, (pv, o) in enumerate(segs):
        bn = "%s_b%d" % (name, i)
        a = amp * (0.6 + 0.4 * i)
        # strip düzlemi Y boyunca ise dik salınım X'te: kemik yerel Z ekseni (amp[1]); X boyunca ise yerel X
        ampv = (a * 0.25, a) if axis == 'Y' else (a, a * 0.25)
        sw.add(bn, pv, [o], amp=ampv, cycles=(cycles, cycles), phase=(-lag * i + 0.5, -lag * i), parent=prev, length=seg_len)
        prev = bn
