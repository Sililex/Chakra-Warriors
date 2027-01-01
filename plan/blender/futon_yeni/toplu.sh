#!/bin/bash
# toplu.sh "işler" id... : sırayla üretir, sayfaları birleştirir (_yakinN / _pozN)
cd "/d/Naruto 3D Game"; is=$1; shift
for i in "$@"; do bash plan/blender/futon_yeni/kos.sh onizle.py $i $is | grep "BELLEK\|Error\|line\|kayma\|IK\|GLB\|assert"; python plan/blender/futon_yeni/sayfa.py $i $V >/dev/null; done
python - "$@" <<'P'
import sys
from PIL import Image
D='_tmp/futon_yeni/'
raise SystemExit
for k,g,kes in ():
    I=[]
    for i in sys.argv[1:]:
        x=Image.open(D+f'sayfa_{i}_{k}.jpg'); x=x.crop((0,0,2000,474)) if kes else x.resize((g,int(x.height*g/x.width))); I.append(x)
    s=Image.new('RGB',(g,sum(x.height for x in I))); y=0
    for x in I: s.paste(x,(0,y)); y+=x.height
    s.save(D+f'_{k}.jpg',quality=88)
P
