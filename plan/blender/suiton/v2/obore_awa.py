# 082 Obore Awa: hedefi içine alıp kaldıran tek büyük hava zarı (Suiton rehberi, palet B; içine dolan su W).
# Parçalar: zar (yumurta biçimli büyük zar, alt yarısı ağır; A: tepe önce yırtılır, oluşurken dipten yukarı kapanır),
# halka (ayak altında çukurlaşan su halkası), yuzey (zarın içinde yükselen su yüzeyi; kıyıda kesik köpük), hava (ağızdan kaçan
# kabarcık dizisi), tac (tepeden yarılınca fışkıran dil tacı), dokul (yere boşalan suyun alçak taç halkası), uc (ağızdan giden küçük zar).
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s081_yardim import *

ID = "obore_awa"
basla(82)
RX, RZ = 0.95, 1.15

def sek(d, z01):
    return 1.0 + 0.07 * max(0.0, -d.z) ** 2 - 0.05 * max(0.0, d.z) ** 3
z = kure(RX, RX, RZ, m=20, n=12, sekil=sek, evre=0.4)
a_ver(z, lambda v, r: 0.12 + 0.88 * (1.0 - (v.z / RZ + 1.0) * 0.5) ** 0.8 + 0.06 * noise.noise(v * 3.0))
kur(z, "zar")

# halka: ayak altında çukurlaşan halka (iç kenarı aşağı, dış kenarı kabarık)
def hy(x, y, rr):
    return -0.06 * math.sin(rr * math.pi) ** 2 + 0.05 * max(0.0, rr - 0.75) * 4 * (1 - rr) * 4
h = disk(1.0, halka=5, dilim=30, kenar=lambda a: 1.0 + 0.06 * math.sin(a * 5 + 1.0), yuk=hy)
g_ver(h, lambda v, r: 0.8 if r > 0.82 else 0.0)
a_ver(h, lambda v, r: 1.0 - 0.6 * r)
kur(h, "halka")

# yuzey: yarıçapı 1 olan su yüzeyi (oyunda seviyedeki zar kesitine ölçeklenir); kıyıda kesik köpük, ortası temiz
s = disk(1.0, halka=5, dilim=30, yuk=lambda x, y, rr: 0.025 * math.sin(rr * 9.0) * rr)
g_ver(s, lambda v, r: 0.85 if r > 0.84 else (0.7 if (r > 0.55 and noise.noise(v * 4.0) > 0.35) else 0.0))
kur(s, "yuzey")

# hava: üç kabarcıklık dizi (alttan yukarı küçülür)
y = Yap()
for i, (r, zz) in enumerate([(0.07, 0.0), (0.052, 0.16), (0.036, 0.29)]):
    k = kure(r, r, r * 0.92, m=10, n=6, evre=i * 0.3)
    donustur(k, kay=(0.02 * (i % 2), 0, zz))
    y.ekle(k)
y.A = [1.0] * len(y.V)
kur(y, "hava")

# tac: tepeden yarılınca dışa kıvrılan 8 dil
y = Yap()
for k in range(8):
    a = k / 8 * math.tau + random.uniform(-0.2, 0.2)
    o = Vector((math.cos(a), math.sin(a), 0))
    t = dil(o * 0.35, o * 0.55 + Vector((0, 0, 0.85)), random.uniform(0.55, 0.85), random.uniform(0.07, 0.1), kalin=0.4,
            kivril=o * 0.25 - Vector((0, 0, 0.15)), ton=0.5, evre=k / 8, n=7, m=5)
    y.ekle(t)
g_ver(y, lambda v, r: 0.85 if r > 0.72 else 0.0)
a_ver(y, lambda v, r: 1.0 - 0.85 * r)
kur(y, "tac")

# dokul: yere boşalan suyun alçak taç halkası (dışa yatık kısa diller + ince taban)
y = Yap()
for k in range(10):
    a = k / 10 * math.tau + random.uniform(-0.12, 0.12)
    o = Vector((math.cos(a), math.sin(a), 0))
    t = dil(o * 0.8, o * 0.8 + Vector((0, 0, 0.5)), random.uniform(0.3, 0.55), random.uniform(0.08, 0.12), kalin=0.35,
            kivril=o * 0.18, ton=0.5, evre=k / 10, n=6, m=4)
    y.ekle(t)
tb = disk(1.0, halka=4, dilim=32, kenar=lambda a: 1.0 + 0.08 * math.sin(a * 7), yuk=lambda x, yy, rr: 0.04 * (1 - rr))
y.ekle(tb)
g_ver(y, lambda v, r: 0.85 if (v.z > 0.25 and r > 0.6) else 0.0)
y.A = [1.0 - 0.8 * min(1.0, v.z / 0.6) if v.z > 0.05 else 0.55 + 0.3 * noise.noise(v * 4) for v in y.V]
kur(y, "dokul")

# uc: ağızdan giden küçük zar (biraz yassı, uçarken titrer)
u = kure(0.2, 0.2, 0.18, m=14, n=8, evre=0.7)
u.A = [1.0] * len(u.V)
kur(u, "uc")

disa_aktar(ID)

if "--onizle" in sys.argv:
    yer = {"zar": (0, 0, 1.0), "yuzey": (0, 0, 0.55), "halka": (0, 0, 0.0), "hava": (0.05, 0.12, 1.45), "tac": (3.0, 0, 1.6), "dokul": (3.0, 0, 0), "uc": (5.0, 0, 1.4)}
    bpy.data.objects["yuzey"].scale = (0.83, 0.83, 1)
    bpy.data.objects["halka"].scale = (1.1, 1.1, 1)
    manken()
    onizle(ID, {"zar": ("zar", "B"), "uc": ("zar", "B"), "hava": ("zar", "B"), "yuzey": ("su", "W"), "halka": ("su", "W"),
                "tac": ("su", "W"), "dokul": ("su", "W"), "manken": ("su", "GRI")},
           [("on", (2.5, -9.0, 1.6), (2.5, 0, 1.0), 40), ("capraz", (6.0, -6.0, 4.0), (2.0, 0, 0.8), 40)], yer)
