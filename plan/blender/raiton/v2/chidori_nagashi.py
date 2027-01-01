# Raiton v2 kart 006 · Chidori Nagashi (chidori_nagashi) — tüm bedenden boşalan yoğun Chidori ağı.
# Rehber: boyun, dirsek ve dizden bağımsız çatallar; yakındaki gövdelere atlayan köprülerin ortası bükülür; felçte hedef eklemlerinde
# küçük kırık yaylar. Standart Nagashi'den (001: kalçadan tek yıldız + halka) çoklu beden kaynağıyla ayrılır; üstten sınır (4.5 m) okunur.
# Parçalar:
#   sert_cikis0..2  bir eklemden dışa üç dallı fışkırma (köken eklem, +Y dışa)
#   sert_kopru0..2  eklemden hedefe köprü (köken eklem, +Y hedefe; boylar 1.5 / 3 / 4.5 m; ortası yukarı bükülü)
#   sert_ag         yerde ağ: dokuz ışın + iki kırık çevre (1.6 m ve 4.5 m = gerçek sınır), yere yatık şerit
#   sert_eklem      felçli hedefin eklemindeki küçük kırık yay (köken eklem)
# Doku: ag (ağ yanığı)
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
from r01_yardim import *
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import basla, disa_aktar
from mathutils import Vector

ID = "chidori_nagashi"
basla(606)

for v in range(3):
    y = YapA()
    rnd = random.Random(60 + v * 7)
    for i in range(3):
        a, b = dik_cift(Vector((0, 1, 0)))
        q = rnd.uniform(0, math.tau)
        d = (Vector((0, 1, 0)) + (a * math.cos(q) + b * math.sin(q)) * rnd.uniform(0.3, 0.9)).normalized()
        L = rnd.uniform(0.5, 0.9) if i == 0 else rnd.uniform(0.3, 0.6)
        yol = zikzak(Vector((0, 0, 0)), d * L, kirik=4, sapma=0.22, tohum=rnd.randint(0, 999), ara=3)
        k = 0.024 if i == 0 else 0.014
        y.ekle(prizma(yol, sivri(k, 0.1, 0.9), G=1.0 if i == 0 else 0.45, B=rnd.random(), r0=0.0, r1=1.0, A=lambda u: 0.3 + 0.5 * (1 - u)))
        dallar(y, yol, 2 if i == 0 else 1, L * 0.4, k * 0.45, rnd.randint(0, 999), G=0.0, u_ara=(0.3, 0.8), ac=(25, 55), kirik=2)
    y.kur("sert_cikis%d" % v)

for v, L in enumerate((1.5, 3.0, 4.5)):
    y = YapA()
    rnd = random.Random(70 + v)
    keys = [Vector((0, L * k / 6, 0.22 * L * math.sin(math.pi * k / 6))) for k in range(7)]
    yol = []
    for k in range(6):
        yol += zikzak(keys[k], keys[k + 1], kirik=2, sapma=0.2, tohum=rnd.randint(0, 999), ara=2)[:-1]
    yol.append(keys[-1])
    y.ekle(prizma(yol, lambda u: 0.026 * (0.6 + 0.4 * math.sin(math.pi * u)) + 0.004, G=1.0, B=rnd.random(), r0=0.0, r1=1.0,
                  A=lambda u: 0.4 + 0.3 * math.sin(math.pi * u)))
    dallar(y, yol, 2 + v, 0.35, 0.011, rnd.randint(0, 999), G=0.45, u_ara=(0.2, 0.8), ac=(30, 70), kirik=2)
    y.kur("sert_kopru%d" % v)

# ---------------------------------------------------------------- yerde ağ (yere yatık)
y = YapA()
rnd = random.Random(88)
Z = 0.03
ucl = []
for i in range(9):
    q = i / 9 * math.tau + rnd.uniform(-0.15, 0.15)
    d = Vector((math.cos(q), math.sin(q), 0))
    p1 = d * 4.5 + Vector((0, 0, Z))
    yol = zikzak(d * 0.45 + Vector((0, 0, Z)), p1, kirik=6, sapma=0.05, tohum=rnd.randint(0, 999), ara=2, yan=Vector((0, 0, 1)).cross(d), duzlem=True)
    y.ekle(prizma(yol, lambda u: 0.035 * (1 - 0.4 * u), G=0.45, B=rnd.random(), r0=0.0, r1=1.0, yassi=0.25, yan=(0, 0, 1), A=lambda u: 0.2 + 0.3 * (1 - u)))
