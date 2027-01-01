"""Doğa asset'leri için ortak yardımcılar (asset_kit + _prop_anim üstüne; onları değiştirmez).

- MB: tek mesh'e köşe/yüz/UV/malzeme/özel normal/kemik ağırlığı biriktiren kurucu (ağaç = 1 MeshInstance, 3 yüzey).
- tube(): UV'li konik boru (gövde, dal, kök, bambu); kökler zeminin altına iner.
- clump(): yaprak kümesi = koyu iç kütle + çapraz alfa kesimli yaprak kartları; kart normalleri küme merkezinden dışa
  (anime "yumuşak top" gölgelemesi).
- rock_mesh(): düzlem kesmeli (bisect) yüzeyli anime kaya, üst yüzlere yosun malzemesi.
- wind(): 60 FPS kusursuz döngü salınım pozları (sin(2*pi*k*f/N), k tam sayı).
"""
import math, random, os
import bpy, bmesh
from mathutils import Vector, Matrix, noise
import asset_kit as K


class MB:
    def __init__(self):
        self.v = []; self.f = []; self.uv = []; self.mi = []; self.cn = {}; self.w = []; self.col = []

    def vert(self, p, weights=None, cn=None, col=None):
        self.v.append(Vector(p)); self.w.append(dict(weights or {})); self.col.append(col or (1.0, 1.0, 1.0))
        if cn is not None:
            self.cn[len(self.v) - 1] = Vector(cn).normalized()
        return len(self.v) - 1

    def face(self, idx, uvs, mat):
        self.f.append(tuple(idx)); self.uv.append(list(uvs)); self.mi.append(mat)

    def build(self, parent, name, mats, smooth=True):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(p) for p in self.v], [], self.f)
        me.update()
        for m in mats:
            me.materials.append(m)
        uvl = me.uv_layers.new(name="UVMap")
        li = 0
        for pi, p in enumerate(me.polygons):
            p.material_index = self.mi[pi]
            p.use_smooth = smooth
            for k, l in enumerate(p.loop_indices):
                uvl.data[l].uv = self.uv[pi][k]
        if any(c != (1.0, 1.0, 1.0) for c in self.col):
            ca = me.color_attributes.new("Col", 'BYTE_COLOR', 'POINT')
            for i, c in enumerate(self.col):
                ca.data[i].color_srgb = (*c, 1.0)
        o = bpy.data.objects.new(name, me)
        K._link(o, parent)
        if self.cn:
            me.update()
            vn = [Vector(v.normal) for v in me.vertices]
            for i, n in self.cn.items():
                vn[i] = n
            me.normals_split_custom_set_from_vertices([tuple(n) for n in vn])
        groups = {}
        for i, wd in enumerate(self.w):
            for b, wt in wd.items():
                if wt <= 1e-4:
                    continue
                if b not in groups:
                    groups[b] = o.vertex_groups.new(name=b)
                groups[b].add([i], wt, 'REPLACE')
        return o

    def tris(self):
        return sum(len(f) - 2 for f in self.f)


def _frame(d):
    d = d.normalized()
    up = Vector((0, 0, 1)) if abs(d.z) < 0.95 else Vector((1, 0, 0))
    a = d.cross(up).normalized(); b = d.cross(a).normalized()
    return a, b


