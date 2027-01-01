# Iwa no Yoroi v2 (Doton rehberi kart 054): kalın, üst üste binen kaya zırhı (palet A: mat gri-mavi taş, kas yönünde geniş yüzler).
# Her parça kendi kemiğinin çerçevesinde (Blender Z = kemik ekseni = Godot Y; göğüs / kalça için Blender -Y = Godot +Z = ön).
# Parçalar: gogus (UpperChest: iki göğüs levhası + alt ön levha + yan + sırt, üst üste biner), kalca (Hips: taşıyıcı kemer + ön
# sarkan iki levha), omuz (UpperArm: üç katlı apolet, yukarı açılır; boyna doğru kısa), onkol (LowerArm: üç uzun levha bileklik),
# yumruk (Hand: eklem halkası), baldir (LowerLeg: kaval levhası). Her plaka ayrı sıra (A): oyunda birer birer kapanır / dökülür.
# Ayrıca: düşen iri parça (3), yontulan küçük kırık (2). Çıkış: godot/data/fx_doton_iwa_no_yoroi.bin
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d49_56_yardim import *

basla(54)
ID = "doton_iwa_no_yoroi"


def parca(ad, plakalar):
    """plakalar: [(a0, a1, z0, z1, rx, ry, kal, ek_sozluk)] → tek nesne (her plaka kendi A sırası)"""
    obs = []
    for i, p in enumerate(plakalar):
        a0, a1, z0, z1, rx, ry, kal = p[:7]
        ek = p[7] if len(p) > 7 else {}
        bm = plaka_bm(a0, a1, z0, z1, rx, ry, kal, **ek)
        obs.append(kaya_nesne("%s_%d" % (ad, i), bm, renk=renk_plaka(i, len(plakalar))))
    return birlestir(ad, obs)


ON = -90.0   # Blender -Y = karakterin önü
parca("gogus", [
    (ON - 4, ON + 62, 0.02, 0.22, 0.165, 0.125, 0.045, {"seg": 3, "sis": 0.02, "egik": 0.03}),        # göğüs levhası (sol)
    (ON - 62, ON + 4, 0.0, 0.2, 0.17, 0.13, 0.045, {"seg": 3, "sis": 0.02, "egik": 0.03}),            # göğüs levhası (sağ, alttan biner)
    (ON - 42, ON + 42, -0.14, 0.04, 0.155, 0.12, 0.05, {"seg": 3, "sis": 0.015, "alt_dis": 0.015}),   # alt ön levha
    (-40, 32, -0.1, 0.17, 0.16, 0.125, 0.04, {"seg": 2}),                                              # yan (sol)
    (148, 220, -0.1, 0.17, 0.16, 0.125, 0.04, {"seg": 2}),                                             # yan (sağ)
    (32, 92, -0.08, 0.2, 0.16, 0.125, 0.04, {"seg": 2, "egik": 0.02}),                                 # sırt
    (88, 150, -0.1, 0.18, 0.165, 0.13, 0.04, {"seg": 2, "egik": 0.02}),                                # sırt (biner)
])
parca("kalca", [
    (ON - 70, ON + 10, -0.02, 0.11, 0.16, 0.12, 0.045, {"seg": 3}),
    (ON - 10, ON + 70, -0.04, 0.1, 0.165, 0.125, 0.045, {"seg": 3}),
    (0, 90, -0.03, 0.1, 0.16, 0.12, 0.04, {"seg": 2}),
    (90, 180, -0.02, 0.11, 0.165, 0.125, 0.04, {"seg": 2}),
    (ON - 58, ON - 10, -0.24, -0.02, 0.175, 0.13, 0.035, {"seg": 2, "alt_dis": 0.05}),                 # sarkan ön levha
    (ON + 10, ON + 58, -0.25, -0.03, 0.175, 0.13, 0.035, {"seg": 2, "alt_dis": 0.05}),
])
parca("omuz", [
    (-150, 30, 0.01, 0.12, 0.068, 0.068, 0.04, {"seg": 3, "alt_dis": 0.03, "sis": 0.015}),
    (20, 200, 0.0, 0.11, 0.072, 0.072, 0.04, {"seg": 3, "alt_dis": 0.03, "sis": 0.015}),
    (-60, 120, 0.07, 0.17, 0.07, 0.07, 0.035, {"seg": 3, "alt_dis": 0.025}),
])
parca("onkol", [
    (-60, 70, 0.05, 0.24, 0.056, 0.05, 0.03, {"seg": 2, "alt_dis": 0.012}),
    (60, 190, 0.04, 0.23, 0.058, 0.052, 0.03, {"seg": 2, "alt_dis": 0.012}),
    (180, 310, 0.06, 0.25, 0.057, 0.051, 0.03, {"seg": 2, "alt_dis": 0.012}),
])
parca("yumruk", [
    (-80, 100, 0.03, 0.1, 0.05, 0.035, 0.028, {"seg": 2}),
    (90, 280, 0.02, 0.09, 0.052, 0.036, 0.026, {"seg": 2}),
])
parca("baldir", [
    (ON - 70, ON + 70, 0.06, 0.32, 0.062, 0.06, 0.035, {"seg": 3, "sis": 0.012, "alt_dis": 0.015}),
    (40, 140, 0.08, 0.3, 0.064, 0.062, 0.03, {"seg": 2}),
])
for i, (b, t) in enumerate([((0.22, 0.12, 0.18), 81), ((0.16, 0.1, 0.2), 82), ((0.26, 0.14, 0.15), 83)]):
    kaya_nesne("parca%d" % i, kaya_bm(b, kesik=4, pah=0.02, tohum=t, alt_duz=False))
