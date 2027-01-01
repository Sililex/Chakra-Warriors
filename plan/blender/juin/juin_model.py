# Lanetli Mühür II biçimleri (kaynak: refs/juin): kanat (Sasuke), boynuz (Tayuya), kaya (Jirōbō), orumcek (Kidōmaru)
# blender -b --factory-startup -P juin_model.py -- <biçim,..>   -> _tmp/mod/juin/<biçim>.png + .blend
import bpy, sys, math, random
import numpy as np
from mathutils import Vector as V, Matrix, Quaternion, noise
KOK="D:/Naruto 3D Game/"; CIK=KOK+"_tmp/mod/juin/"; SEC=sys.argv[sys.argv.index("--")+1].split(",")
TEN=dict(kanat=(.33,.235,.20),boynuz=(.36,.25,.19),kaya=(.50,.17,.115),orumcek=(.30,.075,.065),kemik=(.30,.20,.17))
def mal(ad,c,r=.65,nk=0.):
    m=bpy.data.materials.new(ad); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=r
    if nk:   # oyuk koyu, sırt açık: köşe rengi "a"
        a=nt.nodes.new("ShaderNodeAttribute"); a.attribute_name="a"; x=nt.nodes.new("ShaderNodeMix"); x.data_type='RGBA'; x.inputs[6].default_value=(*[q*.38 for q in c],1); x.inputs[7].default_value=(*[min(1,q*1.45) for q in c],1); nt.links.new(a.outputs["Fac"],x.inputs[0]); nt.links.new(x.outputs[2],b.inputs["Base Color"])
    return m
def boru(P,R,n=14,duz=1.):   # yumuşak boru: Catmull-Rom merkez hattı, değişen yarıçap
    P=[V(p) for p in P]; Q=[];S=[]
    for i in range(len(P)-1):
        a,b,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,len(P)-1)]
        for k in range(8):
            t=k/8; Q.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)); S.append(R[i]+(R[i+1]-R[i])*t)
    Q.append(P[-1]);S.append(R[-1]); v=[];f=[]; u=None
    for i,q in enumerate(Q):
        t=(Q[min(i+1,len(Q)-1)]-Q[max(i-1,0)]).normalized(); u=(u-t*t.dot(u)).normalized() if u else t.orthogonal().normalized(); w=t.cross(u)
        for j in range(n): a=2*math.pi*j/n; v.append(q+(u*math.cos(a)*duz+w*math.sin(a))*S[i])
    for i in range(len(Q)-1):
        for j in range(n): f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    f.append(tuple(range(n))[::-1]); f.append(tuple((len(Q)-1)*n+j for j in range(n))); return v,f
def nesne(ad,PF,m):
    v=[];f=[]
    for a,b in PF: o=len(v); v+=[tuple(x) for x in a]; f+=[tuple(o+i for i in q) for q in b]
    me=bpy.data.meshes.new(ad); me.from_pydata(v,[],f); me.update(); o=bpy.data.objects.new(ad,me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); return o
def et(o,vox,oy,sik,catlak=0.,mask=None,akis=None):   # tek parça deri: kaynat, yumuşat, kırışık / çatlak
    bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    m=o.modifiers.new("r",'REMESH'); m.mode='VOXEL'; m.voxel_size=vox; bpy.ops.object.modifier_apply(modifier="r")
    s=o.modifiers.new("s",'SMOOTH'); s.iterations=6; s.factor=.6; bpy.ops.object.modifier_apply(modifier="s")
    me=o.data; me.update(); N=[v.normal.copy() for v in me.vertices]; A=[]
    for v,n in zip(me.vertices,N):
        p=v.co*sik; c=0
        if akis:   # merkezden dışa: açı sık, uzaklık seyrek -> uzun kırışıklar
            q=v.co-akis(v.co); r_=max(q.length,.05); p=V((math.atan2(q.z,abs(q.x))*2.6*min(1,r_*2.2),q.y*3,r_*.62))*sik*.55
        h=noise.fractal(p,.9,2.1,4)
        if catlak: d=noise.voronoi(p*.55)[0]; c=max(0,1-(d[1]-d[0])/.13)*catlak
        k=mask(v.co) if mask else 1.; v.co+=n*(h*oy-c*oy*1.6)*k; A.append(max(0,min(1,.62+h*.55-c*.7)))
    at=me.attributes.new("a",'FLOAT','POINT'); at.data.foreach_set("value",A); [setattr(p,"use_smooth",True) for p in me.polygons]; return o
