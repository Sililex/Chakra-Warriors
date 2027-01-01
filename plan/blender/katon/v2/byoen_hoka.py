# Byōen Hōka v2 (Katon rehberi kart 12): iki yana kulak gibi sivrilen kobalt ateş başı (palet M).
# Parçalar: bas (lacivert loblar + iki kulak sivrisi), cekirdek (lobların arasından görünen turkuaz çekirdek),
#           kuyruk (ikiye ayrılan kuyruk), yelpaze (temasta açılan mavi yelpaze), iz (alt kenarda kısa camgöbeği iz),
#           kivilcim (hazırlıkta yanaktan taşan kısa kıvılcım dili), doku "yanik".
# Ölçü: baş yarıçapı 1 (Godot'ta R ile ölçeklenir). Eksen: Blender +Y = uçuş yönü (Godot -Z).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(12)

# ---------------------------------------------------------------- 1) baş: önü basık, arkaya loblara ayrılan lacivert kütle + iki kulak
b = kutle("bas", 1.0, -1.5, 1.0, 0.3, loblar=6, kivrim=7, lob_guc=0.5, kiv_guc=0.14, gurultu=0.12, basik=0.5, evre=0.33, m=20, n=14)
for sx in (-1, 1):   # kulak: tepeden iki yana ve geriye sivrilen, yassı üçgen alev
    pts = []
    for i in range(9):
        u = i / 8
        pts.append(Vector((sx * (0.55 + 0.75 * u), 0.15 - 0.9 * u ** 1.3, 0.6 + 0.85 * u - 0.15 * u * u)))
    b.ekle(tup(pts, lambda u: (0.42 * (1 - u) ** 0.9 + 0.01, 0.12 * (1 - u) + 0.01), m=6, bas=1.0, ton=0.38))
    # kulağın içinde açık turkuaz damar
    b.ekle(tup([p + Vector((0, 0.06, -0.02)) for p in pts[1:7]], lambda u: (0.16 * (1 - u) + 0.01, 0.04), m=4, bas=1.0, ton=1.0, kapa_bas=False))
for i in range(6):   # yanlarda geriye sivrilen kısa diller (bıyık gibi)
    a = (i % 3 - 1) * 0.5 + (0 if i < 3 else math.pi)
    p0 = Vector((math.cos(a) * 0.85, -0.2, math.sin(a) * 0.5 - 0.2))
    yol = egri(p0, Vector((math.cos(a), -0.3, math.sin(a) * 0.5)).normalized(), random.uniform(0.6, 0.9), 2.0, n=6, dalga=0.2, evre=random.random())
    b.ekle(tup(yol, lambda u: (0.14 * (1 - u) + 0.006, 0.07 * (1 - u) + 0.006), m=5, bas=1.0, ton=0.32))
b.kur("bas")

# ---------------------------------------------------------------- 2) çekirdek: lobların arasından görünen turkuaz, beyaz değil
kutle("cekirdek", 0.96, -1.0, 0.9, 1.0, loblar=4, kivrim=5, lob_guc=0.12, kiv_guc=0.05, gurultu=0.08, evre=0.1, m=14, n=9).kur("cekirdek")

# ---------------------------------------------------------------- 3) kuyruk: kökte tek, sonra ikiye ayrılır (kedinin iki kuyruğu)
k = Yap()
kok = [Vector((0, -1.2 - 0.9 * i / 5, 0.1 * math.sin(i))) for i in range(6)]
k.ekle(tup(kok, lambda u: (0.75 * (1 - 0.4 * u), 0.55 * (1 - 0.4 * u)), m=8, bas=1.0, ton=0.4, kapa_bas=False))
for sx in (-1, 1):
    ev = random.random()
    pts = []
    for i in range(11):
        u = i / 10
        pts.append(kok[-1] + Vector((sx * (0.2 + 1.3 * u ** 0.9) + 0.3 * math.sin(u * 5 + ev * 6) * u, -4.2 * u, 0.5 * math.sin(u * 3.5 + sx) * u)))
    k.ekle(tup(pts, lambda u: (0.5 * (1 - u) ** 0.9 + 0.01, 0.32 * (1 - u) ** 0.9 + 0.01), m=7, bas=1.0, ton=0.32, evre=ev, dondur=1.2))
    for j in range(2):   # kuyruktan kopan kısa diller
        o = pts[3 + j * 3]
        yol = egri(o, Vector((sx * 0.6, -0.6, 0.5)).normalized(), 0.7, 1.4, n=5, evre=random.random())
        k.ekle(tup(yol, lambda u: (0.16 * (1 - u) + 0.006, 0.1 * (1 - u) + 0.006), m=5, bas=1.0, ton=0.36, kapa_bas=False))
