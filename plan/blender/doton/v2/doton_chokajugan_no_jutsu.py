# Doton: Chōkajūgan no Jutsu v2 (Doton rehberi kart 024, palet A + zemin T): aşırı yük altında çöken taban.
# Takım (Blender XY = zemin, +Z yukarı; merkez = hedefin ayağı):
#   baski         : hedef gövdesi çevresinde omuzdan ayağa inen altı koyu basınç çizgisi (ince, hafif içe kıvrık şerit; ayakta birleşir).
#                   A = 1 üst → 0 alt (sonum 1→0 ile yukarıdan aşağı iner). Boy 1 (Godot'ta hedef boyuyla ölçeklenir)
#   cukur         : ayak altında içeri göçen koyu taban (zemin üstünde koyu disk + içe basamak; arazi opak olduğundan derinlik koyu yüzle)
#   tas_halka_0-2 : kalın dış halka parçaları; menteşe = iç alt kenar (0,0,0), dışa +X; Godot'ta dış kenar kalkar (taç yaprağı)
#   genis         : 10 m'deki geniş çöküşün halka çatlağı + kısa ışınsal kırıklar (A = 1 iç → 0 dış; zemine yatırılır)
# Çıkış: godot/data/fx_doton_chokajugan_no_jutsu.bin
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/doton/v2")
from d17_24_ortak import *

ID = "doton_chokajugan_no_jutsu"
basla(24)

# ---------------------------------------------------------------- basınç çizgileri (kapalı ince kesitli şerit, u = yukarıdan aşağı)
cizgi = []
for i in range(6):
    a0 = i / 6 * math.tau + 0.3

    def fn(u, v, a0=a0, i=i):
        z = 1.0 - u
        r = 0.42 * (1 - u) ** 0.7 + 0.12                      # omuzda geniş, ayakta birleşir
        a = a0 + 0.25 * u * (1 if i % 2 else -1)
        c = Vector((math.cos(a) * r, math.sin(a) * r, z))
        t = Vector((-math.sin(a), math.cos(a), 0))
        n = Vector((math.cos(a), math.sin(a), 0))
        w = 0.04 * (0.4 + 0.6 * math.sin(math.pi * min(1, u * 1.3 + 0.1)))
        k = v * math.tau
        return c + t * math.cos(k) * w + n * math.sin(k) * w * 0.45

    ad = "bz_%d" % i
    izgara_yuzey(ad, 4, 14, lambda u, v, fn=fn: fn(v, u), lambda u, v, p: (0.06, 0.3, 0.5, p.z), kapali_u=True, cevir=False)
    cizgi.append(ad)
bpy.ops.object.select_all(action='DESELECT')
for ad in cizgi:
    bpy.data.objects[ad].select_set(True)
bpy.context.view_layer.objects.active = bpy.data.objects[cizgi[0]]
bpy.ops.object.join()
bpy.data.objects[cizgi[0]].name = "baski"


# ---------------------------------------------------------------- çukur: koyu göçük taban (merkezde en koyu, kenarda basamak)
def cukur_fn(u, v):
    a = u * math.tau
    rr = 1.0 + 0.08 * math.sin(a * 7 + 0.5) + 0.05 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 1.2)))
    r = v * 1.15
    z = 0.015 + (0.05 if 0.55 < r < 0.62 else 0.0)            # tek basamak sırtı
    return Vector((math.cos(a) * rr * r, math.sin(a) * rr * r, z))


izgara_yuzey("cukur", 36, 10, cukur_fn, lambda u, v, p: (0.03 if v < 0.5 else 0.12, 0.85 if 0.47 < v < 0.55 else 0.3, 0.5, 1.0 - v * 0.5), kapali_u=True)

# ---------------------------------------------------------------- kalın dış halka parçaları (menteşe iç alt kenar)
for k in range(3):
    en, uz, kal = 0.95 + 0.1 * k, 0.9 + 0.12 * k, 0.5 + 0.06 * k
    kes = [((uz, 0, kal * 0.5), (1, 0.15 * (k - 1), 0.35)), ((uz * 0.6, en * 0.5, kal), (0.2, 0.6, 0.8)),
           ((uz * 0.6, -en * 0.5, kal), (0.25, -0.6, 0.75)), ((0, en * 0.5, 0), (-0.35, 1, 0)), ((0, -en * 0.5, 0), (-0.35, -1, 0)),
           ((0.05, 0, kal), (-0.8, 0, 0.6))]
    blok("tas_halka_%d" % k, (uz, en, kal), kes, pah=0.05, merkez=(uz / 2, 0, kal / 2 - 0.25),
         R=lambda p: max(0.06, min(1.0, (p.z + 0.25) / 0.35)), A=lambda p, uz=uz: 0.3 + 0.7 * p.x / uz,
         tortu=[0.08 + 0.04 * k], tortu_kal=0.035)

# ---------------------------------------------------------------- geniş çöküş: halka çatlak + ışınsal kırıklar (yarıçap ~4.5)
pts = []
for i in range(41):
    a = i / 40 * math.tau
    r = 4.3 + 0.35 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 2.2))) + 0.12 * math.sin(a * 9)
    pts.append(Vector((math.cos(a) * r, math.sin(a) * r, 0)))
serit("genis", pts, lambda u: 0.14 + 0.06 * math.sin(u * 55), R=0.04, G=0.3, A=lambda u: 0.45, kal=0.025, yuk=0.015, sivri=False)
ek = []
for i in range(12):
    a = i / 12 * math.tau + random.uniform(-0.15, 0.15)
    q = [Vector((math.cos(a + 0.05 * j * (1 if i % 2 else -1)) * r, math.sin(a + 0.05 * j * (1 if i % 2 else -1)) * r, 0)) for j, r in enumerate((1.6, 2.4, 3.2, 4.0, 4.6))]
    serit("gk_%d" % i, q, lambda u: 0.1 * (1 - 0.5 * u), R=0.04, G=0.3, A=lambda u: 1.0 - u * 0.6, kal=0.02, yuk=0.015)
    ek.append("gk_%d" % i)
bpy.ops.object.select_all(action='DESELECT')
for ad in ek + ["genis"]:
    bpy.data.objects[ad].select_set(True)
bpy.context.view_layer.objects.active = bpy.data.objects["genis"]
bpy.ops.object.join()
bpy.data.objects["genis"].name = "genis"

yaz_say(ID)
disa_aktar(ID)

if "--onizle" in sys.argv:
    bpy.data.objects["baski"].scale = (1, 1, 1.8)
    for i in range(7):
        a = i / 7 * math.tau
        kopya("tas_halka_%d" % (i % 3), (math.cos(a) * 0.95, math.sin(a) * 0.95, 0), (0, -32, math.degrees(a)), yeni="h%d" % i)
    for k in range(3):
        bpy.data.objects["tas_halka_%d" % k].location = (40, 0, 0)
    onizle_d(ID, "dA", acilar=[("capraz", (5, -6, 4), (0, 0, 0.6), 6.0), ("omuz", (0.5, -7, 1.6), (0, 0, 0.7), 4.5),
                               ("ust", (0, 0, 14), (0, 0.01, 0), 11.0)], renkler=dict({"cukur": "dT", "genis": "dT"}, **{"h%d" % i: "dT" for i in range(7)}))
