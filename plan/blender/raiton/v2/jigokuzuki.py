# Raiton kart 019 · Jigokuzuki (palet A): dört, üç veya tek parmaklı delici el. Dört uç geniş tarak (4 m), üç uç ortak kama (5.5 m),
# tek uç uzun mızrak (11 m); üç parmakta yan şok halkası, tek parmakta ince derin iz. Boylar oyundaki erişimle birebir (ölçek 1).
# Parçalar: yonhon, sanbon, ippon (kök 0, +Y), supurme (zeminde yatay kırık halka, yarıçap 4), parmak (parmak uçlarında kısa yaylar, 0.25 m).
# Çıkış: godot/data/fx_jigokuzuki.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r1120_yardim import *

basla(19)
rnd = random.Random(19)

# 4 parmak: dört paralel kısa diş (aralık 0.07), uçta hafif açılır (tarak)
y = YapA()
for k in range(4):
    x0 = (k - 1.5) * 0.035
    q = kirik_yol(Vector((x0, 0, 0)), Vector((x0 * 4.5, 4.0, rnd.uniform(-0.05, 0.05))), derin=4, sapma=0.03, rnd=rnd)
    kanal(y, q, lambda u: 0.032 * (1 - 0.5 * u), g=1.0, b=k / 4, sivri=0.35)
dallar(y, q, 2, 0.5, 0.012, rnd, g=0.0, b0=0.5, aci=30.0, u_ar=(0.1, 0.5))
y.kur("yonhon")

# 3 parmak: üç diş tek ortak kamaya birleşir (uçta tek sivri), kök tarafı kalın
y = YapA()
uc = Vector((0, 5.5, 0))
for k in range(3):
    x0 = (k - 1) * 0.04
    orta = Vector((x0 * 3.0, 2.2, (k - 1) * 0.04))
    q = kirik_yol(Vector((x0, 0, 0)), orta, derin=3, sapma=0.04, rnd=rnd) + kirik_yol(orta, uc, derin=4, sapma=0.025, rnd=rnd)[1:]
    kanal(y, q, lambda u: 0.045 * (1 - 0.55 * u), g=1.0, b=k / 3, sivri=0.3)
dallar(y, q, 3, 0.7, 0.014, rnd, g=0.0, b0=0.5, aci=28.0, u_ar=(0.05, 0.45))
y.kur("sanbon")

# 1 parmak: uzun ince mızrak; sıkı çekirdek, etrafında sarmal iki ince lif, uçta iğne
y = YapA()
ana = kirik_yol(Vector((0, 0, 0)), Vector((0, 11.0, 0)), derin=5, sapma=0.012, rnd=rnd)
kanal(y, ana, lambda u: 0.06 * (1 - 0.7 * u ** 0.8), g=1.0, b=0.1, sivri=0.25)
for k in range(2):
    pts = [p + Vector((math.cos(p.y * 2.6 + k * math.pi) * 0.07 * (1 - p.y / 11), 0, math.sin(p.y * 2.6 + k * math.pi) * 0.07 * (1 - p.y / 11))) for p in ana]
    kanal(y, pts, 0.012, g=0.0, b=0.4 + k * 0.3, sivri=0.4)
y.kur("ippon")

# Sanbon savuruşu: zeminde yatay kırık halka (yarıçap 4) + içe dönük kısa kıvrımlar
y = YapA()
n = 49
pts = []
for i in range(n):
    a = i / (n - 1) * math.tau
    rr = 4.0 * (1 + rnd.uniform(-0.04, 0.04))
    pts.append(Vector((math.cos(a) * rr, math.sin(a) * rr, 0.25 + rnd.uniform(-0.08, 0.08))))
pts[-1] = pts[0].copy()
kanal(y, pts, 0.05, g=1.0, b=0.2, sivri=0.0)
for k in range(10):
    a = k * math.tau / 10 + rnd.uniform(-0.2, 0.2)
    p0 = Vector((math.cos(a) * 4.0, math.sin(a) * 4.0, 0.25))
    kanal(y, kirik_yol(p0, p0 * 0.8 + Vector((0, 0, 0.5)), derin=2, sapma=0.2, rnd=rnd), 0.02, g=0.0, b=0.5, r0=0.5, r1=1.0, sivri=0.6)
y.kur("supurme")

# parmak uçları: el önünde kısa sıçrayan yaylar
y = YapA()
for k in range(5):
    a = rnd.uniform(0, math.tau)
    o = Vector((math.cos(a) * 0.03, 0, math.sin(a) * 0.03))
    kanal(y, kirik_yol(o, Vector((math.cos(a) * 0.12, rnd.uniform(0.12, 0.25), math.sin(a) * 0.12)), derin=2, sapma=0.3, rnd=rnd), 0.012, g=0.6, b=k / 5, sivri=0.5)
y.kur("parmak")

disa_aktar("jigokuzuki")
if "--onizle" in sys.argv:
    bpy.data.objects["yonhon"].location = (-2, -1, 1.2)
    bpy.data.objects["sanbon"].location = (0, -1, 1.2)
    bpy.data.objects["ippon"].location = (2, -1, 1.2)
    bpy.data.objects["parmak"].location = (-2, -1.6, 1.2)
    bpy.data.objects["supurme"].location = (0, 14, 0)
    onizle_r("jigokuzuki", "A", acilar=[("capraz", (-9, -6, 5), (0, 4, 1.2), 12.0), ("ust", (0, 6, 30), (0, 6, 0), 20.0)])
