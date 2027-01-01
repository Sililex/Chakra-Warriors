# Kage Bunshin: Raikirisō v2 (Raiton rehberi kart 026, palet E): iki eli yüklü hücum klonu.
# Parçalar: avuç çekirdeği (yuvarlak değil: avuçtan öne açılan kısa kalın yay demeti), koşarken omuz dışından akan iz parçası (birim boy),
# iki elin ayrı çıkardığı temas kıvılcımı (öne açılan yelpaze), dağlanmış oluk dokusu.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r21_yardim import *

ID = "kage_bunshin_raikiriso"
basla(26)
rng = random.Random(26)

c = Y()
for j in range(6):
    a = j / 6 * math.tau + 0.3
    p0 = Vector((math.cos(a) * 0.04, 0.0, math.sin(a) * 0.04))
    mid = Vector((math.cos(a) * 0.16, 0.12, math.sin(a) * 0.16))
    p1 = Vector((math.cos(a + 0.7) * 0.06, 0.3, math.sin(a + 0.7) * 0.06))
    c.ekle(kanal(zikzak(p0, mid, n=3, sap=0.25, rng=rng) + zikzak(mid, p1, n=3, sap=0.25, rng=rng)[1:], 0.04, g=0.8, faz=j / 6, uc=0.3,
                 a_fn=lambda t: 0.8 - 0.4 * t))
c.ekle(kanal(zikzak(Vector((0, -0.04, 0)), Vector((0, 0.24, 0)), n=4, sap=0.06, rng=rng), 0.07, g=1.0, uc=0.3, a_fn=lambda t: 1.0))
c.kur("sert_cekirdek", True)

iz = Y()
iz.ekle(kanal(zikzak(Vector((0, 0, 0)), Vector((0, 1.0, 0)), n=5, sap=0.06, rng=rng), 0.09, g=0.8, uc=0.35, kok=1.0, a_fn=lambda t: 0.3 + 0.6 * t))
iz.ekle(kanal(zikzak(Vector((0.02, 0.2, 0.0)), Vector((0.08, 0.7, 0.04)), n=3, sap=0.2, rng=rng), 0.03, g=0.18, uc=0.3, a_fn=lambda t: 0.25))
iz.kur("sert_iz", True)

k = Y()
for j in range(7):
    a = (j / 6 - 0.5) * 1.6
    d = Vector((math.sin(a), math.cos(a), rng.uniform(-0.35, 0.35))).normalized()
    k.ekle(kanal(zikzak(Vector((0, 0, 0)), d * rng.uniform(0.5, 0.9), n=4, sap=0.15, rng=rng), 0.06, g=0.8, faz=j / 7, uc=0.15,
                 a_fn=lambda t: 0.9 - 0.6 * t))
k.kur("sert_kivilcim", True)

disa_aktar(ID, {"oluk": doku_yanik(128, 26, oluk=True)}, seviye=0)
if "--onizle" in sys.argv:
    hizli_onizle(ID, "E", yerlesim={"sert_cekirdek": (-1.0, 0, 1.2), "sert_iz": (0, 0, 1.2), "sert_kivilcim": (1.2, 0, 1.2)},
                 acilar=[("on", (0, -4.0, 1.8), (0, 0, 1.2), 32)])
