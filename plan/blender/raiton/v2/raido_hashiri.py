# Raiton kart 012 · Raidō Hashiri (palet G): avuç yere basar, dipte parlak düğüm; kısa çatallar arazinin kıvrımını izleyerek ileri koşar,
# varışta son düğüm dik bir sütuna uzar (yerden göğe okunur), eski yol geriden kararır (koyu yarık).
# Parçalar: kok (yerde yıldız düğüm), yol0-2 (zemine yatık kırık parça, 1.2 m, +Y), sutun (9 m, R=0 yerde), sert_yarik0-1 (yanık yarık, ışık alır),
# tas0-2 (sütun dibinden fırlayan pahlı kırıntı). Çıkış: godot/data/fx_raido_hashiri.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r1120_yardim import *

basla(12)
rnd = random.Random(12)
ZEMIN = (1, 1, 0.12)

# ---------------------------------------------------------------- 1) dip düğümü: avucun altında yıldız (yere yatık 6 kol + 3 kısa dik diken)
y = YapA()
for k in range(6):
    a = k * math.tau / 6 + rnd.uniform(-0.3, 0.3)
    uc = Vector((math.cos(a), math.sin(a), 0)) * rnd.uniform(0.45, 0.7) + Vector((0, 0, 0.04))
    q = kirik_yol(Vector((0, 0, 0.06)), uc, derin=3, sapma=0.25, rnd=rnd, duz=ZEMIN)
    kanal(y, q, 0.045, g=1.0 if k % 2 == 0 else 0.5, b=k / 6, sivri=0.5)
for k in range(3):
    a = rnd.uniform(0, math.tau)
    q = kirik_yol(Vector((0, 0, 0.05)), Vector((math.cos(a) * 0.15, math.sin(a) * 0.15, rnd.uniform(0.3, 0.45))), derin=2, sapma=0.3, rnd=rnd)
    kanal(y, q, 0.03, g=0.0, b=0.5 + k * 0.1, sivri=0.6)
y.kur("kok")

# ---------------------------------------------------------------- 2) koşan parça: zemine yatık, yanal kırıklı (yükseklik düşük), 2-3 kısa çatal
for k in range(3):
    r = random.Random(40 + k)
    y = YapA()
    ana = kirik_yol(Vector((0, 0, 0.08)), Vector((0, 1.2, 0.08)), derin=3, sapma=0.22, rnd=r, duz=(1, 1, 0.2))
    kanal(y, ana, 0.05, g=1.0, b=k / 3, sivri=0.0)
    dallar(y, ana, 2 + k % 2, 0.45, 0.02, r, g=0.0, b0=0.4, aci=55.0, yukari=(0, 0, 1), derin=2,
           egim=lambda d: Vector((d.x, d.y, d.z * 0.15 + 0.04)).normalized())
    y.kur("yol%d" % k)

# ---------------------------------------------------------------- 3) sütun: yerden göğe, 9 m; tepede açılan dallar, dipte 4 kök
y = YapA()
ana = kirik_yol(Vector((0, 0, 0)), Vector((rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), 9.0)), derin=5, sapma=0.07, rnd=rnd)
kanal(y, ana, lambda u: 0.13 - 0.05 * u, g=1.0, b=0.1, sivri=0.12)
dallar(y, ana, 8, 1.8, 0.035, rnd, g=0.0, b0=0.3, aci=38.0, u_ar=(0.35, 0.95),
       egim=lambda d: (d + Vector((0, 0, 0.5))).normalized())
dallar(y, ana, 3, 1.0, 0.05, rnd, g=0.6, b0=0.6, aci=30.0, u_ar=(0.1, 0.4),
       egim=lambda d: (d + Vector((0, 0, 0.6))).normalized())
for k in range(4):
    a = k * math.tau / 4 + rnd.uniform(-0.4, 0.4)
    q = kirik_yol(Vector((0, 0, 0.05)), Vector((math.cos(a), math.sin(a), 0)) * rnd.uniform(0.9, 1.4) + Vector((0, 0, 0.03)), derin=3, sapma=0.25, rnd=rnd, duz=ZEMIN)
    kanal(y, q, 0.05, g=0.7, b=0.7, r0=0.0, r1=0.12, sivri=0.5)
y.kur("sutun")

# ---------------------------------------------------------------- 4) yanık yarık (koşan yolun ardında kararan iz; 1.2 m, ışık alır)
for k in range(2):
    r = random.Random(70 + k)
    yol = [Vector((r.uniform(-0.06, 0.06), i / 8 * 1.2, 0)) for i in range(9)]
    ob = DO.serit("sert_yarik%d" % k, yol, lambda u: 0.16 + 0.07 * math.sin(u * 9 + k), R=0.04, G=0.3, B=0.5, A=lambda u: 0.3 + 0.6 * u, kal=0.02, yuk=0.01)
    ob["sert"] = 1

# ---------------------------------------------------------------- 5) sütun dibinden fırlayan pahlı kırıntılar (temiz düz yüzler)
for k in range(3):
    s = 0.12 + 0.05 * k
    DO.kaya("tas%d" % k, DO.elips_nokta(14, s * 1.2, s, s * 0.8, tohum=k * 1.3, puruz=0.2), pah=0.018, R=0.5, A=1.0, B=0.3)

disa_aktar("raido_hashiri")
if "--onizle" in sys.argv:
    bpy.data.objects["kok"].location = (-2.5, -1.0, 0)
    for k in range(3):
        bpy.data.objects["yol%d" % k].location = (-2.5 + 0.05 * k, -0.6 + 1.2 * k, 0)
        bpy.data.objects["sert_yarik%d" % (k % 2)].location = (-1.0, -0.6 + 1.2 * k, 0) if k < 2 else (-1.0, 1.8, 0)
    bpy.data.objects["sutun"].location = (2.5, 0, 0)
    for k in range(3):
        bpy.data.objects["tas%d" % k].location = (2.5 + 0.6 * k - 0.6, -1.4, 0.1)
    onizle_r("raido_hashiri", "G", kati={"sert_yarik": ["4A4550", "2A2730", "141218"], "tas": "dT"},
             acilar=[("yan", (0, -16, 3.5), (0, 0, 3.5), 11.0), ("capraz", (-8, -8, 6), (0, 0, 1.5), 9.0), ("ust", (0, 0, 20), (0, 0, 0), 8.0)])
