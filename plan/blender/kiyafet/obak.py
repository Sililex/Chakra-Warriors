"""obak.py <set> <m|f> <poz:açı,açı;poz:...> [boy] : oyun üstte, Blender altta"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, osahne as OS, takim as TK
from PIL import Image
sid, g = sys.argv[1:3]; boy = int(sys.argv[4]) if len(sys.argv) > 4 else 900; en = int(boy * .62); P = OS.Kisi(sid, g); T = np.load(os.path.join(K.TMP, "o_%s_%s_son.npz" % (sid, g))); ust, alt = [], []
for b in sys.argv[3].split(";"):
    poz, ac = b.split(":"); ac = ac.split(","); y = os.path.join(K.TMP, "o_sahne.npz"); OS.ciz(P, y, poz, [("kiy", T["v"], T["n"], T["f"], T["c"], T["uv"], T["W"], os.path.join(K.TMP, "kumas_firca.png"))], ayak=False); TK.blender("cek.py", y, os.path.join(K.TMP, "o_%s_%s" % (g, poz)), str(en), str(boy), *[OS.gor(k, g) for k in ac])
    for k in ac: ust.append(Image.open(os.path.join(P.O["yol"], "oyun_%s.png" % k)).convert("RGB").resize((en, boy), Image.LANCZOS)); alt.append(Image.open(os.path.join(K.TMP, "o_%s_%s_%s.png" % (g, poz, k))).convert("RGB"))
s = Image.new("RGB", (en * len(ust), boy * 2))
for i, (a, b) in enumerate(zip(ust, alt)): s.paste(a, (en * i, 0)); s.paste(b, (en * i, boy))
s.save(os.path.join(K.TMP, "s.jpg"), quality=90); print(s.size)
