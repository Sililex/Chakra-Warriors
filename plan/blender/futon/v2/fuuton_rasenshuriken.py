# Fūton: Rasenshuriken v2 (Fūton rehberi kart 003, palet R): sıkı sarmal çekirdek çevresinde dönen dört sivri kanat.
# Disk yatay (Blender XY, dönüş ekseni +Z = Godot +Y), açıklık 2.8 m (kanat ucu 1.4 m) — oyunda ikinci bir ölçek çarpanı yok.
# Çekirdek: oluklu mavi kütle + üç farklı eğik düzlemde akan lif halkaları. Kanat: kökten dışa uzayan uzun keskin önder kenar,
# ucu dönüşün tersine geriye kıvrık; arkasında kısa, parçalı iki iz kenarı; kanatlar arası açık boşluk. Çevrede kısa kesik yaylar.
# Patlama: açık küre (yüzeyde dolaşan ince kesik yaylar, dolgu yok), ayrı hızlı kesikler, dipte toz halkası. Hazırlıkta içe çekilen sarmal çizgiler.
# Çıkış: godot/data/fx_fuuton_rasenshuriken.bin ; --onizle: ön / yan / omuz / üst, gündüz + gece, normal ve %25 hız şeridi
import sys, os
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f01_10_yardim import *

basla(303)
CEK = ["E0FCFF", "B6F0FB", "65CCED", "3E9BD0", "236AA3", "173F6A"]

# ---------------------------------------------------------------- 1) çekirdek (Ø 0.6, hafif basık, burgu oluklu)
cekirdek("cekirdek", 0.3, m=24, n=14, burgu=1.4, kat=4, guc=0.09, basik=0.85)

# ---------------------------------------------------------------- 2) lifler: üç ayrı eğim düzleminde iki parçalı halkalar
y = Y2()
for k, (eg, az, r) in enumerate(((0.0, 0.0, 0.42), (1.05, 0.3, 0.38), (1.05, 2.4, 0.46))):
    M = Matrix.Rotation(az, 3, 'Z') @ Matrix.Rotation(eg, 3, 'X')
    nrm = M @ Vector((0, 0, 1))
    for p in range(2):
        a0 = p * math.pi + k * 0.7
        pts = [M @ Vector((math.cos(a0 + 2.4 * i / 10) * r, math.sin(a0 + 2.4 * i / 10) * r, 0)) for i in range(11)]
        y.ekle(serit(pts, 0.07, yukari=nrm, kama=0.3, R=iki_uc, B=0.2 + 0.3 * k + 0.1 * p, uv_boy=1.5))
y.kur("lif")

# ---------------------------------------------------------------- 3) kanatlar: uzun önder kenar + parçalı iki arka kenar
y = Y2()
for k in range(4):
    a = k * math.tau / 4
    for j, (geri, boy, gen, kopuk) in enumerate(((0.0, 1.0, 0.34, False), (0.2, 0.74, 0.2, True), (0.38, 0.52, 0.14, True))):
        pts = []
        for i in range(12):
            u = i / 11
            r = 0.36 + (1.4 - 0.36) * u * boy
            aa = a - geri - 0.95 * (u * boy) ** 1.6       # uç dönüşün tersine (geriye) kıvrılır
            pts.append(Vector((math.cos(aa) * r, math.sin(aa) * r, 0.03 * math.sin(u * 3 + k))))
        y.ekle(serit(pts, lambda u, g=gen: g * (1.0 - 0.75 * u), yukari=Vector((0, 0, 1)), kama=0.22,
                     G=(lambda v, u: max(0.0, 1.0 - v * 1.25)) if j == 0 else (lambda v, u: 0.2), B=0.1 * k + 0.3 * j,
                     A=(lambda u: 1.0 - 0.55 * (u > 0.5)) if kopuk else None, uv_boy=1.0 if j == 0 else 2.5))
y.kur("kanat")

# ---------------------------------------------------------------- 4) çevre: kanat uçlarının yörüngesinde kısa kesik yaylar
y = Y2()
for k in range(8):
    a0 = k * math.tau / 8 + 0.2
    pts = [Vector((math.cos(a0 + 0.42 * i / 6) * 1.5, math.sin(a0 + 0.42 * i / 6) * 1.5, 0)) for i in range(7)]
    y.ekle(serit(pts, 0.05, yukari=Vector((0, 0, 1)), kama=0.3, R=iki_uc, G=lambda v, u: 0.35, B=k / 8))
