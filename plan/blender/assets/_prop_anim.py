"""Hareketli proplar için yardımcılar (asset_kit'in üstüne; onu değiştirmez).

Yaklaşım: her hareketli prop TEK armature + TEK aksiyon "<asset>_loop" (glb'de tek animasyon, Godot adı "_loop" ile
biten animasyonu döngü olarak içe alır). Katı parçalar bir kemiğe ağırlık 1 ile, bezler kemik ızgarasına çift doğrusal
ağırlıkla deriliyor. Anahtarlar her karede sin(2*pi*k*f/N) ile hesaplanır (k tam sayı) -> ilk ve son kare birebir aynı.
Kemik eksenleri: hep align_roll ile kurulur; aşağı sarkan kemikte yerel X = dünya X olur.
"""
import math, bpy, bmesh, os
from mathutils import Vector, Matrix
import asset_kit as K


# ------------------------------------------------------------------ geometri
def pipe(parent, name, p0, p1, r, material, segs=8, col=False):
    p0 = Vector(p0); p1 = Vector(p1)
    d = p1 - p0
    o = K.cyl(parent, name, (0, 0, 0), r, d.length, material, segs=segs, col=col)
    o.location = (p0 + p1) / 2
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    return o


def sag_rope(parent, name, a, b, sag, r, material, n=16, segs=6):
    """a->b arası sarkan ip (parabol), tek mesh boru. Noktaları döndürür."""
    a = Vector(a); b = Vector(b)
    pts = []
    for i in range(n + 1):
        t = i / n
        p = a.lerp(b, t)
        p.z -= sag * 4 * t * (1 - t)
        pts.append(p)
    return tube(parent, name, pts, r, material, segs), pts


def tube(parent, name, pts, r, material, segs=6):
    bm = bmesh.new()
    rings = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        up = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
        u = d.cross(up).normalized(); v = d.cross(u).normalized()
        rings.append([bm.verts.new(p + (u * math.cos(2 * math.pi * k / segs) + v * math.sin(2 * math.pi * k / segs)) * r) for k in range(segs)])
    for i in range(len(rings) - 1):
        for k in range(segs):
            bm.faces.new([rings[i][k], rings[i][(k + 1) % segs], rings[i + 1][(k + 1) % segs], rings[i + 1][k]])
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return K.mesh_obj(parent, name, bm, material, smooth=True)


def cloth(parent, name, w, h, nu, nv, mats, mat_fn=None, thick=0.006, origin=(0, 0, 0), plane='XZ'):
    """Dikdörtgen bez: genişlik w (X), boy h (aşağı, -Z), nu x nv ızgara, ince kalınlık (gerçek iki yüz).
    plane='XZ': üst kenar orta noktası origin. mat_fn(u,v)->malzeme indisi (u,v 0..1, v=0 üst) desen için."""
    bm = bmesh.new()
    ox, oy, oz = origin
    vs = [[bm.verts.new((ox - w / 2 + w * i / nu, oy, oz - h * j / nv)) for i in range(nu + 1)] for j in range(nv + 1)]
    for j in range(nv):
        for i in range(nu):
            f = bm.faces.new([vs[j][i], vs[j + 1][i], vs[j + 1][i + 1], vs[j][i + 1]])
            if mat_fn:
                mi = mat_fn((i + 0.5) / nu, (j + 0.5) / nv)
                if mi < 0:
                    f.tag = True   # biçim dışı (gömlek / pantolon kesimi): silinecek
                else:
                    f.material_index = mi
    dele = [f for f in bm.faces if f.tag]
    if dele:
        bmesh.ops.delete(bm, geom=dele, context='FACES')
        loose = [v for v in bm.verts if not v.link_faces]
        bmesh.ops.delete(bm, geom=loose, context='VERTS')
    if thick > 0:
        bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=thick)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for m in mats:
        me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    return K._link(o, parent)


def merge(parent, name, objs, bevel=0.0):
    """Nesneleri (dönüşüm + değiştiriciler uygulanmış) tek mesh'e birleştirir; eskileri siler."""
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    mats = []
    for o in objs:
        if bevel > 0 and not any(m.type == 'BEVEL' for m in o.modifiers):
            md = o.modifiers.new("bev", 'BEVEL'); md.width = bevel; md.segments = 1; md.limit_method = 'ANGLE'
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    for o in objs:
        ev = o.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(ev)
        me.transform(o.matrix_world)
        remap = []
        for m in me.materials:
            if m not in mats:
                mats.append(m)
            remap.append(mats.index(m))
        for p in me.polygons:
            p.material_index = remap[p.material_index] if remap else 0
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    for o in objs:
        bpy.data.objects.remove(o, do_unlink=True)
    pw = parent.matrix_world.inverted()
    bm.transform(pw)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for m in mats:
        me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    return K._link(o, parent)


