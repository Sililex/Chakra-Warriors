"""Kayıp kedi Mikan'ın kırmızı kurdelesi + çıngırağı (kedi.glb boyun kemiğine takılır; aynı eksen ve ölçek: kedinin 10 birimi = .30 m).
blender -b --python plan/blender/hayvan/kurdele.py"""
import bpy, bmesh, math
from mathutils import Vector as V, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True); bm = bmesh.new(); L = bm.loops.layers.color.new('Col'); S = .03
def yuz(P, c):
    f = bm.faces.new([bm.verts.new(V(p) * S) for p in P]); f.smooth = True
    for l in f.loops: l[L] = (*c, 1)
KR, KK, AL = (.62, .035, .045), (.34, .015, .03), (.85, .52, .08); o = V((0, 3.15, 7.75)); e = V((0, .78, .62)).normalized(); u = V((1, 0, 0)); v = e.cross(u)
R = lambda i, r, h: o + (u * math.cos(i * math.tau / 24) * r * 1.02 + v * math.sin(i * math.tau / 24) * r * 1.12) + e * h
for i in range(24):      # bant
    for a, b, h0, h1, c in ((1.62, 1.68, -.20, -.12, KK), (1.68, 1.70, -.12, .12, KR), (1.70, 1.62, .12, .20, KK)): yuz([R(i, a, h0), R(i + 1, a, h0), R(i + 1, b, h1), R(i, b, h1)], c)
t = o + v * (-1.95 if v.z > 0 else 1.95); on = (t - o).normalized()
def yaprak(yon, asagi, en, boy, c):      # fiyonk kanadı / kuyruğu
    x = V((yon, 0, 0)); N = 6; pr = lambda k: t + on * .1 + x * (k / N * boy) + V((0, 0, asagi * k / N)) + on * .28 * math.sin(k / N * math.pi)
    for k in range(N):
        w0, w1 = en * (.25 + .9 * math.sin(k / N * 2.4)), en * (.25 + .9 * math.sin((k + 1) / N * 2.4)); up = V((0, 0, 1)) if asagi > -1 else V((1, 0, .2))
        q = [pr(k) - up * w0, pr(k + 1) - up * w1, pr(k + 1) + up * w1, pr(k) + up * w0]; yuz(q, c); yuz([p - on * .1 for p in q[::-1]], tuple(z * .6 for z in c))
for s in (-1, 1): yaprak(s, .25, .55, 1.35, KR); yaprak(s * .45, -1.5, .28, 1.0, KK)
def kure(m, r, c, n=12):
    p = lambda i, j: V(m) + V((math.sin(j * math.pi / 8) * math.cos(i * math.tau / n), math.sin(j * math.pi / 8) * math.sin(i * math.tau / n), math.cos(j * math.pi / 8))) * r
    for i in range(n):
        for j in range(8): q = [p(i, j), p(i, j + 1), p(i + 1, j + 1), p(i + 1, j)]; q = [a for k, a in enumerate(q) if (a - q[k - 1]).length > 1e-5]; yuz(q, c if j != 5 else tuple(z * .35 for z in c)) if len(q) > 2 else None
kure(t + on * .25, .30, KR); kure(t + on * .35 + V((0, 0, -.62)), .36, AL)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); me = bpy.data.meshes.new('kurdele'); bm.to_mesh(me); ob = bpy.data.objects.new('kurdele', me); bpy.context.scene.collection.objects.link(ob); m = bpy.data.materials.new('M_kurdele'); me.materials.append(m); me.color_attributes.active_color_index = 0; me.color_attributes.render_color_index = 0; ob.select_set(True)
bpy.ops.export_scene.gltf(filepath='D:/Naruto 3D Game/godot/assets/chars/hayvan/kedi/kurdele.glb', export_format='GLB', use_selection=True, export_yup=True, export_vertex_color='ACTIVE', export_animations=False); print('KURDELE_OK', len(me.polygons))
