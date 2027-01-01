# Raiton v2 kart 003 · Raiton no Yoroi (raiton_armor) — omuzları yükselten parçalı yıldırım örtüsü (palet A).
# Rehber: göğüs açılır, ağırlık ayak uçlarında; kalça ve omuzda kalın, eklemde ince yaylar koşuda arkaya uzar; durum kapanınca dış sivriler
# önce, gövde konturu sonra silinir. Saç, yüz ve eller örtünün içinde kaybolmamalı (yüzün önü açık: yaylar yanlarda / arkada).
# Parçalar (bedene bağlı, 1.75 m boy):
#   sert_omuz    sağ omuzdan yukarı / dışa yükselen kalın parçalı yaylar (köken omuz eklemi; solda X aynası)
#   sert_kalca   kalçayı saran kalın kırık yaylar (köken kalça), önü açık
#   sert_eklem   dirsek / dizde ince küçük yaylar (köken eklem)
#   sert_kuyruk  koşuda arkaya uzayan teller (köken ayak; omuz / kalça / diz yüksekliklerinden -Y yönüne)
#   sert_giris   açılışta ayak dibinde yere yayılan kısa kollar
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
from r01_yardim import *
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import basla, disa_aktar
from mathutils import Vector

ID = "raiton_armor"
basla(303)

y = YapA()
rnd = random.Random(3)
for i in range(5):
    ana = i < 3
    q = math.radians(rnd.uniform(-60, 60))
    d = Vector((rnd.uniform(0.3, 0.8), math.sin(q) * 0.5 - 0.25, 1.0)).normalized()
    p0 = Vector((rnd.uniform(-0.05, 0.08), rnd.uniform(-0.08, 0.05), rnd.uniform(-0.02, 0.06)))
    L = rnd.uniform(0.32, 0.5) if ana else rnd.uniform(0.18, 0.3)
    yol = zikzak(p0, p0 + d * L, kirik=4, sapma=0.2, tohum=rnd.randint(0, 999), ara=2)
    y.ekle(prizma(yol, sivri(0.03 if ana else 0.014, 0.06, 0.9), G=1.0 if ana else 0.45, B=rnd.random(), r0=0.0, r1=1.0,
                  A=lambda u: 0.05 + 0.4 * (1 - u)))
    if ana:
        dallar(y, yol, 1, L * 0.4, 0.012, rnd.randint(0, 999), G=0.0, u_ara=(0.4, 0.8), ac=(25, 50), kirik=2, A=0.0)
y.kur("sert_omuz")

