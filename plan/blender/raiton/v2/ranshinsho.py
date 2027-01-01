# Raiton v2 kart 005 · Ranshinshō (ranshinsho) — temasla yönü karışan sinir darbeleri.
# Rehber: açık el hedefe yaklaşır, parmak uçları sırayla aydınlanır; omuzdan çapraz dize, kalçadan ters bileğe kısa kesintili damarlar
# yürür; kontrol geri gelirken çapraz çizgiler söner. Görsel hedefin durumuna bağlı (arınma / erken kurtulmada hemen söner).
# Parçalar:
#   sert_parmak  beş parmak ucu kıvılcımı (köken avuç, +Y ileri); R parmak sırasıyla kademeli (oyunda sırayla yanar)
#   sert_capraz  hedef bedeninde iki çapraz kesintili damar hattı (köken ayak, 1.75 m): sağ omuz → sol diz, sol kalça → sağ bilek;
#                 R hat boyunca (oyunda damarlar yürür)
#   sert_titre   yavaşlama süresince kalan seyrek, ince kesikler (aynı hatların yarısı)
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
from r01_yardim import *
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import basla, disa_aktar
from mathutils import Vector

ID = "ranshinsho"
basla(505)

y = YapA()
rnd = random.Random(5)
for i in range(5):
    x = -0.045 + i * 0.0225
    uc = Vector((x, 0.09 + 0.02 * math.sin(math.pi * i / 4), 0.0))
    d = Vector((x * 2.5, 1.0, rnd.uniform(-0.1, 0.1))).normalized()
    yol = zikzak(uc, uc + d * rnd.uniform(0.09, 0.14), kirik=3, sapma=0.3, tohum=i, ara=2)
    y.ekle(prizma(yol, sivri(0.006, 0.15, 1.0), G=0.45, B=rnd.random(), r0=i * 0.2, r1=i * 0.2 + 0.18, A=lambda u: 0.3 + 0.4 * (1 - u)))
    # parmak ucunda küçük üç uçlu çentik
    for j in range(2):
        q = rnd.uniform(0, math.tau)
        dd = Vector((math.cos(q), 0.4, math.sin(q))).normalized()
        yy = zikzak(uc, uc + dd * 0.035, kirik=2, sapma=0.3, tohum=i * 7 + j, ara=1)
        y.ekle(prizma(yy, sivri(0.003, 0.2, 1.0), G=0.0, B=rnd.random(), r0=i * 0.2, r1=i * 0.2 + 0.1, A=0.1))
y.kur("sert_parmak")


def hat(a, b, on, seyrek, tohum, kalin):
    """a → b bedenin önünde (on: +Y kayma) kesintili kısa damarlar"""
    y = YapA()
    rnd = random.Random(tohum)
    a, b = Vector(a), Vector(b)
    n = 9
    for k in range(n):
        if seyrek and k % 2:
            continue
        u0 = k / n
        u1 = u0 + 0.62 / n
        p0 = a.lerp(b, u0) + Vector((0, on, 0))
        p1 = a.lerp(b, u1) + Vector((0, on, 0))
        # gövde yüzeyine yakın kalsın: orta kısım hafif öne şişer
        yol = zikzak(p0, p1, kirik=3, sapma=0.25, tohum=rnd.randint(0, 999), ara=2, yan=Vector((0, 1, 0)))
        yol = [p + Vector((0, 0.03 * math.sin(math.pi * i / (len(yol) - 1)), 0)) for i, p in enumerate(yol)]
        y.ekle(prizma(yol, lambda u: kalin * (0.5 + 0.5 * math.sin(math.pi * u)) + 0.002, G=0.45 if not seyrek else 0.0, B=rnd.random(),
                      r0=u0, r1=u1, A=lambda u: 0.15 + 0.3 * math.sin(math.pi * u)))
    return y


for ad, seyrek, k in (("sert_capraz", False, 0.011), ("sert_titre", True, 0.006)):
    y = YapA()
    y.ekle(hat((0.2, 0, 1.42), (-0.12, 0.02, 0.5), 0.16, seyrek, 1, k))     # sağ omuz → sol diz (ön)
    y.ekle(hat((-0.13, 0, 0.95), (0.32, 0.05, 0.85), 0.17, seyrek, 2, k))   # sol kalça → sağ bilek (ön)
    y.ekle(hat((0.2, 0, 1.42), (-0.12, 0.02, 0.5), -0.15, seyrek, 3, k))    # arka
    y.ekle(hat((-0.13, 0, 0.95), (0.32, 0.05, 0.85), -0.15, seyrek, 4, k))
    y.kur(ad)

disa_aktar(ID, seviye=0)
print("UCGEN", ucgen_say())

if "--onizle" in sys.argv:
    import bpy
    obs = {o.name: o for o in bpy.context.scene.objects if o.type == 'MESH'}
    boya({"sert_": "E"})
    zemin(30)
    E = {"kalca": (0, 0, 0.95), "boyun": (0, 0.02, 1.45), "bas": (0, 0.03, 1.62), "omuz_R": (0.22, 0, 1.4), "dirsek_R": (0.32, 0.05, 1.1),
         "el_R": (0.32, 0.05, 0.85), "omuz_L": (-0.22, 0, 1.4), "dirsek_L": (-0.3, 0.05, 1.1), "el_L": (-0.32, 0.05, 0.85),
         "diz_R": (0.14, 0.02, 0.5), "ayak_R": (0.16, 0, 0.02), "diz_L": (-0.12, 0.02, 0.5), "ayak_L": (-0.16, 0, 0.02)}
    insan(E)
    obs["sert_titre"].hide_render = True
    obs["sert_parmak"].location = (0.0, 0.75, 1.25)
    obs["sert_parmak"].rotation_euler = (0, 0, math.pi)
    deger(obs["sert_capraz"], yuru=0.8)
    cam = render_ayar(1280, 720)
    for gece in (False, True):
        isik_kur(gece, el_isik=(0, 0.6, 1.3))
        for ad, loc, hedef, lens in [("on", (0.6, 3.2, 1.3), (0, 0, 1.0), 40), ("parmak", (0.5, 1.4, 1.45), (0, 0.65, 1.25), 60)]:
            kamera(cam, loc, hedef, lens=lens)
            cek("BLENDER_%s_%s_%s" % (ID, ad, "gece" if gece else "gunduz"))
    print("ONIZLEME tamam")
