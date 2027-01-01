# Raiton: Hiraishin v2 (Raiton rehberi kart 051, palet J): saplanan elektrik çubuğu.
# Önce katı dar metal çubuk (koyu kök, ince açık kesici sırt, iğne uç); çevresinde zikzak çizen iki ince yay; temas anında
# çubuk boyunca tabandan uca yürüyen akım ve uçta noktadan boşalan kısa çatallar. Dünya izi (uçuşta geride kalan ince lif) ayrı parça.
# Çıkış: godot/data/fx_raiton_hiraishin.bin   (+Y = ileri / Godot -Z, +Z = yukarı)
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r51_60_yardim import *

basla(51)

# ---------------------------------------------------------------- 1) çubuk: dar metal eksen (1.1 m), arkada halka topuz, ortada bilezik, önde uzun iğne
prof = [(-0.56, 0.0), (-0.56, 0.035), (-0.53, 0.048), (-0.49, 0.048), (-0.46, 0.03), (-0.30, 0.026), (-0.28, 0.044), (-0.25, 0.044),
        (-0.23, 0.027), (0.30, 0.024), (0.40, 0.018), (0.50, 0.007), (0.56, 0.0)]
cub = torna(prof, m=8, ekseni="y", kapa=False,
            g_fn=lambda j, a, u: 1.0 if j in (1, 2) and 0.25 < u < 0.95 else 0.3,   # üst yanda ince açık kesici sırt
            r_fn=lambda u: 0.08 if u < 0.32 else 1.0)                                  # topuz ve bilezik koyu
cub.kur("govde")

# ---------------------------------------------------------------- 2) sarım: çubuğun çevresinde zikzak çizen iki ince yay (çubuktan ayrı okunur)
s = Y()
for k in range(2):
    pts = []
    a = k * math.pi
    for i in range(15):
        yy = -0.42 + i * 0.065
        a += (1 if i % 2 == 0 else -1) * random.uniform(1.4, 2.1) + 0.5
        r = random.uniform(0.07, 0.11)
        pts.append(Vector((math.cos(a) * r, yy, math.sin(a) * r)))
    s.ekle(serit(pts, lambda u: 0.012 * (0.5 + 0.5 * math.sin(math.pi * u)), 0.45, k * 0.5, 0.0, 1.0, kat=2, ref=Vector((0, 1, 0))))
    # kısa ince lifler yayın kırıklarından dışarı
    for j in (3, 7, 11):
        p0 = pts[j]
        d = Vector((p0.x, 0.0, p0.z)).normalized()
        s.ekle(serit(md_yol(p0, p0 + d * 0.09 + Vector((0, 0.04, 0)), 2, 0.3), lambda u: 0.005 * (1 - 0.8 * u), 0.0, random.random(), 0.0, 1.0))
s.kur("sert_sarim", True)

# ---------------------------------------------------------------- 3) akım: çubuğa yapışık, tabandan uca yürüyen ana omurga (R 0 → 1)
pts = []
for i in range(19):
    yy = -0.5 + i * 0.058
    a = 0.6 + i * 0.9 + random.uniform(-0.4, 0.4)
    r = 0.034 if yy < 0.4 else 0.03 * (0.56 - yy) / 0.16 + 0.006
    pts.append(Vector((math.cos(a) * r, yy, math.sin(a) * r)))
serit(pts, lambda u: 0.016 * (1.0 - 0.4 * u), 1.0, 0.2, 0.0, 1.0, kat=2, ref=Vector((0, 1, 0))).kur("sert_akim", True)

# ---------------------------------------------------------------- 4) boşalma: uçta (orijin) noktadan açılan kısa çatallar (ileri yarı küre + yan)
b = Y()
for k in range(6):
    a = k / 6 * math.tau + random.uniform(-0.3, 0.3)
    yon = Vector((math.cos(a) * 0.8, random.uniform(0.3, 0.9), math.sin(a) * 0.8)).normalized()
    p1 = yon * random.uniform(0.45, 0.8)
    yol = md_yol(Vector((0, 0, 0)), p1, 3, 0.32)
    b.ekle(serit(yol, lambda u: 0.03 * (1.0 - 0.8 * u), 0.55 if k % 2 == 0 else 0.4, random.random(), 0.0, 1.0,
                 a_fn=lambda u: 1.0 - 0.6 * u))
    for _ in range(2):
        j = random.randint(2, len(yol) - 3)
        dd = (yol[j + 1] - yol[j]).normalized() + Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))) * 0.8
        b.ekle(serit(md_yol(yol[j], yol[j] + dd.normalized() * 0.22, 2, 0.3), lambda u: 0.009 * (1 - 0.8 * u), 0.0, random.random(),
                     0.4, 1.0, a_fn=lambda u: 0.3))
b.kur("sert_bosalma", True)

# ---------------------------------------------------------------- 5) dünya izi: uçuşta geride kalan ince lif (1.2 m, -Y geriye)
iz = md_yol(Vector((0, 0, 0)), Vector((0, -1.2, 0)), 3, 0.12)
serit(iz, lambda u: 0.012 * (1.0 - 0.85 * u), 0.3, 0.0, 0.0, 1.0, a_fn=lambda u: 1.0 - u).kur("sert_iz", True)

# ---------------------------------------------------------------- 6) isabet: hedef gövdesinde kısa kıvrık yaylar (1.5 sn felç)
h = Y()
for k in range(4):
    a0 = k / 4 * math.tau
    pts = []
    for i in range(7):
        a = a0 + i * 0.35 + random.uniform(-0.15, 0.15)
        pts.append(Vector((math.cos(a) * 0.28, math.sin(a) * 0.22, (k - 1.5) * 0.25 + random.uniform(-0.08, 0.08))))
    h.ekle(serit(pts, lambda u: 0.014 * math.sin(math.pi * u) + 0.003, 0.45, random.random(), 0.0, 1.0))
h.kur("sert_isabet", True)

doku = {"yanik": lichtenberg(128, 51, kollar=6, boy=0.75, kalin=0.03, cekirdek=0.14, sapma=0.6)}
disa_aktar("raiton_hiraishin", doku)
if "--onizle" in sys.argv:
    onizle2("raiton_hiraishin", "J",
            yerlesim={"govde": (0, 0, 1), "sert_sarim": (0, 0, 1), "sert_akim": (1.5, 0, 1), "sert_bosalma": (3.0, 0, 1),
                      "sert_iz": (-1.5, 0.6, 1), "sert_isabet": (4.5, 0, 1)},
            acilar=[("yan", (1.5, 0, 9), (1.5, 0, 1), 6.0), ("capraz", (-3, -4, 3), (1.5, 0, 1), 5.0)],
            govdeler={"govde": ["C9DCEA", "577690", "1F2C3A"]})
