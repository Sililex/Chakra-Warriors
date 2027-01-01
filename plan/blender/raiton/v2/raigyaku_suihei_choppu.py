# Raigyaku Suihei Choppu v2 (Raiton rehberi kart 028, palet A): serçe parmak kenarıyla yatay kesiş (kılıç modeli yok).
# Parçalar: el kenarı boyunca ince düz akım (hazırlık), kalça dönüşüyle geniş yatay yay (75°, r 3.2 isabet alanının görünen kenarı; R yayın
# bir ucundan öbürüne), temasta ince beyaz çizginin ayrıldığı iki yatay kol, yerde kısa düz patlama, çatlak dokusu.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r21_yardim import *

ID = "raigyaku_suihei_choppu"
basla(28)
rng = random.Random(28)

# 1) el kenarı: +Y parmak yönü, +X serçe parmak kenarı
e = Y()
e.ekle(kanal(zikzak(Vector((0.04, -0.05, 0)), Vector((0.045, 0.2, 0)), n=5, sap=0.03, rng=rng, keskin=0.9), 0.04, g=1.0, uc=0.3, a_fn=lambda t: 1.0))
for j in range(4):
    p0 = Vector((0.045, -0.03 + j * 0.06, 0))
    e.ekle(kanal(zikzak(p0, p0 + Vector((0.06, 0.03, rng.uniform(-0.04, 0.04))), n=2, sap=0.3, rng=rng), 0.014, g=0.18, faz=j / 4, uc=0.3, a_fn=lambda t: 0.3))
e.kur("sert_el", True)

# 2) yatay yay: sağdan (+X, −37.5°) sola; yarıçap 2.0-3.2 arası iki şerit (iç ince, dış ana), yükseklik sabit; düz yatay şerit
y = Y()
for r, gen, g in ((2.7, 0.16, 1.0), (2.2, 0.06, 0.45), (3.1, 0.05, 0.45)):
    pts = []
    for i in range(25):
        t = i / 24
        a = math.radians(-37.5 + 75 * t)          # +Y ileri; a < 0 sağ
        pts.append(Vector((-math.sin(a) * r * -1, math.cos(a) * r, 0.03 * math.sin(i * 2.7))))
    pts = [Vector((-p.x, p.y, p.z)) for p in pts]   # sağdan sola
    y.ekle(kanal(pts, gen, g=g, faz=r, capraz=False, yon_bir=Vector((0, 0, 1)), uc=0.25, kok=0.4,
                 w_fn=lambda t: 0.3 + 0.7 * math.sin(math.pi * t) ** 0.5, a_fn=lambda t: 0.4 + 0.6 * t))
y.kur("sert_yay", True)

# 3) temas: iki yatay kol (merkezden sağa / sola ayrılır, hafif geriye)
k = Y()
for s in (-1, 1):
    pts = zikzak(Vector((0, 0, 0)), Vector((1.6 * s, -0.35, 0.0)), n=6, sap=0.03, rng=rng, keskin=0.9)
    k.ekle(kanal(pts, 0.08, g=1.0, faz=0.5 + 0.3 * s, uc=0.1, kok=1.0, a_fn=lambda t: 1.0 - 0.6 * t))
k.kur("sert_kol", True)

# 4) yerde kısa düz patlama
p = Y()
for j in range(8):
    a = j / 8 * math.tau + rng.uniform(-0.2, 0.2)
    q = zikzak(Vector((math.cos(a), math.sin(a), 0)) * 0.2, Vector((math.cos(a), math.sin(a), 0)) * rng.uniform(0.9, 1.4), n=4, sap=0.2, rng=rng)
    for v_ in q:
        v_.z = 0.04
    p.ekle(kanal(q, 0.08, g=0.7, faz=j / 8, capraz=False, yon_bir=Vector((0, 0, 1)), uc=0.2, a_fn=lambda t: 0.7 - 0.4 * t))
p.kur("sert_patla", True)

disa_aktar(ID, {"yarik": doku_yanik(256, 28, cizgi=8, uzun=1.6)}, seviye=0)
if "--onizle" in sys.argv:
    hizli_onizle(ID, "A", yerlesim={"sert_el": (-1.5, -1, 1.2), "sert_yay": (0, -2.5, 1.2), "sert_kol": (0, 1.2, 1.2), "sert_patla": (2.5, -1, 0)},
                 acilar=[("ust", (0, -2.0, 6.5), (0, -1.0, 0.6), 30), ("on", (0, -6.5, 2.2), (0, -1, 1.0), 32)])
