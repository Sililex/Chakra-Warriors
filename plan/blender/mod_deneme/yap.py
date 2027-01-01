import bpy, colorsys
K='D:/Naruto 3D Game/_tmp/mod_deneme/'
for g,ad,doku in (('m','zz_kizil',0),('f','zz_kizil',0),('m','zz_doku',1)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=K+'sablon_%s.glb'%g)
    o=[q for q in bpy.data.objects if q.type=='MESH' and q.vertex_groups][0]; a=[q for q in bpy.data.objects if q.type=='ARMATURE'][0]
    print('CIKTI',g,o.name,len(o.data.vertices),len(a.data.bones),[c.name for c in o.data.color_attributes])
    if not doku:
        for d in o.data.color_attributes[0].data:
            r,gg,b=d.color[:3]
            if max(r,gg,b)-min(r,gg,b)<.12: d.color=(min(1,r*.9+.25),gg*.12,b*.12,1)
    else:
        im=bpy.data.images.new('d',64,64); px=[]
        for y in range(64):
            for x in range(64): px+=[.1,.5,.2,1] if (y//4)%2 else [.9,.8,.2,1]
        im.pixels=px; im.pack(); m=bpy.data.materials.new('t'); m.use_nodes=True; t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=im; m.node_tree.links.new(t.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs[0])
        o.data.materials.clear(); o.data.materials.append(m); u=o.data.uv_layers.new(name='u')
        for l in o.data.loops: v=o.data.vertices[l.vertex_index].co; u.data[l.index].uv=(v.x+.5,v.z)
        while o.data.color_attributes: o.data.color_attributes.remove(o.data.color_attributes[0])
    bpy.ops.export_scene.gltf(filepath=K+ad+'/%s.glb'%g,export_format='GLB',export_yup=True,export_skins=True,export_animations=False)
print('CIKTI_OK')
