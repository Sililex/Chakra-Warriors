# Raisenshō v2 (Raiton rehberi kart 082, palet E): avuç darbesinden arkadaki hedeflere geçiş.
# Parçalar: avuçta yük düğümü (el), çarpan avuçta sıkışan basık yıldız (avuc, +Y yüzü öne), ilk temastan sonra arkaya devam eden dallar (arka, +Y 0..3.5),
# ikincil hedefe atlayan ince zincir (zincir, +Y 0..1, Godot'ta boy ölçeklenir), hedef bedenine sarılan ince yaylar (sar, boy 1.8).
# Çıkış: godot/data/fx_raisensho.bin
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
from r81_90_yardim import *

basla(82)
rnd = random.Random(82)

# 1) el yükü: avucun çevresinde 6 kısa kırık yay (yarıçap ~0.14) + iç düğüm
y = Y2()
for k in range(6):
    a0 = k / 6 * math.tau
    pts = []
    for i in range(6):
        a = a0 + i * 0.32
        rr = 0.1 + 0.05 * math.sin(i * 1.7 + k)
        pts.append(Vector((math.cos(a) * rr, rnd.uniform(-0.05, 0.08), math.sin(a) * rr)))
    y.ekle(kanal(y, pts, 0.035, 0.012, 1.0 if k % 2 == 0 else 0.5, k / 6))
for k in range(4):
    d = Vector((rnd.uniform(-1, 1), rnd.uniform(-0.3, 1), rnd.uniform(-1, 1))).normalized()
    y.ekle(kanal(y, kirik((0, 0, 0), d * 0.24, 3, 0.3, rnd), 0.03, 0.008, 0.3, 0.5))
y.kur("el", sert=True)

# 2) avuç yıldızı: öne bakan basık disk; kısa yoğun ışınlar (sıkışmış akım), merkezde kalın düğüm halkası
y = Y2()
for k in range(14):
    a = k / 14 * math.tau + rnd.uniform(-0.1, 0.1)
    boy = rnd.uniform(0.35, 0.6) * (1.0 if k % 3 else 1.35)
    q = Vector((math.cos(a) * boy, rnd.uniform(-0.04, 0.1), math.sin(a) * boy))
    simsek(y, (0, 0, 0), q, 0.09 if k % 3 == 0 else 0.06, rnd, n=4, sapma=0.16, G=1.0 if k % 3 == 0 else 0.55, dal=1, dal_boy=0.35)
cem = [Vector((math.cos(i / 16 * math.tau) * 0.13, 0.02, math.sin(i / 16 * math.tau) * 0.13)) for i in range(17)]
y.ekle(kanal(y, cem, 0.1, 0.1, 1.0, 0.0))
y.kur("avuc", sert=True)

# 3) arka dallar: temas noktasından ileri 3.5 m açılan 4 kol (yalnız ilk temastan sonra)
y = Y2()
for k in range(4):
    a = k / 4 * math.tau + 0.4 + rnd.uniform(-0.3, 0.3)
    q = Vector((math.cos(a) * rnd.uniform(0.7, 1.3), rnd.uniform(2.6, 3.5), math.sin(a) * rnd.uniform(0.5, 1.0)))
    simsek(y, (0, 0.1, 0), q, 0.11 if k == 0 else 0.08, rnd, n=8, sapma=0.12, G=1.0 if k == 0 else 0.6, dal=2, dal_boy=0.35, derin=2)
y.kur("arka", sert=True)

# 4) zincir: ikincil hedefe atlayan ince kanal (birim boy), iki küçük çatal
y = Y2()
simsek(y, (0, 0, 0), (0, 1.0, 0), 0.055, rnd, n=9, sapma=0.09, G=0.7, dal=2, dal_boy=0.18, dal_w=0.5)
y.kur("zincir", sert=True)

# 5) sarma: hedef bedenine dolanan 3 ince kırık yay (yerden 0.4 / 0.95 / 1.45 m)
y = Y2()
for k, h in enumerate([0.4, 0.95, 1.45]):
    a0 = rnd.uniform(0, math.tau)
    pts = []
    for i in range(9):
        a = a0 + i / 8 * math.tau * 0.75
        rr = 0.42 + rnd.uniform(-0.05, 0.05)
        pts.append(Vector((math.cos(a) * rr, math.sin(a) * rr, h + rnd.uniform(-0.12, 0.12))))
    y.ekle(kanal(y, pts, 0.05, 0.02, 0.5, k / 3))
y.kur("sar", sert=True)

disa_aktar("raisensho", {})
if "--onizle" in sys.argv:
    onizle2("raisensho", "E",
            yerlesim={"el": (0, 0, 1), "avuc": (1.5, 0, 1), "arka": (3.5, -1.5, 1), "zincir": (7, 0, 1), "sar": (8.5, 0, 0)},
            acilar=[("yan", (4.5, -12, 1.5), (4.5, 0, 1.3), 10.0), ("ust", (4.5, 0, 14), (4.5, 0, 0), 10.0)])
