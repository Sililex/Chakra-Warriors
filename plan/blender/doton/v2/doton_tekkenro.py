# Doton: Tekkenrō v2 (Doton rehberi kart 066): zeminden çıkan DEV EKLEMLİ TAŞ EL hedefi kavrar ve sıkar.
# Her boğum ayrı parça, kendi tabanında (eklem) döner: oyun (doton_v2/doton_tekkenro.gd) zinciri aynı ölçülerle kurar.
# Eksen: Blender +Y = avuç içi / hedef yönü (Godot -Z), +Z yukarı. Avuç tabanı z=0 zemin; bilek zeminin 2.2 m altına gömülü.
# Ölçüler (oyunla aynı, değiştirirsen .gd'deki PARMAK / BAS sabitlerini de değiştir):
#   parmak kökleri z=3.0, y=0.05, x = -1.0 / -0.33 / 0.33 / 1.0; boğum boyları (işaret→serçe) çarpan 1.0 / 1.08 / 1.0 / 0.86 × [1.1, 0.85, 0.7]
#   başparmak kökü (1.3, 0.15, 1.15), boğumlar [0.9, 0.75, 0.6]
# Sert taş: düz geniş yüzler + tek pah (alt bölünmez, kenar ayrılmış). Palet D (eklemli gövde).
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/doton/v2")
from v2_kit import *
from d65_yardim import *
from mathutils import Vector

ID = "doton_tekkenro"
basla(66)

PX = [-1.0, -0.33, 0.33, 1.0]
PC = [1.0, 1.08, 1.0, 0.86]
PL = [1.1, 0.85, 0.7]
BL = [0.9, 0.75, 0.6]


def halka8(z, gx, gy, kes=0.3, dx=0.0, dy=0.0):
    """köşeleri kesik dikdörtgen (8 köşe): gx, gy yarı genişlik"""
    k = kes
    return [Vector((dx + x, dy + y, z)) for x, y in [(gx, gy * (1 - k)), (gx * (1 - k), gy), (-gx * (1 - k), gy), (-gx, gy * (1 - k)),
                                                      (-gx, -gy * (1 - k)), (-gx * (1 - k), -gy), (gx * (1 - k), -gy), (gx, -gy * (1 - k))]]


def bogum(ad, L, w, uc=False, ev=0.0, a0=0.5):
    """bir parmak boğumu: tabanı z=0 (eklem), boyu L. Eklem uçları pahlı / dar (hareket boşluğu), sırtta hafif kambur."""
    g = w * 0.5
    pts = []
    pts += halka8(0.02, g * 0.72, g * 0.66, 0.35)                 # eklem tabanı (dar: boşluk)
    pts += halka8(0.16, g * 0.98, g * 0.9, 0.28, dy=-0.02)
    pts += halka8(L * 0.55, g * 0.94, g * 0.86, 0.28, dy=-0.04)   # sırt (-Y) hafif kambur
    if uc:
        pts += halka8(L * 0.85, g * 0.7, g * 0.62, 0.35, dy=0.05)
        pts += [Vector((0, 0.1 * g, L)), Vector((g * 0.25, 0.05, L * 0.97)), Vector((-g * 0.25, 0.05, L * 0.97))]
    else:
        pts += halka8(L - 0.14, g * 0.9, g * 0.82, 0.3)
        pts += halka8(L - 0.03, g * 0.68, g * 0.62, 0.38)
    def rf(p, n, ph):
        h = p.z / L
        r = 0.55 + 0.45 * h
        gg = 0.82 if ph else (0.7 if n.y < -0.7 else 0.32)       # sırt (dış yüz) ışık alır
        return (r, gg, ev, a0 + 0.4 * (1 - h))
    ob = sert(ad, pts, pah=0.05, renk_fn=rf)
    return ob


for f in range(4):
    for s in range(3):
        bogum("tas_p%d_%d" % (f, s), PL[s] * PC[f], 0.62 - 0.05 * s, uc=(s == 2), ev=f * 0.25 + s * 0.08, a0=0.1 + 0.2 * s)
for s in range(3):
    bogum("tas_b_%d" % s, BL[s], 0.7 - 0.06 * s, uc=(s == 2), ev=0.9 + s * 0.03, a0=0.1 + 0.2 * s)

