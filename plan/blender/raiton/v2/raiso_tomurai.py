# Raiton kart 014 · Raisō Tomurai (palet E): gitgide incelen zincir şimşek. Her sıçrama önceki hedefte başlar; kalınlık ve çatal sayısı
# kademe kademe azalır (kemer0 kalın, 5 çatal → kemer4 ince, çatalsız). Kemerler 6 m (+Y), ortası hafif kalkık.
# Parçalar: kemer0-4, yas (gövdeyi saran kısa yaylar, 1.6 m silindir), son (son bağlantıdaki küçük yıldız çıtırtı). Çıkış: godot/data/fx_raiso_tomurai.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r1120_yardim import *

basla(14)
L0 = 6.0
KAL = [0.085, 0.064, 0.048, 0.036, 0.026]
CATAL = [5, 3, 2, 1, 0]

for k in range(5):
    r = random.Random(20 + k)
    y = YapA()
    ana = kirik_yol(Vector((0, 0, 0)), Vector((0, L0, 0)), derin=5, sapma=0.14 - 0.012 * k, rnd=r)
    ana = [p + Vector((0, 0, 0.55 * math.sin(math.pi * p.y / L0))) for p in ana]   # kemer
    kanal(y, ana, lambda u, w=KAL[k]: w * (1.15 - 0.3 * u), g=1.0, b=k / 5, sivri=0.0)
    if CATAL[k]:
        dallar(y, ana, CATAL[k], 1.1 - 0.12 * k, KAL[k] * 0.38, r, g=0.0, b0=0.4, aci=40.0, u_ar=(0.1, 0.8))
    y.kur("kemer%d" % k)

# gövdeyi saran kısa yaylar: silindir (r 0.32, 1.6 m) üstünde dolanan 4 kırık yay
r = random.Random(77)
y = YapA()
for k in range(4):
    a0 = r.uniform(0, math.tau)
    z0 = 0.2 + k * 0.35
    pts = []
    for i in range(9):
        u = i / 8
        a = a0 + u * r.uniform(1.6, 2.4)
        pts.append(Vector((math.cos(a) * 0.32, math.sin(a) * 0.32, z0 + u * r.uniform(-0.25, 0.35))) + Vector((r.uniform(-0.03, 0.03), r.uniform(-0.03, 0.03), r.uniform(-0.04, 0.04))))
    kanal(y, pts, 0.026 if k % 2 == 0 else 0.016, g=1.0 if k % 2 == 0 else 0.0, b=k / 4, sivri=0.4)
y.kur("yas")

# son bağlantı: 6 kısa ışınlı küçük yıldız
y = YapA()
for k in range(6):
    a = k * math.tau / 6 + r.uniform(-0.3, 0.3)
    e = r.uniform(-0.6, 0.6)
    uc = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * r.uniform(0.35, 0.55)
    kanal(y, kirik_yol(Vector((0, 0, 0)), uc, derin=2, sapma=0.3, rnd=r), 0.022, g=0.5, b=k / 6, sivri=0.6)
y.kur("son")

disa_aktar("raiso_tomurai")
if "--onizle" in sys.argv:
    for k in range(5):
        bpy.data.objects["kemer%d" % k].location = (-6 + k * 3.0, -3, 1.1)
    bpy.data.objects["yas"].location = (-4, -6, 0)
    bpy.data.objects["son"].location = (-2, -6, 1.0)
    onizle_r("raiso_tomurai", "E", acilar=[("yan", (14, 0, 2), (0, 0, 1.2), 14.0), ("capraz", (-12, -14, 8), (0, 0, 1), 14.0), ("ust", (0, 0, 20), (0, 0, 0), 15.0)])
