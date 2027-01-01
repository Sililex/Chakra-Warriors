# Enton: Kagutsuchi v2 (Katon rehberi kart 10): yoğrularak kılıç ve mızrak biçimi alan kara alev (palet B).
# Parçalar (hareketli gövde / iz / temas ayrı):
#   kutle  : omuz yanında toplanan siyah kütle, ince mor yarıklar (hazırlık)
#   mizrak : tabandan uca sıkıştırılmış mızrak; kesici yüz düz, sırt dumanlı ve çentikli, kökte kara alev kuyruğu
#   kanca  : uç temas edince iki yana açılan kancalar
#   diken  : bariyer dikeni (kökü kalın, sırtı çentikli, ucu kıvrık)
#   taban  : bariyerin yay biçimli kara alev tabanı (3 m)
#   doku "yanik": dar, yarık biçimli yanık
# Eksen: Blender +Y = uç yönü (Godot -Z).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(10)

# ---------------------------------------------------------------- 1) kütle: basık, düzensiz kara kütle + yüzeyinde ince yarıklar
k = kutle("kutle", 0.35, -0.35, 0.36, 0.2, loblar=5, kivrim=9, lob_guc=0.3, kiv_guc=0.1, gurultu=0.14, basik=0.8, evre=0.2, m=14, n=10)
for i in range(5):   # yarıklar: yüzeye yatık, ince, açık mor (B paletinin en açığı)
    a = i / 5 * math.tau + random.uniform(-0.3, 0.3)
    p0 = Vector((math.cos(a) * 0.3, random.uniform(-0.2, 0.2), math.sin(a) * 0.28))
    yon = Vector((-math.sin(a), random.uniform(-0.3, 0.3), math.cos(a)))
    yol = [p0 + yon * 0.07 * j + Vector((math.cos(a), 0, math.sin(a))) * 0.025 * math.sin(j) for j in range(6)]
    k.ekle(tup(yol, lambda u: (0.035 * math.sin(u * math.pi) + 0.004, 0.012), m=4, bas=1.0, ton=1.0))
for i in range(4):   # dumanlı uçlar: yukarı kıvrılan kara diller
    a = random.uniform(0, math.tau)
    yol = egri(Vector((math.cos(a) * 0.25, random.uniform(-0.2, 0.2), 0.2)), Vector((math.cos(a) * 0.4, 0, 1)).normalized(), random.uniform(0.35, 0.6), -0.6, n=6, dalga=0.3, evre=random.random())
    k.ekle(tup(yol, lambda u: (0.1 * (1 - u) + 0.005, 0.07 * (1 - u) + 0.005), m=5, bas=1.0, ton=0.15))
k.kur("kutle")

# ---------------------------------------------------------------- 2) mızrak: 3.2 m; yassı bıçak (kesici yüz düz), sırtta çentikler
m = Yap()
L = 3.2
# bıçak: düz kesit; genişlik yatay (X), kalınlık ince; uçta keskin sivrilik
yol = [Vector((0, -L * 0.5 + L * i / 13, 0)) for i in range(14)]
def bicak(u):
    gen = 0.05 + 0.2 * math.sin(min(1.0, u * 1.25) * math.pi * 0.5) * (1 - u) ** 0.6
    return (0.035 + 0.02 * (1 - u), gen)
m.ekle(tup(yol, bicak, m=6, bas=1.0, ton=0.32, evre=0.1))
# kesici ağız: bıçağın iki kenarında ince açık çizgi (sert kenar okunsun)
for sx in (-1, 1):
    ag = [Vector((sx * (0.05 + 0.2 * math.sin(min(1.0, (i / 11) * 1.25) * math.pi * 0.5) * (1 - i / 11) ** 0.6), -L * 0.5 + L * i / 11, 0)) for i in range(12)]
    m.ekle(tup(ag[1:], lambda u: (0.012, 0.012), m=3, bas=1.0, ton=0.95, kapa_bas=False))
# sırt (üst, +Z): çentikli dumanlı diller, geriye (-Y) yatık
for i in range(8):
    u0 = 0.08 + i * 0.1
    y0 = -L * 0.5 + L * u0
    boy = random.uniform(0.18, 0.38) * (1.1 - u0)
    yol = egri(Vector((random.uniform(-0.03, 0.03), y0, 0.03)), Vector((0, -0.5, 1)).normalized(), boy, 1.2, n=5, dalga=0.2, evre=random.random())
    m.ekle(tup(yol, lambda u: (0.06 * (1 - u) + 0.004, 0.025 * (1 - u) + 0.004), m=4, bas=1.0, ton=0.12))
# kök: mızrağın arkasında savrulan kara alev kuyruğu
for i in range(3):
    ev = random.random()
    yol = [Vector((0.06 * math.sin(j * 0.9 + ev * 6) * j / 7, -L * 0.5 - 0.9 * j / 7, 0.05 * math.cos(j * 1.1 + ev * 5) * j / 7)) for j in range(8)]
    m.ekle(tup(yol, lambda u: (0.09 * (1 - u) + 0.005, 0.05 * (1 - u) + 0.005), m=4, bas=1.0, ton=0.1, evre=ev, dondur=1.5))