def tube(mb, pts, radii, mat, segs=8, u_rep=1.0, v_len=1.0, wfn=None, cap_end=True, v0=0.0, wobble=0.0, seed=0):
    """pts/radii boyunca boru. UV: u çevre (u_rep kez), v = yay uzunluğu / v_len. wfn(i_ring, t, p) -> ağırlık sözlüğü."""
    rnd = random.Random(seed)
    rings = []
    L = 0.0
    prev_a = None
    for i, p in enumerate(pts):
        p = Vector(p)
        d = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)]))
        a, b = _frame(d)
        if prev_a is not None and a.dot(prev_a) < 0:
            a, b = -a, -b
        prev_a = a
        if i:
            L += (p - Vector(pts[i - 1])).length
        t = i / (len(pts) - 1)
        wd = wfn(i, t, p) if wfn else None
        ring = []
        for k in range(segs):
            ang = 2 * math.pi * k / segs
            rr = radii[i] * (1 + wobble * (rnd.random() - 0.5))
            q = p + (a * math.cos(ang) + b * math.sin(ang)) * rr
            ring.append(mb.vert(q, wd))
        rings.append((ring, L))
    for i in range(len(rings) - 1):
        r0, l0 = rings[i]; r1, l1 = rings[i + 1]
        for k in range(segs):
            k1 = (k + 1) % segs
            u0 = k / segs * u_rep; u1 = (k + 1) / segs * u_rep
            mb.face((r0[k], r0[k1], r1[k1], r1[k]),
                    [(u0, v0 + l0 / v_len), (u1, v0 + l0 / v_len), (u1, v0 + l1 / v_len), (u0, v0 + l1 / v_len)], mat)
    if cap_end:
        r, l = rings[-1]
        c = mb.vert(Vector(pts[-1]), wfn(len(pts) - 1, 1.0, Vector(pts[-1])) if wfn else None)
        for k in range(segs):
            mb.face((r[k], r[(k + 1) % segs], c), [(0, 0), (0.1, 0), (0.05, 0.1)], mat)
    return L


def curve(p0, p1, bend=(0, 0, 0), n=5):
    """p0->p1 arası ikinci derece eğri (orta noktası bend kadar kayık)."""
    p0 = Vector(p0); p1 = Vector(p1); m = (p0 + p1) / 2 + Vector(bend)
    out = []
    for i in range(n):
        t = i / (n - 1)
        out.append(p0 * (1 - t) ** 2 + m * 2 * t * (1 - t) + p1 * t * t)
    return out


def blob(mb, c, r, sq, mat, wd, seed=0, subdiv=1):
    """iç yaprak kütlesi: girintili ikosfer (koyu yeşil), normaller dışa."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    idx = {}
    for v in bm.verts:
        n = v.co.normalized()
        j = 1 + 0.18 * noise.noise(n * 2.1 + Vector((seed, seed * 0.7, 0)))
        p = Vector((n.x * r[0] * j, n.y * r[1] * j, n.z * r[2] * j * (sq if n.z < 0 else 1)))
        idx[v.index] = mb.vert(Vector(c) + p, wd, cn=n)
    for f in bm.faces:
        mb.face([idx[v.index] for v in f.verts], [(0.5, 0.5)] * len(f.verts), mat)
    bm.free()


def cards(mb, c, r, n, size, mat, wd, rnd, cross=True, up_bias=0.25, flat_bottom=0.45, out_normals=True):
    """yaprak kartları: kümenin kabuğuna dağılmış, her noktada çapraz iki alfa kartı; normal merkezden dışa."""
    c = Vector(c)
    for i in range(n):
        while True:
            d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1) + up_bias)).normalized()
            if d.z > -flat_bottom:
                break
        rr = rnd.uniform(0.72, 1.02)
        p = c + Vector((d.x * r[0], d.y * r[1], d.z * r[2])) * rr
        s = size * rnd.uniform(0.8, 1.2)
        t1, t2 = _frame(d)
        rot = rnd.uniform(0, math.pi)
        a = t1 * math.cos(rot) + t2 * math.sin(rot)
        b = d.cross(a).normalized()
        planes = [(a, b * 0.35 + d * 0.65)]
        if cross:
            planes.append((b, a * 0.35 + d * 0.65))
        for (ax, ay) in planes:
            ax = ax.normalized(); ay = ay.normalized()
            q = [p - ax * s / 2 - ay * s / 2, p + ax * s / 2 - ay * s / 2, p + ax * s / 2 + ay * s / 2, p - ax * s / 2 + ay * s / 2]
            ids = []
            for qq in q:
                nn = (qq - c)
                nn = Vector((nn.x / r[0], nn.y / r[1], nn.z / r[2])).normalized() if out_normals else d
                ids.append(mb.vert(qq, wd, cn=nn))
            mb.face(ids, [(0, 0), (1, 0), (1, 1), (0, 1)], mat)


def rock_mesh(size, seed, cuts=7, sub=2):
    """Anime kaya bmesh: ikosfer + gürültü + rastgele düzlem kesimleri (büyük düz yüzler, keskin kenar). Taban z=0."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    for v in bm.verts:
        n = v.co.normalized()
        v.co = n * (1 + 0.22 * noise.noise(n * 1.7 + Vector((seed * 3.1, seed, 0))))
    sx, sy, sz = size
    bmesh.ops.scale(bm, vec=(sx / 2, sy / 2, sz / 2), verts=bm.verts)
    for _ in range(cuts):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.3, 1))).normalized()
        ext = max(abs(d.x) * sx, abs(d.y) * sy, abs(d.z) * sz) / 2
        co = d * ext * rnd.uniform(0.74, 0.92)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        res = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=d, clear_outer=True)
        edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if edges:
            try:
                bmesh.ops.edgeloop_fill(bm, edges=edges)
            except Exception:
                bmesh.ops.holes_fill(bm, edges=edges)
    # alt kesim (zemine oturan düz taban) + biraz içe gömülü
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    res = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, -sz * 0.40), plane_no=(0, 0, -1), clear_outer=True)
    edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    if edges:
        bmesh.ops.holes_fill(bm, edges=edges)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    zmin = min(v.co.z for v in bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, -zmin), verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(4), verts=bm.verts, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    return bm


