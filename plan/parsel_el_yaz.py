"""Yalniz elle tasarlanan parsellerin karelerini oyuna yazar (python plan/parsel.py --el ciktisindan); haritanin kalani aynen kalir."""
import pickle,json,zlib,os,numpy as np
from PIL import Image
W='D:/Naruto 3D Game/godot/data/world/'; OUT=W+'parsel/'; HAMY='D:/Naruto 3D Game/_tmp/yol_ham/'; d=pickle.load(open('D:/Naruto 3D Game/_tmp/sehir/el.pkl','rb')); P=json.load(open(OUT+'parsel.json',encoding='utf8')); AD={k:i for i,k in enumerate(P['ad'])}; n0=len(AD)
ters=np.array([AD.setdefault(k,len(AD)) for k in d['AD']],np.uint16); pl=lambda a:(a&255).astype('u1').tobytes()+(a>>8).astype('u1').tobytes(); YK={tuple(j['k']):(j,p) for j,p in zip(d['J'],d['P'])}
w=json.load(open(W+'world.json',encoding='utf8'))['world']; HG=np.fromfile(W+'height.bin','<f4').reshape(w['h'],w['w']); BIO=np.asarray(Image.open(W+'biome.png').convert('RGBA')).copy()
D={f:open(OUT+f'kare_{f:02d}.bin','rb').read() for f in {k[0]//3 for k in YK}}; Y={f:[b'',0] for f in D}; J=[]; gor=set()
def ek(f,z): o=Y[f][1]; Y[f][0]+=z; Y[f][1]+=len(z); return o
for j in P['kare']+[v[0] for k,v in YK.items() if k not in {tuple(q['k']) for q in P['kare']}]:
    k=tuple(j['k']); f=k[0]//3
    if k in YK:
        j,(g,E,kba)=YK[k]; E=list(E); E[0]=ters[E[0]]; h=g+b''.join(pl(e) for e in E[:6])+E[6].tobytes(); z=zlib.compress(h,7); j=dict(j); j.update(f=f,o=ek(f,z),l=len(z),n=len(h)); r0,c0=k[1]*35,k[0]*35; s=(slice(r0,r0+35),slice(c0,c0+35)); m=np.isfinite(kba); HG[s]=np.where(m,np.nan_to_num(kba),HG[s]); BIO[s][...,3][m]=0
    elif f in D: z=D[f][j['o']:j['o']+j['l']]; j['o']=ek(f,z)
    J.append(j)
for f in D: open(OUT+f'kare_{f:02d}.bin','wb').write(Y[f][0])
P['kare']=J; P['ad']=list(AD); json.dump(P,open(OUT+'parsel.json','w'),separators=(',',':'),default=float); HG.tofile(W+'height.bin'); Image.fromarray(BIO,'RGBA').save(W+'biome.png'); print('YAZILDI',sorted(YK),'yeni model',len(AD)-n0)
# elle parsellerin isaretleri (2026-12-21): parselde lmk() ile verilen yer adi world.json landmarks'a (ayni id eskisinin yerine)
if d.get('LMK'):
    _w = json.load(open(W + 'world.json', encoding='utf8')); _ids = {l['id'] for l in d['LMK']}
    _w['landmarks'] = [l for l in _w['landmarks'] if l['id'] not in _ids] + d['LMK']
    json.dump(_w, open(W + 'world.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('LMK', sorted(_ids))
# köprü uçları yolla aynı kota (elle yazılan kareler eski kotuna dönmesin)
import runpy; runpy.run_path('D:/Naruto 3D Game/plan/kopru_uc.py')
# dere yataklari: nokta arasi kalan yerler (dar derede su cimin altinda parca parca kaliyordu)
runpy.run_path('D:/Naruto 3D Game/plan/dere_oy.py')
