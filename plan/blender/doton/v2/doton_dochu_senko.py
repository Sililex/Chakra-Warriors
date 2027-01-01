# Doton: Dochū Senkō v2 (Doton rehberi kart 022, palet Y): toprakta güçlü yüzme kulaçları.
# Takım (Blender +Y = ilerleme yönü, +Z yukarı; yerde küçük parçalar, Godot'ta zemin eğimine oturtulur):
#   kulac_0 / kulac_1 : sol / sağ kulaç izi: dıştan geriye süpürülen alçak hilal yarık (koyu oluk + dışta kabarık açık dudak);
#                       ilerleme boyunca dönüşümlü bırakılır. A = 1 baş → 0 uç (kulaç yönünde açılır)
#   iz                : ortada sıkı, koyu, sıkıştırılmış toprak izi (bir adım boyu, uçları açık)
#   delik             : dalış / çıkış ağzı: koyu çukur görünümü (zemin üstünde koyu iç + kırık kabarık dudak)
#   tas_kabuk_0-2     : ağız çevresinde kalkan kırık zemin kabukları
#   tas_topak_0-2     : çıkışta iki yana savrulan iri topaklar
# Çıkış: godot/data/fx_doton_dochu_senko.bin
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/doton/v2")
from d17_24_ortak import *

ID = "doton_dochu_senko"
basla(22)


# ---------------------------------------------------------------- kulaç: hilal (u = baştan uca, v = içten dışa)
def kulac(s):
    def fn(u, v):
        a = math.radians(-20 + u * 115)                     # öne-yandan geriye süpürür
        R0 = 0.75
        cx = s * 0.2
        r = R0 + (v - 0.5) * 0.42 * (1 - 0.6 * u)
        x = cx + s * math.sin(a) * r
        y = 0.25 + math.cos(a) * r * 0.9 - 0.55 * u
        # oluk iç yarıda alçak (koyu), dış yarıda kabarık dudak
        w = (v - 0.5) * 2
        z = 0.012 + (0.11 * max(0.0, w) ** 0.8 * (1 - w ** 6) if w > 0 else 0.015 * (1 + w)) * (1 - u ** 3)
        return Vector((x, y, z))

    def renk(u, v, p):
        w = (v - 0.5) * 2
        return (0.05 if w < 0.15 else 0.6, 0.85 if 0.45 < w < 0.8 else 0.3, 0.5, 1.0 - u)
    return fn, renk


for s, ad in ((-1, "kulac_0"), (1, "kulac_1")):
    fn, rk = kulac(s)
    izgara_yuzey(ad, 18, 6, fn, rk)


# ---------------------------------------------------------------- orta iz: sıkı koyu şerit (kenarı hafif kabarık)
def iz_fn(u, v):
    w = (v - 0.5) * 2
    y = (u - 0.5) * 1.05
    gen = 0.3 * math.sin(math.pi * min(1, u * 4)) ** 0.5 * math.sin(math.pi * min(1, (1 - u) * 4)) ** 0.5
    z = 0.01 + 0.035 * abs(w) ** 3
    return Vector((w * gen, y, z))


izgara_yuzey("iz", 10, 4, iz_fn, lambda u, v, p: (0.04 if abs(v - 0.5) < 0.35 else 0.4, 0.3, 0.5, 1.0 - u))


# ---------------------------------------------------------------- ağız: koyu iç + kırık kabarık dudak (polar)
def delik_fn(u, v):
    a = u * math.tau
    rr = 0.55 + 0.06 * math.sin(a * 5 + 1) + 0.04 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 3)))
    r = v * 1.45
    if r < 1.0:
        z = 0.01 + 0.02 * r ** 4
    else:
        z = 0.03 + 0.12 * math.sin(math.pi * min(1, (r - 1) / 0.42)) * (0.7 + 0.3 * math.sin(a * 3))
    return Vector((math.cos(a) * rr * r, math.sin(a) * rr * r, z))


izgara_yuzey("delik", 30, 7, delik_fn, lambda u, v, p: (0.04 if v < 0.68 else 0.55, 0.85 if 0.8 < v < 0.92 else 0.3, 0.5, 1.0 - v * 0.6), kapali_u=True)

for k in range(3):
    b = (0.55 + 0.1 * k, 0.4, 0.14)
    blok("tas_kabuk_%d" % k, b, kesim_rastgele(3, (b[0], b[1], 0.6), (0.2, 0.4), 220 + k) + [((0, 0, -0.07), (0, 0, -1))], pah=0.025,
         R=lambda p: 0.06 if p.z < -0.05 else 0.7, A=lambda p: 0.5 + p.x)
for k in range(3):
    b = (0.3 + 0.05 * k, 0.26, 0.22)
    blok("tas_topak_%d" % k, b, kesim_rastgele(4, b, (0.15, 0.35), 230 + k), pah=0.02,
         R=lambda p: 0.3 + 0.7 * min(1, max(0, p.z + 0.1) / 0.2), A=lambda p: 0.5)

yaz_say(ID)
disa_aktar(ID)

if "--onizle" in sys.argv:
    # ilerleyen bir yol: dönüşümlü kulaçlar + ortada iz, başta ağız
    for i in range(4):
        kopya("kulac_%d" % (i % 2), (0, i * 1.1, 0), yeni="ku%d" % i)
        kopya("iz", (0, i * 1.1 + 0.4, 0), yeni="iz%d" % i)
    kopya("delik", (0, -1.4, 0), yeni="dl")
    for i in range(5):
        a = i / 5 * math.tau
        kopya("tas_kabuk_%d" % (i % 3), (math.cos(a) * 0.95, -1.4 + math.sin(a) * 0.95, 0.06), (math.degrees(math.sin(a)) * 0.6, -math.degrees(math.cos(a)) * 0.6, math.degrees(a) + 90), yeni="kb%d" % i)
    for ad in ["kulac_0", "kulac_1", "iz", "delik", "tas_kabuk_0", "tas_kabuk_1", "tas_kabuk_2"]:
        bpy.data.objects[ad].location = (40, 0, 0)
    for k in range(3):
        bpy.data.objects["tas_topak_%d" % k].location = (-1.5 + k * 0.4, 3.0, 0.8 + 0.3 * k)
    onizle_d(ID, "dY", acilar=[("capraz", (5, -4, 4), (0, 1, 0.1), 6.0), ("omuz", (0.5, -6, 1.8), (0, 1, 0.1), 5.5),
                               ("ust", (0, 1, 12), (0, 1.01, 0), 6.0)])
