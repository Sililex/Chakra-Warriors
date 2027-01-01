# 088 Suiton: Suichū: hedefin tam altından vuran dar, dik su pistonu (Suiton rehberi, palet W; geniş yan perde YOK).
# Parçalar: disk (ayak tabanında yoğunlaşan parlak disk, iç halkalar), piston (10 m dar dik çekirdek; yüzeyde dikey akış oyukları,
# A: tepeden kopar), tepe (pistonun ucunda kırılan dar taç), etek (tabanda dar sıçrama halkası), havuz (aşağı inen suyun toplandığı göl).
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s081_yardim import *

ID = "suiton_suichu"
basla(88)
H = 10.0

d = disk(1.2, halka=6, dilim=32, kenar=lambda a: 1.0 + 0.04 * math.sin(a * 6), yuk=lambda x, y, rr: 0.03 * math.cos(rr * 9.0) * (1 - rr) + 0.02)
g_ver(d, lambda v, r: 0.8 if (abs(r - 0.45) < 0.06 or r > 0.9) else 0.0)
kur(d, "disk")

# piston: dar dik sütun; taban biraz geniş, üst sabit; dikey akış oyukları (kesit dalgalı)
y = Yap()
m, n = 18, 16
hal = []
for i in range(n + 1):
    u = i / n
    zz = H * u
    r0 = 0.95 - 0.2 * min(1.0, u * 4) + 0.06 * math.sin(u * 23)
    hk = []
    for j in range(m):
        a = j / m * math.tau
        r = r0 * (1.0 + 0.07 * math.sin(a * 6 + u * 9.0))
        hk.append(y.nokta((math.cos(a) * r, math.sin(a) * r, zz), u, 0.0, 0.5, (u * 4.0, j / m)))
    hal.append(hk)
for i in range(n):
    for j in range(m):
        y.F.append((hal[i][j], hal[i][(j + 1) % m], hal[i + 1][(j + 1) % m], hal[i + 1][j]))
tp = y.nokta((0, 0, H + 0.3), 1.0, 0.0, 0.5, (4.0, 0.5))
for j in range(m):
    y.F.append((hal[-1][j], hal[-1][(j + 1) % m], tp))
g_ver(y, lambda v, r: 0.8 if (math.sin(math.atan2(v.y, v.x) * 6 + r * 9.0) > 0.85 or r > 0.93) else 0.0)
a_ver(y, lambda v, r: 1.05 - 0.95 * r + 0.06 * noise.noise(v * 2.0))
kur(y, "piston")

# tepe: ucunda yukarı ve dışa kırılan dar taç (kollar kısa, pistondan geniş değil)
y = Yap()
for k in range(9):
    a = k / 9 * math.tau + random.uniform(-0.2, 0.2)
    o = Vector((math.cos(a), math.sin(a), 0))
    t = dil(o * 0.45, o * 0.5 + Vector((0, 0, 1.0)), random.uniform(0.6, 1.1), random.uniform(0.1, 0.15), kalin=0.4,
            kivril=o * 0.5 - Vector((0, 0, 0.5)), n=6, m=4, evre=k / 9)
    y.ekle(t)
g_ver(y, lambda v, r: 0.85 if r > 0.6 else 0.0)
a_ver(y, lambda v, r: 1.0 - 0.85 * r)
kur(y, "tepe")

# etek: tabanda dar sıçrama halkası (dik, kısa diller)
y = Yap()
for k in range(12):
    a = k / 12 * math.tau + random.uniform(-0.12, 0.12)
    o = Vector((math.cos(a), math.sin(a), 0))
    t = dil(o * 1.15, o * 0.35 + Vector((0, 0, 1.0)), random.uniform(0.5, 0.9), random.uniform(0.09, 0.13), kalin=0.4,
            kivril=o * 0.25, n=6, m=4, evre=k / 12)
    y.ekle(t)
g_ver(y, lambda v, r: 0.85 if r > 0.65 else 0.0)
a_ver(y, lambda v, r: 1.0 - 0.85 * r)
kur(y, "etek")

# havuz: düşen suyun toplandığı göl (yarıçap 1; oyunda 3.4)
hv = disk(1.0, halka=5, dilim=32, kenar=lambda a: 1.0 + 0.08 * math.sin(a * 5 + 0.3) + 0.04 * math.sin(a * 11),
          yuk=lambda x, yy, rr: 0.03 * (1 - rr * rr))
g_ver(hv, lambda v, r: 0.8 if r > 0.88 else 0.0)
a_ver(hv, lambda v, r: 1.0 - 0.75 * r + 0.15 * noise.noise(v * 4))
kur(hv, "havuz")

disa_aktar(ID)

if "--onizle" in sys.argv:
    bpy.data.objects["havuz"].scale = (3.4, 3.4, 1)
    yer = {"tepe": (0, 0, H), "disk": (5, 0, 0)}
    manken(kay=(0.0, -0.2, H - 0.3))
    tur = {k: ("su", "W") for k in ("disk", "piston", "tepe", "etek", "havuz")}
    tur["manken"] = ("su", "GRI")
    onizle(ID, tur, [("on", (2.0, -22.0, 6.0), (2.0, 0, 5.0), 35), ("ust", (4.0, -9.0, 14.0), (1.0, 0, 6.0), 35)], yer)