y = YapA()
rnd = random.Random(13)
for i in range(5):
    a0 = math.radians(-20 + i * 55 + rnd.uniform(-10, 10)) + math.pi * 0.5 + 0.9   # önü (+Y) boş bırak: 110°..330° arası
    a1 = a0 + math.radians(rnd.uniform(35, 55))
    yol = yay_yolu((0, 0, 0), 0.24, a0, a1, n=10, kirik_sapma=0.25, tohum=i, z_fn=lambda u, i=i: 0.12 * math.sin(u * 3 + i), ara=2)
    y.ekle(prizma(yol, lambda u: 0.024 * math.sin(math.pi * u) + 0.006, G=1.0 if i % 2 == 0 else 0.45, B=rnd.random(), r0=0.0, r1=1.0, A=0.5))
    p = yol[len(yol) // 2]
    dd = Vector((p.x, p.y, rnd.uniform(-0.3, 0.6))).normalized()
    yy = zikzak(p, p + dd * rnd.uniform(0.18, 0.3), kirik=2, sapma=0.3, tohum=i, ara=2)
    y.ekle(prizma(yy, sivri(0.016, 0.08, 1.0), G=0.45, B=rnd.random(), r0=0.3, r1=1.0, A=0.0))
y.kur("sert_kalca")

y = YapA()
rnd = random.Random(23)
for i in range(3):
    a0 = rnd.uniform(0, math.tau)
    yol = yay_yolu((0, 0, 0), 0.08, a0, a0 + rnd.uniform(1.5, 2.6), n=8, kirik_sapma=0.4, tohum=i, z_fn=lambda u, i=i: 0.05 * (u - 0.5) * (i - 1), ara=2)
    y.ekle(prizma(yol, sivri(0.008, 0.2, 1.0), G=0.45 if i == 0 else 0.0, B=rnd.random(), r0=0.0, r1=1.0, A=0.1))
y.kur("sert_eklem")

y = YapA()
rnd = random.Random(33)
for i, (x, z) in enumerate(((0.2, 1.42), (-0.2, 1.42), (0.12, 0.95), (-0.12, 0.95), (0.1, 0.5), (-0.1, 0.5), (0.25, 1.25), (-0.25, 1.25))):
    p0 = Vector((x, -0.12, z))
    L = rnd.uniform(0.7, 1.2) if i < 4 else rnd.uniform(0.4, 0.7)
    p1 = p0 + Vector((x * 0.6, -L, rnd.uniform(-0.05, 0.12)))
    yol = zikzak(p0, p1, kirik=4, sapma=0.1, tohum=rnd.randint(0, 999), ara=2)
    y.ekle(prizma(yol, sivri(0.022 if i < 4 else 0.012, 0.05, 1.0), G=1.0 if i < 2 else 0.45, B=rnd.random(), r0=0.0, r1=1.0,
                  A=lambda u: 0.05 + 0.4 * (1 - u)))
y.kur("sert_kuyruk")

y = YapA()
rnd = random.Random(43)
for i in range(8):
    q = i / 8 * math.tau + rnd.uniform(-0.2, 0.2)
    d = Vector((math.cos(q), math.sin(q), 0))
    p0 = d * 0.25 + Vector((0, 0, 0.03))
    yol = zikzak(p0, p0 + d * rnd.uniform(0.6, 1.0), kirik=3, sapma=0.2, tohum=i, ara=2, yan=Vector((0, 0, 1)).cross(d), duzlem=True)
    y.ekle(prizma(yol, sivri(0.025, 0.1, 1.0), G=1.0 if i % 2 == 0 else 0.45, B=rnd.random(), r0=0.0, r1=1.0, yassi=0.4, yan=(0, 0, 1),
                  A=lambda u: 0.2 + 0.4 * (1 - u)))
y.kur("sert_giris")

disa_aktar(ID, seviye=0)
print("UCGEN", ucgen_say())

if "--onizle" in sys.argv:
    import bpy
    obs = {o.name: o for o in bpy.context.scene.objects if o.type == 'MESH'}
    boya({"sert_": "A"})
    zemin(30)
    E = {"kalca": (0, 0, 0.95), "boyun": (0, 0.02, 1.45), "bas": (0, 0.03, 1.62), "omuz_R": (0.2, 0, 1.4), "dirsek_R": (0.32, 0.05, 1.1),
         "el_R": (0.32, 0.12, 0.85), "omuz_L": (-0.2, 0, 1.4), "dirsek_L": (-0.32, 0.05, 1.1), "el_L": (-0.32, 0.12, 0.85),
         "diz_R": (0.14, 0.05, 0.5), "ayak_R": (0.16, 0, 0.02), "diz_L": (-0.14, 0.05, 0.5), "ayak_L": (-0.16, 0, 0.02)}
    insan(E)
    o = obs["sert_omuz"]; o.location = (0.2, 0, 1.4)
    o2 = o.copy(); o2.data = o.data; bpy.context.scene.collection.objects.link(o2); o2.location = (-0.2, 0, 1.4); o2.scale = (-1, 1, 1)
    obs["sert_kalca"].location = (0, 0, 0.95)
    e = obs["sert_eklem"]
    for i, p in enumerate(((0.32, 0.05, 1.1), (-0.32, 0.05, 1.1), (0.14, 0.05, 0.5), (-0.14, 0.05, 0.5))):
        ee = e.copy(); ee.data = e.data; bpy.context.scene.collection.objects.link(ee); ee.location = p; ee.rotation_euler = (0, 0, i * 1.3)
    e.hide_render = True
    cam = render_ayar(1280, 720)
    for gece in (False, True):
        isik_kur(gece, el_isik=(0, -0.3, 1.2))
        for ad, loc, hedef, lens in [("on", (0.8, 3.4, 1.3), (0, 0, 1.0), 35), ("yan", (3.4, -0.6, 1.4), (0, -0.4, 1.0), 35)]:
            kamera(cam, loc, hedef, lens=lens)
            cek("BLENDER_%s_%s_%s" % (ID, ad, "gece" if gece else "gunduz"))
    print("ONIZLEME tamam")
