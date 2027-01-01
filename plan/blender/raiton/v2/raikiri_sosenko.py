# Raikiri: Sōsenkō v2 (Raiton rehberi kart 046): iki avuçtan ardışık Raikiri saplaması. Palet E.
# Parçalar: el (avuçta sıkışmış kesici: öne yatık sivri ışınlar, kök avuçta), kama (saplama anında öne açılan dar kama demeti:
# uzun kırık ana ışın + çevresinde kısa kesici dallar), oluk (iki elin yerde dağladığı ikiz kırık iz, 1 m boy, +Y; oyunda boya ölçeklenir).
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r41_50_yardim import *

ID = "raikiri_sosenko"
basla(46)

# --- el: sıkışmış kesici (ışınlar +Y yönüne yatık, kısa ve sivri; kuş cıvıltısı demeti değil, sıkı bıçak)
el = Y()
for k in range(9):
    a = k / 9 * math.tau
    e = Vector((math.cos(a) * 0.12, 0.3 + 0.12 * random.random(), math.sin(a) * 0.12))
    pts = kirik((0, 0, 0), e, 4, 0.045, tohum=k * 2.3)
    el.ekle(kanal(pts, 0.055, 0.0, g=1.0 if k % 3 == 0 else 0.5, b=k / 9))
pts = kirik((0, -0.05, 0), (0, 0.42, 0), 5, 0.03, tohum=40.0)
el.ekle(kanal(pts, 0.08, 0.0, g=1.0, b=0.9))
el.kur("el", sert=True)

# --- kama: dar demet (+Y), ana ışın 1.6 m, yan kesici dallar
km = Y()
pts = kirik((0, 0, 0), (0, 1.6, 0), 8, 0.1, tohum=5.0)
km.ekle(kanal(pts, 0.16, 0.0, g=1.0, b=0.5))
for k in range(6):
    a = k / 6 * math.tau
    e = Vector((math.cos(a) * 0.35, 0.8 + 0.4 * random.random(), math.sin(a) * 0.35))
    km.ekle(kanal(kirik((0, 0.05, 0), e, 4, 0.08, tohum=k * 3.1), 0.07, 0.0, g=0.45, b=0.3, a0=0.7))
km.ekle(dal_kur(pts, 4, 0.3, 0.03, g=0.25, tohum=9.0, aralik=(0.2, 0.7)))
km.kur("kama", sert=True)

# --- oluk: yerde ikiz kırık iz (yatay, yukarı bakan tek şerit), aralarında 0.5 m
ol = Y()
for s in (-0.25, 0.25):
    pts = kirik((s, 0, 0.02), (s, 1, 0.02), 10, 0.05, tohum=s * 10 + 2)
    for p in pts:
        p.z = 0.02
    ol.ekle(kanal(pts, 0.14, 0.06, g=0.7, b=0.4, capraz=False, egim=90.0, a0=0.4, a1=1.0))
ol.kur("oluk", sert=True)

disa_aktar(ID)

if "--onizle" in sys.argv:
    import bpy
    so = bpy.data.objects
    ren = {"el": ("E", "kanal"), "kama": ("E", "kanal"), "oluk": ("E", "kanal")}
    so["el"].location = (-1.5, 0, 0)
    so["oluk"].location = (1.5, 0, 0); so["oluk"].scale = (1, 2, 1)
    onizle(ID, ren, [("yan", (6, 0.8, 0.5), (0, 0.8, 0), 4.0), ("ust", (0, 0.8, 6), (0, 0.8, 0), 4.0)])
