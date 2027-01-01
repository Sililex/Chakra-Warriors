"""Konoha 2 ortak boyali dokulari (4 adet 1024, dosenebilir). Renk kose renginden gelir, burada ton / leke / derz boyanir."""
import numpy as np, os
from PIL import Image, ImageDraw, ImageFilter
N=1024; O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'tex')
def gur(n,s,okt=3):
    r=np.random.default_rng(s); a=np.zeros((N,N),np.float32); w=1; t=0
    for k in range(okt):
        m=n*2**k; g=r.random((m,m)).astype(np.float32); g=np.pad(g,3,mode='wrap'); im=Image.fromarray(g).resize(((m+6)*N//m,)*2,Image.BICUBIC); p=3*N//m; a+=w*np.asarray(im)[p:p+N,p:p+N]; t+=w; w*=.5
    return a/t
def dik(nx,ny,s): # dikey akinti
    r=np.random.default_rng(s); g=r.random((ny,nx)).astype(np.float32); g=np.pad(g,3,mode='wrap'); im=Image.fromarray(g).resize(((nx+6)*N//nx,(ny+6)*N//ny),Image.BICUBIC); return np.asarray(im)[3*N//ny:3*N//ny+N,3*N//nx:3*N//nx+N]
ss=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def ton(n,esik,deger,y=.03):
    o=np.full(n.shape,deger[0],np.float32)
    for e,d in zip(esik,deger[1:]): o=o+(d-o)*ss(e-y,e+y,n)
    return o
def catlak(adet,s,kal=2,mn=80,mx=260):
    im=Image.new('L',(N*3,N*3)); d=ImageDraw.Draw(im); r=np.random.default_rng(s)
    for _ in range(adet):
        x,y=r.random(2)*N; a=r.random()*6.28; P=[(x,y)]
        for _ in range(int(r.integers(5,11))): a+=r.normal(0,.6); L=r.uniform(mn,mx)/8; x+=np.cos(a)*L; y+=np.sin(a)*L; P.append((x,y))
        for ox in range(3):
            for oy in range(3): d.line([(p[0]+ox*N,p[1]+oy*N) for p in P],fill=255,width=kal)
    return np.asarray(im.crop((N,N,2*N,2*N)).filter(ImageFilter.GaussianBlur(.6)),np.float32)/255
def kaydet(ad,v,renk=None):
    c=np.stack([v]*3,-1) if v.ndim==2 else v
    if renk is not None: c=c*np.array(renk,np.float32)
    Image.fromarray((np.clip(c,0,1)*255).astype('uint8')).save(os.path.join(O,ad+'.png'))
Y,X=np.mgrid[0:N,0:N]
# --- boyali yuzeyler (kaynak refs/koyler/konoha.png yakin kesitleri): keskin leke / catlak / pas YOK; yumusak firca gecisi, ince boya dokusu, sicak isik - soguk golge tonu
def firca(s,aci,uz=34,adet=2600,kal=(3,13),guc=.5):   # yarim saydam kisa firca vuruslari (dosenir)
    im=np.zeros((N,N),np.float32); r=np.random.default_rng(s)
    for kat in range(4):
        g=Image.new('L',(N*3//2,N*3//2),128); d=ImageDraw.Draw(g)
        for _ in range(adet//4):
            x,y=r.random(2)*N; a=aci+r.normal(0,.28); L=uz*r.uniform(.5,1.7); w=int(r.integers(*kal)); c=int(128+r.normal(0,46)); dx,dy=np.cos(a)*L,np.sin(a)*L
            for ox in (0,N):
                for oy in (0,N):
                    X0,Y0=x+ox-N/4,y+oy-N/4
                    if -80<X0<N*1.5+80 and -80<Y0<N*1.5+80: d.line([(X0,Y0),(X0+dx,Y0+dy)],fill=c,width=w)
        g=g.filter(ImageFilter.GaussianBlur(2.2)); g=np.asarray(g,np.float32)/255-.5; q=g[N//4:N//4+N,N//4:N//4+N]; im+=np.roll(q,(kat*211,kat*373),(0,1))
    return im/2*guc
def boya(v,sicak=.035):   # acik yerde sicak, koyu yerde hafif soguk
    k=np.clip((v-v.mean())*6,-1,1)*sicak; return np.stack([v*(1+k),v*(1+k*.35)*.988,v*(1-k*.7)*.965],-1)
ince=lambda s,g=.03: (gur(128,s,2)-.5)*g*2
# siva (6 m)
v=.925+(gur(3,1,3)-.5)*.17+firca(2,1.35,52,2600,(6,20),.27)+firca(3,.35,34,1500,(3,10),.17)+ince(5,.022)
v-=.10*catlak(9,4,1,20,60); kaydet('siva',boya(v))
# cati (4 m): dar boyali tahtalar, ince koyu derz, tahta boyu damar
K=14; r=np.random.default_rng(11); sn=np.sort((np.arange(K)+r.uniform(-.16,.16,K))/K*N).astype(int); sn[0]=0; lev=np.searchsorted(sn,X[0],side='right')-1; sonr=np.append(sn[1:],N); uzak_=np.minimum(X[0]-sn[lev],sonr[lev]-1-X[0])
v=.845+(r.normal(0,.045,K))[lev][None]+(dik(150,3,13)-.5)*.13+(gur(4,12,3)-.5)*.10+firca(14,1.57,80,2400,(2,8),.24)+ince(15,.02)
v=v-.40*(uzak_<2)[None]-.10*((uzak_>=2)&(uzak_<6))[None]+.05*((X[0]-sn[lev])==7)[None]; kaydet('cati',boya(v,.05))
# beton (6 m): iki genis panel derzi, yumusak nem tonu
v=.90+(gur(4,22,3)-.5)*.15+firca(23,.2,56,2200,(6,20),.25)+ince(25,.03); d1=np.minimum((X*2)%N,N-(X*2)%N)/2; d2=np.minimum((Y*2)%N,N-(Y*2)%N)/2
v-=.13*(d1<2)+.13*(d2<2); v-=.10*catlak(6,24,1,30,90); kaydet('beton',boya(v,.03))
# parca atlasi 4x4: 0 cam 1 cam-isikli 2 ahsap 3 metal | 4 kapi 5 panjur 6 tabela 7 bez | 8 moloz 9 tugla 10 karanlik 11 boyali metal | 12 fener 13 zemin tas 14 hava izgarasi 15 duz
A=np.ones((N,N,3),np.float32); q=N//4; yy,xx=np.mgrid[0:q,0:q]/q
def koy(i,c): A[(i//4)*q:(i//4+1)*q,(i%4)*q:(i%4+1)*q]=np.broadcast_to(c if getattr(c,'ndim',0)==3 else np.asarray(c)[...,None],(q,q,3))
g=gur(16,31,3)[:q,:q]; gk=gur(8,32,4)[:q,:q]; H=lambda h:np.array([int(h[i:i+2],16)/255 for i in(1,3,5)],np.float32)
cam=H('#a6cfe8')*(1-yy[...,None])+H('#5f93b8')*yy[...,None]; par=((xx+yy*.7)%.62); cam=np.where(((par>.20)&(par<.30)|(par>.34)&(par<.37))[...,None],H('#e2f1f8'),cam)*(.94+.12*g[...,None]); koy(0,cam); koy(1,H('#f2c877')*(.8+.3*(1-yy[...,None]))*(.95+.1*g[...,None]))
ah=.78+.2*((xx*6).astype(int)%3)/3+.14*(np.sin(xx*140+gk*14)*.5)-.4*(((xx*6)%1)<.06); koy(2,ah); koy(3,.82+.12*ton(g,(.5,),(-1,1))-.2*ss(.6,.7,gk))
k=.85+.1*np.sin(xx*90+gk*9); kp=(np.abs(xx-.5)>.43)|(yy<.05)|(np.abs(yy-.52)<.03)|(yy>.95); k=np.where(kp,k*.75,k); pnc=(np.abs(xx-.5)<.30)&(yy>.12)&(yy<.44); koy(4,np.where(pnc[...,None],H('#6b8794'),H('#8a5a3c')*k[...,None])*np.where((np.hypot(xx-.84,yy-.6)<.035)[...,None],2.,1.))
koy(5,.9-.35*(((yy*14)%1)<.3)+.06*g); koy(6,.92+.1*(g-.5)-.3*((xx<.04)|(xx>.96)|(yy<.06)|(yy>.94))); koy(7,.9+.1*np.sin(xx*40)*.5-.12*ss(.6,.65,gk))
koy(8,.55+.45*ton(gur(20,33,3)[:q,:q],(.4,.5,.6),(0,.35,.7,1))); st=(yy*8).astype(int); b=((xx*4+.5*(st%2))%1); koy(9,np.where(((((yy*8)%1)<.14)|(b<.07))[...,None],H('#a39a8b'),H('#a5674c')*(.8+.35*g[...,None]))); koy(10,H('#15161c')*np.ones((q,q,1))); koy(11,.88+.1*ton(gk,(.5,),(-1,1)))
fe=1-.45*(((yy*9)%1)<.12)-.3*np.abs(xx-.5)*2; koy(12,fe); koy(13,.85+.12*ton(g,(.5,),(-1,1))-.3*(((xx*3)%1<.04)|((yy*3)%1<.04))); koy(14,.8-.5*(((yy*10)%1)<.45)*((np.abs(xx-.5)<.42)&(np.abs(yy-.5)<.42))); koy(15,np.ones((q,q)))
from PIL import ImageFont
F=lambda n:ImageFont.truetype('C:/Windows/Fonts/YuGothB.ttc',n)
def yaz(w,h,s,dikey):   # boyali levha: kenar pervazi + murekkep yazi
    im=Image.new('L',(w,h),236); d=ImageDraw.Draw(im); d.rectangle([0,0,w-1,h-1],outline=110,width=5); k=len(s)
    if dikey:
        f=F(min(w-14,(h-16)//k)); [d.text((w/2,8+(h-16)*(i+.5)/k),c,font=f,fill=38,anchor='mm') for i,c in enumerate(s)]
    else:
        f=F(min(h-12,(w-24)//k)); [d.text((12+(w-24)*(i+.5)/k,h/2),c,font=f,fill=38,anchor='mm') for i,c in enumerate(s)]
    return np.asarray(im,np.float32)/255
y=np.concatenate([yaz(q,q//4,s,False) for s in ('木の葉食堂','茶と団子','道具屋','米・味噌')],0); koy(6,y*(.94+.1*g))
y=np.concatenate([yaz(q//4,q,s,True) for s in ('酒処','御食事','薬草','質屋')],1); koy(1,y*(.94+.1*g))
kaydet('parca',A)
S=Image.new('RGB',(N,4*N))
for i,a in enumerate(('siva','cati','beton','parca')): S.paste(Image.open(os.path.join(O,a+'.png')),(0,i*N))
S.save(os.path.join(O,'k2_dizi.png'))
