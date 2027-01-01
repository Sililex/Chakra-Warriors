# Uzusenpūhi no Jutsu v2 (Katon rehberi kart 26, 2026-12-22): duran ateş perdesini yumruğun öne sürdüğü fırtına. Palet F.
#   perde_yari : perdenin bir yarısı (X 0..3.7, boy ~3.6); oyunda ikinci yarı aynalanır. Yumrukta iki yarı dış kenarından öne döner:
#                ortada çukur açılır, kenarlar öne kıvrılır (koni ağzı)
#   firtina    : 17 m'lik geniş koni (yarım açı ~24°); dış kenarlar iki kılavuz eğriyle (sol / sağ) öne-içe kıvrılır, arası katmanlı alev
#   serit      : uçta çözülen sarmal şeritler (yere yatık)
#   basinc     : yumruktaki keskin hava darbesi (ince halka + hız çizgileri; gri-beyaz)
# Eksen: +Y ileri (Godot -Z), +Z yukarı. Çıkış: godot/data/fx_uzusenpuhi_no_jutsu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(26)

# ---------------------------------------------------------------- perde yarısı: yerden yükselen dik diller + taban bandı
p = Yap()
for k in range(9):
    x0 = 0.15 + k * 0.42 + random.uniform(-0.08, 0.08)
    boy = 3.6 * (1.0 - 0.28 * (k / 8) ** 2) * random.uniform(0.85, 1.05)
    ev = random.random()
    pts = [Vector((x0 + 0.18 * math.sin(u * 5 + ev * 6) * u, 0.1 * math.sin(u * 4 + ev * 3), boy * u)) for u in (i / 9 for i in range(10))]
    gen = random.uniform(0.26, 0.34)
    p.ekle(tup(pts, lambda u, gen=gen: (gen * (1 - u) ** 0.8 + 0.01, gen * 0.55 * (1 - u) ** 0.8 + 0.01), m=6, bas=1.0, ton=0.66 - 0.04 * (k % 3), evre=ev, dondur=0.5))
taban = [Vector((0.02 + 3.7 * i / 12, 0.0, 0.2 + 0.06 * math.sin(i * 1.9))) for i in range(13)]
p.ekle(tup(taban, lambda u: (0.3, 0.22), m=6, bas=1.0, ton=0.72, evre=0.2, kapa_bas=False))
p.kur("perde_yari")

# ---------------------------------------------------------------- fırtına konisi
f = Yap()
L = 17.0
YA = math.radians(24.0)
def kenar(s, u):
    """kılavuz eğri: s = -1 sol, +1 sağ; u 0..1 (kök → uç); öne-içe kıvrılır, yukarı kalkar"""
    yy = L * u
    gen = math.tan(YA) * yy * (1.0 - 0.18 * u ** 3) + 0.6
    return Vector((s * gen, yy, 1.4 + 1.2 * u + 0.8 * math.sin(u * math.pi) * 0.5))
for s in (-1, 1):   # iki kılavuz kenar: kalın, öne kıvrılan dudak
    pts = [kenar(s, i / 15) + Vector((0, 0, 0.3 * math.sin(i * 0.9))) for i in range(16)]
    f.ekle(tup(pts, lambda u: (0.45 + 1.0 * u ** 0.8, 0.35 + 0.5 * u), m=8, bas=0.8, ton=0.5, evre=0.3 * (s + 1), dondur=2.5))
    for k in range(5):   # dudaktan öne-içe kıvrılan diller
        u0 = 0.25 + k * 0.15
        o = kenar(s, u0)
        yol = egri(o, Vector((-s * 0.5, 0.55, 0.7)).normalized(), random.uniform(1.2, 2.2), 0.0, n=6, dalga=0.5, evre=random.random())
        yol = [q + Vector((0, (i / 5) ** 2 * 1.2, 0)) for i, q in enumerate(yol)]
        f.ekle(tup(yol, lambda u: (0.35 * (1 - u) + 0.02, 0.25 * (1 - u) + 0.02), m=5, bas=0.7, ton=0.45))
