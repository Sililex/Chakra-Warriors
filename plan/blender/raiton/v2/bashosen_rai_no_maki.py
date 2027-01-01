# Bashōsen: Rai no Maki v2 (Raiton rehberi kart 059, palet G): yelpazeden ileri açılan elektrik tarlası.
# Savur: yelpaze yayı boyunca (100°, 0.9 m) sırayla yüklenen yedi dış diş (R yay boyunca → dişler sırayla yanar).
# Tarla (22 × 22 m, +Y ileri): arkada (atana yakın) dar başlayıp ileri yelpaze gibi açılan altı yere yatık damar; komşu damarlar arası
# ince teller (ara boşlukları bağlar). R = ileri konum (savuruştan ileri akar), A = sönme sırası.
# Düğüm: her gerçek darbe noktasında yerden kalkan kısa dikey yaylar + yerde kısa kökler. Çıkış: godot/data/fx_bashosen_rai_no_maki.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r51_60_yardim import *

basla(59)
UP = Vector((0, 0, 1))

sv = Y()
for k in range(7):
    a = math.radians(-50 + k * 100 / 6)
    b = Vector((math.sin(a), math.cos(a), 0))
    p0 = b * 0.55
    p1 = b * random.uniform(0.95, 1.15) + Vector((0, 0, random.uniform(-0.08, 0.08)))
    r = k / 6
    sv.ekle(serit(md_yol(p0, p1, 2, 0.3), lambda u: 0.022 * (1 - 0.6 * u), 0.6, k / 7, r * 0.8, r * 0.8 + 0.2))
yay = [Vector((math.sin(math.radians(-50 + i * 5)), math.cos(math.radians(-50 + i * 5)), 0)) * 0.55 for i in range(21)]
sv.ekle(serit(yay, lambda u: 0.015, 0.3, 0.5, 0.0, 1.0, ref=UP))
sv.kur("sert_savur", True)

# tarla
N = 6
dm = []
for k in range(N):
    f = k / (N - 1) * 2 - 1
    pts = []
    for i in range(12):
        u = i / 11
        x = f * (2.5 + 7.5 * u) + random.uniform(-0.6, 0.6) * (0.3 + u)
        y = -11 + 22 * u
        pts.append(Vector((x, y, 0.03)))
    dm.append(pts)
tr = Y()
for k, pts in enumerate(dm):
    yol = []
    for a_, b_ in zip(pts[:-1], pts[1:]):
        p = md_yol(a_, b_, 2, 0.18, dik=UP)
        yol += p if not yol else p[1:]
    for p in yol:
        p.z = 0.03
    yy = serit(yol, lambda u: 0.06 * (1 - 0.4 * u), 0.8, k / N, 0.0, 1.0, a_fn=lambda u: 0.8, kat=2, oran0=0.4)
    yy.R = [(v.y + 11) / 22 for v in yy.V]
    tr.ekle(yy)
for k in range(N - 1):
    for i in range(1, 11, 2):
        p0 = dm[k][i]; p1 = dm[k + 1][min(11, i + random.choice((0, 1)))]
        yol = md_yol(p0, p1, 3, 0.2, dik=UP)
        for p in yol:
            p.z = 0.03
        yy = serit(yol, lambda u: 0.022, 0.2, random.random(), 0.0, 1.0, a_fn=lambda u, rv=random.random(): 0.3 + 0.2 * rv, kat=2, oran0=0.4)
        yy.R = [(v.y + 11) / 22 for v in yy.V]
        tr.ekle(yy)
tr.kur("sert_tarla", True)

dg = Y()
for k in range(5):
    a = k / 5 * math.tau + random.uniform(-0.3, 0.3)
    top = Vector((math.cos(a) * 0.4, math.sin(a) * 0.4, random.uniform(1.0, 1.6)))
    dg.ekle(serit(md_yol(Vector((0, 0, 0)), top, 3, 0.3), lambda u: 0.035 * (1 - 0.7 * u), 0.6, random.random(), 0.0, 1.0, a_fn=lambda u: 1 - 0.5 * u))
for k in range(5):
    a = k / 5 * math.tau + 0.6
    yol = md_yol(Vector((0, 0, 0.03)), Vector((math.cos(a), math.sin(a), 0.0)) * random.uniform(0.8, 1.3), 2, 0.25, dik=UP)
    for p in yol:
        p.z = 0.03
    dg.ekle(serit(yol, lambda u: 0.03 * (1 - 0.7 * u), 0.45, random.random(), 0.0, 1.0, a_fn=lambda u: 0.6, kat=2, oran0=0.4))
dg.kur("sert_dugum", True)

doku = {"yanik": lichtenberg(128, 59, kollar=7, boy=0.85, kalin=0.03, cekirdek=0.13, sapma=0.55)}
disa_aktar("bashosen_rai_no_maki", doku)
if "--onizle" in sys.argv:
    onizle2("bashosen_rai_no_maki", "G", yerlesim={"sert_savur": (-14, -10, 1), "sert_dugum": (-14, 4, 0)},
            acilar=[("ust", (-3, 0, 40), (-3, 0, 0), 32.0), ("capraz", (-20, -22, 10), (-4, 0, 0), 26.0)])