def rock_obj(parent, name, size, seed, loc, rot_z, m_rock, m_moss, tile=3.2, moss_dot=0.72, sink=0.12, col=True, cuts=7, sub=2):
    """Kaya nesnesi: kutu izdüşümlü UV (doku tile metrede bir tekrar), üste bakan yüzler yosun. Gömülme: yüksekliğin sink oranı."""
    bm = rock_mesh(size, seed, cuts, sub)
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(rot_z, 3, 'Z'), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(loc[0], loc[1], loc[2] - size[2] * sink), verts=bm.verts)
    uvl = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        cm = f.calc_center_median()
        patch = noise.noise(cm * 1.3 + Vector((seed * 1.7, 0, 0))) > -0.15      # yosun öbek öbek, tüm üst yüz değil
        moss = n.z > moss_dot and cm.z > loc[2] + size[2] * 0.25 and patch
        f.material_index = 1 if moss else 0
        for l in f.loops:
            c = l.vert.co
            uv = (c.x, c.y) if ax == 2 else ((c.x, c.z) if ax == 1 else (c.y, c.z))
            l[uvl].uv = (uv[0] / tile, uv[1] / tile)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    me.materials.append(m_rock); me.materials.append(m_moss)
    for p in me.polygons:
        p.use_smooth = False
    o = bpy.data.objects.new(name + ("-col" if col else ""), me)
    return K._link(o, parent)


def wind_rot(ph, amp_deg, phase=0.0, k=1, k2=2, mix2=0.3, axis_mix=0.6):
    """Döngüsel salınım: (rx, 0, rz) radyan; k ve k2 tam sayı -> kare 0 = kare N."""
    a = math.radians(amp_deg)
    s = math.sin(k * ph + phase) + mix2 * math.sin(k2 * ph + phase * 1.7)
    c = math.cos(k * ph + phase * 0.6) * axis_mix + mix2 * 0.5 * math.sin(k2 * ph + phase)
    return (a * s, 0.0, a * c)


def cel_mat(name, rgb):
    """Düz renkli (dokusuz) yardımcı malzeme: K.mat ile aynı."""
    return K.mat(name, rgb, rough=0.95)


