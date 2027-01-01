# Fūton rehberi kart 074 · Bijū Rasengan (palet R + Bijūdama #171320): baskın kara, ince beyaz akımlı sıkıştırılmış Rasengan.
# Kara-ak 8:2 → görsel ağırlık: kara kütle + yalnız iki seyrek beyaz lif; dış kanat YOK. Birim: yarıçap 1 (oyunda 0.5 m).
#   kara       : kısa eksende (itiş ekseni +Y) basık koyu kütle; ton bantları sarmal (kütle gölgelendiricisi)
#   ak         : kütleyi aralıklı saran iki ince beyaz lif (kesik)
#   akis_kara  : hazırlıkta avuca dönerek akan dört koyu akım (R dışta 0, merkezde 1)
#   akis_ak    : tek beyaz akım (8'e 2)
#   dalga      : temasta dışa itilen KALIN dalga: kesiti tepeli halka (dibi koyu, tepesi açık), yarıçap 1
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import basla, disa_aktar, Yap
from f71_yardim import *
from mathutils import Vector

ID = "biju_rasengan"
basla(74)
Z = Vector((0, 0, 1))

kur(kure(1.0, 14, 26, sekil=lambda d: 1.0 + 0.05 * math.sin(math.atan2(d.z, d.x) * 4 + d.y * 6),
         rfn=lambda d: 0.04, bfn=lambda d: 0.22 + 0.16 * math.sin(math.atan2(d.z, d.x) * 2 + d.y * 6) + 0.05 * noise.noise(d * 4),
         gfn=lambda d: 0.3, olc=(1, 0.72, 1)), "kara")

ak = []
for k, eg in enumerate((0.6, -0.9)):
    eks = Vector((math.sin(eg), 0.3, math.cos(eg))).normalized()
    q = Z.rotation_difference(eks).to_matrix()
    for parca in range(3):          # aralıklı: her lif üç kısa parça
        a0 = parca * math.tau / 3 + k
        pts = [q @ Vector((math.cos(a0 + u * 1.3) * 1.06, math.sin(a0 + u * 1.3) * 1.06, 0.08 * math.sin(u * 7))) for u in [i / 13 for i in range(14)]]
        pts = [Vector((p.x, p.y * 0.75, p.z)) for p in pts]
        ak.append(serit(pts, lambda u: 0.045 * math.sin(math.pi * u) ** 0.5 + 0.004, lambda i, u, t, P=pts: P[i].normalized(), kama=0.3,
                        g=lambda u: 1.0, b=random.random(), uv_boy=1.2, r=lambda u: 0.1 + 0.6 * abs(u * 2 - 1)))
kur(birlestir(*ak), "ak")

for ad, adet, w in (("akis_kara", 4, 0.07), ("akis_ak", 1, 0.04)):
    hep = []
    for k in range(adet):
        a0 = k * math.tau / adet + (0.7 if adet == 1 else 0.0)
        pts = []
        for i in range(22):
            u = i / 21
            rr = 2.2 * (1.0 - u) + 0.35 * u
            a = a0 + u * math.pi * 1.6
            pts.append(Vector((math.cos(a) * rr, math.sin(a) * rr * 0.6, (1.0 - u) * 0.6 * math.sin(a0 * 3))))
        hep.append(serit(pts, lambda u, w=w: w * (0.6 + 0.6 * u) * (1.0 - 0.5 * u), lambda i, u, t: Z, kama=0.3, g=lambda u: 0.5 + 0.5 * u,
                         b=random.random(), uv_boy=2.5, r=lambda u: u))
    kur(birlestir(*hep), ad)

# kalın dalga: halka boyunca kesit (iç dip, tepe, dış dip) + alt yüz; B: dipte koyu, tepede açık (kütle gölgelendiricisi)
y = Yap()
N, M = 48, 9
idx = []
for i in range(N):
    a = math.tau * i / N
    yon = Vector((math.cos(a), math.sin(a), 0))
    sat = []
    for j in range(M):
        s = j / (M - 1)                      # 0 iç, 1 dış
        r = 0.78 + 0.32 * s
        h = 0.32 * math.sin(math.pi * s) ** 1.4 * (1.0 + 0.12 * math.sin(a * 5))
        p = yon * r + Z * (h + 0.04 * math.sin(a * 9 + s * 3))
        b = 0.12 + 0.75 * math.sin(math.pi * s) ** 3
        sat.append(y.nokta(p, 0.05 + 0.3 * s, 0.4, b, (i / N, s)))
    idx.append(sat)
for i in range(N):
    for j in range(M - 1):
        y.F.append((idx[i][j], idx[(i + 1) % N][j], idx[(i + 1) % N][j + 1], idx[i][j + 1]))
    y.F.append((idx[i][M - 1], idx[(i + 1) % N][M - 1], idx[(i + 1) % N][0], idx[i][0]))   # alt yüz (kapalı halka)
kur(y, "dalga")

disa_aktar(ID)
if "--onizle" in sys.argv:
    bpy.data.objects["akis_kara"].location.x += 3.5
    bpy.data.objects["akis_ak"].location.x += 3.5
    bpy.data.objects["dalga"].location.x -= 3.0
    onizle(ID, [("capraz", (-5, -6, 4), (0, 0, 0), 8.0), ("yakin", (1.6, -3.2, 1.2), (0, 0, 0), 2.8)],
           renkler={"kara": "KARA", "dalga": "KARA", "ak": "AK", "akis_ak": "AK", "akis_kara": "KARA"})
