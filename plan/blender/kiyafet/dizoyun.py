import sys
from PIL import Image
R=r"D:\Naruto 3D Game\_tmp\kiyafet_bl"+"\\"; S=sys.argv[1].split(","); g=sys.argv[2]; rows=[]; h=int(sys.argv[3])
for s in S:
    L=[Image.open(R+"oyun\\%s_%s\\oyun_%s.png"%(s,g,k)) for k in ("on","uc","yan","arka","kon","kar","y1","y2")]; L=[i.crop((int(i.width*.14),0,int(i.width*.86),i.height)) if k<6 else i for k,i in enumerate(L)]; L=[i.resize((int(i.width*h/i.height),h),Image.LANCZOS) for i in L]; r=Image.new("RGB",(sum(i.width for i in L),h)); x=0
    for i in L: r.paste(i,(x,0)); x+=i.width
    rows.append(r)
p=Image.new("RGB",(rows[0].width,h*len(S)))
for i,r in enumerate(rows): p.paste(r,(0,h*i))
p.save(R+"s.jpg",quality=90); print(p.size)
