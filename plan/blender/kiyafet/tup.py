"""Toplu hattın Blender adımı (kol / paça tüpleri): kumaş benzetimi + yumuşatma + sadeleştirme.
blender -b -t 2 --python tup.py -- giris.npz cikis.npz
giris: govde_v, govde_f, adlar, <ad>_v/_f/_pin/_rest/_kor (0..1 desen kenarı: sadeleşmez)/_par json {buyu, kare, egil, ger, hedef}
cikis: <ad>_s (benzetilmiş ince ağ, aynı sıra), <ad>_v, <ad>_f (sade ağ)"""
import bpy, sys, json
import numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; S = np.load(a[0], allow_pickle=True); out = {}
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
P3 = lambda v: np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)


def ag(ad, v, f):
    me = bpy.data.meshes.new(ad); me.from_pydata(v.tolist(), [], f.tolist()); o = bpy.data.objects.new(ad, me); sc.collection.objects.link(o); return o


def al(me): v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); return v.reshape(-1, 3)


def duzle(v, f, tur=2):
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); k = np.sort(e, 1); u, c = np.unique(k, axis=0, return_counts=True); bd = np.unique(u[c == 1]); u = np.concatenate([u, u[:, ::-1]]); d = np.bincount(u[:, 0], minlength=len(v)).astype(float); d[d == 0] = 1
    for _ in range(tur):
        for l in (.5, -.53):
            t = np.zeros_like(v); np.add.at(t, u[:, 0], v[u[:, 1]]); t = t / d[:, None] - v; t[bd] = 0; v = v + l * t
    return v


for ad in S["adlar"]:
    ad = str(ad); p = json.loads(str(S[ad + "_par"])); f = S[ad + "_f"]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    b = ag("b", P3(S["govde_v"]), S["govde_f"]); b.modifiers.new("c", "COLLISION"); c = b.collision; c.thickness_outer = .004; c.thickness_inner = .02; c.cloth_friction = 8; c.use_culling = True; c.damping = .6
    o = ag(ad, P3(S[ad + "_v"]), f); g = o.vertex_groups.new(name="pin"); pin = S[ad + "_pin"]
    for i in np.nonzero(pin > .001)[0]: g.add([int(i)], float(pin[i]), 'REPLACE')
    m = o.modifiers.new("k", "CLOTH"); s = m.settings; q = m.collision_settings; s.quality = 5; s.mass = .25; s.vertex_group_mass = "pin"; s.pin_stiffness = 1.0
    s.tension_stiffness = s.compression_stiffness = p["ger"]; s.shear_stiffness = 8; s.bending_stiffness = p["egil"]; s.tension_damping = s.compression_damping = 8; s.shear_damping = 6; s.bending_damping = .6; s.air_damping = 2.0; s.shrink_min = -p["buyu"]
    o.shape_key_add(name="Basis"); k2 = o.shape_key_add(name="rest"); k2.data.foreach_set("co", P3(S[ad + "_rest"]).astype(np.float32).ravel()); k2.value = 0.0; s.rest_shape_key = k2
    q.collision_quality = 3; q.distance_min = .004; q.use_self_collision = False; n = p["kare"]; m.point_cache.frame_start = 1; m.point_cache.frame_end = n; sc.frame_start = 1; sc.frame_end = n
    for k in range(1, n + 1): sc.frame_set(k)
    v = al(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data)
    if len(S[ad + "_ic"]):                                                       # içe kıvrılan astar dış yüzle birlikte gider (kendi başına benzetilince dış yüzü deliyordu)
        v0 = P3(S[ad + "_v"]); I, J, W = S[ad + "_ic"], S[ad + "_icj"], S[ad + "_icw"]; v[I] = v0[I] + ((v - v0)[J] * W[..., None]).sum(1)
    v = duzle(v, f, 2); out[ad + "_s"] = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1); bpy.data.objects.remove(o, do_unlink=True)
    o = ag("d", v * 100, f); g = o.vertex_groups.new(name="kor"); kor = S[ad + "_kor"]
    for i in range(len(v)): g.add([i], float(1 - kor[i]), 'REPLACE')
    m = o.modifiers.new("d", "DECIMATE"); m.ratio = min(1.0, p["hedef"] / len(v)); m.use_collapse_triangulate = True; m.vertex_group = "kor"; m.vertex_group_factor = 1.0
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; e.calc_loop_triangles(); t = np.empty(len(e.loop_triangles) * 3, np.int32); e.loop_triangles.foreach_get("vertices", t); v = al(e) / 100
    out[ad + "_v"] = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1); out[ad + "_f"] = t.reshape(-1, 3); print("SIM", ad, len(S[ad + "_v"]), "->", len(v), flush=True)
np.savez(a[1], **out); print("SIM_OK")