# ------------------------------------------------------------------ armature
class Rig:
    def __init__(self, root, name):
        self.name = name
        ad = bpy.data.armatures.new(name + "_rig")
        self.obj = bpy.data.objects.new(name + "_rig", ad)
        K._link(self.obj, root)
        bpy.context.view_layer.update()
        bpy.context.view_layer.objects.active = self.obj
        bpy.ops.object.mode_set(mode='EDIT')
        self.eb = ad.edit_bones

    def bone(self, name, head, tail, parent=None, roll_z=(0, 1, 0)):
        b = self.eb.new(name)
        b.head = head; b.tail = tail
        b.align_roll(Vector(roll_z))
        if parent:
            b.parent = self.eb[parent]
        b.use_deform = True
        return name

    def chain(self, prefix, head, direction, length, n, parent=None, roll_z=(0, 1, 0)):
        """n kemiklik zincir head'den direction yönünde."""
        d = Vector(direction).normalized() * (length / n)
        p = Vector(head); names = []
        for i in range(n):
            nm = "%s%d" % (prefix, i)
            self.bone(nm, p, p + d, parent if i == 0 else names[-1], roll_z)
            self.eb[nm].use_connect = i > 0
            names.append(nm); p = p + d
        return names

    def done(self):
        bpy.ops.object.mode_set(mode='OBJECT')
        for pb in self.obj.pose.bones:
            pb.rotation_mode = 'XYZ'

    def _attach(self, o):
        mw = o.matrix_world.copy()
        o.parent = self.obj
        o.matrix_world = mw
        md = o.modifiers.new("arm", 'ARMATURE'); md.object = self.obj
        # armature ilk sırada olsun
        while o.modifiers.find("arm") > 0:
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.modifier_move_up(modifier="arm")

    def bind_rigid(self, o, bone):
        vg = o.vertex_groups.new(name=bone)
        vg.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
        self._attach(o)

    def bind_grid(self, o, grid, fn):
        """grid[a][k]: a = yan yana zincirler, k = zincir boyunca kemikler. fn(world_co)->(a_float, k_float)
        (k_float: zincir boyunca kemik indisi cinsinden konum, 0 = ilk kemiğin başı). Çift doğrusal ağırlık."""
        groups = {}
        for row in grid:
            for b in row:
                groups[b] = o.vertex_groups.new(name=b)
        mw = o.matrix_world
        A = len(grid)
        for v in o.data.vertices:
            a, k = fn(mw @ v.co)
            a = min(max(a, 0.0), A - 1.0)
            a0 = int(math.floor(a)); a1 = min(a0 + 1, A - 1); fa = a - a0
            for ai, wa in ((a0, 1 - fa), (a1, fa)):
                if wa <= 1e-4:
                    continue
                n = len(grid[ai])
                u = min(max(k - 0.5, 0.0), n - 1.0)
                k0 = int(math.floor(u)); k1 = min(k0 + 1, n - 1); fk = u - k0
                for ki, wk in ((k0, 1 - fk), (k1, fk)):
                    if wa * wk > 1e-4:
                        groups[grid[ai][ki]].add([v.index], wa * wk, 'ADD')
        self._attach(o)

    def bind_weights(self, o, fn):
        """fn(world_co)->{bone: w}."""
        mw = o.matrix_world
        groups = {}
        for v in o.data.vertices:
            for b, w in fn(mw @ v.co).items():
                if b not in groups:
                    groups[b] = o.vertex_groups.get(b) or o.vertex_groups.new(name=b)
                if w > 1e-4:
                    groups[b].add([v.index], w, 'ADD')
        self._attach(o)

    def animate(self, n_frames, pose_fn):
        """pose_fn(f, ph) -> {bone: (rx, ry, rz)} ya da {bone: {'rot':(..), 'loc':(..)}}; ph = 2*pi*f/N.
        Kare 0..N (N dahil; N'de ph=2pi -> kare 0 ile aynı). Aksiyon adı <asset>_loop."""
        sc = bpy.context.scene
        sc.frame_start = 0; sc.frame_end = n_frames - 1
        ad = self.obj.animation_data_create()
        act = bpy.data.actions.new(self.name + "_loop")
        act.use_fake_user = True
        ad.action = act
        for f in range(n_frames + 1):
            ph = 2 * math.pi * f / n_frames
            for b, val in pose_fn(f, ph).items():
                pb = self.obj.pose.bones[b]
                if isinstance(val, dict) and 'mat' in val:
                    # val['mat']: armature uzayında hedef (dönüş + konum), val['scale']: ölçek
                    mb = pb.bone.matrix_local.inverted() @ val['mat']
                    loc, rot, _s = mb.decompose()
                    prev = pb.rotation_euler.copy()
                    pb.location = loc
                    pb.rotation_euler = rot.to_euler('XYZ', prev)
                    sv = val.get('scale', 1.0)
                    pb.scale = (sv, sv, sv) if not isinstance(sv, tuple) else sv
                    for pth in ("location", "rotation_euler", "scale"):
                        pb.keyframe_insert(pth, frame=f)
                elif isinstance(val, dict):
                    if 'rot' in val:
                        pb.rotation_euler = val['rot']; pb.keyframe_insert("rotation_euler", frame=f)
                    if 'loc' in val:
                        pb.location = val['loc']; pb.keyframe_insert("location", frame=f)
                else:
                    pb.rotation_euler = val; pb.keyframe_insert("rotation_euler", frame=f)
        for fc in act.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'
            fc.modifiers.new('CYCLES')   # videoda (4 sn) döngü sürsün; glb aksiyon aralığını (0..N) örnekler
        return act


