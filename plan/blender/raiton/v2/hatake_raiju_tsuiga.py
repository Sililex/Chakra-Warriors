# Raiton: Raijū Tsuiga (Hatake) v2 (Raiton rehberi kart 064, palet D): kılıç ucundan ayrılıp koşan yıldırım tazısı.
# Tazı: uzun burun, öne uzanan derin göğüs, ince bel, sivri geriye yatık kulaklar, açık çene; ışık alan mavi gövde + omurga / eklem damarları.
# Bacaklar iki parça (oyunda her kare dörtnala döner), kuyruk SAF elektrik (çelikten ayrılan kuyruk).
# Köken yer (0,0,0), +Y burun.
#   sert_govde, sert_govde_ou/oa (ön üst / alt), sert_govde_au/aa (arka üst / alt), sert_damar (D), sert_kuyruk (D, kök 0 -> -Y)
#   sert_kilic : kabzadan çelik uca yürüyen akım (Y 0 -> 0.75) + uçta burun / kulak taslağı
#   sert_kanca : çene teması: hedefe kapanan ince kanca (C biçimi, kök 0, +Y'ye kıvrılır); oyunda iki tane, biri ters
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r61_70_yardim import *

ID = "hatake_raiju_tsuiga"
basla(64)
Q = lambda ax, deg: Quaternion(Vector(ax), math.radians(deg))


def renk(ob, sirt=0.5):
    renk_yaz(ob, lambda p, n: (0.5, 0.72 if n.z > sirt else 0.3, 0.5, 1.0))


g = metatop("govde", [
    ("E", (0, 0.36, 0.86), (0.22, 0.36, 0.3), Q((1, 0, 0), 12), 2.2),   # derin, öne uzanan göğüs
    ("E", (0, -0.18, 0.93), (0.16, 0.4, 0.18), None, 2.2),              # ince bel (yukarı çekik)
    kap((0, 0.3, 0.97), (0, -0.55, 0.97), 0.14, 2.0),                    # omurga bağı (göğüs - kalça tek gövde)
    ("E", (0, -0.58, 0.93), (0.18, 0.22, 0.2), None, 2.2),              # kalça
    ("E", (0.12, 0.44, 0.76), (0.09, 0.12, 0.14), None, 1.6),           # omuz başı
    ("E", (-0.12, 0.44, 0.76), (0.09, 0.12, 0.14), None, 1.6),
    ("E", (0.13, -0.6, 0.82), (0.11, 0.15, 0.16), None, 1.6),           # but
    ("E", (-0.13, -0.6, 0.82), (0.11, 0.15, 0.16), None, 1.6),
    kap((0, 0.56, 0.98), (0, 0.84, 1.14), 0.12, 2.0),                   # boyun (öne uzanır)
    ("E", (0, 0.9, 1.17), (0.12, 0.16, 0.12), None, 2.2),               # kafa
    kap((0, 1.0, 1.16), (0, 1.38, 1.09), 0.062, 2.0),                   # uzun burun
    kap((0, 0.96, 1.08), (0, 1.3, 1.0), 0.045, 2.0),                    # alt çene (açık)
    ("E", (0.075, 0.84, 1.31), (0.035, 0.09, 0.06), Q((1, 0, 0), 35), 2.2),   # sivri, geriye yatık kulaklar
    ("E", (-0.075, 0.84, 1.31), (0.035, 0.09, 0.06), Q((1, 0, 0), 35), 2.2),
], cozunurluk=0.028)
print("govde", yumusat(g, 950))
renk(g)


def bacak(ad, boy, r0, r1, kas, pati=False):
    og = [kap((0, 0, -0.02), (0, 0.0, -boy), (r0 + r1) * 0.5, 2.0), ("E", (0, 0, -boy * 0.3), kas, None, 2.0),
          ("E", (0, 0, -boy), (r1, r1, r1), None, 1.5)]
    if pati:
        og.append(("E", (0, 0.04, -boy - 0.025), (0.05, 0.08, 0.035), None, 2.0))
    ob = metatop(ad, og, cozunurluk=0.02)
    print(ad, yumusat(ob, 140))
    renk(ob, 0.6)

bacak("govde_ou", 0.32, 0.085, 0.06, (0.085, 0.095, 0.16))
bacak("govde_oa", 0.38, 0.055, 0.045, (0.055, 0.06, 0.12), True)
bacak("govde_au", 0.36, 0.09, 0.055, (0.1, 0.13, 0.18))
bacak("govde_aa", 0.42, 0.055, 0.045, (0.055, 0.07, 0.14), True)

# ---- damarlar: omurga (çene -> kuyruk kökü), eklem halkaları (omuz / kalça), yüz çizgisi
y = Y()
sirt = yuzeye(g, [Vector((0, 1.3 - 2.0 * j / 18, 1.3)) for j in range(19)], 0.01)
serit(y, sirt, 0.045, g=1.0, b=0.2, a=1.0, sivri=(0.4, 0.4))
for (cx, cy, cz) in [(0.17, 0.44, 0.78), (-0.17, 0.44, 0.78), (0.2, -0.6, 0.84), (-0.2, -0.6, 0.84)]:
    pts = yuzeye(g, [Vector((cx, cy + 0.14 * math.cos(a), cz + 0.14 * math.sin(a))) for a in [k / 6 * math.tau * 0.8 for k in range(7)]], 0.01)
    serit(y, pts, 0.025, g=0.5, b=random.random(), a=0.6, r0=(1.3 - cy) / 2.0, r1=(1.3 - cy) / 2.0 + 0.05, sivri=(0.5, 0.2))
