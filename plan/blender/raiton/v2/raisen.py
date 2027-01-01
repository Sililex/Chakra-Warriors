# Raisen v2 (Raiton rehberi kart 027, palet J): dönen metal üzerinde elektrik dişleri.
# Parçalar: dört kollu metal şuriken (merkez deliği açık, ince kesici kenar, kırık sırt; temiz pahlı düzlemler, sert), uçlarda küçük kırık
# dişler + dönüş yönünün tersine bırakılan kısa teller (gövdeyle döner), temasta kısa elektrik yıldızı, ardışık saplanmalar arası akım köprüsü
# (birim boy), küçük yanık. Eksen: şuriken düzlemi XY (Godot yatay), dönüş Z çevresinde, uçuş +Y.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r21_yardim import *

ID = "raisen"
basla(27)
rng = random.Random(27)

# 1) şuriken: 4 uç (r 0.24), vadiler (r 0.075) — kenar eğrisi; delik r 0.035; sırt halkası kalın (z 0.016), kenar ince (0.002)
N = 32
out = []
for i in range(N):
    a = i / N * math.tau
    f = (i % 8) / 8.0                       # bir kol içindeki konum (0 uç)
    tip = math.cos(f * math.pi) ** 2 if f <= 0.5 else math.cos((1 - f) * math.pi) ** 2
    r = 0.075 + 0.165 * tip ** 3
    a2 = a + 0.12 * math.sin(f * math.tau) * (1 - tip)   # kesici kenar kavisi (dönüş yönünde)
    out.append(Vector((math.cos(a2) * r, math.sin(a2) * r, 0.0)))
hole = [Vector((math.cos(i / N * math.tau) * 0.035, math.sin(i / N * math.tau) * 0.035, 0.0)) for i in range(N)]
mid = [(hole[i] * 0.45 + out[i] * 0.55) for i in range(N)]
y = Y()
def n_(p, g, a=1.0):
    return y.n(p, 1.0, g, 0.5, a, (0, 0))
ust = [[n_(Vector((hole[i].x, hole[i].y, 0.009)), 0.2) for i in range(N)],
       [n_(Vector((mid[i].x, mid[i].y, 0.016)), 1.0) for i in range(N)],
       [n_(Vector((out[i].x, out[i].y, 0.002)), 0.4) for i in range(N)]]
alt = [[n_(Vector((hole[i].x, hole[i].y, -0.009)), 0.0) for i in range(N)],
       [n_(Vector((mid[i].x, mid[i].y, -0.016)), 0.3) for i in range(N)],
       [n_(Vector((out[i].x, out[i].y, -0.002)), 0.0) for i in range(N)]]
for i in range(N):
    j = (i + 1) % N
    for r in range(2):
        y.F.append((ust[r][i], ust[r + 1][i], ust[r + 1][j], ust[r][j]))
        y.F.append((alt[r][j], alt[r + 1][j], alt[r + 1][i], alt[r][i]))
    y.F.append((ust[2][i], alt[2][i], alt[2][j], ust[2][j]))     # dış kenar
    y.F.append((ust[0][j], alt[0][j], alt[0][i], ust[0][i]))     # delik duvarı
y.kur("sert_suriken", True)

# 2) dişler + teller: her uçta 2-3 küçük kırık, dönüş yönünün tersine (−teğet) kısa tel
d = Y()
for k in range(4):
    a = k / 4 * math.tau
    tip = Vector((math.cos(a) * 0.24, math.sin(a) * 0.24, 0.0))
    tg = Vector((-math.sin(a), math.cos(a), 0.0))
    for m in range(3):
        q = tip + Vector((math.cos(a), math.sin(a), 0)) * 0.01 * m
        d.ekle(kanal(zikzak(q, q + (Vector((math.cos(a), math.sin(a), 0)) * 0.05 + Vector((0, 0, rng.uniform(-0.05, 0.05)))) * rng.uniform(0.8, 1.4), n=2, sap=0.4, rng=rng),
                     0.018, g=0.45, faz=k / 4 + m * 0.1, uc=0.3, a_fn=lambda t: 0.5))
    pts = []
    for i in range(7):
        t = i / 6
        aa = a - t * 0.9
        rr = 0.24 + 0.05 * t
        pts.append(Vector((math.cos(aa) * rr, math.sin(aa) * rr, 0.015 * math.sin(i * 2.1))))
    d.ekle(kanal(pts, 0.03, g=0.7, faz=k / 4, uc=0.15, kok=1.0, a_fn=lambda t: 0.8 - 0.6 * t))
d.kur("sert_dis", True)

# 3) temas yıldızı: 6 kısa diken
s = Y()
for k in range(6):
    a = k / 6 * math.tau + rng.uniform(-0.2, 0.2)
    dd = Vector((math.cos(a), rng.uniform(-0.4, 0.4), math.sin(a))).normalized()
    s.ekle(kanal(zikzak(Vector((0, 0, 0)), dd * rng.uniform(0.3, 0.55), n=3, sap=0.15, rng=rng), 0.045, g=0.8, faz=k / 6, uc=0.15, a_fn=lambda t: 0.9 - 0.6 * t))
s.kur("sert_yildiz", True)

# 4) köprü: birim boy (+Y), kırık
b = Y()
b.ekle(kanal(zikzak(Vector((0, 0, 0)), Vector((0, 1.0, 0)), n=8, sap=0.06, rng=rng), 0.045, g=0.8, uc=1.0, kok=1.0, a_fn=lambda t: 0.6 + 0.3 * math.sin(t * 9)))
b.ekle(kanal(zikzak(Vector((0, 0, 0)), Vector((0, 1.0, 0)), n=6, sap=0.1, rng=rng), 0.02, g=0.18, uc=1.0, kok=1.0, a_fn=lambda t: 0.3))
b.kur("sert_bag", True)

disa_aktar(ID, {"yanik": doku_yanik(128, 27, cizgi=7)}, seviye=0)
if "--onizle" in sys.argv:
    def ek():
        bpy.data.objects["sert_suriken"].rotation_euler = (math.radians(65), 0, 0)
        bpy.data.objects["sert_dis"].rotation_euler = (math.radians(65), 0, 0)
    hizli_onizle(ID, "J", yerlesim={"sert_suriken": (0, 0, 1.2), "sert_dis": (0, 0, 1.2), "sert_yildiz": (0.8, 0, 1.2), "sert_bag": (-0.9, 0, 1.0)},
                 kati={"sert_suriken": ("B5C6D2", "56697A", "1E2A33")}, acilar=[("on", (0, -1.8, 1.45), (0, 0, 1.2), 40)], ek=ek)