def finish_anim(root, name, rig, n_frames, check_frames=None, view=(35, 18), zoom=1.0, aim=None):
    """K.finish + glb animasyon denetimi + seçili karelerin ayrı görüntü şeridi + döngü sayısal denetimi."""
    # döngü: kare 0 ve N'de tüm deforme köşelerin dünya konumu
    def snap(f):
        bpy.context.scene.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        out = []
        for o in root.children_recursive:
            if o.type == 'MESH' and not o.name.endswith("-colonly"):
                ev = o.evaluated_get(dg)
                me = ev.to_mesh()
                out += [ev.matrix_world @ v.co for v in me.vertices]
                ev.to_mesh_clear()
        return out
    a = snap(0); b = snap(n_frames)
    d = max((p - q).length for p, q in zip(a, b)) if a else 0
    mid = snap(n_frames // 4)
    mv = max((p - q).length for p, q in zip(a, mid)) if a else 0
    print("LOOP_CHECK", name, "maxdiff_0_vs_N=%.6f" % d, "max_move_quarter=%.3f" % mv)
    bpy.context.scene.frame_set(0)
    K.finish(root, name)
    # glb denetimi
    import json, struct
    glb = os.path.join(K.OUT_GLB, name + ".glb")
    with open(glb, "rb") as fh:
        data = fh.read()
    ln = struct.unpack("<I", data[12:16])[0]
    js = json.loads(data[20:20 + ln])
    anims = [(an.get("name"), len(an["channels"])) for an in js.get("animations", [])]
    acc = js["accessors"]
    durs = []
    for an in js.get("animations", []):
        for s in an["samplers"]:
            durs.append(acc[s["input"]].get("max", [0])[0])
    print("GLB_ANIMS", name, anims, "dur=%.3f" % (max(durs) if durs else 0), "skins=%d" % len(js.get("skins", [])))
    # kare şeridi
    if check_frames:
        sc = bpy.context.scene
        cam = bpy.data.objects.get("cam0")
        sc.camera = cam
        sc.render.resolution_x, sc.render.resolution_y = 640, 480
        lo, hi = K._bounds(root)
        co, c, dist = K._cam(sc, lo, hi, view[0], view[1], "chk")
        if aim is not None:
            from mathutils import Vector as _V
            off = co.location - c
            c = _V(aim); co.location = c + off
        co.location = c + (co.location - c) * zoom
        shots = []
        for f in check_frames:
            sc.frame_set(f)
            p = os.path.join(K.OUT_TMP, "%s_f%03d.png" % (name, f))
            sc.render.filepath = p
            bpy.ops.render.render(write_still=True)
            shots.append(p)
        out = os.path.join(K.OUT_SHOT, name + "_frames.png")
        tmp = os.path.join(K.OUT_TMP, name + "_frames_sheet.png")
        K._sheet(shots, tmp)
        import shutil
        for _ in range(5):
            try:
                shutil.copyfile(tmp, out); break
            except OSError as e:
                print("COPY_RETRY", e); import time; time.sleep(1)
        print("FRAMES", out, check_frames)

def lathe(parent, name, prof, material, segs=16, center=(0, 0, 0), col=False, smooth=True, cap=True):
    """Dönel yüzey: prof [(r, z)] alttan üste; uçta r>0 ise kapak. center (x, y, z) kaydırma."""
    bm = bmesh.new()
    cx, cy, cz = center
    rings = []
    for r, z in prof:
        if r <= 1e-5:
            rings.append([bm.verts.new((cx, cy, cz + z))])
        else:
            rings.append([bm.verts.new((cx + r * math.cos(2 * math.pi * k / segs), cy + r * math.sin(2 * math.pi * k / segs), cz + z)) for k in range(segs)])
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(segs):
            if len(a) == 1:
                bm.faces.new([a[0], b[(k + 1) % segs], b[k]])
            elif len(b) == 1:
                bm.faces.new([a[k], a[(k + 1) % segs], b[0]])
            else:
                bm.faces.new([a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]])
    if cap and len(rings[0]) > 1:
        bm.faces.new(rings[0][::-1])
    if cap and len(rings[-1]) > 1:
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return K.mesh_obj(parent, name, bm, material, col, smooth=smooth)


