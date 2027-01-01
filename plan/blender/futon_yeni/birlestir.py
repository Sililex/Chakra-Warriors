"""python birlestir.py yakin|poz|yan|on|uc id... : sayfaları tek görüntüde toplar (_tmp/futon_yeni/_<tür>.jpg)"""
import sys
from PIL import Image
D='D:/Naruto 3D Game/_tmp/futon_yeni/'; k=sys.argv[1]; I=[]
for i in sys.argv[2:]:
    x=Image.open(D+f'sayfa_{i}_{k}.jpg'); x=x.crop((0,0,2000,474)) if k=='poz' else x.resize((1400,int(x.height*1400/x.width))); I.append(x)
s=Image.new('RGB',(I[0].width,sum(x.height for x in I))); y=0
for x in I: s.paste(x,(0,y)); y+=x.height
s.save(D+f'_{k}.jpg',quality=88)
