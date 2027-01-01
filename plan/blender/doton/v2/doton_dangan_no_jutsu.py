# Doton: Dangan no Jutsu v2 (Doton rehberi kart 073, palet T): yerden kopup mermi gibi giden TEK ağır kaya.
# Parçalar: tas_blok (ileri uzun, birkaç geniş pahlı düzlem; kırık taban koyu kök), kok (tabana yapışık koyu toprak topakları, kalkışta düşer),
# tas_kabuk0-3 (kırık konturun kabuk levhaları: blok çıkarken dışa devrilir), cukur (bloğun söküldüğü çukur: koyu taban, kırık dudak),
# yarik (bloğun ayak izini çizen kırık kontur + kısa ışınsal yarıklar), tas_parca0-2 (isabette savrulma konisindeki kırıklar).
# Çıkış: godot/data/fx_doton_dangan_no_jutsu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kil_yardim import *

basla(73)
ID = "doton_dangan_no_jutsu"


def ss(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- 1) blok: 2.6 m uzun (ileri +Y), 1.6 geniş, 1.25 yüksek; geniş alt-üst yüzler
def blok_renk(co, no, pm):
    r = 0.06 + 0.94 * ss(-0.42, -0.12, co.z)            # alt üçte bir gömülü kök
    g = 0.85 if pm else 0.28 + 0.1 * noise.noise(co * 2.0)
    return (r, g, 0.5 + 0.5 * noise.noise(co * 1.3), 0.35 + 0.65 * min(1.0, co.length / 1.3))


b = kaya("tas_blok", (0.85, 1.35, 0.7), n=13, tohum=11, pah=0.06, duz_aci=9.0, sert_aci=24.0, basik=0.2, colfn=blok_renk, kes_alt=-0.46)
print("blok", ucgen(b))

# ---------------------------------------------------------------- 2) tabana yapışık koyu toprak (kalkışta kopar, uçarken düşer)
random.seed(5)
el = []
for i in range(7):
    x = random.uniform(-0.55, 0.55); y = random.uniform(-1.0, 1.0)
    el.append(elips((x, y, -0.46 - random.uniform(0.0, 0.1)), random.uniform(0.15, 0.22), (1.3, 1.0, 0.55)))
mb("kok", el, res=0.1, colfn=lambda co, no: (0.08 + 0.2 * ss(-0.7, -0.4, co.z), 0.1, 0.5, 0.5 + 0.5 * random.random()), azalt_oran=0.18)

# ---------------------------------------------------------------- 3) kırık konturun kabuk levhaları (ince, köşeli)
for i in range(4):
    def kab(co, no, pm):
        return (0.25 + 0.75 * ss(-0.08, 0.06, co.z), 0.85 if pm else 0.3, 0.5, 0.5 + 0.5 * noise.noise(co * 4.0))
    kaya("tas_kabuk%d" % i, (0.42 + 0.08 * i, 0.3 + 0.05 * (i % 2), 0.09), n=10, tohum=40 + i, pah=0.025, duz_aci=10.0, sert_aci=28.0, colfn=kab)

# ---------------------------------------------------------------- 4) çukur: bloğun söküldüğü delik (yarıçap ~0.95 x 1.45), koyu taban, kırık dudak
random.seed(9)
y = Yap()
NA, NR = 22, 7
rad = []
for j in range(NA):
    a = j / NA * math.tau
    rad.append(1.0 + 0.1 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 0.3))) + 0.05 * math.sin(a * 5))
for i in range(NR):
    u = i / (NR - 1)                       # 0 taban merkezi → 1 dış etek
    for j in range(NA):
        a = j / NA * math.tau
        k = rad[j]
        rr = u * 1.45 * k
        if u < 0.55:
            z = -0.42 * (1 - (u / 0.55) ** 2) - 0.05
        elif u < 0.72:
            z = 0.12 * math.sin((u - 0.55) / 0.17 * math.pi * 0.5) + 0.0
        else:
            z = 0.12 * (1 - (u - 0.72) / 0.28) ** 1.5
        p = Vector((math.cos(a) * rr * 0.66, math.sin(a) * rr, z))
        R = 0.02 if u < 0.5 else (0.35 if u < 0.62 else 0.95)
        G = 0.9 if 0.6 < u < 0.75 else 0.2
        y.nokta(p, R, G, 0.5, (u, j / NA))
