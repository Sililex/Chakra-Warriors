# Raiton: Bakurai v2 (Raiton rehberi kart 084, palet G): gecikmeli yer altı elektrik yükü.
# Parçalar: elden yere atılan kanal (at, +Y 0..1), zemine gömülen parlak düğüm (dugum), yüzeyde nabız atan ince çatlaklar (catlak, yarıçap 1),
# patlamada yukarı fırlayan elektrik (patla), aşağıdan açılan zemin plakaları (kaya_ac: pahlı, dışa yatık halka), uçan taşlar, krater izi.
# Çıkış: godot/data/fx_raiton_bakurai.bin
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
from r81_90_yardim import *

basla(84)
rnd = random.Random(84)

# 1) atış kanalı (birim boy)
y = Y2()
simsek(y, (0, 0, 0), (0, 1.0, 0), 0.07, rnd, n=8, sapma=0.07, G=1.0, dal=2, dal_boy=0.15)
y.kur("at", sert=True)

# 2) düğüm: sıkı kırık yumak (yarıçap ~0.35)
y = Y2()
for k in range(7):
    a = k / 7 * math.tau
    pts = []
    for i in range(7):
        b = a + i * 0.7
        rr = 0.3 * (0.6 + 0.4 * math.sin(i * 1.9 + k))
        pts.append(Vector((math.cos(b) * rr, math.sin(b) * rr * 0.8, 0.25 * math.sin(i * 1.3 + k * 2.1))))
    y.ekle(kanal(y, pts, 0.07, 0.04, 1.0 if k < 3 else 0.5, k / 7))
y.kur("dugum", sert=True)

# 3) yüzey çatlakları: merkezden 9 kırık ışın + aralarda kısa yay parçaları (yere yatık, yarıçap 1)
y = Y2()
for k in range(9):
    a = k / 9 * math.tau + rnd.uniform(-0.2, 0.2)
    pts = [Vector((0, 0, 0.02))]
    r = 0.0
    aa = a
    while r < 1.0:
        r = min(1.0, r + rnd.uniform(0.12, 0.2))
        aa += rnd.uniform(-0.3, 0.3)
        pts.append(Vector((math.cos(aa) * r, math.sin(aa) * r, 0.02)))
    y.ekle(kanal(y, pts, 0.07, 0.025, 1.0 if k % 3 == 0 else 0.6, k / 9, yassi=Vector((0, 0, 1))))
for k in range(6):
    a0 = rnd.uniform(0, math.tau); rr = rnd.uniform(0.45, 0.8)
    pts = [Vector((math.cos(a0 + i * 0.12) * rr * rnd.uniform(0.95, 1.05), math.sin(a0 + i * 0.12) * rr * rnd.uniform(0.95, 1.05), 0.02)) for i in range(5)]
    y.ekle(kanal(y, pts, 0.03, 0.015, 0.3, 0.7, yassi=Vector((0, 0, 1))))
y.kur("catlak", sert=True)

# 4) patlama elektriği: yerden yukarı ve dışa 7 kalın kol (3-4 m) + kısa yan dallar
y = Y2()
for k in range(7):
    a = k / 7 * math.tau + rnd.uniform(-0.25, 0.25)
    q = Vector((math.cos(a) * rnd.uniform(1.0, 2.2), math.sin(a) * rnd.uniform(1.0, 2.2), rnd.uniform(2.4, 4.0)))
    simsek(y, (math.cos(a) * 0.3, math.sin(a) * 0.3, 0.0), q, 0.26 if k % 2 == 0 else 0.17, rnd, n=7, sapma=0.13,
           G=1.0 if k % 2 == 0 else 0.6, dal=2, dal_boy=0.3)
y.kur("patla", sert=True)

# 5) aşağıdan açılan zemin plakaları: merkez çevresinde 7 pahlı levha, dışa yatık (yarıçap ~1.6), tek mesh
plak = []
for k in range(7):
    a = k / 7 * math.tau + rnd.uniform(-0.15, 0.15)
    ob = tas("plaka%d" % k, (0.7, 0.45, 0.32), rnd, basik=0.6, pah=0.12)
    ob.rotation_euler = (math.radians(rnd.uniform(25, 45)), 0, a - math.pi / 2)
    ob.location = (math.cos(a) * 1.3, math.sin(a) * 1.3, -0.05)
    plak.append(ob)
bpy.ops.object.select_all(action='DESELECT')
for ob in plak:
    ob.select_set(True)
bpy.context.view_layer.objects.active = plak[0]
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bpy.ops.object.join()
plak[0].name = "kaya_ac"
plak[0]["sert"] = 1

# 6) uçan taşlar
for k in range(3):
    tas("tas%d" % k, (0.3 - k * 0.06, 0.24 - k * 0.05, 0.2 - k * 0.04), rnd)

disa_aktar("raiton_bakurai", {"iz": catlak_dokusu(192, 84, kol=9, leke=0.42, renk=(0.06, 0.07, 0.1))})
if "--onizle" in sys.argv:
    T3 = ["A39C92", "6B655F", "36322F"]
    onizle2("raiton_bakurai", "G",
            yerlesim={"at": (-3, 0, 1), "dugum": (-1.5, 0, 0.5), "catlak": (0.5, 0, 0), "patla": (4.5, 0, 0), "kaya_ac": (4.5, 0, 0), "tas0": (8, 0, 0.2), "tas1": (8.6, 0, 0.2), "tas2": (9.1, 0, 0.2)},
            govde={"kaya_ac": T3, "tas0": T3, "tas1": T3, "tas2": T3},
            acilar=[("yan", (3, -14, 2.5), (3, 0, 1.4), 13.5), ("capraz", (10, -8, 7), (3, 0, 0.5), 13.0)])
