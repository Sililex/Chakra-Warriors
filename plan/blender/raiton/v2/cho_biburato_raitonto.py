# Chō Biburāto Raitontō v2 (Raiton rehberi kart 044): yüksek titreşimli çoklu kılıç dizisi. Palet J (silah).
# Parçalar: kenar (bıçağın kesici kenarına yakın ikinci ince ışık çizgisi, 1 m, +Y boyunca; oyunda bıçak boyuna ölçeklenir,
# titreşim yalnız bu çizgide), kavis (yatay kesik yayı: kalın ön kenar + ince iç çizgi; oyunda dönüşümlü aynalanır),
# kavis2 (daha dik, kısa ikinci yay), yildiz (isabette kısa metalik dört kollu yıldız).
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r41_50_yardim import *

ID = "cho_biburato_raitonto"
basla(44)

# --- kenar: neredeyse düz, sık küçük kırık (titreşim maskesi); kökten uca incelen
pts = [Vector((0.004 * math.sin(i * 2.3) + (0.006 if i % 2 else -0.006), i / 24, 0.0)) for i in range(25)]
kn = kanal(pts, 0.022, 0.012, g=1.0, b=0.1)
pts2 = [Vector((0.016 + 0.005 * math.sin(i * 3.1), i / 24 * 0.92 + 0.04, 0.004)) for i in range(25)]
kn.ekle(kanal(pts2, 0.009, 0.004, g=0.25, b=0.6, a0=0.6))
kn.kur("kenar", sert=True)


def yay(ad, R, a0, a1, kal, yukari=0.0):
    """Yatay kesik yayı (XY düzlemi, ön +Y): ön kenar kalın şerit uçlara doğru sivrilir, arkasında ince iç çizgi.
    R: kökten uca (a0 → a1) ilerleyiş: oyunda yuru ile süpürülür."""
    y = Y()
    n = 30
    for katman, (rr, w, g, a) in enumerate([(R, kal, 1.0, 1.0), (R * 0.86, kal * 0.3, 0.3, 0.6), (R * 1.07, kal * 0.18, 0.2, 0.4)]):
        pts = []
        for i in range(n + 1):
            u = i / n
            q = math.radians(a0 + (a1 - a0) * u)
            r = rr * (1.0 + 0.03 * math.sin(u * 17 + katman))
            pts.append(Vector((math.sin(q) * r, math.cos(q) * r, yukari * math.sin(math.pi * u) + 0.01 * katman)))
        ww = w
        y.ekle(kanal(pts, 0, 0, g=g, b=0.3 + 0.2 * katman, a0=a, capraz=(katman == 0), egim=(0 if katman == 0 else 90),
                     wfn=lambda u, ww=ww: ww * max(0.0, math.sin(math.pi * u)) ** 0.6))
    y.kur(ad, sert=True)


yay("kavis", 1.25, -75, 80, 0.26, yukari=0.18)
yay("kavis2", 1.05, -55, 60, 0.2, yukari=-0.25)

# --- yildiz: dört ince uzun kol (biri daha uzun), kırıksız keskin metalik ışık
yz = Y()
for k, L in enumerate([0.55, 0.32, 0.45, 0.3]):
    q = k * math.pi / 2 + 0.2
    e = Vector((math.cos(q) * L, 0, math.sin(q) * L))
    yz.ekle(kanal([Vector((0, 0, 0)), e * 0.5, e], 0.07, 0.0, g=1.0, b=0.8))
for k in range(4):
    q = k * math.pi / 2 + math.pi / 4 + 0.2
    e = Vector((math.cos(q) * 0.14, 0, math.sin(q) * 0.14))
    yz.ekle(kanal([Vector((0, 0, 0)), e], 0.03, 0.0, g=0.4, b=0.5))
yz.kur("yildiz", sert=True)

disa_aktar(ID)

if "--onizle" in sys.argv:
    import bpy
    so = bpy.data.objects
    ren = {"kenar": ("J", "kanal"), "kavis": ("J", "kanal"), "kavis2": ("J", "kanal"), "yildiz": ("J", "kanal")}
    so["kenar"].location = (-2.2, 0, 0)
    so["kavis2"].location = (2.8, 0, 0)
    so["yildiz"].location = (-1.6, 0, 0)
    onizle(ID, ren, [("ust", (0.3, 0.6, 6), (0.3, 0.6, 0), 6.0), ("on", (0.3, -6, 1.0), (0.3, 0, 0), 6.0)])
