"""Pain hayvanlarinin onizlemesi: <ad> -> yan, capraz, teknik, kosu kareleri"""
import bpy, sys, os, math
from mathutils import Vector
R = 'D:/Naruto 3D Game/_tmp/kuchiyose/pain/'
for ad in sys.argv[sys.argv.index('--') + 1:]:
    bpy.ops.wm.open_mainfile(filepath=R + ad + '/' + ad + '.blend'); sc = bpy.context.scene
    arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]; me = [o for o in bpy.data.objects if o.type == 'MESH'][0]; h = max((me.matrix_world @ Vector(c)).z for c in me.bound_box); L = max(me.dimensions)
    for m in me.data.materials:
        nt = m.node_tree; t = [n for n in nt.nodes if n.type == 'TEX_IMAGE'][0]; em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(t.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0].inputs[0])
    sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.render.resolution_x = 560; sc.render.resolution_y = 420; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'JPEG'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.42, .50, .55, 1)
    bpy.ops.mesh.primitive_plane_add(size=80); g = bpy.data.materials.new('z'); g.use_nodes = True; e = g.node_tree.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (.20, .24, .13, 1); g.node_tree.links.new(e.outputs[0], g.node_tree.nodes['Material Output'].inputs[0]); bpy.context.object.data.materials.append(g)
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 50
    for tr in arm.animation_data.nla_tracks: tr.mute = True
    for i, (kl, f, yon) in enumerate((('idle', 10, (1.0, .15, .12)), ('idle', 40, (.65, .9, .22)), ('attack_a', 13, (1, .45, .1)), ('sk_ozel', 24, (.9, .7, .15)), ('run', 5, (1, .1, .08)), ('death', 58, (.7, .9, .45)))):
        for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
        arm.animation_data.action = bpy.data.actions[kl]; sc.frame_set(f); c = Vector((0, 0, h * .48)); cam.location = c + Vector(yon).normalized() * L * 1.75; cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = R + '%s_%d.jpg' % (ad, i); bpy.ops.render.render(write_still=True)
    arm.animation_data.action = bpy.data.actions['idle']; sc.frame_set(10); hb = arm.pose.bones.get('head') or arm.pose.bones.get('head_top'); c = arm.matrix_world @ hb.head
    for i, yon in ((6, (.55, .9, .25)), (7, (-.2, 1, .1))): cam.location = c + Vector(yon).normalized() * L * .5; cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = R + '%s_%d.jpg' % (ad, i); bpy.ops.render.render(write_still=True)
