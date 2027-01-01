"""Konoha yol bordür taşları (örnek sokak onaylı 2026-12-15: refs/konoha_stil/kullanici_ref_1.jpg).
6 farklı taş: düzensiz boy / en / yükseklik, köşesi pahlı-yuvarlak, üst yüzü hafif eğri; yosun dipte.
Godot'ta yol kenarı boyunca MultiMesh ile dizilir (test_konoha_bl _kerbs). Uzun eksen X, en Z (Godot), orijin = zemin
hizası (taşın %35'i gömülü kalır). Düşük üçgen (çok sayıda dizilir).
Kullanım: blender -b --python konoha_kerb_kit.py
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bpy, bmesh
import numpy as np
import asset_kit as K
import konoha_street_sample as SS

OUT = os.path.join(K.ROOT_DIR, "godot", "assets", "world_bl", "konoha", "konoha_kerb_stones.glb")


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rnd = random.Random(31)
    tex = SS._save("kerb_stone", SS.stone_tex(256))
    m = SS.img_mat("M_kerb_stone", tex, rough=1.0, spec=0.05)   # mat boyalı (anime tarzı, yansımasız)
    root = bpy.data.objects.new("konoha_kerb_stones", None); bpy.context.scene.collection.objects.link(root)
    for i in range(6):
        L = 0.62; W = rnd.uniform(0.28, 0.36); H = rnd.uniform(0.24, 0.32)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co.x *= L; v.co.y *= W; v.co.z *= H
            if v.co.z > 0:
                v.co.z += rnd.uniform(-0.03, 0.02); v.co.y *= rnd.uniform(0.82, 0.95); v.co.x *= rnd.uniform(0.9, 1.0)
            v.co.z += H * 0.5 - H * 0.35          # %35 gömülü
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.05, segments=2, profile=0.65, affect="EDGES")
        me = bpy.data.meshes.new("kerb_%d" % i); bm.to_mesh(me); bm.free()
        uv = me.uv_layers.new()
        ox, oy = rnd.random(), rnd.random()
        for lp in me.loops:
            v = me.vertices[lp.vertex_index].co; n = me.vertices[lp.vertex_index].normal
            if abs(n.z) > 0.6:
                u = (v.x * 1.4 + ox, v.y * 1.4 + oy)
            elif abs(n.y) > abs(n.x):
                u = (v.x * 1.4 + ox, v.z * 1.4 + oy)
            else:
                u = (v.y * 1.4 + ox, v.z * 1.4 + oy)
            uv.data[lp.index].uv = u
        for p in me.polygons:
            p.use_smooth = True
        me.materials.append(m)
        o = bpy.data.objects.new("kerb_%d" % i, me); bpy.context.scene.collection.objects.link(o)
        o.parent = root; o.location = (i * 1.0, 0, 0)
        print("KERB", i, len(me.polygons))
    bpy.ops.object.select_all(action="DESELECT")
    for o in bpy.data.objects:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True, export_yup=True, export_apply=True)
    print("KERB_OK", OUT)


main()
