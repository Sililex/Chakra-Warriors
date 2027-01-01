import sys, os, json; sys.path.insert(0, os.path.dirname(__file__))
from fxtek import *
a = sys.argv[sys.argv.index("--") + 1:]; ids = list(TEK) if a[0] == "hepsi" else a[0].split(","); G_ = os.path.join(OUT, "glb"); RD = os.path.join(OUT, "render"); P_ = []; son = {}
for n, i in enumerate(ids):
    R_.seed(i); parts = TEK[i][1](); son[i] = {"ad": TEK[i][0], "parca": {}}
    for ad, f in parts.items():
        sc = scene(); sc.render.fps = 30; j = list(TEK).index(i); set_palette(*[((.2, .44, .7), (.98, .74, .28)), ((.62, .16, .3), (.95, .85, .6)), ((.3, .62, .35), (.95, .8, .4)), ((.5, .3, .8), (.6, .95, .9))][j % 4]); eo = f.obj(); T = max(k[-1][0] for *_, k in f.n); son[i]["parca"][ad] = {"ucgen": f.tris(), "dugum": len(eo), "sure": round(T, 2)}
        for o in eo: outline(o, .008)
        yer = any(p.name.startswith("yer") for p, *_ in f.n)
        if yer:
            zm = P("zemin"); zm.box((0, -.02, 2), (30, .04, 30), PLAKA); zo = zm.obj(); gm = bpy.data.materials.new("z"); gm.use_nodes = True; nt = gm.node_tree; nt.nodes.clear(); em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (.2, .27, .12, 1); ou = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], ou.inputs[0]); zo.data.materials.clear(); zo.data.materials.append(gm)
        # görünür kapsam: en büyük kutu
        mx = 0
        for fr in range(0, round(T * 30) + 1, 3):
            sc.frame_set(fr); bpy.context.view_layer.update()
            for o in eo:
                if o.scale.x > .05: mx = max(mx, max((o.matrix_world @ V(c)).length for c in o.bound_box))
        sz = min(9.5, mx * 1.75) if i != "yuva_1" else 9.5; tg = (0, .15 * sz, 0) if yer else ((0, .9, 0) if i in ("susanoo", "amaterasu_entenka") or ad == "vur" else (0, 0, 0)); tg = (0, .5, 4) if i == "yuva_1" else tg
        for u in ((.12, .3, .7) if i == "susanoo_dan" else (.12, .3, .55)) if ad != "ucan" else (.4,): sc.frame_set(max(1, round(T * u * 30))); q = os.path.join(RD, "_t%d%s%d.png" % (n, ad, u * 100)); shot(q, tg, sz, 38, 22 if yer else 14, (420, 380)); P_.append((n, q))
        sc.frame_end = round(T * 30) + 1; sc.name = "oynat"
        if yer: bpy.data.objects.remove(zo)
        for o in bpy.data.objects: o.select_set(False)
        for o in eo:
            for m in list(o.modifiers): o.modifiers.remove(m)
            while len(o.data.materials) > 1: o.data.materials.pop()
            o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=os.path.join(G_, "tek_%s_%s.glb" % (i, ad)), use_selection=True, export_yup=True, export_animation_mode="SCENE", export_materials="PLACEHOLDER", export_optimize_animation_size=False)
    print("TEK", i, son[i])
W, H = 420, 380; import numpy as np; rows = []   # teknik başına bir satır
for n in range(len(ids)):
    qs = [q for m, q in P_ if m == n]; rows += qs + [None] * (7 - len(qs))
bos = os.path.join(RD, "_bos.png"); im = bpy.data.images.new("b", W, H); im.pixels.foreach_set(np.ones(W * H * 4, np.float32)); im.filepath_raw = bos; im.file_format = "PNG"; im.save()
for s_ in range(0, len(ids), 7): sheet([q or bos for q in rows[s_ * 7:(s_ + 7) * 7]], os.path.join(RD, "teknik_%d.jpg" % (s_ // 7 + 1) if a[0] == "hepsi" else "teknik_deneme_%d.jpg" % (s_ // 7 + 1)), 7)
for _, q in P_: os.remove(q)
os.remove(bos)
if a[0] == "hepsi": json.dump(son, open(os.path.join(G_, "teknikler.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
