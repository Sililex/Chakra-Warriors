# Raiton v2 kart 004 · Kuroi Kaminari (kuroi_kaminari) — koyu omurgalı delici şimşek (palet B).
# Rehber: bilek hedefe kilitlenir, çevresindeki ince ışık içe çekilir; siyah ana kanalın TEK kenarında buz mavisi kırıklar ilerler, hat hedef
# sonrasında sürer; temasta ince açık yarık belirir, kara kollar yönünü korur. Gece de kara çekirdek ayrı seçilmeli.
# Parçalar (+Y ileri):
#   sert_el       bileğe içe çekilen ince ışık çizgileri (R: 0 dışta → 1 bilekte; oyunda içe doğru açılır)
#   sert_isin     22 m kara ana kanal (gerçek boy: eskisi gibi uzatılmaz)
#   sert_kenar    kanalın tek (sağ-üst) kenarı boyunca buz mavisi kırık çizgi
#   sert_yarik    temasta ince açık dik yarık (köken temas)
#   sert_karakol  temasta ileri dönük kara kollar (köken temas)
# Doku: kara_iz
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
from r01_yardim import *
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import basla, disa_aktar
from mathutils import Vector

ID = "kuroi_kaminari"
basla(404)
L = 22.0
KARA = ["090B16", "202344", "2E3462"]
ACIK = ["202344", "B9E6FF", "F2FBFF"]

y = YapA()
rnd = random.Random(4)
for i in range(9):
    a = rnd.uniform(0, math.tau)
    e = rnd.uniform(-0.6, 0.8)
    d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e) * 0.7 - 0.25, math.sin(e))).normalized()
    p0 = d * rnd.uniform(0.35, 0.55)
    yol = zikzak(p0, d * 0.03, kirik=3, sapma=0.2, tohum=rnd.randint(0, 999), ara=2)
    y.ekle(prizma(yol, lambda u: 0.004 + 0.006 * u, G=0.45 if i < 3 else 0.0, B=rnd.random(), r0=0.0, r1=1.0, A=lambda u: 0.2 + 0.5 * u))
y.kur("sert_el")

y = YapA()
ana = zikzak(Vector((0, 0, 0)), Vector((0, L, 0)), kirik=24, sapma=0.006, tohum=9, ara=2)
y.ekle(prizma(ana, lambda u: 0.1 * (0.55 + 0.45 * min(1.0, u * 8)) * (1.0 - 0.35 * u), G=1.0, B=0.2, r0=0.0, r1=1.0, uc=0.4, A=0.9, kenar=4, sirt=0.15))
y.kur("sert_isin")

y = YapA()
rnd = random.Random(14)
kenar = []
for k, p in enumerate(ana):
    u = k / (len(ana) - 1)
    w = 0.1 * (0.55 + 0.45 * min(1.0, u * 8)) * (1.0 - 0.35 * u)
    kenar.append(p + Vector((w * 0.95, 0, w * 0.55)))
