# Suiton: Taihōdan v2 (Suiton rehberi kart 100): ağızdan fırlayan sıkıştırılmış su gülle. Palet B.
# Parçalar (+Y = uçuş yönü): top (yuvarlak basınç küresi, ön yüzde köpük başlığı, arkada kısa kuyruk; yarıçap 0.55) ·
# halka (arkada kopan ince basınç halkası, XZ düzleminde değil: uçuş eksenine dik, yarıçap 1) · carp (çarpmada itiş yönünde katlanan
# su perdesi: önde yükselen yay, yanlara dönen iki kanat; 1 birim) · islak dokusu. Çıkış: godot/data/fx_suiton_taihodan.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s091_yardim import *

basla(100)


def top(u, v):
    a = v * math.tau
    th = math.pi * u                       # 0 = ön (+Y), pi = arka
    r = 0.55 * (1.0 + 0.04 * n3(math.cos(a) * 2, math.sin(a) * 2, u * 3))
    kuy = max(0.0, (u - 0.62) / 0.38)
    yy = math.cos(th) * r - 0.75 * kuy ** 1.6
    s = math.sin(th) * r * (1.0 - 0.55 * kuy)
    p = Vector((math.cos(a) * s, yy, math.sin(a) * s))
    g = 0.82 if u < 0.2 else (0.7 if (u > 0.45 and ((v * 6 + u * 2.5) % 1.0) < 0.12) else 0.0)
    return p, kuy, g, 0.4, 1.0 - 0.75 * u


yuzey(top, 18, 22, kutup=True).kur("top")

hl = boru([Vector((math.cos(a / 24 * math.tau), 0, math.sin(a / 24 * math.tau))) for a in range(25)],
          lambda u: 0.07, nu=36, nv=6, uc=False, foam=lambda u, v: 0.78 if v < 0.35 else 0.0, faz=0.5)
hl.A = [0.4 + 0.5 * random.random() for _ in hl.V]
hl.kur("halka")


# çarpma perdesi: u yay boyunca (-1..1), v yükseklik; ön yay +Y'de, yanlara kıvrılır
def carp(u, v):
    x = u * 2 - 1
    ac = x * 1.6
    yar = 0.75 + 0.15 * v
    p = Vector((math.sin(ac) * yar, math.cos(ac) * yar * (1 + 0.3 * v) + 0.2 * v * v, v * (1.0 - 0.35 * abs(x)) * 1.2))
    p += Vector((math.sin(ac), math.cos(ac), 0)) * 0.25 * v * v
    tac = v > 0.86 or ((x * 7 + v * 1.5) % 1.0 < 0.1 and v > 0.3)
    return p, v, 0.82 if tac else 0.0, 0.5, 1.0 - 0.9 * v


yuzey(carp, 24, 9, kapali=False).kur("carp")

disa_aktar("suiton_taihodan", {"islak": islak_doku(128, 4.4, golcuk=True)})
if "--onizle" in sys.argv:
    onizle_su("suiton_taihodan", "sB", yerlesim={"halka": (0, -1.2, 0), "carp": (3, 0, 0)},
              acilar=[("yan", (6, -6, 2), (1.2, 0, 0.3), 4.0), ("ust", (1.2, 0, 8), (1.2, 0, 0), 4.5)])
