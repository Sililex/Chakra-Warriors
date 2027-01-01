# Sanmai no Shinka v2 (Katon rehberi kart 58): göğüste nefesle büyüyen iç ateş + eklemlerde (dirsek, ayak bileği) kısa alev kuşakları.
# Görünen: "gogus" (göğüs ateşi: asimetrik kapalı çekirdek, yukarı ve geriye katlanan diller), "kalp" (beyaz-altın iç kor),
# "kusak0/1" (birim yarıçaplı eklem kuşağı: alçak taban bandı + yukarı yalayan kısa diller), "son" (sönerken göğüste kalan son kor).
# Palet F. Çıkış: godot/data/fx_sanmai_no_shinka.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(58)


def yukari(y):
    """kutle +Y önlü kurulur; basık önü aşağı, loblanıp sivrilen arkası yukarı (+Z) çevrilir"""
    y.V = [Vector((v.x, v.z, -v.y)) for v in y.V]
    return y


# ---------------------------------------------------------------- 1) göğüs ateşi (yükseklik ~0.55, genişlik ~0.36; Godot'ta göğüs kemiğine)
g = yukari(kutle("gogus", 0.12, -0.30, 0.17, 0.78, loblar=5, kivrim=7, lob_guc=0.3, kiv_guc=0.08, gurultu=0.06, basik=0.9, evre=0.2, m=14, n=10))
for k in range(6):   # yukarı yalayıp arkaya katlanan ayrık diller (biri uzun, ikisi çatal)
    a = k / 6 * math.tau + random.uniform(-0.3, 0.3)
    p0 = Vector((math.cos(a) * 0.12, math.sin(a) * 0.1, 0.12 + random.uniform(0, 0.1)))
    boy = random.uniform(0.22, 0.42) * (1.5 if k == 2 else 1.0)
    ev = random.random()
    pts = []
    for i in range(8):
        u = i / 7
        pts.append(p0 + Vector((math.cos(a) * 0.08 * u + 0.05 * math.sin(u * 5 + ev * 6) * u,
                                math.sin(a) * 0.06 * u - 0.12 * u * u,          # arkaya (-Y) katlanır
                                boy * u)))
    kal = random.uniform(0.05, 0.075)
    g.ekle(tup(pts, lambda u, kal=kal: (kal * (1 - u) ** 0.8 + 0.004, kal * (1 - u) ** 0.8 + 0.004), m=6, bas=0.55, ton=0.55, evre=ev, dondur=1.2))
g.kur("gogus")

# ---------------------------------------------------------------- 2) iç kor (beyaz-altın, gövdenin beşte biri kadar açık merkez)
yukari(kutle("kalp", 0.06, -0.13, 0.08, 1.0, loblar=4, kivrim=5, lob_guc=0.2, kiv_guc=0.06, gurultu=0.03, basik=0.8, evre=0.6, m=10, n=7)).kur("kalp")

# ---------------------------------------------------------------- 3) eklem kuşakları (birim yarıçap; Godot'ta uzuv kalınlığına ölçeklenir)
for v in range(2):
    random.seed(580 + v)
    ky = Yap()
    N = 7 + v
    for k in range(N):
        a = k / N * math.tau + random.uniform(-0.2, 0.2)
        p0 = Vector((math.cos(a) * 1.0, math.sin(a) * 1.0, 0.0))
        boy = random.uniform(1.2, 2.3)
        ev = random.random()
        pts = []
        for i in range(7):
            u = i / 6
            # dışa hafif açılıp yukarı yalar, uçta kendi yönüne kıvrılır (her dil farklı)
            pts.append(p0 + Vector((math.cos(a), math.sin(a), 0)) * (0.35 * u) +
                       Vector((-math.sin(a), math.cos(a), 0)) * (0.3 * math.sin(u * 3 + ev * 6) * u) + Vector((0, 0, boy * u ** 1.15)))
        kal = random.uniform(0.32, 0.45)
        ky.ekle(tup(pts, lambda u, kal=kal: (kal * (1 - u) ** 0.85 + 0.01, kal * (1 - u) ** 0.85 + 0.01), m=6, bas=0.5, ton=random.uniform(0.45, 0.65), evre=ev, dondur=1.0))
    # dilleri birleştiren alçak taban bandı (kapalı halka, dalgalı üst kenar)
    cember = [Vector((math.cos(i / 30 * math.tau) * 1.02, math.sin(i / 30 * math.tau) * 1.02, 0.08 * math.sin(i * 1.9 + v))) for i in range(32)]
    ky.ekle(tup(cember, lambda u: (0.26, 0.3), m=6, bas=0.6, ton=0.7, kapa_bas=False))
    ky.kur("kusak%d" % v)

# ---------------------------------------------------------------- 4) son kor: göğüste kalan küçük, içe kıvrık tek dil
random.seed(588)
yol = [Vector((0.02 * math.sin(i * 0.9), 0.015 * math.cos(i), 0.16 * i / 7)) for i in range(8)]
tup(yol, lambda u: (0.05 * (1 - u) ** 0.7 + 0.004, 0.05 * (1 - u) ** 0.7 + 0.004), m=7, bas=0.6, ton=0.8).kur("son")

disa_aktar("sanmai_no_shinka")
if "--onizle" in sys.argv:
    onizle("sanmai_no_shinka", "F", yerlesim={"gogus": (0, 0, 0), "kalp": (0.7, 0, 0), "kusak0": (2.5, 0, 0), "kusak1": (5.5, 0, 0), "son": (1.2, 0, 0)},
           acilar=[("yan", (2.8, -12, 1.2), (2.8, 0, 0.8), 8.0), ("ust", (2.8, -6, 8), (2.8, 0, 0.5), 8.0), ("gogus", (0.35, -4, 0.35), (0.35, 0, 0.25), 1.6)])
