"""npc_catalog.py hücrelerini yazılı katalog sayfalarına birleştirir (sistem Python + PIL).
Çıktı: Ekran görüntüleri/2026-12-14/assets/npc_catalog_<n>.png (sayfa başına 6 eşya)."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = r"D:\Naruto 3D Game"
CELL = os.path.join(ROOT, "_tmp", "assets", "render", "npc_cat")
OUT = os.path.join(ROOT, "Ekran görüntüleri", os.environ.get("SHOT_DAY") or __import__("time").strftime("%Y-%m-%d"), "assets")
meta = json.load(open(os.path.join(CELL, "meta.json"), encoding="utf-8"))
order = [l.split('"')[1] for l in open(os.path.join(os.path.dirname(__file__), "npc_catalog.py"), encoding="utf-8")
         if l.strip().startswith('"npc_') and '": (' in l]
font = ImageFont.truetype("arial.ttf", 17)
fontb = ImageFont.truetype("arialbd.ttf", 19)
FW, FH, CW = 300, 400, 400
LAB = 92
PER = 6
pages = [order[i:i + PER] for i in range(0, len(order), PER)]
for pi, names in enumerate(pages, 1):
    W = 2 * (FW + CW) + 30
    H = 3 * (FH + LAB) + 10
    sh = Image.new("RGB", (W, H), (245, 243, 236))
    d = ImageDraw.Draw(sh)
    for k, n in enumerate(names):
        x = (k % 2) * (FW + CW + 30); y = (k // 2) * (FH + LAB)
        sh.paste(Image.open(os.path.join(CELL, n + "_full.png")).resize((FW, FH)), (x, y))
        sh.paste(Image.open(os.path.join(CELL, n + "_close.png")).resize((CW, CW)), (x + FW, y))
        m = meta[n]
        mx = max(m["arms"].values()) if m["arms"] else 0
        reach = "ulaşır" if mx <= 0.68 else "KOL YETMEZ"
        hh = ", ".join("%s %.2f m" % (kk, v) for kk, v in m["hand_h"].items())
        d.text((x + 4, y + FH + 4), "%s  —  %d üçgen  %s" % (n, m["tris"], "HAREKETLİ" if m["anims"] else ""), fill=(20, 20, 20), font=fontb)
        d.text((x + 4, y + FH + 28), "rol: %s" % m["role"], fill=(40, 40, 40), font=font)
        d.text((x + 4, y + FH + 49), "ölçü %.2f x %.2f x %.2f m   tutma: %s" % (tuple(m["size"]) + (", ".join(m["grips"]),)), fill=(40, 40, 40), font=font)
        d.text((x + 4, y + FH + 70), "el yüksekliği: %s   kol boyu en çok %.2f m (%s)" % (hh or "-", mx, reach), fill=(40, 40, 40), font=font)
    d.text((W - 560, H - 22), "pembe = tutma noktası, sarı = sap ekseni (+Z), camgöbeği = avuç (+Y); figür 1,7 m", fill=(60, 60, 60), font=font)
    p = os.path.join(OUT, "npc_catalog_%d.png" % pi)
    sh.save(p)
    print(p)
