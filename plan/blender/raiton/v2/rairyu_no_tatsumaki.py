# Rairyū no Tatsumaki v2 (Raiton rehberi kart 086, palet D): döne döne hortuma açılan yıldırım ejderi.
# Parçalar: ejder başı (kapalı koyu form: sivri kaşlar, açık çene, geriye boynuzlar; +Y burun) + baş damarı (kaş, çene, yele telleri),
# boyun / gövde halkası (omur: koyu omur + sırt dikeni, +Y boyunca 0.8 m) + omur damarı, hortum (aşağıda dar huni → yukarı geniş,
# 6 sarmal tel + dış yele telleri, 10 m), temas kolu (birim boy), sarmal iz dokusu.
# Çıkış: godot/data/fx_rairyu_no_tatsumaki.bin
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
from r81_90_yardim import *

basla(86)
rnd = random.Random(86)


def renk_bas(p, n):
    sirt = 0.85 if n.z > 0.5 else 0.3
    return (1.0 if p.z > -0.25 else 0.1, sirt, 0.5, 1.0)


# 1) baş
bas = metatop("bas", [
    ((0, 0, 0), (0.34, 0.48, 0.28), None),                  # kafatası
    ((0, 0.55, -0.04), (0.2, 0.42, 0.15), (-6, 0, 0)),      # burun
    ((0, 0.95, -0.02), (0.13, 0.12, 0.1), None),            # burun ucu
    ((0, 0.42, -0.3), (0.16, 0.45, 0.07), (18, 0, 0)),      # açık alt çene
    ((0.2, 0.2, 0.22), (0.07, 0.32, 0.06), (-20, 0, -12)),  # sivri kaş
    ((-0.2, 0.2, 0.22), (0.07, 0.32, 0.06), (-20, 0, 12)),
    ((0.17, -0.45, 0.28), (0.06, 0.4, 0.06), (35, 0, -10)), # boynuz
    ((-0.17, -0.45, 0.28), (0.06, 0.4, 0.06), (35, 0, 10)),
    ((0, -0.45, -0.05), (0.26, 0.3, 0.24), None),           # ense
], cozunurluk=0.06, renk_fn=renk_bas)

y = Y2()
for s in (-1, 1):   # kaş kenarı, çene kenarı, yele telleri
    kas = yuzey_yolu(bas, [Vector((0.2 * s + 0.02 * s * i, 0.5 - i * 0.12, 0.35 + 0.03 * i)) for i in range(7)], 0.02)
    y.ekle(kanal(y, kas, 0.07, 0.03, 1.0, 0.1, r0=0.0, r1=0.3))
    cn = yuzey_yolu(bas, [Vector((0.16 * s, 0.85 - i * 0.14, -0.38 + 0.02 * i)) for i in range(7)], 0.02)
    y.ekle(kanal(y, cn, 0.05, 0.03, 0.8, 0.3, r0=0.0, r1=0.3))
    for k in range(3):   # yele: enseden geriye-dışa uzayan teller
        p0 = Vector((0.2 * s, -0.4 - k * 0.12, 0.15 + k * 0.05))
        q = p0 + Vector((s * rnd.uniform(0.4, 0.7), -rnd.uniform(0.6, 1.0), rnd.uniform(-0.1, 0.4)))
        y.ekle(kanal(y, kirik(p0, q, 5, 0.12, rnd), 0.06, 0.015, 0.5, 0.5 + k * 0.1, r0=0.3, r1=1.0))
    b = [Vector((0.08 * s, 1.0, -0.05)), Vector((0.3 * s, 1.15, -0.1)), Vector((0.5 * s, 1.05, -0.25)), Vector((0.62 * s, 0.85, -0.3))]
    y.ekle(kanal(y, b, 0.045, 0.012, 0.6, 0.7, r0=0.0, r1=0.6))   # bıyık
y.kur("bas_damar", sert=True)

