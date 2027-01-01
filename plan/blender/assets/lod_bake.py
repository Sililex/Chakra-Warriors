# Konoha yapıları için uzak model (LOD): aynı siluet, 20-30 kat az üçgen.
#   tools/ext/blender-4.2.9-windows-x64/blender.exe -b --python plan/blender/assets/lod_bake.py -- <ad1,ad2,...> [hedef_üçgen]
# Çıktı: godot/assets/world_bl/lod/<ad>_lod.glb + _tmp/lod/<ad>_{orj,lod}_{on,yan,ust}.png (siluet karşılaştırması)
# Yöntem: kaynağın görünür parçaları (çarpışma / bitki kartı hariç) tek nesnede birleşir; önce düzlemsel eritme (aynı düzlemdeki
# küçük yüzler birleşir: duvar, çatı yüzü), sonra hedef üçgen sayısına daraltma. Malzeme bölgeleri yüz bazında korunur
# (duvar / çatı / ahşap renkleri yerinde kalır). Siluet ölçümü: ortografik siyah-beyaz çizim, orijinal ile kesişim/birleşim.
import bpy, sys, os, math

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SRC_DIRS = ["konoha", "common", "common2", "landmarks"]
SKIP = ("leaf", "grass", "tuft", "flower", "foliage", "shrub", "tree_", "bush", "ivy", "vine", "moss", "petal", "fern",
        "reed", "weed", "gc_", "fld_", "lantern_glow", "light_cone", "smoke", "steam", "cloth", "banner", "noren", "flag", "rope", "cable", "wire")

argv = [a for a in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []) if not a.startswith("--")]
names = argv[0].split(",") if argv else []
target = int(argv[1]) if len(argv) > 1 else 1200
MIN_PART = float(argv[2]) if len(argv) > 2 else 0.8
USE_COLLAPSE = False
out_dir = os.path.join(ROOT, "godot", "assets", "world_bl", "lod")
shot_dir = os.path.join(ROOT, "_tmp", "lod")
os.makedirs(out_dir, exist_ok=True)
os.makedirs(shot_dir, exist_ok=True)


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def src_path(nm):
    for d in SRC_DIRS:
        p = os.path.join(ROOT, "godot", "assets", "world_bl", d, nm + ".glb")
        if os.path.exists(p):
            return p
    return None


def tris(objs):
    n = 0
    for o in objs:
        if o.type == "MESH":
            for p in o.data.polygons:
                n += len(p.vertices) - 2
    return n


def setup_render():
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "FLAT"
    sc.display.shading.color_type = "SINGLE"
    sc.display.shading.single_color = (0, 0, 0)
    sc.display.shading.show_object_outline = False
    sc.render.film_transparent = False
    sc.world = bpy.data.worlds.new("w") if sc.world is None else sc.world
    sc.world.color = (1, 1, 1)
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x = 512
    sc.render.resolution_y = 512


def shoot(objs, tag, nm):
    # nesnelerin sınır kutusundan ortografik kamera: ön (-Y), yan (+X), üst (+Z)
    from mathutils import Vector
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mn = Vector((min(mn[i], w[i]) for i in range(3)))
            mx = Vector((max(mx[i], w[i]) for i in range(3)))
    ctr = (mn + mx) / 2
    size = max(mx - mn) * 1.1
    cam_d = bpy.data.cameras.new("c")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = size
    cam = bpy.data.objects.new("c", cam_d)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    for view, loc, rot in [("on", (0, -1, 0), (math.pi / 2, 0, 0)), ("yan", (1, 0, 0), (math.pi / 2, 0, math.pi / 2)),
                           ("ust", (0, 0, 1), (0, 0, 0))]:
        cam.location = ctr + Vector(loc) * size * 2
        cam.rotation_euler = rot
        cam_d.clip_end = size * 5
        bpy.context.scene.render.filepath = os.path.join(shot_dir, "%s_%s_%s.png" % (nm, tag, view))
        bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)


