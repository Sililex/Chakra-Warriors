"""yan.py çıktı.jpg boy resim... : yan yana dizer (kontrol)"""
import sys
from PIL import Image
T = r"D:\Naruto 3D Game\_tmp\kiyafet_bl" + "\\"; h = int(sys.argv[2]); L = [Image.open(T + p).convert("RGB") for p in sys.argv[3:]]; L = [i.resize((int(i.width * h / i.height), h), Image.LANCZOS) for i in L]
s = Image.new("RGB", (sum(i.width for i in L), h)); x = 0
for i in L: s.paste(i, (x, 0)); x += i.width
s.save(T + sys.argv[1], quality=90)
