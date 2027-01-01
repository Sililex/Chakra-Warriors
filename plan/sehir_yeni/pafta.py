"""Bir sehrin BLENDER goruntulerini tek paftada toplar: python plan/sehir_yeni/pafta.py yu [surum]"""
import sys, glob, os
from PIL import Image
C = 'D:/Naruto 3D Game/_tmp/sehir_yeni/'; ad = sys.argv[1]; L = [p for p in sorted(glob.glob(C + f'BLENDER_{ad}_*.png'), key=os.path.getmtime)]
W = Image.new('RGB', (1600, 450 * ((len(L) + 1) // 2)))
for i, p in enumerate(L): W.paste(Image.open(p).convert('RGB').resize((800, 450)), (i % 2 * 800, i // 2 * 450))
W.save(C + f'{ad}_pafta{sys.argv[2] if len(sys.argv) > 2 else ""}.jpg', quality=88); print(len(L))
