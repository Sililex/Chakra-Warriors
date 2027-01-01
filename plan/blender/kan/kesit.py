"""Kopan uzvun kesiti: pürüzlü deri kenarı, yağ halkası, kas demetleri, iki kemik ucu. Yarıçap 1, dışarı +Z (glTF +Y). blender -b --python kesit.py"""
import bpy, math, os
import numpy as np
K=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..'))
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
r=np.random.default_rng(8); N,H=72,22; kas=[(r.uniform(.25,.68),i*6.283/9+r.normal(0,.2),r.uniform(.15,.24)) for i in range(9)]; kem=[(-.20,.10,.17),(.24,-.14,.14)]
tirtik=np.convolve(np.r_[r.random(N),r.random(6)],np.ones(3)/3,'same')[:N]
V=[];C=[];F=[]
for h in range(H+1):
    for a in range(N):
        t=a/N*6.283; u=h/H; x,y=math.cos(t)*u,math.sin(t)*u
        if u>.93: z=.10+.34*(tirtik[a]-.35); c=(.34,.05,.045)          # yırtık deri kenarı
        elif u>.80: z=-.02+.05*math.sin(t*17); c=(.50,.22,.12)          # yağ
        else:
            z=-.10; c=(.20,.006,.010)
            for kr,ka,ks in kas:
                d=math.hypot(x-math.cos(ka)*kr,y-math.sin(ka)*kr)/ks
                if d<1: q=math.sqrt(1-d*d); z=max(z,-.10+.24*q); c=tuple(np.array([.20,.006,.010])*(1-q)+np.array([.44,.020,.028])*q)
            for kx,ky,ks in kem:
                d=math.hypot(x-kx,y-ky)/ks
                if d<1: z=.42+.10*math.sin(math.atan2(y-ky,x-kx)*5+kx*9) if d>.45 else .22; c=(.66,.58,.44) if d>.45 else (.26,.02,.02)
                elif d<1.25: z=-.06; c=(.12,.003,.006)
        V.append((x*(1+.03*tirtik[a]),y*(1+.03*tirtik[a]),z)); C.append((*c,1))
for h in range(H):
    for a in range(N):
        i,j=h*N+a,h*N+(a+1)%N; F.append((i,i+N,j+N,j))
# deri kenarı dışa kıvrılıp uzva iner
b=len(V)
for a in range(N): t=a/N*6.283; V.append((math.cos(t)*1.04,math.sin(t)*1.04,-.35-.3*tirtik[a])); C.append((.20,.012,.014,1))
for a in range(N): F.append((H*N+a,b+a,b+(a+1)%N,H*N+(a+1)%N))
m=bpy.data.meshes.new('kesit'); m.from_pydata(V,[],F); m.update(); A=m.color_attributes.new('Col','FLOAT_COLOR','POINT')
for i,c in enumerate(C): A.data[i].color=c
for p in m.polygons: p.use_smooth=True
o=bpy.data.objects.new('kesit',m); bpy.context.collection.objects.link(o); mt=bpy.data.materials.new('kesit'); mt.use_nodes=True; n=mt.node_tree.nodes.new('ShaderNodeVertexColor'); n.layer_name='Col'; mt.node_tree.links.new(n.outputs[0],mt.node_tree.nodes['Principled BSDF'].inputs[0]); m.materials.append(mt)
o.select_set(True); bpy.ops.export_scene.gltf(filepath=K+'/godot/assets/fx_bl/kan/kesit.glb',export_format='GLB',export_yup=True,export_texcoords=False,export_animations=False); print('KESIT',len(F))
