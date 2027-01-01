# Fūton rehberi kart 072 · Oyako Rasengan (palet R): iki bedenin birlikte ittiği TEK dev Rasengan (şuriken kanadı yok).
# Birim: küre yarıçapı 1.0 (oyunda ~1.3 m). Blender +Y = itiş yönü (Godot -Z), +Z = yukarı.
#   lif     : küreyi yumak gibi saran 12 sarmal lif (her biri kendi eğik ekseninde, iki ucu incelir)
#   ic      : parlak iç kütle; ton bantları sarmal (kütle gölgelendiricisi döndürür)
#   isin    : yüzeyden dışa fışkıran 14 kısa, hafif kıvrık ışın
#   el_akis : elden küreye akan tek lif (kök elde R=0, uç kürede R=1; oyunda iki el için ayrı ayrı gerilir)
#   ogut    : temas: itiş ekseni etrafında dışa açılan 8 sarmal oyuk çizgisi (kök merkezde)
#   halka   : itiş eksenine dik basınç halkası (kesik)
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import basla, disa_aktar
from f71_yardim import *
from mathutils import Vector

ID = "oyako_rasengan"
basla(72)
Z = Vector((0, 0, 1))

# ---- lifler: küre yüzeyinde sarmal (eksen etrafında 1.6 tur, kutuptan kutba)
lif = []
for k in range(12):
    eks = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))).normalized()
    q = Z.rotation_difference(eks).to_matrix()
    a0 = random.uniform(0, math.tau)
    yar = random.uniform(1.0, 1.06)
    pts = []
    for i in range(22):
        u = i / 21
        th = 0.25 + (math.pi - 0.5) * u
        ph = a0 + u * math.tau * 1.6
        pts.append(q @ Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th))) * yar)
    lif.append(serit(pts, lambda u: 0.075 * math.sin(math.pi * u) ** 0.6 + 0.008, lambda i, u, t, P=pts: P[i].normalized(), kama=0.3,
                     g=lambda u: 0.8 * math.sin(math.pi * u), b=random.random(), uv_boy=2.5, r=lambda u: abs(u * 2 - 1) * 0.75))
kur(birlestir(*lif), "lif")

# ---- iç kütle
kur(kure(0.8, 12, 22, sekil=lambda d: 1.0 + 0.04 * math.sin(math.atan2(d.y, d.x) * 5 + d.z * 6),
         rfn=lambda d: 0.05, bfn=lambda d: 0.62 + 0.3 * math.sin(math.atan2(d.y, d.x) * 2.0 + d.z * 5.0), gfn=lambda d: 0.4), "ic")

# ---- ışınlar
isn = []
for k in range(14):
    d = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-0.7, 1))).normalized()
    yan = d.cross(Z if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized()
    boy = random.uniform(0.35, 0.6)
    pts = [d * (1.02 + boy * u) + yan * (0.12 * u * u) for u in [i / 6 for i in range(7)]]
    isn.append(serit(pts, lambda u: 0.022 * (1.0 - 0.8 * u) + 0.003, lambda i, u, t, d=d: yan, kama=0.4, g=lambda u: 1.0,
                     b=random.random(), uv_boy=0.6, r=lambda u: u))
kur(birlestir(*isn), "isin")

# ---- el akışı: (0,0,0) → (1,0,0), yukarı kavis
pts = [Vector((u, 0.0, 0.18 * math.sin(math.pi * u) + 0.03 * math.sin(u * 13))) for u in [i / 13 for i in range(14)]]
kur(birlestir(serit(pts, lambda u: 0.04 * (1.0 - 0.5 * u) + 0.006, lambda i, u, t: Vector((0, 1, 0)), kama=0.4, g=lambda u: 0.5 + 0.5 * u,
                    b=0.3, uv_boy=2.0, r=lambda u: u),
              serit([p + Vector((0, 0, -0.06)) for p in pts], lambda u: 0.025, lambda i, u, t: Z, kama=0.3, g=lambda u: 0.4, b=0.7, uv_boy=2.0,
                    r=lambda u: u)), "el_akis")

# ---- öğüten sarmallar: +Y ekseni etrafında, kökte dar, uçta geniş
og = []
for k in range(8):
    a0 = k * math.tau / 8
    pts = []
    for i in range(24):
        u = i / 23
        rr = 0.12 + 0.95 * u ** 0.8
        a = a0 + u * math.tau * 0.85
        pts.append(Vector((math.cos(a) * rr, 0.15 + 0.9 * u, math.sin(a) * rr)))
    og.append(serit(pts, lambda u: 0.05 * (1.0 - 0.6 * u) + 0.006, lambda i, u, t, P=pts: Vector((P[i].x, 0, P[i].z)).normalized(), kama=0.35,
                    g=lambda u: 1.0 - 0.5 * u, b=random.random(), uv_boy=2.0, r=lambda u: u))
kur(birlestir(*og), "ogut")

# ---- basınç halkası (XZ düzleminde: eksen +Y)
hl = []
for k in range(4):
    a0 = k * math.tau / 4 + 0.15
    pts = [Vector((math.cos(a0 + u * 1.3), 0.0, math.sin(a0 + u * 1.3))) for u in [i / 17 for i in range(18)]]
    hl.append(serit(pts, lambda u: 0.03 * math.sin(math.pi * u) ** 0.5 + 0.004, lambda i, u, t: Vector((0, 1, 0)), kama=0.4, g=lambda u: 1.0,
                    b=random.random(), uv_boy=1.5, r=lambda u: 0.2 + 0.5 * abs(u * 2 - 1)))
kur(birlestir(*hl), "halka")

disa_aktar(ID)
if "--onizle" in sys.argv:
    for ad, dx in (("el_akis", -3.0), ("ogut", 3.0), ("halka", 3.0)):
        bpy.data.objects[ad].location.x += dx
    onizle(ID, [("yan", (0, -12, 1.0), (0, 0, 0), 9.0), ("capraz", (-5, -6, 4), (0, 0, 0), 9.0), ("yakin", (1.5, -3.5, 1.6), (0, 0, 0), 3.0)])
