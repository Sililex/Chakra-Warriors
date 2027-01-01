# Kamui Raikiri v2 (Raiton rehberi kart 021, palet V): el çevresinde uzayı büken kesici.
# Hazırlık: ön bilekte mavi yaylar → mor iç kıvrım. Etkin: dar, düz elektrik ucu; çevresinde içe sarılan yerel spiral (yalnız elin çevresi,
# ekran bükülmez). Temas: küçük karanlık oyuk kapanır, kalan teller ileri kopar.
# Eksen: +Y kesici yönü (Godot -Z), kök = avuç. Çıkış godot/data/fx_kamui_raikiri.bin
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r21_yardim import *

ID = "kamui_raikiri"
basla(21)
rng = random.Random(21)

# 1) dar, düz uç: tek ana omurga + iki ince eş (kırıklar küçük; düz okunsun)
u = Y()
ana = zikzak(Vector((0, -0.05, 0)), Vector((0, 0.62, 0)), n=8, sap=0.015, rng=rng, keskin=0.9)
u.ekle(kanal(ana, 0.075, g=1.0, uc=0.12, kok=0.9, w_fn=lambda t: max(0.08, (1 - t) ** 0.6), a_fn=lambda t: 1.0 - 0.3 * t))
for s in (-1, 1):
    p = zikzak(Vector((0.02 * s, 0.0, 0.01)), Vector((0.012 * s, 0.5, -0.01)), n=6, sap=0.03, rng=rng)
    u.ekle(kanal(p, 0.03, g=0.6, faz=0.3 + 0.2 * s, uc=0.2, a_fn=lambda t: 0.6 - 0.3 * t))
u.kur("sert_uc", True)

# 2) içe sarılan yerel spiral: üç kol, dıştan (R=0) içe ve uca doğru (R=1) daralır
k = Y()
for j in range(3):
    pts = []
    for i in range(28):
        t = i / 27
        a = j * math.tau / 3 + t * math.tau * 1.35
        r = 0.36 * (1 - t) ** 1.2 + 0.035
        pts.append(Vector((math.cos(a) * r, 0.08 + 0.3 * t + 0.02 * math.sin(i * 2.3), math.sin(a) * r)))
    k.ekle(kanal(pts, 0.035, g=0.45, faz=j / 3, uc=0.35, kok=1.0, a_fn=lambda t: 0.3 + 0.5 * t))
    # spiral kolundan dışa kısa kılcallar (bükülme yerel kalsın)
    for q in (6, 14):
        p0 = pts[q]
        d = Vector((p0.x, 0, p0.z)).normalized()
        k.ekle(kanal(zikzak(p0, p0 + d * 0.12 + Vector((0, -0.04, 0)), n=3, sap=0.3, rng=rng), 0.014, g=0.18, faz=j / 3 + 0.1,
                     r0=q / 27, r1=q / 27 + 0.1, a_fn=lambda t: 0.2))
k.kur("sert_kivrim", True)

# 3) bilekte mavi yaylar (hazırlığın ilk evresi; Godot'ta E paletinde, morla yer değiştirir)
b = Y()
for j in range(5):
    a0 = j / 5 * math.tau
    pts = []
    for i in range(7):
        t = i / 6
        a = a0 + t * 1.6
        pts.append(Vector((math.cos(a) * 0.09, -0.1 - 0.12 * math.sin(math.pi * t), math.sin(a) * 0.09)))
    b.ekle(kanal(pts, 0.022, g=0.45, faz=j / 5, uc=0.4, a_fn=lambda t: 0.4))
b.kur("sert_bilek", True)

# 4) karanlık oyuk: avuç önünde küçük mercek (katı, koyu mor; temasta kapanır)
hk = []
for i in range(7):
    t = i / 6
    r = 0.13 * math.sin(math.pi * t) ** 0.8 + 0.004
    hk.append(elips_halka((0, 0.22 + 0.06 * (t - 0.5), 0), r, r, M=14, yon=Vector((0, 1, 0)), bozul=lambda a, t=t: 1.0 + 0.08 * math.sin(a * 3 + t * 4)))
loft(hk, True, r_fn=lambda t, v, p: 0.5, g_fn=lambda t, v, p: 0.9 if v < 0.25 else 0.0).kur("oyuk")

# 5) temasta ileri kopan teller (4 adet, 1.4 m)
f = Y()
for j in range(4):
    a = j / 4 * math.tau + 0.3
    p0 = Vector((math.cos(a) * 0.08, 0.1, math.sin(a) * 0.08))
    p1 = Vector((math.cos(a) * 0.45, 1.5, math.sin(a) * 0.35))
    f.ekle(kanal(zikzak(p0, p1, n=8, sap=0.07, rng=rng), 0.045, g=0.7, faz=j / 4, uc=0.15, a_fn=lambda t: 0.8 - 0.6 * t))
f.kur("sert_kopan", True)

disa_aktar(ID, None, seviye=1)
if "--onizle" in sys.argv:
    hizli_onizle(ID, {"sert_bilek": "E"} | {n: "V" for n in ("sert_uc", "sert_kivrim", "sert_kopan")},
                 yerlesim={"sert_uc": (0, 0, 1.2), "sert_kivrim": (0, 0, 1.2), "oyuk": (0, 0, 1.2), "sert_bilek": (-1.0, 0, 1.2), "sert_kopan": (1.2, 0, 1.2)},
                 kati={"oyuk": ("5A3A8C", "2A1748", "0B0612")},
                 acilar=[("yan", (-1.6, -0.9, 1.7), (0.1, 0.3, 1.2), 40), ("on", (0.2, 2.2, 1.35), (0.1, 0, 1.2), 40)])
