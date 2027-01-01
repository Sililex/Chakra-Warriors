# Doton: Ganbankyū v2 (Doton rehberi kart 047, palet S): tabanından eğilip kapanan iki kaya levhası.
#   tas_levha0..1  dev levha (eski ölçü: kalınlık X 0.8, boy Y 3.4, yükseklik Z 3.6; menteşe tabanda z = 0, -0.6'ya dek gömülü etek):
#                  dört yatay tortu katı (her kat hafif kaymış: ön cephede yatay çıkıntı çizgileri), kırık tepe birkaç geniş düzlem,
#                  yan yüzlerde kopmuş damar (kat uçları farklı boyda)
#   toz_bicak      iki üst kenar buluşunca yükselen ince toz bıçağı (Y boyunca 3.4, kesik üst kenar; iki yüzlü)
#   tas_parca0..1  tepeden kopan kırıntı
#   doku catlak    hedef çevresinde yarık
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d41_48_yardim import *   # noqa

ID = "doton_ganbankyu"
basla(47)
cikan = {}


def levha(ad, tohum):
    random.seed(tohum)
    T2, L2 = 0.4, 1.7
    sinirlar = [-0.6, 0.7, 1.6, 2.6, 3.6]
    ps = []
    af = lambda p, m, b: max(0.0, min(1.0, (p.z + 0.6) / 4.2))
    for i in range(4):
        z0, z1 = sinirlar[i], sinirlar[i + 1]
        ox = random.uniform(-0.05, 0.05)
        kis = 1.0 - i * 0.03
        pts = []
        for z in (z0, z1):
            son = (i == 3 and z == z1)
            for yv in (-1, -0.35, 0.4, 1):
                for xv in (-1, 1):
                    yy = yv * L2 * kis * random.uniform(0.94, 1.0) + (random.uniform(-0.08, 0.08) if i > 0 else 0)
                    zz = z + (random.uniform(-0.45, 0.1) if son else random.uniform(-0.03, 0.03))
                    if son and abs(yv) == 1:
                        zz -= random.uniform(0.1, 0.35)   # kırık tepe köşeleri düşük
                    pts.append(Vector((xv * T2 * kis + ox + (0.04 if xv > 0 and son else 0), yy, zz)))
        ps.append(kaya("%s_%d" % (ad, i), pts, pah=0.04, kok_z=-0.05 if i == 0 else -5, kok_bant=0.3, a_fn=af, birles=10.0, keskin=26.0))
    return birlestir(ad, ps)


for v in range(2):
    o = levha("tas_levha%d" % v, 4700 + v * 17)
    cikan[o.name] = ucgen_say(o)

# ---------------------------------------------------------------- toz bıçağı: ince dikey şerit, kesik üst kenar
random.seed(4720)
N = 24
ust = [0.75 + 0.35 * random.random() + (0.3 if k % 5 == 2 else 0.0) for k in range(N + 1)]


def bicak_f(u, v):
    k = int(round(v * N))
    y = (v - 0.5) * 3.4
    z = u * ust[k] * (1.0 - (2 * v - 1) ** 4 * 0.6)
    x = 0.04 * math.sin(v * 17 + u * 3)
    return Vector((x, y, z)), u, 0.0, v
y = halka_yuzey(bicak_f, 3, N, False)
o = yap_kur(y, "toz_bicak", A=lambda i, p: max(0.0, min(1.0, 1.0 - p.z * 0.8)))
cikan[o.name] = ucgen_say(o)
for v in range(2):
    o = kaya("tas_parca%d" % v, tas_noktalari(0.2 - v * 0.05, 0.16, 0.12, n=10, puruz=0.25, tohum=4730 + v), pah=0.016, kok_z=-5, birles=12.0)
    cikan[o.name] = ucgen_say(o)

print("UCGEN", cikan, "toplam", sum(cikan.values()))
disa_aktar(ID, {"catlak": doku_catlak(256, 47, kol=8, ic=0.2, dal=2, kalin=0.03, halka=0.5)}, seviye=0)
if "--onizle" in sys.argv:
    import mathutils
    # kapanmış hâl: menteşeler merkezden 0.55, tepeler içe 0.16 rad
    for v, s in ((0, -1), (1, 1)):
        ob = bpy.data.objects["tas_levha%d" % v]
        ob.location = (s * 0.55, 0, 0)
        ob.rotation_euler = mathutils.Euler((0, -s * 0.16, 0))
    ob = bpy.data.objects["toz_bicak"]; ob.location = (0, 0, 3.4)
    for v in range(2):
        bpy.data.objects["tas_parca%d" % v].location = (3 + v * 0.6, 0, 0.12)
    onizle_isikli(ID, "S", camurlar=("toz_bicak",), acilar=[
        ("on", (0, -12, 2.4), (0, 0, 2.0), 7.0),
        ("yan", (12, 0.3, 2.4), (0, 0, 2.0), 7.0),
        ("omuz", (-4, -7, 3.6), (0, 0, 1.6), -32),
        ("ust", (0, -0.2, 14), (0, 0, 0), 7.5)])
