# Bashōsen: Kaze no Maki v2 (Fūton rehberi kart 004, palet V): yelpazenin kenarından yürüyen dev hortum.
# Hortum (kök = taban merkezi, +Z yukarı, 16 m): alt sargılar (dar, hızlı) ve üst sargılar (geniş, yavaş) AYRI eğriler; ortada geniş
# görüş boşluğu, yalnız iki ince yükselen çizgi; içte iki sıkı akım (farklı hızda döner). Yelpaze akımı: yelpaze kenarından çıkan beş
# paralel akım öne gidip tabana sarılır (kök = atan). Taban parçaları: pahlı taş + yaprak (opak, kendi rengi), oyunda döner sonra teğetten savrulur.
# Çıkış: godot/data/fx_bashosen_kaze_no_maki.bin
import sys, os
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f01_10_yardim import *

basla(404)


def sargi(r0, r1, h0, h1, a0, tur, gen0, gen1, n=16, B=0.0):
    pts = sarmal_pts(r0, r1, h0, h1, a0, tur, n)
    # şerit normali yatay ışınsal: bant ekseni saran bir manşet gibi (yanlardan da görünür)
    return serit(pts, lambda u: gen0 + (gen1 - gen0) * u, yukari=lambda u, a0=a0, tur=tur: Vector((math.cos(a0 + u * tur * math.tau), math.sin(a0 + u * tur * math.tau), -0.25)),
                 kama=0.2, kivrim=0.15, G=lambda v, u: max(0.0, 1.0 - v * 1.4), B=B, uv_boy=3.0)


y = Y2()
for k in range(3):
    y.ekle(sargi(1.5, 3.3, 0.15 + k * 0.5, 5.2 + k * 0.4, k * math.tau / 3, 1.25, 0.45, 0.85, B=k / 3))
y.kur("alt")
y = Y2()
for k in range(3):
    y.ekle(sargi(4.3, 7.2, 9.2 + k * 0.6, 15.5 + k * 0.4, k * math.tau / 3 + 0.8, 0.75, 0.9, 1.4, B=0.2 + k / 3))
y.kur("ust")
y = Y2()
for k in range(2):
    pts = sarmal_pts(0.8, 1.9, 0.0, 14.0, k * math.pi, 3.2, 30)
    y.ekle(serit(pts, lambda u: 0.12 + 0.12 * u, yukari=lambda u, k=k: Vector((math.cos(k * math.pi + u * 3.2 * math.tau), math.sin(k * math.pi + u * 3.2 * math.tau), 0)),
                 kama=0.25, G=lambda v, u: 0.6, B=0.5 * k, uv_boy=5.0))
y.kur("ic")
y = Y2()
for k in range(2):
    pts = sarmal_pts(2.4, 5.6, 3.0, 13.0, k * math.pi + 0.5, 1.1, 18)
    y.ekle(serit(pts, 0.09, yukari=lambda u, k=k: Vector((math.cos(k * math.pi + 0.5 + u * 1.1 * math.tau), math.sin(k * math.pi + 0.5 + u * 1.1 * math.tau), 0)),
                 kama=0.3, R=iki_uc, G=lambda v, u: 0.3, B=0.3 + 0.4 * k, uv_boy=3.0))
y.kur("orta")

# yelpaze akımı: kök = atan (yelpaze kenarı ~ (0.6, 0.4, 1.3)); beş paralel akım 4 m öne, sonra tabana (0, 4, 0) sarılıp yükselir
y = Y2()
for k in range(5):
    lat = (k - 2) * 0.28
    pts = []
    for i in range(20):
        u = i / 19
        if u < 0.45:
            q = u / 0.45
            p = Vector((0.6 + lat * (1 - q * 0.4) + 0.4 * math.sin(q * 2), 0.4 + 3.2 * q, 1.3 + lat * 0.3 - 0.7 * q))
        else:
            q = (u - 0.45) / 0.55
            a = -math.pi / 2 + q * 1.6 * math.tau + lat
            r = 1.4 + 0.8 * q
            p = Vector((math.cos(a) * r, 4.0 + math.sin(a) * r, 0.6 + 5.5 * q * q))
        pts.append(p)
    pts = yumusat(pts, 26)
    y.ekle(serit(pts, lambda u: 0.14 * (1 - 0.4 * u), yukari=Vector((0, 0, 1)), kama=0.3, G=lambda v, u: max(0.0, 1.0 - v * 1.5), B=k / 5, uv_boy=4.0))
y.kur("yelpaze_akim")

# taban parçaları: iki taş (birkaç temiz pahlı düzlem) + yaprak
kaya("kaya0", 0.35, 11, bas=0.65, pah=0.18)
kaya("kaya1", 0.25, 12, bas=0.8, pah=0.22)
y = Y2()
pts = [Vector((0, -0.12 + 0.24 * i / 6, 0.02 * math.sin(i))) for i in range(7)]
y.ekle(serit(pts, lambda u: 0.1 * math.sin(math.pi * min(1.0, 0.1 + u * 0.9)) + 0.01, yukari=Vector((0, 0, 1)), kama=0.15, R=lambda u: 0.0, B=0.5))
y.kur("yaprak")

disa_aktar("bashosen_kaze_no_maki")

if "--onizle" in sys.argv:
    ren = {n: ("akim", "fV") for n in ("alt", "ust", "ic", "orta", "yelpaze_akim")}
    ren.update({"kaya0": ("duz", "8C8172"), "kaya1": ("duz", "7A7062"), "yaprak": ("duz", "6E9A3A")})
    malzeme_ver(ren)

    def durum(t):
        for n in ("alt", "ust", "ic", "orta"):
            ob = bpy.data.objects[n]
            ob.location = (0, 4.0 + 14.0 * t, 0)
            ob.rotation_euler = (math.radians(12), 0, {"alt": 3.2, "ust": 1.6, "ic": 6.0, "orta": 2.4}[n] * t)
            prm(n, zaman=t, yuru=min(2.0, t / 0.3 * 2), bosluk=0.3 if n != "ic" else 0.45, akis=4.0)
        prm("yelpaze_akim", zaman=t, yuru=min(2.0, t / 0.35 * 1.0), sonum=min(1.0, max(0, (t - 0.5) / 0.4)), bosluk=0.25, akis=7.0)
        for k, n in enumerate(("kaya0", "kaya1", "yaprak")):
            a = k * 2.1 + t * 4
            bpy.data.objects[n].location = (math.cos(a) * 2.2, 4.0 + 14.0 * t + math.sin(a) * 2.2, 0.8 + k * 0.9 + t)

    A = [("on", (0.0, 34.0, 6.0), (0.0, 6.0, 7.0), None), ("yan", (26.0, 6.0, 7.0), (0.0, 6.0, 7.0), None),
         ("omuz", (0.65, -3.0, 2.1), (0.0, 8.0, 5.0), None), ("ust", (0.0, 6.0, 60.0), (0.0, 6.001, 0.0), 22.0)]
    for isik in ("gunduz", "gece"):
        cek_hepsi("bashosen_kaze_no_maki", durum, 0.3, A, isik)