def sahne(bic):
    global arm,H,EV
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=KOK+"godot/assets/vrm/masc_vroid.glb"); arm=next(o for o in bpy.data.objects if o.type=='ARMATURE'); bpy.context.view_layer.update()
    ten=mal("ten",TEN[bic]); sort=mal("sort",(.05,.05,.075),.9); H=lambda b:(arm.matrix_world@arm.pose.bones["J_Bip_"+b].head).copy()
    for o in bpy.data.objects:
        if o.type=='MESH':
            o.data.materials.clear(); o.data.materials.append(ten); o.data.materials.append(sort)
            for p in o.data.polygons: z=(o.matrix_world@p.center); p.material_index=int(.52<z.z<1.02 and abs(z.x)<.26)
    return ten
def don(b,q):
    pb=arm.pose.bones["J_Bip_"+b]; M=pb.matrix.copy(); t=M.translation.copy(); R=q.to_matrix().to_4x4(); pb.matrix=Matrix.Translation(t)@R@Matrix.Translation(-t)@M; bpy.context.view_layer.update()
def kol_yon(s,ust,alt):
    for a,b,y in (("UpperArm","LowerArm",ust),("LowerArm","Hand",alt)):
        d=(arm.matrix_world.to_3x3().inverted()@(H(s+"_"+b)-H(s+"_"+a))).normalized(); y=arm.matrix_world.to_3x3().inverted()@V(y).normalized(); don(s+"_"+a,d.rotation_difference(y))
def kanat():
    m=mal("deri",TEN["kanat"],.7,1); kok=H("C_UpperChest")
    for s in (1,-1):
        P=lambda x,y,z:V((kok.x+s*x,kok.y+y,kok.z+z)); av=P(.50,.34,.30); PF=[boru([P(.05,.07,.02),P(.16,.20,.06),P(.32,.31,.16),av],[.075,.085,.095,.115],duz=.8)]
        uc=[(.10,.44,1.34),(.70,.42,1.40),(1.22,.42,1.02),(1.42,.44,.42),(1.10,.46,-.28)]; C=[]
        for i,u in enumerate(uc):
            T=P(*u); d=T-av; yan=V((0,.10+.03*i,0)); q=[av+d*t+yan*math.sin(t*math.pi)+V((s*.05*math.sin(t*6+i),0,.04*math.sin(t*5+i*2))) for t in (0,.25,.5,.75,.95,1.06)]; q[-1]+=V((s*-.02,-.13,-.07)); C.append(q); PF.append(boru(q,[.098,.078,.088,.056,.036,.004]))
            PF.append(boru([q[2]-d*.03,q[2]+V((0,.02,0)),q[2]+d*.03],[.04,.108,.04]))   # boğum
        rnd=random.Random(3)
        for i in range(4):   # zar: iki parmak arası, kenarı yırtık, ortası geriye şişkin
            a,b=C[i],C[i+1]; nu,nv=30,18; v=[];f=[]; yr=[rnd.uniform(-.09,.09) for _ in range(nv+1)]
            def ek(q,t): t*=4; k=min(int(t),3); return q[k].lerp(q[k+1],t-k)
            for iv in range(nv+1):
                w=iv/nv; son=1-.34*math.sin(w*math.pi)+yr[iv]*math.sin(w*math.pi)
                for iu in range(nu+1): t=iu/nu*son; p=ek(a,t*.98).lerp(ek(b,t*.98),w); p+=V((0,.10*math.sin(w*math.pi)*t+.012*math.sin(w*22+t*9),0)); v.append(p)
            n1=len(v); v+=[p+V((0,.016,0)) for p in v]; W=nu+1; g=lambda iu,iv:iv*W+iu
            for iv in range(nv):
                for iu in range(nu): q=(g(iu,iv),g(iu+1,iv),g(iu+1,iv+1),g(iu,iv+1)); f+=[q,tuple(n1+x for x in q[::-1])]
            ke=[g(i_,0) for i_ in range(W)]+[g(nu,j) for j in range(1,nv+1)]+[g(i_,nv) for i_ in range(nu-1,-1,-1)]+[g(0,j) for j in range(nv-1,0,-1)]
            for x,y in zip(ke,ke[1:]+ke[:1]): f.append((x,x+n1,y+n1,y))
            PF.append((v,f))
        et(nesne("kanat_"+("L" if s>0 else "R"),PF,m),.0115,.012,9.,.42,None,lambda c,a=av:a)
