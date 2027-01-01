"""Dik kalan köy yollarına rampa: yolun boy kesiti en çok EG eğime indirilir, arazi yol bandında ona uydurulur (kenarda yumuşak geçiş).
python plan/rampa.py tani:1,2 tetsu:0,1 yu:0   (köy planı / arazisi yeniden üretilirse tekrar çalıştır)"""
import json,math,sys,numpy as np
S='D:/Naruto 3D Game/godot/data/world/sehir/'; EG=.38
for arg in sys.argv[1:]:
    v,l=arg.split(':'); H=np.fromfile(S+v+'_arazi.bin','<f4').reshape(900,900).astype(float); d=json.load(open(S+v+'.json',encoding='utf8'))
    TB=lambda y,x,z: y+TAB
    TAB=float(H[449,449]) if isinstance(d['taban'],str) else float(d['taban'])   # tabliye y'si köy tabanına göre
    G=np.arange(900)*2-899.
    for k in map(int,l.split(',')):
        P=np.array(d['yol'][k][0],float); hw=d['yol'][k][1]; sg=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; t=np.arange(0,sg[-1],2.); X=np.interp(t,sg,P[:,0]); Z=np.interp(t,sg,P[:,1])
        m=(np.abs(X)<896)&(np.abs(Z)<896); X,Z,t=X[m],Z[m],t[m]
        u=(X+899)/2; w=(Z+899)/2; i=np.clip(w.astype(int),0,898); j=np.clip(u.astype(int),0,898); a,b=w-i,u-j
        h=(H[i,j]*(1-b)+H[i,j+1]*b)*(1-a)+(H[i+1,j]*(1-b)+H[i+1,j+1]*b)*a
        D=np.abs(t[:,None]-t[None])*EG
        ky=np.full(len(t),np.nan)   # köprü tabliyesi: kendi yüksekliği (uçtaki arazi) sabit bağ noktası
        for g in d.get('gecit',[]):
            ax,az,bx,bz=g[0],g[1],g[3],g[4]; L=math.hypot(bx-ax,bz-az); s_=((X-ax)*(bx-ax)+(Z-az)*(bz-az))/L; ya=np.abs((X-ax)*(bz-az)-(Z-az)*(bx-ax))/L; q=(s_>=-3)&(s_<=L+3)&(ya<5)
            if q.any(): ky[q]=TB(g[2],g[0],g[1])+(TB(g[5],g[3],g[4])-TB(g[2],g[0],g[1]))*np.clip(s_[q]/L,0,1)
        b_=np.where(~np.isnan(ky))[0]; kop=np.zeros(len(t),bool); kop[b_]=True
        h=np.where(kop,ky,h); ust=(h[None]-D).max(1); alt=(h[None]+D).min(1); y=(ust+alt)/2
        if len(b_): y=np.clip(y,(ky[b_][None]-D[:,b_]).max(1),(ky[b_][None]+D[:,b_]).min(1))
        dy=np.where(kop,0,y-h)
        ii=np.where(np.abs(dy)>.15)[0]
        if not len(ii): continue
        x0,x1,z0,z1=X[ii].min()-60,X[ii].max()+60,Z[ii].min()-60,Z[ii].max()+60
        J=np.where((G>=x0)&(G<=x1))[0]; I=np.where((G>=z0)&(G<=z1))[0]
        for q in I:
            e=np.hypot(G[J][:,None]-X[None],G[q]-Z[None]); n=e.argmin(1); u=e.min(1); fd=np.clip(6+np.abs(dy[n])*1.1,6,48); kk=np.clip(1-(u-hw-1)/fd,0,1); kk=kk*kk*(3-2*kk)*(np.abs(dy[n])>.02)
            H[q,J]=H[q,J]*(1-kk)+y[n]*kk
        print(v,k,'en çok değişim %.1f m'%np.abs(dy).max(),'eğim',round(np.abs(np.diff(y)/np.diff(t)).max(),2))
    H.astype('<f4').tofile(S+v+'_arazi.bin')
