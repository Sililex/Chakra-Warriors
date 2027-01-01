# Doton: Doro Hane v2 (Doton rehberi kart 069): topuktan iten çamur sıçrayışı. Palet M (ağır ıslak çamur).
# Parçalar: taban (topuk altında sıkışan çamur yastığı, r 0.8, kalkık loblu dudak), kanat (iki yana ve geriye savrulan kalın
#           çamur dili: kökü yerde, ucu dışa-yukarı kıvrık, kalınlaşan ağır uç), damla0..1 (ağır damla), leke (yere yapışan iz)
# R: 0 gömülü / kök (koyu) → 1 dış yüz ; A: çözülme (0 önce)
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/doton/v2")
from v2_kit import *
from d65_yardim import *
from mathutils import Vector, noise

ID = "doton_doro_hane"
basla(69)


def halka_disk(ad, R0, H, lob, n=22, m=6, evre=0.0, cukur=0.0):
    y = Yap(); A = []
    hal = []
    for i in range(m + 1):
        t = i / m
        hk = []
        for j in range(n):
            a = j / n * math.tau
            lo = 1.0 + 0.2 * math.sin(a * lob + evre * 5) + 0.1 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, evre * 7)))
            r = R0 * t * lo
            h = H * (math.sin(t * math.pi * 0.85) ** 1.2) - cukur * (1 - t) ** 2
            if i == m:
                h = -0.05
            hk.append(y.nokta(Vector((math.cos(a) * r, math.sin(a) * r, h)), 0.1 + 0.85 * math.sin(t * math.pi * 0.85), evre, 0.5, (t, j / n)))
            A.append(0.2 + 0.8 * (1 - t))
        hal.append(hk)
    for i in range(m):
        for j in range(n):
            y.F.append((hal[i][j], hal[i][(j + 1) % n], hal[i + 1][(j + 1) % n], hal[i + 1][j]))
    return nesne(ad, y.V, y.F, y.R, y.G, y.B, y.UV, A=A)


halka_disk("taban", 0.85, 0.16, 5, evre=0.3, cukur=0.06)
halka_disk("leke", 0.3, 0.05, 6, n=14, m=3, evre=1.1)

# kanat: kökten (yerde, merkeze yakın) dışa ve yukarı savrulan, ucu ağırlaşıp aşağı kıvrılan kalın dil (+X yönüne)
yol = [Vector((0.15 + 1.3 * u, 0.0, 0.05 + 0.85 * math.sin(u * math.pi * 0.8) - 0.3 * u * u)) for u in [i / 11 for i in range(12)]]
def r_kanat(u):
    gen = 0.14 + 0.46 * math.sin(min(1.0, u * 1.15) * math.pi * 0.5) * (1 + 0.12 * math.sin(u * 14))   # yayvanlaşan yaprak dil
    kal = 0.06 + 0.02 * u + 0.08 * math.exp(-((u - 0.9) / 0.07) ** 2)   # ince tabaka, uçta ağır dudak
    return (kal, gen)
y = tup(yol, r_kanat, m=9, bas=1.0, evre=0.4)
# kesit: rx = kalınlık (normal yönü yukarı), ry = genişlik; tup'ta nrm yukarıdan başlar → genişlik yatay
A = [max(0.0, 1.0 - y.R[i]) for i in range(len(y.V))]
y.R = [0.15 + 0.85 * min(1.0, r * 3.0) for r in y.R]
nesne("kanat", y.V, y.F, y.R, y.G, y.B, y.UV, A=A)


def damla(ad, ev, s):
    yol = [Vector((0, 0, -0.1 * s + i * 0.032 * s)) for i in range(9)]
    def r(u):
        rr = 0.15 * s * math.sqrt(max(0.0, 1 - ((u - 0.4) / 0.42) ** 2)) * (1 - 0.6 * max(0.0, u - 0.4)) + 0.012 * s
        return (rr, rr)
    y = tup(yol, r, m=8, bas=1.0, evre=ev)
    y.R = [0.4 + 0.6 * rr for rr in y.R]
    return nesne(ad, y.V, y.F, y.R, y.G, y.B, y.UV, A=[1.0] * len(y.V))


damla("damla0", 0.2, 1.0)
damla("damla1", 0.6, 0.75)

disa_aktar(ID)

if "--onizle" in sys.argv:
    bpy.data.objects["taban"].location = (0, 0, 0)
    k1 = bpy.data.objects["kanat"]
    for i, a in enumerate([0, 180, 270]):
        o = k1.copy() if i else k1
        if i:
            o.data = k1.data
            bpy.context.scene.collection.objects.link(o)
        o.rotation_euler = (0, 0, math.radians(a))
    bpy.data.objects["damla0"].location = (1.6, -0.6, 1.4)
    bpy.data.objects["damla1"].location = (-1.8, -0.4, 1.0)
    bpy.data.objects["leke"].location = (2.4, 0.6, 0.01)
    hep = [o.name for o in bpy.context.scene.objects if o.type == 'MESH']
    onizle_d(ID, "dM", camurlar=hep, acilar=[("on", (0, -12, 1.2), (0, 0, 0.6), 6.5), ("yan", (12, 0.3, 1.2), (0, 0, 0.6), 6.5),
                                              ("omuz", (-4, -7, 4), (0, 0, 0.4), 6.5), ("ust", (0, 0, 12), (0, 0, 0), 6.5)])
