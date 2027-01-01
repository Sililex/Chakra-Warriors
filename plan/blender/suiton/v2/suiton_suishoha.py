# Suiton: Suishōha v2 (Suiton rehberi kart 072): merkezden her yöne yıkılan çember dalga. Palet W.
# Parçalar (Blender +Y = Godot -Z):
#   dalga0..2 : çember dalganın bir dilimi (X boyunca 1 m, oyunda yay boyuna ölçeklenir; 16 dilim tam çember). +Y = dışa.
#               Kesit metre cinsinden: iç ayak → yumuşak iç yamaç → tepe → dışa devrilen dudak (köpük) → oyuk → dik ön yüz → dış ayak.
#               Dilim uçları ortak kesitte buluşur (komşular kesintisiz); ortası her çeşitte farklı tepe / dudak.
#   ic        : dalganın içinde kalan sakin, köpüksüz alçak su halkası (yarıçap 1, yalnız XZ'de ölçeklenir)
#   akis      : ağızdan yere dökülen suyun kullanıcının iki yanından dolaşıp arkada birleşen yer akışı (yarıçap 1.3)
#   dokum     : ağızdan yere inen kalın su sütunu (+Y boyunca 1 m)
#   kopuk0..1 : çevrede kalan kısa köpük adaları
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s71_80_yardim import *

basla(72)

# kesit: (dışa, yukarı) metre; kapalı döngü
KESIT = [(-2.0, 0.0), (-1.5, 0.25), (-0.9, 0.75), (-0.4, 1.5), (0.0, 2.2), (0.35, 2.6), (0.85, 2.55), (1.25, 2.3), (1.45, 1.95),
         (1.25, 1.85), (0.9, 1.95), (0.6, 1.7), (0.55, 1.2), (0.7, 0.6), (0.95, 0.15), (1.1, 0.0), (0.3, -0.18), (-1.0, -0.18)]
TEPE = set(range(5, 10))      # tepe + dudak: köpük, çözülme önce
AYAK = {14, 15}


def dilim(ev):
    random.seed(ev)
    ph = [random.uniform(0, 6) for _ in range(4)]

    def prof(u):
        env = math.sin(math.pi * u)   # uçlarda ortak kesit
        tep = 1.0 + env * (0.22 * math.sin(u * 7 + ph[0]) + 0.12 * math.sin(u * 13 + ph[1]))
        dud = 1.0 + env * (0.35 * math.sin(u * 5 + ph[2]) + 0.15 * math.sin(u * 17 + ph[3]))
        pts = []
        for k, (r, z) in enumerate(KESIT):
            if k in TEPE or k in (4, 10, 11):
                z = z * tep
                if r > 0.5:
                    r = 0.5 + (r - 0.5) * dud
            pts.append(Vector(((u - 0.5) * 1.0, r, z)))
        return pts

    def renk(u, k, p):
        i = round(k * len(KESIT)) % len(KESIT)
        g = 0.0
        if i in TEPE:
            g = 0.82 + 0.1 * nz(p, 2.5, ev)
        elif i in AYAK:
            g = 0.62 + 0.2 * nz(p, 3.0, ev)
        r = 0.85 if i in TEPE else (0.45 if i in (4, 10, 11) else 0.05)
        a = 0.3 if i in TEPE else (0.55 if i in (3, 4, 10, 11, 12) else 0.85)
        return (r, g, random.random() * 0.3 + 0.35, a + 0.08 * nz(p, 4.0, ev))
    return supur(10, prof, renk)


for v in range(3):
    dilim(10 + v * 7).kur("dalga%d" % v)

# ---------------------------------------------------------------- iç sakin halka (yarıçap 1; iç kenar 0.45)
def ic_p(u, v):
    a = v * math.tau
    r = 0.45 + 0.55 * u
    z = 0.05 + 0.04 * math.sin(a * 9 + u * 6) * u + 0.1 * u ** 4
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


izgara(6, 48, ic_p, lambda u, v, p: (0.0, 0.0, 0.5 + 0.2 * math.sin(v * 40), 0.3 + 0.6 * u), kapali_v=True).kur("ic")

