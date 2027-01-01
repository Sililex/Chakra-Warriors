"""Buhar: katı, kıvrılan üç dil (yarı saydam duman ve top top puf yok). Dil başına yassı boru; kıvrılma, yükselen kesik ve incelme shaders/sokak_buhar.gdshader içinde.
UV2.x = dilin sırası, UV.y = boy (0 alt, 1 uç)"""
import bpy, math, os
bpy.ops.wm.read_factory_settings(use_empty=True); v, f, uv, u2 = [], [], [], []; N, K = 26, 7
for d in range(3):
    n0 = len(v)
    for i in range(N + 1):
        h = i / N; r = .042 * (math.sin(math.pi * (h * .97 + .015)) ** .8) + .0008
        for k in range(K): a = k * 2 * math.pi / K; v.append((r * math.cos(a), r * .8 * math.sin(a), h * 1.25)); uv.append((k / K, h)); u2.append(d / 3 + .1)
    f += [(n0 + i * K + k, n0 + i * K + (k + 1) % K, n0 + (i + 1) * K + (k + 1) % K, n0 + (i + 1) * K + k) for i in range(N) for k in range(K)]
me = bpy.data.meshes.new('yakin'); me.from_pydata(v, [], f); [me.uv_layers.new(name=a) for a in ('UVMap', 'UV2')]
for p in me.polygons:
    p.use_smooth = True
    for l in p.loop_indices: q = me.loops[l].vertex_index; me.uv_layers['UVMap'].data[l].uv = (.5, 1 - uv[q][1]); me.uv_layers['UV2'].data[l].uv = (u2[q], .5)      # glTF V'yi çevirir: oyunda UV.y = boy
o = bpy.data.objects.new('yakin', me); bpy.context.scene.collection.objects.link(o); m = bpy.data.materials.new('sk_buhar'); me.materials.append(m); o.select_set(True)
D = 'D:/Naruto 3D Game/godot/assets/world_bl/sokak/ortak/'; bpy.ops.export_scene.gltf(filepath=D + 'sk_buhar.glb', export_format='GLB', use_selection=True, export_yup=True, export_animations=False); print('BUHAR_OK', len(f) * 2)
