# Fūton rehberi kart 071 · Chōōdama Rasenshuriken (palet R): ortak chakrayla kurulan çok geniş TEK disk.
# Birim: kanat yarıçapı 1.0 (oyunda ~3.4 m'ye ölçeklenir). Blender +Y = uçuş önü (Godot -Z), +Z = yukarı; disk XY düzleminde.
# Parçalar:
#   cekirdek  : basık kütle; ton bantları (B) üç eğik sarmal halinde döner (kütle gölgelendiricisi)
#   yorunge   : çekirdeği üç farklı eğim düzleminde saran akış lifleri (rehber Blender 3)
#   kanat     : dört kanat; her kanat 6 lif: önder lif uzun ve keskin (G=1), arkadakiler kısa → parçalı arka kenar
#   cevre     : kanat uçlarının dışında kısa, kesintili çevre çizgileri (yüksek hızda tek tek kanat kaybolmasın)
#   akis_a/_b : hazırlıkta iki ayrı kaynaktan (kullanıcı + destek chakrası) merkeze sarmalla akan iki akım (R kökte, 1 merkezde)
#   dis_halka : temasta açılan uzun yatay dış halka (üç uzun yay, aralarda boşluk)
#   bulut     : içindeki yoğun kesme bulutu: 40 küçük hilal bıçak, basık bir hacme dağılmış
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import basla, disa_aktar
from f71_yardim import *
from mathutils import Vector

ID = "chooodama_rasenshuriken"
basla(71)
Z = Vector((0, 0, 1))

# ---- çekirdek: basık (z 0.8), üç sarmal bant
def b_cek(d):
    a = math.atan2(d.y, d.x)
    return 0.55 + 0.32 * math.sin(a * 3.0 + d.z * 7.0) + 0.1 * noise.noise(d * 3.0)
cek = kure(0.27, 12, 22, sekil=lambda d: 1.0 + 0.05 * math.sin(math.atan2(d.y, d.x) * 6 + d.z * 5), rfn=lambda d: 0.05 + 0.1 * abs(d.z),
           bfn=b_cek, gfn=lambda d: 0.3, olc=(1, 1, 0.8))
kur(cek, "cekirdek")

# ---- yörünge lifleri: üç eğik düzlem
yor = []
for k, (eg, yar) in enumerate(((0.35, 0.33), (-0.5, 0.36), (1.2, 0.31))):
    for q in range(2):
        pts = []
        a0 = q * math.pi + k
        for i in range(17):
            u = i / 16
            a = a0 + u * math.pi * 1.55
            p = Vector((math.cos(a) * yar, math.sin(a) * yar, 0.012 * math.sin(u * 9)))
            p.rotate(Matrix.Rotation(eg, 3, 'X'))
            p.rotate(Matrix.Rotation(k * 1.05, 3, 'Z'))
            pts.append(p)
        yor.append(serit(pts, lambda u: 0.022 * (1.0 - 0.6 * u), lambda i, u, t, P=pts: P[i].normalized(), kama=0.3,
                         g=lambda u: 0.9 - 0.5 * u, b=random.random(), uv_boy=2.0))
kur(birlestir(*yor), "yorunge")

# ---- kanatlar: 4 × 6 lif. Dönüş yönü +Z etrafında saat yönü tersine; lifler geriye (dönüşe ters) kıvrılır
kan = []
for w in range(4):
    th0 = w * math.tau / 4
    for f in range(5):
        boy = [1.0, 0.9, 0.8, 0.68, 0.55][f] * random.uniform(0.96, 1.03)
        kay = -f * 0.085                      # arkadaki lifler önder lifin gerisinde
        sup = 0.95 + 0.08 * f                 # geriye süpürme
        pts = []
        for i in range(15):
            u = i / 14
            rr = 0.24 + (boy - 0.24) * u
            a = th0 + kay - sup * u ** 1.35
            z = 0.035 * math.sin(math.pi * u) * (1 if f % 2 == 0 else -0.6) + 0.015 * f * u
            pts.append(Vector((math.cos(a) * rr, math.sin(a) * rr, z)))
        gen = (lambda f: (lambda u: (0.07 if f == 0 else 0.048 - 0.004 * f) * (1.0 - 0.75 * u ** 1.6) + 0.004))(f)
        kan.append(serit(pts, gen, lambda i, u, t: Z, kama=0.35 if f == 0 else 0.2,
                         g=(lambda f: (lambda u: 1.0 if f == 0 else 0.55 - 0.06 * f))(f), b=random.random(), uv_boy=3.0))
