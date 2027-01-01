# Doton: Iwayado Kuzushi v2 (Doton rehberi kart 020, palet T): farklı açılardan sıkıştıran kaya kümesi.
# Takım (Blender +Z yukarı; her kama tabanı (0,0,0), içe (hedefe) bakan yüzü -X; Godot'ta tabandan içe eğilir):
#   tas_kama_0-3 : dört farklı kama (boy 2.6-3.4 m): kalın kök, sivri kırık baş, iç yüzde geniş düzlem + yatay katlar.
#                  Kümede yedi örnek, farklı boy / yaw / eğim: aralarında düzensiz üçgen gölge boşlukları kalır (iki düz levha değil).
#   tas_kirik_0-2: çakışan köşelerin kırılıp düşen parçaları
#   catlak       : tabanda düzensiz halka çatlak (A = 1 iç → 0 dış; zemine yatırılır)
# Çıkış: godot/data/fx_doton_iwayado_kuzushi.bin
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/doton/v2")
from d17_24_ortak import *

ID = "doton_iwayado_kuzushi"
basla(20)

KAMA = [  # (en, kalınlık, boy, baş kayıklığı)
    (1.05, 0.75, 3.0, 0.12),
    (0.85, 0.65, 3.4, -0.1),
    (1.25, 0.85, 2.6, 0.18),
    (0.95, 0.7, 3.1, -0.16),
]
for k, (en, kal, boy, kay) in enumerate(KAMA):
    # kutu: x = kalınlık (iç yüz -X), y = en, z = 0..boy (0.6 m gömülü etek)
    kes = [
        ((-kal * 0.5, 0, boy - 0.9), (-0.55, kay, 0.9)),          # iç yüz baş kesiği (eğik düzlem: sivri baş)
        ((kal * 0.5, 0, boy - 0.6), (0.7, -kay, 0.75)),            # dış yüz baş kesiği
        ((0, en * 0.5, boy - 0.5), (0.1, 0.8, 0.6)),               # yan baş kırıkları
        ((0, -en * 0.5, boy - 0.7), (-0.1, -0.85, 0.5)),
        ((kal * 0.5, en * 0.5, boy * 0.4), (0.7, 0.7, 0.1)),       # kırık dikey kenar
        ((-kal * 0.5, -en * 0.5, 0.0), (-0.75, -0.65, -0.1)),
        ((0, 0, -0.6), (0, 0, -1)),
        ((0, en * 0.5, 0.0), (0, 1, 0.16 + 0.04 * k)),             # yanlar yukarı daralır (kama)
        ((0, -en * 0.5, 0.0), (0, -1, 0.13)),
        ((kal * 0.5, 0, 0.0), (1, 0, 0.1)),
    ]
    blok("tas_kama_%d" % k, (kal, en, boy + 0.6), kes, pah=0.06, merkez=(0, 0, (boy + 0.6) / 2 - 0.6),
         R=lambda p: max(0.06, min(1.0, (p.z + 0.15) / 0.55)),
         A=lambda p, boy=boy: 1.0 - 0.7 * max(0, p.z) / boy,
         tortu=[0.55 + 0.1 * k, 1.35 - 0.08 * k, 2.1], tortu_kal=0.04)

for k in range(3):
    b = (0.4 + 0.06 * k, 0.3, 0.26 + 0.03 * k)
    blok("tas_kirik_%d" % k, b, kesim_rastgele(4, b, (0.12, 0.3), 200 + k), pah=0.025,
         R=lambda p: 0.25 + 0.75 * min(1, max(0, p.z + 0.15) / 0.3), A=lambda p: 0.5)

# ---------------------------------------------------------------- taban çatlağı: kama dipleri arasında kırık halka + içe kılcallar
pts = []
for i in range(29):
    a = i / 28 * math.tau
    r = 1.9 + 0.25 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 0.4))) + 0.1 * math.sin(a * 7)
    pts.append(Vector((math.cos(a) * r, math.sin(a) * r, 0)))
serit("catlak", pts, lambda u: 0.11 + 0.05 * math.sin(u * 40), R=0.04, G=0.3, A=lambda u: 0.6, kal=0.025, yuk=0.015, sivri=False)
for i in range(7):
    a = i / 7 * math.tau + 0.3
    q = [Vector((math.cos(a) * r, math.sin(a) * r, 0)) + Vector((0, 0, 0)) for r in (2.05, 1.6, 1.15)]
    q[1] += Vector((-math.sin(a), math.cos(a), 0)) * 0.12
    serit("ck_%d" % i, q, 0.08, R=0.04, G=0.3, A=lambda u: 0.6 + 0.4 * u, kal=0.02, yuk=0.015)
bpy.ops.object.select_all(action='DESELECT')
for ob in bpy.context.scene.objects:
    if ob.name.startswith("ck_") or ob.name == "catlak":
        ob.select_set(True)
bpy.context.view_layer.objects.active = bpy.data.objects["catlak"]
bpy.ops.object.join()
bpy.data.objects["catlak"].name = "catlak"

yaz_say(ID)
disa_aktar(ID)

# önizleme: kapanmış küme (yedi kama, farklı yaw ve eğim), hedef yerinde 1.8 m'lik dikme
KUME = [(0.0, 0, 1.7, 30), (0.9, 1, 1.95, 24), (1.85, 2, 1.6, 34), (2.75, 3, 1.85, 27), (3.6, 0, 1.75, 32), (4.4, 2, 2.0, 22), (5.35, 1, 1.65, 29)]
if "--onizle" in sys.argv:
    for i, (a, k, r, eg) in enumerate(KUME):
        ob = kopya("tas_kama_%d" % k, (math.cos(a) * r, math.sin(a) * r, 0), (0, 0, 0), yeni="km%d" % i)
        # -X içe bakar: yaw = a (dış normal +X yönü a'ya döner), iç yüz merkeze; içe eğim = +Y ekseninde
        ob.rotation_euler = (0, math.radians(-eg), a)
    for k in range(4):
        bpy.data.objects["tas_kama_%d" % k].location = (40, 0, 0)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.3, depth=1.8, location=(0, 0, 0.9))
    onizle_d(ID, "dT", acilar=[("capraz", (7, -8, 5), (0, 0, 1.3), 7.5), ("omuz", (0.8, -10, 2.4), (0, 0, 1.3), 7.0),
                               ("yan", (10, 0, 1.6), (0, 0, 1.3), 7.0), ("ust", (0, 0, 14), (0, 0.01, 0), 7.0)])