def boynuz():
    m=mal("boynuz",(.86,.82,.72),.45,1); b=H("C_Head"); PF=[]; P=lambda x,y,z:V((b.x+x*.92,b.y+y,b.z+z-.022))
    for s in (1,-1):
        PF+=[boru([P(s*.085,.0,.17),P(s*.15,.0,.20),P(s*.205,.01,.25),P(s*.20,.0,.33),P(s*.165,-.02,.385)],[.052,.054,.043,.026,.003]),boru([P(s*.15,.0,.19),P(s*.205,-.01,.175),P(s*.255,-.03,.20)],[.038,.026,.003])]
        PF.append(boru([P(s*.05,-.07,.215),P(s*.058,-.095,.27),P(s*.05,-.115,.325)],[.026,.018,.002]))
    PF.append(boru([P(0,-.03,.22),P(0,-.045,.31),P(0,-.02,.41),P(0,.03,.47)],[.040,.034,.020,.002])); et(nesne("boynuzlar",PF,m),.0045,.0014,22.,.18)
def govde_mesh():
    d=bpy.context.evaluated_depsgraph_get(); r=[]
    for o in bpy.data.objects:
        if o.type=='MESH' and o.find_armature(): e=o.evaluated_get(d); me=bpy.data.meshes.new_from_object(e); me.transform(o.matrix_world); r.append((o,me))
    return r
def kaya():
    m=mal("yumru",TEN["kaya"],.7,1); rnd=random.Random(5); PF=[]
    for b,y,r in (("L_UpperArm",(1,.1,.3),.115),("R_UpperArm",(-1,.1,.3),.115)):   # omuz kütlesi
        p=H(b); q=H(b.replace("Upper","Lower")); PF.append(boru([p+V((0,.01,.045)),p.lerp(q,.28)+V(y)*.012,p.lerp(q,.62),q],[r*.80,r*.84,r*.62,r*.44])); e=H(b.replace("UpperArm","Hand")); PF.append(boru([q,q.lerp(e,.35),q.lerp(e,.8),e],[r*.44,r*.54,r*.40,r*.23]))
    PF.append(boru([H("C_Chest")+V((0,.05,-.02)),H("C_UpperChest")+V((0,.085,.04)),H("C_Neck")+V((0,.06,.02))],[.10,.155,.085])); o=nesne("kutle",PF,m); D=[]
    et(o,.009,.0035,9.); from mathutils.bvhtree import BVHTree
    dg=bpy.context.evaluated_depsgraph_get()
    def serp(hedef,n,bol,rmin,rmax):
        K=[];c=[p for p in hedef.polygons if bol(p.center,p.normal)]
        for _ in range(4000):
            if len(K)>=n: break
            p=rnd.choice(c); r=rnd.uniform(rmin,rmax)
            if all((p.center-k).length>(r+q)*1.25 for k,q in K): K.append((p.center.copy(),r)); D.append((p.center.copy(),p.normal.copy(),r))
    serp(o.data,46,lambda c,n:n.z>-.5,.013,.036); kafa=H("C_Head")
    for ob,me in govde_mesh():
        if any(p.center.z>kafa.z+.05 for p in me.polygons): serp(me,9,lambda c,n:c.z>kafa.z+.125 and c.z<kafa.z+.21 and n.y<-.35 and abs(c.x-kafa.x)<.08,.008,.016); break
    Y=[]
    for c,n,r in D: Y.append(boru([c-n*r*.9,c-n*r*.35,c+n*r*.12,c+n*r*.42,c+n*r*.56],[r*1.35,r*1.2,r*.92,r*.5,.001],12))
    y=nesne("yumrular",Y,m); et(y,.0045,.002,30.)
