# Fūton rehberi 068 · Sunaarashi no Jutsu — geniş alanı aşındıran sabit kum fırtınası (palet S).
#   sinir_parca : alan sınırının bir parçası (yay 30°, r 9 m; kök = parçanın ortası, +Y dışa): kesik dikey kum perdeleri,
#                 oyunda 12 parça her biri kendi zemin yüksekliğine oturur (parçalı yoğunluk sınırı)
#   bant0..2    : alanı baştan başa geçen uzun yatay tanecik bantları (+Y boyunca 18 m; genişlik dikey, dalgalı)
#   perde       : içerideki kişinin kişisel görüş perdesi (iki sarmal kum şeridi, r 0.6, 0.2-2.0 m)
#   cizik       : aşınma darbesinde hedefte açılan küçük çizikler (dört kısa keskin kesik)
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f61_70_yardim import *
from v2_kit import basla, disa_aktar

ID = "suna_arashi_no_jutsu"
basla(68)
R = 9.0

sp = []
for j, (h, w, a0, a1) in enumerate([(0.35, 0.55, -15, 12), (0.9, 0.7, -9, 15), (1.6, 0.5, -15, 3), (2.1, 0.35, 5, 15)]):
    yol = []
    for i in range(14):
        u = i / 13
        a = math.radians(a0 + (a1 - a0) * u)
        yol.append(V(math.sin(a) * R, math.cos(a) * R - R, h + 0.12 * math.sin(u * 7 + j)))
    sp.append(serit(yol, lambda u: w * (0.6 + 0.4 * math.sin(math.pi * u)), yukari=lambda u: V(0, 1, 0), kama=0.25, G=0.5, B=j / 4, uvx=1.2))
kur(birles(*sp), "sinir_parca")

for k in range(3):
    bn = []
    for j in range(2):
        yol = [V(0.4 * math.sin(u * 5 + k + j * 2), -9 + 18 * u, 0.35 * j + 0.25 * math.sin(u * 3.1 + k * 1.7)) for u in [i / 23 for i in range(24)]]
        bn.append(serit(yol, lambda u: (0.9 + 0.4 * k) * (0.5 + 0.5 * math.sin(math.pi * u)) * (1.0 - 0.4 * j), yukari=V(1, 0, 0), kama=0.2,
                        G=0.65 - 0.2 * j, B=k / 3 + j * 0.1, uvx=2.0))
    kur(birles(*bn), "bant%d" % k)

pr = []
for k in range(2):
    pr.append(serit(sarmal(0.65, 0.55, 0.2, 2.0, k * math.pi, 1.3, 30, eks="z"), lambda u: 0.35 * math.sin(math.pi * min(1, u * 1.1)) + 0.05,
                    yukari=None, kama=0.25, G=0.55, B=k * 0.5, uvx=0.8))
kur(birles(*pr), "perde")

cz = []
for k, (a, L) in enumerate([(35, 0.55), (50, 0.4), (-30, 0.5), (-45, 0.35)]):
    d = V(math.cos(math.radians(a)), 0, math.sin(math.radians(a)))
    o = V(0.08 * k - 0.12, 0, 0.06 * (k % 2))
    yol = [o - d * L * 0.5 + d * L * (i / 7) for i in range(8)]
    cz.append(serit(yol, lambda u: 0.07 * math.sin(math.pi * u) + 0.005, yukari=V(0, 1, 0), kama=0.3, G=1.0, B=k / 4, uvx=0.2))
kur(birles(*cz), "cizik", sert=True)

disa_aktar(ID)
if "--onizle" in sys.argv:
    SP = ["76543D", "B88E5E", "E9CF98"]
    onizle(ID, {"sinir_parca": ("akim", SP), "bant0": ("akim", SP), "bant1": ("akim", SP), "bant2": ("akim", SP), "perde": ("akim", SP),
                "cizik": ("akim", SP)},
           yerlesim={"bant0": (6, 0, 0), "bant1": (8, 0, 0.5), "bant2": (10, 0, 1.0), "perde": (-6, 0, 0), "cizik": (-6, 3, 1)},
           acilar=[("yan", (2, -16, 3), (2, 0, 1), 16.0), ("ust", (2, 0, 20), (2, 0, 0), 22.0)])
