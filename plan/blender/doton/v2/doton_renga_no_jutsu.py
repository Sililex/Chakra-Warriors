# Doton: Renga no Jutsu v2 (Doton rehberi kart 018, palet S): antrenman için ayrı tuğla hedefler.
# Takım (Blender +Y = uçuş yönü / ön yüz, +Z yukarı):
#   tas_tugla_0-3 : dört ayrı tuğla blok (1.0 x 0.7 x 0.6 m, eski boy), her birinin yontulmuş köşesi farklı; ÖN YÜZ (+Y) temiz,
#                   ön ve yan yüzde yatay tortu çizgileri (S paleti: ön cephede tortu, yanda kopmuş damar)
#   iz            : hazırlıkta zeminde kendini çizen dikdörtgen kesik (A = çevre boyunca sıra; zemine yatırılır)
#   kok           : tuğla söküldükten sonra kalan sığ koyu yuva (kenarı kabarık)
#   tas_kiymik_0-2: temasta kopan küçük kıymıklar (çentik)
# Çıkış: godot/data/fx_doton_renga_no_jutsu.bin
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/doton/v2")
from d17_24_ortak import *

ID = "doton_renga_no_jutsu"
basla(18)
B = (1.0, 0.7, 0.6)

# ---------------------------------------------------------------- tuğlalar: ön yüz (+Y) temiz; köşe yontukları arkada ve yanlarda
YONT = [
    [((0.5, -0.35, 0.3), (0.7, -0.5, 0.6)), ((-0.5, -0.35, -0.3), (-0.6, -0.6, -0.5))],
    [((-0.5, -0.35, 0.3), (-0.8, -0.4, 0.5)), ((0.5, 0.0, -0.3), (0.7, 0.0, -0.7)), ((0.0, -0.35, 0.3), (0.0, -0.6, 0.8))],
    [((0.5, -0.35, -0.3), (0.6, -0.7, -0.4)), ((-0.5, 0.0, 0.3), (-0.6, -0.1, 0.8))],
    [((-0.5, -0.35, 0.0), (-0.85, -0.5, 0.0)), ((0.5, -0.35, 0.3), (0.5, -0.5, 0.7)), ((0.0, -0.35, -0.3), (0.0, -0.7, -0.7))],
]
for k, ys in enumerate(YONT):
    kes = []
    for co, no in ys:
        n = Vector(no).normalized()
        # köşeden içeri 0.12-0.2 m kesik
        kes.append((Vector(co) - n * (0.12 + 0.03 * ((k + len(kes)) % 3)), n))
    # ön yüzün kenarlarında yalnız ince pah (ön yüz temiz kalır)
    blok("tas_tugla_%d" % k, B, kes, pah=0.035,
         R=lambda p: 0.25 + 0.75 * min(1.0, (p.z + 0.3) / 0.25),
         A=lambda p: 0.5 + 0.5 * p.y,
         tortu=[-0.12 + 0.03 * k, 0.1 - 0.02 * k], tortu_kal=0.03)

# ---------------------------------------------------------------- zemin izi: dikdörtgen kesik (çevre boyunca kendini çizer)
W, L = 1.15, 0.85
kose = [Vector((-W / 2, -L / 2, 0)), Vector((W / 2, -L / 2, 0)), Vector((W / 2, L / 2, 0)), Vector((-W / 2, L / 2, 0))]
cevre = []
for i in range(4):
    a, b = kose[i], kose[(i + 1) % 4]
    for j in range(6):
        p = a.lerp(b, j / 6)
        p += Vector((noise.noise(p * 5 + Vector((1, 2, 3))), noise.noise(p * 5 + Vector((4, 1, 2))), 0)) * 0.03
        cevre.append(p)
cevre.append(kose[0] + Vector((0.0, 0.02, 0)))
serit("iz", cevre, 0.07, R=0.04, G=0.3, A=lambda u: 1.0 - u, kal=0.018, yuk=0.015, sivri=False)

# ---------------------------------------------------------------- kök yuvası: sığ, koyu, kenarı kabarık (organik toprak)
def yuva_fn(u, v):
    a = u * math.tau
    # yuvarlatılmış dikdörtgen
    ca, sa = math.cos(a), math.sin(a)
    k = 1.0 / max(abs(ca) / (W * 0.5), abs(sa) / (L * 0.5)) ** 1.0
    k = (k * 0.8 + 0.2 * min(W, L) * 0.5)
    r = v * 1.25
    z = 0.012 + 0.02 * (r ** 4) if r <= 1.0 else 0.032 + 0.05 * math.sin(math.pi * min(1, (r - 1) / 0.25)) - 0.06 * max(0, r - 1.2) / 0.05
    return Vector((ca * k * r, sa * k * r, z))


izgara_yuzey("kok", 32, 6, yuva_fn, lambda u, v, p: (0.05 if v < 0.75 else 0.5, 0.3 if v < 0.8 else 0.7, 0.5, 1.0 - v * 0.5), kapali_u=True)

# ---------------------------------------------------------------- kıymıklar
for k in range(3):
    b = (0.22 + 0.04 * k, 0.16, 0.13 + 0.02 * k)
    blok("tas_kiymik_%d" % k, b, kesim_rastgele(3, b, (0.15, 0.35), 180 + k), pah=0.015,
         R=lambda p: 0.3 + 0.7 * min(1, max(0, p.z + 0.07) / 0.12), A=lambda p: 0.5)

yaz_say(ID)
disa_aktar(ID)

if "--onizle" in sys.argv:
    for k in range(4):
        bpy.data.objects["tas_tugla_%d" % k].location = (-2.4 + k * 1.6, 0, 0.3 + (0.9 if k % 2 else 0.0))
        bpy.data.objects["tas_tugla_%d" % k].rotation_euler = (0, 0, math.radians(-10 + k * 8))
    bpy.data.objects["iz"].location = (-1.6, -2.2, 0)
    bpy.data.objects["kok"].location = (1.6, -2.2, 0)
    for k in range(3):
        bpy.data.objects["tas_kiymik_%d" % k].location = (-0.5 + k * 0.6, -3.6, 0.15)
    onizle_d(ID, "dS", acilar=[("on", (0, 9, 1.4), (0, 0, 0.6), 7.5), ("capraz", (-6, 6, 4), (0, -0.5, 0.4), 7.5),
                               ("yan", (9, -1, 1.0), (0, -1, 0.4), 7.5), ("ust", (0, -1, 12), (0, -0.99, 0), 8.0)])
