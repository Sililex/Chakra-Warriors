"""Oyunun ölçü aldığı gövdeyi (assets/vrm/masc_vroid.glb, fem_vroid.glb) Godot model uzayında (+Z ön, -Z sırt, +X sol) çıkarır.
Sırt eşyaları bu gövdeye oturtulur; oyun yeni bedene kendisi ölçekler (proto_body._bk_refit).
Çıktı: _tmp/sirt/bl/govde_m.npz, govde_f.npz (v köşe, f üçgen, kemik adı -> konum)."""
import bpy, os, sys, json
import numpy as np
ROOT = r"D:\Naruto 3D Game"
OUT = os.path.join(ROOT, "_tmp", "sirt", "bl")
os.makedirs(OUT, exist_ok=True)
for g, fn in (("m", "masc_vroid"), ("f", "fem_vroid")):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, "godot", "assets", "vrm", fn + ".glb"))
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    b2g = lambda p: (p.x, p.z, -p.y)
    bones = {}
    for b in arm.data.bones:
        bones[b.name] = b2g(arm.matrix_world @ b.head_local)
    print(g, "MESH", [(o.name, len(o.data.vertices)) for o in bpy.data.objects if o.type == 'MESH'])
    body = next(o for o in bpy.data.objects if o.type == 'MESH' and o.name.lower().startswith("body"))
    me = body.data
    me.calc_loop_triangles()
    v = np.array([b2g(body.matrix_world @ q.co) for q in me.vertices])
    f = np.array([t.vertices[:] for t in me.loop_triangles])
    nr = np.zeros_like(v); cn = me.corner_normals
    for lp in me.loops:
        nr[lp.vertex_index] += b2g(cn[lp.index].vector)
    nr /= np.linalg.norm(nr, axis=1, keepdims=True) + 1e-9
    np.savez(os.path.join(OUT, "govde_%s.npz" % g), v=v, f=f, n=nr)
    json.dump(bones, open(os.path.join(OUT, "kemik_%s.json" % g), "w"))
    print(g, "aabb", v.min(0).round(3), v.max(0).round(3))
    for n in ("J_Bip_C_Hips", "J_Bip_C_Spine", "J_Bip_C_Chest", "J_Bip_C_UpperChest", "J_Bip_C_Neck", "J_Bip_C_Head", "J_Bip_L_UpperArm", "J_Bip_L_Foot", "J_Bip_L_ToeBase"):
        print(g, n, [round(c, 3) for c in bones.get(n, (0, 0, 0))])
