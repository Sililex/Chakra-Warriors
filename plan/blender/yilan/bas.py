# Yılan başları: engerek / ince / boynuzlu. +Y ileri, boyun y=0, burun y=1. Renk: r=ton, g=cins (0 deri .33 göz .66 diş 1 ağız içi), b=çene
import bpy, bmesh, math, sys
from mathutils import Vector as V
CIK=r'D:/Naruto 3D Game/godot/assets/fx_bl/yilan/bas.glb'
bpy.ops.wm.read_factory_settings(use_empty=True)
def g(x,m,s): return math.exp(-((x-m)/s)**2)
def ara(T,x):
    for (a,p),(b,q) in zip(T,T[1:]):
        if x<=b:
            t=max(0,min(1,(x-a)/(b-a))); t=t*t*(3-2*t); return p+(q-p)*t
    return T[-1][1]
def yap(ad, W, Hh, JW, kas, yanak, boynuz, dis, sivri):
    bm=bmesh.new(); cl=bm.loops.layers.color.new('Col'); 
    def yuz(vs,c):
        try: f=bm.faces.new(vs)
        except ValueError: return
        f.smooth=True
        for l in f.loops: l[cl]=(*c,1)
    def loft(R,renk,kapak=(True,True)):
        n=len(R[0]); vs=[[bm.verts.new(p) for p in r] for r in R]
        for i in range(len(vs)-1):
            for k in range(n):
                j=(k+1)%n; yuz([vs[i][k],vs[i][j],vs[i+1][j],vs[i+1][k]],renk(i/(len(vs)-1),k/n))
        if kapak[0]: yuz(vs[0][::-1],renk(0,.25))
        if kapak[1]: yuz(vs[-1],renk(1,.25))
    N=36; M=44
    # --- kafatası
    R=[]
    for i in range(M):
        u=i/(M-1); y=-0.14+u*1.14
        w=ara(W,y); h=ara(Hh,y); r=[]
        for k in range(N):
            a=2*math.pi*k/N; ca,sa=math.cos(a),math.sin(a)
            x=w*math.copysign(abs(ca)**0.82,ca)
            if sa>=0: z=h*sa**0.86
            else: z=-(0.05+0.10*max(0,1-y*3.2))*abs(sa)**0.6   # damak düz, boyunda yuvarlak
            sx=abs(ca)
            d=V((0,0,0)); yan=math.copysign(1,ca) if sx>.02 else 0
            if sa>=-0.02:
                kb=kas*g(y,.50,.17)*g(a if a<math.pi/2 else math.pi-a,.86,.26); d+=V((yan*kb*.75,0,kb))      # kaş çıkıntısı
                cu=.045*g(y,.56,.10)*g(a if a<math.pi/2 else math.pi-a,.46,.17); d-=V((yan*cu,0,cu*.2))       # göz çukuru
                ya=yanak*g(y,.18,.15)*g(a if a<math.pi/2 else math.pi-a,.10,.42); d+=V((yan*ya,0,0))          # zehir kesesi
                bu=.035*g(y,.93,.05)*g(a if a<math.pi/2 else math.pi-a,.95,.35); d+=V((yan*bu*.4,0,bu))        # burun kabartısı
                ol=.018*g(y,.62,.22)*g(a,math.pi/2,.20); d-=V((0,0,ol))                                        # alın oluğu
                if sivri: d+=V((0,0,.05*g(y,.25,.12)*g(a,math.pi/2,.22)))
            r.append(V((x,y,z))+d)
        R.append(r)
    def rk(u,v):
        a=v*2*math.pi; y=-.14+u*1.14
        if math.sin(a)<-.10 and y>.10: return (.5,1,0)
        t=.5+.22*max(0,math.sin(a))-.25*g(y,.50,.12)*g(math.sin(a),.45,.18)
        if abs(math.sin(a))<.18: t=.80                      # dudak kenarı açık
        t-=.28*g(y,.30,.26)*g(abs(a-math.pi/2),.55,.12)      # yandan geçen koyu bant
        return (max(0,min(1,t)),0,0)
    loft(R,rk)
    # --- alt çene (menteşe y=.06 z=-.06)
    R=[]
    for i in range(30):
        u=i/29; y=-.10+u*1.06; w=ara(JW,y); r=[]
        d=.105*(1-u)**.5+.035+ .03*g(u,.92,.07)
        for k in range(N):
            a=2*math.pi*k/N; ca,sa=math.cos(a),math.sin(a)
            x=w*math.copysign(abs(ca)**.8,ca)
            z=-.075+(.018*abs(sa)**.5-.022*(1-abs(ca)**4) if sa>=0 else -d*abs(sa)**.8)
            r.append(V((x,y,z)))
        R.append(r)
    loft(R,lambda u,v:(.5,1,1) if math.sin(v*2*math.pi)>.10 else ((.92 if math.sin(v*2*math.pi)<-.5 else .68),0,1))
    def boru(P,r,c,n=8):
        R=[]
        for i,p in enumerate(P):
            t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); x=t.cross(V((0,0,1)) if abs(t.z)<.9 else V((0,1,0))).normalized(); q=t.cross(x)
            rr=r[i] if isinstance(r[i],tuple) else (r[i],r[i])
            R.append([p+x*rr[0]*math.cos(2*math.pi*k/n)+q*rr[1]*math.sin(2*math.pi*k/n) for k in range(n)])
        # yön: dışa bakan yüz
        loft([x[::-1] for x in R],lambda u,v:c)
    def disc(p,L,geri,r,j):
        boru([p+V((0,-geri*(t**1.8),(-1 if not j else 1)*L*t)) for t in (0,.3,.6,.85,1)],[r,r*.86,r*.62,r*.32,.002],(.6,.66,j),9)
    for s in (-1,1):
        yb=.84; disc(V((s*ara(W,yb)*.62,yb,-.03)),dis,.10*dis/.3,.036,0)
        for q in range(5):
            y=.70-q*.105; disc(V((s*ara(W,y)*.84,y,-.03)),.075-.006*q,.02,.017,0)
        for q in range(5):
            y=.86-q*.12; disc(V((s*ara(JW,y)*.80,y,-.07)),.085-.010*q,.02,.017,1)
        # göz
        ey=.555; ex=ara(W,ey); eh=ara(Hh,ey); c=V((s*(ex*.80),ey,eh*.50+.012)); r=.060
        bmesh.ops.create_uvsphere(bm,u_segments=16,v_segments=10,radius=r,matrix=__import__('mathutils').Matrix.Translation(c)@__import__('mathutils').Matrix.Diagonal((.82,1.15,.92,1)))
        bm.faces.ensure_lookup_table()
        for f in bm.faces[-160:]:
            m=f.calc_center_median()-c; f.smooth=True
            yarik=abs((m.y-.012)*1.0)<.0125 and m.x*s>0.01
            for l in f.loops: l[cl]=(.02 if yarik else (.95 if m.z>.022 else .6),.33,0,1)
        # burun deliği
        boru([V((s*.085*W[-2][1]/.13,.955,ara(Hh,.95)*.62)),V((s*.10*W[-2][1]/.13,.975,ara(Hh,.95)*.60)),V((s*.105*W[-2][1]/.13,.985,ara(Hh,.95)*.58))],[.012,.020,.004],(.0,.33,0))
        if boynuz:
            for q,(yy,L) in enumerate([(.50,.20),(.36,.27),(.20,.33),(.04,.24)]):
                x=ara(W,yy)*(.70+.06*q); z=ara(Hh,yy)*(.86-.10*q); 
                boru([V((s*(x+.05*t*(1+q*.5)),yy-L*t,z+(.10-.02*q)*t**.7)) for t in (0,.35,.7,1)],[(.055,.040),(.045,.032),(.026,.018),.002],(.95,0,0),7)
    # çatal dil
    dl=(.12,1,1)
    boru([V((0,.30,-.045)),V((0,.75,-.035)),V((0,1.10,-.06))],[(.030,.012),(.026,.010),(.018,.008)],(.05,1,1),6)
    for s in (-1,1): boru([V((0,1.08,-.06)),V((s*.045,1.20,-.055)),V((s*.10,1.34,.0))],[(.014,.008),(.010,.006),.001],(.05,1,1),5)
    bmesh.ops.recalc_face_normals(bm,faces=[f for f in bm.faces])
    me=bpy.data.meshes.new(ad); bm.to_mesh(me); bm.free(); me.color_attributes.active_color=me.color_attributes['Col']; me.color_attributes.render_color_index=0
    o=bpy.data.objects.new(ad,me); bpy.context.collection.objects.link(o)
    print(ad,len(me.polygons)); return o
