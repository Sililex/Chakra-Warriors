# Kaze no Yaiba v2 (Fūton rehberi kart 006, palet B): parmak ucundan geçen görünmez keski.
# Sabit parlak kılıç YOK: "kirik" = boyu 1 m (oyunda parmaktan hedefe ölçeklenir), birbirine dik iki ince kama şerit — oyunda yalnız arkasındaki
# görüntüyü büken kendi kırılma gölgelendiricisiyle; "kenar" = iki kenarda kıl inceliğinde kısa ömürlü çizgi; "parmak" = parmak ucunda
# içe kıvrılan üç kıl çizgi; "kesik" = temasta açılıp hızla kapanan ince çapraz iz (X). Çıkış: godot/data/fx_kaze_no_yaiba.bin
import sys, os
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f01_10_yardim import *

basla(606)

y = Y2()
for k, up in enumerate((Vector((0, 0, 1)), Vector((1, 0, 0)))):
    pts = [Vector((0, i / 10, 0.02 * math.sin(i * 0.9))) for i in range(11)]
    y.ekle(serit(pts, lambda u: 0.26 * math.sin(math.pi * (0.06 + 0.88 * u)) + 0.04, yukari=up, kama=0.15, R=lambda u: 0.0, B=0.5 * k, uv_boy=1.0))
y.kur("kirik")

y = Y2()
for s in (-1, 1):
    pts = [Vector((s * 0.07 * math.sin(math.pi * i / 10), i / 10, 0.0)) for i in range(11)]
    y.ekle(serit(pts, 0.012, yukari=Vector((0, 0, 1)), kama=0.4, R=iki_uc, G=lambda v, u: 1.0, B=0.3 + 0.4 * (s > 0), uv_boy=4.0))
y.kur("kenar")

y = Y2()
for k in range(3):
    a0 = k * math.tau / 3
    pts = []
    for i in range(9):
        u = i / 8
        r = 0.32 * (1 - u) + 0.015
        a = a0 + u * 2.2
        pts.append(Vector((math.cos(a) * r, 0.25 * (1 - u), math.sin(a) * r)))
    y.ekle(serit(pts, lambda u: 0.016 * (1 - 0.5 * u), yukari=Vector((0, 1, 0)), kama=0.4, B=k / 3))
y.kur("parmak")

y = Y2()
for s in (-1, 1):
    pts = [Vector((s * (0.9 - 1.8 * i / 8), 0.0, 0.75 - 1.5 * i / 8)) for i in range(9)]
    y.ekle(serit(pts, lambda u: 0.035 * math.sin(math.pi * (0.1 + 0.8 * u)) + 0.005, yukari=Vector((0, 1, 0)), kama=0.4, R=iki_uc, G=lambda v, u: 1.0, B=0.2 + 0.5 * (s > 0)))
y.kur("kesik")

disa_aktar("kaze_no_yaiba")

if "--onizle" in sys.argv:
    malzeme_ver({n: ("akim", "fB") for n in ("kirik", "kenar", "parmak", "kesik")})

    def durum(t):
        bpy.data.objects["kirik"].location = (0.3, 0.5, 1.4); bpy.data.objects["kirik"].scale = (1, 12, 1)
        bpy.data.objects["kenar"].location = (0.3, 0.5, 1.4); bpy.data.objects["kenar"].scale = (1, 12, 1)
        bpy.data.objects["parmak"].location = (0.3, 0.4, 1.4)
        bpy.data.objects["kesik"].location = (0.3, 12.5, 1.1)
        for n in ("kirik", "kenar", "parmak", "kesik"):
            prm(n, zaman=t, bosluk=0.2)

    cek_hepsi("kaze_no_yaiba", durum, 0.1, [("yan", (8.0, 6.0, 2.2), (0.0, 6.0, 1.3), None), ("omuz", (0.7, -2.5, 2.0), (0.3, 8.0, 1.3), None)], "gunduz")
