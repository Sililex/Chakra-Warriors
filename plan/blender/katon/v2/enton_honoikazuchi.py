# Enton: Honoikazuchi v2 (Katon rehberi kart 33, palet B + kaynak refs/fx/enton_honoikazuchi): bedene sarılı siyah ateşten bir anda açılan radyal dikenler.
# Kaynak: gövdeden her yöne saplanan, kırık / testere kenarlı, tabanı kalın ucu iğne kara dikenler; arada kopup savrulan kara kıymıklar.
# kabuk = bedeni saran kara alev (savunma hali), diken0/1 = saldırı dikeni (+Y boyunca 1 m, Godot'ta boyu ölçeklenir),
# parca = kopan kıymık, sinir = yerde etkin alan sınırı (yarıçap 1). Çıkış: godot/data/fx_enton_honoikazuchi.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *
from yanik_doku import onizle2 as onizle

basla(33)

# ---------------------------------------------------------------- 1) kabuk: bedeni saran, yukarı yalayan ağır kara diller (r 0.45, boy ~2.1)
k_ = Yap()
for k in range(10):
    a = k / 10 * math.tau + random.uniform(-0.15, 0.15)
    ev = random.random()
    z0 = random.uniform(0.0, 0.5)
    boy = random.uniform(1.4, 2.1)
    pts = []
    for i in range(9):
        u = i / 8
        aa = a + 0.5 * u * (1 if k % 2 else -1)          # sarmal sarılır
        rr = 0.5 - 0.18 * u ** 2 + 0.06 * math.sin(u * 6 + ev * 5)
        pts.append(Vector((math.cos(aa) * rr, math.sin(aa) * rr, z0 + boy * u)))
    kal = random.uniform(0.2, 0.28)
    k_.ekle(tup(pts, lambda u, kal=kal: (kal * (1 - u) ** 0.7 + 0.01, kal * 0.55 * (1 - u) ** 0.7 + 0.008), m=6, bas=1.0, ton=random.uniform(0.25, 0.45), evre=ev))
k_.kur("kabuk")

# ---------------------------------------------------------------- 2) dikenler: kalın taban, iğne uç, kırık testere kenar + geriye kancalı kıymıklar
for v in range(2):
    random.seed(330 + v)
    d = Yap()
    pts = [Vector((0.03 * math.sin(i * 1.7 + v), i / 11, 0.03 * math.cos(i * 1.3 + v))) for i in range(12)]
    def r_(u, v=v):
        diş = 0.18 * max(0.0, math.sin(u * (19 + 4 * v))) * (1 - u)           # testere kenar: kesik basamaklar
        return (0.2 * (1 - u) ** 1.4 + diş * 0.35 + 0.004, 0.13 * (1 - u) ** 1.4 + diş * 0.2 + 0.004)
    d.ekle(tup(pts, r_, m=5, bas=1.0, ton=0.32, dondur=0.6))
    for j in range(3):   # kırık kıymık kollar (ters kanca, geriye bakar)
        u0 = 0.25 + j * 0.22 + random.uniform(-0.05, 0.05)
        a = random.uniform(0, math.tau)
        o = Vector((0, u0, 0))
        yon = Vector((math.cos(a) * 0.9, -0.35, math.sin(a) * 0.9)).normalized()
        L_ = 0.28 * (1 - u0) + 0.08
        kol = [o + yon * L_ * (i / 3) + Vector((0, 0.12 * (i / 3) ** 2, 0)) for i in range(4)]
        d.ekle(tup(kol, lambda u: (0.06 * (1 - u) + 0.003, 0.035 * (1 - u) + 0.003), m=4, bas=1.0, ton=0.4))
    d.kur("diken%d" % v)

# ---------------------------------------------------------------- 3) kopan kıymık: yassı, kırık kenarlı kara pul
random.seed(337)
pts = [Vector((0.06 * math.sin(i * 2.1), 0.5 * i / 6, 0.0)) for i in range(7)]
tup(pts, lambda u: (0.12 * math.sin(math.pi * min(1, u * 0.9 + 0.1)) + 0.01, 0.02), m=4, bas=1.0, ton=0.38).kur("parca")

# ---------------------------------------------------------------- 4) etkin alan sınırı: yerde kırık kara halka parçaları (yarıçap 1)
s = Yap()
for k in range(14):
    a0 = k / 14 * math.tau + random.uniform(0, 0.12)
    a1 = a0 + math.tau / 14 * random.uniform(0.5, 0.85)
    pts = [Vector((math.cos(a0 + (a1 - a0) * u) * (1 + 0.03 * math.sin(u * 7 + k)), math.sin(a0 + (a1 - a0) * u) * (1 + 0.03 * math.sin(u * 7 + k)), 0.02)) for u in [i / 5 for i in range(6)]]
    s.ekle(tup(pts, lambda u: (0.035 * math.sin(math.pi * min(1, u * 0.9 + 0.05)) + 0.006, 0.01), m=4, bas=1.0, ton=0.55))
s.kur("sinir")

disa_aktar("enton_honoikazuchi")
if "--onizle" in sys.argv:
    onizle("enton_honoikazuchi", "B", yerlesim={"diken0": (2.5, 0, 0.5), "diken1": (3.5, 0, 0.5), "parca": (4.5, 0, 0.5), "sinir": (7, 0, 0)},
           acilar=[("yan", (3.5, -10, 1.2), (3.5, 0, 1.0), 9.0), ("ust", (3.5, 0, 10), (3.5, 0, 0), 9.0)])
