"""Köy dışı flora / kaya / kar ortak yardımcıları (flora_*.py çağırır). asset_kit, _prop_anim, _nature'ı DEĞİŞTİRMEZ,
yalnız kararlı parçalarını (MB, curve, wind_rot, leaf_mat, vc_mat, blade, Rig) kullanır.

Yaprak kümesi kuralı (doğa ajanının düzeltmesiyle aynı): iç dolgu kabuğu YOK. Küme = iç içe 3 elipsoid kabukta kabuğa
TEĞET kartlar; kart normali elipsoid normali (yumuşak top gölgesi); ton köşe renginde: dış-üst açık, dış-yan orta,
dış-alt koyu, iç kabuklar daha koyu (derinlik içe doğru koyulaşan tonla). Kartlar kameraya dönmez, dala bağlı kemikte.

Yön: Blender +Y = kuzey (glTF/Godot -Z). Yosun +Y/üst yüze, kar rüzgâraltına (-X) yığılır (rüzgâr +X'ten eser).
Çıktı: _tmp/assets/glb/flora_<tur>_<A|B|C>.glb ; katalog Ekran görüntüleri/2026-12-14/assets/flora_<tur>.png"""
import math, random, os, json, struct, subprocess, shutil
import bpy, bmesh
from mathutils import Vector, Matrix, noise
import asset_kit as K
import _prop_anim as A
import _nature as N

LOOP = 180          # ağaç: 3 sn @ 60 FPS
LOOP_G = 120        # yer örtüsü: 2 sn
SHOT = K.OUT_SHOT
NORTH = Vector((0, 1, 0))
WIND = Vector((1, 0, 0))     # rüzgâr +X'e doğru eser -> kar -X... (rüzgâraltı = +X yönü değil, engelin arkası)


