# Raiton: Kuro Ikazuchi Uchi v2 (Raiton rehberi kart 071, palet B): elde sıkışan siyah kütle → kalın kara kol + yanından sıçrayan beyaz iğneler
# → temas çentiği → felç boyunca hedef eklemlerinde düşük yoğunluklu kara bağlar. Çıkış: godot/data/fx_kaminarimon_kuro_ikazuchi.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r71_80_yardim import *

basla(71)

# 1) topla: avuçta sıkışan kara düğüm (8 kısa kıvrık şerit, r 0.10-0.22), tek yanı soğuk kenarlı
y = Y()
for k in range(8):
    a = k / 8 * math.tau + random.uniform(-0.3, 0.3)
    b = random.uniform(-0.9, 0.9)
    pts = []
    for i in range(7):
        u = i / 6
        r = 0.2 - 0.09 * u + random.uniform(-0.015, 0.015)
        aa = a + u * 2.2
        bb = b + 0.6 * math.sin(u * 3 + k)
        pts.append(Vector((math.cos(aa) * math.cos(bb) * r, math.sin(bb) * r, math.sin(aa) * math.cos(bb) * r)))
    y.ekle(serit(pts, lambda u: 0.035 * (1 - u) + 0.008, G=0.8 if k < 3 else 0.3, B=k / 8, R0=0.0, R1=1.0, tek_yan=True))
y.kur("topla")

# 2) kol: 10 m kalın kara omurga (+Y), iki kalın yan kol ona sarılır; tek yanı açık kenar
random.seed(712)
ana = kirik((0, 0, 0), (0, 10, 0), 16, 0.32)
y = Y()
y.ekle(serit(ana, lambda u: 0.2 * (1 - u * 0.45) + 0.03, G=1.0, B=0.2, tek_yan=True))
for k in range(2):   # ana kola sarılan iki kalın yan kol (kopuk değil, aynı yönde akar)
    pts = []
    for i in range(17):
        u = i / 16
        p = ana[i].copy()
        a = u * 7.0 + k * math.pi
        p += Vector((math.cos(a), 0, math.sin(a))) * (0.18 + 0.12 * math.sin(u * 5 + k))
        pts.append(p)
    y.ekle(serit(pts, lambda u: 0.07 * (1 - u * 0.5) + 0.01, G=0.6, B=0.5 + k * 0.3, tek_yan=True))
dallar(y, ana, 4, 1.4, 0.06, G=0.3, ileri=0.6, sapma=0.3, n=4)
y.kur("kol")

# 3) igne: koldan yana sıçrayan beyaz, düz, ince iğneler (14); R kolun o noktasıyla aynı (açılışla birlikte doğar)
random.seed(713)
y = Y()
for k in range(14):
    u = random.uniform(0.08, 0.95)
    i = min(15, int(u * 16))
    p0 = ana[i].lerp(ana[i + 1], random.random())
    yan = Vector((random.uniform(-1, 1), random.uniform(-0.2, 0.5), random.uniform(-1, 1)))
    yan.y = 0
    yan = yan.normalized() + Vector((0, random.uniform(0.15, 0.6), 0))
    yan.normalize()
    b = random.uniform(0.35, 0.95)
    pts = kirik(p0 + yan * 0.12, p0 + yan * (0.12 + b), 2, 0.04)
    y.ekle(serit(pts, lambda q: 0.022 * (1 - q) + 0.004, G=0.0, B=random.random(), R0=u, R1=u + 0.03, A=lambda q: 0.4))
y.kur("igne")

# 4) carp: temas çentiği (-Y'ye, yani geriye ve yanlara açılan kısa kara çatallar; kök merkezde)
random.seed(714)
y = Y()
for k in range(9):
    a = k / 9 * math.tau + random.uniform(-0.25, 0.25)
    d = Vector((math.cos(a), -random.uniform(0.2, 0.7), math.sin(a))).normalized()
    b = random.uniform(0.6, 1.4)
    pts = kirik((0, 0, 0), d * b, 4, b * 0.22)
    y.ekle(serit(pts, lambda q: 0.07 * (1 - q) ** 0.8 + 0.01, G=0.7 if k % 3 == 0 else 0.25, B=k / 9, tek_yan=True))
y.kur("carp")

# 5) bag: eklemde kalan gevşek kara halka (yarıçap 1, yatay; oyunda bedene göre ölçeklenir), ince ve kopuk
random.seed(715)
y = Y()
for k in range(2):
    a0 = random.uniform(0, math.tau)
    yay = random.uniform(3.6, 4.6)
    pts = []
    for i in range(15):
        u = i / 14
        a = a0 + yay * u
        r = 1.0 + random.uniform(-0.08, 0.08)
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r, random.uniform(-0.12, 0.12) + 0.15 * math.sin(u * 4 + k))))
    y.ekle(serit(pts, lambda q: 0.05 * (1 - abs(q - 0.5)) + 0.012, G=0.4 - k * 0.2, B=k * 0.5, tek_yan=True))
y.kur("bag")

disa_aktar("kaminarimon_kuro_ikazuchi", {"yanik": iz_dokusu(128, 71, 0.04, 8)}, seviye=1)
if "--onizle" in sys.argv:
    for ad, p in {"topla": (-2, 0, 1.5), "igne": (0, 0, 0), "carp": (2.5, 0, 1.5), "bag": (-2.5, 4, 1.0)}.items():
        bpy.data.objects[ad].location = p
    bpy.data.objects["bag"].scale = (0.4, 0.4, 0.4)
    pal = ["090B16", "202344", "B9E6FF"]
    onizle_r("kaminarimon_kuro_ikazuchi", {"kol": pal, "topla": pal, "carp": pal, "bag": pal, "igne": ["202344", "B9E6FF", "F2FBFF"]},
             [("yan", (12, 5, 1), (0, 5, 0.5), 12.0), ("capraz", (6, -3, 5), (0, 4, 0), 11.0)])
