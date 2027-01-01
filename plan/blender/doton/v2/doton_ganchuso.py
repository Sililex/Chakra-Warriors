# Doton: Ganchūsō v2 (Doton rehberi kart 038, palet T): iri, çok yüzlü kaya mızrakları (kalın kama tabanı, uzun keskin sırtlar).
# Parçalar: dört kama mızrak (gerçek boy ~2.6 m, oyunda tekdüze ölçeklenir; taban 0.4 m gömülü koyu kök; 5-6 geniş yüz, bir yüz tek
# geniş gölge düzlemi; uç yana kayık, her biri farklı eğim), taban çevresinde dışa devrilen kabuk levhaları + koyu yarık, köşelerden
# düşen ağır kırıklar. İnce toprak mızrağından (001) ayrımı: kalın dip, az ve geniş taş yüzü, pahlı sırt.
# Çıkış: godot/data/fx_doton_ganchuso.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d33_40_yardim import *

basla(38)
ID = "doton_ganchuso"
toplam = 0
H = 2.6

for v in range(4):
    random.seed(380 + v * 7)
    ns = [5, 6, 5, 4][v]
    rb = [0.62, 0.56, 0.66, 0.52][v]
    pts = []
    a0 = random.uniform(0, math.tau)
    for i in range(ns):
        a = a0 + i / ns * math.tau + random.uniform(-0.25, 0.25)
        r = rb * random.uniform(0.8, 1.15) * (1.25 if i == 0 else 1.0)   # bir yan kama gibi taşar
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r * 0.8, -0.4)))
        pts.append(Vector((math.cos(a) * r * 0.95, math.sin(a) * r * 0.78, 0.15)))
    # orta kuşak: dışa taşan omuzlar (kalın gövde), üst kuşak: uca doğru kayık iki kırık sırt (uzun sırtlar farklı eğimde)
    uc = Vector((random.uniform(-0.3, 0.3), random.uniform(-0.3, 0.3), H))
    for i in range(ns):
        a = a0 + (i + 0.5) / ns * math.tau + random.uniform(-0.3, 0.3)
        z = random.uniform(0.75, 1.25)
        r = rb * random.uniform(0.74, 0.92)
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r * 0.8, z)) + uc * (z / H) * Vector((0.6, 0.6, 0)))
    for i in range(2):
        a = a0 + (i * 2.4 + 0.3) + random.uniform(-0.3, 0.3)
        z = random.uniform(1.7, 2.05)
        r = rb * random.uniform(0.38, 0.5)
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r * 0.8, z)) + uc * (z / H) * Vector((0.9, 0.9, 0)))
    pts.append(uc)
    pts.append(uc + Vector((0.05, -0.03, -0.25)))   # uçta kısa ikinci yüz (kırık uç)
    toplam += ucgen_say(kaya("tas_kama%d" % v, pts, pah=0.03, kok_z=-0.05, kok_bant=0.18, keskin=34.0, birles=10.0,
                             a_fn=lambda p, m, b: 1.0 - 0.7 * max(0.0, min(1.0, p.z / H)) + 0.05 * noise.noise(p * 3.0), evre=v * 0.25))

# taban kabuğu: Ø ~1.6, dışa devrik 8 levha + koyu yarık
random.seed(388)
parca = []
for i in range(8):
    a = i / 8 * math.tau + random.uniform(-0.12, 0.12)
    r0 = 0.62 + random.uniform(-0.05, 0.08)
    w, dd, t = random.uniform(0.28, 0.4), random.uniform(0.22, 0.34), random.uniform(0.07, 0.1)
    yon = Vector((math.cos(a), math.sin(a), 0))
    yan = Vector((-math.sin(a), math.cos(a), 0))
    eg = math.radians(random.uniform(22, 45))
    up = Vector((0, 0, 1)) * math.cos(eg) + yon * math.sin(eg)
    ic = yon * math.cos(eg) - Vector((0, 0, 1)) * math.sin(eg)
    mrk = yon * r0 + Vector((0, 0, 0.05))
    pts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (0, 1):
                k = 1.0 + random.uniform(-0.15, 0.15)
                pts.append(mrk + yan * sx * w * 0.5 * k + ic * sy * dd * 0.5 * k + up * (sz * t) - Vector((0, 0, 0.1)) * (1 - sz))
    parca.append(kaya("tas_kb%d" % i, pts, pah=0.02, kok_z=0.0, kok_bant=0.08))
y = Yap()
m0 = y.nokta(Vector((0, 0, 0.015)), 0.0, 0.0, 0.0, (0.5, 0.5))
hk = []
for j in range(16):
    a = j / 16 * math.tau
    rr = 0.62 * (1 + 0.1 * math.sin(a * 3 + 0.4) + 0.08 * math.sin(a * 7))
    hk.append(y.nokta(Vector((math.cos(a) * rr, math.sin(a) * rr, 0.015)), 0.0, 0.0, 0.0, (0.5, 0.5)))
for j in range(16):
    y.F.append((m0, hk[j], hk[(j + 1) % 16]))
cu = yap_kur(y, "tas_kbc")
cu["sert"] = 1
toplam += ucgen_say(birlestir("tas_kabuk", parca + [cu]))

# ağır kırıklar (köşelerden düşen, 0.25-0.35 m)
for v in range(3):
    random.seed(3890 + v)
    pts = tas_noktalari(0.17 + 0.03 * v, 0.13, 0.11, n=9, puruz=0.25)
    toplam += ucgen_say(kaya("tas_kirik%d" % v, pts, pah=0.015))

print("TOPLAM UCGEN", toplam)
disa_aktar(ID)
if "--onizle" in sys.argv:
    yer = {"tas_kama0": (-2.4, 0, 0), "tas_kama1": (-0.8, 0, 0), "tas_kama2": (0.8, 0, 0), "tas_kama3": (2.4, 0, 0),
           "tas_kabuk": (-0.8, 0, 0), "tas_kirik0": (0.0, -1.2, 0.1), "tas_kirik1": (0.5, -1.0, 0.1), "tas_kirik2": (1.5, -1.2, 0.1)}
    onizle_isikli(ID, "T", yer, [("on", (0, -9, 1.6), (0, 0, 1.2), 6.5), ("yan", (9, 0, 1.6), (0, 0, 1.2), 6.5),
                                 ("ust", (0, -0.4, 9), (0, -0.4, 0), 6.5), ("omuz", (2.0, -7, 3.0), (0, 0, 1.0), -30)])
