# Tenkyū v2 (Suiton rehberi kart 044): sessiz tek iğne damlası.
# mercek: küçük ön mercek (önü yuvarlak, arkası iğne gibi sivrilir); iplik: arkasında birkaç kare görünen kıl iplik (1.6 m);
# isik: dudakta tek ışık noktası (dört kollu ince yıldız); ayri: temasta ayrılan ince damla.
# Çıkış: godot/data/fx_tenkyu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s41_yardim import *

basla(44)


def mercek(u, v):
    a = v * math.tau
    th = u * math.pi
    ax = math.cos(th)
    y = ax * (0.05 if ax > 0 else 0.2)                 # ön kısa, arka uzun iğne
    r = math.sin(th) ** (0.8 if ax > 0 else 1.6) * 0.05
    g = 0.8 if (ax > 0.2 and math.sin(a) > 0.4) else 0.0   # önde tek parlak kavis
    return Vector((math.cos(a) * r, y, math.sin(a) * r)), u, g, 0.5, 1.0
yuzey(mercek, 10, 10).kur("mercek", kapali=True)


def iplik(u, v):
    a = v * math.tau
    y = -0.12 - 1.6 * u
    r = 0.012 * (1 - u) ** 0.7 + 0.002
    return Vector((math.cos(a) * r, y, math.sin(a) * r)), u, 0.0, 0.5, 1.0 - 0.9 * u
yuzey(iplik, 10, 5, kutup=False).kur("iplik")

# ışık noktası: kameraya bakan düz yıldız (XZ düzlemi, Godot'ta kameraya döndürülür)
y = Y()
c0 = y.nokta(Vector((0, 0, 0)), 0.0, 1.0, 0.5, (0.5, 0.5))
N = 8
uc = []
for i in range(N):
    a = i / N * math.tau
    r = 0.09 if i % 2 == 0 else 0.022
    uc.append(y.nokta(Vector((math.cos(a) * r, 0, math.sin(a) * r)), 1.0, 1.0, 0.5, (0.5 + math.cos(a) * 0.5, 0.5 + math.sin(a) * 0.5)))
for i in range(N):
    y.F.append((c0, uc[i], uc[(i + 1) % N]))
y.kur("isik", sert=True)


def ayri(u, v):
    a = v * math.tau
    th = u * math.pi
    ax = math.cos(th)
    y_ = ax * (0.025 if ax > 0 else 0.07)
    r = math.sin(th) * 0.018
    return Vector((math.cos(a) * r, y_, math.sin(a) * r)), u, 0.0, 0.5, 1.0 - 0.5 * u
yuzey(ayri, 6, 6).kur("ayri", kapali=True)

disa_aktar("tenkyu")
if "--onizle" in sys.argv:
    onizle_su("tenkyu", "J", yerlesim={"isik": (0, 0.6, 0.25), "ayri": (0, 0.3, -0.15)},
              acilar=[("yan", (3, -0.6, 0.2), (0, -0.6, 0), 2.2)])
