# Fūton rehberi 065 · Bijūdama Rasenshuriken — koyu Bijūdama merkezi ve parlak rüzgâr kanatları (palet R + #171320 mat dolgu).
# Disk XY düzleminde (Z normal), +Y uçuş yönü; birim yarıçap çekirdek.
#   kara      : mat koyu küre (birim; çoğu #171320, ince mor akış damarları)
#   kok_bicak : hazırlık sonunda kürenin çevresine yerleşen sekiz ince bıçak kökü (kısa kıvrık diken)
#   bicak     : dört ince, parlak kanat; kökleri küre yüzeyinde, aralarında geniş boşluk (koyu gövde seçilir)
#   toplanma  : içe kıvrılan altı ince mor akım (başın üstünde sıkışma)
#   iz        : gövdeden ayrı kökte, arkada iki sarmal ince iz
#   kusak     : çarpmada kara kürenin dışında dönen açık renkli kesme kuşağı (birim yarıçapta 28 kısa eğik bıçak)
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f61_70_yardim import *
from v2_kit import basla, disa_aktar

ID = "bijudama_rasenshuriken"
basla(65)

kr = kure_kutle(1.0, m=22, n=14, ton=lambda la, lo: 0.36 + (0.3 if math.sin(lo * 3 + la * 6) > 0.86 else 0.0), r_fn=lambda la, lo: 0.04,
                puruz=0.03)
kur(kr, "kara")

kb = []
for k in range(8):
    a = k * math.tau / 8
    yol = [V(math.cos(a + 0.5 * u) * (1.0 + 0.55 * u), math.sin(a + 0.5 * u) * (1.0 + 0.55 * u), 0.05 * math.sin(math.pi * u))
           for u in [i / 9 for i in range(10)]]
    kb.append(serit(yol, lambda u: 0.14 * (1 - u) + 0.02, yukari=V(0, 0, 1), kama=0.35, G=0.95, B=k / 8, uvx=0.4))
kur(birles(*kb), "kok_bicak")

bc = []
for b in range(4):
    t0 = b * math.pi / 2
    yol = [V(math.cos(t0 + 1.0 * u) * (0.98 + 2.9 * u ** 0.9), math.sin(t0 + 1.0 * u) * (0.98 + 2.9 * u ** 0.9), 0.03 * math.sin(math.pi * u))
           for u in [i / 23 for i in range(24)]]
    bc.append(serit(yol, lambda u: 0.3 * math.sin(math.pi * min(1.0, 0.15 + u * 0.85)) + 0.03, yukari=V(0, 0, 1), kama=0.3, G=1.0, B=b / 4, uvx=1.0))
    # ince arka saç çizgisi (kanadın arkasında, kopuk)
    yol2 = [V(math.cos(t0 - 0.25 + 0.95 * u) * (1.05 + 2.3 * u), math.sin(t0 - 0.25 + 0.95 * u) * (1.05 + 2.3 * u), 0.0)
            for u in [i / 15 for i in range(16)]]
    bc.append(serit(yol2[3:13], lambda u: 0.06, yukari=V(0, 0, 1), kama=0.3, G=0.5, B=b / 4 + 0.1, uvx=0.6, R=lambda u: 0.2 + 0.6 * u))
kur(birles(*bc), "bicak")

tp = []
for k in range(6):
    yol = []
    for i in range(22):
        u = i / 21
        a = k * math.tau / 6 + 3.6 * u
        r = 3.2 * (1 - u) ** 1.2 + 0.9
        yol.append(V(math.cos(a) * r, math.sin(a) * r, 0.8 * math.sin(math.pi * u) * (1 if k % 2 else -1)))
    tp.append(serit(yol, lambda u: 0.05 + 0.1 * u, yukari=V(0, 0, 1), kama=0.3, G=0.7, B=k / 6, uvx=0.8))
kur(birles(*tp), "toplanma")

iz = []
for k in range(2):
    iz.append(serit(sarmal(1.7, 1.2, -0.5, -6.0, k * math.pi, 0.9, 30), lambda u: 0.16 * (1 - u) + 0.03, yukari=V(0, 1, 0), kama=0.3,
                    G=0.8, B=k * 0.5, uvx=1.0))
kur(birles(*iz), "iz")

ks = []
for k in range(28):
    a = k * math.tau / 28
    yol = [V(math.cos(a + 0.28 * u) * (0.86 + 0.16 * u), math.sin(a + 0.28 * u) * (0.86 + 0.16 * u), 0.04 * math.sin(k * 2.3) * (1 - u))
           for u in [i / 7 for i in range(8)]]
    ks.append(serit(yol, lambda u: 0.035 * (1 - u) + 0.008, yukari=V(0, 0, 1), kama=0.3, G=0.95, B=k / 28, uvx=0.15))
kur(birles(*ks), "kusak", sert=True)

disa_aktar(ID)
if "--onizle" in sys.argv:
    RP = ["236AA3", "65CCED", "E0FCFF"]
    VI = ["2A1F40", "8C6BC0", "E4D8FF"]
    onizle(ID, {"kara": ("ton", ["8C6BC0", "2A1F40", "171320"]), "kok_bicak": ("akim", RP), "bicak": ("akim", RP), "toplanma": ("akim", VI),
                "iz": ("akim", VI), "kusak": ("akim", RP)},
           yerlesim={"toplanma": (9, 0, 0), "kusak": (-8, 0, 0), "kok_bicak": (-8, -4, 0)},
           acilar=[("ust", (0, -1, 20), (0, -1, 0), 22.0), ("arka", (5, -12, 5), (0, -1, 0), 13.0)])
