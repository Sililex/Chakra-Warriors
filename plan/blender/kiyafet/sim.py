"""Kumaş benzetimi: blender -b -t 2 --python sim.py -- giris.npz cikis.npz
giris: govde_v, govde_f (çarpışma), adlar, <ad>_v/_f/_pin (0..1), <ad>_par = json {buyu, kare, kutle, egil, ger, surt, mes, yer, kendi, basinc}"""
import bpy, sys, json
import numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; S = np.load(a[0], allow_pickle=True); out = {}
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
P3 = lambda v: np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)


def ag(ad, v, f):
    me = bpy.data.meshes.new(ad); me.from_pydata(P3(v).tolist(), [], f.tolist()); o = bpy.data.objects.new(ad, me); sc.collection.objects.link(o); return o


for ad in S["adlar"]:
    ad = str(ad); p = json.loads(str(S[ad + "_par"])); eski = [o for o in bpy.data.objects]
    for o in eski: bpy.data.objects.remove(o, do_unlink=True)
    gk = "govde"
    if ad + "_carp_v" in S: b = ag("b", S[ad + "_carp_v"], S[ad + "_carp_f"])
    else: b = ag("b", S["govde_v"], S["govde_f"])
    m = b.modifiers.new("c", "COLLISION"); b.collision.thickness_outer = p.get("mes", 0.004); b.collision.thickness_inner = 0.02; b.collision.cloth_friction = p.get("surt", 8); b.collision.use_culling = True; b.collision.damping = 0.6
    o = ag(ad, S[ad + "_v"], S[ad + "_f"]); g = o.vertex_groups.new(name="pin"); pin = S[ad + "_pin"]
    for i in np.nonzero(pin > 0.001)[0]: g.add([int(i)], float(pin[i]), 'REPLACE')
    m = o.modifiers.new("k", "CLOTH"); s = m.settings; c = m.collision_settings; s.quality = p.get("kalite", 6); s.mass = p.get("kutle", 0.25); s.vertex_group_mass = "pin"; s.pin_stiffness = 1.0
    s.tension_stiffness = s.compression_stiffness = p.get("ger", 25); s.shear_stiffness = p.get("kay", 8); s.bending_stiffness = p.get("egil", 0.4); s.tension_damping = s.compression_damping = 8; s.shear_damping = 6; s.bending_damping = 0.6; s.air_damping = p.get("hava", 2.0)
    if "gb" in p and ad + "_buyu" in S:                                                                   # köşe başına büyüme: 1 → gb
        g2 = o.vertex_groups.new(name="buy"); bw = S[ad + "_buyu"]
        for i in np.nonzero(bw > 0.001)[0]: g2.add([int(i)], float(bw[i]), 'REPLACE')
        s.vertex_group_shrink = "buy"; s.shrink_min = 0.0; s.shrink_max = -p["gb"]
    else: s.shrink_min = -p.get("buyu", 0.05)
    if ad + "_rest" in S:                                                                                # dinlenme biçimi: yönlü kumaş fazlası
        o.shape_key_add(name="Basis"); k2 = o.shape_key_add(name="rest"); k2.data.foreach_set("co", P3(S[ad + "_rest"]).astype(np.float32).ravel()); k2.value = 0.0; s.rest_shape_key = k2
    s.effector_weights.gravity = p.get("yer", 1.0)
    if p.get("basinc"): s.use_pressure = True; s.uniform_pressure_force = p["basinc"]
    c.collision_quality = p.get("cq", 3); c.distance_min = p.get("mes", 0.004); c.use_self_collision = bool(p.get("kendi", 0)); c.self_distance_min = 0.004
    n = p.get("kare", 40); m.point_cache.frame_start = 1; m.point_cache.frame_end = n; sc.frame_start = 1; sc.frame_end = n
    for k in range(1, n + 1): sc.frame_set(k)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; v = np.empty(len(e.vertices) * 3); e.vertices.foreach_get("co", v); v = v.reshape(-1, 3); out[ad] = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)
    print("SIM", ad, len(v), "yer degisim", np.linalg.norm(out[ad] - S[ad + "_v"], axis=1).max().round(4), flush=True)
np.savez(a[1], **out); print("SIM_OK")
