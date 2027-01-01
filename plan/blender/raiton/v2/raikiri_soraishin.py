# Raikiri: Sōraishin v2 (Raiton rehberi kart 025, palet E): yer altından başlayan çift elli hava kombosu.
# Parçalar: topraktan çıkış (kalkan toprak plakaları + kısa kuru yaylar), iki ele bölünmüş küçük Raikiri yükü (sıkı, düz dikenler),
# havadaki zikzak geçiş çizgisi (birim boy; Godot uzatır, tek tek silinir), vuruş yıldızı, tepeden inen dik çizginin zeminde açtığı kısa taç.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r21_yardim import *

ID = "raikiri_soraishin"
basla(25)
rng = random.Random(25)

# 1) topraktan çıkış: halka şeklinde dışa yatık 7 toprak plakası (temiz pahlı düzlemler)
tp = Y()
for j in range(7):
    a = j / 7 * math.tau + rng.uniform(-0.15, 0.15)
    yan = Vector((-math.sin(a), math.cos(a), 0)); dis = Vector((math.cos(a), math.sin(a), 0))
    w = rng.uniform(0.25, 0.4); hgt = rng.uniform(0.35, 0.6); kal = 0.09
    c0 = dis * rng.uniform(0.55, 0.75)
    egim = dis * hgt * 0.55 + Vector((0, 0, hgt))
    V = [c0 - yan * w, c0 + yan * w, c0 + yan * w * 0.6 + egim, c0 - yan * w * 0.75 + egim * 0.9]
    V += [p + dis * kal for p in V]
    i0 = len(tp.V)
    for i, p in enumerate(V):
        tp.n(p, 0.2 if p.z < 0.05 else 1.0, 1.0 if (i in (2, 3, 6, 7)) else 0.2, j / 7, 1.0 - 0.1 * j, (0, 0))
    q = lambda *ix: tuple(i0 + i for i in ix)
    tp.F += [q(0, 3, 2, 1), q(4, 5, 6, 7), q(0, 1, 5, 4), q(1, 2, 6, 5), q(2, 3, 7, 6), q(3, 0, 4, 7)]
tp.kur("kaya_toprak", True)
cy = Y()
for j in range(6):
    a = j / 6 * math.tau
    p0 = Vector((math.cos(a) * 0.3, math.sin(a) * 0.3, 0.05))
    cy.ekle(kanal(zikzak(p0, p0 + Vector((math.cos(a) * 0.6, math.sin(a) * 0.6, 0.9)), n=4, sap=0.2, rng=rng), 0.04, g=0.45, faz=j / 6, uc=0.2,
                  a_fn=lambda t: 0.5 - 0.3 * t))
cy.kur("sert_cikis", True)

# 2) bölünmüş el yükü: avuçta sıkı, düz dikenler (ileri +Y yatık), 2 kat (iki ele farklı faz)
el = Y()
for j in range(7):
    a = j / 7 * math.tau
    d = Vector((math.cos(a) * 0.55, 0.85, math.sin(a) * 0.55)).normalized()
    el.ekle(kanal(zikzak(Vector((0, 0, 0)), d * rng.uniform(0.18, 0.28), n=3, sap=0.12, rng=rng), 0.035, g=0.7, faz=j / 7, uc=0.15,
                  a_fn=lambda t: 0.7 - 0.3 * t))
el.ekle(kanal(zikzak(Vector((0, -0.03, 0)), Vector((0, 0.32, 0)), n=5, sap=0.02, rng=rng), 0.06, g=1.0, uc=0.15, a_fn=lambda t: 1.0))
el.kur("sert_el", True)

# 3) zikzak geçiş çizgisi: +Y 0..1 birim boy, düz ve sert (Godot boyuna uzatır)
cz = Y()
cz.ekle(kanal(zikzak(Vector((0, 0, 0)), Vector((0, 1.0, 0)), n=6, sap=0.015, rng=rng, keskin=0.9), 0.09, g=1.0, uc=0.4, kok=1.0, a_fn=lambda t: 0.4 + 0.6 * t))
cz.kur("sert_cizgi", True)

# 4) vuruş yıldızı: 8 kısa kırık diken (yerel çentik)
vy = Y()
for j in range(8):
    a = j / 8 * math.tau + rng.uniform(-0.2, 0.2)
    el_ = rng.uniform(-0.6, 0.6)
    d = Vector((math.cos(a) * math.cos(el_), math.sin(el_) * 0.6 + 0.1, math.sin(a) * math.cos(el_)))
    vy.ekle(kanal(zikzak(Vector((0, 0, 0)), d * rng.uniform(0.4, 0.75), n=3, sap=0.15, rng=rng), 0.06, g=0.8, faz=j / 8, uc=0.15,
                  a_fn=lambda t: 0.9 - 0.6 * t))
vy.kur("sert_vur", True)

# 5) taç: yukarıdan inen dik çizgi (Z 0..3.2; R yukarıdan aşağı) + zeminde dışa / yukarı açılan kısa dikenler
tc = Y()
tc.ekle(kanal(zikzak(Vector((0, 0, 3.2)), Vector((0, 0, 0)), n=8, sap=0.02, rng=rng, keskin=0.9), 0.16, g=1.0, uc=1.0, kok=0.6, a_fn=lambda t: 0.9))
for j in range(9):
    a = j / 9 * math.tau + rng.uniform(-0.15, 0.15)
    p0 = Vector((math.cos(a) * 0.15, math.sin(a) * 0.15, 0.03))
    p1 = Vector((math.cos(a) * rng.uniform(0.9, 1.4), math.sin(a) * rng.uniform(0.9, 1.4), rng.uniform(0.4, 0.9)))
    tc.ekle(kanal(zikzak(p0, p1, n=4, sap=0.18, rng=rng), 0.07, g=0.6, faz=j / 9, uc=0.2, r0=0.85, r1=1.0, a_fn=lambda t: 0.6 - 0.3 * t))
tc.kur("sert_tac", True)

disa_aktar(ID, {"yanik": doku_yanik(256, 25, cizgi=10)}, seviye=0)
if "--onizle" in sys.argv:
    hizli_onizle(ID, "E", yerlesim={"kaya_toprak": (-3, 0, 0), "sert_cikis": (-3, 0, 0), "sert_el": (-1.2, 0, 1.2), "sert_cizgi": (0, 0, 1.2),
                                    "sert_vur": (1.4, 0, 1.2), "sert_tac": (3.2, 0, 0)},
                 kati={"kaya_toprak": ("A08060", "6E5640", "3A2D24")}, acilar=[("on", (0, -7.5, 2.2), (0, 0, 1.0), 32)])
