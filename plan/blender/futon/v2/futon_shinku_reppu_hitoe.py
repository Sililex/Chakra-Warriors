# Fūton: Shinkū Reppū: Hitoe v2 (Fūton rehberi kart 021, palet H): geri sıçrayıştan vakum küresi + üç dikey vakum hilali.
# Küre: dolgu yok; önünde çapraz iki kalın basınç yayı, çevresinde ters dönen kesik halka parçaları, arkasında akım çizgileri.
# Çarpma: önce içe çöken kıvrımlar (emiş), sonra yassı basınç çanağı. Dalga: dikey ince hilal + arkasında dar yelpaze çizgileri.
# Sıçrayış: ayak altından geri savrulan alçak akım yayları. Çıkış: godot/data/fx_futon_shinku_reppu_hitoe.bin
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from v2_kit import basla, disa_aktar, Yap
from f21_30_yardim import *

basla(21)
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))

# 1) kesik halka parçaları (yatay düzlemde, Godot'ta ±28° eğik, ters yönde döner): her halka 3 yay, aralarında boşluk
for h in range(2):
    y = Yap()
    for k in range(3):
        a0 = k * math.tau / 3 + h * 0.5
        pts = yay((0, 0, 0), 0.78 - 0.06 * h, a0, a0 + math.radians(95), 18, "z", lambda u: 0.04 * math.sin(u * math.pi * 2))
        y.ekle(serit(pts, lambda u: 0.13 * math.sin(math.pi * u) ** 0.6 + 0.01, yan=lambda i, u, t: Z, r=lambda u: abs(2 * u - 1),
                     g=0.75 if h == 0 else 0.35, kama=0.25, uv_boy=1.5))
    y.kur("halka%d" % h)

# 2) önde çapraz iki kalın basınç yayı (merceğin kenarı): ortası kalın, uçları incelir, gövdeyi önden sarar
y = Yap()
for k, ek in enumerate(("z", "x")):
    if ek == "z":
        pts = [Vector((math.sin(a) * 0.86, math.cos(a) * 0.86 - 0.05, 0)) for a in [math.radians(-80 + 160 * i / 19) for i in range(20)]]
        yn = lambda i, u, t: Z
    else:
        pts = [Vector((0, math.cos(a) * 0.86 - 0.05, math.sin(a) * 0.86)) for a in [math.radians(-80 + 160 * i / 19) for i in range(20)]]
        yn = lambda i, u, t: X
    y.ekle(serit(pts, lambda u: 0.34 * math.sin(math.pi * u) ** 0.8 + 0.02, yan=yn, r=lambda u: abs(2 * u - 1) * 0.9, g=1.0, kama=0.3, b=0.1 * k))
y.kur("on_yay")

# 3) arkada akım çizgileri: küre yüzeyinden geriye uzayan, hafif burulan 5 ince şerit
y = Yap()
for k in range(5):
    a = k / 5 * math.tau + 0.3
    pts = []
    for i in range(16):
        u = i / 15
        rr = 0.7 * (1 - 0.55 * u)
        aa = a + u * 1.2
        pts.append(Vector((math.cos(aa) * rr, 0.2 - u * 2.6, math.sin(aa) * rr * 0.9)))
    y.ekle(serit(pts, lambda u: 0.11 * (1 - u) ** 0.5 + 0.015, r=lambda u: u, g=0.3, kama=0.15, uv_boy=2.0))
y.kur("kuyruk")

# 4) çarpma çanağı: merkezden dışa açılan yassı kıvrımlar (Godot'ta +Z yüzey normali → yerde yatay halka)
y = Yap()
for k in range(9):
    a = k / 9 * math.tau + random.uniform(-0.15, 0.15)
    boy = random.uniform(1.3, 1.8)
    pts = []
    for i in range(12):
        u = i / 11
        aa = a + 0.35 * u
        pts.append(Vector((math.cos(aa) * (0.25 + boy * u), math.sin(aa) * (0.25 + boy * u), 0.5 * u * u)))
    y.ekle(serit(pts, lambda u: 0.42 * (1 - u) ** 0.7 + 0.02, yan=lambda i, u, t: Z, r=lambda u: u, g=0.8, kama=0.2))
