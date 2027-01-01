# Kieru Rasengan v2 (Raiton rehberi kart 042): uçuş ortasında kaybolan sarmal küre. Palet F (yanılsama: soluk çift kontur).
# Parçalar: kure (sarmal bantlı kütle; bantlar ve çift kontur oyunda gölgelendiricide), lif (avuçta kesişen ince dönel lif halkası,
# oyunda üç eğik kopya), halka (temasta sıkışıp genişleyen döner hava halkası, 1.25 tur yassı sarmal), iz (kısa kavisli art iz),
# cekirdek (kürenin ortasındaki küçük sıkışık düğüm: yeniden belirirken merkezden açılır).
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r41_50_yardim import *

ID = "kieru_rasengan"
basla(42)

# --- kure: yassı olmayan, hafif loblu kütle (düz parlak küre değil: sarmal bantlar gölgelendiricide yüzeye oturur)
def kr(u):
    k = math.sin(math.pi * u) ** 0.85
    return (0.3 * k + 0.004, 0.3 * k + 0.004)
ky = [Vector((0, -0.3 + 0.6 * i / 13, 0)) for i in range(14)]
k = boru(ky, kr, m=18, g=0.5, b=0.5)
for i, v in enumerate(k.V):
    a = math.atan2(v.z, v.x)
    k.V[i] = v * (1.0 + 0.05 * math.sin(a * 3 + v.y * 9))
k.kur("kure")

# --- cekirdek: içte sıkışık düğüm
def cr(u):
    kk = math.sin(math.pi * u) ** 0.8
    return (0.12 * kk + 0.003, 0.12 * kk + 0.003)
c = boru([Vector((0, -0.12 + 0.24 * i / 9, 0)) for i in range(10)], cr, m=12, g=1.0, b=0.8)
c.kur("cekirdek")

# --- lif: ince dönel lif halkası (r 0.34), birkaç küçük kırıkla (düz çember değil)
pts = []
for i in range(41):
    a = i / 40 * math.tau
    r = 0.34 * (1.0 + 0.05 * math.sin(a * 5 + 1.0))
    pts.append(Vector((math.cos(a) * r, math.sin(a) * r, 0.025 * math.sin(a * 3))))
lf = kanal(pts, 0.035, 0.035, g=0.7, b=0.3)
lf.kur("lif", sert=True)

# --- halka: yassı sarmal (1.25 tur, r 0.25 → 1.0), uca doğru incelir; yatayda (XY), dikey kesitiyle yandan da okunur
pts = []
for i in range(46):
    u = i / 45
    a = u * 1.25 * math.tau
    r = 0.25 + 0.75 * u
    pts.append(Vector((math.cos(a) * r, math.sin(a) * r, 0.04 * math.sin(u * 7))))
hl = kanal(pts, 0.2, 0.03, g=1.0, b=0.5, a0=1.0, a1=0.3)
hl.ekle(kanal([p * 0.82 + Vector((0, 0, 0.05)) for p in pts[6:]], 0.08, 0.015, g=0.3, b=0.2, a0=0.7, a1=0.2))
hl.kur("halka", sert=True)

# --- iz: kısa kavisli art iz (kökten uca incelen), ileri +Y
pts = egri((0, 0, 0), (0.06, -0.25, 0.04), (0.0, -0.55, 0.1), (-0.08, -0.8, 0.06), n=10)
iz = kanal(pts, 0.07, 0.01, g=0.4, b=0.3, a0=1.0, a1=0.2)
iz.kur("iz", sert=True)

disa_aktar(ID)

if "--onizle" in sys.argv:
    import bpy
    so = bpy.data.objects
    ren = {"kure": ("F", "canli"), "cekirdek": ("F", "kanal"), "lif": ("F", "kanal"), "halka": ("F", "kanal"), "iz": ("F", "kanal")}
    so["halka"].location = (2.2, 0, 0)
    so["iz"].location = (0, -0.4, 0)
    so["cekirdek"].location = (-1.0, 0, 0)
    for k_, rot in enumerate([(30, 0, 0), (-40, 50, 0), (70, -30, 20)]):
        if k_ == 0:
            so["lif"].location = (-2.0, 0, 0); so["lif"].rotation_euler = [math.radians(x) for x in rot]
            continue
        o2 = so["lif"].copy(); o2.data = so["lif"].data; bpy.context.scene.collection.objects.link(o2)
        o2.location = (-2.0, 0, 0); o2.rotation_euler = [math.radians(x) for x in rot]
        ren[o2.name] = ("F", "kanal")
    onizle(ID, ren, [("on", (0, -8, 1.5), (0, 0, 0), 6.0), ("ust", (0, 0, 8), (0, 0, 0), 6.0)])