def chain_links(parent, name, p0, p1, material, link=0.07, r=0.006):
    """Zincir: p0->p1 arası dönüşümlü 90 derece halkalar (alçak çokgen torus)."""
    p0 = Vector(p0); p1 = Vector(p1)
    d = p1 - p0; L = d.length; n = max(1, int(L / (link * 0.8)))
    objs = []
    for i in range(n):
        c = p0 + d * ((i + 0.5) / n)
        bpy.ops.mesh.primitive_torus_add(major_radius=link * 0.4, minor_radius=r, major_segments=8, minor_segments=4, location=(0, 0, 0))
        t = bpy.context.object
        t.scale = (1.0, 1.0, 1.0)
        t.data.transform(Matrix.Diagonal((1.0, 1.0, 1.0, 1.0)))
        # halka düzlemi zincir yönünü içersin: torus XY düzleminde -> X'e döndür, Y'de 1.4 uzat
        t.data.transform(Matrix.Diagonal((1.0, 1.45, 1.0, 1.0)))
        t.data.transform(Matrix.Rotation(math.pi / 2, 4, 'X'))   # şimdi XZ düzleminde, uzun eksen Z
        if i % 2:
            t.data.transform(Matrix.Rotation(math.pi / 2, 4, 'Z'))
        q = d.to_track_quat('Z', 'Y')
        t.data.transform(q.to_matrix().to_4x4())
        t.data.transform(Matrix.Translation(c))
        for c_ in t.users_collection:
            c_.objects.unlink(t)
        t.name = "%s_%d" % (name, i)
        t.data.materials.append(material)
        K._link(t, parent)
        objs.append(t)
    return merge(parent, name, objs)


def chochin(parent, name, top, h, r, m_paper, m_cap, ribs=9, segs=16):
    """Kâğıt fener (chōchin): üstte siyah kapak + askı halkası, kaburgalı şişkin kâğıt gövde, altta kapak.
    top = askı halkasının üst noktası. Nesne listesi döndürür (gövde iç ışıklı malzeme)."""
    x, y, zt = top
    cap_h = h * 0.09
    z_top = zt - 0.035 - cap_h          # gövde üstü
    z_bot = z_top - h * 0.82
    prof = []
    n = ribs * 2
    for i in range(n + 1):
        t = i / n
        z = z_bot + (z_top - z_bot) * t
        bul = math.sin(math.pi * t) ** 0.7
        rr = r * (0.62 + 0.38 * bul)
        if i % 2 == 1:
            rr *= 0.975   # kaburgalar arası içe çökük kâğıt
        prof.append((rr, z - 0.0))
    objs = [lathe(parent, name + "_body", [(p[0], p[1]) for p in prof], m_paper, segs=segs, center=(x, y, 0))]
    objs.append(lathe(parent, name + "_capT", [(r * 0.66, z_top - 0.005), (r * 0.66, z_top + cap_h), (r * 0.5, z_top + cap_h + 0.01)], m_cap, segs=segs, center=(x, y, 0)))
    objs.append(lathe(parent, name + "_capB", [(r * 0.55, z_bot - cap_h * 0.8), (r * 0.66, z_bot - cap_h * 0.8 + 0.01), (r * 0.66, z_bot + 0.005)], m_cap, segs=segs, center=(x, y, 0)))
    # askı halkası
    bpy.ops.mesh.primitive_torus_add(major_radius=0.018, minor_radius=0.004, major_segments=8, minor_segments=4, location=(x, y, zt - 0.018), rotation=(math.pi / 2, 0, 0))
    t = bpy.context.object
    for c_ in t.users_collection:
        c_.objects.unlink(t)
    t.name = name + "_ring"; t.data.materials.append(m_cap)
    K._link(t, parent)
    objs.append(t)
    return objs



