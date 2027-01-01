# Bashura Raikyū v2 (Raiton rehberi kart 087, palet L): altın beyaz küreden açılan kısa kafes.
# Parçalar: avuçta toplanan altın halkalar (halka), beyaz çekirdek (cekirdek), çekirdek çevresinde dönen altın kenar (dis: ekvator halkası +
# iki uçta kısa çatal diş), kafes kaburgası (kaburga: alt kutuptan üst kutba yay, yarıçap 1, kök altta; Godot'ta 8 kez döner ve açılır).
# Çıkış: godot/data/fx_vajra_raikyu.bin
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
from r81_90_yardim import *

basla(87)
rnd = random.Random(87)

# 1) avuç halkaları: üç eğik altın halka (0.22 / 0.32 / 0.42)
y = Y2()
for k, rr in enumerate([0.22, 0.32, 0.42]):
    M = Matrix.Rotation(math.radians(25 + k * 50), 3, 'X') @ Matrix.Rotation(math.radians(k * 60), 3, 'Z')
    pts = [M @ Vector((math.cos(i / 24 * math.tau) * rr * rnd.uniform(0.96, 1.04), math.sin(i / 24 * math.tau) * rr * rnd.uniform(0.96, 1.04), 0)) for i in range(25)]
    pts[-1] = pts[0]
    y.ekle(kanal(y, pts, 0.045, 0.045, 1.0 if k == 0 else 0.6, k / 3))
y.kur("halka", sert=True)

# 2) çekirdek: sıkı beyaz yumak (yarıçap ~0.2)
y = Y2()
for k in range(9):
    d0 = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
    d1 = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
    pts = []
    for i in range(7):
        u = i / 6
        p = (d0 * (1 - u) + d1 * u)
        p = p.normalized() * 0.17 if p.length > 1e-3 else d0 * 0.17
        pts.append(p)
    y.ekle(kanal(y, pts, 0.11, 0.08, 1.0, k / 9))
y.kur("cekirdek", sert=True)

# 3) dış altın kenar: ekvator halkası (0.42) + kutuplarda dört kısa çatal diş (vajra ucu)
y = Y2()
pts = [Vector((math.cos(i / 32 * math.tau) * 0.42, math.sin(i / 32 * math.tau) * 0.42, 0.03 * math.sin(i * 1.7))) for i in range(33)]
y.ekle(kanal(y, pts, 0.07, 0.07, 1.0, 0.1))
for s in (-1, 1):
    for k in range(4):
        a = k / 4 * math.tau + 0.4
        p0 = Vector((0, 0, 0.3 * s))
        q = Vector((math.cos(a) * 0.18, math.sin(a) * 0.18, 0.62 * s))
        y.ekle(kanal(y, [p0, (p0 + q) * 0.5 + Vector((math.cos(a) * 0.08, math.sin(a) * 0.08, 0)), q], 0.06, 0.02, 0.7, 0.3 + k * 0.1))
    y.ekle(kanal(y, [Vector((0, 0, 0.2 * s)), Vector((0, 0, 0.72 * s))], 0.07, 0.02, 1.0, 0.5))
y.kur("dis", sert=True)

# 4) kaburga: kök alt kutup (0,0,0), (1,0,1) üzerinden üst kutup (0,0,2); hafif kırık, uçta kısa diş
y = Y2()
pts = []
for i in range(15):
    u = i / 14
    a = -math.pi / 2 + u * math.pi
    p = Vector((math.cos(a) * 1.0, 0, 1.0 + math.sin(a) * 1.0))
    if 0 < i < 14:
        p += Vector((rnd.uniform(-0.04, 0.04), rnd.uniform(-0.05, 0.05), rnd.uniform(-0.04, 0.04)))
    pts.append(p)
y.ekle(kanal(y, pts, 0.09, 0.06, 1.0, 0.2))
for k in range(2):
    i = 5 + k * 4
    p0 = pts[i]
    q = p0 + Vector((0.25, rnd.uniform(-0.15, 0.15), rnd.uniform(-0.1, 0.1)))
    y.ekle(kanal(y, kirik(p0, q, 3, 0.2, rnd), 0.04, 0.01, 0.3, 0.5, r0=i / 14, r1=i / 14 + 0.1))
y.kur("kaburga", sert=True)

disa_aktar("vajra_raikyu", {})
if "--onizle" in sys.argv:
    import bpy as _b
    src = _b.data.objects["kaburga"]
    for i in range(1, 8):
        cp = src.copy(); cp.data = src.data
        cp.rotation_euler = (0, 0, i * math.tau / 8)
        cp.location = (4, 0, 0)
        _b.context.scene.collection.objects.link(cp)
    onizle2("vajra_raikyu", "L",
            yerlesim={"halka": (-2, 0, 1), "cekirdek": (0, 0, 1), "dis": (0, 0, 1), "kaburga": (4, 0, 0)},
            acilar=[("yan", (1, -12, 1.2), (1, 0, 1.0), 8.5), ("capraz", (6, -6, 5), (1.5, 0, 0.8), 8.0)])