# ------------------------------------------------------------------ malzemeler
def tex_vc_mat(name, tex, tint=(1, 1, 1), rough=0.9, alpha=False, normal=True):
    """doku x köşe rengi (Col) x renk; alpha=True -> alfa kesimi (ROUND -> glTF MASK)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = bpy.data.images.load(os.path.join(K.TEX_DIR, tex + ".png"), check_existing=True)
    va = nt.nodes.new("ShaderNodeVertexColor"); va.layer_name = "Col"
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
    nt.links.new(ti.outputs["Color"], mx.inputs[6]); nt.links.new(va.outputs["Color"], mx.inputs[7])
    if tuple(tint) != (1, 1, 1):
        mx2 = nt.nodes.new("ShaderNodeMix"); mx2.data_type = 'RGBA'; mx2.blend_type = 'MULTIPLY'; mx2.inputs[0].default_value = 1.0
        nt.links.new(mx.outputs[2], mx2.inputs[6]); mx2.inputs[7].default_value = (*tuple(K._lin(c) for c in tint), 1)
        nt.links.new(mx2.outputs[2], b.inputs["Base Color"])
    else:
        nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    npath = os.path.join(K.TEX_DIR, tex + "_n.png")
    if normal and os.path.exists(npath):
        im = bpy.data.images.load(npath, check_existing=True); im.colorspace_settings.name = "Non-Color"
        tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = im
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 0.8
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
    if alpha:
        rd = nt.nodes.new("ShaderNodeMath"); rd.operation = 'ROUND'
        nt.links.new(ti.outputs["Alpha"], rd.inputs[0]); nt.links.new(rd.outputs[0], b.inputs["Alpha"])
        try:
            m.blend_method = 'CLIP'
        except Exception:
            pass
        m.use_backface_culling = False
    return m


def leaf_mat(name, tex, tint=(1, 1, 1)):
    return tex_vc_mat(name, tex, tint, rough=0.95, alpha=True, normal=False)


# ------------------------------------------------------------------ geometri
def _frame(d):
    d = d.normalized()
    up = Vector((0, 0, 1)) if abs(d.z) < 0.95 else Vector((1, 0, 0))
    a = d.cross(up).normalized(); b = d.cross(a).normalized()
    return a, b


def tube(mb, pts, radii, mat, segs=8, u_rep=1.0, v_len=1.0, wfn=None, colfn=None, cap_end=True, squash=None, flute=None):
    """konik boru; colfn(p, outward_dir, t) -> (r,g,b) köşe rengi; squash: (yön, oran) kesiti yassılaştır (payanda)."""
    rings = []; L = 0.0; prev_a = None
    pts = [Vector(p) for p in pts]
    for i, p in enumerate(pts):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        a, b = _frame(d)
        if prev_a is not None and a.dot(prev_a) < 0:
            a, b = -a, -b
        prev_a = a
        if i:
            L += (p - pts[i - 1]).length
        t = i / (len(pts) - 1)
        wd = wfn(i, t, p) if wfn else None
        ring = []
        for k in range(segs):
            ang = 2 * math.pi * k / segs
            o = a * math.cos(ang) + b * math.sin(ang)
            rr = radii[i]
            if flute is not None:      # oluklu kesit (dev kök / yaşlı gövde sırtları)
                rr *= 1 + flute[1] * math.cos(flute[0] * ang + i * 0.35)
            if squash is not None:
                sd, sf = squash
                comp = o.dot(sd)
                o2 = o - sd * comp * (1 - sf)
                q = p + o2 * rr
            else:
                q = p + o * rr
            col = colfn(q, o, t) if colfn else None
            ring.append(mb.vert(q, wd, col=col))
        rings.append((ring, L))
    for i in range(len(rings) - 1):
        r0, l0 = rings[i]; r1, l1 = rings[i + 1]
        for k in range(segs):
            k1 = (k + 1) % segs
            u0 = k / segs * u_rep; u1 = (k + 1) / segs * u_rep
            mb.face((r0[k], r0[k1], r1[k1], r1[k]), [(u0, l0 / v_len), (u1, l0 / v_len), (u1, l1 / v_len), (u0, l1 / v_len)], mat)
    if cap_end:
        r, l = rings[-1]
        p = pts[-1]
        c = mb.vert(p, wfn(len(pts) - 1, 1.0, p) if wfn else None, col=colfn(p, Vector((0, 0, 1)), 1.0) if colfn else None)
        for k in range(segs):
            mb.face((r[k], r[(k + 1) % segs], c), [(0, 0), (0.1, 0), (0.05, 0.1)], mat)
    return L


def broken_cap(mb, center, d, r, mat, wd, rnd, col=(0.62, 0.50, 0.36), segs=7, jag=1.2):
    """kırık uç: dişli (sivri kıymıklı) kapak - kırılmış dal / gövde ucu."""
    d = Vector(d).normalized(); a, b = _frame(d)
    ring = []
    for k in range(segs):
        ang = 2 * math.pi * k / segs
        h = rnd.uniform(0.0, jag) * r
        ring.append(mb.vert(Vector(center) + (a * math.cos(ang) + b * math.sin(ang)) * r * 0.92 + d * h, wd, col=col))
    c = mb.vert(Vector(center) + d * r * 0.15, wd, col=tuple(x * 0.6 for x in col))
    for k in range(segs):
        mb.face((ring[k], ring[(k + 1) % segs], c), [(0, 0), (0.1, 0), (0.05, 0.1)], mat)


def clump(mb, c, r, n, size, mat, wd, rnd, dark=1.0, tint=(1.0, 1.0, 1.0), flat_bottom=0.85, up_tilt=0.08,
          shells=((1.0, 0.62), (0.74, 0.25), (0.50, 0.13)), tones=(1.0, 0.80, 0.62), inner=(0.72, 0.55), exclude=None):
    """İÇ DOLGUSUZ yaprak kümesi (bkz. modül başı). r=(rx,ry,rz). Kart merkezi kabukta, kabuğa teğet -> sivri çıkıntı yok."""
    c = Vector(c)
    for si, (sr, sn) in enumerate(shells):
        for i in range(max(1, int(n * sn))):
            while True:
                d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1) + 0.15)).normalized()
                if d.z > -flat_bottom:
                    break
            p = c + Vector((d.x * r[0], d.y * r[1], d.z * r[2])) * sr * rnd.uniform(0.88, 0.98)
            if exclude and any(((p.x - c2[0]) / r2[0]) ** 2 + ((p.y - c2[1]) / r2[1]) ** 2 + ((p.z - c2[2]) / r2[2]) ** 2 < 0.80
                               for c2, r2 in exclude):
                continue      # komşu kümenin içinde: birleşik taçta görünmez kart üretme
            nrm = Vector((d.x / r[0], d.y / r[1], d.z / r[2])).normalized()
            fn = (nrm + Vector((0, 0, up_tilt))).normalized()
            t1, t2 = _frame(fn)
            rot = rnd.uniform(0, 2 * math.pi)
            ax = t1 * math.cos(rot) + t2 * math.sin(rot); ay = fn.cross(ax).normalized()
            s = size * (0.8 + 0.2 * sr) * rnd.uniform(0.88, 1.12)
            tone = tones[0] if nrm.z > 0.35 else (tones[1] if nrm.z > -0.3 else tones[2])
            if si > 0:
                tone *= inner[min(si - 1, len(inner) - 1)]
            tone *= dark
            col = tuple(min(1.0, tone * tc) for tc in tint)
            q = [p - ax * s / 2 - ay * s / 2, p + ax * s / 2 - ay * s / 2, p + ax * s / 2 + ay * s / 2, p - ax * s / 2 + ay * s / 2]
            ids = [mb.vert(qq, wd, cn=nrm, col=col) for qq in q]
            mb.face(ids, [(0, 0), (1, 0), (1, 1), (0, 1)], mat)


def col_cyl(root, name, p0, p1, r, segs=8):
    """iki nokta arası yön verilmiş silindir, yalnız çarpışma (-colonly)."""
    p0 = Vector(p0); p1 = Vector(p1)
    bm = bmesh.new()
    d = p1 - p0; a, b = _frame(d)
    r0 = []; r1 = []
    for k in range(segs):
        ang = 2 * math.pi * k / segs
        o = (a * math.cos(ang) + b * math.sin(ang)) * r
        r0.append(bm.verts.new(p0 + o)); r1.append(bm.verts.new(p1 + o))
    for k in range(segs):
        bm.faces.new((r0[k], r0[(k + 1) % segs], r1[(k + 1) % segs], r1[k]))
    bm.faces.new(list(reversed(r0))); bm.faces.new(r1)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name + "-colonly", me)
    return K._link(o, root)


def bark_col(base_dark=0.62, moss=None, moss_amt=0.0, ground_z=0.6):
    """gövde köşe rengi: dipte koyu (toprak), moss=(r,g,b) ise kuzey (+Y) ve üst yüze yosun."""
    def f(q, o, t):
        k = 1.0 if q.z > ground_z else base_dark + (1 - base_dark) * max(0.0, q.z) / ground_z
        c = (k, k, k)
        if moss is not None:
            m = max(0.0, o.y * 0.8 + o.z * 0.6) * moss_amt
            m *= 0.6 + 0.4 * (noise.noise(q * 1.7) + 1) / 2
            m = min(1.0, m)
            c = tuple(c[i] * (1 - m) + moss[i] * m for i in range(3))
        return c
    return f


# ------------------------------------------------------------------ iki LOD birlikte
class Duo:
    """LOD0 ve LOD1'i aynı kemik ağırlıklarıyla birlikte kurar."""
    def __init__(self):
        self.m0 = N.MB(); self.m1 = N.MB()

    def tube(self, pts, radii, mat, segs0, segs1, wfn=None, colfn=None, v_len=1.0, u_rep=1.0, squash=None, lod1=True, step1=2, flute=None):
        L = tube(self.m0, pts, radii, mat, segs0, u_rep, v_len, wfn, colfn, squash=squash, flute=flute)
        if lod1:
            idx = list(range(0, len(pts), step1))
            if idx[-1] != len(pts) - 1:
                idx.append(len(pts) - 1)
            p1 = [pts[i] for i in idx]; r1 = [radii[i] for i in idx]
            w1 = (lambda i, t, p: wfn(idx[i], t, p)) if wfn else None
            tube(self.m1, p1, r1, mat, segs1, u_rep, v_len, w1, colfn, squash=squash)
        return L

    def clump(self, c, r, n, size, mat, wd, rnd, n1=None, **kw):
        clump(self.m0, c, r, n, size, mat, wd, rnd, **kw)
        k1 = dict(kw); k1["shells"] = ((1.0, 0.8), (0.66, 0.2))
        clump(self.m1, c, r, n1 if n1 is not None else max(10, int(n * 0.16)), size * 1.7, mat, wd, random.Random(rnd.random()), **k1)

    def build(self, root, name, mats, rig=None):
        o0 = self.m0.build(root, name + "_mesh", mats)
        o1 = self.m1.build(root, name + "_lod1", mats)
        if rig is not None:
            rig._attach(o0); rig._attach(o1)
        return o0, o1


