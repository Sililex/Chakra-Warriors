import bpy, sys
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=r"D:\Naruto 3D Game\godot\assets\vrm\masc_vroid.glb")
for o in bpy.data.objects:
    if o.type == 'ARMATURE':
        print("ARM", o.name, len(o.data.bones), tuple(round(v,3) for v in o.dimensions))
        for b in o.data.bones:
            if "J_Sec" in b.name: continue
            print("B", b.name, b.parent.name if b.parent else "-", tuple(round(v,3) for v in b.head_local), tuple(round(v,3) for v in b.tail_local))
