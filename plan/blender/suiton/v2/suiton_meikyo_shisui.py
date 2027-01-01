# Suiton: Meikyō Shisui v2 (Suiton rehberi kart 010): yapanın önünde duran, kıpırtısız AYNA gibi su levhası (dönen kalkan değil).
# ayna: dikey oval levha (1.5 x 2.1 m, XZ düzleminde, +Y ileri yüz), yüzü dümdüz; üstten iki yana dökülen ince akan çerçeve,
#   alt kenardan yere damlayan üç ince akıntı; yüzde iki keskin çapraz parıltı bandı (köpük kanalı). A: alttan yukarı (çöküşte alttan boşalır).
# dikil: yerden ayna yüksekliğine yükselen ince su perdesi (alttan açılır). dalga: aynada halka halka yayılan sert kırışık (+Y ön yüz).
# cok: ayna yere boşalırken kırılan dikey dilimler (yerde).
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import basla, disa_aktar
from s001_yardim import *
import bpy
from mathutils import Vector, noise

basla(101)
random.seed(10)
W, H = 0.75, 1.05

ay = Y2()
NA, NR = 56, 8
on, ar = [], []
for j in range(NR + 1):
    rr = j / NR
    ro, ra = [], []
    for i in range(NA):
        a = i / NA * math.tau
        x, z = math.cos(a) * W * rr, math.sin(a) * H * rr
        zn = (z / H + 1) / 2
        par = (x * 0.9 + z * 0.55)
        g = 0.85 if (0.18 < par < 0.3) or (0.42 < par < 0.47) else 0.0
        ro.append(ay.n((x, 0.0, z), rr, g, 0.5, 0.05 + 0.9 * zn, (rr, i / NA)))
        ra.append(ay.n((x, -0.06, z), rr, 0.0, 0.5, 0.05 + 0.9 * zn, (rr, i / NA)))
    on.append(ro); ar.append(ra)
for j in range(NR):
    for i in range(NA):
        i2 = (i + 1) % NA
        ay.F.append((on[j][i], on[j][i2], on[j + 1][i2], on[j + 1][i]))
        ay.F.append((ar[j][i], ar[j + 1][i], ar[j + 1][i2], ar[j][i2]))
# çerçeve: iki yandan dökülen akan şerit (üst tepeden alta)
for s in (1, -1):
    yol = [Vector((math.cos(math.pi / 2 - s * a) * (W + 0.06), -0.03, math.sin(math.pi / 2 - s * a) * (H + 0.06))) for a in [u * math.pi for u in [i / 40 for i in range(41)]]]
    ay.ekle(serit_tup(yol, lambda u: (0.07 + 0.05 * u, 0.08 + 0.03 * u), m=6, yukari=Vector((0, 1, 0)),
                      kanal=lambda u, j, p: (u, 0.85 if j in (0, 1) else 0.25, u, 0.05 + 0.9 * (1 - u))))
for k in range(3):
    x0 = (k - 1) * 0.3
    z0 = -H * math.sqrt(max(0.0, 1 - (x0 / W) ** 2))
    yol = cr([(x0, -0.03, z0), (x0 + 0.02, -0.03, z0 - 0.3), (x0 - 0.02, -0.03, -1.05 - 0.05)], 8)
    ay.ekle(serit_tup(yol, lambda u: (0.035 * (1 - 0.5 * u), 0.035 * (1 - 0.5 * u)), m=6,
                      kanal=lambda u, j, p: (u, 0.3, 0.5, 0.02)))
ay.kur("ayna")

# dikil: ince perde (genişlik 1.4, yükseklik 2.2, alttan yukarı A)
dk = Y2()
ix = []
for j in range(13):
    v = j / 12
    row = []
    for i in range(17):
        u = i / 16
        x = (u - 0.5) * 1.4 * (1 - 0.4 * v)
        n = noise.noise(Vector((u * 3, v * 3, 2.2)))
        row.append(dk.n((x, 0.08 * n, v * 2.2), v, 0.85 if v > 0.88 or abs(u - 0.5) > 0.46 else 0.0, 0.5, 1.0 - 0.9 * v, (u, v)))
    ix.append(row)
for j in range(12):
    for i in range(16):
        dk.F.append((ix[j][i], ix[j][i + 1], ix[j + 1][i + 1], ix[j + 1][i]))
        dk.F.append((ix[j][i], ix[j + 1][i], ix[j + 1][i + 1], ix[j][i + 1]))
dk.kur("dikil")

# dalga: aynada üç sert halka (ön yüze yakın, +Y)
dl = Y2()
for k, r0 in enumerate((0.25, 0.5, 0.75)):
    hk = [[Vector((math.cos(i / 40 * math.tau) * (r0 + 0.04 * math.cos(b)), 0.04 + 0.04 * math.sin(b), math.sin(i / 40 * math.tau) * (r0 + 0.04 * math.cos(b)) * 1.3))
           for b in [j / 6 * math.tau for j in range(6)]] for i in range(41)]
    dl.ekle(halkali(hk, lambda i, j, p, k=k: (k / 2, 0.85 if k == 0 else 0.4, 0.5, 1.0 - 0.4 * k), kapa_on=False, kapa_arka=False))
dl.kur("dalga")

# cok: yerde kırılan dikey dilimler (yarım çember, +Y önde)
ck = Y2()
for k in range(9):
    a = (k / 8 - 0.5) * math.radians(150)
    d = Vector((math.sin(a), math.cos(a), 0)); yan = Vector((math.cos(a), -math.sin(a), 0))
    boy = random.uniform(0.6, 1.1)
    ck.ekle(yaprak(d * 0.3 + yan * 0.15, d * 0.3 - yan * 0.15, d * (0.8 + 0.4 * boy) + Vector((0, 0, 1.0 * boy)), kal=0.05, n=5, m=6, kivir=d * 0.3,
                   kanal=lambda u, v, p: (u, 0.85 if u > 0.6 else 0.1, 0.5, 1.0 - 0.8 * u)))
ck.kur("cok")
disa_aktar("suiton_meikyo_shisui", {})

if "--onizle" in sys.argv:
    sc = bpy.context.scene
    ob = {o.name: o for o in sc.objects}
    ob["ayna"].location = (0, 0.6, 1.05)
    ob["dikil"].location = (-2.5, 0.6, 0)
    ob["dalga"].location = (0, 0.6, 1.05)
    ob["cok"].location = (2.5, 0.6, 0)

    def poz(t):
        for o in sc.objects:
            if o.type == 'MESH' and o.data.materials:
                sonum_ayarla(o, 0.0)

    acilar = [("on", (0.5, 7.0, 1.6), (0, 0.6, 1.0), 40, None), ("yan", (7.0, 0.6, 1.6), (0, 0.6, 1.0), 40, None),
              ("omuz", (0.6, -3.5, 2.0), (0, 1.0, 1.0), 45, None), ("tepe", (0, 0.6, 10), (0, 0.6, 0), None, 7.0)]
    onizle_tam("suiton_meikyo_shisui", {"ayna": "J", "dikil": "J", "dalga": "J", "cok": "J"}, acilar, poz=poz,
               seridler=[("dur", 0.0, ((3.0, 6.0, 2.0), (0, 0.6, 1.0), 40, None))], olcek=(-1.0, -0.5, 0))
