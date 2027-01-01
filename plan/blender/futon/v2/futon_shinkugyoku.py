# Fūton rehberi kart 073 · Fūton: Shinkūgyoku (palet H): farklı yönlere saçılan küçük vakum çekirdekleri (Danzō).
# Ölçü metre. Blender +Y = uçuş önü (Godot -Z).
#   boncuk : sıkı vakum çekirdeği: önü yuvarlak, arkası iğneye incelen damla; üç sarmal lif + ön kenar halkası (küre kabuk değil)
#   igne   : arkasındaki uzun ince iğne izi (çapraz iki şerit; kök çekirdekte R=0, uç geride R=1), boy 1 (oyunda gerilir)
#   mercek : dudak önündeki kısa basınç merceğinin kesik kenar halkası (yarıçap 1, eksen +Y)
#   dugum  : delinen noktada kapanan küçük hava düğümü: içe kıvrılan 5 kanca (yarıçap 1)
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import basla, disa_aktar
from f71_yardim import *
from mathutils import Vector

ID = "futon_shinkugyoku"
basla(73)
Y = Vector((0, 1, 0))

# ---- boncuk: damla profili r(y): önde 0.2 yarıçaplı burun, arkada 0.55 m'de iğne
def prof(u):          # u 0 ön, 1 arka
    return 0.19 * math.sin(math.pi * min(1.0, u * 2.2)) ** 0.7 if u < 0.45 else 0.19 * (1.0 - (u - 0.45) / 0.55) ** 1.5 + 0.004
bon = []
for k in range(3):
    a0 = k * math.tau / 3
    pts = []
    for i in range(20):
        u = i / 19
        r = prof(u)
        a = a0 + u * math.tau * 1.1
        pts.append(Vector((math.cos(a) * r, 0.22 - 0.8 * u, math.sin(a) * r)))
    bon.append(serit(pts, lambda u: 0.035 * (1.0 - 0.7 * u) + 0.006, lambda i, u, t, P=pts: Vector((P[i].x, 0, P[i].z)).normalized(), kama=0.35,
                     g=lambda u: 1.0 - 0.6 * u, b=random.random(), uv_boy=1.5, r=lambda u: u * 0.85))
# ön kenar halkası (burunda en parlak çizgi)
pts = [Vector((math.cos(a) * 0.15, 0.12, math.sin(a) * 0.15)) for a in [i / 16 * math.tau * 0.85 for i in range(17)]]
bon.append(serit(pts, lambda u: 0.022, lambda i, u, t: Y, kama=0.4, g=lambda u: 1.0, b=0.2, uv_boy=1.0, r=lambda u: 0.1))
kur(birlestir(*bon), "boncuk")

# ---- iğne izi (y 0 → -1)
pts = [Vector((0, -u, 0)) for u in [i / 9 for i in range(10)]]
kur(birlestir(serit(pts, lambda u: 0.035 * (1.0 - 0.85 * u) + 0.002, lambda i, u, t: Vector((0, 0, 1)), kama=0.2, g=lambda u: 1.0 - u, b=0.4, uv_boy=3.0),
              serit(pts, lambda u: 0.035 * (1.0 - 0.85 * u) + 0.002, lambda i, u, t: Vector((1, 0, 0)), kama=0.2, g=lambda u: 0.6 - 0.5 * u, b=0.7, uv_boy=3.0)),
    "igne")

# ---- mercek halkası: iki kalın ön yay + arkada iki ince kesik yay (rehber H: bir kalın ön yay, arkada ince halkalar)
mr = []
for k, (a0, boy, w, yy) in enumerate(((0.3, 2.6, 0.06, 0.0), (3.4, 2.4, 0.05, 0.0), (1.0, 1.4, 0.025, -0.25), (4.2, 1.2, 0.022, -0.4))):
    rr = 1.0 if yy == 0 else 0.8
    pts = [Vector((math.cos(a0 + u * boy) * rr, yy, math.sin(a0 + u * boy) * rr)) for u in [i / 15 for i in range(16)]]
    mr.append(serit(pts, lambda u, w=w: w * math.sin(math.pi * u) ** 0.4 + 0.004, lambda i, u, t: Y, kama=0.3, g=lambda u, yy=yy: 1.0 if yy == 0 else 0.5,
                    b=random.random(), uv_boy=1.5, r=lambda u: 0.1 + 0.5 * abs(u * 2 - 1)))
kur(birlestir(*mr), "mercek")

# ---- düğüm: 5 kanca, dıştan (R=0) içe (R=1) kıvrılır
dg = []
for k in range(5):
    a0 = k * math.tau / 5
    pts = []
    for i in range(10):
        u = i / 9
        rr = 1.0 - 0.85 * u
        a = a0 + u * 2.0
        pts.append(Vector((math.cos(a) * rr, 0.15 * math.sin(u * math.pi), math.sin(a) * rr)))
    dg.append(serit(pts, lambda u: 0.09 * (1.0 - 0.6 * u) + 0.01, lambda i, u, t: Y, kama=0.35, g=lambda u: 0.8, b=random.random(), uv_boy=1.0, r=lambda u: u))
kur(birlestir(*dg), "dugum")

disa_aktar(ID)
if "--onizle" in sys.argv:
    bpy.data.objects["igne"].location.x += 0.6
    bpy.data.objects["mercek"].scale = (0.3, 0.3, 0.3)
    bpy.data.objects["mercek"].location.x -= 0.8
    bpy.data.objects["dugum"].scale = (0.25, 0.25, 0.25)
    bpy.data.objects["dugum"].location.x += 1.3
    onizle(ID, [("yan", (0.3, 0, 6), (0.3, -0.3, 0), 2.6), ("capraz", (-2.5, 2.5, 2), (0.3, -0.3, 0), 2.6)], varsayilan="H")
