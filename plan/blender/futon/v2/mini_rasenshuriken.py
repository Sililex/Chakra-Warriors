# Mini-Rasenshuriken v2 (Fūton rehberi kart 008, palet R): avuç içinde dar dört uçlu mini disk (açıklık 0.7 m).
# Normalinden farkı: kıvrık uzun kanat yok — dört KISA, düz, sivri uç (dört köşeli yıldız), uçların arasında belirgin açık boşluk;
# çekirdek küçük (Ø 0.16) ki parmaklar arkasında kaybolmasın. İz: yalnız ince bir halka. Temas: küçük sıkı girdap (sarmal çizgiler
# merkeze sıkışır) hemen çözülür. Çıkış: godot/data/fx_mini_rasenshuriken.bin
import sys, os
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f01_10_yardim import *

basla(808)

cekirdek("cekirdek", 0.08, m=18, n=12, burgu=1.6, kat=3, guc=0.1, basik=0.9)

y = Y2()
for k in range(4):
    a = k * math.tau / 4 + math.pi / 4
    pts = [Vector((math.cos(a - 0.12 * u) * (0.12 + 0.23 * u), math.sin(a - 0.12 * u) * (0.12 + 0.23 * u), 0)) for u in [i / 6 for i in range(7)]]
    y.ekle(serit(pts, lambda u: 0.1 * (1 - 0.85 * u), yukari=Vector((0, 0, 1)), kama=0.3, G=lambda v, u: max(0.0, 1.0 - v * 1.3), B=k / 4))
y.kur("uc")

y = Y2()
for p in range(2):
    a0 = p * math.pi
    pts = [Vector((math.cos(a0 + 2.2 * i / 10) * 0.42, math.sin(a0 + 2.2 * i / 10) * 0.42, 0)) for i in range(11)]
    y.ekle(serit(pts, 0.022, yukari=Vector((0, 0, 1)), kama=0.3, R=iki_uc, G=lambda v, u: 0.6, B=p * 0.5))
y.kur("halka_iz")

y = Y2()
for k in range(5):
    a0 = k * math.tau / 5
    pts = []
    for i in range(12):
        u = i / 11
        a = a0 + u * 3.4
        r = 1.0 - 0.9 * u
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r, 0.35 * (u - 0.5) * (1 - u))))
    y.ekle(serit(pts, lambda u: 0.07 * (1 - 0.6 * u), yukari=Vector((0, 0, 1)), kama=0.3, B=k / 5, uv_boy=2.0))
y.kur("girdap")

disa_aktar("mini_rasenshuriken")

if "--onizle" in sys.argv:
    ren = {n: ("akim", "fR") for n in ("uc", "halka_iz", "girdap")}
    ren["cekirdek"] = ("kutle", ["E0FCFF", "B6F0FB", "65CCED", "3E9BD0", "236AA3", "173F6A"])
    malzeme_ver(ren)

    def durum(t):
        for n in ("cekirdek", "uc", "halka_iz"):
            ob = bpy.data.objects[n]; ob.location = (0.3, 1.0, 1.4); ob.rotation_euler = (0.9, 0, 0.3)
            prm(n, zaman=t, bosluk=0.1)
        bpy.data.objects["girdap"].location = (0.3, 4.0, 1.4); bpy.data.objects["girdap"].rotation_euler = (1.57, 0, 0)

    cek_hepsi("mini_rasenshuriken", durum, 0.1, [("yakin", (0.6, -0.6, 1.9), (0.3, 1.5, 1.4), None)], "gece")
