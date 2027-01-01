"""blender -b --python dogrula.py -- <ad> : glb'leri geri al, klip / kemik / alfa / malzeme dogrula"""
import bpy,sys,os,json,glob
import numpy as np
ad=sys.argv[-1]; d=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),ad); I=json.load(open(os.path.join(d,"bilgi.json"),encoding="utf8"))
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps=30; bpy.ops.import_scene.gltf(filepath=os.path.join(d,ad+".glb"))
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; ms=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==arm]
want=set(I["klipler"]); got={a.name.replace("_"+arm.name,"") for a in bpy.data.actions}
print("DOGRU klip eksik",want-got,"fazla",got-want,"| kemik",len(arm.data.bones),"eksik",set(I["kemikler"])-{b.name for b in arm.data.bones},"| mesh",len(ms),"ucgen",sum(len(m.data.polygons) for m in ms),"malzeme",sorted({x.name for m in ms for x in m.data.materials}),"doku",[(i.name,i.size[0]) for i in bpy.data.images if i.size[0]])
bad=[k for k,v in I["klipler"].items() for a in bpy.data.actions if a.name.split("_"+arm.name)[0]==k and abs(a.frame_range[1]-a.frame_range[0]-v["frames"])>0.1]; print("DOGRU kare farki",bad)
for f in sorted(glob.glob(os.path.join(d,"fx","*.glb"))):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); o=[o for o in bpy.data.objects if o.type=='MESH'][0]; s=[]
    for m in o.data.materials:
        b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); im=next((n.image for n in m.node_tree.nodes if n.type=='TEX_IMAGE'),None)
        a=np.array(im.pixels[:]).reshape(-1,4)[:,3]; s.append("%s alfa_bagli=%s alfa[%.2f..%.2f ort %.2f]"%(m.name,b.inputs["Alpha"].is_linked,a.min(),a.max(),a.mean()))
    print("DOGRU FX",os.path.basename(f),len(o.data.polygons),"ucgen",len(o.data.shape_keys.key_blocks)-1,"anahtar",s)