# avuç + bilek: altta gömülü bilek, üstte geniş avuç tablası; avuç içi (+Y) hafif çukur değil düz geniş yüz, sırtı (-Y) kambur;
# başparmak kökünde kabarık tümsek (+X). Parmak kökleri hizasında eklem sırası.
pts = []
pts += halka8(-2.2, 0.8, 0.5, 0.3)
pts += halka8(0.0, 0.85, 0.52, 0.3)
pts += halka8(0.7, 1.05, 0.5, 0.3, dy=-0.03)
pts += halka8(1.7, 1.38, 0.46, 0.25, dy=-0.05)
pts += halka8(2.75, 1.36, 0.42, 0.22, dy=-0.04)
pts += [Vector((x, 0.0, 3.02)) for x in (-1.25, -0.7, 0.0, 0.7, 1.25)]
pts += [Vector((1.55, 0.15, 0.95)), Vector((1.6, 0.0, 1.4)), Vector((1.45, -0.25, 1.15)), Vector((1.5, 0.3, 1.25))]   # başparmak tümseği
pts += [Vector((x, -0.62, 1.9)) for x in (-0.9, 0.0, 0.9)]   # el sırtı kamburu
def rf_avuc(p, n, ph):
    h = (p.z + 2.2) / 5.2
    r = 0.04 + 0.96 * min(1.0, max(0.0, (p.z + 0.4) / 1.6))   # zemine yakın kök koyu
    gg = 0.82 if ph else (0.66 if n.z > 0.7 else 0.3)
    return (r, gg, 0.4, 0.2 + 0.8 * (1 - h))
av = sert("tas_avuc", pts, pah=0.07, renk_fn=rf_avuc)

# zemin kabuğu: bileğin çevresinde kalkan kırık toprak plakaları (3 çeşit, oyunda halka halinde dışa yatık)
for k in range(3):
    rnd = random.Random(660 + k)
    w = 0.9 + 0.25 * k; d = 0.65 + 0.12 * k
    alt = []; ust = []
    n = 6
    for i in range(n):
        a = i / n * math.tau + rnd.uniform(-0.2, 0.2)
        rx = w * (0.8 + 0.25 * rnd.random()); ry = d * (0.8 + 0.25 * rnd.random())
        alt.append(Vector((math.cos(a) * rx, math.sin(a) * ry, -0.35)))
        ust.append(Vector((math.cos(a) * rx * 0.95, math.sin(a) * ry * 0.95, 0.12 + rnd.uniform(-0.03, 0.05))))
    def rf_k(p, nn, ph, k=k):
        r = 0.05 + 0.95 * min(1.0, max(0.0, (p.z + 0.35) / 0.47))
        gg = 0.82 if ph else (0.66 if nn.z > 0.7 else 0.28)
        return (r, gg, k * 0.3, 0.3 + 0.5 * (1 - r))
    sert("tas_kabuk%d" % k, alt + ust, pah=0.04, renk_fn=rf_k)

for ob in bpy.context.scene.objects:
    if ob.type == 'MESH':
        print("UCGEN", ob.name, say(ob))

disa_aktar(ID)

if "--onizle" in sys.argv:
    # önizleme: kapalı el (oyundaki kavrayış açılarıyla), hedef 1.8 m boy
    import mathutils
    def zincir(kok, yon_mat, boylar, adlar, bukum, eksen='X'):
        M = mathutils.Matrix.Translation(kok) @ yon_mat
        for L, ad, b in zip(boylar, adlar, bukum):
            M = M @ mathutils.Matrix.Rotation(b, 4, eksen)
            bpy.data.objects[ad].matrix_world = M
            M = M @ mathutils.Matrix.Translation((0, 0, L))
    for f in range(4):
        yon = mathutils.Matrix.Rotation(math.radians([8, 3, -3, -8][f]), 4, 'Y')
        zincir(Vector((PX[f], 0.05, 3.0)), yon, [l * PC[f] for l in PL], ["tas_p%d_%d" % (f, s) for s in range(3)], [math.radians(-a) for a in (58, 62, 55)])
    yb = mathutils.Matrix.Rotation(math.radians(-80), 4, 'X') @ mathutils.Matrix.Rotation(math.radians(20), 4, 'Z')
    zincir(Vector((1.3, 0.15, 1.15)), mathutils.Matrix.Rotation(math.radians(65), 4, 'Z') @ mathutils.Matrix.Rotation(math.radians(-75), 4, 'X'),
           BL, ["tas_b_%d" % s for s in range(3)], [0, math.radians(35), math.radians(40)], 'Y')
    for k, (x, y, a) in enumerate([(-1.6, -0.6, 0.4), (1.7, -0.7, -0.5), (0.2, -1.4, 0.1)]):
        o = bpy.data.objects["tas_kabuk%d" % k]; o.location = (x, y, 0); o.rotation_euler = (0.3 * (1 if y > 0 else -1), a, 0)
    # hedef silindiri (önizlemede ölçü)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.4, depth=1.8, location=(0, 1.45, 0.9))
    onizle_d(ID, "dD", acilar=[("on", (0, 16, 2.5), (0, 0, 2.2), 8.5), ("yan", (16, 1.0, 2.5), (0, 1.0, 2.2), 8.5),
                               ("omuz", (-6, 12, 6), (0, 0.8, 2.0), 9.0), ("ust", (0, 0.8, 16), (0, 0.8, 0), 8.5)])