# 2) omur: gövde halkası (koyu, sırt dikenli)
omur = metatop("omur", [
    ((0, 0, 0), (0.3, 0.45, 0.26), None),
    ((0, -0.05, 0.27), (0.05, 0.2, 0.14), (-30, 0, 0)),     # sırt dikeni
], cozunurluk=0.075, renk_fn=renk_bas)
y = Y2()
sirt = yuzey_yolu(omur, [Vector((0, 0.42 - i * 0.12, 0.3)) for i in range(8)], 0.02)
y.ekle(kanal(y, sirt, 0.08, 0.08, 1.0, 0.2))
for s in (-1, 1):
    yan = yuzey_yolu(omur, [Vector((0.35 * s, 0.35 - i * 0.14, 0.05 * math.sin(i * 2))) for i in range(6)], 0.02)
    y.ekle(kanal(y, yan, 0.04, 0.04, 0.4, 0.6))
y.kur("omur_damar", sert=True)

# 3) hortum: 6 sarmal tel (r 0.6 → 3.5, h 0 → 10) + dış yele telleri
y = Y2()
for k in range(6):
    pts = []
    for i in range(41):
        u = i / 40
        a = k / 6 * math.tau + u * math.tau * 2.2
        rr = 0.6 + 2.9 * u ** 1.4 + rnd.uniform(-0.08, 0.08)
        pts.append(Vector((math.cos(a) * rr, math.sin(a) * rr, u * 10.0)))
    y.ekle(kanal(y, pts, 0.16 if k % 2 == 0 else 0.1, 0.12, 1.0 if k % 2 == 0 else 0.55, k / 6, A=(0.1, 1.0)))   # tepe en son dağılır
for k in range(10):   # dış teller (yele)
    u0 = rnd.uniform(0.35, 0.9)
    a = rnd.uniform(0, math.tau)
    rr = 0.6 + 2.9 * u0 ** 1.4
    p0 = Vector((math.cos(a) * rr, math.sin(a) * rr, u0 * 10))
    q = p0 + Vector((math.cos(a + 0.8), math.sin(a + 0.8), rnd.uniform(-0.2, 0.5))) * rnd.uniform(1.0, 1.8)
    y.ekle(kanal(y, kirik(p0, q, 4, 0.15, rnd), 0.07, 0.015, 0.3, rnd.random(), A=(u0 * 0.6, u0 * 0.6)))
y.kur("hortum", sert=True)

# 4) temas kolu (birim)
y = Y2()
simsek(y, (0, 0, 0), (0, 1.0, 0), 0.08, rnd, n=8, sapma=0.08, G=1.0, dal=2, dal_boy=0.2)
y.kur("kol", sert=True)

# 5) sarmal iz dokusu (kavruk, dışa kıvrılan kollar)
S = 192
px = [0.0] * (S * S * 4)
for yy in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy / S * 2 - 1
        r = math.hypot(x, z); a = math.atan2(z, x)
        i = (yy * S + xx) * 4
        if r < 0.95:
            sp = (a + r * 5.0) / math.tau * 5
            f = abs((sp % 1.0) - 0.5)
            if f < 0.07 * (1.1 - r) + 0.01:
                px[i:i + 4] = [0.07, 0.08, 0.11, 0.85]
            elif r < 0.22:
                px[i:i + 4] = [0.1, 0.1, 0.12, 0.6]

disa_aktar("rairyu_no_tatsumaki", {"iz": (S, px)})
if "--onizle" in sys.argv:
    G3 = ["3B8FD0", "1656A4", "0B2850"]
    onizle2("rairyu_no_tatsumaki", "D",
            yerlesim={"bas": (-4, 0, 2), "bas_damar": (-4, 0, 2), "omur": (-4, -1.5, 0.6), "omur_damar": (-4, -1.5, 0.6), "hortum": (2, 0, 0), "kol": (6, 0, 1)},
            govde={"bas": G3, "omur": G3},
            acilar=[("yan", (0, -18, 5), (0, 0, 4.5), 13.0), ("bas", (-2.2, 2.2, 3.0), (-4, 0, 2), 3.0)])
