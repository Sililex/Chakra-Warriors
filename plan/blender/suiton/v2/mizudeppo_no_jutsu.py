# 090 Mizudeppō no Jutsu: sıkıştırılmış tek su çekirdeği ve ani geri tepme (Suiton rehberi, palet J). water_gun (Hōzuki) ve
# Mizudeppō: Nichō ile birleştirilmez: kendi kaması, kendi izi.
# Parçalar: kama (küçük basınç kaması: keskin ön kenar, yassı gövde, incelen kuyruk; +Y ileri), iz (kısa, ince iz şeridi),
# bugu (kaynakta kalan küçük kesik buğu kümesi, palet K), yelpaze (hedefte ileri açılan küçük yelpaze), halka (ince dairesel basınç izi).
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s081_yardim import *

ID = "mizudeppo_no_jutsu"
basla(90)

# kama: önü kısa sivri (beyaz ön kenar = G), gövde yassı elips kesit, kuyruk uzun incelen
pts = [Vector((0, 0.22 - 0.07 * i, 0)) for i in range(8)]
def kesit(u):
    if u < 0.18:
        w = 0.025 + 0.085 * (u / 0.18) ** 0.6
    else:
        w = 0.11 * max(0.0, 1.0 - (u - 0.18) / 0.82) ** 1.3 + 0.006
    return (w, w * 0.62)
k = tup(pts, kesit, m=10, evre=0.2)
g_ver(k, lambda v, r: 0.85 if r < 0.12 else 0.0)
a_ver(k, lambda v, r: 1.0 - 0.7 * r)
kur(k, "kama")

# iz: kamanın arkasında 1.2 m ince şerit (+Y'den -Y'ye incelir)
i_ = tup([Vector((0.01 * math.sin(i * 1.4), -0.05 - 0.15 * i, 0.008 * math.cos(i * 1.1))) for i in range(9)],
         lambda u: (0.035 * (1 - u) + 0.004, 0.02 * (1 - u) + 0.003), m=6, evre=0.5)
g_ver(i_, lambda v, r: 0.0)
a_ver(i_, lambda v, r: 1.0 - 0.95 * r)
kur(i_, "iz")

# bugu: 4 küçük kesik bulut topağı (kaynakta kalır, yavaşça kabarıp söner)
y = Yap()
for j in range(4):
    r = random.uniform(0.045, 0.075)
    b = kure(r, r, r * 0.85, m=10, n=6, evre=j * 0.3, sekil=lambda d, z01: 1.0 + 0.2 * noise.noise(d * 3.0 + Vector((j, 0, 0))))
    donustur(b, kay=(random.uniform(-0.06, 0.06), -0.04 * j, random.uniform(-0.03, 0.05)))
    y.ekle(b)
g_ver(y, lambda v, r: 0.0)
y.A = [0.45 + 0.55 * noise.noise(v * 18) + 0.3 for v in y.V]
kur(y, "bugu")

# yelpaze: hedefte ileri (+Y) ve yukarı açılan 7 dilli küçük yelpaze (110°)
y = Yap()
for j in range(7):
    a = math.radians(-55 + j * 110 / 6) + random.uniform(-0.06, 0.06)
    o = Vector((math.sin(a), math.cos(a) * 0.6, 0.55 + 0.2 * math.cos(a)))
    y.ekle(dil((0, 0, 0), o, random.uniform(0.35, 0.6), random.uniform(0.04, 0.06), kalin=0.4,
               kivril=Vector((math.sin(a) * 0.1, 0, -0.18)), n=6, m=4, evre=j / 7))
g_ver(y, lambda v, r: 0.85 if r > 0.6 else 0.0)
a_ver(y, lambda v, r: 1.0 - 0.85 * r)
kur(y, "yelpaze")

# halka: ince basınç izi (yarıçap 1)
h = halka(1.0, 0.025, m=40, k=5, yassi=0.4, dalga=0.015, evre=0.2)
g_ver(h, lambda v, r: 0.7)
h.A = [1.0] * len(h.V)
kur(h, "halka")

disa_aktar(ID)

if "--onizle" in sys.argv:
    yer = {"kama": (0, 0, 1.5), "iz": (0, 0, 1.5), "bugu": (0.8, 0, 1.5), "yelpaze": (1.8, 0, 1.2), "halka": (3.4, 0, 1.0)}
    tur = {"kama": ("su", "J"), "iz": ("su", "J"), "bugu": ("su", "K"), "yelpaze": ("su", "J"), "halka": ("su", "J")}
    onizle(ID, tur, [("yan", (1.6, -5.0, 2.2), (1.6, 0, 1.3), 40), ("ust", (1.6, -1.0, 6.0), (1.6, 0, 1.3), 40)], yer)
