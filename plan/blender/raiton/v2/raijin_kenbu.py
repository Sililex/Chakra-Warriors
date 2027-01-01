# Raiton v2 kart 010 · Raijin Kenbu (raijin_kenbu) — çift avuç bıçağıyla üç çapraz kesik (palet J).
# Rehber: bilekler dışa döner, iki ışık ağzı eş zamanlı uzar; kalça ilk çaprazı taşır, karşı omuz ikinciyi geri alır, üçüncüde iki yay
# merkezde buluşur; yıldırım yıldızı YALNIZ final temasında genişler. İlk iki yay son darbeyi örtmemeli. Önce metal silüeti, sonra akım:
# kesici kenar ince, sırt tarafı kırık.
# Parçalar:
#   sert_kilic   avuç bıçağı (köken avuç; Blender +Z = Godot el kemiği +Y, parmak yönü): ince kesici kenar + kırık sırt akımı
#   sert_kesik   çapraz kesik yayı (köken göğüs önü, +Y ileri; sol üstten sağ alta çapraz hilal): kalın ön kenar + iki ince arka iz; R yay boyunca
#   sert_yildiz  final temasında genişleyen yıldırım yıldızı
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
from r01_yardim import *
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import basla, disa_aktar
from mathutils import Vector, Matrix

ID = "raijin_kenbu"
basla(1010)

y = YapA()
# bıçak gövdesi: yassı, düz (metal silüet), sivri uç
bicak = [Vector((0, 0, 0.02 + 0.8 * k / 10)) for k in range(11)]
y.ekle(prizma(bicak, lambda u: 0.045 * (1.0 - 0.75 * u ** 1.5) + 0.003, G=1.0, B=0.1, r0=0.0, r1=1.0, uc=0.12, yassi=0.22, kenar=4, sirt=0.05,
              yan=(1, 0, 0), A=0.9))
# sırt akımı: bıçağın arka kenarı boyunca kırık çizgi
sirt = []
for k in range(11):
    u = k / 10
    w = 0.045 * (1.0 - 0.75 * u ** 1.5) + 0.003
    sirt.append(Vector((0, -w * 0.9, 0.02 + 0.8 * u)))
yy = []
for i in range(10):
    yy += zikzak(sirt[i], sirt[i + 1], kirik=2, sapma=0.6, tohum=i, ara=1, yan=Vector((0, -1, 0)))[:-1]
yy.append(sirt[-1])
y.ekle(prizma(yy, lambda u: 0.008, G=0.45, B=0.5, r0=0.0, r1=1.0, A=0.3))
rnd = random.Random(10)
for i in range(4):
    p = sirt[2 + i * 2]
    d = Vector((rnd.uniform(-0.4, 0.4), -1, rnd.uniform(0.2, 0.8))).normalized()
    z = zikzak(p, p + d * rnd.uniform(0.06, 0.12), kirik=2, sapma=0.3, tohum=i, ara=1)
    y.ekle(prizma(z, sivri(0.005, 0.2, 1.0), G=0.0, B=rnd.random(), r0=(2 + i * 2) / 10, r1=min(1.0, (3 + i * 2) / 10), A=0.05))
y.kur("sert_kilic")

