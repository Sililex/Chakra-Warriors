import sys; from efs_onizle import *
kid=sys.argv[1]; kam=eval(sys.argv[2]); C=cizer(); v=C.ver(kid); im=[]
for ad,d in v.items():
    for u in np.linspace(.02,.96,8):
        s=lambda t,ad=ad,u=u: dict(parca=[(kid,ad,u*d['sure'],tuple(eval(sys.argv[3])) if len(sys.argv)>3 else (0,0,0),np.eye(3),1.)])
        im.append((ad,u,C.kare(s,0,kam).resize((360,202))))
P=Image.new('RGB',(2880,202*len(v))); dr=ImageDraw.Draw(P)
for i,(a,u,m) in enumerate(im): P.paste(m,(i%8*360,i//8*202)); dr.text((i%8*360+4,i//8*202+2),'%s %.2f'%(a,u*v[a]['sure']),font=F(14),fill=(0,0,0))
P.save(TMP+'/serit/_parca_%s.jpg'%kid,quality=92)