# ------------------------------------------------------------------ aktarım + denetim
def export(root, name):
    glb = os.path.join(K.OUT_GLB, name + ".glb")
    lc = bpy.context.view_layer.layer_collection.children[name]
    bpy.context.view_layer.active_layer_collection = lc
    bpy.context.scene.frame_set(0)
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_active_collection=True, export_apply=True, export_yup=True)
    return glb


def glb_info(glb):
    with open(glb, "rb") as fh:
        data = fh.read()
    ln = struct.unpack("<I", data[12:16])[0]
    js = json.loads(data[20:20 + ln])
    acc = js["accessors"]
    meshes = {}
    for nd in js["nodes"]:
        if "mesh" in nd:
            m = js["meshes"][nd["mesh"]]
            t = 0
            for pr in m["primitives"]:
                if "indices" in pr:
                    t += acc[pr["indices"]]["count"] // 3
                else:
                    t += acc[pr["attributes"]["POSITION"]]["count"] // 3
            meshes[nd.get("name", "?")] = t
    anims = []
    for an in js.get("animations", []):
        dur = max(acc[s["input"]].get("max", [0])[0] for s in an["samplers"])
        anims.append((an.get("name"), len(an["channels"]), round(dur, 3)))
    return meshes, anims


def loop_check(root, n):
    def snap(f):
        bpy.context.scene.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        out = []
        for o in root.children_recursive:
            if o.type == 'MESH' and not o.name.endswith("-colonly"):
                ev = o.evaluated_get(dg); me = ev.to_mesh()
                out += [ev.matrix_world @ v.co for v in me.vertices]
                ev.to_mesh_clear()
        return out
    a = snap(0); b = snap(n); m = snap(n // 4)
    bpy.context.scene.frame_set(0)
    d = max((p - q).length for p, q in zip(a, b)) if a else 0
    mv = max((p - q).length for p, q in zip(a, m)) if a else 0
    return d, mv


def report(name, root, rig=None, n=None):
    """glb aktar + üçgen / animasyon / döngü denetimi; tek satır RESULT yazar (son rapor bunlardan)."""
    lp = ""
    if rig is not None and n:
        d, mv = loop_check(root, n)
        lp = " loop0N=%.5f move=%.3f" % (d, mv)
    glb = export(root, name)
    meshes, anims = glb_info(glb)
    vis = {k: v for k, v in meshes.items() if not k.endswith("-colonly")}
    cols = [k for k in meshes if k.endswith("-colonly") or k.endswith("-col")]
    lod = sum(v for k, v in vis.items() if k.endswith("_lod1"))
    main = sum(v for k, v in vis.items() if not k.endswith("_lod1"))
    print("RESULT %s tris=%d lod1=%d anims=%s cols=%d%s" % (name, main, lod, anims, len(cols), lp), flush=True)
    return main, lod, anims


# ------------------------------------------------------------------ katalog (glb'leri içe alıp yan yana)
def _render_setup(ground=(0.45, 0.55, 0.32), sky=(0.42, 0.62, 0.86)):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = 16
    try:
        sc.eevee.use_shadows = True
    except Exception:
        pass
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*sky, 1); bg.inputs[1].default_value = 0.9
    sd = bpy.data.lights.new("sun", 'SUN'); sd.energy = 3.2; sd.angle = math.radians(3)
    so = bpy.data.objects.new("sun", sd); sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(50), math.radians(10), math.radians(35))
    sc.render.image_settings.file_format = "PNG"
    return sc


