# Fūton: Shinkū Gyoku v2 (Fūton rehberi kart 001, palet H): dört sıkı vakum mermisi.
# Her mermi: önde kalın tek ön yay (mercek kenarı; merceğin içi oyunda yalnız kırılma), arkasında kesik iki ince halka; ayrı kökte kısa iz.
# Ağızda her çıkışta küçük ışınsal basınç pufu; temasta içe çekilen çukur (merkeze kıvrılan lifler) + dışa açılan kesik halka.
# Mermiler arasında boş hava kalır (iz kısa: 1.6 m; çıkışlar 45 m/sn x 0.12 sn = 5.4 m arayla).
# Çıkış: godot/data/fx_fuuton_shinkuu.bin
import sys, os
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f01_10_yardim import *

basla(101)

# ---------------------------------------------------------------- 1) ön yay: merceğin kalın kenarı, öne bombeli 300° kesik halka (koni bandı)
y = Y2()
for k, (a0, a1) in enumerate(((0.35, 2.75), (3.05, 5.95))):
    pts = []
    for i in range(14):
        u = i / 13
        a = a0 + (a1 - a0) * u
        pts.append(Vector((math.cos(a) * 0.3, 0.2 - 0.04 * math.sin(u * math.pi), math.sin(a) * 0.3)))
    # bandın normali: dışa ve öne eğik (mercek kenarı gibi koni) -> şerit enine yön ileri-geri
    y.ekle(serit(pts, lambda u: 0.16 * (0.55 + 0.45 * math.sin(u * math.pi)), yukari=lambda u, a0=a0, a1=a1: Vector((math.cos(a0 + (a1 - a0) * u), -0.9, math.sin(a0 + (a1 - a0) * u))),
                 kama=0.22, R=iki_uc, G=lambda v, u: max(0.0, 1.0 - v * 1.4), B=0.1 + k * 0.4))
y.kur("on_yay")

# ---------------------------------------------------------------- 2) kesik iki ince halka (arkada; yüzü ileri bakan düz halka, üçer yay)
for h, (yy, r, w) in enumerate(((-0.22, 0.4, 0.06), (-0.5, 0.48, 0.045))):
    y = Y2()
    for k in range(3):
        a0 = k * math.tau / 3 + h * 0.6
        a1 = a0 + math.radians(92 - h * 14)
        pts = [Vector((math.cos(a0 + (a1 - a0) * i / 13) * r, yy, math.sin(a0 + (a1 - a0) * i / 13) * r)) for i in range(14)]
        y.ekle(serit(pts, w, yukari=Vector((0, 1, 0)), kama=0.3, R=iki_uc, G=lambda v, u: 0.55 * max(0.0, 1.0 - v * 1.5), B=0.3 * k + h * 0.2))
    y.kur("halka%d" % h)

# ---------------------------------------------------------------- 3) iz (ayrı kök): mermi arkasında üç kısa, kıvrık ince çizgi (1.6 m), uçları sivri
y = Y2()
for k in range(3):
    a = k * math.tau / 3 + 0.4
    pts = []
    for i in range(9):
        u = i / 8
        aa = a + u * 1.1
        rr = 0.26 * (1.0 - 0.6 * u)
        pts.append(Vector((math.cos(aa) * rr, -0.35 - 1.6 * u, math.sin(aa) * rr)))
    y.ekle(serit(pts, lambda u: 0.05 * (1.0 - 0.5 * u), yukari=lambda u, a=a: Vector((math.cos(a + u * 1.1), 0, math.sin(a + u * 1.1))), kama=0.25,
                 G=lambda v, u: 0.3 * (1 - u), B=0.2 + k * 0.3))
y.kur("iz")

# ---------------------------------------------------------------- 4) ağız pufu: ışınsal, hafif öne eğik kısa basınç çizgileri (r 0.08 -> 0.42)
y = Y2()
for k in range(9):
    a = k * math.tau / 9 + random.uniform(-0.15, 0.15)
    boy = random.uniform(0.3, 0.42)
    pts = [Vector((math.cos(a) * (0.08 + boy * u), 0.05 + 0.18 * u * u, math.sin(a) * (0.08 + boy * u))) for u in [i / 4 for i in range(5)]]
    y.ekle(serit(pts, lambda u: 0.055 * (1 - 0.3 * u), yukari=Vector((0, 1, 0)), kama=0.3, B=k / 9))
y.kur("agiz")

# ---------------------------------------------------------------- 5) temas çukuru: dıştan merkeze kıvrılarak içe (-Y, yüzeye) çekilen lifler
y = Y2()
for k in range(8):
    a = k * math.tau / 8 + random.uniform(-0.1, 0.1)
    pts = []
    for i in range(10):
        u = i / 9
        aa = a + u * 1.3
        rr = 0.95 * (1 - u) + 0.05
        pts.append(Vector((math.cos(aa) * rr, -0.3 * u * u, math.sin(aa) * rr)))
    y.ekle(serit(pts, lambda u: 0.09 * (1 - 0.6 * u), yukari=Vector((0, 1, 0)), kama=0.25, B=k / 8,
                 G=lambda v, u: max(0.0, 1.0 - v * 1.6) * 0.8))
y.kur("cukur")

# ---------------------------------------------------------------- 6) dışa açılan kesik halka (r 1; oyunda büyür): dört yay, kalın ön kenar
y = Y2()
for k in range(4):
    a0 = k * math.tau / 4 + 0.2
    a1 = a0 + math.radians(72)
    pts = [Vector((math.cos(a0 + (a1 - a0) * i / 10), 0.0, math.sin(a0 + (a1 - a0) * i / 10))) for i in range(11)]
    y.ekle(serit(pts, 0.13, yukari=Vector((0, 1, 0)), kama=0.25, R=iki_uc, B=k / 4))
y.kur("dalga")

disa_aktar("fuuton_shinkuu")

if "--onizle" in sys.argv:
    pal = "fH"
    malzeme_ver({n: ("akim", pal) for n in ("on_yay", "halka0", "halka1", "iz", "agiz", "cukur", "dalga")})
    # dört mermi 5.4 m arayla, ağız 1.6 m yükseklikte; temas çukuru + halka son merminin önünde
    yer = {"on_yay": (0, 6.0, 1.6), "halka0": (0, 6.0, 1.6), "halka1": (0, 6.0, 1.6), "iz": (0, 6.0, 1.6), "agiz": (0, 0.6, 1.6),
           "cukur": (0, 11.0, 1.6), "dalga": (0, 11.1, 1.6)}

    def durum(t):
        for n, p in yer.items():
            ob = bpy.data.objects[n]
            ob.location = p
        bpy.data.objects["cukur"].rotation_euler = (0, 0, 0)
        bpy.data.objects["dalga"].scale = (1.6, 1.6, 1.6)
        for n in yer:
            prm(n, zaman=t)

    cek_hepsi("fuuton_shinkuu", durum, 0.1, [("yakin", (2.6, 3.2, 2.4), (0, 6.5, 1.5), None), ("arka", (0.5, 2.0, 1.9), (0, 7, 1.6), None)], "gunduz")
