# Kamaitachi no Jutsu v2 (Fūton rehberi kart 009, palet B): yelpaze genişliğinden doğan TEK kesici yay.
# Yay iki yarım (yay_R, yay_L): R ortadan (0) uçlara (1) — oyunda önce orta açılır, uçlar savuruş yönüne göre geriden gelir (asimetrik:
# sol uç daha geride). Birim boyda: yarı genişlik 1, orta önde; oyunda mesafeyle genişler. Kesit: ince dikey kama, keskin açık ön kenar,
# arkasında ince paralel ikinci çizgi (aynı yayın kenarı). Sönüşte iki yarım iki yana yırtılır. Yerde: kısa tarak izi şeritleri (iz).
# Çıkış: godot/data/fx_kamaitachi_no_jutsu.bin ; --onizle: ön / yan / omuz / üst, gündüz + gece, normal ve %25 hız şeridi
import sys, os
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f01_10_yardim import *

basla(909)

for yan, ad, geri in ((1, "yay_R", 0.32), (-1, "yay_L", 0.55)):
    y = Y2()
    for j, (ofs, gen, g) in enumerate(((0.0, 0.11, 1.0), (-0.09, 0.035, 0.25))):
        pts = []
        for i in range(12):
            u = i / 11
            x = yan * u
            yy = -geri * u ** 1.8 + ofs * (1 - 0.3 * u)
            pts.append(Vector((x, yy, 0.03 * math.sin(u * 3) * yan)))
        # dikey kama: şerit düzlemi yatay değil dik (yukarı-aşağı genişlik), normal ileri (+Y)
        y.ekle(serit(pts, lambda u, gen=gen: gen * (1.0 - 0.8 * u ** 1.5) + 0.004, yukari=Vector((0, 1, 0)), kama=0.35,
                     G=(lambda v, u, g=g: g * max(0.0, 1.0 - v * 1.2)), B=0.3 * j + (0.5 if yan < 0 else 0.0), uv_boy=1.5))
    y.kur(ad)

# yer izi: yay altında kısa, paralel tarak şeritleri (yerde yatay), birim boy
y = Y2()
for k in range(6):
    x = -0.85 + k * 0.34 + random.uniform(-0.08, 0.08)
    y0 = random.uniform(-0.7, -0.2); L_ = random.uniform(0.5, 1.1); kay = random.uniform(-0.12, 0.12)
    pts = [Vector((x + kay * i / 6, y0 + L_ * i / 6, 0.02)) for i in range(7)]
    y.ekle(serit(pts, 0.04, yukari=Vector((0, 0, 1)), kama=0.2, R=iki_uc, G=lambda v, u: 0.2, B=random.random(), uv_boy=1.5))
y.kur("iz")

disa_aktar("kamaitachi_no_jutsu")

if "--onizle" in sys.argv:
    malzeme_ver({n: ("akim", "fB") for n in ("yay_R", "yay_L", "iz")})
    T = 0.5     # yayın 24 m'ye varış süresi (oyunla aynı)

    def durum(t):
        u = min(1.0, max(0.0, (t - 0.0) / T))
        e = 1.0 - (1.0 - u) ** 2
        dist = 2.0 + 22.0 * e
        w = 1.0 * dist * 0.577 * 0.9
        yir = min(1.0, max(0.0, (t - 0.42) / 0.18))
        for n, s in (("yay_R", 1), ("yay_L", -1)):
            ob = bpy.data.objects[n]
            ob.location = (s * yir * 0.6, dist, 1.2)
            ob.scale = (w, 1.2 + dist * 0.12, 6.0)
            ob.rotation_euler = (0, 0, -s * yir * 0.35)
            prm(n, zaman=t, yuru=min(2.0, t / 0.12 * 1.02), sonum=min(1.0, max(0.0, (t - 0.45) / 0.2)), bosluk=0.08, akis=6.0)
        ob = bpy.data.objects["iz"]; ob.location = (0, max(1.5, dist - 3.0), 0.0); ob.scale = (w * 0.8, 3.0, 1.0)
        prm("iz", zaman=t, yuru=min(2.0, t / 0.15 * 2), sonum=min(1.0, max(0.0, (t - 0.4) / 0.4)), bosluk=0.3)

    A = standart_acilar(24.0, 1.2, 26.0)
    for isik in ("gunduz", "gece"):
        cek_hepsi("kamaitachi_no_jutsu", durum, 0.2, A, isik)
    zn = [k * 6 / 60 for k in range(8)]
    zy = [0.36 + k * 3 / 240 for k in range(8)]
    serit_kareler("kamaitachi_no_jutsu", durum, zn, A[3], "gunduz", "serit_normal")
    serit_kareler("kamaitachi_no_jutsu", durum, zy, A[2], "gece", "serit_yavas25")
