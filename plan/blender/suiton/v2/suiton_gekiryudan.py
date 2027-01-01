# Suiton: Gekiryūdan v2 (Suiton rehberi kart 102): ağızdan açılan geniş süpürme akıntısı. Palet W.
# Kök = ağız (Blender +Y ileri, oyunda -Z). Parçalar: govde (çene önünde kalınlaşan boyun → iki yana açılan, aşağı inen tabaka;
# boy 20 m, en 4.7 m, A = 1 - y/20: oyunda önden geriye açılır), kollar (yerde ileri-dışa dağılan çok kollu sel), on (önde kıvrılan köpük
# dudağı), kaya0-2 (sürüklenen kaya: birkaç temiz pahlı düzlem, bölünmez), yirt (zeminden sökülen sıçrama yelpazesi),
# carp (son uçta geniş taç), kalinti (geride kalan ince su filmi; kenardan merkeze söner), islak (ıslak leke dokusu).
# Çıkış: godot/data/fx_suiton_gekiryudan.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s101_110_yardim import *
import bmesh

basla(102)
L = 20.0


def ss(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# ---- gövde: kesit = üstü kubbeli, altı basık, kenarları aşağı kıvrılan tabaka
def govde(u, v):
    y = u * L
    w = 0.32 + 0.22 * math.exp(-((u - 0.03) / 0.025) ** 2) + 2.05 * ss(0.02, 1.0, u) ** 0.75
    hh = 0.36 + 0.2 * math.exp(-((u - 0.03) / 0.025) ** 2) + 0.4 * ss(0.05, 0.6, u)
    zc = -1.15 * ss(0.0, 0.4, u)                   # ağızdan yere iner
    a = v * math.tau
    ca, sa = math.cos(a), math.sin(a)
    x = w * ca * (1.0 + 0.08 * gn((u * 9, ca, sa), 1.0, 1))
    if sa >= 0:
        z = hh * sa ** 0.8
    else:
        z = -0.22 * hh * (-sa) ** 0.6
    kenar = abs(ca) ** 6                            # yanlar aşağı kıvrılır (açılan tabaka)
    z -= kenar * 0.35 * ss(0.15, 0.6, u)
    z += 0.09 * gn((u * 14, v * 6, 0.5), 1.0, 2) * (0.4 + u)
    yy = y + 0.25 * gn((u * 5, v * 3, 1.3), 1.0, 3) * u
    kp = 0.0
    if kenar > 0.55 and sa > -0.4:
        kp = 0.72
    if sa > 0.0:
        kp = max(kp, 0.6 + (gn((v * 22, u * 2.5, 0.1), 1.0, 4) - 0.32) * 1.5 * min(1.0, sa * 3))                           # üstte akan kesik çizgi
    if u > 0.95:
        kp = 0.75
    return (Vector((x, yy, zc + z)), u, kp, (u * 3.0) % 1.0, 1.0 - y / L)


yuzey(govde, 40, 18, kapali_v=True).kur("govde")

# ---- kollar: yerde (z = -1.45) ileri-dışa dağılan 6 dil; A boyuna göre (önle birlikte açılır)
kol = YA()
for s in (-1, 1):
    for k in range(3):
        y0 = 6.0 + k * 4.2 + random.uniform(-0.5, 0.5)
        w0 = 0.32 + 2.05 * ss(0.02, 1.0, y0 / L) ** 0.75
        boy = random.uniform(3.2, 5.0)
        ac = math.radians(random.uniform(22, 38))
        pts = []
        for i in range(8):
            t = i / 7
            pts.append(Vector((s * (w0 * 0.85 + math.sin(ac) * boy * t + 0.25 * math.sin(t * 5 + k)), y0 + math.cos(ac) * boy * t, -1.42 + 0.05 * math.sin(t * 7))))
        part = cubuk(pts, lambda u: (0.55 * (1 - u) ** 0.8 + 0.05, 0.16 * (1 - u) + 0.03), m=5,
                     foam=lambda u, a: 0.7 if (u > 0.75 or math.cos(a) > 0.7) else 0.0, alfa=lambda u: 1.0)
        for i, p in enumerate(part.V):
            part.A[i] = 1.0 - max(0.0, p.y) / L
        kol.ekle(part)
kol.kur("kollar")

# ---- on: önde ileri-aşağı kıvrılan köpük dudağı (en 1 birim, oyunda akıntı enine ölçeklenir)
def on(u, v):
    x = (v - 0.5) * 2.0
    kav = 1.0 - x * x
    a = u * math.pi * 1.15                          # dudak kıvrımı
    r = 0.42 * (0.5 + 0.5 * kav)
    y = math.sin(a) * r + 0.05 * gn((x * 4, u * 3, 0), 1.0, 5)
    z = 0.15 + math.cos(a) * r * 0.9 - 0.25 * (1 - kav)
    kp = 0.8 if u > 0.35 else 0.2
    return (Vector((x * 1.0, y, z - 0.2)), u, kp, v, 1.0 - 0.6 * abs(x))
yuzey(on, 8, 14).kur("on")

# ---- kayalar: dışbükey kabuk + tek pah (temiz geniş düzlemler; bölünmez)
for k in range(3):
    bm = bmesh.new()
    for i in range(11):
        th = random.uniform(0, math.tau); ph = math.acos(random.uniform(-1, 1))
        rr = random.uniform(0.75, 1.0)
        bm.verts.new((math.sin(ph) * math.cos(th) * 0.3 * rr * (1.3 if k == 1 else 1.0), math.sin(ph) * math.sin(th) * 0.24 * rr, math.cos(ph) * 0.22 * rr))
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.025, segments=1, affect='EDGES')
    me = bpy.data.meshes.new("kaya%d" % k)
    bm.to_mesh(me)
    bm.free()
    vc = me.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
    for i in range(len(me.vertices)):
        vc.data[i].color = (0.0, 0.0, 0.5, 1.0)
    me.uv_layers.new(name="UV")
    ob = bpy.data.objects.new("kaya%d" % k, me)
    bpy.context.scene.collection.objects.link(ob)

