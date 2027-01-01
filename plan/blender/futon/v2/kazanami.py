# Fūton rehberi 070 · Kazanami — avuç noktasından ardışık yer halkaları (palet H). Kök yerde, +Z yukarı, birim yarıçap.
#   halka0..2 : basınç halkası; bir kalın ön yay (dışa doğru kalkık kama kesit, parlak kenar) + arkada iki kesik ince halka;
#               her halkanın kırık yerleri farklı
#   avuc      : avucun yere bastığı noktada basık basınç halkası + kısa ışınsal çizgiler (r 0.6)
#   itis      : hedefe ulaşan kenarda açılan küçük itiş yayı (60° kalkık yay, +Y dışa)
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f61_70_yardim import *
from v2_kit import basla, disa_aktar

ID = "kazanami"
basla(70)

for k in range(3):
    random.seed(700 + k)
    pr = []
    # kalın ön yay: üç uzun parça, aralarında dar kırık
    a = random.random() * math.tau
    for q in range(3):
        L = math.radians(110 - 8 * q + random.uniform(-6, 6))
        pr.append(serit(yay(1.0, a, a + L, 34, z=0.06), lambda u: 0.11, yukari=lambda u: V(0, 0, 1), kama=0.9, G=1.0, B=q / 3, uvx=0.5,
                        R=lambda u: 0.1 + 0.2 * abs(u - 0.5)))
        a += L + math.radians(random.uniform(6, 12))
    # arkada iki kesik ince halka
    for j, rr in enumerate((0.9, 0.81)):
        a = random.random() * math.tau
        while a < random.random() * math.tau + math.tau * 0.9:
            L = math.radians(random.uniform(25, 55))
            pr.append(serit(yay(rr, a, a + L, 12, z=0.03), lambda u: 0.035 - 0.01 * j, yukari=lambda u: V(0, 0, 1), kama=0.4, G=0.5, B=0.6 + j * 0.2,
                            uvx=0.3, R=lambda u: 0.3 + 0.3 * j))
            a += L + math.radians(random.uniform(15, 35))
    kur(birles(*pr), "halka%d" % k, sert=True)

av = [serit(yay(0.6, 0, math.tau * 0.96, 30, z=0.03), lambda u: 0.08, yukari=V(0, 0, 1), kama=0.6, G=1.0, B=0.2, uvx=0.3)]
for k in range(8):
    a = k * math.tau / 8 + 0.2
    av.append(serit([V(math.cos(a) * r, math.sin(a) * r, 0.03) for r in [0.2 + 0.5 * i / 6 for i in range(7)]], lambda u: 0.05 * (1 - u) + 0.01,
                    yukari=V(0, 0, 1), kama=0.4, G=0.8, B=k / 8, uvx=0.2))
kur(birles(*av), "avuc")

yol = [V(math.sin(math.radians(-30 + 60 * i / 15)) * 1.2, math.cos(math.radians(-30 + 60 * i / 15)) * 1.2 - 1.2, 0.5 + 0.3 * math.sin(math.pi * i / 15))
       for i in range(16)]
kur(serit(yol, lambda u: 0.45 * math.sin(math.pi * u) + 0.04, yukari=lambda u: V(0, 1, 0), kama=0.35, G=1.0, B=0.4, uvx=0.6), "itis")

disa_aktar(ID)
if "--onizle" in sys.argv:
    HP = ["658993", "B4D7DB", "E8FAFA"]
    onizle(ID, {"halka0": ("akim", HP), "halka1": ("akim", HP), "halka2": ("akim", HP), "avuc": ("akim", HP), "itis": ("akim", HP)},
           yerlesim={"halka1": (2.5, 0, 0), "halka2": (5, 0, 0), "avuc": (-2.5, 0, 0), "itis": (-2.5, 2.5, 0)},
           acilar=[("ust", (1.2, 0.5, 12), (1.2, 0.5, 0), 9.0), ("yan", (1.2, -8, 2.5), (1.2, 0, 0.2), 9.0)])
