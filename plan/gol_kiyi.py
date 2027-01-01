# Haritanin gollerini canaklarina oturtur (2026-12-30: su yuzeyi dikdortgendi, koseleri alcak cayirin ustune tasiyordu).
# 1) tasan golun kotu canagin tutabildigi yere iner  2) kiyisi gercek su sekline gore yazilir (gol[5]: merkezden 64 yone oran, 0-1)
# parsel.py / parsel_el_yaz.py haritayi yeniden yazinca bundan sonra kosulur:  python plan/gol_kiyi.py [--yaz]
import sys,os,json,zlib,math,heapq,shutil,numpy as np
sys.stdout.reconfigure(encoding='utf8')
D='godot/data/world/parsel/'; YAZ='--yaz' in sys.argv; N=64
I=json.load(open(D+'parsel.json',encoding='utf8')); B=I['boyut']; n=I['n']; nn=n*n; X0,Z0=I['x0'],I['z0']
K={tuple(map(int,k['k'])):k for k in I['kare']}; C={}
F={}
def ham(k):
    f=int(k['f'])
    if f not in F: F[f]=open(D+'kare_%02d.bin'%f,'rb')
    F[f].seek(int(k['o'])); r=F[f].read(int(k['l']))
    try: return zlib.decompress(r),15
    except zlib.error: return zlib.decompress(r,-15),-15
def coz(a):
    if a in C: return C[a]
    k=K.get(a)
    if k is None: C[a]=None; return None
    p=np.frombuffer(ham(k)[0],np.uint8,2*nn).astype(np.int64); z=(p[:nn]|(p[nn:]<<8)).reshape(n,n); d=(z>>1)^(-(z&1))
    d[:,0]=np.cumsum(d[:,0]); C[a]=((np.cumsum(d,1)&65535)*.02-100).astype(np.float32); return C[a]
def H(x,z):
    a=(math.floor((x-X0)/B),math.floor((z-Z0)/B)); h=coz(a)
    if h is None: return -100.
    u=(x-X0-a[0]*B)/4; v=(z-Z0-a[1]*B)/4; i=min(int(u),n-2); j=min(int(v),n-2); fu,fv=u-i,v-j
    return float(h[j,i]*(1-fu)*(1-fv)+h[j,i+1]*fu*(1-fv)+h[j+1,i]*(1-fu)*fv+h[j+1,i+1]*fu*fv)
