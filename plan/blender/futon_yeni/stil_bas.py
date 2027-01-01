import sys, numpy as np; from PIL import Image, ImageFilter
D='D:/Naruto 3D Game/_tmp/'; K=dict(arka='kosu/oyun_0.png',yan='kosu/yan_0.png'); KU=dict(arka=(1235,640,1325,845),yan=(870,550,1075,900))
for a in sys.argv[1:]:
    t,k=a.split('_'); f=Image.open(D+'futon_yeni/kaynak/_stil_%s.png'%a).convert('RGBA'); b0=Image.open(D+K[k]).convert('RGB'); x=np.asarray(b0).astype(float); m=np.zeros(x.shape[:2]); q=KU[k]; c=x[q[1]:q[3],q[0]:q[2]]; R,G,B=c[...,0],c[...,1],c[...,2]
    m[q[1]:q[3],q[0]:q[2]]=((c.max(2)<95)|(B>R+12)&(c.max(2)<150)|(R>190)&(G<150)&(B<70)); m=Image.fromarray(np.uint8(m*255)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(3)).resize(f.size,1); b=b0.convert('RGBA').resize(f.size,1); o=Image.alpha_composite(b,f); o.paste(b,(0,0),m); o.convert('RGB').save(D+'futon_yeni/kaynak/stil_%s.jpg'%a,quality=93)