y.kur("canak")

# 5) emiş: merkeze daralan kıvrımlar (uç = merkez: R 1'de merkezde)
y = Yap()
for k in range(8):
    w = Vector((math.cos(k * 2.4) * 1.0, math.sin(k * 2.4) * 1.0, random.uniform(-0.6, 0.9))).normalized()
    s = w.cross(Z if abs(w.z) < 0.9 else X).normalized()
    pts = [w * (2.0 - 1.85 * (i / 13)) + s * 0.45 * math.sin(i / 13 * math.pi) for i in range(14)]
    y.ekle(serit(pts, lambda u: 0.13 * (1 - u) ** 0.4 + 0.01, r=lambda u: u, g=0.55, kama=0.15))
y.kur("ice")

# 6) dikey vakum hilali: önü dışbükey, iki uç geriye akar; kesit ileri-geri (ince bıçak düzlemi YZ)
pts = [Vector((0.0, 1.45 * math.cos(a) - 1.45, 1.45 * math.sin(a))) for a in [math.radians(-58 + 116 * i / 23) for i in range(24)]]
hil = serit(pts, lambda u: 0.42 * math.sin(math.pi * u) ** 0.7 + 0.015, yan=lambda i, u, t: Y, r=lambda u: abs(2 * u - 1), g=1.0, kama=0.12)
# kenarda ince ikinci ağız (hilalin arkasında, daha kısa, koyu)
pts2 = [Vector((0.0, 1.2 * math.cos(a) - 1.62, 1.2 * math.sin(a))) for a in [math.radians(-45 + 90 * i / 17) for i in range(18)]]
hil.ekle(serit(pts2, lambda u: 0.16 * math.sin(math.pi * u) ** 0.7 + 0.01, yan=lambda i, u, t: Y, r=lambda u: abs(2 * u - 1), g=0.2, kama=0.1))
hil.kur("hilal")

# 7) hilalin ardında dar yelpaze çizgileri (dikey düzlemde açılır)
y = Yap()
for k in range(5):
    zz = (k - 2) * 0.42
    pts = [Vector((0.03 * math.sin(i), -0.35 - 3.2 * (i / 11), zz * (1 + 0.25 * i / 11))) for i in range(12)]
    y.ekle(serit(pts, lambda u: 0.07 * (1 - u) ** 0.6 + 0.01, yan=lambda i, u, t: Y.cross(X) if False else Z, r=lambda u: u, g=0.4, kama=0.1, uv_boy=2.0))
y.kur("yelpaze")

# 8) sıçrayış: ayaklardan geriye (-Y) kalkıp inen alçak akım yayları
y = Yap()
for k in range(3):
    x0 = (k - 1) * 0.35
    pts = [Vector((x0 * (1 + u * 0.8), -2.4 * u, 0.2 + math.sin(u * math.pi) * 0.6)) for u in [i / 13 for i in range(14)]]
    y.ekle(serit(pts, lambda u: 0.2 * (1 - u) ** 0.5 + 0.02, r=lambda u: u, g=0.5, kama=0.2, uv_boy=1.5))
y.kur("tekme")

disa_aktar("futon_shinku_reppu_hitoe")
if "--onizle" in sys.argv:
    onizle_f("futon_shinku_reppu_hitoe", "fH",
             yerlesim={"halka0": (0, 0, 0), "halka1": (0, 0, 0), "on_yay": (0, 0, 0), "kuyruk": (0, 0, 0), "canak": (5, 0, 0), "ice": (5, -5, 0),
                       "hilal": (-4, 0, 0), "yelpaze": (-4, 0, 0), "tekme": (0, -5, 0)},
             acilar=[("ust", (0, -1, 14), (0, -1.01, 0), 14.0), ("yan", (14, -1, 1), (0, -1, 1), 10.0), ("capraz", (8, 8, 6), (0, -1, 0), 12.0)],
             renkler={"hilal": "fB", "yelpaze": "fB"})
