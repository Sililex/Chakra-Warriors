"""Ortak Blender asset altyapısı (Chakra Warriors şehir kiti).

Kullanım (her asset kendi betiğinde):
    import sys, os; sys.path.insert(0, os.path.dirname(__file__))
    import asset_kit as K
    K.reset()
    root = K.root("stair_a")              # tüm parçalar bunun altına
    m = K.mat("M_plaster", (0.86, 0.80, 0.68))
    K.box(root, "step", (x, y, z), (sx, sy, sz), m)   # merkez + tam boyut (metre, Z yukarı)
    ...
    K.finish(root, "stair_a")             # glb + 3 açılı görüntü + dönen 60 FPS video

Kurallar:
- Birim metre, Blender'da Z yukarı; oyuna Y yukarı aktarılır. Kökün orijini = zemindeki oturma noktası (kapı önü / merdiven dibi).
- Görünen her parça gerçek 3B geometri (2B kart yok).
- Malzeme adları M_* (oyunda ülke malzemesine eşlenebilsin).
- Çarpışma: adının sonu "-colonly" olan nesne yalnız çarpışma olur (görünmez). Merdivenlerde basamakların altına
  düz rampa koy (kesintisiz yürüme). Diğer her şeyde görselin kendisi çarpışma olsun: adın sonuna "-col" ekle
  (K.box(..., col=True)). Görünmez duvar yok; ulaşılabilir her yüzey katı.
- Ölçek: insan boyu 1,7 m (görüntülerde ölçek figürü otomatik konur, glb'ye girmez).
"""
import bpy, bmesh, math, os, subprocess, sys
from mathutils import Vector, Matrix

ROOT_DIR = r"D:\Naruto 3D Game"
OUT_GLB = os.path.join(ROOT_DIR, "_tmp", "assets", "glb")
OUT_SHOT = os.path.join(ROOT_DIR, "Ekran görüntüleri", os.environ.get("SHOT_DAY") or __import__("time").strftime("%Y-%m-%d"), "assets")
OUT_TMP = os.path.join(ROOT_DIR, "_tmp", "assets", "render")
FPS = 60

_mats = {}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = FPS   # animasyon anahtarları 60 FPS zaman çizelgesinde
    _mats.clear()
    for d in (OUT_GLB, OUT_SHOT, OUT_TMP):
        os.makedirs(d, exist_ok=True)


def root(name):
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    e = bpy.data.objects.new(name, None)
    col.objects.link(e)
    return e


def mat(name, rgb, rough=0.85, metal=0.0, emit=None):
    """Düz renkli malzeme. rgb sRGB 0-1 (gözle seçilen renk); içeride doğrusala çevrilir."""
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    lin = tuple(_lin(c) for c in rgb)
    b.inputs["Base Color"].default_value = (*lin, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*tuple(_lin(c) for c in emit), 1)
        b.inputs["Emission Strength"].default_value = 2.0
    _mats[name] = m
    return m


def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _link(obj, parent):
    for c in parent.users_collection:
        c.objects.link(obj)
    obj.parent = parent
    return obj


