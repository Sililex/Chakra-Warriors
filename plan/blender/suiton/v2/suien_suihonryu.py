# Suien: Suihonryū v2 (Suiton rehberi kart 105): arkasında uzun yeşil iz bırakan ileri dalga. Palet G.
# Parçalar: kemer (iki ayağın önünde birleşip kalın kemere kalkan akıntılar), dalga (en 10.4 m = isabet çapı, boy ~4 m; koyu alt yamaç,
# öne katlanan nane tepe dudağı), iplik (arka kenardan ipliklere ayrılan su), film (geride kalan ince yeşil film, en 1 / boy 1; kenardan
# merkeze söner), cok (bitişte öne yayılan alçak çöküş tacı), islak (ıslak leke dokusu). Çıkış: godot/data/fx_suien_suihonryu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s101_110_yardim import *

basla(105)
W = 5.2

# dalga kesiti (y, z): arka yamaç -> tepe -> öne katlanan dudak (Catmull-Rom)
PROF = [(-3.2, 0.0), (-2.2, 0.6), (-1.1, 1.9), (-0.2, 3.3), (0.6, 3.85), (1.35, 3.5), (1.65, 2.8), (1.4, 2.25), (1.05, 2.05)]


def cr(pts, t):
    P = [pts[0]] + pts + [pts[-1]]
    seg = len(pts) - 1
    u = t * seg
    k = min(int(u), seg - 1)
    s = u - k
    p0, p1, p2, p3 = P[k], P[k + 1], P[k + 2], P[k + 3]
    return tuple(0.5 * ((2 * p1[i]) + (-p0[i] + p2[i]) * s + (2 * p0[i] - 5 * p1[i] + 4 * p2[i] - p3[i]) * s * s
                        + (-p0[i] + 3 * p1[i] - 3 * p2[i] + p3[i]) * s ** 3) for i in range(2))


def dalga(u, v):
    x = (v * 2 - 1) * W
    e = 1.0 - abs(v * 2 - 1) ** 3.5                    # uçlara alçalır
    yy, zz = cr(PROF, u)
    ileri = 0.9 * (1 - (v * 2 - 1) ** 2)               # orta öne çıkık (kavis)
    zz = zz * (0.25 + 0.75 * e)
    yy = yy * (0.55 + 0.45 * e) + ileri
    zz += 0.12 * gn((x * 0.6, u * 5, 0), 1.0, 1) * u
    yy += 0.1 * gn((x * 0.7, u * 4, 2), 1.0, 2)
    kp = max(0.6 + (u - 0.62) * 3.0, 0.6 + (gn((x * 1.6, u * 3, 4), 1.0, 3) - 0.15) * 1.5 - max(0.0, 0.45 - u) * 4.0)
    # tepeye çıkan kesik köpük dilleri (sürekli G: köpük sınırı yumuşak, merdiven yok)
    return (Vector((x, yy, zz)), u, kp, v, 0.35 + 0.65 * e)


d = yuzey(dalga, 24, 30)
# kalınlık: arka yüze ikinci kabuk yerine tek yüz (cull_disabled); alt kenar yere gömülür
d.kur("dalga")

# ---- iplik: arka alt kenardan geriye 10 ince iplik (2-4 m), A uçta düşük
ip = YA()
for k in range(10):
    x0 = (k / 9 * 2 - 1) * W * 0.85 + random.uniform(-0.3, 0.3)
    e = 1.0 - abs(x0 / W) ** 3.5
    boy = random.uniform(2.0, 4.0) * (0.5 + 0.5 * e)
    z0 = random.uniform(0.3, 1.2) * e
    pts = [Vector((x0 + 0.3 * math.sin(i * 0.8 + k), -3.0 * (0.55 + 0.45 * e) + 0.6 - boy * i / 7, z0 * (1 - i / 7) + 0.1)) for i in range(8)]
    ip.ekle(cubuk(pts, lambda u: (0.14 * (1 - u) + 0.015, 0.06 * (1 - u) + 0.01), m=4, alfa=lambda u: 1.0 - 0.9 * u,
                  foam=lambda u, a: 0.62 if (u > 0.6 and math.cos(a) > 0.5) else 0.0))
ip.kur("iplik")

# ---- kemer: iki ayaktan çıkıp önde birleşen kalın kemer (ayak +-0.4 -> (0, 2.4, 1.5))
km = YA()
for s in (-1, 1):
    pts = []
    for i in range(10):
        t = i / 9
        pts.append(Vector((s * 0.4 * (1 - t) ** 1.3 + s * 0.15 * math.sin(t * math.pi), 2.5 * t, 0.1 + 1.6 * math.sin(t * math.pi * 0.55) ** 1.4)))
    km.ekle(cubuk(pts, lambda u: (0.14 + 0.28 * u, 0.12 + 0.22 * u), m=8, foam=lambda u, a: 0.7 if (math.sin(a) > 0.55 and u > 0.4) else 0.0,
                  alfa=lambda u: 1.0 - 0.3 * u))
km.kur("kemer")

# ---- film: ince yeşil film (en 1, boy 1: +Y ileri), A merkez yüksek -> kenarlar önce söner
def film(u, v):
    x = v * 2 - 1
    kn = 1.0 + 0.1 * gn((u * 7, 0, 0), 1.0, 5)
    return (Vector((x * 0.5 * kn, u, 0.02 + 0.012 * gn((u * 9, v * 5, 0), 1.0, 6))), u, 0.0, v, 1.0 - abs(x) ** 1.3)
yuzey(film, 16, 10).kur("film")

# ---- cok: bitişte öne yayılan alçak çöküş tacı (yarım, öne açık; yarıçap 1 -> oyunda 6)
def cok(u, v):
    a = math.radians(-100 + 200 * v)
    r = 0.3 + 0.7 * u ** 0.7
    z = 0.55 * math.sin(u * math.pi * 0.9) * (1 + 0.35 * max(0.0, math.sin(a * 9)) * u)
    return (Vector((math.sin(a) * r, math.cos(a) * r, z)), u, 0.78 if u > 0.7 else 0.0, v, 1.0 - 0.7 * u)
yuzey(cok, 8, 26).kur("cok")

disa_aktar("suien_suihonryu", dokular={"islak": islak_doku(64, 5.3, uzun=0.6, ton=(0.08, 0.15, 0.12), alfa=0.5)}, seviye=1)

if "--onizle" in sys.argv:
    yer = {"iplik": (0, 0, 0), "kemer": (-9, -2, 0), "film": (9, -6, 0), "cok": (9, 3, 0)}
    for ad, p in yer.items():
        bpy.data.objects[ad].location = p
    bpy.data.objects["film"].scale = (8, 6, 1)
    goster("suien_suihonryu", "sG", acilar=[("capraz", (14, 12, 10), (0, -1, 1), 24.0), ("yan", (16, 0, 2), (0, 0, 1.8), 12.0), ("on", (3, 14, 3), (0, 0, 1.8), 14.0), ("arka", (2, -14, 5), (0, -2, 1.5), 14.0)])
