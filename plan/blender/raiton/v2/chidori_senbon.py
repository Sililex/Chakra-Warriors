# Raiton v2 kart 007 · Chidori Senbon (chidori_senbon) — yelpaze biçimli ince elektrik iğneleri.
# Rehber: yüklü avuç yana açılır; uzun düz gövdelerin arkasında yalnız tabanda kısa zikzaklar, her iğnenin burnu ayrı; isabet noktasında
# iğne boyu çizgi içeri kapanır. Geniş ışık levhasına dönüşmemeli; uzakta yan dallar kalkar, ayrı çekirdekler kalır.
# Parçalar:
#   sert_yuk         avuçta yana açılmış yelpaze yük (köken avuç, +Y ileri, yelpaze yatay)
#   sert_igne        iğne: burun köken önünde (+Y 0.12), düz gövde 1.0 m geriye, tabanda üç kısa zikzak
#   sert_igne_uzak   yalnız düz gövde + burun (uzak görünüş)
#   sert_vur         isabette içeri kapanan iğne boyu çizgi (köken isabet, çizgi -Y yönünde 0.9 m) + dar dört uçlu çentik
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
from r01_yardim import *
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import basla, disa_aktar
from mathutils import Vector

ID = "chidori_senbon"
basla(707)

y = YapA()
rnd = random.Random(7)
for i in range(9):
    q = math.radians(-62 + i * 15.5 + rnd.uniform(-4, 4))
    d = Vector((math.sin(q), math.cos(q), rnd.uniform(-0.08, 0.08))).normalized()
    L = rnd.uniform(0.22, 0.38) if i % 2 == 0 else rnd.uniform(0.14, 0.24)
    yol = zikzak(d * 0.02, d * L, kirik=3, sapma=0.2, tohum=rnd.randint(0, 999), ara=2)
    y.ekle(prizma(yol, sivri(0.016 if i % 2 == 0 else 0.009, 0.1, 1.0), G=1.0 if i % 2 == 0 else 0.45, B=rnd.random(), r0=0.0, r1=1.0,
                  A=lambda u: 0.3 + 0.5 * (1 - u)))
for i in range(4):
    a = rnd.uniform(0, math.tau)
    d = Vector((math.cos(a), math.sin(a) * 0.4, math.sin(a))).normalized()
    yol = zikzak(-d * 0.05, d * 0.05, kirik=2, sapma=0.3, tohum=i, ara=2)
    y.ekle(prizma(yol, lambda u: 0.016, G=1.0, B=rnd.random(), r0=0.0, r1=0.1, A=1.0))
y.kur("sert_yuk")


def igne(ad, dis):
    y = YapA()
    rnd = random.Random(31)
    yol = [Vector((0, 0.12 - 1.1 * k / 10, 0)) for k in range(11)]
    yol.reverse()   # kök (taban) arkada → burun önde
    y.ekle(prizma(yol, lambda u: 0.011 + 0.006 * u * (1 - u) * 4 if u < 0.92 else 0.017 * (1 - u) / 0.08 + 0.002, G=1.0, B=0.3, r0=0.0, r1=1.0,
                  uc=0.06, A=lambda u: 0.2 + 0.8 * u, kenar=3))
    if dis:
        for i in range(3):
            p0 = Vector((0, -0.98 + i * 0.1, 0))
            a = rnd.uniform(0, math.tau)
            d = Vector((math.cos(a) * 0.8, -0.6, math.sin(a) * 0.8)).normalized()
            yy = zikzak(p0, p0 + d * rnd.uniform(0.1, 0.18), kirik=3, sapma=0.4, tohum=rnd.randint(0, 999), ara=2)
            y.ekle(prizma(yy, sivri(0.007, 0.15, 1.0), G=0.0 if i else 0.45, B=rnd.random(), r0=0.0, r1=0.2, A=0.05))
    y.kur(ad)


igne("sert_igne", True)
igne("sert_igne_uzak", False)

y = YapA()
cizgi = [Vector((0, -0.9 + 0.9 * k / 6, 0)) for k in range(7)]
y.ekle(prizma(cizgi, lambda u: 0.004 + 0.012 * u, G=1.0, B=0.1, r0=0.0, r1=1.0, A=lambda u: u))
for i in range(4):
    a = i / 4 * math.tau + 0.4
    d = Vector((math.cos(a), 0.15, math.sin(a))).normalized()
    yy = zikzak(Vector((0, 0, 0)), d * 0.16, kirik=2, sapma=0.25, tohum=i, ara=2)
    y.ekle(prizma(yy, sivri(0.01, 0.1, 1.0), G=0.45, B=0.5, r0=0.8, r1=1.0, A=0.2))
y.kur("sert_vur")

disa_aktar(ID, seviye=0)
print("UCGEN", ucgen_say())

if "--onizle" in sys.argv:
    import bpy
    obs = {o.name: o for o in bpy.context.scene.objects if o.type == 'MESH'}
    boya({"sert_": "E"})
    zemin(60)
    E = {"kalca": (0, 0, 0.95), "boyun": (0, 0.02, 1.45), "bas": (0, 0.03, 1.62), "omuz_R": (0.22, 0, 1.4), "dirsek_R": (0.45, 0.2, 1.25),
         "el_R": (0.5, 0.45, 1.25), "omuz_L": (-0.22, 0, 1.4), "dirsek_L": (-0.3, 0.1, 1.0), "el_L": (-0.3, 0.2, 0.85),
         "diz_R": (0.2, 0.1, 0.5), "ayak_R": (0.25, 0, 0.02), "diz_L": (-0.2, 0.1, 0.5), "ayak_L": (-0.25, 0, 0.02)}
    insan(E)
    AV = Vector((0.5, 0.5, 1.25))
    obs["sert_yuk"].location = AV
    # 16 iğne yelpazesi (oyundaki açılar: (k-7.5)*3.2 derece), uçuşun 0.12. sn'si (50 m/sn → 6 m)
    kaynak = obs["sert_igne"]
    for k in range(16):
        a = math.radians((k - 7.5) * 3.2)
        o = kaynak.copy(); o.data = kaynak.data
        bpy.context.scene.collection.objects.link(o)
        d = Vector((math.sin(a), math.cos(a), random.uniform(-0.05, 0.05)))
        o.location = AV + d * (6.0 + random.uniform(-0.3, 0.3))
        o.rotation_euler = d.to_track_quat('Y', 'Z').to_euler()
    kaynak.hide_render = True
    obs["sert_igne_uzak"].hide_render = True
    obs["sert_vur"].location = (1.0, 9.5, 1.2)
    cam = render_ayar(1280, 720)
    for gece in (False, True):
        isik_kur(gece, el_isik=tuple(AV))
        for ad, loc, hedef, lens in [("ust", (0.5, 4.5, 12), (0.5, 4.5, 0), 30), ("arka", (1.6, -3.0, 2.2), (0.5, 5.0, 1.2), 30),
                                     ("yakin", (2.2, 5.0, 1.8), (0.5, 6.3, 1.25), 45)]:
            kamera(cam, loc, hedef, lens=lens)
            cek("BLENDER_%s_%s_%s" % (ID, ad, "gece" if gece else "gunduz"))
    print("ONIZLEME tamam")
