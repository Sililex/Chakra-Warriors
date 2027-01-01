# Konoha kapisinin onundeki vadinin bos cayirlarini orman yapar (2026-12-30 kullanici: "koyun cikisi orman degil").
# plan/blender/vadi_oyun.py bolgeyi yeniden yazinca bundan sonra kosulur:  python plan/vadi_orman.py
# Acik kalan: yol, patika, celtik, ciftlik evleri, dere kiyisi, kapi onundeki kucuk meydan. Yol boyunda dev Konoha agaclari.
import json,math,random,sys,numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
sys.stdout.reconfigure(encoding='utf8')
D='godot/data/world/manzara/konoha_kapi'; j=json.load(open(D+'.json',encoding='utf8')); n=j['n']; b=open(D+'.bin','rb').read()
if j.get('orman2'): print('zaten ormanli'); sys.exit()
H=np.frombuffer(b[:n*n*4],np.float32).reshape(n,n); M=np.frombuffer(b[n*n*4:],np.uint8).reshape(n,n,4).copy(); X0,Z0,rs=j['x0'],j['z0'],j['res']
R=random.Random(1230); BUYUK=('flora_','tree_','willow','pine'); KUC=('flora_granit','flora_shrub','gc_','rice_','reed_','bush_')
agac=[(e[1],e[3]) for e in j['yer'] if e[0].startswith(BUYUK) and not e[0].startswith(KUC)]
yapi=[(e[1],e[3]) for e in j['yer'] if not e[0].startswith(BUYUK+KUC)]; ev=[(e[1],e[3]) for e in j['yer'] if 'farmhouse' in e[0] or 'home' in e[0] or 'teahouse' in e[0] or 'neighbourhood' in e[0] or 'stand' in e[0]]
sik=lambda L: [(a[0]+(c[0]-a[0])*t/6,a[1]+(c[1]-a[1])*t/6) for a,c in zip(L,L[1:]) for t in range(6)]
KY,KP,KE,KV=cKDTree(sik(j['yol'])),cKDTree(sik(j['patika'])),cKDTree(yapi),cKDTree(ev); SU=j['su']; KS=cKDTree([(p[0],p[1]) for p in SU]); G=j['gol']
def ix(x,z): return min(n-1,max(0,int((z-Z0)/rs))),min(n-1,max(0,int((x-X0)/rs)))
def h(x,z):
    u,v=(x-X0)/rs,(z-Z0)/rs; a,c=min(int(u),n-2),min(int(v),n-2); u-=a; v-=c
    return float(H[c,a]*(1-u)*(1-v)+H[c,a+1]*u*(1-v)+H[c+1,a]*(1-u)*v+H[c+1,a+1]*u*v)
eg=np.hypot(*np.gradient(H,rs)); tar=nd.binary_dilation((M[...,2]>60)|np.isin(np.arange(n*n).reshape(n,n),[ix(e[1],e[3])[0]*n+ix(e[1],e[3])[1] for e in j['yer'] if e[0]=='rice_paddy_plants']),iterations=4)
gur=nd.gaussian_filter(np.random.default_rng(5).random((n,n)),9); gur=(gur-gur.min())/(gur.max()-gur.min())
def olur(x,z,r):
    if not (X0+3<x<X0+j['boyut']-3 and Z0+6<z<Z0+j['boyut']-3): return False
    a=ix(x,z)
    if tar[a] or eg[a]>.9: return False
    y=KY.query((x,z))[0]; my=9.5+5*gur[a]+(16 if z<Z0+62 else 0)
    if y<my+r*.5 or KP.query((x,z))[0]<5+r*.4 or KE.query((x,z))[0]<8+r*.6 or KV.query((x,z))[0]<17: return False
    d,i=KS.query((x,z))
    if d<SU[i][3]/2+4+r*.4: return False
    return ((x-G[0])/(G[3]+8))**2+((z-G[1])/(G[4]+8))**2>1
hucre={}
def bos(x,z,r):
    a,c=int(x//16),int(z//16); return all((x-p[0])**2+(z-p[1])**2>(max(r,p[2]))**2 for i in(-1,0,1) for k in(-1,0,1) for p in hucre.get((a+i,c+k),()))
def ek(x,z,r): hucre.setdefault((int(x//16),int(z//16)),[]).append((x,z,r))
for x,z in agac: ek(x,z,8.5)
yeni=[]; say={}
def koy(ad,x,z,s,dz): yeni.append([ad,round(x,2),round(h(x,z)+dz,2),round(z,2),round(R.uniform(0,6.28),3),round(s,3)]); say[ad]=say.get(ad,0)+1
# 1) yol boyunda dev agaclar
for _ in range(6000):
    x,z=R.uniform(X0,X0+1120),R.uniform(Z0,Z0+1120); y=KY.query((x,z))[0]
    if 17<y<85 and olur(x,z,13) and all((x-p[1])**2+(z-p[3])**2>34**2 for p in yeni) and bos(x,z,9.5): koy(R.choice(('tree_konoha_giant_a','tree_konoha_giant_c')),x,z,R.uniform(.75,1.05),-.6); ek(x,z,14)
# 2) orman: acik alana komsu ormanin karisimi
TUR=(('flora_mese_A',.9,1.25),('flora_mese_B',.9,1.25),('flora_broadleaf_b',1.,1.4),('tree_konoha_young_a',1.,1.4),('tree_konoha_young_b',1.,1.4),('flora_kestane_A',.95,1.25))
for _ in range(60000):
    x,z=R.uniform(X0,X0+1120),R.uniform(Z0,Z0+1120)
    if not olur(x,z,8): continue
    r=8.2+2.6*gur[ix(x,z)]
    if bos(x,z,r): t=R.choice(TUR); koy(t[0],x,z,R.uniform(t[1],t[2]),-.2); ek(x,z,r)
# 3) zemin: orman tabani, seyrek ot, egrelti ve cali
T=np.zeros((n,n),np.float32)
for e in yeni: a=ix(e[1],e[3]); T[a]=1
o=np.clip((nd.gaussian_filter(T,4.5)*90)*255,0,255); est=(M[...,1]>30)|tar; o[est]=0; o=nd.gaussian_filter(o,1.5); eski=M[...,0].astype(float); M[...,0]=np.maximum(eski,o).astype(np.uint8)
ref=np.median(M[...,3][eski>250]); k=np.clip((o-eski)/255,0,1); M[...,3]=(M[...,3]*(1-k)+np.minimum(M[...,3],ref)*k).astype(np.uint8)
dolu=len(yeni)
for _ in range(26000):
    x,z=R.uniform(X0+4,X0+1116),R.uniform(Z0+6,Z0+1116); a=ix(x,z)
    if k[a]<.45 or not olur(x,z,1): continue
    q=R.random()
    if q<.24 and gur[a]>.42: koy(R.choice(('gc_fern_a','gc_fern_b')),x,z,R.uniform(1.1,1.8),-.05)
    elif q>.93: koy(R.choice(('flora_shrub_a','flora_shrub_b')),x,z,R.uniform(1.,1.6),-.15)
print('agac',dolu,'toplam',len(yeni),say,'orman ot ortanca',ref)
j['yer']+=yeni; j['orman2']=1
if '--yaz' in sys.argv:
    json.dump(j,open(D+'.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':')); open(D+'.bin','wb').write(b[:n*n*4]+M.tobytes()); print('YAZILDI')