for rr, gg in ((1.6, 0.0), (4.5, 1.0)):
    for i in range(9):
        a0 = i / 9 * math.tau + 0.05
        a1 = a0 + math.tau / 9 - 0.1
        yol = yay_yolu((0, 0, Z), rr, a0, a1, n=12 if rr < 2 else 20, kirik_sapma=0.05, tohum=rnd.randint(0, 999), ara=2)
        y.ekle(prizma(yol, lambda u, rr=rr: 0.03 if rr > 2 else 0.018, G=gg * 0.45, B=rnd.random(), r0=rr / 4.5 * 0.9, r1=rr / 4.5,
                      yassi=0.25, yan=(0, 0, 1), A=0.25 if rr > 2 else 0.05))
y.kur("sert_ag")

y = YapA()
rnd = random.Random(99)
for i in range(3):
    a0 = rnd.uniform(0, math.tau)
    yol = yay_yolu((0, 0, 0), 0.13, a0, a0 + rnd.uniform(1.6, 2.6), n=8, kirik_sapma=0.35, tohum=i, z_fn=lambda u, i=i: 0.06 * (u - 0.5) * (i - 1), ara=2)
    y.ekle(prizma(yol, sivri(0.01, 0.2, 1.0), G=0.45 if i == 0 else 0.0, B=rnd.random(), r0=0.0, r1=1.0, A=lambda u: 0.2 + 0.4 * (1 - u)))
y.kur("sert_eklem")

kollar = []
rr = random.Random(12)
for i in range(9):
    q = i / 9 * math.tau + rr.uniform(-0.15, 0.15)
    kollar.append((0.5 + math.cos(q) * 0.08, 0.5 + math.sin(q) * 0.08, 0.5 + math.cos(q) * 0.46, 0.5 + math.sin(q) * 0.46, 2))
ag = lichtenberg(256, kollar, 6, kalin=3.5)
disa_aktar(ID, dokular={"ag": ag}, seviye=0)
print("UCGEN", ucgen_say())

if "--onizle" in sys.argv:
    import bpy
    E = {"kalca": (0, 0, 0.95), "boyun": (0, 0.02, 1.45), "bas": (0, 0.03, 1.62), "omuz_R": (0.22, 0, 1.4), "dirsek_R": (0.48, 0.1, 1.1),
         "el_R": (0.58, 0.25, 0.9), "omuz_L": (-0.22, 0, 1.4), "dirsek_L": (-0.48, 0.1, 1.1), "el_L": (-0.58, 0.25, 0.9),
         "diz_R": (0.22, 0.12, 0.5), "ayak_R": (0.3, 0, 0.02), "diz_L": (-0.22, 0.12, 0.5), "ayak_L": (-0.3, 0, 0.02)}
    obs = {o.name: o for o in bpy.context.scene.objects if o.type == 'MESH'}
    boya({"sert_": "E"})
    zemin()
    insan(E)
    # eklem fışkırmaları
    eklem = [("sert_cikis0", (0, 0.02, 1.45), (0, 0.3, 1)), ("sert_cikis1", (0.48, 0.1, 1.1), (1, 0.2, 0.1)), ("sert_cikis2", (-0.48, 0.1, 1.1), (-1, 0.2, 0.1))]
    for ad, p, d in eklem:
        obs[ad].location = p
        obs[ad].rotation_euler = Vector(d).to_track_quat('Y', 'Z').to_euler()
    hedef = Vector((2.6, 1.6, 1.1))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.25, depth=1.7, location=(hedef.x, hedef.y, 0.85))
    bpy.context.active_object.name = "_hedef"
    bpy.context.active_object.data.materials.append(duz_mat("_h", "7A5A50"))
    a = Vector((0.48, 0.1, 1.1))
    obs["sert_kopru1"].location = a
    obs["sert_kopru1"].rotation_euler = (hedef - a).to_track_quat('Y', 'Z').to_euler()
    obs["sert_kopru1"].scale = (1, (hedef - a).length / 3.0, 1)
    obs["sert_eklem"].location = hedef + Vector((0, 0, 0.3))
    for o in ("sert_kopru0", "sert_kopru2"):
        obs[o].hide_render = True
    cam = render_ayar(1280, 720)
    for gece in (False, True):
        isik_kur(gece, el_isik=(0, 0, 1.2))
        for ad, loc, hedef_k, lens in [("ust", (0, 0.01, 15), (0, 0, 0), 30), ("capraz", (5.5, -5.5, 3.5), (0.8, 0.5, 0.8), 30)]:
            kamera(cam, loc, hedef_k, lens=lens)
            cek("BLENDER_%s_%s_%s" % (ID, ad, "gece" if gece else "gunduz"))
    print("ONIZLEME tamam")
