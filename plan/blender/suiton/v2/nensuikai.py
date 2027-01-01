# 089 Nensuikai: ağır, tek parça yapışkan su hamuru (Suiton rehberi, palet Y). Şurup iplerinden farklı: TEK geniş kütle.
# Parçalar: topla (avuçta sarkan topak), kutle (uçan kütle: dolgun ön yüz, yüzey gerilimiyle uzayan arka uç; +Y ileri),
# yapis (hedefin dizden ayağa çöken kalın kılıfı; sarkık damla uçları), taban (esneyen kalın taban), iplik (tabandan bacağa esneyen
# kalın bağlar), ak (bırakınca yayılan yapışkan göl).
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s081_yardim import *

ID = "nensuikai"
basla(89)

t = kure(0.17, 0.16, 0.15, m=14, n=8, evre=0.2, sekil=lambda d, z01: 1.0 + 0.25 * max(0.0, -d.z) ** 3 + 0.08 * noise.noise(d * 2.5))
g_ver(t, lambda v, r: 0.0)
kur(t, "topla")

k = kutle("kutle", 0.42, -1.05, 0.42, 0.5, loblar=3, kivrim=5, lob_guc=0.18, kiv_guc=0.04, gurultu=0.06, m=20, n=16, basik=0.4, evre=0.4)
g_ver(k, lambda v, r: 0.7 if (r < 0.12 and noise.noise(v * 6) > 0.2) else 0.0)
a_ver(k, lambda v, r: 1.0 - 0.6 * r)
kur(k, "kutle")

# yapis: dizden (0.55) ayağa (0) kalın, topak topak kılıf; altta genişler, kenarından sarkık damlalar
y = Yap()
m, n = 18, 8
hal = []
for i in range(n + 1):
    u = i / n
    zz = 0.6 * u
    r0 = 0.46 - 0.16 * u
    hk = []
    for j in range(m):
        a = j / m * math.tau
        r = r0 * (1.0 + 0.12 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, zz * 4))))
        hk.append(y.nokta((math.cos(a) * r, math.sin(a) * r * 0.85, zz), u, 0.0, 0.5, (j / m, u)))
    hal.append(hk)
for i in range(n):
    for j in range(m):
        y.F.append((hal[i][j], hal[i][(j + 1) % m], hal[i + 1][(j + 1) % m], hal[i + 1][j]))
# üst kenar içe kıvrık dudak
for j in range(m):
    pass
for k_ in range(5):
    a = k_ / 5 * math.tau + 0.3
    o = Vector((math.cos(a), math.sin(a) * 0.85, 0))
    dr = tup([o * 0.33 + Vector((0, 0, 0.5 - 0.09 * i)) + o * 0.02 * i for i in range(5)], lambda u: (0.05 * (1 - 0.3 * u) + (0.03 if u > 0.8 else 0), 0.05), m=6, evre=k_ / 5)
    y.ekle(dr)
g_ver(y, lambda v, r: 0.0)
a_ver(y, lambda v, r: 1.0 - 0.55 * min(1.0, v.z / 0.6))
kur(y, "yapis")

tb = disk(0.95, halka=5, dilim=30, kenar=lambda a: 1.0 + 0.1 * math.sin(a * 4 + 0.7) + 0.05 * math.sin(a * 9),
          yuk=lambda x, yy, rr: 0.09 * (1 - rr ** 3) + 0.03 * max(0.0, rr - 0.7) * 3 * (1 - rr) * 3)
g_ver(tb, lambda v, r: 0.0)
a_ver(tb, lambda v, r: 1.0 - 0.7 * r)
kur(tb, "taban")

# iplik: tabandan bacak hizasına esneyen 6 kalın bağ (ortası incelir)
y = Yap()
for k_ in range(6):
    a = k_ / 6 * math.tau + random.uniform(-0.2, 0.2)
    o = Vector((math.cos(a), math.sin(a), 0))
    foot = o * random.uniform(0.6, 0.85)
    top = o * 0.3 + Vector((0, 0, random.uniform(0.35, 0.55)))
    pts = [foot.lerp(top, u) + o * 0.12 * math.sin(u * math.pi) for u in [i / 6 for i in range(7)]]
    y.ekle(tup(pts, lambda u: (0.07 - 0.04 * math.sin(u * math.pi) + (0.04 if u < 0.1 else 0), 0.06 - 0.035 * math.sin(u * math.pi)), m=6, evre=k_ / 6))
g_ver(y, lambda v, r: 0.0)
a_ver(y, lambda v, r: 1.0 - 0.4 * abs(r - 0.5) * 2)
kur(y, "iplik")

ak = disk(1.0, halka=5, dilim=30, kenar=lambda a: 1.0 + 0.12 * math.sin(a * 3 + 1.0) + 0.06 * math.sin(a * 7),
          yuk=lambda x, yy, rr: 0.05 * (1 - rr * rr))
g_ver(ak, lambda v, r: 0.0)
a_ver(ak, lambda v, r: 1.0 - 0.75 * r + 0.15 * noise.noise(v * 4))
kur(ak, "ak")

disa_aktar(ID)

if "--onizle" in sys.argv:
    yer = {"topla": (-2.0, 0, 1.2), "kutle": (-0.5, 0, 1.2), "yapis": (2.0, 0, 0), "taban": (2.0, 0, 0), "iplik": (2.0, 0, 0), "ak": (5.0, 0, 0)}
    manken(kay=(2.0, 0, 0))
    tur = {k_: ("su", "Y") for k_ in ("topla", "kutle", "yapis", "taban", "iplik", "ak")}
    tur["manken"] = ("su", "GRI")
    onizle(ID, tur, [("on", (1.5, -9.0, 1.8), (1.5, 0, 0.8), 35), ("capraz", (5.5, -5.0, 3.0), (1.5, 0, 0.6), 35)], yer)
