"""Plan temizligi: birbirine 2.4 m'den fazla giren iki evden kucugu, binaya giren lamba / esya / agac kalkar. Oda, Kage binasi ve gecit ucu olan bina kalir.
sehir_ortak.yaz kullanir; elle: python plan/temizle.py <koy> ..."""
import json,math,sys,collections
K='D:/Naruto 3D Game/'; O=json.load(open(K+'plan/glb_olcu.json')); W=K+'godot/data/world/sehir/'
def obb(ad,x,z,r,p=0.):
    if ad not in O: return None
    _,x0,x1,y0,y1,z0,z1=O[ad]; c,s=math.cos(r),math.sin(r)
    return [(x+a*c+b*s, z-a*s+b*c) for a,b in ((x0+p,z0+p),(x1-p,z0+p),(x1-p,z1-p),(x0+p,z1-p))],(y0,y1)
def sat(A,B):
    m=1e9
    for P in (A,B):
        for i in range(4):
            ex,ez=P[(i+1)%4][0]-P[i][0],P[(i+1)%4][1]-P[i][1]; l=math.hypot(ex,ez) or 1; nx,nz=-ez/l,ex/l
            a=[q[0]*nx+q[1]*nz for q in A]; b=[q[0]*nx+q[1]*nz for q in B]; d=min(max(a),max(b))-max(min(a),min(b))
            if d<=0: return 0
            m=min(m,d)
    return m
def ic(P,x,z):
    s=[(P[(i+1)%4][0]-P[i][0])*(z-P[i][1])-(P[(i+1)%4][1]-P[i][1])*(x-P[i][0]) for i in range(4)]; return all(v>0 for v in s) or all(v<0 for v in s)
