# 083 Sumi Awa Bakuhatsu: içinde siyah mürekkep salınan kabarcıklar (Suiton rehberi, palet B + mürekkep).
# Parçalar: zar (küçük zar), murekkep (zarın dibinde ağır siyah damla, üstünde kısa salınan iplikler), yildiz (hedefin önünde
# ileri çarpıp açılan dikenli mürekkep yıldızı, +Y'ye bakar), lekeler (yüze dağılan kara lekeler), akinti (körlük bitince aşağı
# süzülen mürekkep izleri); doku: leke (yerde kalan siyah sıçrama).
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s081_yardim import *

ID = "sumi_awa_bakuhatsu"
basla(83)

z = kure(0.3, 0.3, 0.29, m=16, n=10, evre=0.6, sekil=lambda d, z01: 1.0 + 0.05 * max(0.0, -d.z) ** 2)
a_ver(z, lambda v, r: 0.5 + 0.55 * noise.noise(v * 6.0 + Vector((1.3, 0, 0))))
kur(z, "zar")

# mürekkep: yassı ağır damla + üç kısa iplik (zar içinde dipte; iplikler yukarı salınır)
y = kure(0.13, 0.12, 0.075, m=14, n=8, evre=0.2, sekil=lambda d, z01: 1.0 + 0.15 * noise.noise(d * 2.2 + Vector((0, 0, 2))))
donustur(y, kay=(0, 0, -0.17))
r_ver(y, lambda v, r: 0.0)
for k in range(3):
    a = k / 3 * math.tau + 0.4
    o = Vector((math.cos(a), math.sin(a), 0))
    pts = [Vector((0, 0, -0.14)) + o * 0.05 + Vector((math.sin(i * 0.9 + k) * 0.03, 0, i * 0.045)) for i in range(6)]
    t = tup(pts, lambda u: (0.028 * (1 - 0.8 * u), 0.028 * (1 - 0.8 * u)), m=5, evre=k / 3)
    y.ekle(t)
y.G = [0.0] * len(y.V)
y.A = [1.0] * len(y.V)
kur(y, "murekkep")

# yildiz: ileri (+Y) açılan dikenli mürekkep yıldızı; ortası dolgun, kollar eşit değil, birkaç kopuk topak
uzun = [random.uniform(0.7, 1.15) for _ in range(11)]
def diken(a):
    k = int(round(a / math.tau * 11)) % 11
    return 0.4 + 0.08 * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, 1.1))) + 0.6 * uzun[k] * (0.5 + 0.5 * math.cos(a * 11 + 0.7 * math.sin(a * 3))) ** 2.6
y = disk(0.85, halka=4, dilim=66, kenar=diken, yuk=lambda x, yy, rr: 0.12 * (1 - rr * rr))
alt = disk(0.85, halka=2, dilim=66, kenar=diken, yuk=lambda x, yy, rr: -0.05 * (1 - rr * rr))
alt.F = [tuple(reversed(f)) for f in alt.F]
y.ekle(alt)
for k in range(5):
    a = random.uniform(0, math.tau)
    L = random.uniform(0.9, 1.05)
    tp = kure(0.05, 0.05, 0.035, m=8, n=5, evre=k * 0.2)
    donustur(tp, kay=(math.cos(a) * L, math.sin(a) * L, 0))
    y.ekle(tp)
donustur(y, don=(90, 0, 0))
y.G = [0.0] * len(y.V)
a_ver(y, lambda v, r: 1.0 - 0.75 * min(1.0, math.hypot(v.x, v.z) / 1.1))
kur(y, "yildiz")

# lekeler: yüz hizasında (+Y'ye bakan yarım kürecikte) dağılan dört kara leke
y = Yap()
for k, (ax, az, rr) in enumerate([(-0.35, 0.08, 0.075), (0.3, 0.12, 0.06), (0.05, -0.1, 0.05), (-0.1, 0.22, 0.045)]):
    s = yildiz(6, rr, rr * 0.55, rr * 0.25, sapma=0.3, evre=k * 0.9)
    donustur(s, don=(90, 0, 0), kay=(0, 0.0, 0))
    n = Vector((math.sin(ax), math.cos(ax) * math.cos(az), math.sin(az))).normalized()
    # yarıçapı 0.14 olan baş yüzeyine oturt
    q = n.to_track_quat('Y', 'Z')
    for i, vv in enumerate(s.V):
        s.V[i] = q @ vv + n * 0.145
    y.ekle(s)
y.G = [0.0] * len(y.V)
y.A = [1.0] * len(y.V)
kur(y, "lekeler")

# akinti: lekelerden aşağı süzülen iki ince mürekkep izi
y = Yap()
for k, x in enumerate((-0.05, 0.045)):
    pts = [Vector((x + 0.01 * math.sin(i * 1.3), 0.14 - 0.01 * i, 0.02 - i * 0.05)) for i in range(7)]
    t = tup(pts, lambda u: (0.018 * (1.0 - 0.4 * u) + (0.012 if u > 0.9 else 0), 0.008), m=5, evre=k * 0.5)
    y.ekle(t)
y.G = [0.0] * len(y.V)
a_ver(y, lambda v, r: 1.0 - 0.7 * r)
kur(y, "akinti")

leke = leke_dokusu(128, 8.3, [(0.03, 0.025, 0.045), (0.07, 0.06, 0.09), (0.12, 0.11, 0.15)], [0.95, 0.9, 0.85], kol=9)
disa_aktar(ID, dokular={"leke": leke})

if "--onizle" in sys.argv:
    yer = {"zar": (0, 0, 1.4), "murekkep": (0, 0, 1.4), "yildiz": (1.6, 0, 1.4), "lekeler": (3.2, 0, 1.4), "akinti": (3.2, 0, 1.4)}
    tur = {"zar": ("zar", "B"), "murekkep": ("su", "INK"), "yildiz": ("su", "INK"), "lekeler": ("su", "INK"), "akinti": ("su", "INK")}
    onizle(ID, tur, [("on", (1.6, -6.0, 1.6), (1.6, 0, 1.3), 45), ("capraz", (4.5, -3.5, 2.6), (1.6, 0, 1.3), 45)], yer)
