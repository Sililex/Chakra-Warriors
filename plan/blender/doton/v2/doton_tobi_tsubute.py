# Doton: Tobi Tsubute v2 (Doton rehberi kart 033, palet T): havada bekleyip hızlanan AYRI taşlar.
# Parçalar: dört uçan taş (uzun eksenleri farklı; alt yüzünde yerden koptuğu koyu kök), yerden kalkış yuvası (kopmuş kabuk levhaları +
# koyu çukur), isabette kenarından yontulan yongalar. Sert parçalar dışbükey kabuk + tek pah (geniş düzlem, temiz ışık sırtı).
# Çıkış: godot/data/fx_doton_tobi_tsubute.bin  (Blender +Y = ileri / Godot -Z)
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d33_40_yardim import *

basla(33)
ID = "doton_tobi_tsubute"

# ---------------------------------------------------------------- 1) uçan taşlar: ~0.9 m uzun; uzun eksen sırayla ileri / çapraz / dik / yatık
olcu = [((0.3, 0.5, 0.26), (0, 0, 0)), ((0.42, 0.34, 0.24), (0, 0, 35)), ((0.28, 0.36, 0.42), (20, 0, 0)), ((0.38, 0.46, 0.22), (0, 25, -20))]
toplam = 0
for v, ((rx, ry, rz), don) in enumerate(olcu):
    random.seed(330 + v)
    pts = tas_noktalari(rx, ry, rz, n=10, puruz=0.22)
    # bir ucu sivri, öbür ucu küt (yönü okunur): ön uçtaki noktaları uzat
    for p in pts:
        if p.y > ry * 0.5:
            p.y *= 1.25
            p.x *= 0.8
            p.z *= 0.85
    Rm = Matrix.Rotation(math.radians(don[2]), 3, 'Z') @ Matrix.Rotation(math.radians(don[1]), 3, 'Y') @ Matrix.Rotation(math.radians(don[0]), 3, 'X')
    pts = [Rm @ p for p in pts]
    zmin = min(p.z for p in pts)
    # alt yüz: yerden koptuğu koyu kök (R düşük), üst yüz ışık alan kaya; çözülme uçlardan / kenarlardan başlar
    ob = kaya("tas_ucan%d" % v, pts, pah=0.022, kok_z=zmin + 0.04, kok_bant=0.12, evre=v * 0.25)
    toplam += ucgen_say(ob)

# ---------------------------------------------------------------- 2) yuva: taşın koptuğu yerde dışa devrilmiş kabuk levhaları + koyu çukur (Ø ~1.1)
random.seed(340)
parca = []
for i in range(7):
    a = i / 7 * math.tau + random.uniform(-0.15, 0.15)
    r0 = 0.42 + random.uniform(-0.04, 0.05)
    w = random.uniform(0.16, 0.24)
    d = random.uniform(0.14, 0.22)
    t = random.uniform(0.05, 0.08)
    yon = Vector((math.cos(a), math.sin(a), 0))
    yan = Vector((-math.sin(a), math.cos(a), 0))
    eg = math.radians(random.uniform(18, 38))   # dışa devrik
    up = Vector((0, 0, 1)) * math.cos(eg) + yon * math.sin(eg)
    ic = yon * math.cos(eg) - Vector((0, 0, 1)) * math.sin(eg)
    mrk = yon * r0 + Vector((0, 0, 0.03))
    pts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (0, 1):
                k = 1.0 + random.uniform(-0.15, 0.15)
                pts.append(mrk + yan * sx * w * 0.5 * k + ic * sy * d * 0.5 * k + up * (sz * t) - Vector((0, 0, 0.06)) * (1 - sz))
    parca.append(kaya("tas_yv%d" % i, pts, pah=0.015, kok_z=0.0, kok_bant=0.06))
# çukur: düzensiz koyu disk (R = 0 → koyu kök rengi), zeminin hemen üstünde
y = Yap()
merk = y.nokta(Vector((0, 0, 0.012)), 0.0, 0.0, 0.0, (0.5, 0.5))
hk = []
for j in range(14):
    a = j / 14 * math.tau
    rr = 0.4 * (1 + 0.12 * math.sin(a * 3 + 1.1) + 0.06 * math.sin(a * 7))
    hk.append(y.nokta(Vector((math.cos(a) * rr, math.sin(a) * rr, 0.012)), 0.0, 0.0, 0.0, (0.5 + math.cos(a) * 0.5, 0.5 + math.sin(a) * 0.5)))
for j in range(14):
    y.F.append((merk, hk[j], hk[(j + 1) % 14]))
cuk = yap_kur(y, "tas_cukur")
cuk["sert"] = 1
yuva = birlestir("tas_yuva", parca + [cuk])
toplam += ucgen_say(yuva)

# ---------------------------------------------------------------- 3) yongalar: isabette kenardan kopan ince, köşeli parçalar (~0.14 m)
for v in range(3):
    random.seed(350 + v)
    pts = tas_noktalari(0.08 + 0.02 * v, 0.06, 0.035, n=8, puruz=0.3)
    toplam += ucgen_say(kaya("tas_yonga%d" % v, pts, pah=0.01))

print("TOPLAM UCGEN", toplam)
disa_aktar(ID)
if "--onizle" in sys.argv:
    yer = {"tas_ucan0": (-1.6, 0, 1.4), "tas_ucan1": (-0.5, 0, 1.6), "tas_ucan2": (0.6, 0, 1.5), "tas_ucan3": (1.7, 0, 1.4),
           "tas_yuva": (0, -1.6, 0), "tas_yonga0": (-1.0, -1.6, 0.1), "tas_yonga1": (1.0, -1.6, 0.1), "tas_yonga2": (1.3, -1.2, 0.1)}
    onizle_isikli(ID, "T", yer, [("on", (0, -7, 1.6), (0, 0, 0.9), 5.0), ("yan", (7, 0, 1.6), (0, -0.5, 0.9), 5.0),
                                 ("ust", (0, -0.6, 8), (0, -0.6, 0), 5.5), ("omuz", (1.2, -4.5, 2.6), (0, -0.4, 0.9), -35)])
