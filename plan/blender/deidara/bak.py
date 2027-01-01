"""kil yaratik onizlemesi: blender -b --python bak.py -- <ad> [klip:kare:az:el ...] -> _tmp/dei_bl/<ad>_<i>.jpg"""
import bpy, sys, os, math
from mathutils import Vector
R = 'D:/Naruto 3D Game/_tmp/dei_bl/'
a = sys.argv[sys.argv.index('--') + 1:]; ad = a[0]
V = [x.split(':') for x in a[1:]] or [s.split(':') for s in ('fly:0:90:8', 'fly:18:35:22', 'fly:40:150:15', 'spit:26:20:5', 'kus:30:60:-10', 'dive:0:110:30', 'dogus:0:60:15', 'fly:54:-90:60')]
if os.path.exists(R + ad + '/' + ad + '.blend'):
    bpy.ops.wm.open_mainfile(filepath=R + ad + '/' + ad + '.blend')
else:                                                                     # iskeletsiz model: glb'yi bos sahneye al
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=R + ad + '/' + ad + '.glb')
sc = bpy.context.scene
arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']; arm = arms[0] if arms else None; me = [o for o in bpy.data.objects if o.type == 'MESH'][0]
for m in me.data.materials:
    nt = m.node_tree; t = [n for n in nt.nodes if n.type == 'TEX_IMAGE'][0]; em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(t.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0].inputs[0])
sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.render.resolution_x = 640; sc.render.resolution_y = 440; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'JPEG'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.45, .62, .80, 1)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 40
if arm and arm.animation_data:
    for tr in arm.animation_data.nla_tracks: tr.mute = True
L = max(me.dimensions); MC = sum((me.matrix_world @ Vector(b) for b in me.bound_box), Vector()) / 8
for i, (kl, f, az, el) in enumerate(V):
    if arm:
        for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
        arm.animation_data.action = bpy.data.actions[kl]; sc.frame_set(int(f))
    A, E = math.radians(float(az)), math.radians(float(el)); c = Vector((0, -2.0, 0.6)) if arm else MC; d = Vector((math.sin(A) * math.cos(E), math.cos(A) * math.cos(E), math.sin(E)))
    cam.location = c + d * L * 1.15; cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = R + '%s_%d.jpg' % (ad, i); bpy.ops.render.render(write_still=True)
print("BAK_OK")
