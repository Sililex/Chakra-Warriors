# Suiton: Hōmatsu no Jutsu — Hiromori v2 (Suiton rehberi kart 080): ön cephede iri kabarcık mozaiği. Palet B.
# Zarlar yalnız sınırlarıyla görünür (içi boş): her kabarcık = kalın kenar halkası + tek yansıma hilali. Ortak yüzey yok.
# Parçalar (Blender XZ düzlemi = perde düzlemi, +Y = Godot -Z = perdenin önü / gelen mermiye bakan yüz; r = 1):
#   zar     : kabarcık kenarı (hafif şişkin torus, önü köpük bandı)
#   yansima : sol üstte tek yansıma hilali
#   patla   : patlama: dışa savrulan 9 kısa damla kuyruğu + yırtık kenar parçaları (r 1 halkadan başlar)
#   boru    : ağız borusundan çıkan ilk köpük öbeği (kabarcık salkımı, r 0.25)
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s71_80_yardim import *

basla(80)


# ---------------------------------------------------------------- zar (kenar halkası)
def zr_p(u, v):
    a = u * math.tau
    b = v * math.tau
    R = 1.0
    r = 0.07
    ka = math.cos(b)
    y = r * 1.6 * math.sin(b)
    rr = R - r * ka
    return Vector((math.cos(a) * rr, y, math.sin(a) * rr))


izgara(40, 8, zr_p, lambda u, v, p: (0.5, 0.7 if math.sin(v * math.tau) > 0.3 and math.cos(u * math.tau * 3) > 0.2 else 0.0, u, 1.0), kapali_v=True).kur("zar")


# ---------------------------------------------------------------- yansıma hilali
def ys_p(u, v):
    a = math.radians(105 + 60 * u)
    w = 0.09 * math.sin(u * math.pi)
    r = 0.78 - w * v
    return Vector((math.cos(a) * r, 0.03, math.sin(a) * r))


izgara(10, 2, ys_p, lambda u, v, p: (0.0, 1.0, 0.5, 1.0)).kur("yansima")

# ---------------------------------------------------------------- patlama
pt = YapA()
random.seed(3)
for k in range(9):
    a = k / 9 * math.tau + random.uniform(-0.2, 0.2)
    d = Vector((math.cos(a), random.uniform(-0.15, 0.4), math.sin(a)))
    st = Vector((math.cos(a), 0, math.sin(a)))
    L = random.uniform(0.35, 0.6)
    pts = [st + d * L * i / 6 for i in range(7)]
    pt.ekle(boru(pts, lambda u, aa: 0.07 * (1 - u) ** 0.8 + 0.008 + 0.04 * math.exp(-((u - 0.92) / 0.08) ** 2),
                 lambda u, aa, p: (u, 0.75 if u > 0.7 else 0.0, 0.5, 1.0 - 0.8 * u), m=6))
for k in range(6):
    a0 = k / 6 * math.tau + random.uniform(0, 0.4)

    def pr_p(u, v, a0=a0):
        a = a0 + 0.5 * u
        r = 1.0 + 0.05 * v + 0.06 * math.sin(u * math.pi)
        return Vector((math.cos(a) * r, 0.03 * v, math.sin(a) * r))
    pt.ekle(izgara(6, 2, pr_p, lambda u, v, p: (0.5, 0.0, 0.5, 0.9 - 0.6 * abs(u - 0.5) * 2)))
pt.kur("patla")

# ---------------------------------------------------------------- boru öbeği (küçük kabarcık salkımı, dolu)
bo = YapA()
random.seed(9)
for k in range(7):
    c = Vector((random.uniform(-0.15, 0.15), random.uniform(-0.1, 0.1), random.uniform(-0.12, 0.12)))
    rb = random.uniform(0.07, 0.12)

    def bp(u, vv, c=c, rb=rb):
        th = u * math.pi; ph = vv * math.tau
        return c + Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th))) * rb
    bo.ekle(izgara(6, 10, bp, lambda u, vv, p: (0.5, 0.8 if u < 0.3 else 0.0, 0.5, 0.3 + 0.6 * random.random()), kapali_v=True))
bo.kur("boru")

disa_aktar("homatsu_hiromori")

if "--onizle" in sys.argv:
    import mathutils
    # perde ön görünüşü (oyundaki yerleşimin kabası)
    kopya = []
    random.seed(1)
    sira = [(0.55, 7, 0.0), (0.5, 6, 0.95), (0.45, 7, 1.8), (0.38, 6, 2.55)]
    for (r, n, z) in sira:
        for i in range(n):
            x = (i - (n - 1) / 2) * r * 1.85 + (0.0 if n % 2 else 0.0)
            for ad in ("zar", "yansima"):
                o = bpy.data.objects[ad].copy()
                bpy.context.collection.objects.link(o)
                o.location = (x, 0, z + 0.5)
                o.scale = (r, r, r)
                kopya.append(o)
    onizle("homatsu_hiromori", "sB", yerlesim={"zar": (0, 0, -5), "yansima": (0, 0, -5), "patla": (5.5, 0, 1.4), "boru": (-5, 0, 1.2)},
           acilar=[("on", (0, -9, 1.8), (0, 0, 1.6), 9.0), ("yan", (7, -5, 2.5), (0, 0, 1.6), 9.0)])
