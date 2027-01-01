# Ōdama Rasenshuriken v2 (Fūton rehberi kart 005, palet R): geniş çekirdekli ağır Ōdama diski.
# Normal Rasenshuriken'den farkı: çekirdek oranı büyük (Ø 1.9 / açıklık 5.2 m), kanatlar kısa ve geniş, kalın önder kenarlı
# (ağır döner), kanatların arasında ikinci kat geniş hale bandı; çekirdek çevresinde hızlı akan iç lifler (iki düzlem).
# Hazırlık: çevreden yatay elipsler üstünde çekirdeğe çekilen uzun çizgiler. Patlama: basık (geniş, alçak) kubbe — yatay dönen kesme
# halkaları + ikinci katta ince beyaz kesikler. Çıkış: godot/data/fx_odama_rasenshuriken.bin
import sys, os
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f01_10_yardim import *

basla(505)

cekirdek("cekirdek", 0.95, m=28, n=16, burgu=1.0, kat=5, guc=0.06, basik=0.8)

# iç lifler: çekirdeğe yakın iki düzlemde hızlı akan halkalar
y = Y2()
for k, (eg, az) in enumerate(((0.35, 0.0), (1.2, 1.6))):
    M = Matrix.Rotation(az, 3, 'Z') @ Matrix.Rotation(eg, 3, 'X')
    nrm = M @ Vector((0, 0, 1))
    for p in range(3):
        a0 = p * math.tau / 3 + k
        pts = [M @ Vector((math.cos(a0 + 1.7 * i / 10) * 1.12, math.sin(a0 + 1.7 * i / 10) * 1.12, 0)) for i in range(11)]
        y.ekle(serit(pts, 0.11, yukari=nrm, kama=0.3, R=iki_uc, B=0.15 * p + 0.5 * k, uv_boy=1.5))
y.kur("lif")

# kanatlar: dört geniş, kısa, kalın kanat (kök geniş); uç geriye hafif kıvrık
y = Y2()
for k in range(4):
    a = k * math.tau / 4
    for j, (geri, boy, gen) in enumerate(((0.0, 1.0, 0.95), (0.3, 0.7, 0.45))):
        pts = []
        for i in range(10):
            u = i / 9
            r = 1.0 + (2.6 - 1.0) * u * boy
            aa = a - geri - 0.55 * (u * boy) ** 1.4
            pts.append(Vector((math.cos(aa) * r, math.sin(aa) * r, 0.05 * math.sin(u * 2 + k))))
        y.ekle(serit(pts, lambda u, g=gen: g * (1.0 - 0.7 * u), yukari=Vector((0, 0, 1)), kama=0.28,
                     G=(lambda v, u: max(0.0, 1.0 - v * 1.1)) if j == 0 else (lambda v, u: 0.15), B=0.1 * k + 0.4 * j, uv_boy=1.0 if j == 0 else 2.0))
y.kur("kanat")

# hale: kanatların arasında geniş ikinci kat (r 2.9-3.3), dört uzun yay
y = Y2()
for k in range(4):
    a0 = k * math.tau / 4 + 0.5
    pts = [Vector((math.cos(a0 + 1.1 * i / 12) * 3.05, math.sin(a0 + 1.1 * i / 12) * 3.05, -0.1)) for i in range(13)]
    y.ekle(serit(pts, 0.32, yukari=Vector((0, 0, 1)), kama=0.2, kivrim=0.1, R=iki_uc, G=lambda v, u: 0.3, B=k / 4, uv_boy=1.5))
y.kur("hale")

# hazırlık elipsleri: yatay elips üstünde dıştan (r 9) çekirdeğe çekilen uzun çizgiler
y = Y2()
for k in range(10):
    a0 = k * math.tau / 10
    pts = []
    for i in range(18):
        u = i / 17
        a = a0 + u * 2.4
        r = 9.0 - 8.3 * u * u
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r * 0.45, math.sin(a * 2) * 0.6 * (1 - u))))
    y.ekle(serit(pts, lambda u: 0.14 * (1 - 0.5 * u), yukari=Vector((0, 0, 1)), kama=0.3, B=k / 10, uv_boy=3.0))
y.kur("elips")

# patlama: basık kubbe (r 1, yükseklik 0.72) — yatay kesme halkaları (beş kat) + dikine eğik ince kesikler
y = Y2()
for k in range(5):
    hy = (k - 2) * 0.16
    rr = 1.2 * math.sqrt(max(0.1, 1 - (hy / 0.72) ** 2))
    for p in range(2):
        a0 = p * math.pi + k * 0.9
        pts = [Vector((math.cos(a0 + 2.6 * i / 16) * rr, math.sin(a0 + 2.6 * i / 16) * rr, hy)) for i in range(17)]
        y.ekle(serit(pts, 0.035, yukari=Vector((0, 0, 1)), kama=0.3, R=iki_uc, B=random.random(), uv_boy=2.0))
y.kur("kubbe")
y = Y2()
for k in range(14):
    a = random.uniform(0, math.tau)
    pts = []
    for i in range(8):
        u = i / 7
        th = -0.9 + 1.8 * u
        pts.append(Vector((math.cos(a + 0.3 * u) * 1.2 * math.cos(th), math.sin(a + 0.3 * u) * 1.2 * math.cos(th), 0.72 * math.sin(th))))
    y.ekle(serit(pts, 0.02, yukari=lambda u, a=a: Vector((math.cos(a), math.sin(a), 0)), kama=0.3, R=iki_uc, G=lambda v, u: 1.0, B=random.random()))
y.kur("kesik")

disa_aktar("odama_rasenshuriken")

if "--onizle" in sys.argv:
    ren = {n: ("akim", "fR") for n in ("lif", "kanat", "hale", "elips", "kubbe", "kesik")}
    ren["cekirdek"] = ("kutle", ["E0FCFF", "B6F0FB", "65CCED", "3E9BD0", "236AA3", "173F6A"])
    malzeme_ver(ren)

    def durum(t):
        for n in ("cekirdek", "lif", "kanat", "hale", "elips"):
            ob = bpy.data.objects[n]; ob.location = (0, 0.5, 4.5); ob.rotation_euler = (0.35, 0, {"lif": 6, "kanat": 2.5, "hale": 1.5}.get(n, 0) * t)
            prm(n, zaman=t, bosluk={"kanat": 0.06, "lif": 0.3, "hale": 0.35, "elips": 0.4}.get(n, 0.3))
        prm("elips", yuru=1.0)
        for n in ("kubbe", "kesik"):
            ob = bpy.data.objects[n]; ob.location = (0, 14, 0.5); ob.scale = (9, 9, 9); ob.rotation_euler = (0, 0, t * 2)
            prm(n, zaman=t, bosluk=0.25)

    A = [("on", (0.0, 34.0, 6.0), (0.0, 7.0, 3.0), None), ("yan", (28.0, 7.0, 6.0), (0.0, 7.0, 3.0), None),
         ("omuz", (0.65, -3.5, 2.2), (0.0, 8.0, 4.0), None), ("ust", (0.0, 7.0, 60.0), (0.0, 7.001, 0.0), 30.0)]
    cek_hepsi("odama_rasenshuriken", durum, 0.2, A, "gece")
