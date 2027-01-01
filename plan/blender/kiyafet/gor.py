"""gor.py <ad,ad,...> [boy] : oyundaki (üst) ve toplu hattan çıkan (alt) ağ yan yana → _tmp/kiyafet_bl/gor/<ad>.jpg"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, osahne as OS, takim as TK, ham
from PIL import Image
D = os.path.join(K.TMP, "gor"); os.makedirs(D, exist_ok=True); boy = int(sys.argv[2]) if len(sys.argv) > 2 else 620; en = int(boy * .6); PZ = (("durus", ("uc", "yan", "arka", "y1", "y2")), ("kosu", ("uc", "kar")))
for ad in sys.argv[1].split(","):
    on = os.environ.get("AD_CIKTI", ad); P = OS.Kisi("set_chunin", ad[-1]); s = Image.new("RGB", (en * 7, boy * 2))
    for j, kl in enumerate(("ham", os.environ.get("KL", "cik_t"))):
        o = ham.oku(ad, kl); x = 0
        for poz, ac in PZ:
            y = os.path.join(D, "%s_%s.npz" % (on, kl)); OS.ciz(P, y, poz, [("kiy", o["v"].astype(float), K.nrm(o["n"].astype(float)), o["f"], np.c_[o["c"][:, :3], np.zeros(len(o["v"]))], None, o["W"], None)], ayak=True)
            TK.blender("cek.py", y, os.path.join(D, "%s_%s_%s" % (on, kl, poz)), str(en), str(boy), *[OS.gor(k, ad[-1]) for k in ac]); os.remove(y)
            for k in ac: q = os.path.join(D, "%s_%s_%s_%s.png" % (on, kl, poz, k)); s.paste(Image.open(q).convert("RGB"), (x, j * boy)); os.remove(q); x += en
    s.save(os.path.join(D, on + ".jpg"), quality=88); print(ad, s.size)
