# Raiton v2 kart 008 · Chidori Eisō (chidori_eiso) — elden uzayan ince ve sert Chidori mızrağı.
# Rehber: ön kol hedef çizgisinde, parmaklar yan yana; avuçtaki dallar tek eksende gerilir, gövde ince kalır, uca yakın kısa çatallar
# titreşir; geçerli temaslarda dar çapraz kıvılcım, bitişte uç ele çekilir. Kök sürekli ele bağlı. Mesafe kısalınca damar sıkıştırılmaz:
# gövde gerçek boyda (18 m) üretildi, oyunda kökten uca açılış (R) gerçek boya kırpılır; uç parçası kesik yeri örter.
# Parçalar (+Y ileri):
#   sert_topla   avuçta tek eksende gerilmiş paralel teller (köken avuç)
#   sert_govde   18 m ince sert mızrak gövdesi (R = mesafe / 18) + çevresinde iki ince lif
#   sert_catal   uca yakın kısa çatallar (köken uç; 1.2 m geriye dağılır)
#   sert_uc      sivri uç (köken uç)
#   sert_capraz  dar çapraz kıvılcım (temas)
# Doku: uc_iz
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
from r01_yardim import *
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import basla, disa_aktar
from mathutils import Vector

ID = "chidori_eiso"
basla(808)
L = 18.0

y = YapA()
rnd = random.Random(8)
for i in range(8):
    x = rnd.uniform(-0.045, 0.045)
    z = rnd.uniform(-0.03, 0.03)
    p0 = Vector((x * 1.4, -0.05, z * 1.4))
    p1 = Vector((x * 0.4, rnd.uniform(0.25, 0.42) if i < 3 else rnd.uniform(0.14, 0.26), z * 0.4))
    yol = zikzak(p0, p1, kirik=4, sapma=0.12, tohum=rnd.randint(0, 999), ara=2)
    y.ekle(prizma(yol, sivri(0.014 if i < 3 else 0.008, 0.1, 1.0), G=1.0 if i < 3 else 0.45, B=rnd.random(), r0=0.0, r1=1.0,
                  A=lambda u: 0.3 + 0.5 * (1 - u)))
y.kur("sert_topla")

y = YapA()
ana = zikzak(Vector((0, 0, 0)), Vector((0, L, 0)), kirik=30, sapma=0.0035, tohum=3, ara=2)
y.ekle(prizma(ana, lambda u: 0.036 - 0.014 * u, G=1.0, B=0.2, r0=0.0, r1=1.0, kapa=False, A=0.8))
for j in range(2):
    lif = []
    for k, p in enumerate(ana):
        u = k / (len(ana) - 1)
        a = u * L * 2.2 + j * math.pi
        lif.append(p + Vector((math.cos(a) * 0.05, 0, math.sin(a) * 0.05)) * (1.0 + 0.6 * math.sin(u * 37 + j)))
    y.ekle(prizma(lif, lambda u: 0.008, G=0.0, B=0.6 + 0.2 * j, r0=0.0, r1=1.0, kapa=False, A=0.1))
y.kur("sert_govde")

y = YapA()
rnd = random.Random(19)
for i in range(6):
    yy = -rnd.uniform(0.15, 1.2)
    p0 = Vector((0, yy, 0))
    a = rnd.uniform(0, math.tau)
    d = Vector((math.cos(a), rnd.uniform(-0.3, 0.5), math.sin(a))).normalized()
    yol = zikzak(p0, p0 + d * rnd.uniform(0.18, 0.38), kirik=3, sapma=0.3, tohum=rnd.randint(0, 999), ara=2)
    y.ekle(prizma(yol, sivri(0.012, 0.1, 1.0), G=0.45 if i < 3 else 0.0, B=rnd.random(), r0=0.0, r1=1.0, A=lambda u: 0.2 + 0.4 * (1 - u)))
y.kur("sert_catal")

y = YapA()
yol = [Vector((0, -0.05 + 0.4 * k / 6, 0)) for k in range(7)]
y.ekle(prizma(yol, lambda u: 0.03 * (1 - u) ** 1.2 + 0.002, G=1.0, B=0.1, r0=0.0, r1=1.0, uc=0.08, A=1.0))
y.kur("sert_uc")

y = YapA()
for i, a in enumerate((0.6, -0.6)):
    d = Vector((math.cos(a), 0, math.sin(a)))
    yol = zikzak(-d * 0.32, d * 0.32, kirik=3, sapma=0.1, tohum=i, ara=2)
    y.ekle(prizma(yol, lambda u: 0.014 * (1 - abs(u * 2 - 1)) + 0.003, G=1.0, B=0.3 * i, r0=0.0, r1=0.2, A=0.5))
y.kur("sert_capraz")

uc_iz = lichtenberg(128, [(0.5, 0.5, 0.5 + math.cos(a) * 0.4, 0.5 + math.sin(a) * 0.4, 1) for a in (0.3, 1.9, 3.4, 4.8)], 13, kalin=3.0)
disa_aktar(ID, dokular={"uc_iz": uc_iz}, seviye=0)
print("UCGEN", ucgen_say())

if "--onizle" in sys.argv:
    import bpy
    obs = {o.name: o for o in bpy.context.scene.objects if o.type == 'MESH'}
    boya({"sert_": "E"})
    zemin(60)
    E = {"kalca": (0, 0, 0.95), "boyun": (0, 0.02, 1.45), "bas": (0, 0.03, 1.62), "omuz_R": (0.22, 0, 1.4), "dirsek_R": (0.3, 0.3, 1.35),
         "el_R": (0.3, 0.6, 1.35), "omuz_L": (-0.22, 0, 1.4), "dirsek_L": (-0.3, 0.1, 1.0), "el_L": (-0.3, 0.2, 0.85),
         "diz_R": (0.2, 0.1, 0.5), "ayak_R": (0.25, 0, 0.02), "diz_L": (-0.2, 0.1, 0.5), "ayak_L": (-0.25, 0, 0.02)}
    insan(E)
    AV = Vector((0.3, 0.7, 1.35))
    MZ = 9.0
    for ad in ("sert_topla", "sert_govde"):
        obs[ad].location = AV
    deger(obs["sert_govde"], yuru=MZ / L)
    obs["sert_catal"].location = AV + Vector((0, MZ, 0))
    obs["sert_uc"].location = AV + Vector((0, MZ, 0))
    obs["sert_capraz"].location = AV + Vector((0, MZ - 0.3, 0))
    cam = render_ayar(1280, 720)
    for gece in (False, True):
        isik_kur(gece, el_isik=tuple(AV))
        for ad, loc, hedef, lens in [("yan", (5.5, 4.5, 1.6), (0.3, 4.8, 1.3), 30), ("arka", (1.4, -2.6, 2.0), (0.3, 6.0, 1.3), 35),
                                     ("uc", (1.6, 8.0, 1.9), (0.3, 9.4, 1.35), 45)]:
            kamera(cam, loc, hedef, lens=lens)
            cek("BLENDER_%s_%s_%s" % (ID, ad, "gece" if gece else "gunduz"))
    print("ONIZLEME tamam")
