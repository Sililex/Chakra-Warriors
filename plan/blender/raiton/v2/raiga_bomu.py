# Raigā Bomu v2 (Raiton rehberi kart 023, palet A): sarmal elektrikle kaldırıp yere çakma.
# Parçalar: bedeni saran kısa yaylar (Raiton zırhı, yapanın kendi bedeninde), iki bedeni çevreleyen sarmal kuşak (gövde dönüşüyle sürüklenir),
# yere temas noktasında kısa geniş yıldırım halkası, kaya kırıntıları (temiz pahlı düzlemler), çatlak izi.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r21_yardim import *

ID = "raiga_bomu"
basla(23)
rng = random.Random(23)

# 1) beden yayları: 1.75 m boyda kapsül çevresinde 9 kısa dikey yay (Godot boya göre ölçekler)
b = Y()
for j in range(9):
    a = j / 9 * math.tau + rng.uniform(-0.2, 0.2)
    z0 = rng.uniform(0.15, 1.3)
    pts = []
    for i in range(6):
        t = i / 5
        aa = a + rng.uniform(-0.15, 0.15)
        r = 0.32 + 0.1 * math.sin(math.pi * t)
        pts.append(Vector((math.cos(aa) * r, math.sin(aa) * r, z0 + 0.45 * t)))
    b.ekle(kanal(pts, 0.04, g=0.7, faz=j / 9, uc=0.3, a_fn=lambda t: 0.6 - 0.3 * t))
    b.ekle(dallar(pts, 1, 0.18, 0.04, rng=rng))
b.kur("sert_beden", True)

# 2) sarmal kuşak: iki iç içe sarmal şerit, 2.5 tur, yarıçap 1.0, boy 0.2-2.4 (kaldırılan + kaldıran)
k = Y()
for s in range(2):
    pts = []
    for i in range(60):
        t = i / 59
        a = s * math.pi + t * math.tau * 2.5
        r = 1.0 + 0.08 * math.sin(i * 1.7)
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r, 0.2 + 2.2 * t + 0.05 * math.sin(i * 2.9))))
    k.ekle(kanal(pts, 0.1, g=1.0, faz=s * 0.5, uc=0.5, kok=0.8, a_fn=lambda t: 0.85 - 0.3 * t))
    k.ekle(dallar(pts, 5, 0.4, 0.1, rng=rng))
k.kur("sert_kusak", True)

# 3) yer halkası: kısa geniş halka (r 1.4-3.2), dışa kırık kısa yaylar; düz şerit (yerde)
hl = Y()
pts = halka_yol(1.9, n=36, z=0.06, sap=0.06, rng=rng)
hl.ekle(kanal(pts, 0.5, g=1.0, capraz=False, yon_bir=Vector((0, 0, 1)), uc=1.0, kok=1.0, a_fn=lambda t: 0.7 + 0.25 * math.sin(t * 40)))
for j in range(12):
    a = j / 12 * math.tau + rng.uniform(-0.15, 0.15)
    p0 = Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, 0.08))
    p1 = Vector((math.cos(a) * 3.2, math.sin(a) * 3.2, 0.3 + rng.uniform(0, 0.5)))
    hl.ekle(kanal(zikzak(p0, p1, n=4, sap=0.2, rng=rng), 0.12, g=0.45, faz=j / 12, uc=0.2, r0=0.3, r1=1.0, a_fn=lambda t: 0.4))
hl.kur("sert_halka", True)

# 4) kaya kırıntıları: 2 çeşit, birkaç temiz pahlı düzlem
for v in range(2):
    rr = random.Random(40 + v)
    V = []
    for i in range(8):
        a = i / 8 * math.tau + rr.uniform(-0.2, 0.2)
        V.append(Vector((math.cos(a) * rr.uniform(0.16, 0.24), math.sin(a) * rr.uniform(0.12, 0.2), rr.uniform(-0.04, 0.04))))
    V.append(Vector((0.02, 0.0, 0.16 + 0.04 * v))); V.append(Vector((-0.02, 0.01, -0.1)))
    F = [(i, (i + 1) % 8, 8) for i in range(8)] + [((i + 1) % 8, i, 9) for i in range(8)]
    katı("kaya", V, F, g=[0.6] * 8 + [1.0, 0.0]).kur("kaya%d" % v, True)

disa_aktar(ID, {"yarik": doku_yanik(256, 23, cizgi=12, koyu=(0.06, 0.1, 0.17))}, seviye=0)
if "--onizle" in sys.argv:
    hizli_onizle(ID, "A", yerlesim={"sert_beden": (-2.5, 0, 0), "sert_kusak": (0, 0, 0), "sert_halka": (3.5, 1.5, 0), "kaya0": (3.5, -1.2, 0.2), "kaya1": (4.2, -1.2, 0.2)},
                 kati={"kaya0": ("8E8478", "5E574F", "2F2B27"), "kaya1": ("8E8478", "5E574F", "2F2B27")},
                 acilar=[("on", (0.5, -8.5, 3.0), (0.5, 0, 1.0), 30)])
