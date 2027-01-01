# Fūton: Shinkūjin v2 (Fūton rehberi kart 017, palet VAKUM uçuk yeşil): kunai ağzını uzatan açık yeşil pala (Danzō).
# pala: kunainin metal sırtı boyunca akan ince film; kunai ucunu (0.3 m) aşıp tek ağızlı kavisle ~1.0 m'ye uzanır; kabza açık.
#   Godot'ta oyundaki kunai düğümüne bağlanır (kunai ucu yerel +Z = Blender -Y) → silahla birlikte döner.
# yarik: yalnız gerçek isabette hedefte ince kesik. Savuruş izi Godot'ta kunainin son konumlarından üretilir (model değil).
# Çıkış godot/data/fx_futon_shinkujin.bin
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f11_20_yardim import *
from v2_kit import basla, disa_aktar

basla(17)
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)

# ---------------------------------------------------------------- pala: ağız (kesen kenar) +X tarafı, uç +X'e kıvrılır
pts = []
for i in range(18):
    u = i / 17
    y = -(0.1 + 0.95 * u)
    x = 0.012 + 0.11 * max(0.0, (u - 0.25) / 0.75) ** 2.2          # metal ucunu aşınca tek ağızlı kavis
    pts.append(V(x, y, 0))
gen = lambda u: 0.05 + 0.09 * math.sin(min(1.0, u * 1.3) * math.pi * 0.62) * (1 - u ** 3)
p1 = serit(pts, gen, lambda i, u, t: X, G=lambda u, v: v, B=0.6, kama=0.12, nk=3)
# ikinci, daha ince dış film (kenarda parıltı katmanı), biraz kısa
pts2 = [p + X * 0.05 * (i / 17) + Z * 0.004 for i, p in enumerate(pts)][:15]
p2 = serit(pts2, lambda u: 0.025 * (1 - u), lambda i, u, t: X, G=lambda u, v: 1.0, B=0.9, nk=3)
kur(birles(p1, p2), "pala")

# ---------------------------------------------------------------- yarik: hedefte ince kesik (X boyunca 1 m, yüzü -Y)
pts = [V(-0.5 + u, 0, 0.05 * math.sin(u * math.pi)) for u in [i / 12 for i in range(13)]]
kur(serit(pts, lambda u: 0.06 * (1 - abs(2 * u - 1) ** 2), lambda i, u, t: Z, R=lambda u: abs(2 * u - 1), G=lambda u, v: 1.0, B=0.6, nk=3), "yarik")

disa_aktar("futon_shinkujin")
if "--onizle" in sys.argv:
    PALET["fVK"] = ["F1FFF0", "B9EDB2", "4B8589"]
    onizle_f("futon_shinkujin", "fVK", yerlesim={"yarik": (0.8, -0.5, 0)},
             acilar=[("yan", (0.3, -0.55, 4), (0.3, -0.55, 0), 1.6), ("capraz", (1.5, 0.8, 1.2), (0.2, -0.5, 0), 1.6)])
