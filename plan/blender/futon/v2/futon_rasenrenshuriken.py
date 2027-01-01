# Fūton rehberi kart 075 · Fūton: Rasenrenshuriken (palet R): iki elde birer küçük disk; biri yakında bıçak gibi keser, sonra ikisi atılır.
# Birim: kanat yarıçapı 1 (oyunda ~1.1 m). Blender +Y = önü, disk XY düzleminde.
#   cekirdek : küçük parlak kütle (kısa sarmal bantlar)
#   kanat    : dört orak kanat; her kanatta uzun keskin önder lif + iki kademe kısa, dişli arka lif (071'in lif yelpazesinden farklı: geniş orak)
#   kesik    : yakın kesişte tek ince yay (yarıçap 1, 125°), uçları incelir
#   sarmal   : uzak isabette açılan 6 ayrı düz sarmal kol (kök merkezde R=0)
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import basla, disa_aktar
from f71_yardim import *
from mathutils import Vector

ID = "futon_rasenrenshuriken"
basla(75)
Z = Vector((0, 0, 1))

kur(kure(0.24, 10, 18, sekil=lambda d: 1.0 + 0.06 * math.sin(math.atan2(d.y, d.x) * 4 + d.z * 4),
         rfn=lambda d: 0.05, bfn=lambda d: 0.6 + 0.3 * math.sin(math.atan2(d.y, d.x) * 2 + d.z * 6), gfn=lambda d: 0.4, olc=(1, 1, 0.75)), "cekirdek")

kn = []
for w in range(4):
    th0 = w * math.tau / 4
    # önder lif: orak (dışa doğru genişleyip uçta kıvrılır)
    for f, (boy, kay, gen0, g) in enumerate(((1.0, 0.0, 0.085, 1.0), (0.78, -0.22, 0.05, 0.5), (0.62, -0.42, 0.04, 0.35))):
        pts = []
        for i in range(14):
            u = i / 13
            rr = 0.22 + (boy - 0.22) * u
            a = th0 + kay - 0.75 * u ** 1.8
            pts.append(Vector((math.cos(a) * rr, math.sin(a) * rr, 0.04 * math.sin(math.pi * u) * (1 - f * 0.6))))
        dis = (lambda f: (lambda u: 1.0 + (0.35 * (math.sin(u * 23) > 0.3) if f > 0 else 0.0)))(f)   # arka kademeler dişli
        kn.append(serit(pts, (lambda gen0, dis: (lambda u: gen0 * math.sin(math.pi * min(1.0, 0.25 + u * 0.85)) ** 0.7 * dis(u) + 0.004))(gen0, dis),
                        lambda i, u, t: Z, kama=0.35, g=(lambda g: (lambda u: g))(g), b=random.random(), uv_boy=2.0))
kur(birlestir(*kn), "kanat")

pts = [Vector((math.cos(a), math.sin(a), 0.0)) for a in [-1.09 + 2.18 * i / 27 for i in range(28)]]
kur(serit(pts, lambda u: 0.05 * math.sin(math.pi * u) ** 0.8 + 0.003, lambda i, u, t: Z, kama=0.5, g=lambda u: 1.0, b=0.5, uv_boy=3.0,
          r=lambda u: 0.1 + 0.6 * abs(u * 2 - 1)), "kesik")

sr = []
for k in range(6):
    a0 = k * math.tau / 6
    pts = []
    for i in range(18):
        u = i / 17
        rr = 0.1 + 0.9 * u
        a = a0 + 1.6 * math.log(1 + 3 * u)
        pts.append(Vector((math.cos(a) * rr, math.sin(a) * rr, 0.05 * math.sin(u * 5 + k))))
    sr.append(serit(pts, lambda u: 0.06 * (1.0 - 0.7 * u) + 0.005, lambda i, u, t: Z, kama=0.4, g=lambda u: 1.0 - 0.5 * u, b=random.random(),
                    uv_boy=2.0, r=lambda u: u))
kur(birlestir(*sr), "sarmal")

disa_aktar(ID)
if "--onizle" in sys.argv:
    bpy.data.objects["kesik"].location.x -= 2.4
    bpy.data.objects["sarmal"].location.x += 2.4
    onizle(ID, [("ust", (0, -0.01, 10), (0, 0, 0), 7.0), ("capraz", (-4, -5, 3), (0, 0, 0), 7.0)])
