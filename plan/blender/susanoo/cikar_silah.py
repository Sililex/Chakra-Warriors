"""cikar_silah.py <silah,..>: klip glb + silah glb (kurulma canlandırmalı) + vuruş efekti glb + denetim görüntüsü"""
import sys, os, json, subprocess; sys.path.insert(0, os.path.dirname(__file__))
from anim import *; from fxvur import *; import klipler; from zirh2 import zirh; from yuz import yuz
a = sys.argv[sys.argv.index("--") + 1:]; G_ = os.path.join(OUT, "glb"); RD = os.path.join(OUT, "render"); cizim = "cizimsiz" not in a
def glb(objs, path, mode):
    for o in bpy.data.objects: o.select_set(False)
    for o in objs:
        for m in list(o.modifiers):
            if m.type != "ARMATURE": o.modifiers.remove(m)
        if o.type == "MESH":
            while len(o.data.materials) > 1: o.data.materials.pop()
        o.hide_render = False; o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_yup=True, export_animations=mode is not None, **({"export_animation_mode": mode} if mode else {}), export_materials="PLACEHOLDER", export_skins=True, export_def_bones=False, export_force_sampling=mode == "ACTIONS", export_optimize_animation_size=False, export_nla_strips=False if mode == "ACTIONS" else True)
def sil_glb(ad, tar, fn):
    scene(); bpy.context.scene.render.fps = 30; O = []
    for p, (t0, d, sh) in fn():
        p.name = "Silah_" + p.name; o = p.obj(); o.rotation_mode = "QUATERNION"; O.append(o)
        for t, k in ((0, 0), (t0, 0), (t0 + d * .75, 1.08), (t0 + d, 1)):
            f = t * 30
            if sh[0] == "don": o.rotation_quaternion = Quaternion((1, 0, 0), math.radians(sh[1] * (1 - min(k, 1.05)))); 
            else: v = V(sh) * (1 - k); o.location = (v.x, -v.z, v.y)
            o.scale = (max(.001, k),) * 3
            for c in ("location", "rotation_quaternion", "scale"): o.keyframe_insert(c, frame=f)
        for fc in o.animation_data.action.fcurves:
            for q in fc.keyframe_points: q.interpolation = "LINEAR"
    bpy.context.scene.frame_end = 24; bpy.context.scene.name = "kur"; glb(O, os.path.join(G_, "silah_%s_%s.glb" % (ad, tar)), "SCENE")
for ad in a[0].split(","):
    Ks, sil, sol = klipler.set_(ad)
    for tar, fn in (("sag", sil), ("sol", sol)):
        if fn: sil_glb(ad, tar, fn)
    sc = scene(); sc.render.fps = 30; set_palette((.2, .44, .7), (.98, .74, .28)); arm = armature_silah(); vk = P("vekil")
    for b in J: q = jp(b); vk.bone = b; vk._add([q, q + V((.001, 0, 0)), q + V((0, .001, 0))], [[0, 1, 2]], 0)
    vo = vk.obj(arm=arm); vo.hide_render = True; ls = []; son = []
    for K in Ks: L = bake(arm, K); ls.append((K, L, olc(K, L)))
    acts = [bpy.data.actions[K.ad] for K, *_ in ls]
    for x in list(bpy.data.actions):
        if x not in acts: bpy.data.actions.remove(x)
    glb([arm, vo], os.path.join(G_, "klip_%s.glb" % ad), "ACTIONS")
    B = [q.obj(arm=arm) for q in (govde(), alt(), *zirh(klipler.ZR[ad])[:2], *yuz(klipler.YZ[ad])[:2])]
    def tak(parts, bone):
        out = []
        for q in parts: q = q[0]; q.b = [bone] * len(q.v); o_ = jp(J[bone][0]) + OFF[bone]; q.v = [(x + o_.x, y + o_.y, z + o_.z) for x, y, z in q.v]; out.append(q.obj(arm=arm))
        return out
    if sil: B += tak(sil(), "SilahSag")
    if sol: B += tak(sol(), "SilahSol")
    if ad == "iskelet": [setattr(o, "hide_render", True) for o in B[1:4]]
    for o in B: outline(o, .004)
    zm = P("zemin"); zm.box((0, -.02, 2), (14, .04, 14), PLAKA); zo = zm.obj(); gm = bpy.data.materials.new("z"); gm.use_nodes = True; nt = gm.node_tree; nt.nodes.clear(); em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (.2, .27, .12, 1); ou = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], ou.inputs[0]); zo.data.materials.clear(); zo.data.materials.append(gm); P_ = []
    for K, L, d in ls:
        arm.animation_data.action = bpy.data.actions[K.ad]; f = vurus_fx(K, L, d); eo = f.obj(); d["fx_ucgen"] = f.tris(); d["fx_dugum"] = len(eo); son.append(d); T = max(k[-1][0] for *_, k in f.n)
        if cizim:
            for o in eo: outline(o, .006)
            h = round(d["vurus"] * 30)
            for fr, yw, pt_, sz, tg in ((h + 1, 50, 14, 4.6, (0, 1.0, 1.2)), (h + 14, 50, 26, 6.2, (0, .5, 2.2))): sc.frame_set(fr); q = os.path.join(RD, "_x%s%d.png" % (K.ad, fr)); shot(q, tg, sz, yw, pt_, (760, 560)); P_.append(q)
        if "video" in a:
            os.makedirs(os.path.join(OUT, "video"), exist_ok=True); NF = round(d["sure"] * 30)
            for o in eo:
                if not cizim: outline(o, .006)
            for fr in range(NF + 1): sc.frame_set(fr); shot(os.path.join(RD, "_v%03d.jpg.png" % fr), (0, .85, .8), 4.6, 58, 14, (640, 480))
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i", os.path.join(RD, "_v%03d.jpg.png"), "-crf", "20", "-pix_fmt", "yuv420p", os.path.join(OUT, "video", K.ad + ".mp4")]); [os.remove(os.path.join(RD, "_v%03d.jpg.png" % fr)) for fr in range(NF + 1)]
        sc.frame_end = round(T * 30) + 1; sc.name = "oynat"; ar = arm.animation_data.action; arm.animation_data.action = None; glb(eo, os.path.join(G_, "fx_%s.glb" % K.ad), "SCENE")
        for o in eo: bpy.data.objects.remove(o)
    if P_: sheet(P_, os.path.join(RD, "vurus_%s.jpg" % ad), 4); [os.remove(q) for q in P_]
    json.dump(son, open(os.path.join(G_, "klip_%s.json" % ad), "w", encoding="utf8"), ensure_ascii=False, indent=1); print("OK", ad, [(d["ad"], d["fx_ucgen"], d["fx_dugum"], d["bilek"]) for d in son])
