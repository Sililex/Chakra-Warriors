# Fūton: Rasen Shōheki v2 (Fūton rehberi kart 012, palet V): avuçtaki sarmaldan açılan kısa rüzgâr bariyeri (Sarutobi).
# top: avuçta küçük sarmal (üç lif, küre değil); dis: dış taşıyıcı — alt ve üst sargılar (yarıçap 1, Godot'ta 3 m = savunma alanı),
# ortada geniş görüş boşluğu; ic: iç akım (ince kesik çizgiler, farklı hızda döner); kivrim: engellenen yönde dışa kıvrım;
# itis: yakın temasta kısa itiş çizgileri. Eksen: +Y ileri (Godot -Z), +Z yukarı. Çıkış godot/data/fx_futon_rasen_shoheki.bin
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f11_20_yardim import *
from v2_kit import basla, disa_aktar

basla(12)
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
sim = lambda u: abs(2 * u - 1)

# ---------------------------------------------------------------- top (yarıçap ~0.14)
tp = []
for k in range(3):
    pts = sarmal(0.03, 0.15, -0.12, 0.12, k / 3 * math.tau, 1.3, 16)
    pts = [V(p.x * (1 - abs(p.z) * 3), p.y * (1 - abs(p.z) * 3), p.z) for p in pts]
    tp.append(serit(pts, lambda u: 0.035 + 0.02 * math.sin(u * math.pi), lambda i, u, t, pts=pts: V(pts[i].x, pts[i].y, 0).normalized().cross(t) if V(pts[i].x, pts[i].y, 0).length > 0.01 else Z,
                    G=lambda u, v: v, B=k / 3, nk=3))
kur(birles(*tp), "top")

# ---------------------------------------------------------------- dis: alt iki + üst iki sargı (hafif sarmal yükselir), görüş boşluğu 0.9-1.6 m
ds = []
for h, (z0, gen, n_p) in enumerate([(0.2, 0.22, 3), (0.65, 0.16, 4), (1.7, 0.16, 4), (2.15, 0.22, 3)]):
    for k in range(n_p):
        a0 = k / n_p * math.tau + h * 0.9
        a1 = a0 + math.tau / n_p * 0.78
        pts = yay(V(0, 0, z0), 1.0, a0, a1, X, Y, n=14, yukseklik=lambda u: 0.18 * u * (1 if h < 2 else -1))
        ds.append(serit(pts, lambda u, gen=gen: gen * (1 - 0.5 * sim(u)), lambda i, u, t: Z * 1.0 + V(0, 0, 0),
                        R=sim, G=lambda u, v: v if h < 2 else 1 - v, B=h / 4 + k * 0.05, kama=0.08, nk=3))
kur(birles(*ds), "dis")

# ---------------------------------------------------------------- ic: iç akım (yarıçap 0.9), ince ve çok parçalı
ic = []
for h, z0 in enumerate([0.42, 1.92]):
    for k in range(5):
        a0 = k / 5 * math.tau + h * 0.5
        a1 = a0 + math.tau / 5 * 0.55
        pts = yay(V(0, 0, z0), 0.88, a0, a1, X, Y, n=10, yukseklik=lambda u: 0.1 * u)
        ic.append(serit(pts, lambda u: 0.06, lambda i, u, t: Z, R=sim, G=lambda u, v: 0.4 * v, B=(h * 5 + k) / 10, nk=3))
kur(birles(*ic), "ic")

# ---------------------------------------------------------------- kivrim: dışa (+Y) kıvrılan üç şerit (yarıçap ~0.8)
kv = []
for k in range(3):
    a = (k - 1) * 0.7
    pts = []
    for i in range(14):
        u = i / 13
        r = 0.2 + 0.6 * u
        aa = a + 2.2 * u * (1 if k % 2 else -1)
        pts.append(V(math.sin(aa) * r * 0.6, u * 0.9, math.cos(aa) * r * 0.5 - 0.1))
    kv.append(serit(pts, lambda u: 0.12 * (1 - 0.6 * u), lambda i, u, t: X, G=lambda u, v: v, B=k / 3, kama=0.1, nk=3))
kur(birles(*kv), "kivrim")

# ---------------------------------------------------------------- itis: kısa itiş çizgileri (+Y boyunca 1.6 m)
it = []
for k in range(4):
    x0, z0 = random.uniform(-0.4, 0.4), random.uniform(-0.35, 0.35)
    pts = [V(x0 * (1 + 0.4 * u), 1.6 * u, z0 * (1 + 0.4 * u)) for u in [i / 9 for i in range(10)]]
    it.append(serit(pts, lambda u: 0.07 * (1 - 0.3 * u), lambda i, u, t: X if k % 2 else Z, G=lambda u, v: v, B=k / 4, nk=3))
kur(birles(*it), "itis")

disa_aktar("futon_rasen_shoheki")
if "--onizle" in sys.argv:
    onizle_f("futon_rasen_shoheki", "fV", yerlesim={"top": (-2.5, 0, 1.2), "kivrim": (2.6, 0, 1.2), "itis": (2.6, -2.5, 1.2)},
             acilar=[("yan", (0, -12, 1.2), (0, 0, 1.2), 7.5), ("capraz", (7, -7, 5), (0, 0, 1.1), 8.0), ("top", (-2.5, -1.2, 1.6), (-2.5, 0, 1.2), 0.6)])
