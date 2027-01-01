# Hijutsu: Sensatsu Suishō v2 (Suiton rehberi kart 094): her yönden merkeze kilitlenen iğne çemberi. Palet J.
# Parçalar: zerre (askıda duran yassı su zerresi) · igne (ince, ucu beyaz basınç kenarlı su iğnesi, +Y = Godot -Z ileri, 1 m)
# · ag (uçlar kesişince açılan ince beyaz çizgi ağı, yarıçap 1) · patla (kısa keskin dikenli su patlaması, yarıçap ~0.9).
# Çıkış: godot/data/fx_sensatsu_suisho.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s091_yardim import *

basla(94)

# zerre: hafif yassı damla (0.12 m)
yuzey(lambda u, v: (Vector((math.cos(v * math.tau) * 0.1 * math.sin(math.pi * u) * (1 + 0.15 * math.cos(math.pi * u)),
                             math.sin(v * math.tau) * 0.09 * math.sin(math.pi * u),
                             0.07 * math.cos(math.pi * u))), 0.2, 0.7 if u < 0.25 else 0.0, 0.4, 1.0), 6, 8).kur("zerre")

# iğne: kuyruk (Y=-0.5) incelir, gövde ortası en kalın, uç (Y=+0.5) keskin; ön %18 beyaz basınç kenarı, gövdede lacivert gölge çizgisi
igne = boru([Vector((0, -0.5, 0)), Vector((0, -0.1, 0)), Vector((0, 0.25, 0)), Vector((0, 0.5, 0))],
            lambda u: 0.045 * (math.sin(math.pi * (0.15 + 0.85 * u)) ** 0.7) * (1 - u) ** 0.35 + 0.004,
            nu=10, nv=6, foam=lambda u, v: 0.85 if u > 0.8 else 0.0, alfa=lambda u, v: 0.3 + 0.7 * u, faz=0.1)
for i in range(len(igne.R)):
    igne.R[i] = 1.0 - igne.R[i]          # kuyruk salınır, uç sabit
igne.kur("igne")

# ağ: her yöne açılan ince beyaz çizgiler (merkezden 1 m)
ag = Su()
for k in range(16):
    z = random.uniform(-0.6, 0.9)
    a = random.uniform(0, math.tau)
    d = Vector((math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z))
    boy = random.uniform(0.7, 1.0)
    ag.ekle(boru([d * 0.05, d * boy * 0.5, d * boy], lambda u: 0.035 * (1 - u) ** 0.8 + 0.003, nu=6, nv=5,
                 foam=lambda u, v: 0.95, alfa=lambda u, v: 1.0 - u, faz=random.random()))
ag.kur("ag")

# patlama: kısa, kalın, sivri diller (uçları beyaz) + küçük gövde
pt = Su()
for k in range(11):
    z = random.uniform(-0.4, 0.9)
    a = k / 11 * math.tau + random.uniform(-0.2, 0.2)
    d = Vector((math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z))
    boy = random.uniform(0.6, 0.95)
    pt.ekle(boru([d * 0.1, d * boy * 0.55, d * boy], lambda u: 0.13 * (1 - u) ** 0.9 + 0.006, nu=7, nv=7,
                 foam=lambda u, v: 0.8 if u > 0.55 else 0.0, alfa=lambda u, v: 1.0 - 0.8 * u, faz=random.random()))
pt.ekle(yuzey(lambda u, v: (Vector((math.cos(v * math.tau) * 0.22 * math.sin(math.pi * u), math.sin(v * math.tau) * 0.22 * math.sin(math.pi * u),
                                    0.2 * math.cos(math.pi * u))), 0.0, 0.0, 0.3, 1.0), 8, 12))
pt.kur("patla")

disa_aktar("sensatsu_suisho", {"islak": islak_doku(128, 6.6, golcuk=False)})
if "--onizle" in sys.argv:
    onizle_su("sensatsu_suisho", "sJ", yerlesim={"zerre": (-2, 0, 0), "igne": (-1, 0, 0), "ag": (0.8, 0, 0), "patla": (3, 0, 0)},
              acilar=[("yan", (0.5, -10, 1), (0.5, 0, 0), 6.5), ("capraz", (6, -6, 4), (0.5, 0, 0), 6.5)])
