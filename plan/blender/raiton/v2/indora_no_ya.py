# Raiton kart 020 · Indora no Ya (palet E) — YALNIZ MODEL (oyuna bağlanmadı: Susanoo yayı / dev beden sistemi içinde, rehber talimatı).
# Kiriş geriye çekilir, kirişten çıkan damarlar kalın ok gövdesine sarılır, uçta geniş baklava kesit; darbede dar yarık + genişleyen dallar.
# Parçalar: ok (14 m gövde: 5 sarmal damar + baklava uç, +Y), kiris (10 m dikey kiriş + ok gediğine akan damarlar), yarik (zeminde dar yarık + dallar).
# Ölçek: Susanoo boyu (oyunda sn.h() ile ölçeklenir). Çıkış: godot/data/fx_indora_no_ya.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r1120_yardim import *

basla(20)
rnd = random.Random(20)
L = 14.0

# ok gövdesi: merkez omurga + çevresinde sarmal 5 damar (kalın gövdeye sarılır)
y = YapA()
ana = kirik_yol(Vector((0, 0, 0)), Vector((0, L - 2.2, 0)), derin=5, sapma=0.015, rnd=rnd)
kanal(y, ana, 0.16, g=1.0, b=0.1, sivri=0.0)
for k in range(5):
    pts = []
    for i in range(41):
        u = i / 40
        yy = u * (L - 2.0)
        a = k * math.tau / 5 + u * 9.0
        rr = 0.32 * (0.4 + 0.6 * math.sin(math.pi * min(1, u * 1.2)))
        pts.append(Vector((math.cos(a) * rr + rnd.uniform(-0.03, 0.03), yy, math.sin(a) * rr + rnd.uniform(-0.03, 0.03))))
    kanal(y, pts, 0.05, g=0.6, b=k / 5, sivri=0.15)
# baklava uç: dört kenar (geniş baklava kesit), içte çapraz
uc0 = Vector((0, L - 2.4, 0))
ucs = Vector((0, L, 0))
koseler = [Vector((0.9, L - 1.6, 0)), Vector((0, L - 1.6, 0.45)), Vector((-0.9, L - 1.6, 0)), Vector((0, L - 1.6, -0.45))]
for p in koseler:
    kanal(y, kirik_yol(uc0, p, derin=2, sapma=0.06, rnd=rnd), 0.09, g=1.0, b=0.3, sivri=0.0)
    kanal(y, kirik_yol(p, ucs, derin=3, sapma=0.04, rnd=rnd), 0.09, g=1.0, b=0.3, sivri=0.4)
kanal(y, kirik_yol(koseler[0], koseler[2], derin=3, sapma=0.05, rnd=rnd), 0.05, g=0.5, b=0.6, sivri=0.0)
y.kur("ok")

# kiriş: dikey 10 m, gerili (ortası geride, gedik noktası), iki uçtan gediğe akan damarlar
y = YapA()
ged = Vector((0, -2.0, 0))
for s in (1, -1):
    q = kirik_yol(Vector((0, 0, s * 5.0)), ged, derin=4, sapma=0.03, rnd=rnd)
    kanal(y, q, 0.06, g=1.0, b=0.2, sivri=0.0)
    for k in range(3):
        q2 = [p + Vector((0.12 * math.sin(i * 1.4 + k * 2.1), 0, 0)) for i, p in enumerate(q)]
        kanal(y, q2, 0.02, g=0.0, b=0.4 + k * 0.1, sivri=0.0)
y.kur("kiris")

# darbe yarığı: dar uzun yarık (ileri) + çevresel genişleyen dallar (zemine yatık)
y = YapA()
kanal(y, kirik_yol(Vector((0, -3.5, 0.05)), Vector((0, 3.5, 0.05)), derin=4, sapma=0.03, rnd=rnd, duz=(1, 1, 0.1)), 0.12, g=1.0, b=0.1, sivri=0.3)
for k in range(10):
    a = k * math.tau / 10 + rnd.uniform(-0.2, 0.2)
    p0 = Vector((0, rnd.uniform(-2.5, 2.5), 0.05))
    kanal(y, kirik_yol(p0, p0 + Vector((math.cos(a), math.sin(a), 0)) * rnd.uniform(2.0, 4.0), derin=3, sapma=0.2, rnd=rnd, duz=(1, 1, 0.1)), 0.04, g=0.0, b=k / 10, r0=0.3, r1=1.0, sivri=0.6)
y.kur("yarik")

disa_aktar("indora_no_ya")
if "--onizle" in sys.argv:
    bpy.data.objects["ok"].location = (0, -6, 6)
    bpy.data.objects["kiris"].location = (0, -6, 6)
    bpy.data.objects["yarik"].location = (0, 14, 0)
    onizle_r("indora_no_ya", "E", acilar=[("capraz", (-16, -14, 12), (0, 2, 4), 26.0), ("yakin_uc", (-5, 4, 8), (0, 6.5, 6), 6.0)])
