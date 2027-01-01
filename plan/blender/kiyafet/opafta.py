"""opafta.py <set> <no> <ad> <başlık> : üstte OYUN, altta BLENDER, aynı açılar; erkek + kadın; glb'leri de yazar"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, osahne as OS, takim as TK, ocik
from PIL import Image, ImageDraw, ImageFont
sid, no, ad, bas = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]; GUN = os.path.join(K.ROOT, "Ekran görüntüleri", "2026-12-24"); W = 2400; bilgi = {}
if "glbsiz" not in sys.argv:
    for g in "mf": bilgi[g] = ocik.yaz(sid, g, no, ad); print(bilgi[g])
def cek(g, liste, en, boy):
    P = OS.Kisi(sid, g); T = np.load(os.path.join(K.TMP, "o_%s_%s_son.npz" % (sid, g))); R = {}
    for poz in ("durus", "kosu"):
        ac = [k for k in liste if (k[0] == "k") == (poz == "kosu")]
        if not ac: continue
        y = os.path.join(K.TMP, "o_sahne.npz"); OS.ciz(P, y, poz, [("kiy", T["v"], T["n"], T["f"], T["c"], T["uv"], T["W"], os.path.join(K.TMP, "kumas_firca.png"))], ayak=False); TK.blender("cek.py", y, os.path.join(K.TMP, "op_%s_%s" % (g, poz)), str(en), str(boy), *[OS.gor(k, g) for k in ac])
        for k in ac: R[k] = Image.open(os.path.join(K.TMP, "op_%s_%s_%s.png" % (g, poz, k))).convert("RGB")
    return [(Image.open(os.path.join(P.O["yol"], "oyun_%s.png" % k)).convert("RGB").resize((en, boy), Image.LANCZOS), R[k]) for k in liste]
en, boy = 620, 1000; A = cek("m", ["on", "uc", "yan", "arka"], en, boy); B = cek("m", ["y1", "y2", "kon", "kar"], en, boy); C = cek("f", ["on", "arka", "y1", "kon"], en, boy)
F = lambda b, k=True: ImageFont.truetype(r"C:\Windows\Fonts\%s.ttf" % ("segoeuib" if k else "segoeui"), b); w = W // 4; h = int(boy * w / en); UST = 116; S = Image.new("RGB", (W, UST + (2 * h + 22) * 3), (28, 32, 38)); d = ImageDraw.Draw(S); d.text((34, 24), "%d. %s" % (no, bas), font=F(50), fill=(240, 236, 226)); t = "üstte OYUN, altta BLENDER"; d.text((W - 34 - d.textlength(t, font=F(44)), 28), t, font=F(44), fill=(232, 160, 62)); y = UST
for L, yz in ((A, "ERKEK · duruş"), (B, "ERKEK · omuz / yaka yakın + koşu"), (C, "KADIN · duruş, yakın, koşu")):
    for r, (et, rk) in enumerate((("OYUN", (120, 200, 255)), ("BLENDER", (255, 176, 70)))):
        for i, x in enumerate(L): S.paste(x[r].resize((w, h), Image.LANCZOS), (i * w, y))
        z = "%s   %s" % (et, yz); d.rectangle((0, y, d.textlength(z, font=F(30)) + 34, y + 48), fill=(28, 32, 38)); d.text((16, y + 3), et, font=F(30), fill=rk); d.text((16 + d.textlength(et + "   ", font=F(30)), y + 3), yz, font=F(30), fill=(240, 236, 226)); y += h + (4 if r == 0 else 18)
yol = os.path.join(GUN, "kiyafet_%d_%s.jpg" % (no, ad)); S.save(yol, quality=91); print("PAFTA", yol, S.size)
