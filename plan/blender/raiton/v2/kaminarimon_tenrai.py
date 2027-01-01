# Raiton: Tenrai Chū v2 (Raiton rehberi kart 072, palet G): gökte yoğun ışık halkası → kalın merkez + çevresinde kopuk dik lifler birlikte iner
# (taban geniş ve açık) → alt uç yassılaşır, çevreye kısa zemin damarları. Ön uyarı yerde ince sınır halkası (gerçek 5 m alan).
# Çıkış: godot/data/fx_kaminarimon_tenrai.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r71_80_yardim import *

basla(72)
UP = (0, 0, 1)

# 1) halka: gökteki ışık halkası (yarıçap 1, yatay; oyunda ~6 m), 4 kırık yay + içe bakan kısa kollar
y = Y()
for k in range(4):
    a0 = k / 4 * math.tau + random.uniform(-0.2, 0.2)
    pts = []
    for i in range(10):
        u = i / 9
        a = a0 + u * (math.tau / 4 + 0.35)
        r = 1.0 + random.uniform(-0.07, 0.07)
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r, random.uniform(-0.05, 0.05))))
    y.ekle(serit(pts, lambda u: 0.07 * (1 - abs(u - 0.5)) + 0.02, G=0.9, B=k / 4, yatik=UP))
for k in range(8):
    a = k / 8 * math.tau + random.uniform(-0.2, 0.2)
    p0 = Vector((math.cos(a), math.sin(a), 0)) * 1.0
    pts = kirik(p0, p0 * 0.45 + Vector((0, 0, -0.1)), 3, 0.08, yon_kisit=UP)
    y.ekle(serit(pts, lambda u: 0.03 * (1 - u) + 0.006, G=0.2, B=random.random(), yatik=UP))
y.kur("halka")

# 2) uyari: yerde ince, kesik sınır halkası (yarıçap 1; oyunda gerçek vuruş yarıçapına ölçeklenir)
y = Y()
for k in range(10):
    a0 = k / 10 * math.tau
    pts = [Vector((math.cos(a0 + u * 0.5) * 1.0, math.sin(a0 + u * 0.5) * 1.0, 0)) for u in [i / 5 for i in range(6)]]
    y.ekle(serit(pts, lambda u: 0.012, G=0.0, B=k / 10, yatik=UP))
y.kur("uyari")

# 3) sutun: 32 m; R = 0 gökte (kök) → 1 yerde. Kalın merkez (3 iç içe kırık kanal) + 10 kopuk dik lif
random.seed(721)
y = Y()
ana = kirik((0, 0, 32), (0, 0, 0), 22, 0.55)
y.ekle(serit(ana, lambda u: 0.75 + 0.15 * u, G=1.0, B=0.3))
for k in range(2):
    yan = kirik((random.uniform(-0.4, 0.4), random.uniform(-0.4, 0.4), 32), (random.uniform(-0.5, 0.5), random.uniform(-0.5, 0.5), 0), 18, 0.8)
    y.ekle(serit(yan, lambda u: 0.32 + 0.08 * u, G=0.7, B=0.5 + k * 0.2))
for k in range(10):   # kopuk dik lifler: her biri sütunun bir parçası boyunca, dışta
    a = k / 10 * math.tau + random.uniform(-0.2, 0.2)
    r = random.uniform(1.6, 3.4)
    z1 = random.uniform(8, 30)
    z0 = max(0.0, z1 - random.uniform(6, 16))
    p1 = Vector((math.cos(a) * r, math.sin(a) * r, z1))
    p0 = Vector((math.cos(a) * r * random.uniform(1.0, 1.25), math.sin(a) * r * random.uniform(1.0, 1.25), z0))
    pts = kirik(p1, p0, 7, 0.35)
    u1 = 1 - z1 / 32; u0 = 1 - z0 / 32
    y.ekle(serit(pts, lambda u: 0.15 * math.sin(u * math.pi) + 0.03, G=0.15, B=random.random(), R0=u1, R1=u0))
y.kur("sutun")

# 4) taban: yassılaşan alt uç (yere yatık geniş kısa dişler, kök merkez)
random.seed(722)
y = Y()
for k in range(11):
    a = k / 11 * math.tau + random.uniform(-0.15, 0.15)
    b = random.uniform(1.4, 2.6)
    pts = kirik((0, 0, 0.15), (math.cos(a) * b, math.sin(a) * b, 0.05), 3, 0.2, yon_kisit=UP)
    y.ekle(serit(pts, lambda u: 0.45 * (1 - u) ** 1.2 + 0.03, G=0.8, B=random.random(), yatik=UP))
y.kur("taban")

# 5) damar: zemine kısa damarlar (r 1.5 → 5 m), R = yarıçap / 5 (dışa doğru açılır), A = yarıçap (içteki önce söner)
random.seed(723)
y = Y()
for k in range(9):
    a = k / 9 * math.tau + random.uniform(-0.2, 0.2)
    b = random.uniform(3.6, 5.0)
    p0 = Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, 0.04))
    pts = kirik(p0, Vector((math.cos(a) * b, math.sin(a) * b, 0.04)), 7, 0.35, yon_kisit=UP)
    y.ekle(serit(pts, lambda u: 0.09 * (1 - u) + 0.015, G=0.45, B=random.random(), R0=0.26, R1=b / 5, A=lambda u: 0.6 + 0.4 * u, yatik=UP))
    dallar(y, pts, 2, 1.0, 0.035, G=0.1, ileri=0.5, n=3, yatik=UP, A=lambda u: 0.8)
y.kur("damar")

# 6) kaya: yerden kalkan üç pahlı taş parçası
for k in range(3):
    kaya("kaya%d" % k, [0.22, 0.16, 0.28][k], 730 + k)

disa_aktar("kaminarimon_tenrai", {"yanik": iz_dokusu(128, 72, 0.05, 11)}, seviye=1)
if "--onizle" in sys.argv:
    bpy.data.objects["halka"].location = (0, 0, 34)
    bpy.data.objects["halka"].scale = (6, 6, 6)
    bpy.data.objects["uyari"].scale = (5, 5, 5)
    for k in range(3):
        bpy.data.objects["kaya%d" % k].location = (3 + k, -3, 1)
    onizle_r("kaminarimon_tenrai", {"kaya0": ["4A4038", "7A6A5C", "A09080"], "kaya1": ["4A4038", "7A6A5C", "A09080"], "kaya2": ["4A4038", "7A6A5C", "A09080"]},
             [("yan", (40, 0, 17), (0, 0, 17), 40.0), ("ust", (0, 0, 60), (0, 0, 0), 14.0), ("taban", (12, -12, 6), (0, 0, 1), 12.0)], varsayilan="G")