def water_mat(name, tex, tile_uv, alpha=True, emit=0.0):
    """Akan su malzemesi: doku + Mapping (glTF KHR_texture_transform); Mapping Location anahtarlanınca
    KHR_animation_pointer ile glb'ye animasyon olarak gider. Alfa = doku alfası (yarı saydam, BLEND)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.25
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.name = "flow_map"
    mp.inputs["Scale"].default_value = (tile_uv[0], tile_uv[1], 1)
    nt.links.new(tc.outputs["UV"], mp.inputs[0])
    ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(os.path.join(K.TEX_DIR, tex + ".png"), check_existing=True)
    nt.links.new(mp.outputs[0], ti.inputs[0])
    nt.links.new(ti.outputs["Color"], b.inputs["Base Color"])
    if alpha:
        nt.links.new(ti.outputs["Alpha"], b.inputs["Alpha"])
        try:
            m.blend_method = 'BLEND'
        except Exception:
            pass
    m.use_backface_culling = False
    return m, mp


def animate_flow(mapping_nodes, n_frames, tiles=1.0):
    """Mapping Location'ı döngü boyunca tam 'tiles' döşeme kaydır (doku dönemli -> kare 0 = kare N görsel olarak)."""
    for mp, dv in mapping_nodes:
        nt = mp.id_data
        for f in (0, n_frames):
            mp.inputs["Location"].default_value[1] = -dv * tiles * f / n_frames
            mp.inputs["Location"].keyframe_insert("default_value", index=1, frame=f)
        if nt.animation_data and nt.animation_data.action:
            for fc in nt.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'
                fc.modifiers.new('CYCLES')


