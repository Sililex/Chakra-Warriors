# Raigeki v2 (Raiton rehberi kart 056, palet E): tek darbede boşalan kısa elektrik kaması.
# Odak: ön kol boyunca (+Y = dirsekten yumruğa, 0..0.3 m) yumruğun önünde sivri bir noktada buluşan dört ince yay.
# Kama: yumruktan öne 1.4 m kalın, kökte geniş uca sivrilen kısa şerit + geriye yatık iki kısa yan çentik.
# Kapanma: temas noktasında dıştan (R 0) merkeze (R 1) yürüyen çatallar; oyunda hızla içe çekilir. Kalıcı iz / alan YOK.
# Çıkış: godot/data/fx_raigeki.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r51_60_yardim import *

basla(56)
UP = Vector((0, 0, 1))

od = Y()
uc = Vector((0, 0.42, 0))
for k in range(4):
    a = k / 4 * math.tau + 0.4
    pts = []
    for i in range(9):
        u = i / 8
        r = 0.07 * (1 - u) ** 0.8
        aa = a + u * 2.2
        pts.append(Vector((math.cos(aa) * r, -0.05 + u * 0.47, math.sin(aa) * r)) + Vector((random.uniform(-1, 1), 0, random.uniform(-1, 1))) * 0.012 * (1 - u))
    pts[-1] = uc
    od.ekle(serit(pts, lambda u: 0.011 * (1 - 0.6 * u), 0.45, k / 4, 0.0, 1.0, ref=Vector((0, 1, 0))))
od.kur("sert_odak", True)

km = Y()
yol = md_yol(Vector((0, 0, 0)), Vector((0, 1.4, 0)), 3, 0.12)
km.ekle(serit(yol, lambda u: 0.13 * (1.0 - u) ** 0.7 + 0.01, 1.0, 0.2, 0.0, 1.0, a_fn=lambda u: 1.0, dik_oran=0.6))
for s in (-1, 1):
    j = len(yol) // 3
    p0 = yol[j]
    p1 = p0 + Vector((s * 0.35, -0.25, random.uniform(-0.1, 0.15)))
    km.ekle(serit(md_yol(p0, p1, 2, 0.3), lambda u: 0.04 * (1 - 0.8 * u), 0.45, random.random(), 0.3, 0.6, a_fn=lambda u: 0.5))
    j2 = 2 * len(yol) // 3
    km.ekle(serit(md_yol(yol[j2], yol[j2] + Vector((-s * 0.22, -0.15, 0.1)), 2, 0.3), lambda u: 0.02 * (1 - 0.8 * u), 0.0, random.random(), 0.6, 0.8, a_fn=lambda u: 0.3))
km.kur("sert_kama", True)

kp = Y()
for k in range(8):
    a = k / 8 * math.tau + random.uniform(-0.25, 0.25)
    e = random.uniform(-0.6, 0.6)
    dis = Vector((math.cos(a) * math.cos(e), math.sin(e) * 0.8, math.sin(a) * math.cos(e))) * random.uniform(0.6, 0.95)
    yol = md_yol(dis, Vector((0, 0, 0)), 3, 0.3)
    kp.ekle(serit(yol, lambda u: 0.012 + 0.03 * u, 0.55 if k % 2 else 0.3, random.random(), 0.0, 1.0, a_fn=lambda u: 0.4 + 0.6 * u))
kp.kur("sert_kapanma", True)

disa_aktar("raigeki")
if "--onizle" in sys.argv:
    onizle2("raigeki", "E", yerlesim={"sert_odak": (0, 0, 1), "sert_kama": (1.2, 0, 1), "sert_kapanma": (3.2, 0, 1)},
            acilar=[("yan", (1.6, -0.2, 6), (1.6, 0.4, 1), 4.5), ("capraz", (-2, -2.5, 2.2), (1.6, 0.4, 1), 4.0)])