# ------------------------------------------------------------------ akan su (anime tarzı: yarı saydam turkuaz + beyaz köpük çizgileri)
def water_mats():
    w = K.mat("M_water_anime", (0.36, 0.78, 0.86), rough=0.05)
    b = w.node_tree.nodes["Principled BSDF"]
    b.inputs["Alpha"].default_value = 0.72
    w.surface_render_method = 'BLENDED'
    f = K.mat("M_water_foam", (0.96, 0.99, 1.0), rough=0.4)
    return w, f


class Path:
    """Yay uzunluğuyla parametrelenmiş çoklu çizgi. at(s) -> (konum, teğet)."""
    def __init__(self, pts):
        self.p = [Vector(q) for q in pts]
        self.cum = [0.0]
        for i in range(1, len(self.p)):
            self.cum.append(self.cum[-1] + (self.p[i] - self.p[i - 1]).length)
        self.L = self.cum[-1]

    def at(self, s):
        s = min(max(s, 0.0), self.L)
        for i in range(1, len(self.p)):
            if s <= self.cum[i] or i == len(self.p) - 1:
                seg = self.cum[i] - self.cum[i - 1]
                t = (s - self.cum[i - 1]) / seg if seg > 0 else 0
                return self.p[i - 1].lerp(self.p[i], t), (self.p[i] - self.p[i - 1]).normalized()


def _frame(pos, tan, side=Vector((1, 0, 0))):
    y = tan.normalized()
    x = (side - y * side.dot(y)).normalized()
    z = x.cross(y)
    m = Matrix.Identity(4)
    for r in range(3):
        m[r][0], m[r][1], m[r][2], m[r][3] = x[r], y[r], z[r], pos[r]
    return m


def streak_mesh(parent, name, length, width, thick, material):
    """Uzun ince köpük çizgisi (6 köşeli yassı prizma), merkez orijinde, +Y boyunca."""
    bm = bmesh.new()
    prof = [(0, length / 2), (width / 2, length * 0.18), (width / 2, -length * 0.18), (0, -length / 2), (-width / 2, -length * 0.18), (-width / 2, length * 0.18)]
    vb = [bm.verts.new((x, y, 0)) for x, y in prof]
    vt = [bm.verts.new((x, y, thick)) for x, y in prof]
    bm.faces.new(vt); bm.faces.new(vb[::-1])
    for i in range(6):
        j = (i + 1) % 6
        bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return K.mesh_obj(parent, name, bm, material)


