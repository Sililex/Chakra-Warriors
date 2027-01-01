# Raisō: Ikazuchi no Utage v2 (Raiton rehberi kart 077, palet G): bulut altı alan okunur kalır, ilk odak yerde ince işaret → on dar iniş
# davul gibi ardışık düşer (her biri ayrı konumda, bir öncekinin izini örtecek kadar geniş değil) → isabet eden rakipte küçük şok düğümü.
# Çıkış: godot/data/fx_raiso_ikazuchi_no_utage.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r71_80_yardim import *

basla(77)
UP = (0, 0, 1)

# 1) odak: yerde ince kesik işaret halkası (yarıçap 1; oyunda gerçek 2.6 m vuruş yarıçapına) + merkeze bakan 4 kısa çentik
y = Y()
for k in range(6):
    a0 = k / 6 * math.tau
    pts = [Vector((math.cos(a0 + u * 0.75), math.sin(a0 + u * 0.75), 0)) for u in [i / 4 for i in range(5)]]
    y.ekle(serit(pts, lambda u: 0.022, G=0.1, B=k / 6, yatik=UP))
for k in range(4):
    a = k / 4 * math.tau + 0.4
    p0 = Vector((math.cos(a), math.sin(a), 0))
    y.ekle(serit([p0 * 0.95, p0 * 0.7], lambda u: 0.03 * (1 - u) + 0.006, G=0.1, B=0.5, yatik=UP))
y.kur("odak")

# 2) inis0..2: 24 m dar iniş (R 0 tepede → 1 yerde), yarı genişlik ~0.1; az ve kısa dal
for v in range(3):
    random.seed(770 + v)
    ana = kirik((random.uniform(-1.5, 1.5), random.uniform(-1.5, 1.5), 24), (0, 0, 0), 16, 0.7)
    y = Y()
    y.ekle(serit(ana, lambda u: 0.085 + 0.035 * u, G=1.0, B=0.2 + v * 0.3))
    dallar(y, ana, 3, 2.4, 0.035, G=0.2, ileri=0.65, n=4, sapma=0.3, aralik=(0.1, 0.7))
    y.kur("inis%d" % v)

# 3) iz: inişin yerde bıraktığı kısa çizik demeti (r ≤ 1.2, yere yatık), art iz olarak sönük kalır
random.seed(779)
y = Y()
for k in range(5):
    a = k / 5 * math.tau + random.uniform(-0.3, 0.3)
    b = random.uniform(0.7, 1.2)
    pts = kirik((math.cos(a) * 0.1, math.sin(a) * 0.1, 0.03), (math.cos(a) * b, math.sin(a) * b, 0.03), 4, 0.15, yon_kisit=UP)
    y.ekle(serit(pts, lambda u: 0.045 * (1 - u) + 0.01, G=0.4, B=random.random(), R0=0.0, R1=1.0, A=lambda u: 0.4 + 0.6 * u, yatik=UP))
y.kur("iz")

# 4) dugum: isabet eden rakipte küçük şok düğümü (r ~0.25)
random.seed(778)
y = Y()
for k in range(6):
    a = k / 6 * math.tau
    d = Vector((math.cos(a), math.sin(a), random.uniform(-0.6, 0.6))).normalized()
    pts = kirik(d * 0.06, d * random.uniform(0.18, 0.3), 3, 0.05)
    y.ekle(serit(pts, lambda u: 0.02 * (1 - u) + 0.005, G=0.4, B=k / 6))
y.kur("dugum")

disa_aktar("raiso_ikazuchi_no_utage", {"yanik": iz_dokusu(96, 77, 0.06, 6)}, seviye=1)
if "--onizle" in sys.argv:
    bpy.data.objects["odak"].scale = (2.6, 2.6, 2.6)
    for ad, p in {"inis1": (4, 2, 0), "inis2": (-3, 3, 0), "iz": (4, 2, 0), "dugum": (-2, -2, 1)}.items():
        bpy.data.objects[ad].location = p
    onizle_r("raiso_ikazuchi_no_utage", {}, [("yan", (30, -10, 12), (0, 0, 12), 28.0), ("ust", (0, 1, 40), (0, 1, 0), 12.0)], varsayilan="G")
