"""Eldeki water_fall_m / _s modellerinden arazi tabani (kare cimen + havuz levhasi) ayiklanmis surum: kaya, su tutamlari, kopuk, kenar taslari kalir; havuz ve zemin sehrin kendi arazisi.  -> _tmp/sehir_yeni/model/yn_selale_{m,s}.glb"""
import bpy
K = 'D:/Naruto 3D Game/'
for a in 'ms':
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=K + f'godot/assets/world_bl/nature/water_fall_{a}.glb')
    for o in list(bpy.data.objects):
        if o.name.startswith(('pool_ground', 'pool_water', 'Icosphere')): bpy.data.objects.remove(o)
    bpy.ops.export_scene.gltf(filepath=K + f'_tmp/sehir_yeni/model/yn_selale_{a}.glb', export_format='GLB', export_yup=True); print('AYIKLANDI', a, len(bpy.data.objects))
