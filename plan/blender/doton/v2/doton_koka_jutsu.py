# Doton: Kōka Jutsu v2 (Doton rehberi kart 034, palet A): bedenin KENDİ yüzeyinde gri-mavi sertleşme (zırh kabuğu yok, silüet korunur).
# Sertleşmenin kendisi oyunda bedenin üstüne giydirilen gölgelendiricidir (godot/scripts/combat/fx/doton_v2/doton_koka_jutsu.gd);
# burada yalnız hazırlıktaki katı parçalar: ayak çevresinden deriye sıçrayan ince taş pulları (3 çeşit) ve ayak çevresinde kalkıp inen
# ince basınç levhaları (3 çeşit; alt yüzü gömülü koyu kök). Çıkış: godot/data/fx_doton_koka_jutsu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d33_40_yardim import *

basla(34)
ID = "doton_koka_jutsu"
toplam = 0

# ---------------------------------------------------------------- 1) pullar: ~0.12 m, ince (deriye yapışan kabuk pulu), kenarı pahlı
for v in range(3):
    random.seed(3400 + v)
    pts = []
    n = 6 + v
    for i in range(n):
        a = i / n * math.tau + random.uniform(-0.25, 0.25)
        r = 0.06 * random.uniform(0.8, 1.2)
        for z in (-0.012, 0.014):
            pts.append(Vector((math.cos(a) * r * (1.25 if i % 2 else 1.0), math.sin(a) * r, z + 0.006 * math.cos(a * 2))))
    toplam += ucgen_say(kaya("tas_pul%d" % v, pts, pah=0.006, keskin=30.0))

# ---------------------------------------------------------------- 2) levhalar: ~0.55 x 0.16, üstü kırık eğik (en çok ~0.22 m), alt 0.3 m gömülü (koyu kök)
for v in range(3):
    random.seed(3410 + v)
    w, d = 0.55 * random.uniform(0.85, 1.1), 0.16 * random.uniform(0.85, 1.15)
    pts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            pts.append(Vector((sx * w / 2 * random.uniform(0.85, 1.0), sy * d / 2 * (0.7 if sx > 0 else 1.0), -0.3)))
    # kırık, eğik üst kenar: bir yan yüksek, öbürü kopuk; arka yüz öne doğru incelir (kama)
    for i in range(4):
        x = (-0.5 + i / 3) * w * random.uniform(0.8, 0.95)
        ust = 0.02 + 0.2 * (1 - abs(i - (1 + v % 2)) / 2.5) + random.uniform(-0.04, 0.04)
        for sy in (-1, 1):
            pts.append(Vector((x, sy * d / 2 * (0.35 + 0.3 * random.random()) - 0.02, ust - (0.05 if sy > 0 else 0.0))))
    toplam += ucgen_say(kaya("tas_levha%d" % v, pts, pah=0.018, kok_z=-0.12, kok_bant=0.12, keskin=30.0))

print("TOPLAM UCGEN", toplam)
disa_aktar(ID)
if "--onizle" in sys.argv:
    yer = {"tas_pul0": (-0.5, 0, 0.6), "tas_pul1": (-0.25, 0, 0.6), "tas_pul2": (0.0, 0, 0.6),
           "tas_levha0": (0.5, 0, 0.3), "tas_levha1": (1.0, 0, 0.3), "tas_levha2": (1.5, 0, 0.3)}
    onizle_isikli(ID, "A", yer, [("on", (0.5, -4, 0.8), (0.5, 0, 0.4), 2.6), ("yan", (4, 0, 0.8), (0.5, 0, 0.4), 2.6),
                                 ("ust", (0.5, -0.3, 4), (0.5, 0, 0.3), 2.8), ("omuz", (1.5, -3, 1.6), (0.5, 0, 0.4), -45)])
