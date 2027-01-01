# 081 Suiton: Hōmatsu no Jutsu — Tadayoi: rüzgârla yavaş sürüklenen kabarcık mayınları (Suiton rehberi, palet B).
# Parçalar: zar (hafif sarkık, dibinde gamze olan zar), cep (zarın dibinde gezen küçük su merceği), yirtik (yırtılan zarın şerit
# parçaları), acilma (rakibe doğru açılan kısa sıvı taç), damla (tükenen zardan düşen damla), kucuk (ağızdan çıkan minik kabarcık).
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s081_yardim import *

ID = "homatsu_tadayoi"
basla(81)
R0 = 0.45

# zar: alt yarısı biraz ağır (sarkık), dipte cebin oturduğu gamze; A = yamalar halinde yırtılma
def sek(d, z01):
    k = 1.0 + 0.06 * max(0.0, -d.z) ** 2
    k -= 0.08 * max(0.0, -d.z) ** 12
    return k
z = kure(R0, R0, R0 * 0.96, m=18, n=11, sekil=sek, evre=0.2)
a_ver(z, lambda v, r: 0.5 + 0.55 * noise.noise(v * 4.0 + Vector((3.1, 0, 0))))
kur(z, "zar")

# cep: zarın dibindeki küçük su merceği (yatay, kenarı köpüklü)
c = kure(0.16, 0.14, 0.05, m=12, n=6, sekil=lambda d, z01: 1.0 + 0.12 * noise.noise(d * 2.5))
donustur(c, kay=(0, 0, -R0 * 0.78))
g_ver(c, lambda v, r: 0.75 if abs(r - 0.5) < 0.12 else 0.0)
kur(c, "cep")

# yirtik: zar yırtılınca kıvrılarak açılan 7 şerit (küre yüzeyinden kopan yaylar)
y = Yap()
for k in range(7):
    a = k / 7 * math.tau + random.uniform(-0.2, 0.2)
    el = random.uniform(-0.5, 0.6)
    pts = []
    for i in range(8):
        u = i / 7
        aa = a + (u - 0.5) * 0.9
        ee = el + 0.35 * math.sin(u * math.pi)
        p = Vector((math.cos(aa) * math.cos(ee), math.sin(aa) * math.cos(ee), math.sin(ee))) * R0 * (1.0 + 0.25 * u)
        pts.append(p)
    t = tup(pts, lambda u: (0.05 * math.sin(math.pi * min(1, u * 1.1 + 0.05)) + 0.01, 0.012), m=4, ton=0.5, evre=k / 7)
    y.ekle(t)
a_ver(y, lambda v, r: 1.0 - abs(r - 0.5) * 1.6)
g_ver(y, lambda v, r: 0.8 if abs(r - 0.5) > 0.32 else 0.0)
kur(y, "yirtik")

# acilma: rakibe doğru (+Y) açılan kısa taç: 9 dil, koni gibi değil — farklı boy ve kıvrımla
y = Yap()
for k in range(7):
    a = k / 7 * math.tau + random.uniform(-0.15, 0.15)
    yon = Vector((math.cos(a) * 0.9, 0.7, math.sin(a) * 0.9))
    t = dil((0, 0, 0), yon, random.uniform(0.35, 0.6), random.uniform(0.06, 0.09), kalin=0.4,
            kivril=Vector((math.cos(a), -0.15, math.sin(a))) * 0.18, ton=0.5, evre=k / 7, n=6, m=5)
    y.ekle(t)
g_ver(y, lambda v, r: 0.85 if r > 0.7 else 0.0)
a_ver(y, lambda v, r: 1.0 - r * 0.85)
kur(y, "acilma")

# damla
d = damla(0.045, 2.2)
donustur(d, don=(180, 0, 0))
a_ver(d, lambda v, r: 1.0 - r * 0.5)
kur(d, "damla")

# kucuk: ağızdan çıkan minik kabarcık
k = kure(0.07, 0.07, 0.07, m=10, n=6, evre=0.5)
a_ver(k, lambda v, r: 0.6 + 0.4 * noise.noise(v * 20))
kur(k, "kucuk")

disa_aktar(ID)

if "--onizle" in sys.argv:
    yer = {"zar": (0, 0, 1.4), "cep": (0, 0, 1.4), "yirtik": (1.4, 0, 1.4), "acilma": (2.8, 0, 1.4), "damla": (3.8, 0, 1.4), "kucuk": (4.4, 0, 1.4)}
    manken(kay=(-1.4, 0, 0))
    onizle(ID, {"zar": ("zar", "B"), "kucuk": ("zar", "B"), "cep": ("su", "W"), "yirtik": ("su", "B"), "acilma": ("su", "B"),
                "damla": ("su", "W"), "manken": ("su", "GRI")},
           [("on", (1.4, -7.5, 1.6), (1.4, 0, 1.2), 40), ("ust", (1.4, -4.5, 5.5), (1.4, 0, 1.2), 40)], yer)