def _import(glb):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=glb)
    new = [o for o in bpy.data.objects if o not in before]
    tops = [o for o in new if o.parent is None or o.parent not in new]
    return new, tops


def _bounds(objs):
    lo = Vector((1e9, 1e9, 1e9)); hi = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        if o.type != 'MESH' or not o.visible_get() or o.hide_render:
            continue
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
    return lo, hi


def _label(text, loc, size):
    cu = bpy.data.curves.new("lbl", 'FONT'); cu.body = text; cu.size = size; cu.align_x = 'CENTER'
    o = bpy.data.objects.new("_lbl_" + text, cu); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (math.radians(90), 0, 0)
    o.data.materials.append(K.mat("_lbl", (0.08, 0.08, 0.1)))
    return o


def catalog(out_name, glbs, labels, ground=(0.45, 0.55, 0.32), water=False, lod_of=None, views=((18, 10), (28, 38)),
            res_w=2400, frame=None, figure=True):
    """glbs'i yan yana içe al (çarpışma + LOD1 gizli), lod_of verilirse o glb'nin yalnız LOD1'i ek sütun.
    water=True: arka yarıda su düzlemi (saz / kamış bağlamı). Çıktı Ekran görüntüleri/.../<out_name>.png"""
    K.reset()
    sc = _render_setup()
    items = []
    for g, lb in zip(glbs, labels):
        new, tops = _import(g)
        for o in new:
            if o.name.endswith("-colonly") or "-colonly" in o.name or o.name.endswith("_lod1") or "_lod1." in o.name:
                o.hide_render = True; o.hide_set(True)
        items.append((new, tops, lb))
    if lod_of:
        new, tops = _import(lod_of)
        for o in new:
            if o.type == 'MESH' and not ("_lod1" in o.name):
                o.hide_render = True; o.hide_set(True)
        items.append((new, tops, "LOD1"))
    bpy.context.view_layer.update()
    x = 0.0; gap = 1.5
    placed = []
    for new, tops, lb in items:
        lo, hi = _bounds(new)
        w = hi.x - lo.x
        dx = x - lo.x
        for t in tops:
            t.location.x += dx
        bpy.context.view_layer.update()
        lo2, hi2 = _bounds(new)
        placed.append((lb, lo2, hi2))
        x += w + gap
    lo = Vector((min(p[1].x for p in placed), min(p[1].y for p in placed), 0))
    hi = Vector((max(p[2].x for p in placed), max(p[2].y for p in placed), max(p[2].z for p in placed)))
    span = hi - lo
    fs = max(0.3, min(1.2, span.z * 0.08 + 0.2))
    for lb, l2, h2 in placed:
        _label(lb, ((l2.x + h2.x) / 2, lo.y - 0.6, h2.z + fs * 0.4), fs)
    # zemin + su
    gm = K.mat("_ground", ground)
    size = max(span.x, span.y) * 6 + 60
    if water:
        bpy.ops.mesh.primitive_plane_add(size=size, location=((lo.x + hi.x) / 2, -size / 2 + 0.25, 0))
        bpy.context.object.data.materials.append(gm); bpy.context.object.name = "_g"
        wm = K.mat("_water", (0.30, 0.52, 0.62), rough=0.15)
        bpy.ops.mesh.primitive_plane_add(size=size, location=((lo.x + hi.x) / 2, size / 2 + 0.25, -0.06))
        bpy.context.object.data.materials.append(wm); bpy.context.object.name = "_w"
    else:
        bpy.ops.mesh.primitive_plane_add(size=size, location=((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, 0))
        bpy.context.object.data.materials.append(gm); bpy.context.object.name = "_g"
    if figure:
        fm = K.mat("_figure", (0.85, 0.35, 0.2))
        fx = lo.x - 1.0
        bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=1.3, location=(fx, lo.y + span.y * 0.3, 0.65))
        bpy.context.object.data.materials.append(fm)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.17, location=(fx, lo.y + span.y * 0.3, 1.5))
        bpy.context.object.data.materials.append(fm)
        lo.x -= 1.6
    c = (lo + hi) / 2
    shots = []
    aspect = None
    for i, (yaw, pit) in enumerate(views):
        cd = bpy.data.cameras.new("c%d" % i); cd.type = 'ORTHO'
        co = bpy.data.objects.new("c%d" % i, cd); sc.collection.objects.link(co)
        yw = math.radians(yaw); pt = math.radians(pit)
        dvec = Vector((math.sin(yw) * math.cos(pt), -math.cos(yw) * math.cos(pt), math.sin(pt)))
        co.location = c + dvec * (span.length + 40)
        co.rotation_euler = (-dvec).to_track_quat('-Z', 'Y').to_euler()
        cd.clip_end = 1000
        # izdüşüm genişliği/yüksekliği
        cam_x = Vector((math.cos(yw), math.sin(yw), 0))
        cam_up = dvec.cross(cam_x).normalized() * -1
        pts = [Vector((a, b_, z)) for a in (lo.x, hi.x) for b_ in (lo.y, hi.y) for z in (0, hi.z + fs * 1.6)]
        xs = [(p - c).dot(cam_x) for p in pts]; ys = [(p - c).dot(cam_up) for p in pts]
        wv = (max(xs) - min(xs)) * 1.06; hv = (max(ys) - min(ys)) * 1.10
        cy = (max(ys) + min(ys)) / 2; cx = (max(xs) + min(xs)) / 2
        co.location += cam_up * cy + cam_x * cx
        res_h = int(res_w * hv / wv) // 2 * 2
        res_h = max(300, min(res_h, 1400))
        cd.ortho_scale = max(wv, hv * res_w / res_h)
        sc.camera = co
        sc.render.resolution_x, sc.render.resolution_y = res_w, res_h
        sc.frame_set(frame if frame is not None else 0)
        p = os.path.join(K.OUT_TMP, "%s_v%d.png" % (out_name, i))
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        shots.append(p)
    out = os.path.join(SHOT, out_name + ".png")
    _vstack(shots, out)
    print("CATALOG", out, flush=True)
    return out


