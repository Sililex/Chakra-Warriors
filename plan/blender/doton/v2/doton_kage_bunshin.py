# Doton: Kage Bunshin v2 (Doton rehberi kart 039, palet D): katmanlı sıkıştırılmış topraktan gölge klonu.
# Klonun bedeni oyundaki gerçek kopya iskeleti; üstündeki tabakalı toprak kaplaması gölgelendiricidir (doton_kage_bunshin.gd).
# Burada: yükselen tabakalı toprak sütunu (yumuşak, basamaklı tortu; kaya klonunun iri keskin eklemleri yok), ayak izinden yukarı
# çekilen ince tortu şeritleri (3), dağılırken yatay kırılıp üst üste yığılan kalın tabakalar (4 çeşit; dikdörtgen değil, kırık kenarlı).
# Çıkış: godot/data/fx_doton_kage_bunshin.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d33_40_yardim import *

basla(39)
ID = "doton_kage_bunshin"
toplam = 0

# ---------------------------------------------------------------- 1) sütun: taban 0.62, tepe 2.08; her 0.26 m'de bir tortu basamağı (dudak G=1)
random.seed(390)
KAT = 2.18 / 34 * 4   # satırlar basamakla hizalı (her basamak 4 satır)


def fn_k(u, w):
    z = -0.1 + 2.18 * u
    base = 0.62 - 0.12 * u - 0.38 * max(0.0, (u - 0.78) / 0.22) ** 1.5
    kat = (z % KAT) / KAT                       # basamak içindeki yer
    ki = int(z // KAT)
    dud = 0.045 * max(0.0, 1.0 - kat / 0.25)    # basamağın alt dudağı dışa taşar
    a = w * math.tau
    kay = 0.03 * math.sin(a + ki * 1.7) + 0.02 * math.sin(a * 3 + ki)   # katlar hafif kayık
    r = max(0.0, base + dud + kay)
    if u >= 0.999:
        r = 0.0
    g = 1.0 if kat < 0.12 else 0.0
    rr = max(0.0, min(1.0, (z + 0.1) / 0.3))
    return Vector((math.cos(a) * r, math.sin(a) * r, z)), rr, g, (ki * 0.13) % 1.0


y = halka_yuzey(fn_k, 34, 14)
yap_kur(y, "toprak_kolon", A=lambda i, p: 1.0 - 0.8 * max(0.0, min(1.0, p.z / 2.1)))
toplam += len(y.F) * 2 * 4

# ---------------------------------------------------------------- 2) tortu şeritleri: ayak çevresinden sarmal kalkan ince yassı şerit (0.07 x 1.9)
for v in range(3):
    random.seed(3910 + v)
    a0 = v / 3 * math.tau + random.uniform(-0.3, 0.3)
    N = 12
    s = Yap()
    sat = []
    for i in range(N + 1):
        u = i / N
        a = a0 + u * random.uniform(1.6, 2.2)
        r = 0.55 * (1 - u) + 0.28 * u
        c = Vector((math.cos(a) * r, math.sin(a) * r, u * 1.9))
        tg = Vector((-math.sin(a), math.cos(a), 0.4)).normalized()
        nn = Vector((math.cos(a), math.sin(a), 0))
        gen = 0.07 * (1 - 0.7 * u) + 0.01
        kal = 0.012
        sat.append([s.nokta(c - tg * gen + nn * kal, 0.6, 1.0 if i % 4 == 0 else 0.0, v / 3, (u, 0)),
                    s.nokta(c + tg * gen + nn * kal, 0.6, 1.0 if i % 4 == 0 else 0.0, v / 3, (u, 1)),
                    s.nokta(c + tg * gen - nn * kal, 0.3, 0.0, v / 3, (u, 1)),
                    s.nokta(c - tg * gen - nn * kal, 0.3, 0.0, v / 3, (u, 0))])
    for i in range(N):
        for j in range(4):
            s.F.append((sat[i][j], sat[i][(j + 1) % 4], sat[i + 1][(j + 1) % 4], sat[i + 1][j]))
    yap_kur(s, "tortu_serit%d" % v, A=lambda i, p: 1.0 - 0.9 * min(1.0, p.z / 1.9))
    toplam += len(s.F) * 2 * 4

# ---------------------------------------------------------------- 3) yığın tabakaları: ~0.9-1.3 x 0.7-1.0 x 0.18-0.26, kırık kenarlı, üst yüzü düz, pahlı
for v in range(4):
    random.seed(3920 + v)
    w = random.uniform(0.9, 1.3) * (1 - v * 0.12)
    dd = random.uniform(0.7, 1.0) * (1 - v * 0.1)
    th = random.uniform(0.18, 0.26)
    pts = []
    n = 7
    for i in range(n):
        a = i / n * math.tau + random.uniform(-0.2, 0.2)
        k = random.uniform(0.82, 1.08)
        x, yy = math.cos(a) * w * 0.5 * k, math.sin(a) * dd * 0.5 * k
        pts.append(Vector((x, yy, 0.0 + random.uniform(-0.02, 0.0))))
        pts.append(Vector((x * random.uniform(0.9, 1.0), yy * random.uniform(0.9, 1.0), th + random.uniform(-0.03, 0.02))))
    toplam += ucgen_say(kaya("tas_tabaka%d" % v, pts, pah=0.035, keskin=40.0, kok_z=0.0, kok_bant=0.06, evre=v * 0.2))

print("TOPLAM UCGEN (yaklasik)", toplam)
disa_aktar(ID)
if "--onizle" in sys.argv:
    yer = {"tortu_serit0": (2.0, 0, 0), "tortu_serit1": (2.0, 0, 0), "tortu_serit2": (2.0, 0, 0),
           "tas_tabaka0": (4.0, 0, 0.0), "tas_tabaka1": ((4.1, 0.05, 0.22), (0, 0, 0.6)), "tas_tabaka2": ((3.95, -0.05, 0.44), (0, 0, 1.4)),
           "tas_tabaka3": ((4.05, 0.0, 0.64), (0, 0, 2.2))}
    onizle_isikli(ID, "D", yer, [("on", (2, -8, 1.3), (2, 0, 0.9), 6.5), ("yan", (9, 0, 1.3), (2, 0, 0.9), 6.5),
                                 ("ust", (2, -0.1, 8), (2, 0, 0), 6.5), ("omuz", (3.5, -6, 2.6), (2, 0, 0.8), -30)])
