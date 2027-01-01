"""Kumogakure yaya ağı: her tepede köprü başlarını, meydanı ve merdiven ağızlarını binaların arasından bağlayan yürüyüş yolları.
Girdi data/world/kumo_plan.json + kumo_geo.json (tepeler, köprüler, binalar) -> data/world/sehir/kumo_yaya.json (köy kökenine göre x, z).
Yalnız sokak kalabalığı okur (scripts/world/kalabalik.gd); haritaya yol çizmez. Plan değişince yeniden çalıştır: python plan/kumo_yaya.py [--resim]"""
import json,math,heapq,sys
import numpy as np
from scipy.ndimage import distance_transform_edt
K='D:/Naruto 3D Game/godot/data/world/'
P=json.load(open(K+'kumo_plan.json',encoding='utf8')); G=json.load(open(K+'kumo_geo.json',encoding='utf8'))
FP=json.load(open(K+'sehir/kumo_olcu.json',encoding='utf8'))['FP']
KUCUK={'kumo_lamp':.45,'kumo_bench':1.0,'kumo_planter':.9,'kumo_water_tank':2.0,'kumo_signpost':.5,'kumo_stall_meat':2.2,'kumo_stall_fruit':2.2,
 'kumo_stall_cloth':2.2,'kumo_market_stall':2.2,'kumo_raikage_tower':20.0,'kumo_gate':0.0,'kumo_needle_top_platform':0.0}
def cap(b):
    if 'm' in b and b['m'] in FP: f=FP[b['m']]; return max(f[1]-f[0],f[2]-f[3])/2*float(b.get('ms',1))+.5
    return KUCUK.get(b['a'],6.5)*float(b.get('s',1))
def kenar(n,a):
    sh=n['sh']; t=(a%math.tau)/math.tau*len(sh); i=int(t)%len(sh); f=t-math.floor(t); return n['r']*(sh[i]*(1-f)+sh[(i+1)%len(sh)]*f)
