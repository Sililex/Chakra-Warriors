# Raiton: Rariatto v2 (Raiton rehberi kart 030, palet A): kol önde değil yanda; kalın kısa iz kolun arkasında.
# Parçalar: önkola sarılı kalın kısa bant (bileğe doğru incelir) + arkaya kısa kalın kuyruk (kemik +Y önkol yönü, kuyruk -Z geri),
# temasta omuzdan önkola, oradan hedefe doğru yayılan yelpaze (+Y ileri), yerde iki kayma çizgisi dokusu.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r21_yardim import *

ID = "raiton_rariatto"
basla(30)
rng = random.Random(30)

# 1) kol bandı: önkol boyunca (−Y dirsek → +Y bilek) üç sargı + arkaya (Godot +Z = Blender −Y? burada kemik uzayı: kuyruk +Z ile geri) kalın kuyruk
k = Y()
for j in range(3):
    pts = []
    for i in range(13):
        t = i / 12
        a = t * math.tau * 1.1 + j * 2.1
        r = 0.075 - 0.02 * t
        pts.append(Vector((math.cos(a) * r, -0.22 + 0.3 * t, math.sin(a) * r)))
    k.ekle(kanal(pts, 0.045, g=1.0 if j == 0 else 0.7, faz=j / 3, uc=0.2, a_fn=lambda t: 0.9))
for j in range(3):
    p0 = Vector((rng.uniform(-0.03, 0.03), -0.18 + j * 0.1, -0.06))
    p1 = p0 + Vector((rng.uniform(-0.08, 0.08), -0.15, -0.45 - 0.1 * j))
    k.ekle(kanal(zikzak(p0, p1, n=4, sap=0.12, rng=rng), 0.11 - 0.02 * j, g=0.8, faz=0.2 * j, uc=0.5, kok=0.3, a_fn=lambda t: 0.9 - 0.7 * t))
k.kur("sert_kol", True)

# 2) çarpma: omuzdan (−X 0.6) önkola, sonra hedefe (+Y) doğru yelpaze
c = Y()
ana = zikzak(Vector((-0.6, -0.2, 0.15)), Vector((0.0, 0.0, 0.0)), n=4, sap=0.08, rng=rng) + zikzak(Vector((0, 0, 0)), Vector((0.1, 1.3, 0.05)), n=5, sap=0.1, rng=rng)[1:]
c.ekle(kanal(ana, 0.1, g=1.0, uc=0.15, kok=0.3, a_fn=lambda t: 1.0 - 0.5 * t))
for j in range(6):
    a = (j / 5 - 0.5) * 1.5
    d = Vector((math.sin(a), math.cos(a), rng.uniform(-0.5, 0.5))).normalized()
    c.ekle(kanal(zikzak(Vector((0, 0.1, 0)), d * rng.uniform(0.7, 1.2), n=4, sap=0.15, rng=rng), 0.06, g=0.7, faz=j / 6, uc=0.15, a_fn=lambda t: 0.9 - 0.6 * t))
c.kur("sert_carp", True)

disa_aktar(ID, {"kayma": doku_yanik(256, 30, cizgi=2, uzun=4.0, oluk=True)}, seviye=0)
if "--onizle" in sys.argv:
    hizli_onizle(ID, "A", yerlesim={"sert_kol": (-0.8, 0, 1.3), "sert_carp": (0.8, 0, 1.2)},
                 acilar=[("on", (0, -3.4, 1.8), (0, 0, 1.2), 32), ("ust", (0.3, -1.5, 4.0), (0, 0, 1.2), 32)])