for i, (b, t) in enumerate([((0.07, 0.05, 0.04), 84), ((0.09, 0.05, 0.05), 85)]):
    kaya_nesne("kirik%d" % i, kaya_bm(b, kesik=3, pah=0.01, tohum=t, alt_duz=False))

disa_aktar(ID)
if "--onizle" in sys.argv:
    # kaba gövde (yalnız önizleme): kemik yerlerine kapsüller, zırh üstlerinde
    def kapsul(p, r, boy, don=(0, 0, 0)):
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=boy, location=p, rotation=don, vertices=16)
        o = bpy.context.active_object
        o.name = "_govde"
        return o
    kapsul((0, 0, 1.0), 0.14, 0.32)
    kapsul((0, 0, 1.33), 0.16, 0.36)
    for sx in (-1, 1):
        kapsul((sx * 0.3, 0, 1.38), 0.055, 0.3, (0, math.radians(90 * sx), 0))
        kapsul((sx * 0.56, 0, 1.38), 0.045, 0.27, (0, math.radians(90 * sx), 0))
        kapsul((sx * 0.1, 0, 0.3), 0.055, 0.42)
    yer = {"gogus": ((0, 0, 1.28), (0, 0, 0)), "kalca": ((0, 0, 0.98), (0, 0, 0)), "baldir": ((0.1, 0, 0.1), (0, 0, 0))}
    for ad, (p, r) in yer.items():
        bpy.data.objects[ad].location = p
    for sx in (-1, 1):
        for ad, x0 in (("omuz", 0.18), ("onkol", 0.43), ("yumruk", 0.7)):
            o = bpy.data.objects[ad] if sx == 1 else bpy.data.objects[ad].copy()
            if sx == -1:
                bpy.context.scene.collection.objects.link(o)
            o.location = (sx * x0, 0, 1.38)
            o.rotation_euler = (0, math.radians(90 * sx), 0)
    b2 = bpy.data.objects["baldir"].copy(); bpy.context.scene.collection.objects.link(b2); b2.location = (-0.1, 0, 0.1)
    for i in range(3):
        bpy.data.objects["parca%d" % i].location = (0.8 + i * 0.35, -0.6, 0.1)
    for i in range(2):
        bpy.data.objects["kirik%d" % i].location = (-0.8 - i * 0.3, -0.6, 0.1)
    onizle_d(ID, "A", acilar=[("on", (0, -5, 1.1), (0, 0, 0.95), 2.4), ("yan", (5, 0, 1.1), (0, 0, 0.95), 2.4),
                              ("omuz", (1.6, -2.2, 1.9), (0, 0, 1.1), -40), ("ust", (0, 0, 6), (0, 0, 1), 2.0)],
              renkler={"_govde": ["E7C9A8", "C49A78", "7A5A48"]})
