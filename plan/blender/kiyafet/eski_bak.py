"""eski_bak.py <çıktı.jpg> <set_g,set_g,...> [klasör=ham] : oyundaki (eski) kıyafetin ön | yan | arka görüntüsü, etiketli sık pafta (tarif yazarken kaynak)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, osahne as OS, takim as TK, ham
from PIL import Image, ImageDraw, ImageFont
cik, L = sys.argv[1], sys.argv[2].split(","); kl = sys.argv[3] if len(sys.argv) > 3 else "ham"; boy = 420; en = int(boy * .6); D = os.path.join(K.TMP, "eski_bak"); os.makedirs(D, exist_ok=True)
AC = ("uc", "yan", "arka"); F = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 16); n = 4
S = Image.new("RGB", (n * en * 3, -(-len(L) // n) * boy), (90, 100, 110)); d = ImageDraw.Draw(S)
for i, ad in enumerate(L):
    o = ham.oku(ad, kl); P = OS.Kisi("set_chunin", ad[-1]); y = os.path.join(D, ad + ".npz")
    OS.ciz(P, y, "durus", [("kiy", o["v"].astype(float), K.nrm(o["n"].astype(float)), o["f"], np.c_[o["c"][:, :3], np.zeros(len(o["v"]))], None, o["W"], None)], ayak=True)
    TK.blender("cek.py", y, os.path.join(D, ad), str(en), str(boy), *[OS.gor(k, ad[-1]) for k in AC]); os.remove(y)
    x0, y0 = (i % n) * en * 3, (i // n) * boy
    for j, k in enumerate(AC): q = os.path.join(D, "%s_%s.png" % (ad, k)); S.paste(Image.open(q).convert("RGB"), (x0 + j * en, y0)); os.remove(q)
    d.rectangle((x0, y0, x0 + 9 * len(ad) + 8, y0 + 20), fill="black"); d.text((x0 + 4, y0 + 2), ad, fill=(255, 255, 0), font=F)
S.save(cik, quality=86); print("PAFTA", cik, S.size)
