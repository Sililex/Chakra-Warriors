# Raitoningu Sutorēto v2 (Raiton rehberi kart 060, palet A): mod içinde koşudan tam hız düz yumruk.
# Beden: gövde çevresinde eklemleri izleyen kısa dikey yaylar (omuz / sırt, yüzün önü açık: ön yay yok). Kol: ön kol boyunca
# (+Y dirsekten yumruğa 0.34 m) sarılan kısa yaylar. Adım: koşu yolunda iki paralel yere yatık adım izi (1 m, +Y; oyunda boyca uzar).
# Hız: arkadan yumruk boğumlarına (orijin) yığılan düz hız çizgileri (R arkada 0 → boğumda 1). Basınç: yumruğun önünde kırık kısa halka +
# ileri üç kısa çatal. Çıkış: godot/data/fx_raiton_sutoreeto.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r51_60_yardim import *

basla(60)
UP = Vector((0, 0, 1))

gv = Y()
for k in range(6):
    a = math.radians(70 + k * 44)   # önü (+Y, 90°) açık bırak: 70..290 arası arka yarım + yanlar
    if abs(math.degrees(a) % 360 - 90) < 35:
        continue
    r = 0.3
    pts = []
    for i in range(8):
        z = 0.75 + i * 0.12
        aa = a + random.uniform(-0.25, 0.25)
        pts.append(Vector((math.cos(aa) * (r + random.uniform(-0.04, 0.06)), math.sin(aa) * (r + random.uniform(-0.04, 0.06)), z)))
    gv.ekle(serit(pts, lambda u: 0.022 * math.sin(math.pi * u) + 0.004, 0.55, k / 6, 0.0, 1.0))
for s in (-1, 1):   # omuz yayları
    pts = [Vector((s * (0.12 + i * 0.05), random.uniform(-0.06, 0.06), 1.45 + 0.08 * math.sin(i * 1.3))) for i in range(7)]
    gv.ekle(serit(pts, lambda u: 0.02 * math.sin(math.pi * u) + 0.004, 0.45, random.random(), 0.0, 1.0))
gv.kur("sert_govde", True)

kl = Y()
for k in range(3):
    pts = []
    a = k / 3 * math.tau
    for i in range(9):
        a += random.uniform(0.6, 1.2)
        pts.append(Vector((math.cos(a) * 0.06, -0.02 + i * 0.045, math.sin(a) * 0.06)))
    kl.ekle(serit(pts, lambda u: 0.01 * (0.4 + 0.6 * math.sin(math.pi * u)), 0.45, k / 3, 0.0, 1.0, ref=Vector((0, 1, 0))))
kl.kur("sert_kol", True)

ad = Y()
for s in (-1, 1):
    yol = md_yol(Vector((s * 0.15, 0, 0.03)), Vector((s * 0.15, 1.0, 0.03)), 3, 0.08, dik=UP)
    for p in yol:
        p.z = 0.03
    ad.ekle(serit(yol, lambda u: 0.04 * (0.4 + 0.6 * u), 0.6, 0.5 * (s + 1), 0.0, 1.0, a_fn=lambda u: 0.4 + 0.6 * u, kat=2, oran0=0.4, ref=UP))
ad.kur("sert_adim", True)

hz = Y()
for k in range(9):
    a = random.uniform(0, math.tau); rr = random.uniform(0.1, 0.3)
    p0 = Vector((math.cos(a) * rr, -random.uniform(0.8, 1.6), math.sin(a) * rr))
    p1 = Vector((math.cos(a) * 0.04, -0.02, math.sin(a) * 0.04))
    hz.ekle(serit([p0, p0.lerp(p1, 0.5), p1], lambda u: 0.005 + 0.012 * u, 0.3, random.random(), 0.0, 1.0, ref=Vector((0, 1, 0))))
hz.kur("sert_hiz", True)

bs = Y()
for k in range(8):
    a0 = k / 8 * math.tau + random.uniform(0, 0.2)
    pts = [Vector((math.cos(a0 + i * 0.12) * 0.42, 0.25, math.sin(a0 + i * 0.12) * 0.42)) for i in range(5)]
    bs.ekle(serit(pts, lambda u: 0.02, 0.6, k / 8, 0.0, 0.3, ref=Vector((0, 1, 0))))
for k in range(3):
    a = k / 3 * math.tau + 0.5
    p1 = Vector((math.cos(a) * 0.35, random.uniform(2.0, 2.8), math.sin(a) * 0.35))
    yol = md_yol(Vector((0, 0.1, 0)), p1, 3, 0.18)
    bs.ekle(serit(yol, lambda u: 0.04 * (1 - 0.8 * u), 0.8, random.random(), 0.1, 1.0, a_fn=lambda u: 1 - 0.5 * u))
bs.kur("sert_basinc", True)

doku = {"iz": lichtenberg(128, 60, kollar=2, boy=0.95, kalin=0.04, cekirdek=0.1, uzun=0.35, sapma=0.25)}
disa_aktar("raiton_sutoreeto", doku)
if "--onizle" in sys.argv:
    onizle2("raiton_sutoreeto", "A", yerlesim={"sert_kol": (1.2, 0, 1.2), "sert_adim": (2.5, -0.5, 0), "sert_hiz": (4, 0, 1.2), "sert_basinc": (4, 0, 1.2)},
            acilar=[("yan", (2, -7, 1.3), (2, 0, 1.0), 6.0), ("capraz", (-2, -3, 2.5), (2, 0, 1.0), 6.0)])
