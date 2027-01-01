# Raiton v2 kart 009 · Raiton: Sōrei no Kane (sorei_no_kane) — zeminde üç cenaze çanı halkası.
# Rehber: avuç yere vurulur; kırık kenarlı çemberler aynı merkezden birbirini izler, ön kenar açık, arka iz ince; hedefe ulaşan çevre
# kısa bir dik çentik çıkarır. Halkalar 0.20 / 0.52 / 0.84 sn, her biri 0.30 sn'de yayılır.
# Parçalar (köken yer merkezi):
#   sert_vurus   avucun vurduğu yerden kısa dik kıymıklar (çan tokmağı)
#   sert_halka   yere yatık kırık halka, tasarım yarıçapı 6 m (oyunda 0.8 + k·span'e ölçeklenir): kalın açık ön kenar + iki ince arka iz
#   sert_centik  hedefe ulaşan çevrenin dik çentiği (yerden 1.3 m)
# Doku: can (üç kırık halka yanığı)
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
from r01_yardim import *
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import basla, disa_aktar
from mathutils import Vector

ID = "sorei_no_kane"
basla(909)

y = YapA()
rnd = random.Random(3)
for i in range(7):
    q = i / 7 * math.tau + rnd.uniform(-0.3, 0.3)
    r0 = rnd.uniform(0.05, 0.2)
    p0 = Vector((math.cos(q) * r0, math.sin(q) * r0, 0.02))
    up = Vector((math.cos(q) * rnd.uniform(0.2, 0.5), math.sin(q) * rnd.uniform(0.2, 0.5), 1.0)).normalized()
    L = rnd.uniform(0.55, 1.1) if i < 3 else rnd.uniform(0.3, 0.55)
    yol = zikzak(p0, p0 + up * L, kirik=3, sapma=0.18, tohum=rnd.randint(0, 999), ara=2)
    y.ekle(prizma(yol, sivri(0.035 if i < 3 else 0.02, 0.08, 1.0), G=1.0 if i < 3 else 0.45, B=rnd.random(), r0=0.0, r1=1.0, A=lambda u: 0.3 + 0.5 * (1 - u)))
y.kur("sert_vurus")

y = YapA()
RR = 6.0
for parca in range(7):
    a0 = parca / 7 * math.tau + 0.03
    a1 = a0 + math.tau / 7 - 0.06
    # ön kenar: kalın, kırık
    yol = yay_yolu((0, 0, 0.04), RR, a0, a1, n=26, kirik_sapma=0.022, tohum=10 + parca, ara=2)
    y.ekle(prizma(yol, lambda u: 0.07 * (0.6 + 0.4 * math.sin(math.pi * u)) + 0.01, G=1.0, B=parca / 7, r0=0.0, r1=0.3, yassi=0.35, yan=(0, 0, 1),
                  A=lambda u: 0.4 + 0.3 * math.sin(math.pi * u)))
    # arka izler: ince, kopuk
    for k, (rr, gg, w) in enumerate(((RR * 0.94, 0.45, 0.025), (RR * 0.87, 0.0, 0.013))):
        b0 = a0 + 0.08 * (k + 1)
        b1 = a1 - 0.06 * (k + 1)
        yol = yay_yolu((0, 0, 0.03), rr, b0, b1, n=18, kirik_sapma=0.03, tohum=40 + parca * 3 + k, ara=2)
        y.ekle(prizma(yol, lambda u, w=w: w, G=gg, B=parca / 7, r0=0.0, r1=0.3, yassi=0.35, yan=(0, 0, 1), A=0.05 * (1 - k)))
    # çevreden dışa kısa diş (kırık kenar)
    for j in range(2):
        q = a0 + (a1 - a0) * (0.3 + 0.4 * j)
        p = Vector((math.cos(q) * RR, math.sin(q) * RR, 0.04))
        d = Vector((math.cos(q + 0.3), math.sin(q + 0.3), 0))
        yy = zikzak(p, p + d * 0.45, kirik=2, sapma=0.3, tohum=parca * 5 + j, ara=2, yan=Vector((0, 0, 1)).cross(d), duzlem=True)
        y.ekle(prizma(yy, sivri(0.03, 0.1, 1.0), G=0.45, B=0.5, r0=0.1, r1=0.3, yassi=0.35, yan=(0, 0, 1), A=0.1))