# ---- yirt: zeminden sökülen, öne açık yarım sıçrama yelpazesi (Ø ~2)
yr = YA()
for k in range(7):
    a = math.radians(-70 + k * 140 / 6 + random.uniform(-8, 8))
    d = Vector((math.sin(a), math.cos(a), 0))
    boy = random.uniform(0.6, 1.1)
    pts = [d * (0.15 + 0.7 * boy * t) + Vector((0, 0, boy * math.sin(t * 2.0) * 0.9)) for t in [i / 5 for i in range(6)]]
    yr.ekle(cubuk(pts, lambda u: (0.13 * (1 - u) + 0.02, 0.07 * (1 - u) + 0.015), m=4, foam=lambda u, a: 0.75 if u > 0.5 else 0.1, alfa=lambda u: 1.0 - 0.6 * u))
yr.ekle(yuzey(lambda u, v: (Vector(((v - 0.5) * 1.4, 0.4 * u, 0.5 * math.sin(u * math.pi * 0.8) * (1 - (2 * v - 1) ** 2))), u, 0.7 if u > 0.7 else 0.0, v, 1.0 - 0.5 * u), 4, 8))
yr.kur("yirt")

# ---- carp: son uçta geniş taç (yarıçap 1; oyunda 3-4 m): duvar + dışa kıvrılan dişli dudak, orta çanak
def carp(u, v):
    a = v * math.tau
    dis = 1.0 + 0.12 * math.sin(a * 9) * u
    r = 0.25 + 0.75 * u ** 0.6 + 0.25 * u ** 3
    z = 0.9 * math.sin(u * math.pi * 0.85) * (0.85 + 0.25 * gn((math.cos(a) * 2, math.sin(a) * 2, 0), 1.0, 6))
    if u > 0.85:
        z *= 1.0 + 0.4 * max(0.0, math.sin(a * 11))
    return (Vector((math.cos(a) * r * dis, math.sin(a) * r * dis, z)), u, 0.75 if u > 0.72 else 0.0, (a * 3) % 1.0, 1.0 - 0.7 * u)
yuzey(carp, 8, 30, kapali_v=True).kur("carp")

# ---- kalinti: ince su filmi (en 1, boy 1; oyunda akıntı izine ölçeklenir), A merkez yüksek: kenardan merkeze çekilir
def kal(u, v):
    x = (v - 0.5) * 2
    kenar = 1.0 + 0.12 * gn((u * 8, 0, 0), 1.0, 7)
    xx = x * 0.5 * kenar
    return (Vector((xx, u, 0.02 + 0.015 * gn((u * 10, v * 6, 0), 1.0, 8))), u, 0.0, v, 1.0 - abs(x) ** 1.5)
yuzey(kal, 16, 8).kur("kalinti")

disa_aktar("suiton_gekiryudan", dokular={"islak": islak_doku(64, 2.2, uzun=1.0, ton=(0.12, 0.15, 0.16), alfa=0.5)}, seviye=1)

if "--onizle" in sys.argv:
    yer = {"on": (0, 20.2, -1.3), "kaya0": (1.8, 8, 0.4), "kaya1": (-1.8, 11, 0.6), "kaya2": (1.4, 14, -0.2),
           "yirt": (8, 6, -1.45), "carp": (8, 14, -1.45), "kalinti": (-8, 0, -1.5)}
    for ad, p in yer.items():
        bpy.data.objects[ad].location = p
    bpy.data.objects["kalinti"].scale = (4, 20, 1)
    goster("suiton_gekiryudan", "sW", renkler={"kaya0": ["A38E74", "6E5D4C", "3D332C"], "kaya1": ["A38E74", "6E5D4C", "3D332C"], "kaya2": ["A38E74", "6E5D4C", "3D332C"]},
           acilar=[("capraz", (14, -8, 9), (0, 9, -1), 26.0), ("yan", (20, 9, 0), (0, 9, -0.5), 24.0), ("omuz", (1.2, -3.5, 1.6), (0, 8, -0.8), 14.0)])
