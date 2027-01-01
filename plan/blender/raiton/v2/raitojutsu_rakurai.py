# Raitōjutsu: Rakurai v2 (Raiton rehberi kart 081, palet J): tepeden inen yıldırım kılıcı.
# Parçalar: bıçağa dolanan akım (+Y bıçak boyu 0..1), dalışta bıçağın arkasından dik sarkan tel kuyruğu (+Z 0..1, Godot'ta boy ölçeklenir),
# inişte uç çevresinden keskin taç, zemin halkası (yarıçap 1), üç pahlı taş, ışınsal çatlak izi dokusu.
# Çıkış: godot/data/fx_raitojutsu_rakurai.bin
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
from r81_90_yardim import *

basla(81)
rnd = random.Random(81)

# 1) bıçak akımı: bıçak boyunca kırık ana omurga (sırt tarafı kırık, kenar ince) + uçtan yukarı-geri kaçan 3 kısa kol
y = Y2()
pts = []
for i in range(11):
    u = i / 10
    a = u * 9.0 + rnd.uniform(-0.4, 0.4)
    pts.append(Vector((math.cos(a) * 0.035, 0.03 + u * 0.95, math.sin(a) * 0.035 + 0.01)))
y.ekle(kanal(y, pts, 0.05, 0.03, 1.0, 0.1))
for k in range(3):   # sırttan geri kopan kısa çatallar
    u = 0.35 + k * 0.25
    p0 = Vector((0, 0.03 + u * 0.95, 0.03))
    q = p0 + Vector((rnd.uniform(-0.12, 0.12), -rnd.uniform(0.15, 0.3), rnd.uniform(0.12, 0.25)))
    y.ekle(kanal(y, kirik(p0, q, 3, 0.2, rnd), 0.025, 0.008, 0.4, 0.3 + k * 0.2, r0=u, r1=min(1.0, u + 0.2)))
for k in range(3):   # uçtan kaçan kollar
    p0 = Vector((0, 0.95, 0))
    d = Vector((rnd.uniform(-0.4, 0.4), rnd.uniform(-0.2, 0.3), 1.0)).normalized()
    simsek(y, p0, p0 + d * rnd.uniform(0.35, 0.6), 0.028, rnd, n=5, sapma=0.2, G=0.5, dal=1, dal_boy=0.4, r0=0.7, r1=1.0)
y.kur("akim", sert=True)

# 2) tel kuyruğu: kökte kılıç (0), yukarı 1 m (Godot'ta boy = dalış yüksekliği); ana tel + seyrek ince yan lifler
y = Y2()
pts = kirik((0, 0, 0), (0, 0, 1.0), 14, 0.035, rnd)
y.ekle(kanal(y, pts, 0.09, 0.035, 1.0, 0.2, A=(1.0, 0.2)))
for k in range(5):
    i = 2 + k * 2
    p0 = pts[i]
    q = p0 + Vector((rnd.uniform(-0.08, 0.08), rnd.uniform(-0.08, 0.08), rnd.uniform(0.05, 0.12)))
    y.ekle(kanal(y, kirik(p0, q, 3, 0.3, rnd), 0.03, 0.01, 0.25, 0.5, A=(0.7, 0.3), r0=i / 14, r1=min(1.0, i / 14 + 0.1)))
y.kur("kuyruk", sert=True)

# 3) taç: uç çevresinden yukarı-dışa açılan 9 keskin diken (tabanda ince halka)
y = Y2()
for k in range(9):
    a = k / 9 * math.tau + rnd.uniform(-0.15, 0.15)
    p0 = Vector((math.cos(a) * 0.25, math.sin(a) * 0.25, 0.05))
    boy = rnd.uniform(1.1, 1.8) * (1.0 if k % 2 == 0 else 0.65)
    q = Vector((math.cos(a) * (0.6 + boy * 0.35), math.sin(a) * (0.6 + boy * 0.35), boy))
    simsek(y, p0, q, 0.17 if k % 2 == 0 else 0.11, rnd, n=5, sapma=0.1, G=1.0 if k % 2 == 0 else 0.6, dal=1, dal_boy=0.35)
cem = [Vector((math.cos(i / 24 * math.tau) * 0.3, math.sin(i / 24 * math.tau) * 0.3, 0.05 + 0.03 * math.sin(i * 2.3))) for i in range(25)]
y.ekle(kanal(y, cem, 0.07, 0.07, 0.8, 0.0))
y.kur("tac", sert=True)

# 4) zemin halkası: yere yatık kırık çember (yarıçap 1) + dışa kısa kırık ışınlar (taş üstünde keskin çizgi)
y = Y2()
cem = []
for i in range(33):
    a = i / 32 * math.tau
    rr = 1.0 + (rnd.uniform(-0.06, 0.06) if 0 < i < 32 else 0.0)
    cem.append(Vector((math.cos(a) * rr, math.sin(a) * rr, 0.03)))
y.ekle(kanal(y, cem, 0.09, 0.09, 1.0, 0.0, yassi=Vector((0, 0, 1))))
for k in range(10):
    a = k / 10 * math.tau + rnd.uniform(-0.2, 0.2)
    p0 = Vector((math.cos(a) * 0.35, math.sin(a) * 0.35, 0.04))
    q = Vector((math.cos(a) * rnd.uniform(1.05, 1.35), math.sin(a) * rnd.uniform(1.05, 1.35), 0.04))
    y.ekle(kanal(y, kirik(p0, q, 4, 0.12, rnd), 0.07, 0.015, 0.5, 0.4, yassi=Vector((0, 0, 1))))
y.kur("halka", sert=True)

# 5) pahlı taşlar (yerden kalkan parçalar)
for k in range(3):
    tas("tas%d" % k, (0.32 - k * 0.07, 0.26 - k * 0.05, 0.22 - k * 0.04), rnd)

disa_aktar("raitojutsu_rakurai", {"iz": catlak_dokusu(192, 81, kol=8, leke=0.3)})
if "--onizle" in sys.argv:
    onizle2("raitojutsu_rakurai", "J",
            yerlesim={"akim": (0, 0, 0), "kuyruk": (1.5, 0, 0), "tac": (4.0, 0, 0), "halka": (7.5, 0, 0), "tas0": (10, 0, 0.2), "tas1": (10.8, 0, 0.2), "tas2": (11.5, 0, 0.2)},
            govde={"tas0": ["9C9AA0", "66656D", "34333A"], "tas1": ["9C9AA0", "66656D", "34333A"], "tas2": ["9C9AA0", "66656D", "34333A"]},
            acilar=[("yan", (6, -14, 1.2), (6, 0, 0.8), 13.5), ("capraz", (12, -8, 7), (5.5, 0, 0.3), 12.0)])