DR={}
for k in I['kare']:
    for d in k['dere']:
        for a,b in zip(d,d[1:]):
            m=max(1,int(math.hypot(b[0]-a[0],b[1]-a[1])/3))
            for t in range(m+1):
                e=[a[i]+(b[i]-a[i])*t/m for i in range(4)]; DR.setdefault((int(e[0]//64),int(e[1]//64)),[]).append(e)
def dere(x,z):
    q=None
    for i in(-1,0,1):
        for j in(-1,0,1):
            for e in DR.get((int(x//64)+i,int(z//64)+j),()):
                if (e[0]-x)**2+(e[1]-z)**2<=(e[3]+1)**2 and (q is None or e[2]>q): q=e[2]
    return q
def isle(g):
    x,z,y0,rx,rz=map(float,g[:5]); y=y0; s=max(1.5,rx/60); A,E={},{}
    def h(i,j):   # tasma icin: ayni kottaki dere kapali sayilir (gol dereye baglanir)
        if (i,j) not in A:
            v=H(x+i*s,z+j*s); E[i,j]=v; q=dere(x+i*s,z+j*s) if v<y0 else None; A[i,j]=v if q is None else max(v,min(q,y0+1))
        return A[i,j]
    nx,nz=int(rx/s/3)+1,int(rz/s/3)+1; c=min((h(i,j),i,j) for i in range(-nx,nx+1) for j in range(-nz,nz+1)); dip=c[0]
    Q=[c]; G={c[1:]}; tas=999.
    while Q:
        v,i,j=heapq.heappop(Q)
        if v>y0+.05: break
        if (i*s/rx)**2+(j*s/rz)**2>=1: tas=v; break
        for a,b in((1,0),(-1,0),(0,1),(0,-1)):
            t=(i+a,j+b)
            if t not in G: G.add(t); heapq.heappush(Q,(max(v,h(*t)),)+t)
    if tas<y0-.05: y=tas-.12
    if y-dip<.35: return None,y0-y,None
    Q=[c[1:]]; S={c[1:]}     # su kutlesi: merkeze bagli, su altinda, oval icinde
    while Q:
        i,j=Q.pop()
        for a,b in((1,0),(-1,0),(0,1),(0,-1)):
            t=(i+a,j+b)
            if t in S or (t[0]*s/rx)**2+(t[1]*s/rz)**2>=1: continue
            h(*t)
            if E[t]<y: S.add(t); Q.append(t)
    P=[]
    for q in range(N):
        a=2*math.pi*q/N; ca,sa=math.cos(a),math.sin(a); L=1/math.sqrt((ca/rx)**2+(sa/rz)**2); son=0.
        for m in range(int(L/s*2)+1):
            r=m*s*.5
            if (round(r*ca/s),round(r*sa/s)) in S: son=r
        P.append(min(1.,(son+s*1.2)/L))
    P=[max(P[q-1],P[q],P[(q+1)%N]) if P[q]>.9 else P[q] for q in range(N)]
    return y,y0-y,P
def kenar(g,q,r):
    a=2*math.pi*q/N; ca,sa=math.cos(a),math.sin(a); L=r/math.sqrt((ca/g[3])**2+(sa/g[4])**2); return H(g[0]+ca*L,g[1]+sa*L)
say=dict(gol=0,inen=0,kuru=0,sekilli=0); DEG={}
for ki,k in enumerate(I['kare']):
    yeni=[]
    for g in k['gol']:
        say['gol']+=1; y,d,P=isle(g)
        if d>.01 or y is None: DEG.setdefault(ki,[]).append((list(map(float,g[:5])),y)); say['inen']+=1
        if y is None: say['kuru']+=1; continue
        e=list(g[:5]); e[2]=round(y,2)
        acik=any(P[q]<.97 and kenar(g,q,r)<y+.1 for q in range(N) for r in(.85,.93,1.))
        if acik: e.append([round(v,2) for v in P]); say['sekilli']+=1
        yeni.append(e)
    k['gol']=yeni
print(say)
# suyun kotuna konmus esya (kamis, iskele, kayik) suyla iner; suyu cok inen golun iskelesi / kayigi kalkar
EL={}
for ki,L in DEG.items():
    for g,y in L:
        a0,b0=[math.floor((g[q]-g[3+q]*1.1-o)/B) for q,o in((0,X0),(1,Z0))]; a1,b1=[math.floor((g[q]+g[3+q]*1.1-o)/B) for q,o in((0,X0),(1,Z0))]
        for a in range(a0,a1+1):
            for b in range(b0,b1+1):
                if (a,b) in K: EL.setdefault((a,b),[]).append((g,y))
YB={}; es=[0,0]
for a,L in EL.items():
    k=K[a]; p,w=ham(k); p=bytearray(p); ad=int(k['buyuk'])+int(k['kucuk'])
    if ad==0: continue
    q=nn*6; al=lambda c: np.frombuffer(bytes(p[q+ad*2*c:q+ad*2*c+ad]),np.uint8).astype(int)|(np.frombuffer(bytes(p[q+ad*(2*c+1):q+ad*(2*c+1)+ad]),np.uint8).astype(int)<<8)
    t=al(0); ex=al(1)/43.+X0+a[0]*B-200; ez=al(2)/43.+Z0+a[1]*B-200; ey=al(3)*.02-100; ey2=ey.copy()
    for g,y in L:
        m=((ex-g[0])/g[3])**2+((ez-g[1])/g[4])**2<1.12; m&=np.abs(ey-g[2])<1.0
        for i in np.where(m)[0]:
            nm=I['ad'][t[i]]; yer=H(ex[i],ez[i]); isk=any(s in nm for s in('dock','jetty','boat','iskele','kayik','sandal'))
            if isk and (y is None or g[2]-y>1.2): ey2[i]=max(yer-60,-99); es[1]+=1
            else: ey2[i]=max(yer,ey[i]-(g[2]-(y if y is not None else yer))); es[0]+=1
    v=np.clip(np.round((ey2+100)*50),0,65535).astype(int); c=3; p[q+ad*2*c:q+ad*2*c+ad]=(v&255).astype('u1').tobytes(); p[q+ad*(2*c+1):q+ad*(2*c+1)+ad]=(v>>8).astype('u1').tobytes()
    o=zlib.compressobj(9,zlib.DEFLATED,w); YB[a]=o.compress(bytes(p))+o.flush()
print('esya inen',es[0],'kalkan iskele',es[1],'kare',len(YB))
if YAZ:
    dos={}
    for k in I['kare']: dos.setdefault(int(k['f']),[]).append(k)
    for f,L in sorted(dos.items()):
        if not any(tuple(map(int,k['k'])) in YB for k in L): continue
        L.sort(key=lambda k:int(k['o'])); out=bytearray()
        for k in L:
            a=tuple(map(int,k['k']))
            if a in YB: b=YB[a]
            else: F.setdefault(f,open(D+'kare_%02d.bin'%f,'rb')); F[f].seek(int(k['o'])); b=F[f].read(int(k['l']))
            k['o']=len(out); k['l']=len(b); out+=b
        open(D+'kare_%02d.yeni'%f,'wb').write(out)
    for f in F.values(): f.close()
    for f in dos:
        if os.path.exists(D+'kare_%02d.yeni'%f): os.replace(D+'kare_%02d.yeni'%f,D+'kare_%02d.bin'%f)
    json.dump(I,open(D+'parsel.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':')); print('YAZILDI')
