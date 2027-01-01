# Fūton: Toppa v2 (Fūton rehberi kart 013, palet H): ağızdan dar, kuvvetli itiş.
# nefes: kısa boğazdan çıkıp öne az genişleyen yedi akım şeridi (20 m, tehlike alanının yarım açısı 28°, şeritler ±20°'de kalır);
# cizgi: yönü anlatan iki uzun ince çizgi; yastik: ilk yüzeyde yayvan basınç yastığı (kesik halkalar, yarıçap 1, Godot'ta ölçeklenir).
# Eksen: +Y ileri (Godot -Z), +Z yukarı. Ağız = orijin. Çıkış godot/data/fx_futon_toppa.bin
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f11_20_yardim import *
from v2_kit import basla, disa_aktar

basla(13)
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
L = 20.0

# ---------------------------------------------------------------- nefes: boğaz 1.2 m dar, sonra hafif açılan yelpaze
ser = []
acilar = [-20, -13, -6, 0, 6, 13, 20]
for k, ad in enumerate(acilar):
    a = math.radians(ad + random.uniform(-2, 2))
    yuk = random.uniform(-0.35, 0.45)
    pts = []
    for i in range(16):
        u = i / 15
        d = L * u
        bog = min(1.0, d / 1.2)                                  # boğaz: ilk 1.2 m'de yön açılmaz
        x = math.sin(a) * d * bog
        z = yuk * u * bog + 0.25 * math.sin(u * 5 + k) * u - 0.5 * u * u   # sona doğru hafif alçalır (yere doğru basınç)
        pts.append(V(x, d, z))
    yatay = k % 3 != 1
    ser.append(serit(pts, lambda u: 0.2 + 1.1 * u ** 0.8, (lambda i, u, t: X) if yatay else (lambda i, u, t: Z),
                     G=lambda u, v: v, B=k / 7, kama=0.06, nk=3))
kur(birles(*ser), "nefes")

# ---------------------------------------------------------------- cizgi: iki uzun çizgi (yön), orta hatta
cz = []
for k, (x0, z0) in enumerate([(-0.35, 0.25), (0.4, -0.2)]):
    pts = [V(x0 * (1 + u), -0.2 + 22.0 * u, z0 + 0.15 * math.sin(u * 7 + k)) for u in [i / 13 for i in range(14)]]
    cz.append(serit(pts, lambda u: 0.07 * (1 - 0.3 * u), lambda i, u, t: Z if k == 0 else X, G=lambda u, v: 0.8, B=0.3 + k * 0.4, nk=3))
kur(birles(*cz), "cizgi")

# ---------------------------------------------------------------- yastik: ilk yüzeye yayılan basınç yastığı (XZ düzleminde, öne doğru bombeli)
ys = []
for h, (r, gen, n_parca) in enumerate([(1.0, 0.26, 3), (0.7, 0.16, 4), (0.42, 0.1, 3)]):
    for k in range(n_parca):
        a0 = k / n_parca * math.tau + h * 0.7 + random.uniform(-0.15, 0.15)
        a1 = a0 + math.tau / n_parca * random.uniform(0.62, 0.8)
        pts = yay(V(0, 0, 0), r, a0, a1, X, Z, n=12, yukseklik=lambda u, r=r: 0.0)
        pts = [p - Y * (0.35 * (1 - r * r)) for p in pts]          # mercek: içi geride, kenar önde (yüzeye basık)
        ys.append(serit(pts, lambda u, gen=gen: gen * (1 - 0.4 * abs(2 * u - 1)), lambda i, u, t, pts=pts: pts[i].normalized() * 1.0 + Y * 0.5,
                        R=lambda u: abs(2 * u - 1), G=lambda u, v: v, B=h / 3 + k * 0.1, kama=0.1, nk=3))
kur(birles(*ys), "yastik")

disa_aktar("futon_toppa")
if "--onizle" in sys.argv:
    onizle_f("futon_toppa", "fH", yerlesim={"yastik": (6, 4, 0)},
             acilar=[("ust", (0, 10, 30), (0, 10, 0), 26.0), ("yan", (-30, 10, 0.5), (0, 10, 0), 26.0), ("arka", (2, -4, 1.6), (0, 6, 0), 8.0), ("yastik", (6, -3, 0), (6, 4, 0), 3.0)])