def _vstack(paths, out):
    import numpy as np
    imgs = [bpy.data.images.load(p) for p in paths]
    W = max(im.size[0] for im in imgs); H = sum(im.size[1] for im in imgs)
    big = np.ones((H, W, 4), dtype=np.float32)
    y = H
    for im in imgs:
        w, h = im.size
        a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
        y -= h
        big[y:y + h, :w] = a
    sh = bpy.data.images.new("sheet", W, H)
    sh.pixels = big.ravel(); sh.filepath_raw = out; sh.file_format = 'PNG'; sh.save()


def closeup_glb(glb, out_name, aim, offset, lens=30, res=(1280, 720), frame=0):
    """glb'yi içe al, aim noktasına offset'ten bak (ör. kümenin içine)."""
    K.reset()
    sc = _render_setup()
    new, tops = _import(glb)
    for o in new:
        if "-colonly" in o.name or "_lod1" in o.name:
            o.hide_render = True
    gm = K.mat("_ground", (0.45, 0.55, 0.32))
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0)); bpy.context.object.data.materials.append(gm)
    cd = bpy.data.cameras.new("cc"); cd.lens = lens; cd.clip_start = 0.05
    co = bpy.data.objects.new("cc", cd); sc.collection.objects.link(co)
    aim = Vector(aim); co.location = aim + Vector(offset)
    co.rotation_euler = (aim - co.location).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co; sc.frame_set(frame)
    sc.render.resolution_x, sc.render.resolution_y = res
    p = os.path.join(SHOT, out_name + ".png"); sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    print("CLOSEUP", p, flush=True)
    return p