y = YapA()
M = Matrix.Rotation(math.radians(-10), 3, 'Y')   # çapraz: sol üst → sağ alt
A0, B0 = Vector((-1.05, 0, 0.95)), Vector((1.05, 0, -0.85))
for k, (sg, g, w) in enumerate(((0.42, 1.0, 0.055), (0.32, 0.45, 0.02), (0.24, 0.0, 0.01))):
    # çapraz hilal: sol üst → sağ alt kiriş, sağ üste doğru şişkin (iz çizgileri içte, kısa)
    orta = (A0 + B0) * 0.5
    dik = Vector((0.85, 0, 0.95)).normalized()
    C = orta + dik * sg * 2.0
    yol = []
    n = 30
    for i in range(n + 1):
        u = 0.06 * k + (1.0 - 0.12 * k) * i / n
        p = A0 * (1 - u) ** 2 + C * 2 * u * (1 - u) + B0 * u * u
        p.y = 0.2 * math.sin(math.pi * u)
        yol.append(p)
    for i in range(2, n - 1, 3):
        yol[i] = yol[i] + dik * (0.02 if (i // 3) % 2 else -0.02)
    y.ekle(prizma(yol, lambda u, w=w: w * (0.25 + 0.75 * math.sin(math.pi * min(1.0, u * 1.15)) ** 0.7) + 0.003, G=g, B=0.2 * k,
                  r0=0.0, r1=1.0, yassi=0.3, yan=(0, 1, 0), A=lambda u, k=k: (0.5 - 0.2 * k) + 0.4 * u))
y.kur("sert_kesik")

y = YapA()
rnd = random.Random(30)
for i in range(8):
    a = i / 8 * math.tau + rnd.uniform(-0.15, 0.15)
    d = Vector((math.cos(a), rnd.uniform(-0.25, 0.25), math.sin(a))).normalized()
    L = rnd.uniform(0.7, 1.1) if i % 2 == 0 else rnd.uniform(0.4, 0.6)
    yol = zikzak(d * 0.05, d * L, kirik=3, sapma=0.18, tohum=rnd.randint(0, 999), ara=2)
    y.ekle(prizma(yol, sivri(0.035 if i % 2 == 0 else 0.018, 0.08, 1.0), G=1.0 if i % 2 == 0 else 0.45, B=rnd.random(), r0=0.0, r1=1.0,
                  A=lambda u: 0.3 + 0.5 * (1 - u)))
y.kur("sert_yildiz")

disa_aktar(ID, seviye=0)
print("UCGEN", ucgen_say())

if "--onizle" in sys.argv:
    import bpy
    obs = {o.name: o for o in bpy.context.scene.objects if o.type == 'MESH'}
    boya({"sert_": "J"})
    zemin(30)
    E = {"kalca": (0, 0, 0.95), "boyun": (0, 0.02, 1.45), "bas": (0, 0.03, 1.62), "omuz_R": (0.22, 0, 1.4), "dirsek_R": (0.42, 0.25, 1.2),
         "el_R": (0.55, 0.5, 1.15), "omuz_L": (-0.22, 0, 1.4), "dirsek_L": (-0.42, 0.25, 1.2), "el_L": (-0.55, 0.5, 1.15),
         "diz_R": (0.2, 0.1, 0.5), "ayak_R": (0.25, 0, 0.02), "diz_L": (-0.2, 0.1, 0.5), "ayak_L": (-0.25, 0, 0.02)}
    insan(E)
    k = obs["sert_kilic"]
    k.location = (0.57, 0.55, 1.15); k.rotation_euler = (math.radians(-70), 0, math.radians(-20))
    k2 = k.copy(); k2.data = k.data; bpy.context.scene.collection.objects.link(k2)
    k2.location = (-0.57, 0.55, 1.15); k2.rotation_euler = (math.radians(-70), 0, math.radians(20))
    s = obs["sert_kesik"]; s.location = (0, 1.2, 1.1)
    s2 = s.copy(); s2.data = s.data; bpy.context.scene.collection.objects.link(s2)
    s2.location = (0, 1.2, 1.1); s2.scale = (-1, 1, 1)
    obs["sert_yildiz"].location = (0, 1.25, 1.1)
    cam = render_ayar(1280, 720)
    for gece in (False, True):
        isik_kur(gece, el_isik=(0, 0.9, 1.2))
        for ad, loc, hedef, lens in [("on", (1.2, 4.6, 1.5), (0, 0.8, 1.1), 35), ("capraz", (3.2, -1.5, 2.0), (0, 0.9, 1.1), 35)]:
            kamera(cam, loc, hedef, lens=lens)
            cek("BLENDER_%s_%s_%s" % (ID, ad, "gece" if gece else "gunduz"))
    print("ONIZLEME tamam")