for s in (-1, 1):
    pts = yuzeye(g, [Vector((s * 0.15, 1.36 - 0.12 * j, 1.12 + 0.02 * j)) for j in range(5)], 0.008)
    serit(y, pts, 0.02, g=0.6, b=0.8, a=0.8, r0=0.0, r1=0.08, sivri=(0.5, 0.2))
    pts = yuzeye(g, [Vector((s * 0.3, 0.3 - 0.15 * j, 0.95 + random.uniform(-0.08, 0.08))) for j in range(6)], 0.01)
    serit(y, pts, 0.02, g=0.35, b=random.random(), a=0.5, r0=0.5, r1=0.75, sivri=(0.5, 0.2))
y.kur("sert_damar")

# ---- kuyruk: saf elektrik, kalçadan geriye ve yukarı kıvrılan üç kırık hat
y = Y()
for k in range(3):
    pts = kirik((0, 0, 0), (random.uniform(-0.1, 0.1), -1.0, 0.35 + 0.1 * k), 8, 0.07)
    serit(y, pts, 0.07 if k == 0 else 0.03, g=1.0 if k == 0 else 0.4, b=random.random(), a=0.9 if k == 0 else 0.5, sivri=(0.9, 0.05))
y.kur("sert_kuyruk")

# ---- kılıç akımı: kabzadan uca (0.75 m) sarmal yürüyen iki ince hat + uçta burun ve iki kulak taslağı
y = Y()
for k in range(2):
    pts = [Vector((0.03 * math.cos(u * 14 + k * math.pi), u * 0.75, 0.03 * math.sin(u * 14 + k * math.pi))) for u in [j / 16 for j in range(17)]]
    serit(y, pts, 0.03, g=1.0 if k == 0 else 0.5, b=0.3 + 0.4 * k, a=0.8, r0=0.0, r1=0.7, sivri=(0.5, 0.5))
uc = Vector((0, 0.75, 0))
serit(y, [uc, uc + Vector((0, 0.22, -0.03)), uc + Vector((0, 0.32, -0.08))], 0.05, g=1.0, b=0.6, a=0.7, r0=0.7, r1=1.0, sivri=(0.6, 0.05))
for s in (-1, 1):
    serit(y, kirik(uc, uc + Vector((0.07 * s, -0.05, 0.16)), 2, 0.02), 0.035, g=0.6, b=0.9, a=0.6, r0=0.75, r1=1.0, sivri=(0.7, 0.05))
y.kur("sert_kilic")

# ---- kanca: C biçimli ince kıvrık diş (yarıçap 0.32), kök 0
y = Y()
pts = [Vector((0, 0.32 * math.sin(a), 0.32 - 0.32 * math.cos(a))) for a in [math.radians(15 * j) for j in range(12)]]
pts = [p + Vector((random.uniform(-0.015, 0.015), random.uniform(-0.015, 0.015), 0)) for p in pts]
serit(y, pts, lambda u: 0.07 * (1 - 0.8 * u), g=1.0, b=0.4, a=1.0, sivri=None)
dal(y, pts, 3, 0.18, 0.02, g=0.25, a=0.3, parca=3, aralik=(0.2, 0.8))
y.kur("sert_kanca")

disa_aktar(ID)

if "--onizle" in sys.argv:
    pal = ["1656A4", "40C9EF", "D6FFFF"]
    gp = ["3FA8E0", "1656A4", "0A2C5E"]
    def yer(ad, loc, rx, ust=None):
        o = bpy.data.objects[ad].copy(); o.data = bpy.data.objects[ad].data
        bpy.context.scene.collection.objects.link(o)
        if ust:
            o.parent = ust
        o.location = loc; o.rotation_euler = (math.radians(rx), 0, 0)
        return o
    for s, f in ((-1, 0), (1, 1)):
        u = yer("sert_govde_ou", (s * 0.13, 0.44, 0.76), 40 - 70 * f)
        yer("sert_govde_oa", (0, 0, -0.32), -30 + 20 * f, u)
        u = yer("sert_govde_au", (s * 0.14, -0.6, 0.83), -40 + 60 * f)
        yer("sert_govde_aa", (0, 0, -0.36), 40 - 20 * f, u)
    for ad in ("sert_govde_ou", "sert_govde_oa", "sert_govde_au", "sert_govde_aa"):
        bpy.data.objects[ad].hide_render = True
    bpy.data.objects["sert_kuyruk"].location = (0, -0.75, 1.0)
    bpy.data.objects["sert_kilic"].location = (0, 2.0, 0.6)
    bpy.data.objects["sert_kanca"].location = (0, -2.2, 0.6)
    onizle3(ID, pal, gp, acilar=[("yan", (8, 0, 1.0), (0, 0, 0.8), 5.5), ("capraz", (3.5, 3.5, 2.5), (0, 0.2, 0.8), 3.2)])