m.kur("mizrak")

# ---------------------------------------------------------------- 3) kancalar: uçtan iki yana açılıp geriye kıvrılır
h = Yap()
for sx in (-1, 1):
    pts = []
    for i in range(9):
        u = i / 8
        a = u * math.pi * 0.75
        pts.append(Vector((sx * 0.55 * math.sin(a), 0.1 - 0.5 * (1 - math.cos(a)) * 0.9, 0.04 * math.sin(u * 5))))
    h.ekle(tup(pts, lambda u: (0.03 * (1 - u) + 0.004, 0.09 * (1 - u) ** 0.7 + 0.006), m=5, bas=1.0, ton=0.35))
h.ekle(tup([Vector((0, -0.05 + 0.04 * i, 0)) for i in range(5)], lambda u: (0.06, 0.06), m=5, bas=1.0, ton=0.7))
h.kur("kanca")

# ---------------------------------------------------------------- 4) diken (1 m, +Y boyunca; Godot'ta yön verilir)
d = Yap()
pts = [Vector((0.06 * math.sin(i * 0.5), i / 9, 0.12 * (i / 9) ** 2)) for i in range(10)]
d.ekle(tup(pts, lambda u: (0.11 * (1 - u) ** 0.8 + 0.004, 0.06 * (1 - u) ** 0.8 + 0.004), m=6, bas=1.0, ton=0.25))
for i in range(3):   # sırtta çentik
    o = pts[2 + i * 2]
    yol = egri(o, Vector((0, -0.6, 1)).normalized(), 0.18, 0.8, n=4, evre=random.random())
    d.ekle(tup(yol, lambda u: (0.03 * (1 - u) + 0.003, 0.02 * (1 - u) + 0.003), m=4, bas=1.0, ton=0.1, kapa_bas=False))
d.kur("diken")

# ---------------------------------------------------------------- 5) bariyer tabanı: 3 m yay, kara diller yükselir (+Z), önü -Y'den +Y'ye bakar
t = Yap()
for i in range(13):
    a = -1.15 + 2.3 * i / 12
    x0, y0 = math.sin(a) * 1.5, math.cos(a) * 0.5 - 0.5
    ev = random.random()
    boy = random.uniform(0.9, 1.7) * (1.0 - 0.3 * abs(a) / 1.15)
    pts = [Vector((x0 + 0.12 * math.sin(j * 0.8 + ev * 6) * j / 7, y0 + 0.15 * math.sin(j + ev) * j / 7, boy * j / 7)) for j in range(8)]
    t.ekle(tup(pts, lambda u: (0.28 * (1 - u) ** 0.8 + 0.01, 0.16 * (1 - u) ** 0.8 + 0.01), m=6, bas=1.0, ton=0.2 + 0.1 * (i % 2), evre=ev))
cevre = [Vector((math.sin(-1.2 + 2.4 * i / 15) * 1.5, math.cos(-1.2 + 2.4 * i / 15) * 0.5 - 0.5, 0.12)) for i in range(16)]
t.ekle(tup(cevre, lambda u: (0.22, 0.3), m=6, bas=1.0, ton=0.3))
t.kur("taban")

# ---------------------------------------------------------------- dar yanık izi (yarık biçimli, kenarı kesik)
S = 128
px = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S * 2 - 1
        gen = 0.22 * (1 - abs(z)) ** 0.7 + 0.04 * noise.noise(Vector((z * 6, 0.3, 1.1)))
        i = (yy_ * S + xx) * 4
        if abs(x) < gen and abs(z) < 0.95:
            k2 = abs(x) / max(0.01, gen)
            ton = 0.03 if k2 < 0.5 else 0.08
            px[i:i + 4] = [ton * 1.1, ton * 0.8, ton * 1.2, 0.92 if k2 < 0.7 else 0.6]
disa_aktar("enton_kagutsuchi", {"yanik": (S, px)})
if "--onizle" in sys.argv:
    def _kam(*a):   # önizleme kamerası: dik eksen yukarı (kitin varsayılanı bazı açılarda ters çeviriyor)
        cam = bpy.context.scene.camera
        f = cam.rotation_euler.to_matrix() @ Vector((0, 0, -1))
        cam.rotation_euler = f.to_track_quat('-Z', 'Y').to_euler()
    bpy.app.handlers.render_pre.append(_kam)
    bpy.app.handlers.render_pre.append(lambda *a: setattr(bpy.context.scene.world, "color", (0.62, 0.6, 0.58)))   # kara alev açık zeminde okunsun
    onizle("enton_kagutsuchi", "B", yerlesim={"kutle": (-2.5, 0, 0.5), "kanca": (2.2, 1.5, 0), "diken": (2.2, -1.0, 0), "taban": (0, -4, 0)},
           acilar=[("ust", (0, -1, 12), (0, -1, 0), 9.0), ("capraz", (5, 4, 3), (0, -1, 0.4), 8.0)])
