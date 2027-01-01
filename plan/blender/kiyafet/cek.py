"""Hazır pozlanmış ağları (sahne npz) anime ışığıyla çizer. blender -b -t 2 --python cek.py -- sahne.npz cikti_oneki en boy ad:az,el,merkezx,merkezy,merkezz,yukseklik ..."""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; S = np.load(a[0], allow_pickle=True); onek = a[1]; EN, BOY = int(a[2]), int(a[3]); GOR = a[4:]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
P3 = lambda v: np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)
lin = lambda x: np.where(x <= 0.04045, x / 12.92, ((np.maximum(x, 0) + 0.055) / 1.055) ** 2.4)


def toon(ad, tur, doku=None, isik=None):
    """tur: kumas (köşe rengi, parlaklık C2), ten / goz (doku), cizgi"""
    m = bpy.data.materials.new(ad); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); n = nt.nodes.new; L = nt.links.new; o = n("ShaderNodeOutputMaterial")
    if tur == "cizgi":
        e = n("ShaderNodeEmission"); vc = n("ShaderNodeVertexColor"); vc.layer_name = "C"; L(vc.outputs[0], e.inputs[0]); L(e.outputs[0], o.inputs[0]); m.use_backface_culling = True; m.use_backface_culling_shadow = True; return m
    d = n("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = (1, 1, 1, 1); s = n("ShaderNodeShaderToRGB"); L(d.outputs[0], s.inputs[0])
    r = n("ShaderNodeValToRGB"); e = r.color_ramp.elements; g, o1, is_ = ((0.40, 0.36, 0.40, 1), (0.74, 0.69, 0.64, 1), (1.0, 0.955, 0.84, 1)) if tur == "kumas" else ((0.64, 0.46, 0.42, 1), (0.90, 0.78, 0.68, 1), (1.0, 0.93, 0.80, 1))          # oyunun öğle güneşi: ılık
    e[0].position = 0.09; e[0].color = g; e[1].position = 0.15; e[1].color = o1
    for p, c in ((0.42, o1), (0.50, is_)): q = e.new(p); q.color = c
    L(s.outputs[0], r.inputs[0]); mu = n("ShaderNodeMixRGB"); mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1; L(r.outputs[0], mu.inputs[1]); son = mu.outputs[0]
    if tur != "goz":                                                                                      # oyunun ölçülen güneş rengi (kumaş / ten ayrı ölçüldü); köşe renkleri değişmez
        gt = n("ShaderNodeMixRGB"); gt.blend_type = 'MULTIPLY'; gt.inputs[0].default_value = 1; gt.inputs[2].default_value = (*(isik or ((1.53, 1.14, .80) if tur == "kumas" else (1.12, .89, .52))), 1); L(son, gt.inputs[1]); son = gt.outputs[0]
    if tur == "kumas":
        vc = n("ShaderNodeVertexColor"); vc.layer_name = "C"
        if doku:
            t = n("ShaderNodeTexImage"); t.image = bpy.data.images.load(doku, check_existing=True); uv = n("ShaderNodeUVMap"); uv.uv_map = "U"; L(uv.outputs[0], t.inputs[0]); k = n("ShaderNodeMixRGB"); k.blend_type = 'MULTIPLY'; k.inputs[0].default_value = 1; L(vc.outputs[0], k.inputs[1]); L(t.outputs[0], k.inputs[2]); L(k.outputs[0], mu.inputs[2])
        else: L(vc.outputs[0], mu.inputs[2])
        # metal / cila parıltısı: köşe alfası kadar, keskin kenarlı tek bant
        gl = n("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.38; s2 = n("ShaderNodeShaderToRGB"); L(gl.outputs[0], s2.inputs[0]); r2 = n("ShaderNodeValToRGB"); r2.color_ramp.elements[0].position = 0.55; r2.color_ramp.elements[1].position = 0.70; L(s2.outputs[0], r2.inputs[0])
        ml = n("ShaderNodeMath"); ml.operation = 'MULTIPLY'; L(r2.outputs[0], ml.inputs[0]); L(vc.outputs[1], ml.inputs[1]); ad_ = n("ShaderNodeMixRGB"); ad_.blend_type = 'SCREEN'; L(ml.outputs[0], ad_.inputs[0]); L(son, ad_.inputs[1]); ad_.inputs[2].default_value = (0.75, 0.74, 0.70, 1); son = ad_.outputs[0]
        # ince kenar ışığı
        lw = n("ShaderNodeLayerWeight"); lw.inputs[0].default_value = 0.28; rr = n("ShaderNodeValToRGB"); rr.color_ramp.elements[0].position = 0.62; rr.color_ramp.elements[1].position = 0.80; rr.color_ramp.elements[1].color = (0.16, 0.16, 0.16, 1); L(lw.outputs[1], rr.inputs[0]); a2 = n("ShaderNodeMixRGB"); a2.blend_type = 'SCREEN'; a2.inputs[0].default_value = 0.6; L(son, a2.inputs[1]); L(rr.outputs[0], a2.inputs[2]); son = a2.outputs[0]
        em = n("ShaderNodeEmission"); L(son, em.inputs[0]); L(em.outputs[0], o.inputs[0]); m.use_backface_culling = True; return m
    t = n("ShaderNodeTexImage"); t.image = bpy.data.images.load(doku, check_existing=True); uv = n("ShaderNodeUVMap"); uv.uv_map = "U"; L(uv.outputs[0], t.inputs[0]); L(t.outputs[0], mu.inputs[2])
    if tur == "goz" and isik: gt = n("ShaderNodeMixRGB"); gt.blend_type = 'MULTIPLY'; gt.inputs[0].default_value = 1; gt.inputs[2].default_value = (*isik, 1); L(t.outputs[0], gt.inputs[1]); son = gt.outputs[0]
    elif tur == "goz": son = t.outputs[0]
    em = n("ShaderNodeEmission"); L(son, em.inputs[0])
    if tur in ("goz", "saydam"):
        if tur == "saydam": pass
        tr = n("ShaderNodeBsdfTransparent"); mx = n("ShaderNodeMixShader"); L(t.outputs[1], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0]); m.surface_render_method = 'BLENDED'
    else: L(em.outputs[0], o.inputs[0])
    m.use_backface_culling = tur != "goz"; return m


for ad in S["adlar"]:
    ad = str(ad); v, f = P3(S[ad + "_v"]), S[ad + "_f"]; me = bpy.data.meshes.new(ad); me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel()); me.loops.add(len(f) * 3); me.loops.foreach_set("vertex_index", f.ravel().astype(np.int32)); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, len(f) * 3, 3)); me.update(calc_edges=True)
    me.polygons.foreach_set("use_smooth", [True] * len(f)); li = f.ravel(); tur = str(S[ad + "_tur"])
    if ad + "_uv" in S: u = S[ad + "_uv"][li].copy(); u[:, 1] = 1 - u[:, 1]; me.uv_layers.new(name="U").data.foreach_set("uv", u.ravel())
    if ad + "_c" in S:
        c = S[ad + "_c"]; c = np.c_[lin(c[:, :3]), c[:, 3] if c.shape[1] > 3 else np.zeros(len(c))]; me.color_attributes.new("C", "FLOAT_COLOR", "CORNER").data.foreach_set("color", c[li].astype(np.float32).ravel())
    if ad + "_n" in S: me.normals_split_custom_set_from_vertices(P3(S[ad + "_n"]))
    dk = str(S[ad + "_doku"]) if ad + "_doku" in S else None; me.materials.append(toon(ad, tur, dk, tuple(float(x) for x in S[ad + "_isik"]) if ad + "_isik" in S else None)); ob = bpy.data.objects.new(ad, me); sc.collection.objects.link(ob)
    if tur in ("cizgi", "goz"): ob.visible_shadow = False

