# Raiton v2 kart 001 · Raiton: Chidori Nagashi (raiton_nagashi) — kalça hizasından yayılan yıldız biçimli elektrik.
# Rehber: dizler açık, dirsekler gövdeden ayrık; bel hizasında kırık halka büyürken az sayıda kalın kol dışa koşar; uçlar temas eden
# rakiplerde kısa çatallara ayrılıp kapanır. Yüksekten merkez ve erişim (yarıçap 4 m) okunmalı.
# Parçalar (köken ayak, +Y = yüz yönü):
#   sert_kol    beş kalın kol: kalçadan (z 1.0) dışa, 4 m'de uçları kısa çatallara ayrılır
#   sert_halka  bel hizasında kırık halka, son boy 4 m (oyunda küçükten büyür)
#   sert_ortu   gövde örtüsü: kalçadan çıkan kısa yaylar (0.8 sn)
#   sert_uc     temas eden rakipte kısa çatal (köken temas, +Y kola paralel)
# Doku: yildiz (beş kollu yanık)
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
from r01_yardim import *
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import basla, disa_aktar
from mathutils import Vector

ID = "raiton_nagashi"
basla(101)
H = 1.0

# ---------------------------------------------------------------- beş kalın kol
y = YapA()
rnd = random.Random(5)
for i in range(5):
    q = math.radians(90) + i / 5 * math.tau + rnd.uniform(-0.25, 0.25)
    d = Vector((math.cos(q), math.sin(q), 0))
    p0 = d * 0.28 + Vector((0, 0, H))
    p1 = d * 4.0 + Vector((0, 0, H - rnd.uniform(0.25, 0.55)))
    yol = zikzak(p0, p1, kirik=6, sapma=0.07, tohum=rnd.randint(0, 999), ara=3)
    y.ekle(prizma(yol, lambda u: 0.07 * (1.0 - 0.55 * u) + 0.012, G=1.0, B=rnd.random(), r0=0.0, r1=0.85, A=lambda u: 0.5 + 0.5 * (1 - u)))
    # uçta kısa çatallar (kapanırken ilk sönenler)
    for j in range(3):
        a, b = dik_cift(d)
        dd = (d + a * rnd.uniform(-0.7, 0.7) + Vector((0, 0, rnd.uniform(-0.5, 0.4)))).normalized()
        u0 = rnd.uniform(0.78, 0.95)
        pp = yol[int(u0 * (len(yol) - 1))]
        yy = zikzak(pp, pp + dd * rnd.uniform(0.45, 0.8), kirik=3, sapma=0.2, tohum=rnd.randint(0, 999), ara=2)
        y.ekle(prizma(yy, sivri(0.028, 0.1, 1.0), G=0.45, B=rnd.random(), r0=0.85 * u0, r1=1.0, A=lambda u: 0.1 + 0.4 * (1 - u)))
    dallar(y, yol, 2, 0.9, 0.02, rnd.randint(0, 999), G=0.0, u_ara=(0.25, 0.7), ac=(30, 60), r_ana=(0.0, 0.85), kirik=3)
y.kur("sert_kol")

# ---------------------------------------------------------------- bel hizasında kırık halka (beş parça, aralıklı)
y = YapA()
for i in range(5):
    a0 = i / 5 * math.tau + 0.12
    a1 = a0 + math.tau / 5 - 0.28
    yol = yay_yolu((0, 0, H), 4.0, a0, a1, n=30, kirik_sapma=0.035, tohum=40 + i, z_fn=lambda u: 0.08 * math.sin(u * 7.0), ara=2)
    y.ekle(prizma(yol, lambda u: 0.055 * (0.55 + 0.45 * math.sin(math.pi * u)), G=0.45, B=i / 5, r0=0.0, r1=1.0, yan=(0, 0, 1),
                  A=lambda u: 0.3 + 0.3 * math.sin(math.pi * u)))
y.kur("sert_halka")

# ---------------------------------------------------------------- gövde örtüsü: kalçadan yayılan kısa yaylar
y = YapA()
rnd = random.Random(17)
for i in range(9):
    q = rnd.uniform(0, math.tau)
    z0 = rnd.uniform(0.85, 1.15)
    p0 = Vector((math.cos(q) * 0.22, math.sin(q) * 0.22, z0))
    d = Vector((math.cos(q), math.sin(q), rnd.uniform(-0.5, 0.6))).normalized()
    yol = zikzak(p0, p0 + d * rnd.uniform(0.35, 0.65), kirik=3, sapma=0.28, tohum=rnd.randint(0, 999), ara=3)
    y.ekle(prizma(yol, sivri(0.018 if i < 4 else 0.01, 0.15, 1.0), G=0.45 if i < 4 else 0.0, B=rnd.random(), r0=0.0, r1=1.0,
                  A=lambda u: 0.3 + 0.4 * (1 - u)))
