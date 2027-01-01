# Iryō Suiton: Mizukamakiri v2 (Suiton rehberi kart 078): ön kollardan çıkan iki dirsekli su orağı (peygamberdevesi pençesi). Palet J.
# Parçalar (Blender +Y = Godot -Z = ileri, +X = kolun dış yanı, +Z yukarı; kök = bilek):
#   kama   : bilek dışından öne-yukarı uzanan kol (0.5 m), dirsekte bükülüp içe-aşağı kıvrılan bıçak (0.65 m). Kesici iç kenar ince ve
#            berrak (köpüksüz), sırt taraklı (dişler köpük kenarlı). Bıçak düzlemi dik (kalınlık X'te).
#   kesik  : temas yayı: yatay düzlemde 150° hilal, uçları incelen, dış kenarı köpüklü (r 1.2)
#   sicra  : gerçek temasta kısa yelpaze sıçrama
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s71_80_yardim import *

basla(78)

# ---------------------------------------------------------------- kama: omurga eğrisi + yassı kesit (iç kenar keskin, sırt dişli)
omur = catmull([Vector((0.06, -0.12, -0.02)), Vector((0.1, 0.18, 0.12)), Vector((0.1, 0.48, 0.3)),     # kol (dirsek 1)
                Vector((0.06, 0.72, 0.34)), Vector((0.0, 0.95, 0.22)), Vector((-0.06, 1.08, 0.02)), Vector((-0.1, 1.08, -0.16))], 40)
km = YapA()
n = len(omur)
m = 8
halka = []
for i in range(n):
    u = i / (n - 1)
    t = (omur[min(i + 1, n - 1)] - omur[max(i - 1, 0)]).normalized()
    yan = Vector((1, 0, 0))
    yuk = t.cross(yan).normalized()          # bıçak düzleminde, t'ye dik: + sırt (dış), - kesici (iç)
    if yuk.dot(omur[i] - Vector((0.0, 0.6, -0.1))) < 0:   # + sırt hep yayın dışına (kesici iç kenar içte)
        yuk = -yuk
    gen = 0.07 + 0.11 * math.sin(min(1.0, u * 1.25) * math.pi) ** 0.8     # bıçak eni
    if u > 0.85:
        gen *= max(0.05, (1 - u) / 0.15)
    kal = 0.03 * (1 - 0.6 * u) + 0.006
    # sırt dişleri (taraklı): u 0.35-0.85 arasında
    dis = 0.0
    if 0.3 < u < 0.88:
        dis = 0.06 * max(0.0, math.sin(u * math.pi * 22)) ** 3
    hk = []
    for j in range(m):
        a = j / m * math.tau
        # kesit: sırt tarafı (cos>0) kalın + dişli, kesici taraf (cos<0) incelir
        ca, sa = math.cos(a), math.sin(a)
        e = gen * (1.0 + dis / max(gen, 0.01) if ca > 0.7 else 1.0)
        k = kal * (1.0 if ca > 0 else 0.35 + 0.65 * (1 + ca))
        p = omur[i] + yuk * ca * e * 0.5 + yan * sa * k
        g = 0.75 if (ca > 0.7 and dis > 0.02) else 0.0
        a_ = 0.95 - 0.8 * u
        hk.append(km.nokta(p, u, g, 0.5, a_, (u, j / m)))
    halka.append(hk)
for i in range(n - 1):
    for j in range(m):
        km.F.append((halka[i][j], halka[i][(j + 1) % m], halka[i + 1][(j + 1) % m], halka[i + 1][j]))
uc = km.nokta(omur[-1] + (omur[-1] - omur[-2]) * 0.5, 1.0, 0.0, 0.5, 0.15, (1, 0.5))
for j in range(m):
    km.F.append((halka[-1][j], halka[-1][(j + 1) % m], uc))
kb = km.nokta(omur[0] - (omur[1] - omur[0]) * 0.5, 0.0, 0.0, 0.5, 0.95, (0, 0.5))
for j in range(m):
    km.F.append((halka[0][(j + 1) % m], halka[0][j], kb))
km.kur("kama")


# ---------------------------------------------------------------- kesik hilal (yatay, -Y'den +Y'ye 150°, merkez orijin, öne bakan yay)
def ks_p(u, v):
    a = math.radians(15 + 150 * u)
    w = 0.16 * math.sin(u * math.pi) ** 0.7
    r = 1.2 - w * (v - 0.5) * 2
    return Vector((math.cos(a) * r, math.sin(a) * r, 0.02 * math.sin(v * math.pi)))


izgara(30, 3, ks_p, lambda u, v, p: (u, 0.8 if v < 0.34 else 0.0, 0.5, 0.25 + 0.7 * math.sin(u * math.pi))).kur("kesik")


# ---------------------------------------------------------------- sıçrama yelpazesi (+Y'ye açılır)
sc = YapA()
random.seed(8)
for k in range(7):
    a = math.radians(-50 + 100 * k / 6 + random.uniform(-6, 6))
    el = math.radians(random.uniform(5, 40))
    d = Vector((math.sin(a) * math.cos(el), math.cos(a) * math.cos(el), math.sin(el)))
    L = random.uniform(0.25, 0.5)
    pts = [d * L * i / 8 + Vector((0, 0, -0.12 * (i / 8) ** 2 * L)) for i in range(9)]
    sc.ekle(boru(pts, lambda u, a_: 0.035 * (1 - u) ** 0.7 + 0.004 + 0.02 * math.exp(-((u - 0.9) / 0.07) ** 2), lambda u, a_, p: (u, 0.7 if u > 0.75 else 0.0, 0.5, 1.0 - 0.7 * u), m=5))
sc.kur("sicra")

disa_aktar("iryo_suiton_mizukamakiri")

if "--onizle" in sys.argv:
    onizle("iryo_suiton_mizukamakiri", "sJ", yerlesim={"kama": (0, 0, 1.2), "kesik": (2.5, 0, 1.0), "sicra": (-1.2, 0, 1.0)},
           acilar=[("yan", (5, 0.5, 1.6), (0, 0.5, 1.4), 2.6), ("on", (0.3, -4, 1.8), (0.5, 0.3, 1.2), 4.5)])