sc.render.engine = "BLENDER_EEVEE_NEXT"; sc.eevee.taa_render_samples = 24; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = EN, BOY
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; lp = w.node_tree.nodes.new("ShaderNodeLightPath"); mx = w.node_tree.nodes.new("ShaderNodeMixRGB"); mx.inputs[1].default_value = (0.05, 0.05, 0.05, 1); mx.inputs[2].default_value = (0.224, 0.342, 0.381, 1); w.node_tree.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); w.node_tree.links.new(mx.outputs[0], bg.inputs[0])
g = bpy.data.objects.new("g", bpy.data.lights.new("g", 'SUN')); g.data.energy = 3.0; g.data.angle = 0.035; sc.collection.objects.link(g)
cd = bpy.data.cameras.new("k"); cd.type = 'ORTHO'; k = bpy.data.objects.new("k", cd); sc.collection.objects.link(k); sc.camera = k
q3 = lambda p: Vector((p[0], -p[2], p[1]))
for q in GOR:
    ad, d = q.split(":"); az, el, cx, cy, cz, yk = (float(x) for x in d.split(",")); az, el = math.radians(az), math.radians(el); c = (cx, cy, cz)
    r = (math.sin(az) * math.cos(el), math.sin(el), math.cos(az) * math.cos(el)); cd.ortho_scale = yk if BOY >= EN else yk * EN / BOY; k.location = q3([c[i] + r[i] * 5 for i in range(3)]); k.rotation_euler = (q3(c) - k.location).to_track_quat('-Z', 'Y').to_euler()
    ya = az - math.radians(40); g.rotation_euler = (-q3((math.sin(ya) * 0.80, 0.78, math.cos(ya) * 0.80))).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = "%s_%s.png" % (onek, ad); bpy.ops.render.render(write_still=True)
print("CEK_OK")
