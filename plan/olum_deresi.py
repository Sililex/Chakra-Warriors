# Olum Ormani deresi (p14): kaynaktan golete inen su cizgisi -> godot/data/world/olum_deresi.json (Konoha YEREL koordinat). Girdi: dere oyulmadan onceki koy zemini (_tmp/sehir/konoha_ham.bin). Sonra godot/tests/dbg_zemin_dok.gd
import numpy as np, json, math
from scipy import ndimage as nd
D='D:/Naruto 3D Game/'; a=np.fromfile(D+'_tmp/sehir/konoha_ham.bin','<f4').reshape(-1,2); n=int(len(a)**.5); H=a[:,0].reshape(n,n)
def yh(x,z): return nd.map_coordinates(H,[(np.clip(z,-1200,1200)+1200)/2,(np.clip(x,-1200,1200)+1200)/2],order=1,mode='nearest')
W=[(-1765,-330),(-1792,-190),(-1757,-60),(-1800,80),(-1765,215),(-1788,345),(-1752,460),(-1778,590),(-1748,715),(-1694,822),(-1612,872),(-1525,858),(-1448,898),(-1404,948)]
W=np.array(W,float)-[-500,280]
def cizgi(P,ad=8.):   # Catmull-Rom
    o=[]; Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]])
    for i in range(1,len(Q)-2):
        for t in np.arange(0,1,.02): o.append(.5*((2*Q[i])+(-Q[i-1]+Q[i+1])*t+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*t*t+(-Q[i-1]+3*Q[i]-3*Q[i+1]+Q[i+2])*t**3))
    o=np.array(o+[P[-1]]); s=np.r_[0,np.cumsum(np.hypot(*np.diff(o,axis=0).T))]; u=np.arange(0,s[-1],ad); return np.c_[np.interp(u,s,o[:,0]),np.interp(u,s,o[:,1])],u
P,u=cizgi(W); T=np.gradient(P,axis=0); T/=np.hypot(*T.T)[:,None]; k=np.minimum(1,np.minimum(u,u[::-1])/60); o=k*(6*np.sin(u/23)+3*np.sin(u/10.7+1)); P=P+np.c_[-T[:,1],T[:,0]]*o[:,None]
# en alcak yanal konuma kay (dere cukurdan akar)
for it in range(60):
    T=np.gradient(P,axis=0); T/=np.hypot(*T.T)[:,None]; N=np.c_[-T[:,1],T[:,0]]; g=(yh(*(P+N*4).T)-yh(*(P-N*4).T))/8; P=P-N*(np.clip(g,-.3,.3)*4*k)[:,None]; P[1:-1]=.5*P[1:-1]+.25*(P[:-2]+P[2:])
P=np.c_[P]; y=nd.minimum_filter1d(yh(P[:,0],P[:,1]),3); lv=np.minimum.accumulate(nd.gaussian_filter1d(y,2)-.8); lv=nd.gaussian_filter1d(lv,2.5); lv=np.minimum.accumulate(lv)
hw=1.5+1.9*np.linspace(0,1,len(P))**.8*(1+.2*np.sin(np.arange(len(P))*.8)); kes=yh(P[:,0],P[:,1])-lv
print(len(P),'kot',lv[0].round(1),lv[-1].round(1),'kesim p50/90/max',np.percentile(kes,(50,90,100)).round(1)); print('yer',np.round(yh(P[:,0],P[:,1])[::12],1)); print('kot',lv[::12].round(1))
gx,gz=-1385+500,985-280; gl=float(lv[-1]); print('golet cevresi',[round(float(yh(np.array([gx+math.cos(q)*55]),np.array([gz+math.sin(q)*42]))[0]),1) for q in np.arange(0,6.28,.52)],'golet kotu',gl)
json.dump(dict(dere=[[round(float(v),2) for v in (*p,l,w)] for p,l,w in zip(P,lv,hw)],gol=[gx,gz,round(gl,2),50.,36.]),open(D+'godot/data/world/olum_deresi.json','w'))
