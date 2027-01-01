# Gudōkasa v2 (Katon rehberi kart 28, 2026-12-22): merkez sapından radyal açılan siyah şemsiye (arayış küresi kalkanı). Palet O.
# Ortak eksen: +Z = şemsiyenin tepesi (korunan tarafın tersi, düşmana bakar), sap -Z (yapanın eline). Oyunda düğüm X'te 90° döner.
#   kasa  : kavisli siper, 12 ince kaburga (kenardan açılır), kaburgalar arası kenar hafif kavisli içeri. R = merkezden kenara (0..1),
#           G = açı (0..1, çöküntünün yalnız komşu iki kaburgaya akması için), B = kaburga üstü 1 (dar kenar ışığı)
#   kure  : açılmadan önceki küre (aynı siyah yüzey), sap : ince sap, dalga : kapanışta öne giden silme halkası, pul : silinen madde pulları
# Çıkış: godot/data/fx_gudokasa.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(28)
RK = 2.4
NR, NA = 9, 96
NK = 12

k = Yap()
merkez = k.nokta(Vector((0, 0, 0.5)), 0.0, 0.0, 0.0, (0, 0))
hal = []
for i in range(1, NR + 1):
    u = i / NR
    hk = []
    for j in range(NA):
        a = j / NA * math.tau
        fk = (a / math.tau * NK) % 1.0
        kab = math.exp(-((min(fk, 1 - fk)) / 0.035) ** 2)             # kaburga yakınlığı
        ic = math.sin(fk * math.pi)                                     # kaburgalar arası
        rr = RK * u * (1.0 - 0.07 * ic * u ** 3)                        # kaburga arası kenar içeri kavis (yelpaze kumaşı)
        z = 0.5 * (1.0 - u * u) - 0.06 * ic * u ** 2 + 0.05 * kab * u   # kavisli siper; kaburga sırtı hafif kabarık
        hk.append(k.nokta(Vector((math.cos(a) * rr, math.sin(a) * rr, z)), u, j / NA, kab, (u, j / NA)))
    hal.append(hk)
for j in range(NA):
    k.F.append((merkez, hal[0][j], hal[0][(j + 1) % NA]))
for i in range(NR - 1):
    for j in range(NA):
        k.F.append((hal[i][j], hal[i + 1][j], hal[i + 1][(j + 1) % NA], hal[i][(j + 1) % NA]))
# alt yüz (mat; ayrı katman: kalınlık, kamera arkaya geçince de siperin kalınlığı korunur)
alt0 = len(k.V)
merkez2 = k.nokta(Vector((0, 0, 0.42)), 0.0, 0.0, 0.0, (0, 0))
hal2 = []
for i in range(1, NR + 1):
    hk = []
    for j in range(NA):
        v = k.V[hal[i - 1][j]]
        u = i / NR
        hk.append(k.nokta(v - Vector((0, 0, 0.08 * (1 - u) + 0.02)), u, j / NA, -0.5, (u, j / NA)))
    hal2.append(hk)
for j in range(NA):
    k.F.append((merkez2, hal2[0][(j + 1) % NA], hal2[0][j]))
for i in range(NR - 1):
    for j in range(NA):
        k.F.append((hal2[i][j], hal2[i][(j + 1) % NA], hal2[i + 1][(j + 1) % NA], hal2[i + 1][j]))
for j in range(NA):   # keskin kenar şeridi (iki yüzü bağlar)
    k.F.append((hal[-1][j], hal2[-1][j], hal2[-1][(j + 1) % NA], hal[-1][(j + 1) % NA]))
k.kur("kasa")

# küre (yarıçap 1): R = arka 0 → tepe 1
y = Yap()
n, m = 14, 22
hal = []
for i in range(1, n):
    th = i / n * math.pi
    hal.append([y.nokta(Vector((math.sin(th) * math.cos(a), math.sin(th) * math.sin(a), math.cos(th))), (math.cos(th) + 1) * 0.5, 0.0, 0.3, (i / n, j / m))
                for j, a in enumerate(j / m * math.tau for j in range(m))])
ust = y.nokta(Vector((0, 0, 1)), 1.0, 0.0, 0.3, (0, 0)); alt = y.nokta(Vector((0, 0, -1)), 0.0, 0.0, 0.3, (1, 0))
for j in range(m):
    y.F.append((ust, hal[0][j], hal[0][(j + 1) % m])); y.F.append((alt, hal[-1][(j + 1) % m], hal[-1][j]))
for i in range(len(hal) - 1):
    for j in range(m):
        y.F.append((hal[i][j], hal[i + 1][j], hal[i + 1][(j + 1) % m], hal[i][(j + 1) % m]))
y.kur("kure")

sp = Yap()
sp.ekle(tup([Vector((0, 0, 0.45 - 1.25 * u)) for u in (i / 6 for i in range(7))], lambda u: (0.05 - 0.015 * u, 0.05 - 0.015 * u), m=8, bas=1.0, ton=0.4))
sp.kur("sap")

dl = Yap()
pts = [Vector((math.cos(i / 40 * math.tau), math.sin(i / 40 * math.tau), 0)) for i in range(41)]
dl.ekle(tup(pts, lambda u: (0.09, 0.035), m=5, bas=1.0, ton=0.6, kapa_bas=False))
dl.kur("dalga")

pl = Yap()
for i in range(12):
    c = Vector((random.uniform(-0.5, 0.5), random.uniform(-0.5, 0.5), random.uniform(-0.5, 0.5)))
    s = random.uniform(0.05, 0.1)
    b0 = random.uniform(0, math.tau)
    v = [c + Vector((math.cos(b0 + q * 2.3) * s, math.sin(b0 + q * 2.3) * s, (q - 1) * s * 0.3)) for q in range(3)]
    ids = [pl.nokta(p, 0.0, random.random(), 0.9 if q == 0 else 0.3, (0, 0)) for q, p in enumerate(v)]
    pl.F.append(tuple(ids)); pl.F.append(tuple(reversed(ids)))
pl.kur("pul")

disa_aktar("gudokasa")
if "--onizle" in sys.argv:
    onizle("gudokasa", "O", yerlesim={"kure": (5, 0, 0), "dalga": (5, -3, 0), "pul": (-5, 0, 0)},
           acilar=[("yan", (0, -12, 0.2), (0, 0, 0.0), 8.0), ("capraz", (6, -6, 6), (0, 0, 0), 9.0)])