y.kur("sert_halka")

y = YapA()
yol = zikzak(Vector((0, 0, 0)), Vector((0, 0, 1.35)), kirik=4, sapma=0.12, tohum=5, ara=3)
y.ekle(prizma(yol, lambda u: 0.05 * (1 - u) + 0.006, G=1.0, B=0.2, r0=0.0, r1=1.0, uc=0.1, A=lambda u: 0.5 + 0.4 * (1 - u)))
dallar(y, yol, 3, 0.35, 0.016, 17, G=0.45, u_ara=(0.2, 0.7), ac=(35, 60), kirik=2)
y.kur("sert_centik")

kollar = []
for rr, n in ((0.2, 10), (0.3, 14), (0.42, 18)):
    for i in range(n):
        if i % 4 == 3:
            continue   # kırık halka
        a0 = i / n * math.tau
        a1 = (i + 1) / n * math.tau
        kollar.append((0.5 + math.cos(a0) * rr, 0.5 + math.sin(a0) * rr, 0.5 + math.cos(a1) * rr, 0.5 + math.sin(a1) * rr, 0))
can = lichtenberg(256, kollar, 21, kalin=3.0, damar_oran=0.3)
disa_aktar(ID, dokular={"can": can}, seviye=0)
print("UCGEN", ucgen_say())

if "--onizle" in sys.argv:
    import bpy
    E = {"kalca": (0, -0.1, 0.62), "boyun": (0, 0.25, 1.1), "bas": (0, 0.35, 1.22), "omuz_R": (0.2, 0.2, 1.05), "dirsek_R": (0.2, 0.35, 0.6),
         "el_R": (0.12, 0.42, 0.05), "omuz_L": (-0.2, 0.2, 1.05), "dirsek_L": (-0.2, 0.35, 0.6), "el_L": (-0.12, 0.42, 0.05),
         "diz_R": (0.22, 0.35, 0.4), "ayak_R": (0.25, 0.05, 0.02), "diz_L": (-0.22, -0.2, 0.3), "ayak_L": (-0.25, -0.5, 0.02)}
    obs = {o.name: o for o in bpy.context.scene.objects if o.type == 'MESH'}
    boya({"sert_": "E"})
    zemin(50)
    insan(E)
    obs["sert_vurus"].location = (0, 0.42, 0)
    obs["sert_centik"].location = (4.2, 3.0, 0)
    import copy
    h2 = obs["sert_halka"].copy(); h2.data = obs["sert_halka"].data.copy(); bpy.context.scene.collection.objects.link(h2)
    h2.data.materials.clear(); h2.data.materials.append(simsek_mat("h2", "E"))
    obs["sert_halka"].scale = (0.9, 0.9, 1)
    h2.scale = (0.45, 0.45, 1); h2.rotation_euler = (0, 0, 0.7)
    deger(h2, sonum=0.35)
    cam = render_ayar(1280, 720)
    for gece in (False, True):
        isik_kur(gece, el_isik=(0, 0.4, 0.5))
        for ad, loc, hedef, lens in [("ust", (0, 0.01, 17), (0, 0, 0), 30), ("capraz", (7.5, -7.5, 4.0), (0.5, 0.5, 0.3), 30)]:
            kamera(cam, loc, hedef, lens=lens)
            cek("BLENDER_%s_%s_%s" % (ID, ad, "gece" if gece else "gunduz"))
    print("ONIZLEME tamam")