class Flow:
    """Bir yol boyunca akan köpük çizgileri. Her çizgi kendi kemiğinde; konum s(t) = (s0 + k*P*t/T) mod P,
    P = yol + iki uç payı; uç paylarında ölçek ~0 (görünmez sarma) -> her kemik kendi başına kusursuz döngü."""
    def __init__(self, rig, root, name, path, lanes, per_lane, k, foam, length=0.16, width=0.03, thick=0.004, lift=0.003,
                 fade=0.18, side=Vector((1, 0, 0))):
        self.path, self.k, self.fade, self.side = path, k, fade, Vector(side)
        self.margin = 0.25
        self.P = path.L + 2 * self.margin
        self.items = []
        import random
        rnd = random.Random(hash(name) & 0xffff)
        for j, (lx, lsc) in enumerate(lanes):
            for i in range(per_lane):
                s0 = (i / per_lane + rnd.uniform(-0.12, 0.12) / per_lane + j * 0.37) * self.P
                bn = "%s_%d_%d" % (name, j, i)
                self.items.append((bn, s0 % self.P, lx, lsc))
        self.rig, self.root, self.name = rig, root, name
        self.meshes = []
        self.lift = lift
        self.dims = (length, width, thick, foam)

    def bones(self):
        """Rig EDIT modundayken çağır: her çizgi için dünya eksenli kemik (rest = yol başı)."""
        for bn, s0, lx, lsc in self.items:
            pos, tan = self.path.at(0)
            self.rig.bone(bn, pos, pos + Vector((0, 0.05, 0)), roll_z=(0, 0, 1))

    def _mat(self, s, lx):
        pos, tan = self.path.at(s - self.margin)
        m = _frame(pos, tan, self.side)
        off = m.to_3x3() @ Vector((lx, 0, self.lift))
        m.translation = pos + off
        return m

    def _scale(self, s):
        u = s - self.margin
        if u <= 0 or u >= self.path.L:
            return 0.001
        a = min(u, self.path.L - u) / max(self.fade, 1e-3)
        a = min(a, 1.0)
        return max(0.001, a * a * (3 - 2 * a))

    def build(self):
        """Rig OBJECT modunda: çizgi mesh'lerini kur, kemiklere bağla."""
        L, W, T, foam = self.dims
        for bn, s0, lx, lsc in self.items:
            o = streak_mesh(self.root, "fx_" + bn, L * lsc, W * (0.7 + 0.3 * lsc), T, foam)
            # rest kemiği yol başında, dünya eksenli: mesh'i aynı yere koy
            pos, tan = self.path.at(0)
            o.location = pos
            bpy.context.view_layer.update()
            self.rig.bind_rigid(o, bn)

    def pose(self, f, N, out):
        for bn, s0, lx, lsc in self.items:
            s = (s0 + self.k * self.P * f / N) % self.P
            out[bn] = {'mat': self._mat(s, lx), 'scale': self._scale(s)}


def ribbon(parent, name, pts, w, th, material, side=Vector((-1, 0, 0)), w_fn=None):
    """Yol boyunca yassı şerit (dökülen su perdesi): genişlik w (yan eksen), kalınlık th. w_fn(t)->genişlik çarpanı."""
    path = Path(pts)
    n = len(pts)
    bm = bmesh.new()
    rings = []
    for i in range(n):
        s = path.cum[i]
        pos = path.p[i]
        tan = (path.p[min(i + 1, n - 1)] - path.p[max(i - 1, 0)]).normalized()
        m = _frame(pos, tan, Vector(side))
        x = m.to_3x3() @ Vector((1, 0, 0)); z = m.to_3x3() @ Vector((0, 0, 1))
        ww = w * (w_fn(i / (n - 1)) if w_fn else 1.0)
        rings.append([bm.verts.new(pos + x * sx * ww / 2 + z * sz * th / 2) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for i in range(n - 1):
        for q in range(4):
            bm.faces.new([rings[i][q], rings[i][(q + 1) % 4], rings[i + 1][(q + 1) % 4], rings[i + 1][q]])
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return K.mesh_obj(parent, name, bm, material, smooth=True), path


def bind_path_chain(rig, o, path, bones):
    """Yol boyunca kemik zincirine (eşit bölünmüş) yumuşak ağırlık: köşenin yola en yakın noktasının parametresiyle."""
    samples = [(path.at(path.L * i / 200)[0], path.L * i / 200) for i in range(201)]
    nb = len(bones)
    def fn(p):
        s = min(samples, key=lambda q: (q[0] - p).length_squared)[1]
        u = min(max(s / (path.L / nb) - 0.5, 0.0), nb - 1.0)
        k0 = int(math.floor(u)); k1 = min(k0 + 1, nb - 1); fk = u - k0
        out = {bones[k0]: 1 - fk}
        out[bones[k1]] = out.get(bones[k1], 0) + fk
        return out
    rig.bind_weights(o, fn)


def path_chain(rig, prefix, path, n, parent=None):
    """Rig EDIT modunda: yolu n eşit kemiğe böl (bağlı zincir)."""
    names = []
    for i in range(n):
        a = path.at(path.L * i / n)[0]; b = path.at(path.L * (i + 1) / n)[0]
        nm = "%s%d" % (prefix, i)
        rig.bone(nm, a, b, parent if i == 0 else names[-1], roll_z=(0, 1, 0) if abs((b - a).normalized().z) < 0.95 else (0, 1, 0))
        if i > 0:
            rig.eb[nm].use_connect = True
        names.append(nm)
    return names
