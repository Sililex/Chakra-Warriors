# Mogura Tataki v2 (Doton rehberi kart 067): yer altı koşusundan seri yakın dövüş. Palet Y (yer altı).
# Parçalar: delik (dalış / çıkış ağzı: kırık dudak + koyu iç huni), tumsek (yer altı koşusunun kabarttığı köstebek sırtı, 1.4 m,
#           üstünde ince yarık), patlak (her darbede alttan fışkıran toprak kütlesi, 1.7 m, kırık taç), tas_kabuk0..2 (kalkan kabuk
#           plakaları, sert), halka (finalde ayak altında tek geniş kırık toprak halkası, r 1.6)
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/doton/v2")
from v2_kit import *
from d65_yardim import *
from mathutils import Vector, noise

ID = "mogura_tataki"
basla(67)


def izgara(ad, NX, NY, fn, kapat=True):
    """fn(u, w) -> (konum, r, g, a) ; u,w 0..1 ızgara (u çevre yönünde sarılırsa kapat)"""
    y = Yap(); A = []
    idx = {}
    for i in range(NX + (0 if kapat else 1)):
        for j in range(NY + 1):
            u = i / NX; w = j / NY
            p, r, g, a = fn(u, w)
            idx[i, j] = y.nokta(p, r, g, 0.5, (u, w)); A.append(a)
    for i in range(NX if kapat else NX):
        i2 = (i + 1) % NX if kapat else i + 1
        for j in range(NY):
            y.F.append((idx[i, j], idx[i2, j], idx[i2, j + 1], idx[i, j + 1]))
    return nesne(ad, y.V, y.F, y.R, y.G, y.B, y.UV, A=A)


# delik: dış kenar zeminde (w=0), kalkık kırık dudak (w~0.45), içe ve aşağı inen koyu huni (w=1)
def f_delik(u, w):
    a = u * math.tau
    lo = 1.0 + 0.14 * math.sin(a * 5 + 0.7) + 0.08 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 0.3)))
    if w < 0.45:
        t = w / 0.45
        r = (1.25 - 0.45 * t) * lo
        z = 0.32 * math.sin(t * math.pi * 0.5) ** 1.5 * lo
        z = -0.06 if w == 0 else z
        rr = 0.2 + 0.8 * t
        g = 0.7 if t > 0.85 else 0.3
    else:
        t = (w - 0.45) / 0.55
        r = (0.8 * (1 - t) ** 0.8) * lo
        z = 0.32 * lo * (1 - t) ** 2.5 + 0.02 * t
        rr = 0.03 + 0.92 * (1 - min(1.0, t * 2.2)) ** 2
        g = 0.75 if t < 0.12 else 0.2
    return Vector((math.cos(a) * r, math.sin(a) * r, z)), rr, g, 0.2 + 0.8 * (1 - w)
izgara("delik", 24, 9, f_delik)


# köstebek sırtı: Y boyunca 1.4 m, kesit yarım elips, sırtta ince yarık (G yüksek kenarlar), uçlar zemine iner
def f_tumsek(u, w):
    x = (u - 0.5) * 1.0                           # enine
    yy = (w - 0.5) * 1.5                          # boyuna
    e = max(0.0, 1 - (2 * u - 1) ** 2); b = max(0.0, 1 - (2 * w - 1) ** 2)
    yarik = math.exp(-((u - 0.5 - 0.04 * math.sin(w * 9)) / 0.05) ** 2)
    h = 0.36 * e ** 0.7 * b ** 0.6 * (1 + 0.12 * noise.noise(Vector((x * 3, yy * 3, 1.1)))) - 0.07 * yarik * b
    if u in (0.0, 1.0) or w in (0.0, 1.0):
        h = -0.15
    r = 0.06 + 0.94 * min(1.0, max(0.0, h / 0.3)) - 0.5 * yarik
    g = 0.8 if (yarik > 0.35 and yarik < 0.8) else 0.3
    return Vector((x, yy, h)), max(0.02, r), g, 0.15 + 0.85 * (1 - b)
izgara("tumsek", 10, 14, f_tumsek, kapat=False)


