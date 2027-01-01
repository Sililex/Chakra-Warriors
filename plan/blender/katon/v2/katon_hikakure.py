# Katon: Hikakure no Jutsu v2 (Katon rehberi kart 49, palet F): vücut hatlarını alttan yukarı eriten ince alev perdesi.
# Boy 1 (Godot'ta kişinin boyu ile ölçeklenir), +Z yukarı. Köşe rengi R = yükseklik (0 ayak, 1 tepe): perde alttan yukarı (gizlenirken) ya da
# tepeden aşağı (ters silüet: görünürken) bu değere göre açılır; G = yaprak evresi, B = ton.
#   perde : kişiyi saran ince, düzensiz dikey alev yaprakları (halka, hafif burgulu, kesik uçlu)
#   kontur: perdenin yükselen sıcak kenarı (yatay halka, yukarı bakan kısa diller; Godot'ta yükseklikle kayar)
# Çıkış: godot/data/fx_katon_hikakure.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

ID = "katon_hikakure"
basla(49)


def yaprak(y, a0, r0, boy, gen, ev, ton):
    """ince dikey alev yaprağı: teğet yönde geniş, ışınsal ince; uç kesik ve hafif içe döner, gövde hafif burulur"""
    SN, KN = 12, 4
    hk = []
    for i in range(SN + 1):
        v = i / SN
        z = boy * v
        a = a0 + 0.35 * v + 0.08 * math.sin(v * 6 + ev * 9)            # burgu
        r = r0 * (1.0 - 0.18 * v ** 2) + 0.03 * math.sin(v * 9 + ev * 4)
        w = gen * (1.0 - v) ** 0.6 * (1.0 + 0.25 * math.sin(v * 7 + ev * 3)) + 0.004
        sat = []
        for j in range(KN + 1):
            s = (j / KN - 0.5) * 2
            aa = a + s * w / max(r, 0.1)
            rr = r + 0.015 * (1 - s * s)
            sat.append(y.nokta(Vector((math.cos(aa) * rr, math.sin(aa) * rr, z)), z, ev, ton - 0.15 * abs(s), (v, j / KN)))
        hk.append(sat)
    for i in range(SN):
        for j in range(KN):
            y.F.append((hk[i][j], hk[i][j + 1], hk[i + 1][j + 1], hk[i + 1][j]))


p = Yap()
N = 13
for k in range(N):
    a = k / N * math.tau + random.uniform(-0.12, 0.12)
    yaprak(p, a, random.uniform(0.36, 0.44), random.uniform(0.95, 1.18), random.uniform(0.07, 0.12), random.random(), random.uniform(0.5, 0.7))
for k in range(7):   # içte daha kısa ikinci sıra (kalça / omuz hizası) — perde tek katlı tül gibi görünmesin
    a = k / 7 * math.tau + random.uniform(-0.2, 0.2)
    yaprak(p, a, random.uniform(0.28, 0.32), random.uniform(0.55, 0.8), random.uniform(0.07, 0.1), random.random(), 0.75)
p.kur("perde")

# ---------------------------------------------------------------- kontur: yatay halka + yukarı bakan kısa sivri diller (yarıçap 0.42)
k = Yap()
cember = [Vector((math.cos(i / 23 * math.tau) * 0.42, math.sin(i / 23 * math.tau) * 0.42, 0.012 * math.sin(i * 2.1))) for i in range(25)]
k.ekle(tup(cember, lambda u: (0.012, 0.028), m=4, ton=0.95, evre=0.1))
for i in range(14):
    a = i / 14 * math.tau + random.uniform(-0.1, 0.1)
    p0 = Vector((math.cos(a) * 0.42, math.sin(a) * 0.42, 0.0))
    yol = egri(p0, Vector((math.cos(a) * 0.15, math.sin(a) * 0.15, 1.0)).normalized(), random.uniform(0.07, 0.16), 0.0, n=5, dalga=0.3, evre=random.random())
    k.ekle(tup(yol, lambda u: (0.02 * (1 - u) + 0.002, 0.012 * (1 - u) + 0.002), m=4, ton=0.9))
k.kur("kontur")

disa_aktar(ID)
if "--onizle" in sys.argv:
    bpy.data.objects["perde"].scale = (1, 1, 1.85)
    onizle(ID, "F", yerlesim={"kontur": (1.4, 0, 0.9)},
           acilar=[("yan", (0.7, -6, 1.0), (0.7, 0, 1.0), 4.4), ("ust", (0.7, 0, 8), (0.7, 0, 0), 3.0)])
