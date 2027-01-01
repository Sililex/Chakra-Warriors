"""Önizleme için baş: yüz ağını da çıkarır (ölçüye karışmaz)."""
import bpy, os, numpy as np
ROOT = r"D:\Naruto 3D Game"; OUT = os.path.join(ROOT, "_tmp", "sirt", "bl")
for g, fn in (("m", "masc_vroid"), ("f", "fem_vroid")):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, "godot", "assets", "vrm", fn + ".glb"))
    o = next(o for o in bpy.data.objects if o.type == 'MESH' and o.name.lower().startswith("face"))
    me = o.data; me.calc_loop_triangles()
    v = np.array([(lambda p: (-p.x, p.z, p.y))(o.matrix_world @ q.co) for q in me.vertices])
    sec = lambda *k: np.array([t.vertices[:] for t in me.loop_triangles if any(x in me.materials[t.material_index].name for x in k)])
    f, fb, fi = sec("Face_00_SKIN"), sec("EyeWhite"), sec("EyeIris")
    np.savez(os.path.join(OUT, "yuz_%s.npz" % g), v=v, f=f, fb=fb, fi=fi); print("YUZ", g, len(f), len(fb), len(fi))