kur(birlestir(*kan), "kanat")

# ---- çevre: 16 kısa kesik çizgi
cev = []
for k in range(16):
    a0 = k * math.tau / 16 + random.uniform(-0.08, 0.08)
    yar = random.uniform(1.03, 1.12)
    pts = [Vector((math.cos(a0 - u * 0.24) * yar, math.sin(a0 - u * 0.24) * yar, random.uniform(-0.02, 0.02))) for u in [i / 7 for i in range(8)]]
    cev.append(serit(pts, lambda u: 0.012 * (1.0 - 0.5 * u) + 0.003, lambda i, u, t: Z, kama=0.3, g=lambda u: 0.7, b=random.random(), uv_boy=0.5))
kur(birlestir(*cev), "cevre")

# ---- iki giriş akımı: dıştan (R=0, yarıçap 3) merkeze (R=1) sarmal; a ve b karşı taraflardan
for ad, a0, egim in (("akis_a", 0.0, 0.5), ("akis_b", math.pi, -0.4)):
    hep = []
    for q in range(3):
        pts = []
        for i in range(26):
            u = i / 25
            rr = 3.0 * (1.0 - u) ** 1.2 + 0.25 * u
            a = a0 + q * 0.5 + u * math.pi * 1.8
            pts.append(Vector((math.cos(a) * rr, math.sin(a) * rr, egim * (1.0 - u) * rr * 0.35 + 0.05 * q)))
        hep.append(serit(pts, lambda u: 0.035 * (0.5 + u) * (1.0 - 0.4 * u), lambda i, u, t: Z, kama=0.25, g=lambda u: 0.4 + 0.6 * u,
                         b=random.random(), uv_boy=3.0, r=lambda u: u))
    kur(birlestir(*hep), ad)

# ---- dış halka: üç uzun yatay yay (yarıçap 1, yüksekliği az)
hal = []
for k in range(3):
    a0 = k * math.tau / 3 + 0.2
    pts = [Vector((math.cos(a0 + u * 1.85), math.sin(a0 + u * 1.85), 0.0)) for u in [i / 31 for i in range(32)]]
    hal.append(serit(pts, lambda u: 0.022 * (1.0 - 0.7 * abs(u * 2 - 1) ** 3), lambda i, u, t, P=pts: (P[i] * 0.25 + Z).normalized(), kama=0.5,
                     g=lambda u: 1.0, b=random.random(), uv_boy=4.0, r=lambda u: 0.15 + 0.6 * abs(u * 2 - 1)))
kur(birlestir(*hal), "dis_halka")

# ---- kesme bulutu: 40 küçük hilal, basık hacim (yarıçap 1, yükseklik 0.45)
bul = []
for k in range(30):
    m = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-0.45, 0.45)))
    while m.length > 1.0:
        m = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-0.45, 0.45)))
    yar = random.uniform(0.09, 0.17)
    eksen = Vector((random.uniform(-0.4, 0.4), random.uniform(-0.4, 0.4), 1.0)).normalized()
    a0 = random.uniform(0, math.tau)
    pts = []
    for i in range(9):
        u = i / 8
        a = a0 + u * 2.2
        p = Vector((math.cos(a) * yar, math.sin(a) * yar, 0.0))
        pts.append(p)
    s = serit(pts, lambda u: 0.02 * math.sin(math.pi * min(1.0, u * 1.1 + 0.05)) + 0.002, lambda i, u, t: Z, kama=0.4,
              g=lambda u: 1.0 - 0.6 * u, b=random.random(), uv_boy=0.6, r=lambda u: u * 0.8)
    q = Z.rotation_difference(eksen).to_matrix()
    s.V = [q @ v + m for v in s.V]
    bul.append(s)
kur(birlestir(*bul), "bulut")

disa_aktar(ID)
if "--onizle" in sys.argv:
    for ob in bpy.context.scene.objects:
        if ob.name.startswith("akis") or ob.name in ("dis_halka", "bulut"):
            ob.location.x += 3.5 if ob.name.startswith("akis") else -3.0
    onizle(ID, [("ust", (0, -0.01, 12), (0, 0, 0), 9.0), ("yan", (0, -12, 1.2), (0, 0, 0), 9.0),
                ("capraz", (-5, -6, 4), (0, 0, 0), 9.0), ("yakin", (0.8, -2.2, 1.4), (0, 0, 0), 2.8)])
