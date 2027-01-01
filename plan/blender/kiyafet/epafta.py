"""epafta.py <set> <no> <ad> "<BAŞLIK>" : üstte OYUN görüntüsü, altta cik/ dosyası (oyuna gidecek ağın kendisi, renkleri aynen); erkek + kadın tam takım + iki düzeltme yakın çekimi"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K, osahne as OS, ebak
from PIL import Image, ImageDraw, ImageFont
sid, no, ad, bas = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]; GUN = os.path.join(K.ROOT, "Ekran görüntüleri", "2026-12-24"); W = 2400; en, boy = 620, 1000
def cek(g, liste):
    P = OS.Kisi(sid, g); R = {}
    for poz in ("durus", "kosu"):
        ac = [k for k in liste if (k in ("kon", "kar")) == (poz == "kosu")]
        if ac: R.update(zip(ac, ebak.cek(P, sid, g, "cik", poz, ac, en, boy, "ep_%s_%s" % (g, poz))))
    return [(Image.open(os.path.join(P.O["yol"], "oyun_%s.png" % k)).convert("RGB").resize((en, boy), Image.LANCZOS), R[k]) for k in liste]
def yakin(g, poz, az, el, cy, b, cx):
    P = OS.Kisi(sid, g); return [ebak.cek(P, sid, g, y, poz, [("d", "d:%s,%s,%s,%s,0,%s" % (az, el, cx, cy, b))], 1000, 800, "ed_" + y)[0] for y in ("ham", "cik")]
F = lambda b, k=True: ImageFont.truetype(r"C:\Windows\Fonts\%s.ttf" % ("segoeuib" if k else "segoeui"), b); w = W // 4; h = int(boy * w / en); h2 = int(W / 4 * .8)
A = [(cek("m", ["on", "yan", "arka", "y1"]), "ERKEK · duruş ve omuz yakın"), (cek("m", ["y2", "kon", "kar"]), "ERKEK · sırt yakın, koşu"), (cek("f", ["on", "yan", "arka", "y1"]), "KADIN · duruş ve omuz yakın"), (cek("f", ["y2", "kon", "kar"]), "KADIN · sırt yakın, koşu")]
D = [(yakin("m", "kosu", 178, 6, 1.28, .5, 0), "ERKEK · sırt ve yaka altı, koşu"), (yakin("f", "durus", 158, 8, 1.2, .5, -.03), "KADIN · yaka köşesi ve omuz")]
S = Image.new("RGB", (W, 116 + (2 * h + 22) * 4 + h2 + 70), (28, 32, 38)); d = ImageDraw.Draw(S); d.text((34, 24), "%d. %s" % (no, bas), font=F(50), fill=(240, 236, 226)); t = "üstte OYUN, altta BLENDER (oyuna gidecek dosya)"; d.text((W - 34 - d.textlength(t, font=F(30, False)), 40), t, font=F(30, False), fill=(200, 200, 200)); y = 104
def yazi(x, y, et, rk, z): b = d.textlength(et + "   " + z, font=F(28)) + 30; d.rectangle((x, y, x + b, y + 44), fill=(28, 32, 38)); d.text((x + 14, y + 3), et, font=F(28), fill=rk); d.text((x + 14 + d.textlength(et + "   ", font=F(28)), y + 3), z, font=F(28), fill=(240, 236, 226))
OY, BL = (120, 200, 255), (255, 176, 70)
for L, z in A:
    ek = (W - w * len(L)) // 2
    for r, (et, rk) in enumerate((("OYUN", OY), ("BLENDER", BL))):
        for i, x in enumerate(L): S.paste(x[r].resize((w, h), Image.LANCZOS), (ek + i * w, y))
        yazi(0, y, et, rk, z); y += h + (4 if r == 0 else 18)
d.text((16, y), "İki düzeltme yakından", font=F(32), fill=(240, 236, 226)); y += 50
for k, (c, z) in enumerate(D):
    for r in range(2): S.paste(c[r].resize((w - 4, h2), Image.LANCZOS), (k * 2 * w + r * w, y)); yazi(k * 2 * w + r * w, y, ("OYUN", "BLENDER")[r], (OY, BL)[r], z if r == 0 else "")
yol = os.path.join(GUN, "kiyafet_%d_%s.jpg" % (no, ad)); S.save(yol, quality=90); S.resize((1000, int(S.size[1] * 1000 / W))).save(os.path.join(K.TMP, "sp.jpg"), quality=88); print("PAFTA", yol, S.size)