y.kur("cevre")

# ---------------------------------------------------------------- 5) hazırlık: dışarıdan çekirdeğe sarmallanan ince çizgiler (r 2.2 -> 0.35)
y = Y2()
for k in range(6):
    a0 = k * math.tau / 6
    h0 = random.uniform(-0.8, 0.8)
    pts = []
    for i in range(14):
        u = i / 13
        aa = a0 + u * 2.6
        r = 2.2 - 1.85 * u ** 0.8
        pts.append(Vector((math.cos(aa) * r, math.sin(aa) * r, h0 * (1 - u))))
    # R: dıştan (0) içe (1) -> oyunda içe doğru açılır, uçlar çekirdekte incelir
    y.ekle(serit(pts, lambda u: 0.06 * (1 - 0.5 * u), yukari=Vector((0, 0, 1)), kama=0.3, B=k / 6, uv_boy=2.0))
y.kur("cek")

# ---------------------------------------------------------------- 6) iz (ayrı kök): iki kanat ucundan geriye (-Y) tirbuşon ince çizgi
y = Y2()
for k in range(2):
    a0 = k * math.pi
    pts = []
    for i in range(16):
        u = i / 15
        aa = a0 + u * 3.2
        r = 1.3 * (1 - 0.55 * u)
        pts.append(Vector((math.cos(aa) * r, -0.2 - 2.8 * u, math.sin(aa) * r * 0.5)))
    y.ekle(serit(pts, lambda u: 0.07 * (1 - 0.5 * u), yukari=lambda u: Vector((0, 1, 0)), kama=0.3, G=lambda v, u: 0.25, B=0.5 * k, uv_boy=2.5))
y.kur("iz")

# ---------------------------------------------------------------- 7) patlama küresi (r 1): yüzeyde dolaşan ince kesik yaylar, dolgu yok (geniş açık küre)
y = Y2()
random.seed(31)
for k in range(30):
    ax = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))).normalized()
    e1 = ax.orthogonal().normalized(); e2 = ax.cross(e1)
    a0 = random.uniform(0, math.tau); span = random.uniform(0.7, 1.4)
    lat = random.uniform(-0.35, 0.35)
    pts = []
    for i in range(9):
        a = a0 + span * i / 8
        p = (e1 * math.cos(a) + e2 * math.sin(a)) * math.cos(lat) + ax * math.sin(lat)
        pts.append(p.normalized())
    y.ekle(serit(pts, random.uniform(0.016, 0.03), yukari=lambda u, pts=pts: pts[min(8, int(u * 8))], kama=0.2, R=iki_uc, B=random.random(), uv_boy=1.2))
y.kur("kure")

# hızlı dolaşan kısa kesikler (küre yüzeyinin hemen dışında)
y = Y2()
for k in range(12):
    ax = Vector((random.uniform(-1, 1), random.uniform(-0.4, 0.4), random.uniform(-1, 1))).normalized()
    e1 = ax.orthogonal().normalized(); e2 = ax.cross(e1)
    a0 = random.uniform(0, math.tau)
    pts = [(e1 * math.cos(a0 + 0.5 * i / 5) + e2 * math.sin(a0 + 0.5 * i / 5)) * 1.04 for i in range(6)]
    y.ekle(serit(pts, 0.025, yukari=lambda u, pts=pts: pts[min(5, int(u * 5))], kama=0.2, R=iki_uc, G=lambda v, u: 1.0, B=random.random()))
y.kur("kesik")

# dip toz halkası (yerde, r 0.55 -> 1.0, ışınsal kısa çizgiler)
y = Y2()
for k in range(20):
    a = k * math.tau / 20 + random.uniform(-0.08, 0.08)
    pts = [Vector((math.cos(a + 0.15 * u) * (0.55 + 0.45 * u), math.sin(a + 0.15 * u) * (0.55 + 0.45 * u), 0.05)) for u in [i / 4 for i in range(5)]]
    y.ekle(serit(pts, lambda u: 0.035 * (1 - 0.4 * u), yukari=Vector((0, 0, 1)), kama=0.3, G=lambda v, u: 0.2, B=random.random()))
y.kur("toz_halka")

disa_aktar("fuuton_rasenshuriken")