def orumcek():
    m=mal("ek_kol",TEN["orumcek"],.65); G=nesne; kr=mal("sargi",(.035,.035,.04),.8); omz={s:H(s+"_UpperArm") for s in "LR"}
    for k,(ust,alt,ofs) in enumerate((((.92,.10,.30),(.80,-.35,.62),(-.045,.05,-.09)),((.88,.12,-.42),(.72,-.62,-.18),(-.075,.045,-.20)))):
        for s,sg in (("L",1),("R",-1)): kol_yon(s,(sg*ust[0],ust[1],ust[2]),(sg*alt[0],alt[1],alt[2]))
        for o,me in govde_mesh():
            if len(me.vertices)<3000: continue
            for s,sg in (("L",1),("R",-1)):
                ad=[g.index for g in o.vertex_groups if ("_"+s+"_") in g.name and any(x in g.name for x in ("UpperArm","LowerArm","Hand","Index","Middle","Little","Ring","Thumb"))]; w=[sum(g.weight for g in v.groups if g.group in ad) for v in o.data.vertices]
                if max(w)<.5 or len(w)!=len(me.vertices): continue
                kp=[p for p in me.polygons if all(w[i]>.45 for i in p.vertices)]; ix={};vv=[];ff=[]
                for p in kp:
                    q=[]
                    for i in p.vertices:
                        if i not in ix: ix[i]=len(vv); vv.append(me.vertices[i].co+V((sg*ofs[0],ofs[1],ofs[2])))
                        q.append(ix[i])
                    ff.append(tuple(q))
                if not vv: continue
                e=nesne("kol%d%s_%s"%(k,s,o.name[:6]),[(vv,ff)],m); [setattr(p,"use_smooth",True) for p in e.data.polygons]
                a=H(s+"_UpperArm")+V((sg*ofs[0],ofs[1],ofs[2])); b=H(s+"_LowerArm")+V((sg*ofs[0],ofs[1],ofs[2])); h=H(s+"_Hand")+V((sg*ofs[0],ofs[1],ofs[2])); G("sarg%d%s"%(k,s),[boru([b.lerp(h,.35),b.lerp(h,.65),h],[.039,.033,.0265],18)],kr)
                et(G("bag%d%s"%(k,s),[boru([V((a.x-sg*.10,a.y+.0,a.z-.0)),a,a.lerp(b,.25)],[.066,.060,.047],16)],m),.007,.002,20.)
    for s,sg in (("L",1),("R",-1)):   # omuzdan çıkan sivri deri
        kol_yon(s,(sg*.45,-.35,-.80),(sg*-.10,-.95,.15)); p=H(s+"_UpperArm"); et(nesne("diken"+s,[boru([p+V((0,.02,.0)),p+V((sg*.07,.04,.07)),p+V((sg*.16,.07,.17))],[.055,.036,.002]),boru([p+V((sg*.03,.04,-.02)),p+V((sg*.11,.08,.02)),p+V((sg*.19,.12,.06))],[.045,.028,.002])],m),.006,.003,24.)
    b=H("C_Head"); g=mal("goz",(.95,.75,.10),.25); PF=[]
    et(nesne("alin",[boru([b+V((-.032,-.088,.165)),b+V((0,-.103,.168)),b+V((.032,-.088,.165))],[.006,.021,.006])],m),.0035,.001,40.); nesne("ucuncu_goz",[boru([b+V((-.017,-.107,.168)),b+V((0,-.117,.168)),b+V((.017,-.107,.168))],[.001,.010,.001])],g)
    for s in (1,-1): PF.append(boru([b+V((s*.045,-.075,.185)),b+V((s*.056,-.10,.225)),b+V((s*.062,-.10,.265))],[.022,.014,.001]))
    et(nesne("alin_boynuz",PF,m),.004,.002,30.)
