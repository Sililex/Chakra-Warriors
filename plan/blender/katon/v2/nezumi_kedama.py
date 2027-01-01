# Nezumi Kedama v2 (Katon rehberi kart 27, 2026-12-22): ince kuyruklu, fare gibi seken küçük mavi ateş taneleri. Palet M.
#   govde  : sivri burunlu, yuvarlak sağrılı tane (+Y ön), sırtta iki küçük kulak dili; boy ~0.55 m
#   kuyruk : tel inceliğinde TEK kuyruk (kökten uca; oyunda gecikmeli salınım)
#   patla  : temasta dışa sıçrayan kısa mavi diller (küçük, hemen söner)
# Taneler birbirine yaklaşınca şeride birleşmesin: her biri kapalı, ayrı gövde. Çıkış: godot/data/fx_nezumi_kedama.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(27)

g = Yap()
NB, MB_ = 12, 12
hal = []
for i in range(NB + 1):
    u = i / NB                                  # 0 burun (+Y) … 1 sağrı
    yy = 0.3 - 0.55 * u
    pr = math.sin(min(1.0, u * 1.15) * math.pi * 0.5) ** 0.8 * (1.0 - 0.55 * max(0.0, u - 0.8) / 0.2)
    r = 0.17 * pr
    hk = []
    for j in range(MB_):
        a = j / MB_ * math.tau
        rr = r * (1.0 + 0.12 * math.sin(a * 3 + u * 6))
        p = Vector((math.cos(a) * rr, yy, math.sin(a) * rr * 0.82 + 0.05 * u))
        ton = 0.75 - 0.25 * u + 0.15 * max(0.0, math.sin(a))     # sırt açık, karın koyu
        hk.append(g.nokta(p, 0.15 + 0.5 * u, 0.2, ton, (u, j / MB_)))
    hal.append(hk)
burun = g.nokta(Vector((0, 0.36, 0.0)), 0.0, 0.2, 0.9, (0, 0.5))
sagri = g.nokta(Vector((0, -0.27, 0.06)), 0.7, 0.2, 0.4, (1, 0.5))
for j in range(MB_):
    g.F.append((burun, hal[1][j], hal[1][(j + 1) % MB_]))
    g.F.append((sagri, hal[-1][(j + 1) % MB_], hal[-1][j]))
for i in range(1, NB):
    for j in range(MB_):
        g.F.append((hal[i][j], hal[i + 1][j], hal[i + 1][(j + 1) % MB_], hal[i][(j + 1) % MB_]))
for sx in (-1, 1):   # kulak dilleri: geriye yatık küçük alev uçları
    yol = egri(Vector((sx * 0.07, 0.12, 0.12)), Vector((sx * 0.4, -0.5, 0.8)).normalized(), 0.14, 0.5, n=5, evre=random.random())
    g.ekle(tup(yol, lambda u: (0.045 * (1 - u) + 0.004, 0.03 * (1 - u) + 0.004), m=5, bas=0.6, ton=0.7))
for k in range(4):   # sırttan geriye savrulan kıl dilleri (tüylü tane)
    a = math.pi * 0.5 + (k - 1.5) * 0.5
    yol = egri(Vector((math.cos(a) * 0.12, -0.05 - 0.05 * k, math.sin(a) * 0.12 + 0.04)), Vector((math.cos(a) * 0.4, -0.8, math.sin(a) * 0.5)).normalized(), 0.18, 0.8, n=5, evre=random.random())
    g.ekle(tup(yol, lambda u: (0.04 * (1 - u) + 0.003, 0.03 * (1 - u) + 0.003), m=4, bas=0.6, ton=0.5))
g.kur("govde")

ky = Yap()
pts = [Vector((0.03 * math.sin(u * 4), -0.26 - 0.85 * u, 0.06 + 0.08 * math.sin(u * 3.0) - 0.06 * u)) for u in (i / 11 for i in range(12))]
ky.ekle(tup(pts, lambda u: (0.022 * (1 - u * 0.6) + 0.004, 0.022 * (1 - u * 0.6) + 0.004), m=4, bas=1.0, ton=0.55, evre=0.4))
ky.kur("kuyruk")

pt = Yap()
for k in range(7):
    a = k / 7 * math.tau + random.uniform(-0.3, 0.3)
    el = random.uniform(-0.4, 0.9)
    yon = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el))).normalized()
    yol = egri(Vector((0, 0, 0)), yon, random.uniform(0.35, 0.6), 0.0, n=5, dalga=0.3, evre=random.random())
    pt.ekle(tup(yol, lambda u: (0.07 * (1 - u) ** 0.8 + 0.005, 0.05 * (1 - u) ** 0.8 + 0.005), m=5, bas=0.7, ton=0.7))
pt.ekle(kutle("_c", 0.16, -0.16, 0.15, 0.85, loblar=4, kivrim=5, gurultu=0.04, m=10, n=6))
pt.kur("patla")

# küçük yanık izi: mavi ateşin bıraktığı koyu lacivert-kara nokta (kenarı kesik)
S = 96
px = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S * 2 - 1
        a = math.atan2(z, x)
        r = math.hypot(x, z)
        sinir = 0.6 + 0.2 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 4.1)))
        i = (yy_ * S + xx) * 4
        if r < sinir:
            px[i:i + 4] = [0.05, 0.05, 0.08, 0.85 if r < sinir * 0.7 else 0.55]
disa_aktar("nezumi_kedama", {"iz": (S, px)})
if "--onizle" in sys.argv:
    onizle("nezumi_kedama", "M", yerlesim={"kuyruk": (0, 0, 0), "patla": (1.4, 0, 0)},
           acilar=[("yan", (-4, 0, 0.3), (0, -0.3, 0.05), 2.6), ("capraz", (-2.5, 2.5, 1.8), (0.5, -0.3, 0), 3.0)])