yol=[]; ozet=[]
for n in P['needles']:
    R=int(n['r']*1.25)+3; s=2*R+1; X,Z=np.meshgrid(np.arange(-R,R+1),np.arange(-R,R+1))
    d=np.hypot(X,Z); A=np.arctan2(Z,X); sn=np.vectorize(lambda a:kenar(n,a))(A)
    ac=d<sn*.985-1.2
    for b in P['b']:
        r=cap(b)
        if r>0 and abs(b['x']-n['x'])<R+r and abs(b['z']-n['z'])<R+r: ac&=np.hypot(X-(b['x']-n['x']),Z-(b['z']-n['z']))>r
    for t in P.get('agac',[]):
        if abs(t[1]-n['x'])<R and abs(t[2]-n['z'])<R and abs(t[5]-n['h'])<6: ac&=np.hypot(X-(t[1]-n['x']),Z-(t[2]-n['z']))>.7
    uc=[]
    for L in G['links']:
        for k,p in (('a','p0'),('b','p1')):
            q=L[p]
            if L[k]==n['id'] and abs(q[1]-n['h'])<2.5: uc.append((q[0]-n['x'],q[2]-n['z']))
    for w in G['ws']:
        if w['n']==n['id'] and abs(w['top'][1]-n['h'])<2.5: uc.append((w['top'][0]-n['x'],w['top'][2]-n['z']))
    if n['id']=='market': uc.append((P['gate']['to'][0]-n['x'],P['gate']['to'][1]-n['z']))
    D=distance_transform_edt(ac)
    ic=np.where(d<n['r']*.55,D-d*.05,-1); m=np.unravel_index(ic.argmax(),ic.shape)
    if D[m]<1.5: ozet.append((n['id'],'yer yok')); continue
    mey=(m[1]-R,m[0]-R)
    def yakin(q):   # uç noktaya en yakın yürünebilir hücre
        dd=np.where(D>=1.0,np.hypot(X-q[0],Z-q[1]),1e9); i=np.unravel_index(dd.argmin(),dd.shape); return (int(i[0]),int(i[1])),dd[i]
    def ara(a,b):
        o=[(0,a)]; g={a:0.0}; on={}
        while o:
            f,c=heapq.heappop(o)
            if c==b:
                y=[c]
                while c in on: c=on[c]; y.append(c)
                return y[::-1]
            for dy in (-1,0,1):
                for dx in (-1,0,1):
                    e=(c[0]+dy,c[1]+dx)
                    if (dy or dx) and 0<=e[0]<s and 0<=e[1]<s and D[e]>=1.0:
                        y=g[c]+math.hypot(dx,dy)*(1+4/D[e])
                        if y<g.get(e,1e18): g[e]=y; on[e]=c; heapq.heappush(o,(y+math.hypot(e[0]-b[0],e[1]-b[1]),e))
        return None
    def ekle(a,b,on=None,son=None):
        y=ara(a,b)
        if not y or len(y)<5: return 0
        Q=[(c[1]-R,c[0]-R) for c in y]; g=[min(D[c],4.0) for c in y]
        for _ in range(3): Q=[Q[0]]+[((Q[i-1][0]+Q[i][0]*2+Q[i+1][0])/4,(Q[i-1][1]+Q[i][1]*2+Q[i+1][1])/4) for i in range(1,len(Q)-1)]+[Q[-1]]
        T=[Q[0]]
        for q in Q[1:-1]:
            if math.dist(q,T[-1])>=3.5: T.append(q)
        T.append(Q[-1])
        if on: T=[on]+T
        if son: T=T+[son]
        hw=float(np.percentile(g,25)); yol.append({'hw':round(max(1.0,hw),1),'ana':n['kind'] in ('market','center','raikage'),'pts':[[round(q[0]+n['x'],1),round(q[1]+n['z'],1)] for q in T]}); return 1
    M=yakin(mey)[0]; U=[(q,)+yakin(q) for q in uc]; say=0
    U=[u for u in U if u[2]<9]
    for q,h,_ in U: say+=ekle(M,h,None,q)
    # çevre halkası: köprü başları sırayla (az köprülü tepede dört yön noktası)
    H=[h for _,h,_ in sorted(U,key=lambda u:math.atan2(u[0][1],u[0][0]))]
    if len(H)<4 and n['r']>=30:
        for k in range(4):
            a=k*math.pi/2+.4; h,u=yakin((math.cos(a)*n['r']*.72,math.sin(a)*n['r']*.72))
            if u<8: H.append(h)
        H.sort(key=lambda h:math.atan2(h[0]-R,h[1]-R))
    for a,b in zip(H,H[1:]+H[:1]):
        if a!=b: say+=ekle(a,b)
    ozet.append((n['id'],len(U),say))
nt=len(yol)
for L in G['links']:
    a,b=L['p0'],L['p1']; yol.append({'hw':1.0,'ana':False,'pts':[[round(a[0]+(b[0]-a[0])*t/4,1),round(a[2]+(b[2]-a[2])*t/4,1)] for t in range(5)]})
json.dump({'yol':yol},open(K+'sehir/kumo_yaya.json','w',encoding='utf8'),separators=(',',':'))
boy=sum(math.dist(p,q) for y in yol for p,q in zip(y['pts'],y['pts'][1:]))
print('tepe yolu',nt,'köprü',len(yol)-nt,'toplam',int(boy),'m'); print([o for o in ozet if o[1]=='yer yok' or o[-1]==0])
if '--resim' in sys.argv:
    from PIL import Image,ImageDraw
    k=1.2; im=Image.new('RGB',(1600,1400),(40,44,52)); d=ImageDraw.Draw(im); f=lambda x,z:(800+x*k,640+z*k)
    for n in P['needles']: d.polygon([f(n['x']+math.cos(a/36*math.pi)*kenar(n,a/36*math.pi),n['z']+math.sin(a/36*math.pi)*kenar(n,a/36*math.pi)) for a in range(72)],fill=(120,128,120))
    for b in P['b']: r=cap(b); x,y=f(b['x'],b['z']); d.ellipse((x-r*k,y-r*k,x+r*k,y+r*k),fill=(70,60,90))
    for y in yol: d.line([f(*q) for q in y['pts']],fill=(255,200,80) if y['ana'] else (255,130,90),width=2)
    im.save('D:/Naruto 3D Game/_tmp/kumo_yaya.png')
