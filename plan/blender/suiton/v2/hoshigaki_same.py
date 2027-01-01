# Suiton: Gōshokuzame v2 (Suiton rehberi kart 004): farklı derinliklerde avlanan küçük köpekbalığı sürüsü.
# Tek avcıdan (kart 001) ayrı silüet: ince uzun gövde, alçak kavisli orak sırt yüzgeci, eşit loplu hilal kuyruk, sivri dar burun, kapalı ağız.
# Parçalar: balik (gövde + yüzgeçler; A: burundan çözülür, sırt yüzgeci en son), yuzgec (hazırlıkta sudan çıkan tek sırt yüzgeci),
#   iz (dünyada kalan köpük hilali), isir (temas: burun önünde kapanan küçük taç), islak dokusu.
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import basla, disa_aktar
from s001_yardim import *
import bpy
from mathutils import Vector, noise

basla(44)
BURUN, KOK_Y = 0.95, -0.6
UZ = BURUN - KOK_Y


def bolum(y):
    return (BURUN - y) / UZ


def kesit(u):
    r = 0.2 * (u / 0.38) ** 0.75 if u < 0.38 else 0.2 * (1 - 0.82 * ((u - 0.38) / 0.62) ** 1.3)
    on = max(0.0, 1 - u / 0.2)
    return r * (1.0 - 0.15 * on), r * (1.05 - 0.2 * on), 0.02 * on


hk = []
for i in range(23):
    u = (i / 22) ** 1.1
    y = BURUN - u * UZ
    wx, hz, zc = kesit(u)
    hk.append([Vector((wx * math.cos(j / 12 * math.tau), y, zc + hz * math.sin(j / 12 * math.tau) * (0.9 if math.sin(j / 12 * math.tau) < 0 else 1.0))) for j in range(12)])
balik = halkali(hk, lambda i, j, p: (bolum(p.y), 0.75 if bolum(p.y) < 0.03 else 0.0, 0.35, 0.08 + 0.72 * bolum(p.y)))


def yz(on, ar, uc, kivir=(0, 0, 0), kal=0.03, yan=None, a_ek=0.0, n=6, m=8):
    def kanal(u, v, p):
        ub = max(0.0, min(1.0, bolum(p.y)))
        return (ub, 0.75 if (u > 0.7 and v < 0.3) else 0.0, 0.5, min(1.0, max(0.0, 0.08 + 0.72 * ub + a_ek - 0.8 * v ** 3 * u ** 1.5)))
    return yaprak(on, ar, uc, kal=kal, n=n, m=m, kivir=Vector(kivir), kanal=kanal, yan=yan)


# orak sırt yüzgeci: alçak, uzun, ucu geriye kavisli (A yüksek: en son çözülür)
balik.ekle(yz((0, 0.35, 0.17), (0, -0.05, 0.15), (0, -0.32, 0.5), kivir=(0, -0.12, -0.06), kal=0.04, yan=(1, 0, 0), a_ek=0.5, n=7, m=8))
for s in (1, -1):
    balik.ekle(yz((0.14 * s, 0.38, -0.08), (0.12 * s, 0.18, -0.09), (0.48 * s, -0.05, -0.25), kal=0.03))
# hilal kuyruk: iki eşit lop
balik.ekle(yz((0, -0.5, 0.03), (0, -0.66, 0.0), (0, -1.0, 0.36), kivir=(0, -0.05, 0), kal=0.03, yan=(1, 0, 0)))
balik.ekle(yz((0, -0.5, -0.03), (0, -0.66, 0.0), (0, -1.0, -0.33), kivir=(0, -0.05, 0), kal=0.03, yan=(1, 0, 0)))
balik.kur("balik")

# hazırlık: sudan çıkan tek sırt yüzgeci (tabanında küçük köpük yakası)
yg = yz((0, 0.35, 0.0), (0, -0.05, 0.0), (0, -0.32, 0.36), kivir=(0, -0.12, -0.06), kal=0.04, yan=(1, 0, 0), a_ek=0.5, n=7, m=8)
cem = [[Vector((math.cos(i / 14 * math.tau) * (0.3 + 0.05 * math.cos(j / 6 * math.tau)) * 1.2, 0.05 + math.sin(i / 14 * math.tau) * (0.3 + 0.05 * math.cos(j / 6 * math.tau)) * 1.4,
                0.03 * math.sin(j / 6 * math.tau))) for j in range(6)] for i in range(15)]