y.kur("sert_ortu")

# ---------------------------------------------------------------- temasta kısa çatal
y = YapA()
rnd = random.Random(23)
for i in range(4):
    a, b = dik_cift(Vector((0, 1, 0)))
    q = rnd.uniform(0, math.tau)
    d = (Vector((0, 1, 0)) + (a * math.cos(q) + b * math.sin(q)) * rnd.uniform(0.5, 1.1)).normalized()
    yol = zikzak(Vector((0, 0, 0)), d * rnd.uniform(0.3, 0.55), kirik=3, sapma=0.25, tohum=rnd.randint(0, 999), ara=2)
    y.ekle(prizma(yol, sivri(0.022, 0.1, 1.0), G=0.45, B=rnd.random(), r0=0.0, r1=1.0, A=lambda u: 0.2 + 0.4 * (1 - u)))
y.kur("sert_uc")

kollar = []
rr = random.Random(8)
for i in range(5):
    q = math.radians(90) + i / 5 * math.tau + rr.uniform(-0.2, 0.2)
    kollar.append((0.5, 0.5, 0.5 + math.cos(q) * 0.47, 0.5 + math.sin(q) * 0.47, 3))
yildiz = lichtenberg(256, kollar, 4, kalin=5.5)
disa_aktar(ID, dokular={"yildiz": yildiz}, seviye=0)
print("UCGEN", ucgen_say())

if "--onizle" in sys.argv:
    import bpy
    E = {"kalca": (0, 0, 0.95), "boyun": (0, 0.02, 1.45), "bas": (0, 0.03, 1.62), "omuz_R": (0.22, 0, 1.4), "dirsek_R": (0.5, 0.05, 1.15),
         "el_R": (0.62, 0.1, 0.9), "omuz_L": (-0.22, 0, 1.4), "dirsek_L": (-0.5, 0.05, 1.15), "el_L": (-0.62, 0.1, 0.9),
         "diz_R": (0.28, 0.1, 0.5), "ayak_R": (0.35, 0, 0.02), "diz_L": (-0.28, 0.1, 0.5), "ayak_L": (-0.35, 0, 0.02)}
    obs = {o.name: o for o in bpy.context.scene.objects if o.type == 'MESH'}
    boya({"sert_": "E"})
    zemin()
    insan(E)
    obs["sert_uc"].location = (2.9, 2.2, 1.1)
    obs["sert_uc"].rotation_euler = (0, 0, math.radians(-50))
    cam = render_ayar(1280, 720)

    def durum(t):
        deger(obs["sert_kol"], yuru=min(2.0, t / 0.1), sonum=max(0.0, (t - 0.2) / 0.3))
        s = min(1.0, 0.15 + t / 0.12)
        obs["sert_halka"].scale = (s, s, 1)
        deger(obs["sert_halka"], yuru=2.0, sonum=max(0.0, (t - 0.14) / 0.25))
        deger(obs["sert_ortu"], yuru=min(2.0, t / 0.05), sonum=max(0.0, (t - 0.55) / 0.25))
        deger(obs["sert_uc"], yuru=min(2.0, max(0.0, t - 0.06) / 0.05), sonum=max(0.0, (t - 0.16) / 0.15))

    for gece in (False, True):
        isik_kur(gece, el_isik=(0, 0, 1.0))
        durum(0.1)
        for ad, loc, hedef, lens in [("ust", (0, 0.01, 14), (0, 0, 0), 30), ("capraz", (6.5, -6.5, 4.5), (0, 0, 0.7), 30)]:
            kamera(cam, loc, hedef, lens=lens)
            cek("BLENDER_%s_%s_%s" % (ID, ad, "gece" if gece else "gunduz"))
    isik_kur(True, el_isik=(0, 0, 1.0))
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 480, 400
    dosyalar = []
    for k, f in enumerate(range(0, 36, 3)):
        durum(f / 60.0)
        kamera(cam, (6.5, -6.5, 4.5), (0, 0, 0.7), lens=30)
        sc.render.filepath = os.path.join(klasor(), "_k_%s_%d.png" % (ID, k))
        bpy.ops.render.render(write_still=True)
        dosyalar.append(sc.render.filepath)
    serit("BLENDER_%s_kareler_normal_gece" % ID, dosyalar, sutun=6)
    print("ONIZLEME tamam")
