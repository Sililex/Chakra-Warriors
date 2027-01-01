"""sk_sari: gunes yanigi sari kaya, genis yumusak lekeler + ince catlak; sk_kabuk: kok kabugu. python plan/blender/assets/_sk_doku2.py"""
import numpy as np, scipy.ndimage as nd
from PIL import Image, ImageDraw, ImageFilter
D='D:/Naruto 3D Game/_tmp/assets/tex/'; R=np.random.default_rng(3); n=1024
def gur(sx,sy):
    a=R.random((max(2,int(n/sy)),max(2,int(n/sx)))); a=np.pad(a,2,mode='wrap'); y,x=np.mgrid[0:n,0:n]; return nd.map_coordinates(a,[y/n*(a.shape[0]-4)+2,x/n*(a.shape[1]-4)+2],order=3)
a=gur(190,260)*.55+gur(70,110)*.3+gur(26,40)*.15; c=np.array([206,164,102.])*np.ones((n,n,1))
for e,r in((.54,(192,148,88)),(.63,(172,128,74))): c+=np.clip((a-e)/.018,0,1)[...,None]*(np.array(r)-c)
c+=np.clip((.40-a)/.018,0,1)[...,None]*(np.array([218,180,120.])-c); c*=1+(gur(9,14)-.5)[...,None]*.10
im=Image.fromarray(c.clip(0,255).astype('u1')); d=ImageDraw.Draw(im)
for _ in range(34):
    x,y=R.uniform(0,n,2); P=[(x,y)]
    for _ in range(R.integers(3,7)): x+=R.uniform(-22,22); y+=R.uniform(8,34); P.append((x,y))
    d.line([(u+3,v+2) for u,v in P],fill=(224,188,130),width=2); d.line(P,fill=(126,88,54),width=int(R.integers(2,4)))
im.filter(ImageFilter.GaussianBlur(.6)).save(D+'sk_sari.png')
b=gur(16,260)*.6+gur(8,90)*.4; c=np.array([124,94,70.])*np.ones((n,n,1)); c+=np.clip((b-.56)/.03,0,1)[...,None]*(np.array([94,68,52])-c); c+=np.clip((.36-b)/.03,0,1)[...,None]*(np.array([146,114,84])-c); Image.fromarray(c.clip(0,255).astype('u1')).save(D+'sk_kabuk.png')