def video(out_name, glbs, n_frames=360, res=(1600, 900), cols=6):
    """glb'leri ızgaraya diz, sabit kamera, n_frames kare @60 FPS -> mp4 (ağaç salınımı)."""
    K.reset()
    sc = _render_setup()
    allnew = []
    x = 0.0; y = 0.0; row_h = 0; k = 0
    rows = []
    for g in glbs:
        new, tops = _import(g)
        for o in new:
            if "-colonly" in o.name or "_lod1" in o.name:
                o.hide_render = True
        bpy.context.view_layer.update()
        lo, hi = _bounds(new)
        if k and k % cols == 0:
            x = 0.0; y += 16.0
        for t in tops:
            t.location.x += x - lo.x; t.location.y += y
        x += (hi.x - lo.x) + 2.0; k += 1
        allnew += new
    bpy.context.view_layer.update()
    lo, hi = _bounds(allnew)
    gm = K.mat("_ground", (0.45, 0.55, 0.32))
    bpy.ops.mesh.primitive_plane_add(size=400, location=((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, 0)); bpy.context.object.data.materials.append(gm)
    c = (lo + hi) / 2
    cd = bpy.data.cameras.new("v"); cd.lens = 35; cd.clip_end = 2000
    co = bpy.data.objects.new("v", cd); sc.collection.objects.link(co)
    dist = (hi - lo).length * 0.95
    co.location = c + Vector((0, -math.cos(math.radians(14)), math.sin(math.radians(14)))) * dist
    co.rotation_euler = (c - co.location).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.eevee.taa_render_samples = 8
    fdir = os.path.join(K.OUT_TMP, out_name + "_frames")
    shutil.rmtree(fdir, ignore_errors=True); os.makedirs(fdir, exist_ok=True)
    for f in range(n_frames):
        sc.frame_set(f)
        sc.render.filepath = os.path.join(fdir, "%04d.png" % f)
        bpy.ops.render.render(write_still=True)
    mp4 = os.path.join(SHOT, out_name + ".mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "60", "-i", os.path.join(fdir, "%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", mp4], check=False)
    print("VIDEO", mp4, flush=True)
    return mp4


# ------------------------------------------------------------------ kaya / kar / buz gövdesi (bmesh)
def rock_bm(size, seed, cuts=7, sub=2, amp=0.22, lip=0.07, flare=1.18, bury=0.16, nscale=1.7, cut_lo=0.74, cut_hi=0.92):
    """Anime kaya: ikosfer + gürültü + düzlem kesimleri (geniş düz yüz, keskin kenar). Paket kuralı: taban geniş (flare),
    üstte aşınmış dudak (lip: üst kenar hafif dışa taşan yuvarlak bant), alt kısım zemine gömülü (bury x yükseklik)."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    for v in bm.verts:
        n = v.co.normalized()
        v.co = n * (1 + amp * noise.noise(n * nscale + Vector((seed * 3.1, seed, 0))))
    sx, sy, sz = size
    bmesh.ops.scale(bm, vec=(sx / 2, sy / 2, sz / 2), verts=bm.verts)
    for _ in range(cuts):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.2, 1))).normalized()
        ext = max(abs(d.x) * sx, abs(d.y) * sy, abs(d.z) * sz) / 2
        co = d * ext * rnd.uniform(cut_lo, cut_hi)
        res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=d, clear_outer=True)
        edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if edges:
            try:
                bmesh.ops.edgeloop_fill(bm, edges=edges)
            except Exception:
                bmesh.ops.holes_fill(bm, edges=edges)
    res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, -sz * 0.36), plane_no=(0, 0, -1), clear_outer=True)
    edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    if edges:
        bmesh.ops.holes_fill(bm, edges=edges)
    zmin = min(v.co.z for v in bm.verts); zmax = max(v.co.z for v in bm.verts); h = zmax - zmin
    for v in bm.verts:
        t = (v.co.z - zmin) / h
        k = 1.0
        if t < 0.35:
            k *= 1 + (flare - 1) * (1 - t / 0.35)        # geniş taban
        if 0.62 < t < 0.9:
            k *= 1 + lip * math.sin(math.pi * (t - 0.62) / 0.28)   # aşınmış dudak (üst kenar bandı)
        v.co.x *= k; v.co.y *= k
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.translate(bm, vec=(0, 0, -zmin - h * bury), verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(3), verts=bm.verts, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    return bm


def bm_obj(root, name, bm, mats, face_fn, tile=2.0, smooth=False, suffix="", loc=(0, 0, 0), rot_z=0.0):
    """bmesh -> nesne. face_fn(center, normal) -> (mat_index, (r,g,b)) köşe rengi (köşe alanında, cel tonu).
    UV kutu izdüşümü (tile m). suffix '-col' görselin kendisi çarpışma."""
    if rot_z:
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(rot_z, 3, 'Z'), verts=bm.verts)
    if tuple(loc) != (0, 0, 0):
        bmesh.ops.translate(bm, vec=loc, verts=bm.verts)
    bm.normal_update()
    uvl = bm.loops.layers.uv.new("UVMap")
    cl = bm.loops.layers.color.new("Col")
    for f in bm.faces:
        n = f.normal
        cm = f.calc_center_median()
        mi, col = face_fn(cm, n)
        f.material_index = mi
        ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            c = l.vert.co
            uv = (c.x, c.y) if ax == 2 else ((c.x, c.z) if ax == 1 else (c.y, c.z))
            l[uvl].uv = (uv[0] / tile, uv[1] / tile)
            l[cl] = (K._lin(col[0]), K._lin(col[1]), K._lin(col[2]), 1.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for m in mats:
        me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = smooth
    o = bpy.data.objects.new(name + suffix, me)
    return K._link(o, root)


def vc_only_mat(name, rgb, rough=0.9):
    """düz renk x köşe rengi (kar, buz, toprak)."""
    return N.vc_mat(name, rgb, rough=rough, two_sided=False)


def tri_count(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def sway_bones(rig, centers, h, parent="root", prefix="w"):
    """yer örtüsü salınım kemikleri: her merkezde dik kemik."""
    out = []
    for i, c in enumerate(centers):
        nm = "%s%d" % (prefix, i)
        rig.bone(nm, (c[0], c[1], 0.0), (c[0], c[1], h), parent)
        out.append((nm, Vector((c[0], c[1], 0))))
    return out


def sway_w(bones, p, t, stiff=1.4):
    """yataya ters uzaklık + yükseklik oranı (t) ile ağırlık; dip (t=0) kökte sabit."""
    ds = [(nm, max(0.05, (Vector((p.x, p.y, 0)) - c).length)) for nm, c in bones]
    inv = [(nm, 1 / d ** 2) for nm, d in ds]
    s = sum(w for _, w in inv)
    k = min(1.0, max(0.0, t)) ** stiff
    out = {nm: k * w / s for nm, w in inv}
    out["root"] = 1 - k
    return out
