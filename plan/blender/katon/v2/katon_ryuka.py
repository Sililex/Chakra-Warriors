# Katon: Ryūka no Jutsu v2 (Katon rehberi kart 52): ipe sarılarak hızla hedefe koşan ince ateş düğümü.
# Parçalar: tel (çelik tel, +Y boyunca 0..1; oyunda gerçek eğriye bükülür), dugum (tele sarılı parlak alev düğümü, -Y'ye uzanan diller),
# sarmal (düğümün ardında tele dolanan ince kor sarmalı, 0..1; oyunda düğüm ile kuyruk arasına bükülür), yelpaze (hedefte tel yönüne dik açılan
# küçük alev yelpazesi), iz (yanık dokusu). Çıkış: godot/data/fx_katon_ryuka.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(52)

# ---------------------------------------------------------------- 1) tel: ince çelik tel (kesit 4 köşe, 40 dilim); renk gölgelendiricide
tel = [Vector((0, i / 39, 0)) for i in range(40)]
tup(tel, lambda u: (0.014, 0.014), m=4, bas=1.0, ton=0.5, evre=0.0).kur("tel")

# ---------------------------------------------------------------- 2) düğüm: tel ekseni etrafında birbirine dolanan üç alev dili (+Y önde, kuyruk -Y)
d = Yap()
for s in range(3):
    a0 = s / 3 * math.tau
    pts = []
    for i in range(14):
        u = i / 13
        a = a0 + u * math.tau * 1.15
        r = 0.09 + 0.16 * math.sin(min(1.0, u * 1.6) * math.pi * 0.5) * (1.0 - 0.4 * u)
        pts.append(Vector((math.cos(a) * r, 0.18 - u * 0.95, math.sin(a) * r)))
    d.ekle(tup(pts, lambda u: (0.11 * (1 - u) ** 0.7 + 0.01, 0.11 * (1 - u) ** 0.7 + 0.01), m=6, bas=0.55, ton=0.62 - s * 0.06, evre=s * 0.33, dondur=1.2))
# düğümün parlak alnı: küçük, önü basık kütle (tel üstünde sıkı düğüm başı)
d.ekle(kutle("_", 0.24, -0.2, 0.13, 0.95, loblar=3, kivrim=5, lob_guc=0.25, kiv_guc=0.06, gurultu=0.03, evre=0.2, m=10, n=7))
for s in range(4):   # geriye kıvrılan kısa yan diller
    a = s / 4 * math.tau + 0.4
    p0 = Vector((math.cos(a) * 0.14, -0.05, math.sin(a) * 0.14))
    y2 = egri(p0, Vector((math.cos(a) * 0.7, -0.4, math.sin(a) * 0.7)).normalized(), 0.35, 1.6, n=6, dalga=0.3, evre=random.random())
    d.ekle(tup(y2, lambda u: (0.06 * (1 - u) + 0.006, 0.06 * (1 - u) + 0.006), m=5, bas=0.5, ton=0.45))
d.kur("dugum")

# ---------------------------------------------------------------- 3) sarmal: tele dolanan ince kor sarmalı; +Y = düğüm (kök, sıcak), 0 = kuyruk (uç, yırtık)
s_ = Yap()
for k in range(2):
    pts = []
    for i in range(60):
        u = i / 59
        a = k * math.pi + u * math.tau * 9.0
        r = 0.055 + 0.02 * math.sin(u * 17 + k)
        pts.append(Vector((math.cos(a) * r, 1.0 - u, math.sin(a) * r)))
    s_.ekle(tup(pts, lambda u: (0.028 * (1 - u) ** 0.4 + 0.006, 0.028 * (1 - u) ** 0.4 + 0.006), m=4, bas=0.7, ton=0.6, evre=k * 0.5))
s_.kur("sarmal")

# ---------------------------------------------------------------- 4) yelpaze: tel yönüne (Y) dik düzlemde (XZ) açılan yedi yapraklı küçük alev yelpazesi
random.seed(520)
y = Yap()
for i in range(7):
    a = i / 7 * math.tau + random.uniform(-0.15, 0.15)
    dr = Vector((math.cos(a), 0, math.sin(a)))
    yan = Vector((-math.sin(a), 0, math.cos(a)))
    boy = random.uniform(0.85, 1.25)
    pts = [dr * (0.1 + boy * u) + Vector((0, 0.18 * u * u, 0)) + yan * 0.12 * math.sin(u * 3.5 + i) * u for u in [j / 9 for j in range(10)]]
    y.ekle(tup(pts, lambda u: (0.2 * math.sin(math.pi * min(1, u * 1.3 + 0.12)) ** 0.7 * (1 - u) + 0.01, 0.2 * (1 - u) + 0.01), m=6, bas=0.35, ton=0.6, evre=i / 7))
    # yaprak ucundan çatal
    o = pts[6]
    y2 = [o + (dr * 0.9 + yan * 0.6).normalized() * 0.4 * u + Vector((0, 0.1 * u, 0)) for u in [j / 5 for j in range(6)]]
    y.ekle(tup(y2, lambda u: (0.07 * (1 - u) + 0.005, 0.07 * (1 - u) + 0.005), m=5, bas=0.5, ton=0.45, kapa_bas=False))
y.ekle(kutle("_", 0.2, -0.15, 0.22, 0.9, loblar=5, kivrim=7, lob_guc=0.3, kiv_guc=0.08, gurultu=0.04, evre=0.4, m=12, n=7))
y.kur("yelpaze")

# ---------------------------------------------------------------- yanık dokusu: tel yönünde uzamış küçük kavruk leke
S = 128
px = [0.0] * (S * S * 4)
for yy in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy / S * 2 - 1
        r = math.hypot(x * 1.0, z * 0.6); a = math.atan2(z, x)
        sinir = 0.7 + 0.15 * noise.noise(Vector((math.cos(a) * 1.8, math.sin(a) * 1.8, 0.7))) + 0.06 * math.sin(a * 7)
        i = (yy * S + xx) * 4
        if r < sinir:
            k = r / sinir
            ton = 0.05 if k < 0.6 else 0.14
            px[i:i + 4] = [ton * 1.2, ton * 0.85, ton * 0.6, 0.9 if k < 0.85 else 0.6]
disa_aktar("katon_ryuka", {"iz": (S, px)})
if "--onizle" in sys.argv:
    onizle("katon_ryuka", "F", yerlesim={"tel": (-1.5, -1.5, 0), "dugum": (0, 0, 0), "sarmal": (1.2, -1, 0), "yelpaze": (3.5, 0, 0)},
           acilar=[("yan", (1.2, 0, 9), (1.2, -0.5, 0), 6.0), ("capraz", (-3, 4, 2.5), (1, -0.5, 0), 6.0)])
