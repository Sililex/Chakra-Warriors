# Amaterasu: Zanka v2 (Katon rehberi kart 34, palet B + kaynak refs/fx/amaterasu_zanka): dev avuçtaki kara ana küreden dökülen bekleyen tuzaklar.
# kure = Susanoo avucundaki kara ana küre (küre görünüşü değil: loblu öbek + yüzeye geri kıvrılan TERS KANCA diller), yarıçap ~1
# damla = kopup yere yerleşen tuzak (alt yassı damla, tepesi kanca uçlu), yarıçap ~0.5; aktif halde ince mor kenar soluk alır (Godot)
# tac = tetiklenen tuzağın sivri kara tacı (yarıçap 1), kok = tüketilmiş tuzağın yerde kalan kara kökü (aktiften ayrı okunur)
# Çıkış: godot/data/fx_amaterasu_zanka.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *
from yanik_doku import onizle2 as onizle

basla(34)


def obek(ad, R, lob=6, n=10, m=14, yassi=1.0, ton=0.3, alt=0.0):
    """loblu kara öbek: kutle'nin Y eksenini yukarı çevirip basıklaştır (küre değil)"""
    y = kutle(ad, R, -R, R * 0.95, ton, loblar=lob, kivrim=7, lob_guc=0.22, kiv_guc=0.08, gurultu=0.06, basik=0.7, evre=random.random(), m=m, n=n)
    for i, p in enumerate(y.V):
        z = -p.y
        y.V[i] = Vector((p.x, p.z, (z * yassi if z > 0 else z * (yassi * (1 - alt))) ))
        y.R[i] = 0.15 + 0.2 * max(0.0, z / R)
    return y


def kanca(p0, out, boy, kal, ton):
    """yüzeyden çıkıp geri, yüzeye doğru kıvrılan ters kanca dil"""
    pts = []
    for i in range(8):
        u = i / 7
        d = out * math.cos(u * 2.4) + Vector((0, 0, 1)) * math.sin(u * 2.4) * 0.8
        pts.append((pts[-1] + d.normalized() * boy / 7) if pts else Vector(p0))
    return tup(pts, lambda u: (kal * (1 - u) ** 0.8 + 0.006, kal * (1 - u) ** 0.8 + 0.006), m=5, bas=0.8, ton=ton)


# ---------------------------------------------------------------- 1) ana küre
k = obek("_k", 0.8, lob=6, ton=0.28)
for j in range(9):
    a = j / 9 * math.tau + random.uniform(-0.2, 0.2)
    el = random.uniform(-0.3, 0.9)
    out = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)))
    k.ekle(kanca(out * 0.72, out, random.uniform(0.8, 1.2), random.uniform(0.16, 0.22), random.uniform(0.35, 0.5)))
k.kur("kure")

# ---------------------------------------------------------------- 2) tuzak damlası: altı yassı oturur, tepesi sivri kanca
random.seed(341)
d = obek("_d", 0.42, lob=5, n=8, m=10, yassi=1.15, ton=0.3, alt=0.55)
for j in range(4):
    a = j / 4 * math.tau + 0.3
    out = Vector((math.cos(a) * 0.5, math.sin(a) * 0.5, 0.85)).normalized()
    d.ekle(kanca(out * 0.38, out, random.uniform(0.35, 0.5), 0.1, 0.4))
pts = [Vector((0.02 * math.sin(i), 0.02 * math.cos(i), 0.4 + 0.45 * i / 6)) for i in range(7)]   # tepe ucu
d.ekle(tup(pts, lambda u: (0.14 * (1 - u) ** 1.2 + 0.005, 0.14 * (1 - u) ** 1.2 + 0.005), m=6, bas=1.0, ton=0.35))
d.kur("damla")

# ---------------------------------------------------------------- 3) tetik tacı: yerden dışa ve yukarı açılan iğne uçlu kara sivriler
t = Yap()
for j in range(9):
    a = j / 9 * math.tau + random.uniform(-0.15, 0.15)
    boy = random.uniform(0.9, 1.3)
    pts = [Vector((math.cos(a) * (0.15 + 0.55 * u * boy), math.sin(a) * (0.15 + 0.55 * u * boy), boy * (0.1 + 0.95 * u) - 0.25 * u * u)) for u in [i / 7 for i in range(8)]]
    t.ekle(tup(pts, lambda u: (0.16 * (1 - u) ** 1.3 + 0.004, 0.1 * (1 - u) ** 1.3 + 0.004), m=5, bas=1.0, ton=0.32))
t.kur("tac")

# ---------------------------------------------------------------- 4) tüketilmiş: yere yapışmış yassı kara leke + kısa, kırık kök uçları
random.seed(347)
o = Yap()
for j in range(7):
    a = j / 7 * math.tau + random.uniform(-0.2, 0.2)
    pts = [Vector((math.cos(a) * 0.55 * u, math.sin(a) * 0.55 * u + 0.05 * math.sin(u * 6 + j), 0.015)) for u in [i / 5 for i in range(6)]]
    o.ekle(tup(pts, lambda u: (0.18 * (1 - u) ** 0.8 + 0.01, 0.02), m=4, bas=1.0, ton=0.2))
for j in range(4):
    a = random.uniform(0, math.tau)
    p0 = Vector((math.cos(a) * 0.2, math.sin(a) * 0.2, 0.0))
    pts = [p0 + Vector((math.cos(a) * 0.08 * u, math.sin(a) * 0.08 * u, 0.22 * u)) for u in [i / 3 for i in range(4)]]
    o.ekle(tup(pts, lambda u: (0.05 * (1 - u) + 0.004, 0.05 * (1 - u) + 0.004), m=4, bas=1.0, ton=0.25))
o.kur("kok")

disa_aktar("amaterasu_zanka")
if "--onizle" in sys.argv:
    onizle("amaterasu_zanka", "B", yerlesim={"damla": (2.6, 0, 0), "tac": (4.6, 0, 0), "kok": (6.6, 0, 0)},
           acilar=[("yan", (3.3, -10, 0.6), (3.3, 0, 0.4), 9.0), ("capraz", (0, -6, 4), (3.3, 0, 0), 9.0)])
