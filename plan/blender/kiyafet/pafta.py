"""pafta.py <no> : erkek + kadın görüntülerini çeker, tek paftaya dizer, Ekran görüntüleri/<gün>/kiyafet_<no>_<ad>.jpg, glb'leri yazar"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, takim as TK, sahne, importlib
from PIL import Image, ImageDraw, ImageFont
no = int(sys.argv[1]); GUN = os.path.join(K.ROOT, "Ekran görüntüleri", "2026-12-24"); os.makedirs(GUN, exist_ok=True); T0 = TK.yukle(no); ad = str(T0["ad"]); G0 = K.Govde("m"); EKP = {}
try: EKP = importlib.import_module("ekpoz").EK.get(no, {})
except ImportError: pass
KY = importlib.import_module("ekpoz").YAKIN.get(no) if EKP is not None and os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ekpoz.py")) else None
Tf, Gf = TK.kadina(T0)
for c, T in (("m", T0), ("f", Tf)): TK.glb_yaz(no, c, T, os.path.join(K.TMP, "kiyafet_%d_%s_%s.glb" % (no, ad, c)))
def cek(c, p, gor, en, boy):
    T, G = (T0, G0) if c == "m" else (Tf, Gf); q = {"durus": K.durus(), "kosu": K.kosu()}[p]; s = "p%d_%s_%s" % (no, c, p); sahne.kur(os.path.join(K.TMP, s + ".npz"), G, q, [("kiy", T["v"], T["n"], T["f"], T["c"], T["uv"], T["W"], os.path.join(K.TMP, "kumas_firca.png"))], T["gizle"], M=TK.tam_mat(G, T, q, ekp=EKP.get(p)))
    TK.blender("cek.py", os.path.join(K.TMP, s + ".npz"), os.path.join(K.TMP, s), str(en), str(boy), *gor); return [Image.open(os.path.join(K.TMP, "%s_%s.png" % (s, g.split(":")[0]))).convert("RGB") for g in gor]
o = .91; B1, B2, B3 = 1180, 900, 900
s1 = cek("m", "durus", ["on:0,3,0,.865,0,1.84", "uc:35,6,0,.865,0,1.84", "yan:90,3,0,.865,0,1.84", "arka:180,5,0,.865,0,1.84"], 600, B1)
s2 = cek("m", "kosu", ["kon:18,5,0,.865,-.05,1.80", "kar:145,8,0,.865,-.05,1.80"], 640, B2) + cek("m", "durus", KY or ["y1:22,8,.06,1.36,0,.46", "y2:202,14,.06,1.36,0,.46"], 560, B2)
s3 = cek("f", "durus", ["on:0,3,0,%f,0,1.68" % (.865 * o), "arka:180,5,0,%f,0,1.68" % (.865 * o)], 560, B3) + cek("f", "kosu", ["kon:18,5,0,%f,-.05,1.66" % (.865 * o), "kar:145,8,0,%f,-.05,1.66" % (.865 * o)], 640, B3)
W = 2400; st = []
for S in (s1, s2, s3):
    t = sum(i.width for i in S); h = int(S[0].height * W / t); r = Image.new("RGB", (W, h)); x = 0
    for k, i in enumerate(S): w = W - x if k == len(S) - 1 else int(round(i.width * W / t)); r.paste(i.resize((w, h), Image.LANCZOS), (x, 0)); x += w
    st.append(r)
UST = 120; P = Image.new("RGB", (W, UST + sum(r.height for r in st) + 12), (36, 40, 46)); d = ImageDraw.Draw(P); F = lambda b, k=True: ImageFont.truetype(r"C:\Windows\Fonts\%s.ttf" % ("segoeuib" if k else "segoeui"), b); y = UST
d.text((36, 26), "%d. %s" % (no, str(T0["baslik"])), font=F(52), fill=(240, 236, 226)); d.text((W - 330, 30), "BLENDER", font=F(52), fill=(232, 160, 62))
for r, yz in zip(st, ("ERKEK · duruş", "ERKEK · koşu + omuz / yaka yakın", "KADIN · duruş + koşu")):
    P.paste(r, (0, y)); d.rectangle((0, y, 20 + d.textlength(yz, font=F(30)) + 16, y + 48), fill=(36, 40, 46)); d.text((18, y + 3), yz, font=F(30), fill=(240, 236, 226)); y += r.height + 6
yol = os.path.join(GUN, "kiyafet_%d_%s.jpg" % (no, ad)); P.save(yol, quality=92); print("PAFTA", yol, P.size)
