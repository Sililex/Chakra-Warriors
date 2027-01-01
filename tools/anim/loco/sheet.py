"""Kare sayfası: _tmp/anim_bl/loco_<klip>/v{0,1}_*.png -> 2 satır (yan, 3/4) x N sütun. python sheet.py klip [N] [çıktı]"""
import sys, os, glob
from PIL import Image, ImageDraw
nm = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 8
d = os.path.join(r"D:\Naruto 3D Game\_tmp\anim_bl", "loco_" + nm)
rows = []
for v in (0, 1):
    fs = sorted(glob.glob(os.path.join(d, "v%d_*.png" % v)))
    tot = len(fs) // (2 if len(fs) < 160 else 1)
    pick = [fs[int(i * (tot - 1) / max(1, N - 1))] for i in range(N)]
    rows.append([Image.open(f).crop((80, 40, 400, 540)) for f in pick])
W, H = rows[0][0].size
out = Image.new("RGB", (W * N, H * 2), "white")
for r, ims in enumerate(rows):
    for c, im in enumerate(ims):
        out.paste(im, (c * W, r * H))
ImageDraw.Draw(out).text((8, 8), "BLENDER " + nm, fill=(0, 0, 0))
o = sys.argv[3] if len(sys.argv) > 3 else os.path.join(r"D:\Naruto 3D Game\_tmp\anim_bl", "sheet_%s.jpg" % nm)
out.save(o, quality=85); print(o)
