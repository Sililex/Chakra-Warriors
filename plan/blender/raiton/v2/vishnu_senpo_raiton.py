# Senpō: Bishunu v2 (Raiton rehberi kart 078, palet L): üst odakta açık sarı, çevresinde mat altın damarlar toplanır → altın sütun iner,
# tabanından birbirine bağlanan çokgen şimşekler dışa koşar (ağın sınırı = gerçek 12 m alan) → iç ağ önce, en dış bağlantılar sonra kararır.
# Çıkış: godot/data/fx_vishnu_senpo_raiton.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r71_80_yardim import *

basla(78)
UP = (0, 0, 1)

# 1) topla: başın üstünde toplanan damarlar (dıştan r 1.3 → merkez; R 0 dışta → 1 merkezde) + merkezde kısa açık dişler
y = Y()
for k in range(9):
    a = k / 9 * math.tau + random.uniform(-0.2, 0.2)
    p0 = Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, random.uniform(-0.5, 0.5)))
    pts = kirik(p0, Vector((0, 0, 0)), 6, 0.18)
    y.ekle(serit(pts, lambda u: 0.035 * (0.4 + 0.6 * u) + 0.006, G=0.5, B=k / 9, R0=0.0, R1=1.0))
for k in range(6):
    d = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))).normalized()
    y.ekle(serit(kirik(d * 0.02, d * 0.22, 2, 0.04), lambda u: 0.03 * (1 - u) + 0.006, G=1.0, B=k / 6, R0=0.8, R1=1.0))
y.kur("topla")

# 2) sutun: 30 m altın sütun (R 0 gökte → 1 yerde): kalın merkez + iki sarılan kanal + 6 kopuk dış lif
random.seed(781)
y = Y()
ana = kirik((0, 0, 30), (0, 0, 0), 20, 0.5)
y.ekle(serit(ana, lambda u: 0.65 + 0.2 * u, G=1.0, B=0.3))
for k in range(2):
    pts = []
    for i in range(21):
        u = i / 20
        a = u * 9 + k * math.pi
        pts.append(ana[i] + Vector((math.cos(a), math.sin(a), 0)) * (0.9 + 0.3 * u))
    y.ekle(serit(pts, lambda u: 0.14 + 0.06 * u, G=0.6, B=0.6 + k * 0.2))
for k in range(6):
    a = k / 6 * math.tau + random.uniform(-0.3, 0.3)
    r = random.uniform(2.0, 3.0)
    z1 = random.uniform(10, 26); z0 = max(0.0, z1 - random.uniform(6, 12))
    pts = kirik((math.cos(a) * r, math.sin(a) * r, z1), (math.cos(a) * r * 1.2, math.sin(a) * r * 1.2, z0), 6, 0.3)
    y.ekle(serit(pts, lambda u: 0.12 * math.sin(u * math.pi) + 0.03, G=0.15, B=random.random(), R0=1 - z1 / 30, R1=1 - z0 / 30))
y.kur("sutun")

# 3) ag: zeminde çokgen ağ (halkalar r 2.5 / 5 / 8.2 / 11.6; düğümler arası kırık bağlar), R = yarıçap / 12, A: içte küçük (önce söner)
random.seed(782)
halkalar = [(2.5, 6), (5.0, 9), (8.2, 12), (11.6, 15)]
dugum = []
for r, n in halkalar:
    a0 = random.uniform(0, math.tau)
    dugum.append([Vector((math.cos(a0 + i / n * math.tau + random.uniform(-0.12, 0.12)) * r * random.uniform(0.93, 1.03),
                          math.sin(a0 + i / n * math.tau + random.uniform(-0.12, 0.12)) * r * random.uniform(0.93, 1.03), 0.04)) for i in range(n)])
y = Y()
def bag(p, q, gen, G):
    pts = kirik(p, q, max(3, int((q - p).length / 0.8)), (q - p).length * 0.09, yon_kisit=UP)
    r0, r1 = p.length / 12.0, q.length / 12.0
    y.ekle(serit(pts, lambda u: gen, G=G, B=random.random(), R0=r0, R1=r1, A=lambda u: 0.12 + 0.85 * (r0 + (r1 - r0) * u), yatik=UP))
for i in range(6):   # merkezden ilk halkaya
    a = dugum[0][i]
    bag(Vector((0, 0, 0.04)) + a.normalized() * 0.8, a, 0.11, 0.9)
for h in range(4):
    ring = dugum[h]
    for i in range(len(ring)):   # halka çevresi (çokgen kenarları)
        if random.random() < 0.85:
            bag(ring[i], ring[(i + 1) % len(ring)], 0.09 - 0.012 * h, 0.6)
    if h < 3:
        for p in dugum[h + 1]:   # dışa koşan bağ: dış düğüm → en yakın iç düğüm
            q = min(ring, key=lambda z: (z - p).length)
            bag(q, p, 0.1 - 0.015 * h, 0.75)
y.kur("ag")

# 4) taban: sütunun yere değdiği altı kalın kısa kol (yere yatık), ortası açık
random.seed(783)
y = Y()
for k in range(6):
    a = k / 6 * math.tau + random.uniform(-0.15, 0.15)
    b = random.uniform(1.6, 2.4)
    pts = kirik((0, 0, 0.1), (math.cos(a) * b, math.sin(a) * b, 0.05), 3, 0.15, yon_kisit=UP)
    y.ekle(serit(pts, lambda u: 0.5 * (1 - u) ** 1.1 + 0.04, G=0.9, B=random.random(), yatik=UP))
y.kur("taban")

disa_aktar("vishnu_senpo_raiton", {"yanik": iz_dokusu(128, 78, 0.05, 12)}, seviye=1)
if "--onizle" in sys.argv:
    bpy.data.objects["topla"].location = (-14, 0, 2)
    onizle_r("vishnu_senpo_raiton", {}, [("ust", (0, 0, 60), (0, 0, 0), 28.0), ("yan", (30, -30, 14), (0, 0, 8), 40.0)], varsayilan="L")
