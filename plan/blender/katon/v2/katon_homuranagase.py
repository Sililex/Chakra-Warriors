# Katon: Homuranagase v2 (Katon rehberi kart 31, palet F): gökyüzünden aralıklı düşen yuvarlak alev kütleleri.
# Kalın baş AŞAĞI (düşüş yönü = +Y / Godot -Z), kısa ve PARÇALI kuyruk yukarı; düşüş noktasında yere yapışan parıltı;
# her topun yana açılan kısa tacı; perde oluşturmayan küçük duman. Göğe çıkan ortak meteor YOK (yalnız ağızdan kısa yukarı alev).
# 9 top 6.000 üçgeni paylaşır. Çıkış: godot/data/fx_katon_homuranagase.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *
from yanik_doku import yanik, onizle2 as onizle

basla(31)

# ---------------------------------------------------------------- 1) düşen top: kalın yuvarlak baş + kopuk kopuk kısa kuyruk (Ø ~1.2)
t = kutle("top", 0.55, -0.45, 0.6, 0.78, loblar=5, kivrim=6, lob_guc=0.3, kiv_guc=0.08, gurultu=0.08, basik=0.45, evre=0.2, m=12, n=8)
for k in range(4):   # kuyruk: baştan kopan kısa diller
    a = k / 4 * math.tau + random.uniform(-0.3, 0.3)
    p0 = Vector((math.cos(a) * 0.3, -0.35, math.sin(a) * 0.28))
    yol = egri(p0, Vector((math.cos(a) * 0.35, -1.0, math.sin(a) * 0.35)).normalized(), random.uniform(0.6, 0.95), 0.4, n=6, dalga=0.3, evre=random.random())
    t.ekle(tup(yol, lambda u: (0.2 * (1 - u) ** 0.8 + 0.01, 0.2 * (1 - u) ** 0.8 + 0.01), m=5, bas=0.6, ton=0.5))
for k in range(4):   # parçalı: kuyruktan ayrılmış, boşluklu küçük yanan parçalar
    a = random.uniform(0, math.tau)
    p0 = Vector((math.cos(a) * 0.35, random.uniform(-1.2, -1.9), math.sin(a) * 0.3))
    yol = egri(p0, Vector((math.cos(a) * 0.2, -1.0, math.sin(a) * 0.2)).normalized(), random.uniform(0.25, 0.45), 0.2, n=4, evre=random.random())
    t.ekle(tup(yol, lambda u: (0.1 * (1 - u) + 0.006, 0.1 * (1 - u) + 0.006), m=4, bas=0.6, ton=0.35))
t.kur("top")

# ---------------------------------------------------------------- 2) yere yapışan düşüş parıltısı: yassı, yıldız kenarlı alev lekesi (yarıçap 1, z=0 düzlemi)
y = Yap()
for k in range(9):
    a = k / 9 * math.tau + random.uniform(-0.12, 0.12)
    pts = [Vector((math.cos(a) * (0.15 + 0.85 * u), math.sin(a) * (0.15 + 0.85 * u) + 0.08 * math.sin(u * 4 + k), 0.02 + 0.03 * u)) for u in [i / 5 for i in range(6)]]
    y.ekle(tup(pts, lambda u: (0.42 * (1 - u) ** 0.9 + 0.01, 0.42 * (1 - u) ** 0.9 + 0.01), m=5, bas=0.1, ton=0.62))
o_ = kutle("_o", 0.45, -0.45, 0.55, 0.95, loblar=6, kivrim=7, lob_guc=0.2, gurultu=0.04, basik=0.5, m=12, n=5)
for i, p in enumerate(o_.V):   # parlak merkez: yere yassı
    o_.V[i] = Vector((p.x, p.z, 0.03 + max(0.0, p.y + 0.45) * 0.05))
y.ekle(o_)
y.kur("isaret")

# ---------------------------------------------------------------- 3) yana açılan kısa taç (yarıçap ~1, alçak): yatay çıkıp ucu yukarı kalkan 8 dil
c = Yap()
for k in range(8):
    a = k / 8 * math.tau + random.uniform(-0.15, 0.15)
    boy = random.uniform(0.8, 1.15)
    pts = []
    for i in range(8):
        u = i / 7
        pts.append(Vector((math.cos(a) * boy * u, math.sin(a) * boy * u, 0.05 + 0.55 * u ** 2.4 + 0.1 * math.sin(u * math.pi))))
    c.ekle(tup(pts, lambda u: (0.26 * (1 - u) ** 0.8 + 0.01, 0.26 * (1 - u) ** 0.8 + 0.01), m=6, bas=0.55, ton=0.6, evre=random.random()))
kutle_ = kutle("_g", 0.25, -0.25, 0.42, 0.85, loblar=4, kivrim=5, lob_guc=0.2, gurultu=0.05, basik=0.4, m=10, n=6)
for i, p in enumerate(kutle_.V):   # orta: basık parlak öbek (Y ekseni yukarı çevrilir)
    kutle_.V[i] = Vector((p.x, p.z, (p.y + 0.25) * 0.7))
c.ekle(kutle_)
c.kur("tac")

# ---------------------------------------------------------------- 4) küçük duman öbeği (perde değil; tek tek söner)
kutle("duman", 0.35, -0.35, 0.38, 0.5, loblar=5, kivrim=6, lob_guc=0.3, kiv_guc=0.12, gurultu=0.14, basik=0.8, evre=0.6, m=14, n=10).kur("duman")

# ---------------------------------------------------------------- 5) ağızdan kısa yukarı alev (göğe çıkan meteor değil: 1.2 m'de söner)
f = Yap()
for k in range(4):
    a = k / 4 * math.tau + 0.4
    yol = egri(Vector((math.cos(a) * 0.06, 0, math.sin(a) * 0.06)), Vector((math.cos(a) * 0.25, 1.0, math.sin(a) * 0.25)).normalized(), random.uniform(0.8, 1.2), 0.0, n=7, dalga=0.4, evre=random.random())
    f.ekle(tup(yol, lambda u: (0.13 * (1 - u) ** 0.7 + 0.008, 0.13 * (1 - u) ** 0.7 + 0.008), m=5, bas=0.6, ton=0.75))
f.kur("cikis")

disa_aktar("katon_homuranagase", {"yanik": yanik(256, 0.9)})
if "--onizle" in sys.argv:
    onizle("katon_homuranagase", "F", yerlesim={"isaret": (3, 0, 0), "tac": (6, 0, 0), "duman": (8.5, 0, 0.5), "cikis": (10.5, 0, 0)}, renkler={"duman": "K"},
           acilar=[("yan", (5, -12, 1.5), (5, 0, 0.2), 13.0), ("ust", (5, -1, 12), (5, 0, 0), 13.0)])