def temizle(d):
    B=[(e[0],e[1],e[2],obb(*e[:4])) for e in d['yapi']]; G=collections.defaultdict(list)
    for i,b in enumerate(B): G[int(b[1]//40),int(b[2]//40)].append(i)
    yak=lambda x,z:[i for a in (-1,0,1) for c in (-1,0,1) for i in G.get((int(x//40)+a,int(z//40)+c),()) if B[i][3]]
    sabit=[(o[1],o[2],3.) for o in d.get('oda',{}).values()]+([(d['kage'][1],d['kage'][2],3.)] if d.get('kage') else [])+[(g[q],g[q+1],14.) for g in d.get('gecit',()) for q in (0,3)]
    sb=[any(math.hypot(b[1]-x,b[2]-z)<r for x,z,r in sabit) for b in B]
    boy=lambda b:(O[b[0]][2]-O[b[0]][1])*(O[b[0]][6]-O[b[0]][5]); sil=set(); C=[]
    for i,b in enumerate(B):
        for k in (yak(b[1],b[2]) if b[3] else ()):
            if k>i:
                m=sat(b[3][0],B[k][3][0])
                if m>2.4: C.append((m,i,k))
    for m,i,k in sorted(C,reverse=True):
        if i in sil or k in sil: continue
        a=[q for q in sorted((i,k),key=lambda q:boy(B[q])) if not sb[q]]
        if a: sil.add(a[0])
    n=(len(d['yapi']),len(d['esya']),len(d['agac'])); d['yapi']=[e for i,e in enumerate(d['yapi']) if i not in sil]
    ici=lambda e:not e[0].endswith('rain_gutter') and any(k not in sil and ic(B[k][3][0],e[1],e[2]) for k in yak(e[1],e[2]))
    if d.get('kage'):   # lider binasinin onu acik: agac kapatmaz
        _,kx,kz,ky=d['kage'][:4]; ol=lambda e:(lambda a,b:abs(a)<24 and -4<b<46)((e[1]-kx)*math.cos(ky)-(e[2]-kz)*math.sin(ky),(e[1]-kx)*math.sin(ky)+(e[2]-kz)*math.cos(ky)); d['agac']=[e for e in d['agac'] if not ol(e)]
    d['esya']=[e for e in d['esya'] if not ici(e)]; d['agac']=[e for e in d['agac'] if not ici(e)]
    print('temizlik: ev -%d esya -%d agac -%d'%(n[0]-len(d['yapi']),n[1]-len(d['esya']),n[2]-len(d['agac']))); return d


TK=dict(soguk=['konoha_life_firewood','crates_barrels','npc_st_supply_stack','konoha_life_crates_sacks','stone_toro','konoha_life_firewood'],
    kiyi=['crates_barrels','konoha_life_rain_barrel','npc_st_supply_stack','npc_st_fish_table','konoha_life_potted_bamboo','konoha_life_crates_sacks'],
    orman=['konoha_life_veg_box','crates_barrels','konoha_life_firewood','konoha_life_potted_bamboo','planter_bonsai','konoha_life_rain_barrel'],
    kent=['konoha_life_rain_barrel','crates_barrels','konoha_life_crates_sacks','konoha_life_potted_bamboo','planter_bonsai','konoha_life_crates_sacks'])
TEZ=['konoha_market_stall_a','konoha_market_stall_b','konoha_market_stall_c']
def sokak(d,ad):   # sokak kenari esyasi (evin onune yasli) + ana meydana iki yay pazar tezgahi; kapi onleri ve sokak ortasi bos kalir
    import random
    if d.get('sokak_esya'): return d
    R=random.Random(ad+'sokak'); T=TK[dict(tetsu='soguk',shimo='soguk',nami='kiyi',uzushio='kiyi',oto='kent').get(ad,'orman')]; E=d['esya']; n0=len(E)
    B=[obb(*e[:4],p=-.7) for e in d['yapi']]; G=collections.defaultdict(list)
    for i,e in enumerate(d['yapi']):
        if B[i]: G[int(e[1]//40),int(e[2]//40)].append(i)
    yap=lambda x,z:any(ic(B[i][0],x,z) for a in (-1,0,1) for c in (-1,0,1) for i in G.get((int(x//40)+a,int(z//40)+c),()))
    S=collections.defaultdict(list)
    for P,hw,*_ in d['yol']:
        for a in P: S[int(a[0]//20),int(a[1]//20)].append((a[0],a[1],hw))
    yolda=lambda x,z,m:any(math.hypot(q[0]-x,q[1]-z)<q[2]+m for a in (-1,0,1) for c in (-1,0,1) for q in S.get((int(x//20)+a,int(z//20)+c),()))
    KP=[(o[1]+math.sin(o[3])*k,o[2]+math.cos(o[3])*k) for o in d.get('oda',{}).values() for k in (2.,7.)]+[(d['kage'][1]+math.sin(d['kage'][3])*k,d['kage'][2]+math.cos(d['kage'][3])*k) for k in (3.,10.)]
    SU=[(q[0],q[1],q[3]+5) for D in d.get('dere',()) for q in D[::3]]; GE=[(g[q],g[q+1]) for g in d.get('gecit',()) for q in (0,3)]
    acik=lambda x,z,r:all(math.hypot(e[1]-x,e[2]-z)>r for e in E) and all(math.hypot(a-x,b-z)>5 for a,b in KP) and all(math.hypot(a-x,b-z)>9 for a,b in GE) and all(math.hypot(a-x,b-z)>w for a,b,w in SU) and all(math.hypot((x-g[0])/g[3],(z-g[1])/g[4])>1.03 for g in d.get('gol',()))
    r_=max(abs(v) for P,*_ in d['yol'] for a in P for v in a)
    for P,hw,*_ in d['yol']:
        s=R.uniform(4,12)
        for a,b in zip(P,P[1:]):
            l=math.dist(a,b); s-=l
            if s>0 or l<.01: continue
            s=R.uniform(9,17); yn=R.choice((-1,1)); t=((b[0]-a[0])/l,(b[1]-a[1])/l)
            for yn in (yn,-yn):
                x,z=a[0]-t[1]*yn*(hw+1.5),a[1]+t[0]*yn*(hw+1.5)
                if yolda(x,z,.9) or yap(x,z) or not acik(x,z,5.): continue
                yak=any(yap(x-t[1]*yn*k,z+t[0]*yn*k) for k in (2.,4.,7.))   # arkasinda ev olan yer: ev esyasi
                if not yak and R.random()<.75: continue
                E.append([R.choice(T),round(x,2),round(z,2),round(math.atan2(t[1]*yn,-t[0]*yn)+R.uniform(-.2,.2),3)]); break
    for m in d['meydan']:
        if m[0]=='ana' and min(m[3],m[4])>11:
            for yn in (-1,1):
                for k in (-1,0,1):
                    x,z=m[1]+yn*m[3]*.52,m[2]+k*m[4]*.42
                    if acik(x,z,5.5) and not yap(x,z): E.append([TEZ[(k+1+(yn>0))%3],round(x,2),round(z,2),round(-yn*math.pi/2,3)])
    d['sokak_esya']=len(E)-n0; print(ad,'sokak esyasi +%d'%(len(E)-n0)); return d


if __name__=='__main__' and sys.argv[1]=='sokak':
    for v in sys.argv[2:]:
        p=W+v+'.json'; d=sokak(json.load(open(p,encoding='utf8')),v); json.dump(d,open(p,'w',encoding='utf8'),separators=(',',':'),ensure_ascii=False)
    sys.exit()
if __name__=='__main__':
    for v in sys.argv[1:]:
        p=W+v+'.json'; d=temizle(json.load(open(p,encoding='utf8'))); json.dump(d,open(p,'w',encoding='utf8'),separators=(',',':'),ensure_ascii=False); print(v)