def cek(bic):
    sc=bpy.context.scene; sc.render.engine="BLENDER_EEVEE_NEXT"; sc.eevee.taa_render_samples=24; w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.30,.33,.40,1); w.node_tree.nodes["Background"].inputs[1].default_value=.7; sc.view_settings.view_transform='Standard'
    for y,e,r in (((-35,0,35),3.2,(1,.95,.88)),((60,0,200),1.6,(.7,.8,1))):
        l=bpy.data.lights.new("l",'SUN'); l.energy=e; l.color=r; o=bpy.data.objects.new("l",l); o.rotation_euler=[math.radians(q) for q in ((50,0,y[2]) if y[0]<0 else (62,0,y[2]))]; sc.collection.objects.link(o)
    cd=bpy.data.cameras.new("k"); cam=bpy.data.objects.new("k",cd); sc.collection.objects.link(cam); sc.camera=cam; g=bic=="kanat"; cd.lens=50 if g else 55; sc.render.resolution_x=800; sc.render.resolution_y=900
    for i,(a,u,z,mz) in enumerate(((-65,6.0 if g else 3.0,1.5,1.25 if g else .95),(125,6.0 if g else 3.0,1.8,1.25 if g else .95),(-78,1.7,1.65,1.42))):
        c=V((0,0,mz)); cam.location=(u*math.cos(math.radians(a)),u*math.sin(math.radians(a)),z); cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=CIK+"%s_%d.png"%(bic,i); bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=CIK+bic+".blend")
