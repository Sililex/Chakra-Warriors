# Raiton: Jūrokuchū Shibari v2 (Raiton rehberi kart 085, palet G): on altı dikme arasında sık elektrik ağı.
# Parçalar: dar taş kaide (kaide, pahlı), kaideden yükselen şimşek sütunu + üst yük düğümü (dikme, 3.2 m), iki komşu dikme arasındaki
# çapraz tel paneli (ag: dikmeler (4.5, 0) ve 22.5° ötesinde; Godot'ta 16 kez döndürülür), halka izi dokusu.
# Çıkış: godot/data/fx_raiton_jurokuchu_shibari.bin
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
from r81_90_yardim import *

basla(85)
rnd = random.Random(85)
RY = 4.5
H = 3.2

# 1) kaide: dar, uzun pahlı taş direk (yerden 0.9 m)
kd = tas("kaide", (0.26, 0.26, 1.0), rnd, basik=1.0, pah=0.14)
for v in kd.data.vertices:
    v.co.z += 0.45

# 2) dikme: kaideden yukarı kırık ana sütun + iki ince sarmal lif + tepede küçük yük düğümü
y = Y2()
simsek(y, (0, 0, 0.85), (0, 0, H), 0.13, rnd, n=9, sapma=0.05, G=1.0, dal=2, dal_boy=0.12, r0=0.0, r1=0.85)
for s in (0, 1):
    pts = [Vector((math.cos(i * 0.9 + s * 3.1) * 0.1, math.sin(i * 0.9 + s * 3.1) * 0.1, 0.85 + (H - 0.85) * i / 12)) for i in range(13)]
    y.ekle(kanal(y, pts, 0.04, 0.02, 0.3, 0.4 + s * 0.3, r0=0.0, r1=0.9))
for k in range(5):
    a = k / 5 * math.tau
    pts = [Vector((math.cos(a + i * 0.8) * 0.18 * (1 - i / 6), math.sin(a + i * 0.8) * 0.18 * (1 - i / 6), H + 0.05 * math.sin(i * 2 + k))) for i in range(6)]
    y.ekle(kanal(y, pts, 0.07, 0.03, 0.9, k / 5, r0=0.85, r1=1.0))
y.kur("dikme", sert=True)

# 3) ağ paneli: iki dikme arası 5 çapraz tel (zikzak X örgü) + üst ve orta yatay tel
p0 = Vector((RY, 0, 0))
a1 = math.tau / 16
p1 = Vector((RY * math.cos(a1), RY * math.sin(a1), 0))
y = Y2()
for k in range(3):   # çapraz teller
    z0 = 0.9 + k * 0.7
    z1 = z0 + 0.75
    y.ekle(kanal(y, kirik(p0 + Vector((0, 0, z0)), p1 + Vector((0, 0, z1)), 5, 0.06, rnd), 0.05, 0.04, 0.5, 0.1 + k * 0.2))
    y.ekle(kanal(y, kirik(p0 + Vector((0, 0, z1)), p1 + Vector((0, 0, z0)), 5, 0.06, rnd), 0.05, 0.04, 0.5, 0.2 + k * 0.2))
for z in (H - 0.05, 1.9):
    y.ekle(kanal(y, kirik(p0 + Vector((0, 0, z)), p1 + Vector((0, 0, z)), 6, 0.05, rnd), 0.07, 0.07, 1.0 if z > 2 else 0.6, 0.7))
y.kur("ag", sert=True)

# 4) halka izi dokusu: dikmelerin dibinde kavruk halka + içe kısa çatlaklar
S = 192
px = [0.0] * (S * S * 4)
for yy in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy / S * 2 - 1
        r = math.hypot(x, z); a = math.atan2(z, x)
        i = (yy * S + xx) * 4
        sinir = 0.92 + 0.03 * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, 0.5)))
        if abs(r - sinir) < 0.035 + 0.02 * noise.noise(Vector((x * 6, z * 6, 2))):
            px[i:i + 4] = [0.06, 0.07, 0.1, 0.9]
        elif abs(r - sinir) < 0.07:
            px[i:i + 4] = [0.12, 0.12, 0.14, 0.5]
        else:
            ka = (a / math.tau * 16) % 1.0
            if abs(ka - 0.5) < 0.02 and sinir - 0.2 < r < sinir:
                px[i:i + 4] = [0.07, 0.08, 0.1, 0.8]

disa_aktar("raiton_jurokuchu_shibari", {"iz": (S, px)})
if "--onizle" in sys.argv:
    T3 = ["A39C92", "6B655F", "36322F"]
    import bpy as _b
    # önizleme: tam halka (16 kopya)
    src = [_b.data.objects[n] for n in ("kaide", "dikme", "ag")]
    for i in range(1, 16):
        for ob in src:
            c = ob.copy(); c.data = ob.data
            c.rotation_euler = (0, 0, i * math.tau / 16)
            _b.context.scene.collection.objects.link(c)
    onizle2("raiton_jurokuchu_shibari", "G", govde={"kaide": T3},
            acilar=[("yan", (0, -16, 3.5), (0, 0, 1.6), 12.0), ("capraz", (9, -9, 8), (0, 0, 1.0), 13.0)])
