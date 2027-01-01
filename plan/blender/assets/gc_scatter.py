"""gc_* yer örtüsü serpme önizlemesi: 10x10 m Ateş zemin dokulu düzlemde ~200 örnek, gündüz ışığı.
Çıktı _tmp/assets/render/gc_scatter_<grup>.png. glb'ler içe alınır, kare 0 pozu tek mesh'e pişirilir, örnekler o mesh'i paylaşır.
Kullanım: blender -b --python gc_scatter.py -- <grup...|all>"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bpy
from mathutils import Vector, noise
import asset_kit as K

V = Vector
GROUND = os.path.join(K.ROOT_DIR, "_tmp", "ground")
GLB = K.OUT_GLB

# grup: zemin dokusu, [(asset, ağırlık, ölçek aralığı)], örnek sayısı, su
GROUPS = {
    "meadow": ("fire_grass", [("gc_grass_short_a", 30, (0.8, 1.2)), ("gc_grass_short_b", 24, (0.8, 1.2)),
                              ("gc_grass_short_c", 22, (0.9, 1.3)), ("gc_grass_dry_a", 4, (0.8, 1.1)),
                              ("gc_clover_patch", 8, (0.8, 1.3)), ("gc_flowers_wild_a", 5, (0.8, 1.1)),
                              ("gc_flowers_wild_b", 4, (0.8, 1.1)), ("gc_flowers_wild_c", 3, (0.8, 1.1))], 200, False),
    "tallgrass": ("fire_tallgrass", [("gc_grass_tall_a", 50, (0.85, 1.15)), ("gc_grass_tall_b", 30, (0.85, 1.15)),
                                     ("gc_grass_short_b", 12, (0.9, 1.2)), ("gc_grass_dry_a", 8, (0.9, 1.2))], 200, False),
    "forest": ("fire_forest_floor", [("gc_fern_a", 22, (0.8, 1.3)), ("gc_fern_b", 12, (0.8, 1.2)), ("gc_moss_mound_a", 12, (0.7, 1.4)),
                                     ("gc_moss_mound_b", 8, (0.7, 1.3)), ("gc_leaf_litter_a", 18, (0.8, 1.4)),
                                     ("gc_leaf_litter_b", 12, (0.8, 1.3)), ("gc_twigs_a", 8, (0.8, 1.2)),
                                     ("gc_mushrooms_a", 8, (0.8, 1.3))], 200, False),
    "river": ("fire_mud", [("gc_reeds_a", 30, (0.85, 1.2)), ("gc_reeds_b", 25, (0.85, 1.15)), ("gc_grass_short_a", 15, (0.8, 1.2)),
                           ("gc_grass_short_c", 10, (0.8, 1.2)), ("gc_lily_pads", 20, (0.8, 1.4))], 200, True),
    "bamboo": ("fire_forest_floor", [("gc_bamboo_shoots_a", 14, (0.7, 1.3)), ("gc_leaf_litter_a", 26, (0.8, 1.3)),
                                     ("gc_leaf_litter_b", 10, (0.8, 1.3)), ("gc_fern_b", 15, (0.8, 1.1)),
                                     ("gc_moss_mound_a", 8, (0.7, 1.2)), ("gc_twigs_a", 12, (0.8, 1.2)),
                                     ("gc_grass_short_c", 8, (0.8, 1.1))], 200, False),
}


def baked_mesh(name):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, name + ".glb"))
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.scene.frame_set(0)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    import bmesh
    bm = bmesh.new()
    mats = []
    shapes = {pb.custom_shape for a in new if a.type == 'ARMATURE' for pb in a.pose.bones if pb.custom_shape}
    for o in new:
        if o.type != 'MESH' or "-colonly" in o.name or "_lod1" in o.name or o in shapes or not o.data.materials:
            continue   # içe alıcının kemik şekli (Icosphere) sahnede değil
        ev = o.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(ev)
        me.transform(o.matrix_world)
        off = len(mats)
        for m in me.materials:
            mats.append(m)
        for p in me.polygons:
            p.material_index += off
        tmp = bpy.data.objects.new("_t", me)
        bm.from_mesh(me)
    out = bpy.data.meshes.new(name + "_baked")
    bm.to_mesh(out); bm.free()
    for m in mats:
        out.materials.append(vc_mat_for(m, out))
    for o in new:
        bpy.data.objects.remove(o, do_unlink=True)
    return out


def vc_mat_for(m, me):
    """içe alınan glTF malzemesi köşe rengini bağlamıyor -> asset ile aynı kurgu: köşe rengi x temel renk."""
    if not me.color_attributes or (m.use_nodes and any(n.type == 'TEX_IMAGE' for n in m.node_tree.nodes)):
        return m
    nm = "_vc_" + m.name
    if nm in bpy.data.materials:
        return bpy.data.materials[nm]
    n = bpy.data.materials.new(nm); n.use_nodes = True
    nt = n.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.95
    try:
        b.inputs["Specular IOR Level"].default_value = 0.15
    except Exception:
        pass
    va = nt.nodes.new("ShaderNodeVertexColor"); va.layer_name = me.color_attributes[0].name
    nt.links.new(va.outputs["Color"], b.inputs["Base Color"])
    n.use_backface_culling = False
    return n


def ground_mat(tex, rep):
    m = bpy.data.materials.new("_ground_" + tex); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.95
    try:
        b.inputs["Specular IOR Level"].default_value = 0.1
    except Exception:
        pass
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (rep, rep, 1)
    ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(os.path.join(GROUND, tex + ".png"))
    nt.links.new(tc.outputs["UV"], mp.inputs[0]); nt.links.new(mp.outputs[0], ti.inputs[0])
    nt.links.new(ti.outputs["Color"], b.inputs["Base Color"])
    npth = os.path.join(GROUND, tex + "_n.png")
    if os.path.exists(npth):
        im = bpy.data.images.load(npth); im.colorspace_settings.name = "Non-Color"
        tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = im
        nt.links.new(mp.outputs[0], tn.inputs[0])
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 0.6
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
    return m


def render_group(gname):
    tex, items, n, water = GROUPS[gname]
    K.reset()
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = 32
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.50, 0.68, 0.92, 1); bg.inputs[1].default_value = 1.0
    sd = bpy.data.lights.new("sun", 'SUN'); sd.energy = 3.6; sd.angle = math.radians(2)
    sd.color = (1.0, 0.97, 0.9)
    so = bpy.data.objects.new("sun", sd); sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(45), math.radians(8), math.radians(-30))
    meshes = {nm: baked_mesh(nm) for nm, _, _ in items}
    # zemin 10x10 (doku ~3,3 m döşeme)
    bpy.ops.mesh.primitive_plane_add(size=10, location=(0, 0, 0))
    gp = bpy.context.object; gp.data.materials.append(ground_mat(tex, 3.0))
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -0.01))   # çevre (boşluk görünmesin), örnek yok
    bpy.context.object.data.materials.append(ground_mat(tex, 18.0))
    if water:      # ön yarı su (nilüfer ve sazlık kıyısı); kıyı y = 0.5
        wm = K.mat("_water", (0.24, 0.42, 0.46), rough=0.5)
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -2.75, 0.02))
        wo = bpy.context.object; wo.scale = (10, 4.5, 1); wo.data.materials.append(wm)
    rnd = random.Random(7)
    tot = sum(wt for _, wt, _ in items)
    placed = []
    tries = 0
    while len(placed) < n and tries < 20000:
        tries += 1
        x = rnd.uniform(-4.8, 4.8); y = rnd.uniform(-4.8, 4.8)
        # kümeli dağılım: gürültü eşiği (açıklıklar kalır)
        dens = (noise.noise(V((x * 0.45, y * 0.45, 3.1))) + 1) / 2
        if rnd.random() > dens * 1.4:
            continue
        pick = rnd.uniform(0, tot); acc = 0
        for nm, wt, sr in items:
            acc += wt
            if acc >= pick:
                break
        if water:
            onw = y < -0.5          # su kameraya yakın yarıda, kıyı y = -0.5
            if nm == "gc_lily_pads" and (not onw or y > -1.0):
                continue
            if nm != "gc_lily_pads" and (onw and not (nm.startswith("gc_reeds") and y > -1.6)):
                continue
            if nm.startswith("gc_reeds") and y > 1.2:
                continue
        o = bpy.data.objects.new("i%d" % len(placed), meshes[nm])
        sc.collection.objects.link(o)
        s = rnd.uniform(*sr)
        o.location = (x, y, 0.02 if nm == "gc_lily_pads" else 0)
        o.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
        o.scale = (s, s, s)
        placed.append(nm)
    # ölçek figürü (uzun otta çömelen + ayakta)
    if gname in ("tallgrass", "river", "bamboo"):
        fm = K.mat("_figure", (0.85, 0.35, 0.2))
        bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=1.3, location=(0.6, -0.5, 0.65))
        bpy.context.object.data.materials.append(fm)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.17, location=(0.6, -0.5, 1.5))
        bpy.context.object.data.materials.append(fm)
    cd = bpy.data.cameras.new("c"); cd.lens = 28; cd.clip_start = 0.05
    co = bpy.data.objects.new("c", cd); sc.collection.objects.link(co)
    tall = gname in ("tallgrass", "river", "bamboo")
    co.location = V((0.0, -6.4, 3.0 if tall else 2.2))
    aim = V((0.0, 0.8, 0.0))
    co.rotation_euler = (aim - co.location).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.render.image_settings.file_format = "PNG"
    p = os.path.join(K.OUT_TMP, "gc_scatter_%s.png" % gname)
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    from collections import Counter
    print("SCATTER", p, len(placed), dict(Counter(placed)), flush=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    gs = list(GROUPS) if (not argv or argv == ["all"]) else argv
    for g in gs:
        render_group(g)
