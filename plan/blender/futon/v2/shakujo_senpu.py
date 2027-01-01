# Fūton rehberi 061 · Shakujō Senpū — asa dönüşünden doğan yatay hava burgusu (palet V).
# Parçalar (hepsi kökü asa göbeğinde, +Y = burgunun önü):
#   cember   : asa başında dönen iki kırık halka (300° yay, dönüş okunur) — asanın ekseni çevresinde (XY düzlemi, Godot'ta asa yerelinde)
#   burgu_dis: üç dış taşıyıcı sarmal şerit, ağız 1.7 m -> uç 0.22 m, 5.6 m boy, 1.5 tur
#   burgu_ic : iki iç akım şeridi (daha dar, daha çok tur; oyunda dıştan hızlı döner), ortada geniş görüş boşluğu
#   agiz     : burgunun ağzında eğik dişli hilal (6 kısa, dönüş yönünde kıvrık diş)
#   on_agiz  : çıkışta uçta dışa açılan 5 kısa yaprak (ön ağız açılır)
#   emis     : çekilen hedeften ağza uzanan kavisli emme çizgisi (0 -> 1 m, oyunda boyca uzatılır)
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f61_70_yardim import *
from v2_kit import basla, disa_aktar

ID = "shakujo_senpu"
basla(61)

# --- dış taşıyıcılar
dis = []
for k in range(3):
    yol = sarmal(1.7, 0.22, 0.0, 5.6, k * math.tau / 3, 1.5, 40)
    dis.append(serit(yol, lambda u: 0.42 * (1 - u) ** 0.8 + 0.05, yukari=lambda u: V(0, 1, 0), kama=0.3,
                     G=lambda u: 0.95, B=k / 3.0, uvx=1.6))
kur(birles(*dis), "burgu_dis")

# --- iç akım (daha dar, daha sık)
ic = []
for k in range(2):
    yol = sarmal(0.95, 0.12, 0.4, 5.2, k * math.pi + 0.6, 2.4, 44)
    ic.append(serit(yol, lambda u: 0.2 * (1 - u) + 0.04, yukari=lambda u: V(0, 1, 0), kama=0.3, G=0.55, B=0.5 + k * 0.3, uvx=1.2))
kur(birles(*ic), "burgu_ic")

# --- asa başı halkaları (asa ekseni Z; XY düzleminde kırık yaylar)
cm = []
for k, (r, a0) in enumerate([(0.5, 0.0), (0.64, 2.2)]):
    yol = yay(r, a0, a0 + math.radians(300), 30, z=(k * 0.2 - 0.1))
    cm.append(serit(yol, lambda u: 0.07, yukari=V(0, 0, 1), kama=0.35, G=lambda u: 0.4 + 0.6 * u, B=k * 0.5, uvx=0.8))
kur(birles(*cm), "cember")

# --- ağız hilali: halka üstünde dönüş yönünde kıvrılan 6 diş
dis_ = []
for k in range(6):
    a0 = k * math.tau / 6
    yol = []
    for i in range(12):
        u = i / 11
        a = a0 + 0.75 * u
        r = 1.78 + 0.18 * math.sin(u * math.pi) - 0.25 * u
        yol.append(V(math.cos(a) * r, 0.25 * u + 0.12 * math.sin(u * math.pi), math.sin(a) * r))
    dis_.append(serit(yol, lambda u: 0.28 * (1 - u) + 0.03, yukari=V(0, 1, 0), kama=0.35, G=0.9, B=k / 6.0, uvx=0.9))
kur(birles(*dis_), "agiz")

# --- ön ağız açılışı: uçtan dışa ve geriye kıvrılan yapraklar
on = []
for k in range(5):
    a = k * math.tau / 5 + 0.3
    yol = []
    for i in range(14):
        u = i / 13
        r = 0.2 + 1.4 * u ** 0.8
        yol.append(V(math.cos(a + 0.9 * u) * r, 5.6 + 1.2 * u - 0.6 * u * u, math.sin(a + 0.9 * u) * r))
    on.append(serit(yol, lambda u: 0.32 * math.sin(math.pi * min(1, u * 1.2 + 0.1)) + 0.03, yukari=V(0, 1, 0), kama=0.3, G=0.85, B=k / 5.0, uvx=1.0))
kur(birles(*on), "on_agiz")

# --- emme çizgisi (birim boy, hafif yay)
yol = [V(0.18 * math.sin(math.pi * i / 15), i / 15, 0.12 * math.sin(math.pi * i / 15)) for i in range(16)]
kur(serit(yol, lambda u: 0.06 * (1 - 0.6 * u), yukari=V(0, 0, 1), kama=0.4, G=0.7, B=0.2, uvx=0.25), "emis")

disa_aktar(ID)
if "--onizle" in sys.argv:
    VP = ["4D727F", "94C3C4", "DBF4F1"]
    onizle(ID, {"burgu_dis": ("akim", VP), "burgu_ic": ("akim", VP), "agiz": ("akim", VP), "on_agiz": ("akim", VP),
                "cember": ("akim", VP), "emis": ("akim", VP)},
           yerlesim={"cember": (-3.5, 0, 0), "emis": (-3.5, 2, 0)},
           acilar=[("yan", (12, 3, 0.5), (0, 3, 0), 9.0), ("ust", (0, 3, 14), (0, 3, 0), 10.0), ("on", (3, -6, 3), (0, 2.5, 0), 9.0)])