# patlak: alttan fışkıran toprak kütlesi; geniş taban, loblu gövde, üstte kırık taç (dişli kenarlı açık ağız)
def f_patlak(u, w):
    a = u * math.tau
    z = -0.3 + w * 2.0
    prof = 0.75 * (1 - w) ** 0.6 + 0.18
    if w > 0.82:
        prof *= 1.0 + 0.5 * math.sin((w - 0.82) / 0.18 * math.pi * 0.5)
    lob = 1.0 + 0.2 * math.sin(a * 4 + w * 5) + 0.12 * noise.noise(Vector((math.cos(a) * 1.8, math.sin(a) * 1.8, w * 3)))
    if w > 0.9:   # taç dişleri
        z += 0.3 * max(0.0, math.sin(a * 6 + 0.5)) ** 2 - 0.1
    r = prof * lob
    rr = 0.05 + 0.95 * min(1.0, w * 1.6)
    g = 0.78 if w > 0.88 else (0.3 if math.sin(a * 4 + w * 5) < 0.6 else 0.66)
    return Vector((math.cos(a) * r, math.sin(a) * r, z)), rr, g, 1.0 - w
izgara("patlak", 18, 11, f_patlak)


# geniş halka: ayak altında kırık toprak halkası (r 1.0-2.0), dışa kalkık dudak, içte bastırılmış koyu çizgi
def f_halka(u, w):
    a = u * math.tau
    lo = 1.0 + 0.08 * math.sin(a * 7 + 1.0) + 0.06 * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, 2.2)))
    r = (0.85 + 1.2 * w) * lo
    z = 0.28 * math.sin(min(1.0, w * 1.4) * math.pi) ** 1.3 - (0.08 if w in (0.0, 1.0) else 0)
    if 0.48 < w < 0.6:
        z -= 0.06   # kırık çizgisi
    rr = 0.04 + 0.96 * min(1.0, z / 0.22) if z > 0 else 0.04
    g = 0.78 if 0.6 <= w < 0.7 else 0.3
    return Vector((math.cos(a) * r, math.sin(a) * r, z)), max(0.02, rr), g, 0.2 + 0.8 * w
izgara("halka", 32, 8, f_halka)

# kabuk plakaları (sert): ince, düzensiz beşgen, geniş üst yüz
for k in range(3):
    rnd = random.Random(670 + k)
    w = 0.5 + 0.12 * k
    alt = []; ust = []
    for i in range(5):
        a = i / 5 * math.tau + rnd.uniform(-0.25, 0.25)
        rx = w * (0.75 + 0.35 * rnd.random())
        alt.append(Vector((math.cos(a) * rx, math.sin(a) * rx * 0.8, -0.14)))
        ust.append(Vector((math.cos(a) * rx * 0.92, math.sin(a) * rx * 0.75, 0.06 + rnd.uniform(-0.02, 0.03))))
    def rf(p, n, ph, k=k):
        r = 0.08 + 0.92 * min(1.0, max(0.0, (p.z + 0.14) / 0.2))
        return (r, 0.82 if ph else (0.62 if n.z > 0.7 else 0.25), k * 0.3, 0.5)
    sert("tas_kabuk%d" % k, alt + ust, pah=0.03, renk_fn=rf)

disa_aktar(ID)

if "--onizle" in sys.argv:
    yer = {"delik": (-3.5, 0, 0), "tumsek": (-1.4, 0, 0), "patlak": (0.6, 0, 0), "halka": (3.6, 0, 0),
           "tas_kabuk0": (0.0, -1.2, 0.1), "tas_kabuk1": (1.4, -1.0, 0.15), "tas_kabuk2": (0.7, 1.3, 0.1)}
    for ad, p in yer.items():
        bpy.data.objects[ad].location = p
    bpy.data.objects["tas_kabuk0"].rotation_euler = (0.6, 0.3, 0)
    bpy.data.objects["tas_kabuk1"].rotation_euler = (-0.5, 0.8, 0.4)
    onizle_d(ID, "dY", acilar=[("on", (0, -16, 1.5), (0, 0, 0.6), 10.0), ("yan", (16, 0.2, 1.5), (0, 0, 0.6), 10.0),
                               ("omuz", (-6, -10, 6), (0, 0, 0.3), 10.0), ("ust", (0, 0, 16), (0, 0, 0), 10.0)])
