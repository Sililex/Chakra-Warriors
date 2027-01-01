# Sentō v2 (Suiton rehberi kart 006): Yagura'nın sopasıyla su sarılı üç darbe, sonra kanca ile baş üstünden arkaya fırlatış.
# sarili: sopa boyunca (+Y, 1.6 m) iki ters sarmal su şeridi + uçta kıvrık köpük. yay: darbenin yayında kalan yassı hilal su şeridi
#   (+Y ileri, yatay düzlemde 140°, yarıçap 1.7; A: kuyruktan başa çözülür). sap: darbe noktasında +Y yönüne açılan dikenli sıçrama.
# kanca: önden başın üstünden arkaya dönen dikey yarım çember şerit (yarıçap 2.2). kuyruk: savrulan rakibin ardında kalın su kuyruğu (-Y uzanır).
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import basla, disa_aktar
from s001_yardim import *
import bpy
from mathutils import Vector, noise

basla(66)
random.seed(6)

# sarili: iki sarmal
sr = Y2()
for faz in (0.0, math.pi):
    yol = [Vector((0.14 * math.cos(faz + u * math.tau * 2.2), u * 1.6, 0.14 * math.sin(faz + u * math.tau * 2.2))) for u in [i / 40 for i in range(41)]]
    sr.ekle(serit_tup(yol, lambda u: (0.05 + 0.03 * math.sin(u * math.pi), 0.05 + 0.03 * math.sin(u * math.pi)), m=6,
                      kanal=lambda u, j, p: (u, 0.8 if (j in (0, 1) and u > 0.5) else 0.1, u, 0.3 + 0.7 * u)))
for k in range(5):
    a = k / 5 * math.tau
    d = Vector((math.cos(a), 0, math.sin(a)))
    sr.ekle(yaprak(Vector((0, 1.55, 0)) + d * 0.1, Vector((0, 1.45, 0)) + d * 0.1, Vector((0, 1.75 + random.uniform(0, 0.2), 0)) + d * 0.32,
                   kal=0.03, n=4, m=5, kivir=d * 0.06, kanal=lambda u, v, p: (u, 0.85 if u > 0.5 else 0.3, 0.5, 0.9)))
sr.kur("sarili")

# yay: yatay hilal şerit (iç kenar ince, dış kenar kalın, ön ucu sivri)
yy = Y2()
NA, NR = 36, 5
ix = []
for i in range(NA + 1):
    u = i / NA
    a = math.radians(-70 + 140 * u)
    gen = 0.55 * math.sin(u * math.pi) ** 0.6 * (0.4 + 0.6 * u)
    row = []
    for j in range(NR + 1):
        v = j / NR
        r = 1.7 - gen * (1 - v)
        z = 0.08 * math.sin(v * math.pi) * (0.3 + u)
        for s in (1, -1):
            pass
        row.append((yy.n((math.sin(a) * r, math.cos(a) * r, z), u, 0.85 if v > 0.75 else (0.15 if v < 0.3 else 0.0), u, 0.1 + 0.9 * u, (u, v)),
                    yy.n((math.sin(a) * r, math.cos(a) * r, -z), u, 0.85 if v > 0.75 else 0.0, u, 0.1 + 0.9 * u, (u, v))))
    ix.append(row)
for i in range(NA):
    for j in range(NR):
        yy.F.append((ix[i][j][0], ix[i + 1][j][0], ix[i + 1][j + 1][0], ix[i][j + 1][0]))
        yy.F.append((ix[i][j][1], ix[i][j + 1][1], ix[i + 1][j + 1][1], ix[i + 1][j][1]))
yy.kur("yay")

# sap: +Y yönüne açılan 9 diken + taban halkası
sp = Y2()
for k in range(9):
    a = k / 9 * math.tau + random.uniform(-0.25, 0.25)
    d = Vector((math.cos(a), 0, math.sin(a)))
    yan = Vector((-math.sin(a), 0, math.cos(a)))
    boy = random.uniform(0.5, 1.0)
    sp.ekle(yaprak(d * 0.15 + yan * 0.07, d * 0.15 - yan * 0.07, d * (0.35 + 0.4 * boy) + Vector((0, boy, 0)), kal=0.04, n=5, m=6,
                   kivir=d * 0.18, kanal=lambda u, v, p: (u, 0.85 if u > 0.6 else 0.15, 0.5, 1.0 - 0.8 * u)))