# ---------------- oyuna aktarma: her parça bağlandığı kemiğin köküne göre, oyun uzayı (+X sol, +Y yukarı, +Z ön)
import json
from mathutils.kdtree import KDTree
OY=lambda v:V((v.x,v.z,-v.y))
def cikar(ad,o,kok,ucgen,renk=None,don_=OY):   # renk(co,a)->(r,g,b,a)
    dg=bpy.context.evaluated_depsgraph_get(); me=o.data; at=me.attributes.get("a"); A=[d.value for d in at.data] if at else [.6]*len(me.vertices)
    kd=KDTree(len(me.vertices)); [kd.insert(v.co,i) for i,v in enumerate(me.vertices)]; kd.balance(); n=sum(len(p.vertices)-2 for p in me.polygons)
    if n>ucgen: m=o.modifiers.new("d",'DECIMATE'); m.ratio=ucgen/n; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    me.calc_loop_triangles(); P=[v.co.copy() for v in me.vertices]; ters=don_(V((1,0,0))).cross(don_(V((0,1,0)))).dot(don_(V((0,0,1))))<0
    d={"v":[],"c":[],"i":[]}
    for p in P:
        a=A[kd.find(p)[1]]; q=don_(p-kok); d["v"]+=[round(x,5) for x in q]; d["c"]+=[round(x,4) for x in (renk(p,a) if renk else (a,0,0,0))]
    for t in me.loop_triangles: x=list(t.vertices); d["i"]+=x if ters else [x[0],x[2],x[1]]
    json.dump(d,open(CIK+ad+".json","w")); print("CIKTI",ad,len(P),len(d["i"])//3)
def bul_(n): return bpy.data.objects[n]
def yum(kemik,ad,sart,n,rmin,rmax,ucgen,toh,ek=0):   # T duruşundaki gerçek deriye gömülü yumrular
    rnd=random.Random(toh); K=[]; Y=[]
    c=[(p.center.copy(),p.normal.copy()) for o,me in govde_mesh() for p in me.polygons if sart(p.center,p.normal)]
    for _ in range(6000):
        if len(K)>=n or not c: break
        p,nn=rnd.choice(c); r=rnd.uniform(rmin,rmax)
        if all((p-k).length>(r+q)*1.15 for k,q in K): K.append((p,r)); Y.append(boru([p-nn*r*.9,p-nn*r*.35,p+nn*(r*.2+ek),p+nn*(r*.55+ek),p+nn*(r*.72+ek)],[r*1.3,r*1.2,r*.95,r*.52,.001],12))
    o=et(nesne(ad,Y,bpy.data.materials["ten"]),.0045,.0018,30.); cikar(ad,o,H(kemik),ucgen)
def aktar(b):
    if b=="kanat":
        kanat(); kok=H("C_UpperChest")
        for s,h in ((1,"L"),(-1,"R")):
            av=V((kok.x+s*.50,kok.y+.34,kok.z+.30)); g=V((-.45,0,-.28)).normalized(); a0=math.atan2(-.40,1.04); a1=math.atan2(.60,-.58)
            def rk(p,a):
                q=p-av; q=V((q.x*s,0,q.z)); r=q.length; w=0. if r<.03 or q.normalized().dot(g)>.55 else 1.; ang=math.atan2(q.x,q.z); return (a,min(1,r/1.6)*w,max(0,min(1,(ang-a0)/(a1-a0)))*w,1.)
            cikar("kanat_"+h,bul_("kanat_"+h),kok,11000,rk)
    elif b=="boynuz": boynuz(); cikar("boynuz",bul_("boynuzlar"),H("C_Head"),4200)
    elif b=="kaya":
        k=H("C_Head"); yum("C_Head","kaya_alin",lambda c,n:c.z>k.z+.115 and c.z<k.z+.20 and n.y<-.3 and abs(c.x)<.085,11,.008,.0165,2200,5)
        rnd=random.Random(5)   # onaylanan taslaktaki iri kol: omzu yuvarlak kapanan tek parça et + yumrular (kemik oyunda 1.25 kalınlaşır)
        def kutle(ad,kemik,yol,r,n,ucgen):
            PF=[boru(yol,r,20)]; T=[]
            for _ in range(3000):
                if len(T)>=n: break
                i=rnd.uniform(1,len(yol)-1.6); j=int(i); c=yol[j].lerp(yol[j+1],i-j); rr=r[j]+(r[j+1]-r[j])*(i-j); ek=(yol[j+1]-yol[j]).normalized(); a_=rnd.uniform(-1.9,1.9); nn=(Quaternion(ek,a_)@V((0,-.35,1))); nn=(nn-ek*nn.dot(ek)).normalized(); q=rnd.uniform(.011,.026); p=c+nn*rr
                if all((p-k).length>(q+w)*1.25 for k,w in T): T.append((p,q)); PF.append(boru([p-nn*q*1.1,p-nn*q*.3,p+nn*q*.35,p+nn*q*.7,p+nn*q*.88],[q*1.3,q*1.2,q*.92,q*.5,.001],12))
            cikar(ad,et(nesne(ad,PF,bpy.data.materials["ten"]),.0062,.0024,16.),H(kemik),ucgen)
        for h,s in (("L",1),("R",-1)):
            u=H(h+"_UpperArm"); l=H(h+"_LowerArm"); e=H(h+"_Hand"); X=lambda x,z=0.:V((s*x,.006,z))
            kutle("kaya_ust_"+h,h+"_UpperArm",[u+X(-.055,.020),u+X(-.040,.016),u+X(-.005,.010),u.lerp(l,.24)+X(0,.004),u.lerp(l,.60),l+X(0),l+X(.022)],[.012,.054,.084,.088,.072,.056,.026],13,4200)
            kutle("kaya_alt_"+h,h+"_LowerArm",[l+X(-.034),l+X(-.016),l.lerp(e,.18),l.lerp(e,.42),l.lerp(e,.78),l.lerp(e,.92)],[.016,.050,.064,.066,.052,.042],10,3000)
    elif b=="orumcek":
        for h,s in (("L",1),("R",-1)):   # parmaklar yarı kapalı
            for pr in ("Index","Middle","Ring","Little"):
                for j,an in ((1,42),(2,58),(3,40)):
                    if "J_Bip_%s_%s%d"%(h,pr,j) in arm.pose.bones: don("%s_%s%d"%(h,pr,j),Quaternion(arm.matrix_world.to_3x3().inverted()@V((0,1,0)),math.radians(an*s)))
        PM=("Hand","Index","Middle","Little","Ring","Thumb")
        for o,me in govde_mesh():
            if len(me.vertices)<3000 or len(me.vertices)!=len(o.data.vertices): continue
            for h,s in (("L",1),("R",-1)):
                gi={g.index:g.name for g in o.vertex_groups}; wu=[sum(g.weight for g in v.groups if gi[g.group].endswith(h+"_UpperArm")) for v in o.data.vertices]; wl=[sum(g.weight for g in v.groups if "_"+h+"_" in gi[g.group] and any(x in gi[g.group] for x in ("LowerArm",)+PM)) for v in o.data.vertices]
                if max(wu)<.5 or max(wl)<.5: continue
                for ad,w,kb in (("ust",wu,"_UpperArm"),("alt",wl,"_LowerArm")):
                    ix={};vv=[];ff=[]
                    for p in me.polygons:
                        if any(w[i]<.30 for i in p.vertices): continue
                        for i in p.vertices:
                            if i not in ix: ix[i]=len(vv); vv.append(me.vertices[i].co.copy())
                        ff.append(tuple(ix[i] for i in p.vertices))
                    ob=nesne("kol_%s_%s"%(ad,h),[(vv,ff)],bpy.data.materials["ten"]); kk=H(h+kb); el=H(h+"_Hand"); bm=(lambda v:V((-v.z,v.x,-v.y))) if s>0 else (lambda v:V((v.z,-v.x,-v.y)))
                    B=(el-kk).length
                    cikar("orumcek_%s_%s"%(ad,h),ob,kk,2600,(lambda p,a,kk=kk,ad=ad:(.62,1. if ad=="alt" and .30<abs(p.x-kk.x)/B<.90 else 0.,0,0)),bm)
        sahne("orumcek"); m=mal("ek",TEN["orumcek"],.65); ch=H("C_UpperChest"); PF=[]
        for s in (1,-1):
            p=H("L_UpperArm" if s>0 else "R_UpperArm")+V((-s*.035,.045,.02)); PF+=[boru([p-V((0,.0,.05)),p+V((s*.05,.05,.07)),p+V((s*.13,.10,.18))],[.050,.036,.002]),boru([p+V((0,.02,-.05)),p+V((s*.08,.09,.0)),p+V((s*.18,.15,.05))],[.042,.028,.002])]
        cikar("orumcek_omuz",et(nesne("omuz",PF,m),.006,.0025,26.),ch,2400)
        b_=H("C_Head"); PF=[]
        for s in (1,-1): PF.append(boru([b_+V((s*.045,-.070,.180)),b_+V((s*.057,-.10,.228)),b_+V((s*.064,-.10,.27))],[.023,.014,.001]))
        PF.append(boru([b_+V((-.032,-.086,.165)),b_+V((0,-.101,.168)),b_+V((.032,-.086,.165))],[.006,.020,.006])); cikar("orumcek_alin",et(nesne("alin",PF,m),.0035,.0014,34.),b_,1800)
        cikar("orumcek_goz",nesne("goz",[boru([b_+V((-.017,-.107,.168)),b_+V((0,-.118,.168)),b_+V((.017,-.107,.168))],[.001,.0095,.001])],m),b_,900,lambda p,a:(1.,0,1.,0) if abs(p.x)>.0035 else (.0,0,1.,0))
    elif b=="kemik":   # Kimimaro (refs/juin/Kimimaro_Cursed_Seal_Lv_2.png): sırttan altı dev kemik, kuyruk, avuçtan kemik bıçak, kola sarılı kemik matkap
        m=mal("kemik",(.88,.86,.80),.5); ch=H("C_UpperChest"); PF=[]; KK=[]
        for s in (1,-1):
            Q=lambda x,y,z:V((ch.x+s*x,ch.y+y,ch.z+z))
            for yol,r in (([(.075,.04,.02),(.13,.15,.10),(.225,.24,.30),(.27,.25,.56),(.225,.20,.84),(.13,.13,1.06)],[.070,.076,.070,.058,.036,.003]),
                          ([(.10,.05,-.06),(.20,.15,-.04),(.40,.22,.05),(.62,.22,.13),(.80,.16,.15)],[.056,.062,.054,.036,.003]),
                          ([(.07,.05,-.17),(.16,.16,-.25),(.32,.24,-.40),(.45,.24,-.62),(.50,.17,-.80)],[.052,.058,.050,.034,.003])):
                yol=[Q(*p) for p in yol]; PF.append(boru(yol,r,18,.72)); KK.append(yol[0])
                yk=yol[0].lerp(yol[1],.5); PF.append(boru([yol[0],yk,yol[1],yol[1].lerp(yol[2],.22)],[r[0]*1.25,r[1]*1.38,r[1]*1.22,r[1]*.9],16))
        cikar("kemik_sirt",et(nesne("sirt",PF,m),.0085,.0028,13.),ch,9000,lambda p,a:(a,min(1,min((p-q).length for q in KK)/.5),0,0))
        hp=H("C_Hips"); T=[hp+V(q) for q in ((0,.06,.02),(0,.20,-.05),(0,.42,-.22),(0,.68,-.36),(0,.95,-.36),(0,1.18,-.22),(0,1.30,-.02))]; R_=[.060,.072,.066,.055,.042,.026,.004]; PF=[boru(T,R_,18)]
        for i in range(5):
            for q in (.0,.5): c=T[i].lerp(T[i+1],q); r=R_[i]+(R_[i+1]-R_[i])*q; e=(T[i+1]-T[i]).normalized(); u=e.cross(V((1,0,0))).normalized(); u=u if u.z>0 else -u; PF.append(boru([c+u*r*.5,c+u*r*1.05,c+u*r*1.5+e*r*.7],[r*.55,r*.36,.002],10))
        cikar("kemik_kuyruk",et(nesne("kuyruk",PF,m),.0075,.0035,18.),hp,4200,lambda p,a:(a,0,max(0,min(1,(p.y-hp.y-.08)/1.2)),0))
        for h,s in (("L",1),("R",-1)):
            e=H(h+"_Hand"); X=lambda x,y=0.,z=0.:e+V((s*x,y,z))
            cikar("kemik_bicak_"+h,et(nesne("bicak"+h,[boru([X(.045,0,-.012),X(.12,0,-.030),X(.26,-.004,-.034),X(.40,-.012,-.022)],[.016,.021,.016,.0015],14,.6)],m),.0035,.0012,40.),e,900,lambda p,a:(a,1.,0,0))
        e=H("R_Hand"); X=lambda x,y=0.,z=0.:e+V((-x,y,z)); PF=[boru([X(-.17),X(-.10),X(.06),X(.26),X(.46),X(.62)],[.052,.088,.104,.074,.036,.002],22)]
        for f0 in (0.,2.094,4.189):   # burgu yivleri
            S=[];SR=[]
            for i in range(20): t=i/19; x=-.13+.72*t; rr=(.090+.016*math.sin(min(1,t*3)*math.pi/2))*(1-t)**.85+.002; an=f0+t*9.5; S.append(X(x,rr*math.cos(an),rr*math.sin(an))); SR.append(.020*(1-t)+.002)
            PF.append(boru(S,SR,8))
        cikar("kemik_matkap",et(nesne("matkap",PF,m),.0055,.0014,22.),e,4200,lambda p,a:(a,1.,0,0))
    elif b=="patlama":   # mührün kara-mor chakrası: bedenden burularak kalkan yassı diller; renk = (kenar, boy payı, evre, 0)
        rnd=random.Random(21); v=[];f=[];C=[]
        for k in range(17):
            a=k*2.4; r=.24+.10*rnd.random(); h=1.5+1.1*rnd.random(); ev=rnd.random(); tur=1.2+.9*rnd.random(); n0=len(v); n=22
            for i in range(n+1):
                t=i/n; aa=a+tur*t*1.05; rr=r+.34*math.sin(t*math.pi)*(.6+.6*ev)+.05*t; c=V((rr*math.cos(aa),rr*math.sin(aa),h*t)); en=.215*math.sin(min(1,t*1.12)*math.pi)**.7*(1-.45*t); y=V((-math.sin(aa),math.cos(aa),.35))
                for j in range(5): w=j/4*2-1; q=c+y*en*w+V((math.cos(aa),math.sin(aa),0))*en*.45*(1-w*w); v.append(q); C.append((abs(w),t,ev,0))
            for i in range(n):
                for j in range(4): x=n0+i*5+j; f.append((x,x+1,x+6,x+5))
        d={"v":[round(x,4) for p in v for x in OY(p)],"c":[round(x,4) for q in C for x in q],"i":[x for q in f for x in (q[0],q[2],q[1],q[0],q[3],q[2])]}; json.dump(d,open(CIK+"patlama.json","w")); print("CIKTI patlama",len(v))
AK="aktar" in sys.argv
for b in SEC:
    sahne(b if b in TEN else "kanat")
    if AK: aktar(b); print("AKTAR_OK",b); continue
    if b!="orumcek":
        for s,sg in (("L",1),("R",-1)): kol_yon(s,(sg*.42,.05,-.9),(sg*.25,-.25,-.93))
    globals()[b](); cek(b); print("JUIN_OK",b)