# kenar boyunca kopuk kırıklar: 14 parça, aralıklı (tek taraf)
n = len(kenar)
for j in range(14):
    a = int(j / 14 * (n - 1))
    b = min(n - 1, a + max(2, int((n - 1) / 14 * 0.75)))
    parca = kenar[a:b + 1]
    yy = []
    for i in range(len(parca) - 1):
        yy += zikzak(parca[i], parca[i + 1], kirik=2, sapma=0.25, tohum=rnd.randint(0, 999), ara=1, yan=Vector((1, 0, 0.5)))[:-1]
    yy.append(parca[-1])
    if len(yy) < 2:
        continue
    y.ekle(prizma(yy, lambda u: 0.022 * (0.4 + 0.6 * math.sin(math.pi * u)) + 0.004, G=0.45, B=rnd.random(), r0=a / (n - 1), r1=b / (n - 1), A=0.2))
    # öne kırık diş
    p = parca[len(parca) // 2]
    yy2 = zikzak(p, p + Vector((0.18, 0.45, 0.1)), kirik=2, sapma=0.3, tohum=j, ara=2)
    y.ekle(prizma(yy2, sivri(0.012, 0.1, 1.0), G=0.0, B=rnd.random(), r0=a / (n - 1), r1=b / (n - 1), A=0.05))
y.kur("sert_kenar")

y = YapA()
yol = zikzak(Vector((0, 0, -0.55)), Vector((0, 0, 0.55)), kirik=4, sapma=0.05, tohum=3, ara=2)
y.ekle(prizma(yol, lambda u: 0.022 * math.sin(math.pi * u) + 0.002, G=1.0, B=0.4, r0=0.0, r1=0.3, A=0.6))
y.kur("sert_yarik")

y = YapA()
rnd = random.Random(24)
for i in range(5):
    a = rnd.uniform(-0.9, 0.9)
    e = rnd.uniform(-0.5, 0.5)
    d = Vector((math.sin(a), math.cos(a), math.sin(e))).normalized()
    yol = zikzak(Vector((0, 0, 0)), d * rnd.uniform(0.6, 1.1), kirik=3, sapma=0.18, tohum=rnd.randint(0, 999), ara=2)
    y.ekle(prizma(yol, sivri(0.04, 0.1, 1.0), G=1.0 if i < 2 else 0.45, B=rnd.random(), r0=0.0, r1=1.0, A=lambda u: 0.3 + 0.4 * (1 - u)))
y.kur("sert_karakol")

kara_iz = lichtenberg(192, [(0.5, 0.5, 0.5 + math.cos(a) * 0.42, 0.5 + math.sin(a) * 0.42, 2) for a in (0.2, 1.5, 2.6, 3.9, 5.1)], 31,
                      koyu=(0.02, 0.02, 0.04), kenar=(0.08, 0.08, 0.14), damar=(0.62, 0.82, 1.0), kalin=5.0, damar_oran=0.22)
disa_aktar(ID, dokular={"kara_iz": kara_iz}, seviye=0)
print("UCGEN", ucgen_say())

if "--onizle" in sys.argv:
    import bpy
    obs = {o.name: o for o in bpy.context.scene.objects if o.type == 'MESH'}
    boya({"sert_el": "B", "sert_isin": KARA, "sert_karakol": KARA, "sert_kenar": ACIK, "sert_yarik": ACIK})
    zemin(60)
    E = {"kalca": (0, 0, 0.95), "boyun": (0, 0.02, 1.45), "bas": (0, 0.03, 1.62), "omuz_R": (0.22, 0, 1.4), "dirsek_R": (0.3, 0.3, 1.35),
         "el_R": (0.3, 0.6, 1.35), "omuz_L": (-0.22, 0, 1.4), "dirsek_L": (-0.3, 0.1, 1.0), "el_L": (-0.3, 0.2, 0.85),
         "diz_R": (0.2, 0.1, 0.5), "ayak_R": (0.25, 0, 0.02), "diz_L": (-0.2, 0.1, 0.5), "ayak_L": (-0.25, 0, 0.02)}
    insan(E)
    AV = Vector((0.3, 0.65, 1.35))
    for ad in ("sert_el", "sert_isin", "sert_kenar"):
        obs[ad].location = AV
    deger(obs["sert_kenar"], yuru=0.7)
    obs["sert_yarik"].location = AV + Vector((0, 9, 0))
    obs["sert_karakol"].location = AV + Vector((0, 9.1, 0))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.25, depth=1.7, location=(AV.x, AV.y + 9.0, 0.85))
    bpy.context.active_object.name = "_hedef"
    bpy.context.active_object.data.materials.append(duz_mat("_h", "7A5A50"))
    cam = render_ayar(1280, 720)
    for gece in (False, True):
        isik_kur(gece, el_isik=tuple(AV))
        for ad, loc, hedef, lens in [("capraz", (5.5, -2.5, 3.0), (0.3, 7.0, 1.2), 30), ("yakin", (2.2, 7.0, 1.9), (0.3, 9.0, 1.3), 40)]:
            kamera(cam, loc, hedef, lens=lens)
            cek("BLENDER_%s_%s_%s" % (ID, ad, "gece" if gece else "gunduz"))
    print("ONIZLEME tamam")
