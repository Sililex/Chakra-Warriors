# Senpō: Gokashin'ensen v2 (Katon rehberi kart 29, 2026-12-22): bir noktadan açılan iri dilimli ateş yelpazesi. Palet F.
#   yaprak0 : orta dilim (önce uzar, en uzun ~18 m)   yaprak1 : dış dilim (biraz kısa, dışa eğik)
#   Her dilim: kökte (ağız) dar, öne doğru genişleyen yassı ateş bıçağı; ortası açık sırt, kenarlar koyu; ucu yukarı kıvrılır
#   (oyunda ayrı ayrı kıvrılıp söner). Dilimler arasında ince koyu oluk kalır (oyunda açı aralığı > dilim genişliği).
#   kok : ağızdaki açılış düğümü. Bashōsen silahı YOK. Eksen: +Y ileri, +Z yukarı; kök orijinde (ağız yüksekliği).
# Çıkış: godot/data/fx_senpo_gokashin_ensen.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(29)


def yaprak(ad, L, Wmax, seed):
    random.seed(seed)
    y = Yap()
    NU, NV = 26, 12
    ev = random.random()
    ust, alt_ = [], []
    for i in range(NU + 1):
        u = i / NU
        yy = L * u
        w = min(Wmax, L * u * 0.18) * (1.0 - max(0.0, (u - 0.72) / 0.28) ** 1.6 * 0.92) + 0.06   # sabit açı: dilimler arası oluk kökten uca açık kalır
        kal = (0.55 + 0.6 * u) * (1.0 - u ** 4 * 0.7)
        zc = -1.25 * math.sin(min(1.0, u / 0.35) * math.pi * 0.5) + 1.25 * max(0.0, u - 0.55) ** 2 * 6.0   # ağızdan yere iner, uçta göğe kıvrılır
        hu, ha = [], []
        for j in range(NV + 1):
            v = j / NV * 2 - 1                             # -1 sol kenar, +1 sağ kenar
            x = v * w + 0.12 * math.sin(u * 7 + ev * 6) * u
            sirt = (1 - v * v)
            z = zc + kal * sirt * 0.6 + 0.12 * noise.noise(Vector((u * 6, v * 2, ev * 4)))
            ton = 0.42 + 0.42 * sirt ** 1.5 - 0.15 * u                       # sırt açık, kenar koyu
            r = min(1.0, u ** 1.3 + 0.25 * abs(v) * u)
            hu.append(y.nokta(Vector((x, yy, z)), r, ev + 0.07 * j, ton, (u, j / NV)))
            ha.append(y.nokta(Vector((x, yy, zc - kal * sirt * 0.35)), r, ev + 0.07 * j, ton - 0.25, (u, j / NV)))
        ust.append(hu); alt_.append(ha)
    for i in range(NU):
        for j in range(NV):
            y.F.append((ust[i][j], ust[i][j + 1], ust[i + 1][j + 1], ust[i + 1][j]))
            y.F.append((alt_[i][j], alt_[i + 1][j], alt_[i + 1][j + 1], alt_[i][j + 1]))
        for j in (0, NV):   # kenar şeritleri
            y.F.append((ust[i][j], ust[i + 1][j], alt_[i + 1][j], alt_[i][j]))
    # kenardan yukarı-geri kıvrılan diller (yırtık kenar)
    for k in range(9):
        u0 = random.uniform(0.25, 0.9)
        s = random.choice((-1, 1))
        i0 = int(u0 * NU)
        o = y.V[ust[i0][0 if s < 0 else NV]].copy()
        yol = egri(o, Vector((s * 0.6, 0.5, 0.7)).normalized(), random.uniform(1.0, 2.2), 0.0, n=6, dalga=0.5, evre=random.random())
        yol = [q + Vector((0, (t / 5) ** 2 * 0.8, 0)) for t, q in enumerate(yol)]
        y.ekle(tup(yol, lambda uu: (0.3 * (1 - uu) + 0.02, 0.2 * (1 - uu) + 0.02), m=5, bas=0.7, ton=0.45))
    y.kur(ad)


yaprak("yaprak0", 18.0, 2.6, 291)
yaprak("yaprak1", 16.0, 2.4, 292)

kk = Yap()
kk.ekle(kutle("_k", 0.55, -0.45, 0.42, 0.85, loblar=5, kivrim=6, lob_guc=0.25, gurultu=0.06, m=14, n=10))
for k in range(5):
    a = (k - 2) * 0.45
    yol = egri(Vector((0, 0.3, 0)), Vector((math.sin(a), math.cos(a), 0.15)).normalized(), 1.0, 0.0, n=6, evre=random.random())
    kk.ekle(tup(yol, lambda u: (0.2 * (1 - u) + 0.01, 0.14 * (1 - u) + 0.01), m=5, bas=0.7, ton=0.7))
kk.kur("kok")

# zemin izi: dilim biçimli uzun kavruk leke (u: boyuna)
S = 192
px = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S * 2 - 1
        u = (z + 1) * 0.5
        w = 0.85 * math.sin(min(1.0, u / 0.75) * math.pi * 0.5) * (1 - max(0, (u - 0.75) / 0.25) ** 1.5 * 0.9) + 0.05
        n2 = noise.noise(Vector((x * 5, z * 8, 2.2)))
        i = (yy_ * S + xx) * 4
        e = abs(x) / max(0.01, w)
        if e < 1.0 + 0.1 * n2 and 0.04 < u < 0.97:
            px[i:i + 4] = ([0.05, 0.035, 0.03, 0.9] if e < 0.55 + 0.15 * n2 else [0.15, 0.1, 0.07, 0.6])
disa_aktar("senpo_gokashin_ensen", {"iz": (S, px)})
if "--onizle" in sys.argv:
    # önizleme: beş dilim yelpaze (oyundaki açılar: 29° aralık)
    import bpy as _b
    y0 = _b.data.objects["yaprak0"]; y1 = _b.data.objects["yaprak1"]
    for k, a in ((1, -29), (2, 29), (3, -58), (4, 58)):
        o = (y1 if abs(a) > 30 else y0).copy(); o.data = o.data.copy(); _b.context.scene.collection.objects.link(o)
        o.rotation_euler = (0, 0, math.radians(a))
        o.name = "kopya%d" % k
    onizle("senpo_gokashin_ensen", "F", yerlesim={"kok": (0, -2, 0)},
           acilar=[("ust", (0, 9, 40), (0, 9.01, 0), 42.0), ("capraz", (-16, -10, 10), (0, 8, 0), 30.0)])