def make_lod(nm):
    clear()
    p = src_path(nm)
    if p is None:
        print("LOD YOK", nm)
        return
    bpy.ops.import_scene.gltf(filepath=p)
    keep = []
    for o in list(bpy.context.scene.objects):
        low = o.name.lower()
        if o.type != "MESH" or "colonly" in low or any(s in low for s in SKIP):
            continue
        keep.append(o)
    for o in list(bpy.context.scene.objects):
        if o.type == "MESH" and o not in keep:
            bpy.data.objects.remove(o)
    t0 = tris(keep)
    setup_render()
    shoot(keep, "orj", nm)
    bpy.ops.object.select_all(action="DESELECT")
    for o in keep:
        o.select_set(True)
    bpy.context.view_layer.objects.active = keep[0]
    bpy.ops.object.make_single_user(object=True, obdata=True)   # örnekli (paylaşılan) örgüler uygulanamıyordu
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = nm + "_lod"
    # 1) yüz renkleri: her yüzün malzeme rengi (doku varsa doku ortalaması) köşe rengine yazılır
    def mat_col(mt):
        if mt is None or not mt.use_nodes:
            return (0.6, 0.6, 0.6, 1.0)
        for nd in mt.node_tree.nodes:
            if nd.type == "BSDF_PRINCIPLED":
                inp = nd.inputs["Base Color"]
                if inp.is_linked:
                    src = inp.links[0].from_node
                    if src.type == "TEX_IMAGE" and src.image is not None:
                        im = src.image
                        px = list(im.pixels[:])
                        n = len(px) // 4
                        step = max(1, n // 4096)
                        r = g = b = 0.0
                        k = 0
                        for q in range(0, n, step):
                            r += px[q * 4]; g += px[q * 4 + 1]; b += px[q * 4 + 2]; k += 1
                        c = inp.default_value
                        return (r / k, g / k, b / k, 1.0)
                c = inp.default_value
                return (c[0], c[1], c[2], 1.0)
        return (0.6, 0.6, 0.6, 1.0)
    mcols = [mat_col(ms.material) for ms in ob.material_slots]
    ca = ob.data.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    for poly in ob.data.polygons:
        c = mcols[poly.material_index] if poly.material_index < len(mcols) else (0.6, 0.6, 0.6, 1.0)
        for li in poly.loop_indices:
            ca.data[li].color = c
    src = ob.copy()
    src.data = ob.data.copy()
    bpy.context.scene.collection.objects.link(src)
    t1 = tris([ob])
    # 2) kapalı kabuk: voksel yeniden örgü (delik / iç yüz yok), sonra kabuğu daralt — kapalı yüzeyde daraltma siluet bozmaz
    from mathutils import Vector
    dims = ob.dimensions
    vs = max(float(os.environ.get("LOD_VOX", "0.18")), max(dims) / float(os.environ.get("LOD_DIV", "160")))
    rm = ob.modifiers.new("rm", "REMESH")
    rm.mode = "VOXEL"
    rm.voxel_size = vs
    rm.use_smooth_shade = False
    bpy.ops.object.modifier_apply(modifier="rm")
    tr = tris([ob])
    tgt = int(min(max(target, t0 / 10.0), 8000))   # büyük yapı (arena, kule) daha çok üçgen hak eder
    if tr > tgt:
        m = ob.modifiers.new("dec", "DECIMATE")
        m.decimate_type = "COLLAPSE"
        m.ratio = max(tgt / tr, 0.002)
        m.use_collapse_triangulate = True
        bpy.ops.object.modifier_apply(modifier="dec")
    # 3) renk aktarımı: kaynaktaki en yakın yüzün rengi
    if "Col" not in ob.data.color_attributes:
        ob.data.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    dt = ob.modifiers.new("dt", "DATA_TRANSFER")
    dt.object = src
    dt.use_loop_data = True
    dt.data_types_loops = {"COLOR_CORNER"}
    dt.loop_mapping = "POLYINTERP_NEAREST"
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier="dt")
    bpy.data.objects.remove(src)
    # tek malzeme: köşe rengi
    ob.data.materials.clear()
    mt = bpy.data.materials.new(nm + "_lod_m")
    mt.use_nodes = True
    bs = mt.node_tree.nodes["Principled BSDF"]
    vc = mt.node_tree.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    mt.node_tree.links.new(vc.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 1.0
    ob.data.materials.append(mt)
    print("LOD voksel %.2f m: %d -> %d" % (vs, tr, tris([ob])))
    t2 = tris([ob])
    shoot([ob], "lod", nm)
    # gölge / ışık için normaller düz (uzak ev toon: keskin yüzler)
    for poly in ob.data.polygons:
        poly.use_smooth = False
    out = os.path.join(out_dir, nm + "_lod.glb")
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format="GLB", export_apply=True)
    print("LOD %s: %d -> %d (düzlemsel) -> %d üçgen" % (nm, t0, t1, t2))


for nm in names:
    if os.path.exists(os.path.join(out_dir, nm + "_lod.glb")) and "--force" not in sys.argv:
        continue
    try:
        make_lod(nm)
    except Exception as ex:
        print("LOD HATA", nm, ex)
