# Fūton: Shinkūha v2 (Fūton rehberi kart 020, palet B): ileri uzanan keskin vakum dalgaları (Danzō).
# cephe: ince, öne dışbükey eğri cephe; yan kenarları geriye doğru süpürülüp incelir; ardında eşit aralıklı iki ince kesit
# (katman katman). kesim: hedefte yalnız temas kesimi (kısa parlak yarık). nefes: derin nefeste ağza yatay yelpazeden çekilen hava.
# Eksen: +Y ileri (Godot -Z), +Z yukarı. Çıkış godot/data/fx_futon_shinkuha.bin
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f11_20_yardim import *
from v2_kit import basla, disa_aktar

basla(20)
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
sim = lambda u: abs(2 * u - 1)

# ---------------------------------------------------------------- cephe (genişlik ~3.6 m): yarım genişlik 1.8, uçlar 1.4 m geride
c = []
for k, (olc, gen, geri) in enumerate([(1.0, 0.32, 0.0), (0.88, 0.14, -0.45), (0.76, 0.08, -0.9)]):
    pts = []
    for i in range(21):
        u = i / 20
        s = 2 * u - 1
        x = 1.8 * olc * s
        y = geri - 1.4 * olc * abs(s) ** 1.7                      # yanlar geriye süpürülür
        z = 0.12 * math.sin(s * 2.2 + k) * (1 - abs(s))            # cephe hafif dalgalı
        pts.append(V(x, y, z))
    c.append(serit(pts, lambda u, gen=gen: gen * (1 - sim(u) ** 1.5 * 0.88), lambda i, u, t: (t.cross(Z) * -1).normalized() * 0.8 + Z * 0.55,
                   R=lambda u: sim(u) ** 1.2, G=lambda u, v: v, B=0.25 + 0.3 * k, kama=0.2, nk=3))
kur(birles(*c), "cephe")

# ---------------------------------------------------------------- kesim: temas yarığı (Z boyunca 0.9 m, yüzey normali -Y)
pts = [V(0.08 * math.sin(u * 3), 0, -0.45 + 0.9 * u) for u in [i / 10 for i in range(11)]]
kur(serit(pts, lambda u: 0.1 * (1 - sim(u) ** 2), lambda i, u, t: X, R=sim, G=lambda u, v: 1.0, B=0.6, nk=3), "kesim")

# ---------------------------------------------------------------- nefes: yatay yelpazeden ağza (kök dışta, uç ağızda)
nf = []
for k in range(9):
    a = math.radians(-70 + 140 * k / 8) + random.uniform(-0.06, 0.06)
    r0 = random.uniform(1.3, 1.9)
    zz = random.uniform(-0.35, 0.35)
    pts = []
    for i in range(10):
        u = i / 9
        r = r0 * (1 - u) ** 1.3 + 0.04
        pts.append(V(math.sin(a) * r, 0.25 + math.cos(a) * r * 0.8, zz * (1 - u)))
    nf.append(serit(pts, lambda u: 0.07 * (1 - 0.5 * u), lambda i, u, t: Z, G=lambda u, v: 0.4, B=k / 9, nk=3))
kur(birles(*nf), "nefes")

disa_aktar("futon_shinkuha")
if "--onizle" in sys.argv:
    onizle_f("futon_shinkuha", "fB", yerlesim={"kesim": (3.5, 0, 0), "nefes": (-4, 0, 0)},
             acilar=[("ust", (0, -0.8, 10), (0, -0.8, 0), 10.0), ("arka", (0.5, -9, 2.5), (0, 0, 0), 6.0), ("capraz", (5, -6, 4), (0, -0.6, 0), 9.0)])
