import bpy, math
from mathutils import Quaternion
K='D:/Naruto 3D Game/_tmp/mod4/'
def yeni(): bpy.ops.wm.read_factory_settings(use_empty=True)
def mal(ad,c,e=0):
    m=bpy.data.materials.new(ad); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=c
    if e: b.inputs['Emission Color'].default_value=c; b.inputs['Emission Strength'].default_value=e
    return m
def cik(p,anim=False): bpy.ops.export_scene.gltf(filepath=K+p,export_format='GLB',export_yup=True,export_animations=anim)
yeni()
bpy.ops.mesh.primitive_cone_add(vertices=4,radius1=.03,radius2=.004,depth=.9,location=(0,-.55,0),rotation=(math.radians(90),0,0)); bpy.context.object.data.materials.append(mal('y',(.05,.8,.35,1)))
bpy.ops.mesh.primitive_cylinder_add(vertices=10,radius=.016,depth=.24,rotation=(math.radians(90),0,0)); bpy.context.object.data.materials.append(mal('s',(.5,.1,.1,1)))
cik('weapons/zz_kilic/model.glb')
yeni()
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.6); o=bpy.context.object; o.data.materials.append(mal('k',(.1,1,.5,1),2))
o.rotation_euler=(0,0,0); o.keyframe_insert('rotation_euler',frame=1); o.rotation_euler=(0,6,0); o.keyframe_insert('rotation_euler',frame=30)
cik('jutsu/zz_kure/effect.glb',True)
yeni()
bpy.ops.import_scene.gltf(filepath='D:/Naruto 3D Game/_tmp/mod_deneme/_template/m.glb')
a=[q for q in bpy.data.objects if q.type=='ARMATURE'][0]
a.animation_data_create(); act=bpy.data.actions.new('idle'); a.animation_data.action=act
b=a.pose.bones['RightUpperArm']; b.rotation_mode='QUATERNION'
# kolu dünya eksenine göre yukarı kaldır (el sallama)
R=b.bone.matrix_local.to_quaternion()
for f,g in ((1,150),(20,120),(40,150)):
    b.rotation_quaternion=R.inverted()@Quaternion((0,1,0),math.radians(g if b.bone.head_local.x>0 else -g)*-1)@R; b.keyframe_insert('rotation_quaternion',frame=f)
bpy.context.scene.frame_end=40
print('CIKTI omuz x',b.bone.head_local.x)
cik('animations/selam.glb',True); print('CIKTI_OK')
