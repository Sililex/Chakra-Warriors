"""bak.py <ad> <cols> <w> desen,desen... : render/ altindan secili kareleri tek gorsele (ic denetim)"""
import sys,glob,os
from PIL import Image,ImageDraw
R=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),sys.argv[1],"render"); c=int(sys.argv[2]); w=int(sys.argv[3]); h=w*3//4
f=[p for d in sys.argv[4].split(",") for p in sorted(glob.glob(os.path.join(R,d+".jpg")))]
S=Image.new("RGB",(c*w,-(-len(f)//c)*h)); D=ImageDraw.Draw(S)
for i,p in enumerate(f):
    S.paste(Image.open(p).resize((w,h),Image.LANCZOS),(i%c*w,i//c*h)); D.text((i%c*w+4,i//c*h+3),os.path.basename(p)[:-4],fill=(255,255,255),stroke_width=2,stroke_fill=(0,0,0))
S.save(os.path.join(R,"_bak.jpg"),quality=88)
