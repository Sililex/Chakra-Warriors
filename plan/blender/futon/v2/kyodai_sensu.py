# Kyodai Sensu: Sanban Boshi v2 (Fūton rehberi kart 049, palet D): dev yelpaze üç kez savrulur, her yıldızda rüzgâr büyür.
# yay0  : 1. savuruş — kısa, dar (±25°) beş akım çizgisi yelpazesi (yerelde 0 → 1 ileri; oyunda menzile ölçeklenir)
# yay1  : 2. savuruş — geniş (±35°), yedi daha kalın çizgi, iki katlı
# yay2  : 3. savuruş — en geniş (±45°), dokuz kalın, yukarı kıvrılan çizgi (cephenin tabanı)
# sarmal: 3. savuruşun dönerek yükselen kalın cephesi (dört helis şerit, yarıçap 1 → 1.6, boy 0 → 3; oyunda ölçeklenir)
# cek   : cephenin içine çekilen ince çizgiler (dıştan merkeze)
# Eksen: +Y ileri, +Z yukarı. Çıkış: godot/data/fx_kyodai_sensu.bin
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f41_yardim import *

basla(49)
ID = "kyodai_sensu"


def yelpaze(y, n, yari, gen, kalk, katlar=1, seed=0):
    random.seed(seed)
    for kat in range(katlar):
        for k in range(n):
            a = math.radians(-yari + 2 * yari * (k + 0.5) / n + random.uniform(-3, 3))
            z0 = 0.015 * kat + random.uniform(-0.01, 0.02)
            bas = random.uniform(0.08, 0.22)
            pts = []
            for i in range(12):
                u = i / 11
                r = bas + (1.0 - bas) * u
                aa = a + math.radians(8) * u * (1 if k % 2 else -1) * 0.5
                pts.append(Vector((math.sin(aa) * r, math.cos(aa) * r, z0 + kalk * u * u)))
            g0 = gen * random.uniform(0.7, 1.2)
            serit(y, pts, lambda u, g0=g0: g0 * math.sin(min(1.0, u * 1.3) * math.pi * 0.5 + 0.2) * (1 - 0.6 * u) + 0.002,
                  lambda u, p, t, a=a: (math.cos(a) * 0.0, -math.sin(0.25), math.cos(0.25)),
                  G=lambda u, v: 0.3 + 0.6 * math.sin(u * math.pi), B=random.random(), sirt=0.12, kesit=3)


y = Yap(); yelpaze(y, 5, 25, 0.018, 0.02, 1, 1); kur(y, "yay0")
y = Yap(); yelpaze(y, 7, 35, 0.024, 0.05, 2, 2); kur(y, "yay1")
y = Yap(); yelpaze(y, 9, 45, 0.03, 0.12, 2, 3); kur(y, "yay2")

# dönerek yükselen cephe: dört kalın helis şerit (radyal normal)
y = Yap()
for k in range(4):
    a0 = k / 4 * math.tau
    pts = []
    for i in range(30):
        u = i / 29
        a = a0 + u * math.radians(320)
        r = 1.0 + 0.6 * u
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r, 3.0 * u)))
    serit(y, pts, lambda u: 0.5 * math.sin(min(1.0, u * 1.4 + 0.1) * math.pi * 0.5) * (1 - 0.7 * u) + 0.03, lambda u, p, t: (p.x, p.y, 0),
          G=lambda u, v: 0.25 + 0.5 * (1 - u), B=k / 4, sirt=0.14, kesit=4)
kur(y, "sarmal")

# içe çekilen ince çizgiler: 2 m dışarıdan merkeze, alçak
y = Yap()
for k in range(8):
    a = k / 8 * math.tau + 0.2
    pts = []
    for i in range(14):
        u = i / 13
        r = 2.4 * (1 - u) + 0.15
        aa = a + u * 1.2
        pts.append(Vector((math.cos(aa) * r, math.sin(aa) * r, 0.3 + 0.5 * u + 0.2 * (k % 3))))
    serit(y, pts, lambda u: 0.035 * (1 - 0.5 * u), UST if False else (lambda u, p, t: (0, 0, 1)), G=0.4, B=k / 8, sirt=0.1, kesit=3)
kur(y, "cek")

disa_aktar(ID)
if "--onizle" in sys.argv:
    onizle2(ID, "fD", yerlesim={"yay1": (2.5, 0, 0), "yay2": (5.2, 0, 0), "sarmal": (9, 0.5, 0), "cek": (9, 0.5, 0)},
            acilar=[("ust", (4.5, 0.5, 12), (4.5, 0.51, 0), 12.0), ("capraz", (3, -6, 4), (5, 0.6, 0.8), 12.0)])