k.kur("kuyruk")

# ---------------------------------------------------------------- 4) temas yelpazesi: çarpma düzleminde (XZ) yukarı açılan 9 yassı dil
y = Yap()
for i in range(9):
    a = -1.35 + 2.7 * i / 8
    ev = random.random()
    boy = random.uniform(1.6, 2.4) * (1.0 - 0.25 * abs(a) / 1.35)
    pts = []
    for j in range(9):
        u = j / 8
        r = boy * u
        pts.append(Vector((math.sin(a) * r + 0.12 * math.sin(u * 5 + ev * 6) * u, -0.4 * u * u, math.cos(a) * r * 0.85 + 0.15)))
    y.ekle(tup(pts, lambda u: (0.38 * (1 - u) ** 0.8 + 0.01, 0.1 * (1 - u) + 0.01), m=6, bas=1.0, ton=0.55 if i % 2 else 0.4, evre=ev))
y.ekle(kutle("_", 0.4, -0.4, 0.5, 0.9, loblar=5, kivrim=6, lob_guc=0.2, gurultu=0.1, m=12, n=8))
y.kur("yelpaze")

# ---------------------------------------------------------------- 5) alt kenar izi: kısa, alçak camgöbeği alev şeridi
z = Yap()
yol = [Vector((-1.4 + 2.8 * i / 13, 0.08 * math.sin(i * 1.3), 0.06)) for i in range(14)]
z.ekle(tup(yol, lambda u: (0.12, 0.2 * math.sin(u * math.pi) + 0.03), m=5, bas=1.0, ton=0.75))
for i in range(7):
    x0 = -1.2 + 2.4 * i / 6
    yol = [Vector((x0 + 0.04 * math.sin(j), 0.03 * j, 0.06 + (0.35 - 0.2 * abs(x0) / 1.2) * j / 5)) for j in range(6)]
    z.ekle(tup(yol, lambda u: (0.1 * (1 - u) + 0.005, 0.05 * (1 - u) + 0.005), m=4, bas=1.0, ton=0.85))
z.kur("iz")

# ---------------------------------------------------------------- 6) yanak kıvılcımı (hazırlık): kısa, kıvrık
yol = egri(Vector((0, 0, 0)), Vector((0.6, 0.3, 0.7)).normalized(), 0.35, 0.8, n=6, dalga=0.3, evre=0.4)
tup(yol, lambda u: (0.05 * (1 - u) + 0.004, 0.03 * (1 - u) + 0.004), m=5, bas=1.0, ton=0.9).kur("kivilcim")

# temizlik: kutle("_") yardımcı nesnesi yalnız yelpazeye eklendi, sahnede yok (kur çağrılmadı)
S = 128
px = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; zz = yy_ / S * 2 - 1
        r = math.hypot(x, zz); a = math.atan2(zz, x)
        sinir = 0.7 + 0.15 * noise.noise(Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, 0.6))) + 0.06 * math.sin(a * 6)
        i = (yy_ * S + xx) * 4
        if r < sinir:
            k2 = r / sinir
            px[i:i + 4] = ([0.03, 0.035, 0.07, 0.9] if k2 < 0.6 else [0.06, 0.08, 0.14, 0.75])
disa_aktar("byoen_hoka", {"yanik": (S, px)})
if "--onizle" in sys.argv:
    def _kam(*a):   # önizleme kamerası: dik eksen yukarı (kitin varsayılanı bazı açılarda ters çeviriyor)
        cam = bpy.context.scene.camera
        f = cam.rotation_euler.to_matrix() @ Vector((0, 0, -1))
        cam.rotation_euler = f.to_track_quat('-Z', 'Y').to_euler()
    bpy.app.handlers.render_pre.append(_kam)
    onizle("byoen_hoka", "M", yerlesim={"yelpaze": (5, 0, 0), "iz": (5, -3, 0), "kivilcim": (-3, 0, 0)},
           acilar=[("ust", (1, -2, 16), (1, -2, 0), 13.0), ("capraz", (-5, 5, 3), (0, -1.5, 0.3), 9.0), ("on", (0, 12, 1), (0, 0, 0.6), 6.0)])