yg.ekle(halkali(cem, lambda i, j, p: (0.1, 0.8 if j in (1, 2) else 0.2, 0.4, 0.9), kapa_on=False, kapa_arka=False))
yg.kur("yuzgec")

# iz: kuyrukta kalan köpük hilali (iki kol)
iz = Y2()
for s_ in (1, -1):
    yol = cr([(0.0, 0.0, 0.0), (0.16 * s_, -0.2, -0.01), (0.32 * s_, -0.5, -0.04), (0.42 * s_, -0.8, -0.07)], 8)
    iz.ekle(serit_tup(yol, lambda u: (0.1 * (1 - u) ** 0.7 + 0.02, 0.035 * (1 - u) + 0.01), m=6,
                      kanal=lambda u, j, p: (u, 0.85 if j in (0, 1, 5) else 0.15, 0.6, 0.95 - 0.85 * u)))
iz.kur("iz")

# ısırık: burun önünde kapanan küçük taç (eksen +Z = geri, dışa açılan 7 dil)
random.seed(5)
ts = Y2()
for k in range(7):
    a = k / 7 * math.tau + random.uniform(-0.2, 0.2)
    d = Vector((math.cos(a), math.sin(a), 0)); yan = Vector((-math.sin(a), math.cos(a), 0))
    boy = random.uniform(0.35, 0.6)
    ts.ekle(yaprak(d * 0.2 + yan * 0.08, d * 0.2 - yan * 0.08, d * (0.45 + 0.2 * boy) + Vector((0, 0, boy)), kal=0.04, n=5, m=6,
                   kivir=d * 0.15, kanal=lambda u, v, p: (u, 0.85 if u > 0.65 else 0.1, 0.5, 1.0 - 0.8 * u)))
ts.kur("isir")

S = 64
px = [0.0] * (S * S * 4)
for yy in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy / S * 2 - 1
        r = math.hypot(x, z); a = math.atan2(z, x)
        sinir = 0.7 + 0.15 * noise.noise(Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, 6.2)))
        i = (yy * S + xx) * 4
        if r < sinir:
            px[i:i + 4] = [0.05, 0.075, 0.1, 0.55 if r / sinir < 0.6 else 0.38]
disa_aktar("hoshigaki_same", {"islak": (S, px)})

if "--onizle" in sys.argv:
    sc = bpy.context.scene
    ob = {o.name: o for o in sc.objects}
    base = [v.co.copy() for v in ob["balik"].data.vertices]
    kopya = []
    YER = [(-1.6, 0.6, 1.0, 0.0), (-0.6, 1.4, 1.45, 0.8), (0.4, 0.4, 0.75, 1.6), (1.3, 1.2, 1.3, 2.4), (2.2, 0.2, 1.05, 3.2)]
    for k, (x, y, z, f) in enumerate(YER):
        o = ob["balik"] if k == 0 else ob["balik"].copy()
        if k:
            o.data = ob["balik"].data.copy(); sc.collection.objects.link(o); o.name = "balik%d" % k
        o.location = (x, y, z)
        kopya.append((o, f))
    ob["yuzgec"].location = (0, -3.0, 0.0)
    ob["iz"].location = (-1.6, -0.6, 1.0)
    ob["isir"].location = (3.4, 2.5, 1.0); ob["isir"].rotation_euler = (math.radians(-90), 0, 0)

    def poz(t):
        tt = 0.7 if t is None else t
        for o, f in kopya:
            me = o.data
            for v, b in zip(me.vertices, base):
                s = max(-b.y + 0.3, 0.0)
                w = s / 1.6
                v.co = Vector((b.x + 0.11 * w * w * math.sin(tt * 13 + f - s * 3.5), b.y, b.z))
            me.update()
        ob["yuzgec"].scale = (1, 1, min(1.0, 0.2 + tt))

    renk = {"balik": "D", "yuzgec": "D", "iz": "D", "isir": "D"}
    for k in range(1, 5):
        renk["balik%d" % k] = "D"
    acilar = [("on", (0.5, 8.0, 1.6), (0.3, 0.8, 1.0), 40, None), ("yan", (7.5, 0.5, 1.5), (0.3, 0.5, 1.0), 40, None),
              ("omuz", (0.6, -6.5, 2.0), (0.3, 1.0, 1.0), 35, None), ("tepe", (0.3, 0.5, 12), (0.3, 0.5, 0), None, 6.5)]
    onizle_tam("hoshigaki_same", renk, acilar, poz=poz, seridler=[("yuzus", 0.0, ((6.0, -3.0, 4.0), (0.3, 0.6, 1.0), 40, None))], olcek=(0, -4.5, 0))
