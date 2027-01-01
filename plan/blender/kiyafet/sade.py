"""Ağ sadeleştirme: blender -b --python sade.py -- giris.npz cikis.npz ; adlar, <ad>_v/_f/_hedef (köşe)"""
import bpy, sys
import numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; S = np.load(a[0], allow_pickle=True); out = {}
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
for ad in S["adlar"]:
    ad = str(ad); v, f = S[ad + "_v"], S[ad + "_f"]; h = int(S[ad + "_hedef"]); me = bpy.data.meshes.new(ad); me.from_pydata((v * 100).tolist(), [], f.tolist()); o = bpy.data.objects.new(ad, me); sc.collection.objects.link(o)
    m = o.modifiers.new("d", "DECIMATE"); m.ratio = min(1.0, h / len(v)); m.use_collapse_triangulate = True
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; e.calc_loop_triangles(); q = np.empty(len(e.vertices) * 3); e.vertices.foreach_get("co", q); t = np.empty(len(e.loop_triangles) * 3, np.int32); e.loop_triangles.foreach_get("vertices", t)
    out[ad + "_v"] = q.reshape(-1, 3) / 100; out[ad + "_f"] = t.reshape(-1, 3); bpy.data.objects.remove(o, do_unlink=True)
np.savez(a[1], **out); print("SADE_OK", len(S["adlar"]))