cem = [[Vector((math.cos(i / 16 * math.tau) * (0.32 + 0.07 * math.cos(j / 6 * math.tau)), 0.05 * math.sin(j / 6 * math.tau),
                math.sin(i / 16 * math.tau) * (0.32 + 0.07 * math.cos(j / 6 * math.tau)))) for j in range(6)] for i in range(17)]
sp.ekle(halkali(cem, lambda i, j, p: (0.1, 0.75 if j in (1, 2) else 0.1, 0.4, 0.95), kapa_on=False, kapa_arka=False))
sp.kur("sap")

# kanca: dikey yarım çember (önden +Y, yukarı +Z, arkaya -Y), şerit kalınlaşıp sonda dağılır
yol = [Vector((0.0, 2.2 * math.cos(a) * 0.9, 1.0 + 2.2 * math.sin(a))) for a in [math.radians(-20 + 220 * u) for u in [i / 40 for i in range(41)]]]
kc = serit_tup(yol, lambda u: (0.42 * math.sin(u * math.pi) ** 0.5 + 0.04, 0.12 * math.sin(u * math.pi) ** 0.5 + 0.03), m=8,
               kanal=lambda u, j, p: (u, 0.85 if j in (0, 1, 7) else 0.1, u, 0.15 + 0.85 * (1 - abs(u - 0.6))), yukari=Vector((1, 0, 0)))
kc.kur("kanca")

# kuyruk: -Y boyunca 3 m incelen kalın kuyruk, yanlarda koparan dilim
ku = Y2()
yol = cr([(0, 0, 0), (0.1, -0.9, 0.05), (-0.1, -2.0, 0.2), (0.05, -3.0, 0.4)], 20)
ku.ekle(serit_tup(yol, lambda u: (0.55 * (1 - u) ** 0.7 + 0.04, 0.45 * (1 - u) ** 0.7 + 0.04), m=10,
                  kanal=lambda u, j, p: (u, 0.85 if (j in (0, 1, 2) and u > 0.3) else 0.1, u, 1.0 - 0.9 * u)))
for k in range(6):
    s = 1 if k % 2 else -1
    y0 = -0.4 - k * 0.42
    ku.ekle(yaprak((0.3 * s, y0 + 0.1, 0.1), (0.3 * s, y0 - 0.15, 0.1), (0.75 * s, y0 - 0.5, 0.35), kal=0.03, n=4, m=5,
                   kanal=lambda u, v, p: (u, 0.8 if u > 0.5 else 0.2, 0.5, 0.8 - 0.6 * u)))
ku.kur("kuyruk")
disa_aktar("sento", {})

if "--onizle" in sys.argv:
    sc = bpy.context.scene
    ob = {o.name: o for o in sc.objects}
    ob["sarili"].location = (-2.5, 0, 1.3); ob["sarili"].rotation_euler = (math.radians(-20), 0, 0)
    ob["yay"].location = (0, 0, 1.2)
    ob["sap"].location = (2.5, 1.0, 1.0)
    ob["kanca"].location = (0, -4.0, 0)
    ob["kuyruk"].location = (4.0, -3.0, 2.0)

    def poz(t):
        for o in sc.objects:
            if o.type == 'MESH' and o.data.materials:
                sonum_ayarla(o, 0.0 if t is None else min(1.0, max(0.0, (t - 0.2) / 0.4)))

    acilar = [("on", (0.5, 9.0, 2.5), (0.5, -1, 1.2), 40, None), ("yan", (10.0, -1.0, 2.5), (0.5, -1, 1.2), 40, None),
              ("omuz", (0.6, -10.0, 2.6), (0.5, -1, 1.2), 40, None), ("tepe", (0.5, -1, 14), (0.5, -1, 0), None, 10.0)]
    onizle_tam("sento", {"sarili": "W", "yay": "W", "sap": "W", "kanca": "W", "kuyruk": "W"}, acilar, poz=poz,
               seridler=[("cozul", 0.0, ((9.0, 6.0, 4.0), (0.5, -1, 1.2), 40, None))], olcek=(-4.5, 2.0, 0))