# ---------------------------------------------------------------- yer akışı: önden iki yana, arkada birleşir (A: önde yüksek → arkada düşük; oyunda sonum 1→0 ile önden açılır)
ak = YapA()
for yon in (1, -1):
    pts = []
    for i in range(16):
        u = i / 15
        a = math.radians(90 + yon * 180 * u)
        r = 1.3 + 0.12 * math.sin(u * 9)
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r, 0.08)))
    ak.ekle(boru(pts, lambda u, a: (0.13 * (1 - 0.3 * u), 0.34 * (1 - 0.25 * u)),
                 lambda u, a, p: (0.3, 0.7 if math.cos(a) > 0.6 and math.sin(u * 23) > 0.2 else 0.0, 0.4, 1.0 - 0.85 * u), m=8, ref=(0, 0, 1)))
ak.kur("akis")

# ---------------------------------------------------------------- dökülen sütun (+Y boyunca 1 m; uçta yere çarpınca yayılan kısa etek)
yol = catmull([Vector((0, 0, 0)), Vector((0.03, 0.3, 0.02)), Vector((-0.03, 0.65, -0.02)), Vector((0, 1.0, 0))], 14)
dk = YapA()
dk.ekle(boru(yol, lambda u, a: 0.13 + 0.03 * math.sin(u * 11 + a * 2) + 0.12 * u ** 6,
             lambda u, a, p: (u, 0.7 if (u > 0.9 or (math.sin(a * 3 + u * 14) > 0.85)) else 0.0, 0.5, 1.0 - 0.6 * u), m=9))
dk.kur("dokum")

# ---------------------------------------------------------------- köpük adaları
for v in range(2):
    random.seed(90 + v)
    ev = random.random() * 10

    def kp(u, vv, ev=ev):
        a = vv * math.tau
        rr = (0.5 + 0.18 * nz((math.cos(a) * 1.5, math.sin(a) * 1.5, ev), 1.0) + 0.08 * math.sin(a * 5 + ev)) * u
        z = 0.07 * math.sin(u * math.pi * 0.5 + 0.3) * (1 - u ** 3)
        return Vector((math.cos(a) * rr * 1.4, math.sin(a) * rr, z))
    izgara(4, 24, kp, lambda u, vv, p, ev=ev: (0.0, 0.9, 0.4, 0.25 + 0.6 * (1 - u) + 0.15 * nz(p, 5.0, ev)), kapali_v=True).kur("kopuk%d" % v)

# ---------------------------------------------------------------- ıslak leke dokusu (geniş, kenarı kesik)
S = 128
px = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S * 2 - 1
        r = math.hypot(x, z); a = math.atan2(z, x)
        sinir = 0.8 + 0.1 * noise.noise(Vector((math.cos(a) * 2.5, math.sin(a) * 2.5, 0.2))) + 0.04 * math.sin(a * 13)
        i = (yy_ * S + xx) * 4
        if r < sinir and (r > 0.25 or noise.noise(Vector((x * 4, z * 4, 3.0))) > 0.15):
            px[i:i + 4] = [0.05, 0.09, 0.12, 0.5 if r > sinir - 0.12 else 0.4]
disa_aktar("suiton_suishoha", {"islak": (S, px)})

if "--onizle" in sys.argv:
    # önizleme: 16 dilimden çember (r = 6), iç halka, akış
    R = 6.0
    for i in range(16):
        th = i / 16 * math.tau
        me = bpy.data.objects["dalga%d" % (i % 3)].data
        ob = bpy.data.objects.new("d_%d" % i, me)
        bpy.context.scene.collection.objects.link(ob)
        ch = 2 * R * math.sin(math.pi / 16) * 1.15
        ob.matrix_world = Matrix.Translation((math.cos(th) * R, math.sin(th) * R, 0)) @ Matrix.Rotation(th - math.pi / 2, 4, 'Z') @ Matrix.Diagonal((ch, 1, 1, 1))
        ob.location = Vector((math.cos(th), math.sin(th), 0)) * R
    for v in range(3):
        bpy.data.objects["dalga%d" % v].location = (30, 30, -30)
    bpy.data.objects["ic"].scale = (R - 1.5, R - 1.5, 1)
    onizle("suiton_suishoha", "sW", yerlesim={"dokum": (0, -10, 0.2), "kopuk0": (9, -4, 0), "kopuk1": (10, -2, 0)},
           acilar=[("ust", (0, -3, 30), (0, 0, 0), 17.0), ("omuz", (-2, -14, 6), (0, 0, 1.0), 16.0), ("yan", (16, -3, 3), (0, 0, 1.2), 9.0)])