def mesh_obj(parent, name, bm, material=None, col=False, smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if material is not None:
        me.materials.append(material)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    o = bpy.data.objects.new(name + ("-col" if col else ""), me)
    return _link(o, parent)


def box(parent, name, center, size, material, col=False, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(rot[0], 3, 'X') @ Matrix.Rotation(rot[1], 3, 'Y') @ Matrix.Rotation(rot[2], 3, 'Z'), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(center), verts=bm.verts)
    return mesh_obj(parent, name, bm, material, col)


def cyl(parent, name, center, radius, depth, material, segs=16, col=False, axis='Z', r2=None, cap=True):
    """Silindir / kesik koni (r2 üst yarıçap). center = gövde ortası."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=segs, radius1=radius,
                          radius2=radius if r2 is None else r2, depth=depth)
    if axis == 'X':
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, 'Y'), verts=bm.verts)
    elif axis == 'Y':
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, 'X'), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(center), verts=bm.verts)
    return mesh_obj(parent, name, bm, material, col, smooth=segs >= 12)


def poly_prism(parent, name, pts2d, z0, z1, material, col=False):
    """XY çokgen tabandan Z0..Z1 dik prizma (duvar, tabla, kemer)."""
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, z0)) for x, y in pts2d]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    top = [g for g in r["geom"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(0, 0, z1 - z0), verts=top)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_obj(parent, name, bm, material, col)


def side_prism(parent, name, pts_yz, x0, x1, material, col=False):
    """YZ düzleminde çokgen profil (eğimli yan duvar, kemer, rampa yanı), X0..X1 kalınlığında."""
    bm = bmesh.new()
    vs = [bm.verts.new((x0, y, z)) for y, z in pts_yz]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    top = [g for g in r["geom"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(x1 - x0, 0, 0), verts=top)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_obj(parent, name, bm, material, col)


def courses(parent, name, center, size, material, mortar, block=(0.6, 0.3), axis='Y', jitter=0.015, seed=1):
    """Taş örgü: kutunun ön yüzüne derz çizgili ayrı taş blokları (2B doku değil, gerçek hafif kabarık taşlar).
    axis: duvarın uzandığı yön ('X' ya da 'Y'); taşlar duvarın dış yüzünden 'jitter' kadar kabarır."""
    import random
    rnd = random.Random(seed)
    cx, cy, cz = center; sx, sy, sz = size
    box(parent, name + "_core", center, size, mortar)
    length = sy if axis == 'Y' else sx
    rows = max(1, int(round(sz / block[1])))
    bh = sz / rows
    for r_ in range(rows):
        off = (block[0] * 0.5) if r_ % 2 else 0.0
        u = -length / 2 - off
        k = 0
        while u < length / 2:
            w = block[0] * rnd.uniform(0.75, 1.25)
            u0 = max(u, -length / 2); u1 = min(u + w, length / 2)
            if u1 - u0 > 0.05:
                zc = cz - sz / 2 + bh * (r_ + 0.5)
                d = jitter * rnd.uniform(0.4, 1.0)
                if axis == 'Y':
                    box(parent, "%s_%d_%d" % (name, r_, k), (cx, cy + (u0 + u1) / 2, zc), (sx + 2 * d, u1 - u0 - 0.03, bh - 0.03), material)
                else:
                    box(parent, "%s_%d_%d" % (name, r_, k), (cx + (u0 + u1) / 2, cy, zc), (u1 - u0 - 0.03, sy + 2 * d, bh - 0.03), material)
            u += w; k += 1


def ramp_col(parent, name, x0, x1, y0, y1, z_lo, z_hi, thick=0.3):
    """Merdiven altına görünmez yürüme rampası (Y yönünde yükselir): -colonly."""
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in [(x0, y0, z_lo), (x1, y0, z_lo), (x1, y1, z_hi), (x0, y1, z_hi),
                                   (x0, y0, z_lo - thick), (x1, y0, z_lo - thick), (x1, y1, z_hi - thick), (x0, y1, z_hi - thick)]]
    for f in [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]:
        bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name + "-colonly", me)
    return _link(o, parent)


def bevel_all(width=0.02):
    """Tüm görünen meshlere hafif pah (anime çizimindeki yumuşak kenar)."""
    for o in bpy.data.objects:
        if o.type == 'MESH' and not o.name.endswith("-colonly") and not o.name.startswith("_scale"):
            mod = o.modifiers.new("bev", 'BEVEL')
            mod.width = width
            mod.segments = 1
            mod.limit_method = 'ANGLE'


# ------------------------------------------------------------------ çıktı
def _bounds(root_obj):
    lo = Vector((1e9, 1e9, 1e9)); hi = Vector((-1e9, -1e9, -1e9))
    for o in root_obj.children_recursive:
        if o.type != 'MESH' or o.name.endswith("-colonly"):
            continue
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
    return lo, hi


def _scene_for_render(root_obj):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = 16
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w"); sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.42, 0.62, 0.86, 1)
    bg.inputs[1].default_value = 0.9
    sd = bpy.data.lights.new("sun", 'SUN'); sd.energy = 3.2; sd.angle = math.radians(3)
    so = bpy.data.objects.new("sun", sd); sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(50), math.radians(10), math.radians(35))
    lo, hi = _bounds(root_obj)
    # zemin + ölçek figürü (glb'ye girmez)
    gm = mat("_ground", (0.45, 0.55, 0.32))
    size = max(hi.x - lo.x, hi.y - lo.y) * 8 + 60
    bpy.ops.mesh.primitive_plane_add(size=size, location=((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, 0))
    g = bpy.context.object; g.name = "_scale_ground"; g.data.materials.append(gm)
    fm = mat("_figure", (0.85, 0.35, 0.2))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=1.3, location=(lo.x - 1.2, lo.y - 0.8, 0.65))
    b = bpy.context.object; b.name = "_scale_body"; b.data.materials.append(fm)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.17, location=(lo.x - 1.2, lo.y - 0.8, 1.5))
    h = bpy.context.object; h.name = "_scale_head"; h.data.materials.append(fm)
    return sc, lo, hi


def _cam(sc, lo, hi, yaw_deg, pitch_deg, name="cam"):
    c = (lo + hi) / 2
    r = (hi - lo).length * 0.5 + 1.5
    cd = bpy.data.cameras.new(name); cd.lens = 35
    co = bpy.data.objects.new(name, cd); sc.collection.objects.link(co)
    dist = r / math.tan(math.radians(26)) * 1.05
    yaw = math.radians(yaw_deg); pit = math.radians(pitch_deg)
    co.location = c + Vector((math.sin(yaw) * math.cos(pit), -math.cos(yaw) * math.cos(pit), math.sin(pit))) * dist
    d = c - co.location
    co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    return co, c, dist


def finish(root_obj, name, video=True, views=((35, 22), (-120, 18), (10, 62)), res=(1280, 720)):
    """glb aktar, 3 açılı görüntü sayfası + 4 sn dönen 60 FPS video üret. Dosya yollarını yazar."""
    apply_tex_map(root_obj, name)
    if os.environ.get("ASSET_NOVIDEO") == "1":   # toplu yeniden üretimde (doku geçişi) video atlanabilir
        video = False
    # aktarım: yalnız asset koleksiyonu
    # KURAL 2026-12-16: malzeme başına tek parça (CLAUDE.md 22): 524 parçalı ev 1365 kez = sahnede 650 bin nesne
    import merge_export
    merge_export.merge_for_export(list(root_obj.children_recursive))
    glb = os.path.join(OUT_GLB, name + ".glb")
    lc = bpy.context.view_layer.layer_collection.children[name]
    bpy.context.view_layer.active_layer_collection = lc
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_active_collection=True,
                              export_apply=True, export_yup=True)
    # çarpışma nesneleri görüntüde gizli
    for o in root_obj.children_recursive:
        if o.name.endswith("-colonly"):
            o.hide_render = True
    sc, lo, hi = _scene_for_render(root_obj)
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.image_settings.file_format = "PNG"
    shots = []
    for i, (yw, pt) in enumerate(views):
        _cam(sc, lo, hi, yw, pt, "cam%d" % i)
        p = os.path.join(OUT_TMP, "%s_%d.png" % (name, i))
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        shots.append(p)
    sheet = os.path.join(OUT_SHOT, name + ".png")
    _sheet(shots, sheet)
    mp4 = None
    if video:
        co, c, dist = _cam(sc, lo, hi, 0, 20, "turn")
        n = FPS * 4
        fdir = os.path.join(OUT_TMP, name + "_turn")
        os.makedirs(fdir, exist_ok=True)
        sc.render.resolution_x, sc.render.resolution_y = 960, 540
        sc.eevee.taa_render_samples = 8
        for f in range(n):
            sc.frame_set(sc.frame_start + f)   # hareketli prop: animasyon videoda oynasın (60 FPS sahne)
            yaw = math.radians(f * 360.0 / n)
            pit = math.radians(20)
            co.location = c + Vector((math.sin(yaw) * math.cos(pit), -math.cos(yaw) * math.cos(pit), math.sin(pit))) * dist
            co.rotation_euler = (c - co.location).to_track_quat('-Z', 'Y').to_euler()
            sc.render.filepath = os.path.join(fdir, "%04d.png" % f)
            bpy.ops.render.render(write_still=True)
        mp4 = os.path.join(OUT_SHOT, name + ".mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(fdir, "%04d.png"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", mp4], check=False)
    blend = os.path.join(OUT_GLB, name + ".blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in root_obj.children_recursive if o.type == 'MESH' and not o.name.endswith("-colonly"))
    print("ASSET_OK", name, "tris=%d" % tris, "size=%.1fx%.1fx%.1f" % tuple(hi - lo), glb, sheet, mp4)


def apply_tex_map(root_obj, name):
    """Bina setlerinde M_* düz renklere gri ayrıntı dokusu (assets/_tex_map.py). Aktarımdan önce çağrılır."""
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
    if d not in sys.path:
        sys.path.insert(0, d)
    import _tex_map
    return _tex_map.apply_tex_map(root_obj, name)


def _sheet(paths, out):
    """3 görüntüyü yan yana tek dosyada birleştir (Blender'ın kendi görüntü API'si ile)."""
    imgs = [bpy.data.images.load(p) for p in paths]
    w, h = imgs[0].size
    sh = bpy.data.images.new("sheet", w * len(imgs), h)
    import numpy as np
    big = np.zeros((h, w * len(imgs), 4), dtype=np.float32)
    for i, im in enumerate(imgs):
        a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
        big[:, i * w:(i + 1) * w] = a
    sh.pixels = big.ravel()
    sh.filepath_raw = out
    sh.file_format = 'PNG'
    sh.save()


# ------------------------------------------------------------------ dokulu malzeme (tex_library çıktısı)
TEX_DIR = os.path.join(ROOT_DIR, "_tmp", "assets", "tex")


def mat_tex(name, tex=None, rough=0.9, normal=True, alpha=False, uv_scale=(1.0, 1.0), tint=None, two_sided=False):
    """_tmp/assets/tex/<tex>.png'yi taban rengine bağlayan malzeme (glb'ye gömülür). tex yoksa name kullanılır.
    normal=True ve <tex>_n.png varsa normal haritası; alpha=True ise alfa kesimi (Math ROUND -> glTF alphaMode MASK).
    uv_scale: döşeme tekrar sayısı (Mapping düğümü -> glTF KHR_texture_transform). tint: sRGB çarpan rengi."""
    key = "tex:" + name
    if key in _mats:
        return _mats[key]
    tex = tex or name
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    uvn = None
    if tuple(uv_scale) != (1.0, 1.0):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        uvn = nt.nodes.new("ShaderNodeMapping")
        uvn.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], 1)
        nt.links.new(tc.outputs["UV"], uvn.inputs[0])
    def img_node(path, non_color=False):
        im = bpy.data.images.load(path, check_existing=True)
        if non_color:
            im.colorspace_settings.name = "Non-Color"
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = im
        if uvn is not None:
            nt.links.new(uvn.outputs[0], n.inputs[0])
        return n
    ti = img_node(os.path.join(TEX_DIR, tex + ".png"))
    if tint is not None:
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
        mx.inputs[0].default_value = 1.0
        nt.links.new(ti.outputs["Color"], mx.inputs[6])
        mx.inputs[7].default_value = (*tuple(_lin(c) for c in tint), 1)
        nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    else:
        nt.links.new(ti.outputs["Color"], b.inputs["Base Color"])
    npath = os.path.join(TEX_DIR, tex + "_n.png")
    if normal and os.path.exists(npath):
        tn = img_node(npath, non_color=True)
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 0.8
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs[0], b.inputs["Normal"])
    if alpha:
        rd = nt.nodes.new("ShaderNodeMath"); rd.operation = 'ROUND'
        nt.links.new(ti.outputs["Alpha"], rd.inputs[0])
        nt.links.new(rd.outputs[0], b.inputs["Alpha"])
        try:
            m.blend_method = 'CLIP'
        except Exception:
            pass
    m.use_backface_culling = not two_sided
    _mats[key] = m
    return m
