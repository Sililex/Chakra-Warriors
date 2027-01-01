# Gudōdama v2 (Katon rehberi kart 24, 2026-12-22): pürüzsüz siyah kürelerden uzayan, şekil değiştiren uçlar. Palet O (arayış küresi).
# Köz / turuncu alev YOK. Kesintisiz eğrisel yüzey, dar kenar ışığı (oyunda kendi gölgelendiricisi). Ortak topoloji: küre, mızrak ucu
# ve düz uç aynı köşe dizisinden gölgelendiricide uzar (R = arka 0 → ön 1). Asa (şakujō) ayrı. Kısa ışık kesen iz, içe kapanan ince halka.
# Çıkış: godot/data/fx_gudodama.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(24)


def kure(ad, R=1.0, m=24, n=16):
    """UV küre (+Y ön). R kanalı: arka 0 → ön 1 (gölgelendiricide öne uzama), G: evre, B: 0.5"""
    y = Yap()
    hal = []
    for i in range(1, n):
        th = i / n * math.pi                      # 0 ön (+Y) … π arka
        hk = []
        for j in range(m):
            a = j / m * math.tau
            p = Vector((math.sin(th) * math.cos(a) * R, math.cos(th) * R, math.sin(th) * math.sin(a) * R))
            hk.append(y.nokta(p, (math.cos(th) + 1) * 0.5, 0.3, 0.5, (i / n, j / m)))
        hal.append(hk)
    on = y.nokta(Vector((0, R, 0)), 1.0, 0.3, 0.5, (0, 0.5))
    ar = y.nokta(Vector((0, -R, 0)), 0.0, 0.3, 0.5, (1, 0.5))
    for j in range(m):
        y.F.append((on, hal[0][j], hal[0][(j + 1) % m]))
        y.F.append((ar, hal[-1][(j + 1) % m], hal[-1][j]))
    for i in range(len(hal) - 1):
        for j in range(m):
            y.F.append((hal[i][j], hal[i + 1][j], hal[i + 1][(j + 1) % m], hal[i][(j + 1) % m]))
    return y


kure("kure", 1.0).kur("kure")

# ---------------------------------------------------------------- asa (şakujō): +Y ön; ince sap + ucunda halka başlık + iki küçük halka
a = Yap()
a.ekle(tup([Vector((0, -1.1 + 2.0 * u, 0)) for u in (i / 7 for i in range(8))], lambda u: (0.045, 0.045), m=8, bas=1.0, ton=0.5, evre=0.1))
bas = []
for i in range(27):
    t = i / 26 * math.tau
    bas.append(Vector((math.sin(t) * 0.24, 1.15 + (1 - math.cos(t)) * 0.3 * 0.5 + 0.02, 0)) + Vector((0, 0, 0)))
# başlık: sapın ucunda dikey damla halka (sivri tepe)
bas = [Vector((math.sin(t) * 0.22 * (1 - 0.35 * math.cos(t) ** 8), 0.9 + 0.32 * (1 - math.cos(t)), 0)) for t in (i / 32 * math.tau for i in range(33))]
a.ekle(tup(bas, lambda u: (0.035, 0.035), m=6, bas=1.0, ton=0.6, evre=0.2, kapa_bas=False))
for sx in (-1, 1):   # başlıktaki iki küçük halka
    hk = [Vector((sx * 0.22 + math.cos(t) * 0.07 * sx, 1.1 + math.sin(t) * 0.07, 0.0)) for t in (i / 16 * math.tau for i in range(17))]
    a.ekle(tup(hk, lambda u: (0.018, 0.018), m=5, bas=1.0, ton=0.6, evre=0.3, kapa_bas=False))
a.ekle(tup([Vector((0, 1.24 + 0.2 * u, 0)) for u in (i / 4 for i in range(5))], lambda u: (0.05 * (1 - u) + 0.006, 0.05 * (1 - u) + 0.006), m=6, ton=0.7))
a.kur("asa")

# ---------------------------------------------------------------- kısa iz: arkaya incelen, hafif kıvrık şerit (ışığı keser) — -Y arka
iz = Yap()
for k in range(2):
    ev = random.random()
    pts = [Vector((0.08 * math.sin(u * 5 + ev * 6) * u, -1.6 * u, 0.06 * math.cos(u * 4 + ev * 3) * u)) for u in (i / 9 for i in range(10))]
    iz.ekle(tup(pts, lambda u, k=k: ((0.5 - 0.1 * k) * (1 - u) ** 1.3 + 0.01, (0.5 - 0.1 * k) * (1 - u) ** 1.3 + 0.01), m=8, bas=0.75, ton=0.5, evre=ev, kapa_bas=False))
iz.kur("iz")

# ---------------------------------------------------------------- ince halka (yarıçap 1, XZ düzleminde; Godot'ta yatay)
h = Yap()
hk = [Vector((math.cos(t), 0, math.sin(t) * 0.0)) for t in ()]
pts = [Vector((math.cos(i / 48 * math.tau), math.sin(i / 48 * math.tau), 0)) for i in range(49)]
h.ekle(tup(pts, lambda u: (0.035, 0.035), m=5, bas=1.0, ton=0.8, kapa_bas=False))
h.kur("halka")

# ---------------------------------------------------------------- silinen maddenin pulları (keskin, gri-beyaz kenarlı ince levhalar)
pl = Yap()
for i in range(10):
    c = Vector((random.uniform(-0.5, 0.5), random.uniform(-0.5, 0.5), random.uniform(-0.5, 0.5)))
    s = random.uniform(0.05, 0.1)
    b0 = random.uniform(0, math.tau)
    v = [c + Vector((math.cos(b0 + k * 2.3) * s, math.sin(b0 + k * 2.3) * s, (k - 1) * s * 0.3)) for k in range(3)]
    ids = [pl.nokta(p, 0.0, random.random(), 0.9 if k == 0 else 0.3, (0, 0)) for k, p in enumerate(v)]
    pl.F.append(tuple(ids))
    pl.F.append(tuple(reversed(ids)))
pl.kur("pul")

disa_aktar("gudodama")
if "--onizle" in sys.argv:
    onizle("gudodama", "O", yerlesim={"kure": (-2.5, 0, 0), "asa": (0, 0, 0), "iz": (2.5, 0, 0), "halka": (5, 0, 0), "pul": (5, 0, -2)},
           acilar=[("yan", (1.5, -9, 1), (1.5, 0, 0), 9.0), ("ust", (1.5, 0, 9), (1.5, 0.01, 0), 9.0)])