for i in range(NR - 1):
    for j in range(NA):
        a = i * NA + j; b2 = i * NA + (j + 1) % NA
        y.F.append((a, b2, b2 + NA, a + NA))
ob = nesne("cukur", y.V, y.F, y.R, y.G, y.B, y.UV, A=[1.0 - 0.85 * uv[0] + 0.1 * noise.noise(Vector(v) * 3) for v, uv in zip(y.V, y.UV)])
# merkezdeki çakışan köşeleri birleştir
bm = bmesh.new(); bm.from_mesh(ob.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
bm.to_mesh(ob.data); bm.free()

# ---------------------------------------------------------------- 5) yarık: ayak izini çizen kırık kontur + ışınsal yarıklar (ince, zemine yatık şerit)
y = Yap()


def serit(pts, gen):
    n = len(pts)
    base = len(y.V)
    for i, p in enumerate(pts):
        u = i / (n - 1)
        d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        yan = Vector((-d.y, d.x, 0))
        w = gen * (0.35 + 0.65 * math.sin(u * math.pi))
        y.nokta(p + yan * w, 0.0, 0.1, 0.5, (u, 0))
        y.nokta(p - yan * w, 0.0, 0.1, 0.5, (u, 1))
    for i in range(n - 1):
        a = base + i * 2
        y.F.append((a, a + 2, a + 3, a + 1))


random.seed(21)
for s in range(5):                          # kontur 5 kırık parça (aralıklı)
    a0 = s / 5 * math.tau + 0.15
    pts = []
    for i in range(7):
        a = a0 + (i / 6) * (math.tau / 5 * 0.82)
        k = 1.12 + 0.05 * math.sin(a * 7)
        pts.append(Vector((math.cos(a) * k * 0.92 + random.uniform(-0.03, 0.03), math.sin(a) * k * 1.42 + random.uniform(-0.03, 0.03), 0.015)))
    serit(pts, 0.05)
for s in range(7):                          # ışınsal kısa yarıklar
    a = s / 7 * math.tau + random.uniform(-0.2, 0.2)
    p0 = Vector((math.cos(a) * 1.0, math.sin(a) * 1.5, 0.015))
    pts = [p0]
    for i in range(4):
        a += random.uniform(-0.35, 0.35)
        pts.append(pts[-1] + Vector((math.cos(a), math.sin(a) * 1.2, 0)) * random.uniform(0.2, 0.35))
    serit(pts, 0.04)
nesne("sert_yarik", y.V, y.F, y.R, y.G, y.B, y.UV, A=[0.05 + 0.9 * uv[0] for uv in y.UV])

# ---------------------------------------------------------------- 6) isabet kırıkları (3 çeşit, iri)
for i in range(3):
    def pr(co, no, pm):
        return (0.6 + 0.4 * ss(-0.2, 0.2, co.z), 0.85 if pm else 0.3, 0.5, 0.5 + 0.5 * noise.noise(co * 4.0))
    kaya("tas_parca%d" % i, (0.24 + 0.06 * i, 0.32 - 0.04 * i, 0.2), n=9, tohum=60 + i, pah=0.03, duz_aci=10.0, sert_aci=28.0, colfn=pr)

disa_aktar(ID, {"iz": kurum_dokusu(128, 7, koyu=0.07, ic=0.45, isin=5, cekirdek_renk=(1.2, 0.95, 0.75))})
if "--onizle" in sys.argv:
    onizle_isik(ID, renkler={}, varsayilan="T",
                yerlesim={"tas_blok": (0, 0, 1.2), "kok": (0, 0, 1.2), "cukur": (4.0, 0, 0), "sert_yarik": (4.0, 0, 0.0),
                          "tas_kabuk0": (-3.0, -1.2, 0), "tas_kabuk1": (-3.0, 0, 0), "tas_kabuk2": (-3.0, 1.2, 0), "tas_kabuk3": (-3.0, 2.2, 0),
                          "tas_parca0": (-4.5, -1, 0.2), "tas_parca1": (-4.5, 0, 0.2), "tas_parca2": (-4.5, 1, 0.2)},
                acilar=[("on", (0.5, 14, 3), (0.5, 0, 0.8), 10.0), ("yan", (14, 0.3, 3), (0.5, 0, 0.8), 10.0),
                        ("capraz", (-8, 8, 7), (0.5, 0, 0.6), 10.0), ("ust", (0.5, -0.5, 14), (0.5, 0, 0), 10.0)])
