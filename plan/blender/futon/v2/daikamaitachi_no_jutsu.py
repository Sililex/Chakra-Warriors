# Daikamaitachi no Jutsu v2 (Fūton rehberi kart 007, palet B): dev yelpazeden katmanlı kesik bombardımanı.
# Üç farklı geniş hilal kesik (yay0-2: 4-6 m genişlik, ortası önde, uçları geride, ince kama kesit, keskin açık ön kenar, arkasında
# kısa paralel ikinci çizgi) — oyunda farklı eğimlerde art arda; kenarlarda sürüklenen yırtık yaprak (opak); isabette kısa dilim (tek çizik).
# Çıkış: godot/data/fx_daikamaitachi_no_jutsu.bin
import sys, os
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f01_10_yardim import *

basla(707)

for v_, (gen, derin, kal) in enumerate(((5.0, 1.3, 0.3), (4.0, 1.0, 0.24), (6.0, 1.7, 0.34))):
    y = Y2()
    for j, (geri, oran, kk) in enumerate(((0.0, 1.0, 1.0), (-0.35, 0.8, 0.45))):
        pts = []
        for i in range(15):
            u = i / 14
            x = (-0.5 + u) * gen * oran
            q = 1.0 - (2 * x / gen) ** 2
            pts.append(Vector((x, derin * q + geri + 0.15 * math.sin(u * 4 + v_) , 0.08 * math.sin(u * 3 + v_))))
        y.ekle(serit(pts, lambda u, k=kk: kal * k * (math.sin(math.pi * u) ** 0.7) + 0.01, yukari=Vector((0, 0, 1)), kama=0.25, R=iki_uc,
                     G=(lambda v, u: max(0.0, 1.0 - v * 1.2)) if j == 0 else (lambda v, u: 0.2), B=0.3 * v_ + 0.5 * j, uv_boy=2.0))
    y.kur("yay%d" % v_)

# yırtık yaprak (opak; düzensiz kenarlı, hafif kıvrık)
y = Y2()
pts = [Vector((0.02 * math.sin(i * 1.7), -0.09 + 0.18 * i / 6, 0.015 * math.sin(i))) for i in range(7)]
y.ekle(serit(pts, lambda u: 0.07 * math.sin(math.pi * min(1.0, 0.08 + u * 0.92)) * (0.6 if 0.4 < u < 0.55 else 1.0) + 0.006, yukari=Vector((0, 0, 1)), kama=0.15, R=lambda u: 0.0, B=0.5))
y.kur("yaprak")

# dilim: isabette tek kısa eğik çizik (0.9 m)
y = Y2()
pts = [Vector((-0.45 + 0.9 * i / 8, 0.0, 0.25 - 0.5 * i / 8)) for i in range(9)]
y.ekle(serit(pts, lambda u: 0.05 * math.sin(math.pi * (0.1 + 0.8 * u)) + 0.005, yukari=Vector((0, 1, 0)), kama=0.4, R=iki_uc, G=lambda v, u: 1.0, B=0.4))
y.kur("dilim")

disa_aktar("daikamaitachi_no_jutsu")

if "--onizle" in sys.argv:
    ren = {n: ("akim", "fB") for n in ("yay0", "yay1", "yay2", "dilim")}
    ren["yaprak"] = ("duz", "6E9A3A")
    malzeme_ver(ren)

    def durum(t):
        for k, (n, p, r) in enumerate((("yay0", (0, 6, 1.4), 0.5), ("yay1", (-2, 10, 2.8), -0.6), ("yay2", (2, 14, 0.9), 0.2))):
            ob = bpy.data.objects[n]; ob.location = p; ob.rotation_euler = (0, r, 0)
            prm(n, zaman=t, bosluk=0.15)
        bpy.data.objects["yaprak"].location = (4, 8, 1.5)
        bpy.data.objects["dilim"].location = (0, 18, 1.2)

    A = [("omuz", (0.65, -2.6, 2.05), (0.0, 10.0, 1.6), None), ("ust", (0.0, 10.0, 50.0), (0.0, 10.001, 0.0), 24.0)]
    cek_hepsi("daikamaitachi_no_jutsu", durum, 0.1, A, "gece")
