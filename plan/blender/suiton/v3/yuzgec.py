# Gyojin yüzgeçleri: 'sirt' (omurga tarağı), 'dirsek' (geri yatık bıçak). Taban z=0 düzleminde Y boyunca, yükseklik +Z, geri = -Y (Godot +Z)
import bpy,bmesh,math
from mathutils import Vector as V, noise
CIK=r'D:/Naruto 3D Game/godot/assets/fx_bl/suiton/yuzgec.glb'
bpy.ops.wm.read_factory_settings(use_empty=True)
def yap(ad,L,H,yat,kal,diken,uc):
    NU,NV=44,14
    bm=bmesh.new(); cl=bm.loops.layers.color.new('Col'); P={}
    def nok(u,v,s):
        # ön kenar dışbükey, arka kenar içbükey ve dişli
        on=V((0,L*.5,0)); ar=V((0,-L*.5,0))
        kb=v**.85
        o=V((0,L*.5-yat*kb*1.0-L*.42*v*v,H*math.sin(v*math.pi*.5)**.9))
        a=V((0,-L*.5-yat*kb*1.02+L*.20*math.sin(v*math.pi)-L*.0*v,H*(.98*v)))
        if v>.98: a=o.lerp(a,uc)
        dis=.5+.5*math.cos(v*diken*2*math.pi)
        a.y+=L*.10*dis*v*(1-v)*2.2
        p=o.lerp(a,u)
        k=kal*(1-v)**.8*(math.sin(math.pi*min(1,u*.96+.04))**.6)
        k*=1+.28*math.cos(u*diken*2*math.pi)          # kılçıklar
        p.x=s*(k+.0015)
        return p
    for s in (1,-1):
        for i in range(NU+1):
            for j in range(NV+1): P[s,i,j]=bm.verts.new(nok(i/NU,j/NV,s))
    def yuz(q,t):
        f=bm.faces.new(q); f.smooth=True
        for l,x in zip(f.loops,t): l[cl]=(x[0],x[1],0,1)
    def ton(i,j):
        u,v=i/NU,j/NV
        c=.5+.5*math.cos(u*diken*2*math.pi)
        return (.18+.55*(c**2)*(.4+.6*v)+.25*(v>.86)-.15*(u>.93), v)
    for s in (1,-1):
        for i in range(NU):
            for j in range(NV):
                k=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
                if s<0: k=k[::-1]
                yuz([P[(s,)+a] for a in k],[ton(*a) for a in k])
    for i in range(NU):
        for j in (0,NV): yuz([P[1,i,j],P[1,i+1,j],P[-1,i+1,j],P[-1,i,j]],[(.2,0)]*4 if j==0 else [(.9,1)]*4)
    for i in (0,NU):
        for j in range(NV): yuz([P[1,i,j],P[1,i,j+1],P[-1,i,j+1],P[-1,i,j]],[(.75 if i==0 else .1,j/NV)]*4)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    me=bpy.data.meshes.new(ad); bm.to_mesh(me); bm.free(); me.color_attributes.active_color=me.color_attributes['Col']
    o=bpy.data.objects.new(ad,me); bpy.context.collection.objects.link(o); print(ad,len(me.polygons)); return o
A=yap('sirt',.30,.30,.16,.020,6,.55); B=yap('dirsek',.17,.34,.26,.014,4,.30)
bpy.ops.object.select_all(action='SELECT')
kw=dict(filepath=CIK,export_format='GLB',use_selection=True,export_apply=True)
pr=bpy.ops.export_scene.gltf.get_rna_type().properties
if 'export_vertex_color' in pr: kw.update(export_vertex_color='ACTIVE',export_all_vertex_colors=True)
bpy.ops.export_scene.gltf(**kw)
A.location=(0,.3,0); B.location=(0,-.45,0)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); bpy.context.collection.objects.link(cam); cam.location=(1.6,-.1,.5); cam.rotation_euler=(math.radians(78),0,math.radians(90)); cam.data.lens=42
sc=bpy.context.scene; sc.camera=cam; sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'; sc.display.shading.color_type='VERTEX'; sc.display.shading.show_cavity=True; sc.render.resolution_x=1200; sc.render.resolution_y=600
sc.render.filepath=r'D:/Naruto 3D Game/_tmp/ornek5/b.png'; bpy.ops.render.render(write_still=True)