for k in range(7):   # iç katmanlar: kökten açılan geniş alev tüpleri (yelpaze değil, birbirine karışan koni dolgusu)
    s = (k - 3) / 3.0 * 0.82
    ev = random.random()
    pts = []
    for i in range(12):
        u = i / 11
        e = kenar(1, u)
        pts.append(Vector((e.x * s + 0.4 * math.sin(u * 6 + ev * 5), e.y, e.z * (0.75 + 0.25 * math.cos(s * 2)) - 0.3 + 0.35 * math.sin(u * 5 + k))))
    f.ekle(tup(pts, lambda u: (0.8 + 2.7 * u, 0.55 + 1.0 * u), m=7, bas=0.8, ton=0.68 - 0.06 * abs(k - 3), evre=ev, dondur=3.2))
f.kur("firtina")

# ---------------------------------------------------------------- uçta çözülen sarmal şeritler (3 adet, yarıçap azalarak yere iner)
sr = Yap()
for k in range(3):
    ev = random.random()
    pts = []
    for i in range(22):
        u = i / 21
        a = u * math.tau * 1.6 + k * 2.1
        rr = 1.4 * (1 - u) + 0.2
        pts.append(Vector(((k - 1) * 1.6 + math.cos(a) * rr * 0.6, u * 4.0, 1.6 * (1 - u) ** 1.4 + math.sin(a) * rr * 0.5 * (1 - u) + 0.15)))
    sr.ekle(tup(pts, lambda u: (0.32 * (1 - u) + 0.02, 0.08 * (1 - u) + 0.01), m=5, bas=1.0, ton=0.5, evre=ev, dondur=1.0))
sr.kur("serit")

# ---------------------------------------------------------------- yumruk hava darbesi: ince halka + hız çizgileri (+Y ileri)
b = Yap()
for k in range(2):
    rr = 0.35 + 0.3 * k
    pts = [Vector((math.cos(i / 24 * math.tau) * rr, 0.25 * k, math.sin(i / 24 * math.tau) * rr)) for i in range(25)]
    b.ekle(tup(pts, lambda u, k=k: (0.035 - 0.01 * k, 0.035 - 0.01 * k), m=4, bas=1.0, ton=0.85, kapa_bas=False))
for k in range(7):
    a = k / 7 * math.tau + 0.3
    o = Vector((math.cos(a) * 0.5, 0.1, math.sin(a) * 0.5))
    pts = [o + Vector((math.cos(a) * 0.12 * u, 1.6 * u, math.sin(a) * 0.12 * u)) for u in (i / 4 for i in range(5))]
    b.ekle(tup(pts, lambda u: (0.025 * (1 - u) + 0.004, 0.025 * (1 - u) + 0.004), m=4, bas=1.0, ton=0.8))
b.kur("basinc")

# ---------------------------------------------------------------- zemin izi: koni yönünde yatık, kıvrık kavruk çizgiler
S = 192
px = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S * 2 - 1        # z: koni ekseni (-1 kök, +1 uç)
        gen = 0.25 + 0.65 * (z + 1) * 0.5
        n2 = noise.noise(Vector((x * 4, z * 9, 0.5)))
        cizgi = math.sin((x / gen) * 9 + n2 * 2.5 + z * 3)
        i = (yy_ * S + xx) * 4
        if abs(x) < gen * (0.95 + 0.08 * n2) and abs(z) < 0.95:
            if cizgi > 0.35:
                px[i:i + 4] = [0.06, 0.04, 0.03, 0.9]
            elif cizgi > -0.2:
                px[i:i + 4] = [0.17, 0.11, 0.07, 0.55]
disa_aktar("uzusenpuhi_no_jutsu", {"iz": (S, px)})
if "--onizle" in sys.argv:
    onizle("uzusenpuhi_no_jutsu", "F", yerlesim={"perde_yari": (0, -3, 0), "serit": (0, 17, 0), "basinc": (-6, -3, 1)},
           renkler={"basinc": "O"},
           acilar=[("ust", (0, 8, 30), (0, 8.01, 0), 36.0), ("capraz", (-14, -9, 9), (0, 6, 1.5), 20.0)])
