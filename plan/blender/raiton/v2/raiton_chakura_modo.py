# Raiton Chakura Mōdo v2 (Raiton rehberi kart 075, palet A): ayaklardan göğse kırık ışık hatları (giriş) → bedene yakın örtü, hız arttıkça
# geriye yatan omuz sivrileri, bilek ve ayak bileğinde kısa tüyler (sürdürme) → gerçek temasta eklemden rakibe akım → bitince tabana doğru çözülür.
# Ölçü 1.75 m beden (oyunda boya göre). A = çözülme sırası: yüksekte olan önce söner (tabana doğru çözülme).
# Çıkış: godot/data/fx_raiton_chakura_modo.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r71_80_yardim import *

basla(75)

# 1) giris: ayaktan göğse 9 kırık hat (silindir r 0.3, z 0 → 1.4); R = yükseklik (yukarı tırmanır)
y = Y()
for k in range(9):
    a = k / 9 * math.tau + random.uniform(-0.2, 0.2)
    r0 = 0.16 if k % 2 else 0.3
    z1 = random.uniform(1.15, 1.45)
    pts = []
    for i in range(9):
        u = i / 8
        aa = a + 0.5 * math.sin(u * 3 + k) + (0.32 if i % 2 else -0.32) * random.uniform(0.5, 1.0) * (0 < i < 8)
        r = r0 + (0.28 - r0) * u + random.uniform(-0.04, 0.04)
        pts.append(Vector((math.cos(aa) * r, math.sin(aa) * r, z1 * u)))
    y.ekle(serit(pts, lambda u: 0.022 * (1 - u * 0.5) + 0.006, G=0.6 if k % 3 == 0 else 0.25, B=k / 9, R0=0.0, R1=z1 / 1.45,
                 A=lambda u, z1=z1: 1.0 - 0.75 * u * z1 / 1.45))
y.kur("giris")

# 2) govde: üst gövdeyi saran kısa yaylar (göğüs merkezine göre; z -0.45 → +0.2, r 0.17-0.24), bedene yakın
random.seed(751)
y = Y()
for k in range(12):
    a0 = random.uniform(0, math.tau)
    z0 = random.uniform(-0.45, 0.15)
    yay = random.uniform(0.9, 1.8)
    pts = []
    for i in range(7):
        u = i / 6
        a = a0 + yay * u
        r = 0.2 + 0.03 * math.sin(a * 2) + random.uniform(-0.015, 0.015)
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r * 0.75, z0 + random.uniform(-0.05, 0.05) + 0.08 * math.sin(u * 3))))
    y.ekle(serit(pts, lambda u: 0.02 * (1 - abs(u - 0.5) * 1.2) + 0.006, G=0.5 if k % 4 == 0 else 0.2, B=k / 12,
                 A=lambda u, z0=z0: 0.95 - 0.5 * (z0 + 0.45) / 0.6))
y.kur("govde")

# 3) omuz: sağ omuz sivrileri (kök omuz, yukarı ve hafif geri; -Y geri). Sol omuz oyunda aynalanır. 3 sivri, ışık dili gibi kırık
random.seed(752)
y = Y()
for k in range(3):
    p0 = Vector((0.03 * k, -0.03 * k, 0))
    uc = Vector((0.06 + 0.04 * k, -0.08 - 0.06 * k, 0.32 - 0.07 * k))
    pts = kirik(p0, uc, 4, 0.03)
    y.ekle(serit(pts, lambda u: 0.035 * (1 - u) ** 0.9 + 0.004, G=0.9 - k * 0.25, B=k / 3, A=lambda u: 0.3))
y.kur("omuz")

# 4) tuy: bilek / ayak bileği halkası çevresinde kısa tüyler (kemik ekseni +Z boyunca; Godot'ta kemiğin Y ekseni)
random.seed(753)
y = Y()
for k in range(7):
    a = k / 7 * math.tau + random.uniform(-0.2, 0.2)
    p0 = Vector((math.cos(a) * 0.05, math.sin(a) * 0.05, 0))
    uc = Vector((math.cos(a) * 0.14, math.sin(a) * 0.14, -random.uniform(0.08, 0.16)))
    pts = kirik(p0, uc, 3, 0.02)
    y.ekle(serit(pts, lambda u: 0.016 * (1 - u) + 0.003, G=0.4, B=k / 7, A=lambda u: 0.5))
y.kur("tuy")

# 5) kopru: temasta eklemden rakibe geçen akım (1 m, +Y; oyunda gerçek boya ölçeklenir)
random.seed(754)
ana = kirik((0, 0, 0), (0, 1, 0), 7, 0.08)
y = Y()
y.ekle(serit(ana, lambda u: 0.022 * (1 - u * 0.4) + 0.006, G=1.0, B=0.4))
dallar(y, ana, 2, 0.2, 0.01, G=0.2, ileri=0.6, n=3)
y.kur("kopru")

disa_aktar("raiton_chakura_modo", None, seviye=1)
if "--onizle" in sys.argv:
    yer = {"govde": (0, 0, 1.35), "omuz": (0.22, 0, 1.5), "tuy": (0.45, 0, 0.95), "kopru": (1.0, 0, 1.0)}
    for ad, p in yer.items():
        bpy.data.objects[ad].location = p
    onizle_r("raiton_chakura_modo", {}, [("on", (0, -6, 0.9), (0, 0, 0.9), 2.4), ("yan", (6, 0, 0.9), (0, 0, 0.9), 2.4)], varsayilan="A")
