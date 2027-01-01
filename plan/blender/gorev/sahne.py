import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import gorev as N, mekan, gesya; S = N.S; from mathutils import Vector as V
sc = bpy.context.scene; W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; q = W.node_tree.nodes['Background'].inputs; q[0].default_value = (.55, .68, .8, 1); q[1].default_value = .8
sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 12; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'JPEG'; sc.render.resolution_x, sc.render.resolution_y = 1200, 700
S.malzemeler(); l = bpy.data.lights.new('s', 'SUN'); l.energy = 2.6; o = bpy.data.objects.new('s', l); o.rotation_euler = (.85, -.2, -.5); sc.collection.objects.link(o)
def koy(ad, p=(0, 0, 0)): o = N.kur(ad); o.data.materials.append(bpy.data.materials.new('i')); o.location = p; sc.collection.objects.link(o); print('CIKTI', ad, o['ucgen'])
import math
AD = [a for a in N.MODEL if a not in ('gv_kopru', 'gv_korkuluk', 'gv_kereste', 'gv_cekic')]
pl = bpy.data.meshes.new('z'); pl.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); po = bpy.data.objects.new('z', pl); mt = bpy.data.materials.new('z'); mt.use_nodes = True; mt.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.16, .2, .09, 1); pl.materials.append(mt); sc.collection.objects.link(po)
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 42; sc.render.resolution_x = sc.render.resolution_y = 480
sec = os.environ.get('GV', '').split()
for ad in AD:
    if sec and ad not in sec: continue
    try: o = N.kur(ad)
    except Exception as e: import traceback; print('CIKTI HATA', ad, repr(e), traceback.extract_tb(e.__traceback__)[-2].lineno); continue
    o.data.materials.append(bpy.data.materials.new('i')); sc.collection.objects.link(o); B = [V(q) for q in o.bound_box]; lo = V([min(b[i] for b in B) for i in range(3)]); hi = V([max(b[i] for b in B) for i in range(3)]); m = (lo + hi) / 2; r = (hi - lo).length / 2
    po.location.z = min(0, lo.z) if lo.z > -.02 else 0
    if ad == 'gv_iskele' or lo.z < -.35: po.location.z = -.6 if ad == 'gv_iskele' else (lo.z if ad in ('gv_devrik_kutuk',) else 0)
    k = m + V((-.55, -1., .55)).normalized() * r * 3.1; c.location = k; c.rotation_euler = (m - k).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = 'D:/Naruto 3D Game/_tmp/gorev/on/%s.jpg' % ad; bpy.ops.render.render(write_still=True); print('CIKTI', ad, o['ucgen']); bpy.data.objects.remove(o)
print('CIKTI_OK')
