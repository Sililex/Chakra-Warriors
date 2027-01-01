"""Sunagakure 2 ortak boyali dokulari (4 adet 1024, dosenebilir). Renk kose renginden gelir, burada ton / leke / derz boyanir."""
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
# siva: kerpic sivasi. genis firca lekesi, yatay kum seridi, ince catlak, az sayida dokuk yama (altinda kerpic tugla)
n=gur(5,1,4); v=ton(n,(.40,.52,.62),(.83,.90,.95,1.0),.035); v-=.05*ss(.55,.75,dik(5,40,2)); v-=.08*ss(.62,.80,dik(70,3,4))*ss(.45,.7,gur(3,5,2)); v-=.05*ss(.57,.62,gur(16,3,2)); v-=.26*catlak(11,4,2)
c=np.stack([v,v*.985,v*.95],-1); f=gur(6,9,3)+.05*(gur(40,8,2)-.5); yama=ss(.862,.872,f); kenar=ss(.842,.862,f)-yama
sat=Y//28; bx=(X+(sat%2)*36)%73; der=((Y%28)<4)|(bx<4); rt=np.random.default_rng(3).random((40,40)); tg=rt[sat%40,((X+(sat%2)*36)//73)%14]
t=np.where(der[...,None],np.array([.66,.60,.52]),np.array([.80,.68,.55])*(.82+.3*tg[...,None])); c=c*(1-yama[...,None])+t*yama[...,None]; c*=1-.3*np.clip(kenar,0,1)[...,None]
kaydet('siva',c)
# kaya: kanyon yuzu. dikey yarik levhalar + yatay katman golgesi, 3 ton boya   (1 doseme = 24 m)
d1=dik(11,2,31); d2=dik(34,5,32); v=ton(d1*.65+d2*.35,(.40,.52,.64),(.70,.82,.92,1.0),.02); yt=dik(2,16,33); v-=.11*ss(.58,.64,yt)+.05*ss(.35,.30,yt); v-=.22*ss(.72,.76,dik(46,4,34)); v-=.2*catlak(22,35,3,120,320); v+=.05*(gur(30,36,2)-.5)
kaydet('kaya',np.stack([v,v*(.97),v*(.93)],-1))
# dam: gunesten solmus sikistirilmis toprak / tas doseme (1 doseme = 6 m)
v=.88+.08*ton(gur(5,22,4),(.45,.58),(-.6,.2,.7)); v-=.10*ss(.60,.66,gur(9,25,3)); v-=.22*catlak(14,24); v-=.10*((((X*3)%N)<12)|(((Y*3)%N)<12)); v+=.05*ss(.6,.65,gur(18,27,2)); kaydet('beton',np.stack([v,v*.985,v*.95],-1))
N=2048; Y,X=np.mgrid[0:N,0:N]
# parca atlasi 4x4 (2048): 0 pencere karanligi 1 cam-isikli 2 ahsap 3 metal | 4 kapi 5 panjur 6 tabela 7 bez | 8 moloz 9 tugla 10 karanlik 11 boyali metal | 12 fener 13 zemin tas 14 hava izgarasi 15 duz
A=np.ones((N,N,3),np.float32); q=N//4; yy,xx=np.mgrid[0:q,0:q]/q
def koy(i,c): A[(i//4)*q:(i//4+1)*q,(i%4)*q:(i%4+1)*q]=np.broadcast_to(c if getattr(c,'ndim',0)==3 else np.asarray(c)[...,None],(q,q,3))
g=gur(16,31,3)[:q,:q]; gk=gur(8,32,4)[:q,:q]; H=lambda h:np.array([int(h[i:i+2],16)/255 for i in(1,3,5)],np.float32)
kf=np.minimum(1,yy*2.2)[...,None]; cam=(H('#1d1a1c')*(1-kf)+H('#3b322e')*kf)*(.92+.16*g[...,None]); cam=np.where(((np.abs(xx-.5)<.022)|(np.abs(yy-.45)<.02))[...,None],H('#6b5444'),cam); koy(0,cam); koy(1,H('#f2c877')*(.8+.3*(1-yy[...,None]))*(.95+.1*g[...,None]))
ah=.78+.2*((xx*6).astype(int)%3)/3+.14*(np.sin(xx*140+gk*14)*.5)-.4*(((xx*6)%1)<.06); koy(2,ah); koy(3,.82+.12*ton(g,(.5,),(-1,1))-.2*ss(.6,.7,gk))
k=.8+.14*np.sin(xx*70+gk*10); k=np.where(((xx*5)%1)<.06,k*.55,k); ks=(np.abs(yy-.2)<.035)|(np.abs(yy-.8)<.035); civ=(((xx*5)%1-.5)**2*.04+((yy-np.where(yy<.5,.2,.8)))**2)<.00012; koy(4,np.where(ks[...,None],H('#4d4038'),H('#8b6444')*k[...,None])*np.where(civ[...,None],1.9,1.)*np.where((np.hypot(xx-.84,yy-.52)<.04)[...,None],.35,1.))
koy(5,.9-.35*(((yy*14)%1)<.3)+.06*g); koy(6,.92+.1*(g-.5)-.3*((xx<.04)|(xx>.96)|(yy<.06)|(yy>.94))); koy(7,.9+.1*np.sin(xx*40)*.5-.12*ss(.6,.65,gk))
koy(8,.55+.45*ton(gur(20,33,3)[:q,:q],(.4,.5,.6),(0,.35,.7,1))); st=(yy*8).astype(int); b=((xx*4+.5*(st%2))%1); koy(9,np.where(((((yy*8)%1)<.14)|(b<.07))[...,None],H('#b0a087'),H('#c09a70')*(.8+.35*g[...,None]))); koy(10,H('#15161c')*np.ones((q,q,1))); koy(11,.88+.1*ton(gk,(.5,),(-1,1))-.45*ss(.66,.69,gur(12,34,3)[:q,:q]))
fe=1-.45*(((yy*9)%1)<.12)-.3*np.abs(xx-.5)*2; koy(12,fe); koy(13,.85+.12*ton(g,(.5,),(-1,1))-.3*(((xx*3)%1<.04)|((yy*3)%1<.04))); koy(14,.8-.5*(((yy*10)%1)<.45)*((np.abs(xx-.5)<.42)&(np.abs(yy-.5)<.42))); koy(15,np.ones((q,q)))
from PIL import ImageFont
F=lambda n:ImageFont.truetype('C:/Windows/Fonts/YuGothB.ttc',n)
def yaz(w,h,s,dikey):   # boyali levha: kenar pervazi + murekkep yazi
    im=Image.new('L',(w,h),236); d=ImageDraw.Draw(im); d.rectangle([0,0,w-1,h-1],outline=110,width=9); k=len(s)
    if dikey:
        f=F(min(w-14,(h-16)//k)); [d.text((w/2,8+(h-16)*(i+.5)/k),c,font=f,fill=38,anchor='mm') for i,c in enumerate(s)]
    else:
        f=F(min(h-12,(w-24)//k)); [d.text((12+(w-24)*(i+.5)/k,h/2),c,font=f,fill=38,anchor='mm') for i,c in enumerate(s)]
    return np.asarray(im,np.float32)/255
y=np.concatenate([yaz(q,q//4,s,False) for s in ('砂の食堂','香辛料','道具屋','水・茶')],0); koy(6,y*(.94+.1*g))
y=np.concatenate([yaz(q//4,q,s,True) for s in ('宿屋','薬草','武器','仕立')],1); koy(1,y*(.94+.1*g))

def muhur(w,c,bg=250,fg=40,ol=False):   # firca yazisi: kenari hafif titrek
    im=Image.new('L',(w,w),bg); d=ImageDraw.Draw(im); d.text((w/2,w/2),c,font=ImageFont.truetype('C:/Windows/Fonts/UDDigiKyokashoN-B.ttc',int(w*.84)) if os.path.exists('C:/Windows/Fonts/UDDigiKyokashoN-B.ttc') else F(int(w*.84)),fill=fg,anchor='mm',stroke_width=int(w*.012),stroke_fill=fg); return np.asarray(im,np.float32)/255
koy(13,muhur(q,'風')*(.95+.05*np.sin(xx*40)))
h2=q//2; koy(5,np.concatenate([np.concatenate([muhur(h2,'医'),muhur(h2,'学')],1),np.concatenate([muhur(h2,'傀'),muhur(h2,'砂')],1)],0))
kaydet('parca',A)