# =================================================================== önizleme
if "--onizle" in sys.argv:
    akimlar = ("lif", "kanat", "cevre", "cek", "iz", "kure", "kesik", "toz_halka")
    ren = {n: ("akim", "fR") for n in akimlar}
    ren["cekirdek"] = ("kutle", CEK)
    malzeme_ver(ren)
    # sahne: atış 0..0.5 sn uçuş (26 m/sn), 0.5'te 12 m'de çarpma, patlama 0.5..1.9
    H = 1.6
    diskler = ("cekirdek", "lif", "kanat", "cevre")

    def durum(t):
        for n in akimlar + ("cekirdek",):
            bpy.data.objects[n].hide_render = True
            prm(n, zaman=t)
        if t < 0.5:
            yy = 1.0 + 26 * t * 0.85
            for n in diskler + ("iz",):
                ob = bpy.data.objects[n]; ob.hide_render = False
                ob.location = (0, yy, H)
                ob.rotation_euler = (0.5, 0, 0 if n == "iz" else 14.0 * t)
            prm("kanat", bosluk=0.08, akis=5.0); prm("lif", bosluk=0.3, akis=10.0); prm("cevre", bosluk=0.4, akis=8.0)
            prm("iz", yuru=min(2.0, t / 0.08 * 2), bosluk=0.45, akis=8.0)
        else:
            x = t - 0.5
            R = 6.0
            u = 1.0 - (1.0 - min(1.0, x / 0.15)) ** 3
            son = min(1.0, max(0.0, (x - 1.05) / 0.35))
            k = bpy.data.objects["kure"]; k.hide_render = False; k.location = (0, 12.0, H); k.scale = [R * max(0.05, u) * (1 - 0.4 * son)] * 3
            k.rotation_euler = (0.3, 0.0, x * 2.2)
            prm("kure", yuru=min(2.0, x / 0.08 * 2), sonum=son, bosluk=0.3, akis=6.0)
            k = bpy.data.objects["kesik"]; k.hide_render = False; k.location = (0, 12.0, H); k.scale = [R * max(0.05, u)] * 3
            k.rotation_euler = (0.2, x * 5.0, -x * 7.0)
            prm("kesik", yuru=min(2.0, max(0.0, (x - 0.05) / 0.05) * 2), sonum=min(1.0, max(0.0, (x - 0.9) / 0.3)), bosluk=0.1)
            c = bpy.data.objects["cekirdek"]; c.hide_render = x > 0.7; c.location = (0, 12.0, H); c.scale = [1.2 * (1 - min(1.0, x / 0.7))] * 3
            z = bpy.data.objects["toz_halka"]; z.hide_render = False; z.location = (0, 12.0, 0.02); z.scale = [R * (0.4 + 1.2 * min(1.0, x / 0.4))] * 3
            prm("toz_halka", yuru=min(2.0, max(0.0, (x - 0.08) / 0.1) * 2), sonum=min(1.0, max(0.0, (x - 0.5) / 0.5)), bosluk=0.2)

    A = [("on", (0.0, 30.0, 3.2), (0.0, 8.0, 1.6), None), ("yan", (24.0, 7.0, 3.0), (0.0, 8.0, 1.8), None),
         ("omuz", (0.65, -2.6, 2.05), (0.0, 10.0, 1.6), None), ("ust", (0.0, 7.0, 50.0), (0.0, 7.001, 0.0), 20.0)]
    for isik in ("gunduz", "gece"):
        cek_hepsi("fuuton_rasenshuriken", durum, 0.18, A, isik)
        cek_hepsi("fuuton_rasenshuriken_patlama", durum, 0.75, A[:2], isik)
    # yakın disk (kanat okunuyor mu)
    def yakin(t):
        durum(0.0)
        for n in diskler:
            ob = bpy.data.objects[n]; ob.location = (0, 2.0, 1.6); ob.rotation_euler = (0.5, 0, 0.3)
        bpy.data.objects["iz"].hide_render = True
    cek_hepsi("fuuton_rasenshuriken_disk", yakin, 0.0, [("yakin", (0.0, -1.2, 2.9), (0, 2.0, 1.6), None)], "gece")
    zn = [k * 6 / 60 for k in range(12)]
    zy = [0.44 + k * 3 / 240 for k in range(8)]
    serit_kareler("fuuton_rasenshuriken", durum, zn, A[1], "gunduz", "serit_normal")
    serit_kareler("fuuton_rasenshuriken", durum, zy, A[1], "gece", "serit_yavas25")