A=yap('engerek',[(-.14,.150),(.02,.185),(.20,.325),(.38,.300),(.60,.215),(.82,.150),(.95,.105),(1.0,.02)],[(-.14,.150),(.1,.175),(.35,.200),(.58,.185),(.80,.115),(.95,.075),(1.0,.01)],[(-.10,.150),(.10,.260),(.30,.285),(.60,.200),(.85,.125),(.96,.02)],.060,.055,False,.21,False)
B=yap('ince',[(-.14,.140),(.05,.160),(.25,.205),(.45,.190),(.70,.150),(.88,.110),(.96,.075),(1.0,.015)],[(-.14,.140),(.1,.150),(.35,.160),(.58,.150),(.82,.095),(.95,.060),(1.0,.01)],[(-.10,.135),(.10,.175),(.30,.190),(.60,.150),(.85,.095),(.96,.015)],.030,.015,False,.15,False)
C=yap('boynuzlu',[(-.14,.170),(.02,.215),(.18,.360),(.38,.345),(.60,.265),(.80,.205),(.94,.150),(1.0,.03)],[(-.14,.170),(.1,.210),(.35,.245),(.58,.215),(.78,.140),(.94,.100),(1.0,.01)],[(-.10,.170),(.10,.290),(.30,.325),(.60,.245),(.85,.170),(.96,.03)],.085,.060,True,.25,True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=CIK,export_format='GLB',use_selection=True,export_apply=True,export_materials='EXPORT',export_vertex_color='ACTIVE',export_all_vertex_colors=True) if 'export_vertex_color' in bpy.ops.export_scene.gltf.get_rna_type().properties else bpy.ops.export_scene.gltf(filepath=CIK,export_format='GLB',use_selection=True,export_apply=True)
# önizleme
for i,o in enumerate((A,B,C)): o.location=(i*1.0-1.0,0,0); 
m=bpy.data.materials.new('m'); m.use_nodes=True; nt=m.node_tree; vc=nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name='Col'; nt.links.new(vc.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
for o in (A,B,C): o.data.materials.append(m); o.rotation_euler=(0,0,math.radians(150))
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); bpy.context.collection.objects.link(cam); cam.location=(.6,-4.2,1.5); cam.rotation_euler=(math.radians(72),0,math.radians(9)); cam.data.lens=55
s=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); bpy.context.collection.objects.link(s); s.data.energy=4; s.rotation_euler=(.7,.3,0)
sc=bpy.context.scene; sc.camera=cam; sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'; sc.display.shading.color_type='VERTEX'; sc.display.shading.show_cavity=True; sc.render.resolution_x=1400; sc.render.resolution_y=600
sc.render.filepath=r'D:/Naruto 3D Game/_tmp/ornek5/b.png'; bpy.ops.render.render(write_still=True)
