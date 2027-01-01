# Genjutsu: Rinka v2 (Katon rehberi kart 30, palet I): hedefin çevresinde yanlış perspektifle salınan hayalî ateşler.
# Alev uçları TERS: kök yukarıda, uç aşağı akar. Aynı halka Godot'ta iki kez çizilir (dolgu + yarım faz kaymış ayrık kontur).
# Göz hizasında kısa çift görüntü (cift). Gerçek yanık / ışık YOK (yanılsama). Çıkış: godot/data/fx_genjutsu_rinka.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(30)

# ---------------------------------------------------------------- 1) ters alev halkası (yarıçap ~1.3 m, kök 1.7-2.3 m'de, uç aşağı 0.3-0.9 m'ye)
h = Yap()
N = 9
for k in range(N):
    a = k / N * math.tau + random.uniform(-0.15, 0.15)
    r0 = 1.3 + random.uniform(-0.12, 0.12)
    z0 = random.uniform(1.75, 2.3)
    z1 = random.uniform(0.25, 0.85)
    ev = random.random()
    pts = []
    for i in range(9):
        u = i / 8
        # yukarıda dışa taşan geniş kök, aşağı inerken içe kıvrılıp yana savrulan uç (S kıvrım)
        rr = r0 + 0.25 * math.sin(u * math.pi) - 0.35 * u ** 2
        aa = a + 0.22 * math.sin(u * 4.5 + ev * 6) * u
        pts.append(Vector((math.cos(aa) * rr, math.sin(aa) * rr, z0 + (z1 - z0) * u ** 0.85)))
    kal = random.uniform(0.2, 0.28)
    h.ekle(tup(pts, lambda u, kal=kal: (kal * (1 - u) ** 0.75 + 0.01, kal * (1 - u) ** 0.75 + 0.01), m=7, bas=0.55, ton=random.uniform(0.55, 0.75), evre=ev, dondur=1.2))
    if k % 2 == 0:   # yan ters dil: kökün yanından çıkan daha kısa ikinci uç
        y2 = [p + Vector((0, 0, 0)) for p in pts[2:7]]
        y2 = [Vector((p.x * (1 + 0.12 * i), p.y * (1 + 0.12 * i), p.z + 0.1)) for i, p in enumerate(y2)]
        h.ekle(tup(y2, lambda u: (0.12 * (1 - u) + 0.008, 0.12 * (1 - u) + 0.008), m=5, bas=0.6, ton=0.45, evre=ev + 0.4))
# halkayı bağlayan üst taç bandı (kökler aynı yanılsamadan doğar)
cember = [Vector((math.cos(i / 30 * math.tau) * 1.32, math.sin(i / 30 * math.tau) * 1.32, 2.05 + 0.08 * math.sin(i / 30 * math.tau * 3))) for i in range(31)]
h.ekle(tup(cember, lambda u: (0.11, 0.11), m=5, bas=0.7, ton=0.5, kapa_bas=False))
h.kur("halka")

# ---------------------------------------------------------------- 2) göz hizasında çift görüntü: iki ince, yatay, uçları aşağı kıvrık badem
c = Yap()
for s in (-1, 1):
    pts = [Vector((s * (0.03 + 0.2 * u), 0.0, 0.04 * math.sin(u * math.pi) - 0.05 * u ** 2)) for u in [i / 7 for i in range(8)]]
    c.ekle(tup(pts, lambda u: (0.035 * (1 - u) ** 0.6 + 0.004, 0.035 * (1 - u) ** 0.6 + 0.004), m=5, bas=0.5, ton=0.8))
c.kur("cift")

disa_aktar("genjutsu_rinka")
if "--onizle" in sys.argv:
    onizle("genjutsu_rinka", "I", yerlesim={"cift": (4, 0, 1.5)},
           acilar=[("yan", (0, -9, 1.6), (1.0, 0, 1.3), 7.5), ("ust", (0, -2, 9), (0.5, 0, 1), 6.5)])
