"""Efekt sekilleri icin ortak izgara araci (yalniz geometri yazar, gorunus yok). ileri = +Y, yukari = +Z."""
import bpy, os
def bas(): bpy.ops.wm.read_factory_settings(use_empty=True)
def izgara(n, m, f):
    V, U, F = [], [], []
    for i in range(n + 1):
        for j in range(m + 1): V.append(f(i / n, j / m)); U.append((i / n, j / m))
    for i in range(n):
        for j in range(m):
            a = i * (m + 1) + j; F.append((a, a + 1, a + m + 2, a + m + 1))
    return V, U, F
def nesne(ad, parcalar, duz=False):
    V, U, F = [], [], []
    for vs, uv, fs in parcalar:
        k = len(V); V += vs; U += uv; F += [tuple(q + k for q in f) for f in fs]
    me = bpy.data.meshes.new(ad); me.from_pydata(V, [], F); l = me.uv_layers.new(name='UVMap')
    for lp in me.loops: l.data[lp.index].uv = (U[lp.vertex_index][0], 1 - U[lp.vertex_index][1])
    for p in me.polygons: p.use_smooth = not duz
    me.update(); o = bpy.data.objects.new(ad, me); bpy.context.collection.objects.link(o)
def yaz(ad):
    out = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../godot/assets/fx_bl/%s/%s.glb' % (ad, ad)))
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_materials='NONE', export_yup=True)
    print('CIKTI', ad, {o.name: len(o.data.vertices) for o in bpy.data.objects})