def leaf_mat(name, tex):
    """Alfa kesimli yaprak kartı malzemesi: doku x köşe rengi (COLOR_0; iç / alt kartlar koyu, üst açık = cel ton)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.95
    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = bpy.data.images.load(os.path.join(K.TEX_DIR, tex + ".png"), check_existing=True)
    va = nt.nodes.new("ShaderNodeVertexColor"); va.layer_name = "Col"
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
    mx.inputs[0].default_value = 1.0
    nt.links.new(ti.outputs["Color"], mx.inputs[6]); nt.links.new(va.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    rd = nt.nodes.new("ShaderNodeMath"); rd.operation = 'ROUND'
    nt.links.new(ti.outputs["Alpha"], rd.inputs[0]); nt.links.new(rd.outputs[0], b.inputs["Alpha"])
    try:
        m.blend_method = 'CLIP'
    except Exception:
        pass
    m.use_backface_culling = False
    return m


def shell_cards(mb, c, r, n, size, mat, wd, rnd, flat_bottom=0.8, shells=((1.0, 1.0), (0.72, 0.45), (0.45, 0.2)),
                tones=(1.0, 0.80, 0.60, 0.50), up_tilt=0.35, dark=1.0, hue_exp=(1.0, 1.0, 1.0), exclude=None):
    """Yaprak kümesi = iç içe kabuklarda YÜZEYE TEĞET alfa kartları (iç dolgu kütlesi yok).
    shells: (yarıçap oranı, kart sayısı oranı). Ton (köşe rengi, 3 kademe cel): dış+üst açık, dış+yan orta,
    dış+alt koyu, iç kabuk en koyu. Kart normali kümenin elipsoid normali (yumuşak top gölgesi)."""
    c = Vector(c)
    for (sr, sn) in shells:
        for i in range(max(1, int(n * sn))):
            while True:
                d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1) + 0.2)).normalized()
                if d.z > -flat_bottom:
                    break
            p = c + Vector((d.x * r[0], d.y * r[1], d.z * r[2])) * sr * rnd.uniform(0.9, 1.0)
            if exclude and any(((p.x - c2.x) / r2[0]) ** 2 + ((p.y - c2.y) / r2[1]) ** 2 + ((p.z - c2.z) / r2[2]) ** 2 < 0.80
                               for c2, r2 in exclude):
                continue      # komşu kümenin içinde: görünmez, birleşik taçta oyuk / fazla üçgen yapmasın
            nrm = Vector((d.x / r[0], d.y / r[1], d.z / r[2])).normalized()
            face_n = (nrm + Vector((0, 0, up_tilt))).normalized()
            t1, t2 = _frame(face_n)
            rot = rnd.uniform(0, 2 * math.pi)
            ax = t1 * math.cos(rot) + t2 * math.sin(rot); ay = face_n.cross(ax).normalized()
            s = size * (0.75 + 0.25 * sr) * rnd.uniform(0.9, 1.1)
            if sr < 0.95:
                tone = tones[3]
            elif nrm.z > 0.3:
                tone = tones[0]
            elif nrm.z > -0.25:
                tone = tones[1]
            else:
                tone = tones[2]
            tone *= dark
            col = tuple(tone ** e for e in hue_exp)
            q = [p - ax * s / 2 - ay * s / 2, p + ax * s / 2 - ay * s / 2, p + ax * s / 2 + ay * s / 2, p - ax * s / 2 + ay * s / 2]
            ids = [mb.vert(qq, wd, cn=nrm, col=col) for qq in q]
            mb.face(ids, [(0, 0), (1, 0), (1, 1), (0, 1)], mat)


def closeup(name, aim, offset, tag="close", lens=35, res=(960, 540)):
    """finish sonrası yakın çekim (ör. kümenin içine bakış): Ekran görüntüleri/.../<name>_<tag>.png"""
    sc = bpy.context.scene
    cd = bpy.data.cameras.new(tag); cd.lens = lens
    co = bpy.data.objects.new(tag, cd); sc.collection.objects.link(co)
    aim = Vector(aim); co.location = aim + Vector(offset)
    co.rotation_euler = (aim - co.location).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co; sc.frame_set(0)
    sc.render.resolution_x, sc.render.resolution_y = res
    p = os.path.join(K.OUT_SHOT, "%s_%s.png" % (name, tag))
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    print("CLOSEUP", p)


def vc_mat(name, rgb, rough=0.95, two_sided=True):
    """Düz renk x köşe rengi (COLOR_0) malzeme: ot, bambu yaprağı, çiçek (renk / ton köşede)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    va = nt.nodes.new("ShaderNodeVertexColor"); va.layer_name = "Col"
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
    mx.inputs[0].default_value = 1.0
    mx.inputs[6].default_value = (*tuple(K._lin(c) for c in rgb), 1)
    nt.links.new(va.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    m.use_backface_culling = not two_sided
    return m


def blade(mb, base, d, h, w, bend, mat, wfn, col_lo, col_hi, side=None):
    """Ot / saz yaprağı: alt dörtgen + uç üçgen (3 üçgen), d yatay eğilme yönü; köşe rengi dipten uca açılır.
    wfn(t) -> ağırlık (t = yükseklik oranı)."""
    base = Vector(base); d = Vector(d).normalized()
    side = side or d.cross(Vector((0, 0, 1))).normalized()
    pts = []
    for t in (0.0, 0.55, 1.0):
        p = base + Vector((0, 0, h * t)) + d * (bend * h * t * t)
        pts.append(p)
    c0 = col_lo; c1 = tuple(a + (b_ - a) * 0.6 for a, b_ in zip(col_lo, col_hi)); c2 = col_hi
    up = lambda p: (p - base).length / max(h, 1e-3)
    v0 = mb.vert(pts[0] - side * w / 2, wfn(0.0), col=c0)
    v1 = mb.vert(pts[0] + side * w / 2, wfn(0.0), col=c0)
    v2 = mb.vert(pts[1] + side * w * 0.38, wfn(0.55), col=c1)
    v3 = mb.vert(pts[1] - side * w * 0.38, wfn(0.55), col=c1)
    v4 = mb.vert(pts[2], wfn(1.0), col=c2)
    mb.face((v0, v1, v2, v3), [(0, 0), (1, 0), (1, 0.55), (0, 0.55)], mat)
    mb.face((v3, v2, v4), [(0, 0.55), (1, 0.55), (0.5, 1)], mat)
