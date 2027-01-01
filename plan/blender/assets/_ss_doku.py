"""Chunin on eleme salonu dokulari (refs/arena/Chunin_Examination_Arena.png). python plan/blender/assets/_ss_doku.py"""
import numpy as np, scipy.ndimage as nd
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D='D:/Naruto 3D Game/_tmp/assets/tex/'; R=np.random.default_rng(17); n=1024
def gur(sx,sy):
    a=R.random((max(2,int(n/sy)),max(2,int(n/sx)))); a=np.pad(a,2,mode='wrap'); y,x=np.mgrid[0:n,0:n]; return nd.map_coordinates(a,[y/n*(a.shape[0]-4)+2,x/n*(a.shape[1]-4)+2],order=3)
def boya(renk,koyu,acik,sx,sy,firca,ad,cizgi=None,yon=0):
    a=gur(sx*1.6,sy*1.6)*.7+gur(sx/2,sy/2)*.3; c=np.array(renk,float)*np.ones((n,n,1)); c+=np.clip((a-.56)/.12,0,1)[...,None]*.16*(np.array(koyu)-c); c+=np.clip((.40-a)/.12,0,1)[...,None]*.16*(np.array(acik)-c)
    im=Image.fromarray(c.clip(0,255).astype('u1')); d=ImageDraw.Draw(im,'RGBA')
    for _ in range(firca):
        x,y,l,k=R.uniform(0,n),R.uniform(0,n),R.uniform(60,360),R.uniform(1.5,5); r=tuple(koyu)+(50,) if R.random()<.5 else tuple(acik)+(50,); P=[(x,y),(x+l*.5,y-k),(x+l,y+R.uniform(-6,6)),(x+l*.5,y+k)]; d.polygon(P if not yon else [(b,a_) for a_,b in P],fill=r)
    if cizgi: cizgi(d)
    im.filter(ImageFilter.GaussianBlur(.6)).save(D+ad+'.png')
boya((136,146,118),(112,124,102),(158,168,136),300,120,220,'ss_zemin',lambda d:[d.line(q,fill=(58,66,58,255),width=9) for q in ([(0,2),(n,2)],[(2,0),(2,n)])])   # 5.5 m karo
boya((112,120,116),(88,96,96),(134,142,136),90,420,240,'ss_duvar',lambda d:[d.line([(2,0),(2,n)],fill=(58,64,66,255),width=8),d.line([(n/2,0),(n/2,n)],fill=(80,88,88,255),width=4)],1)
boya((56,44,46),(42,32,36),(72,58,56),160,300,120,'ss_koyu',None,1); boya((122,76,66),(98,58,52),(148,98,82),300,60,160,'ss_kizil')
boya((122,94,72),(88,64,52),(176,146,94),120,200,160,'ss_ten',None,1); boya((58,96,84),(40,70,64),(86,128,108),120,120,120,'ss_kol')
# ss_ten gecis: u 0 tas, u 1 kenar asinmasi
a=gur(400,300); b=gur(120,40); q=np.linspace(0,1,n)[None,:]+(b-.5)*.12; t=np.clip((q-.60)/.34,0,1)[...,None]; k=np.clip((.36-q)/.30,0,1)[...,None]; c=(np.array([116,96,80.])*(1-.16*np.clip((a-.5)/.2,0,1))[...,None]); c=c*(1-t)+np.array([176,156,104.])*t; c=c*(1-k)+np.array([44,34,32.])*k; c*=(1+(gur(60,8)-.5)*.08)[...,None]; Image.fromarray(c.clip(0,255).astype('u1')).save(D+'ss_ten.png')
c=np.zeros((n,n,3)); t=np.linspace(0,1,n)[:,None,None]; c[:]=np.array([62,62,104.])*(1-t)+np.array([112,112,160.])*t; m=np.clip((gur(420,36)-.58)/.06,0,1)[...,None]*.7; c+=m*(np.array([146,140,180.])-c); Image.fromarray(c.clip(0,255).astype('u1')).save(D+'ss_cam.png')
im=Image.new('RGB',(1024,640),(14,18,20)); d=ImageDraw.Draw(im); F='C:/Windows/Fonts/YuGothB.ttc'; f=lambda s:ImageFont.truetype(F,s); g=(126,238,160)
d.text((512,110),'予選試合',font=f(96),fill=g,anchor='mm'); d.text((512,360),'VS',font=f(110),fill=(240,210,110),anchor='mm')
for x in (40,620): d.rectangle([x,300,x+364,424],outline=g,width=6)
d.text((222,362),'挑戦者',font=f(84),fill=g,anchor='mm'); d.text((802,362),'相手',font=f(84),fill=g,anchor='mm'); d.text((512,540),'一対一　死亡又は降参まで',font=f(54),fill=(110,170,130),anchor='mm')
for y in range(0,640,6): d.line([(0,y),(1024,y)],fill=(8,10,12),width=2)
im.save(D+'ss_tabela.png'); print('OK')
