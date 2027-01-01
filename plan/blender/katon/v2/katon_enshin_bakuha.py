# Katon: Enshin Bakuha v2 (Katon rehberi kart 60): yerin altına giren ateş gecikmeyle yukarı kırılır.
# Palet Y (sıcak zemin): kuru toprakta yansıma yok. Parçalar (metre, kök patlama merkezi yerde):
#   "catlak"  merkeze koşan alçak, kırık çatlak çizgileri (R = A: 0 dış uç → 1 merkez; ısı dıştan merkeze yürür)
#   "bosluk"  patlama öncesi ortadaki koyu, kesik kenarlı çöküntü
#   "kama0/1/2"  merkezden yukarı kırılan kama biçimli yassı alev bıçakları (R: kök → uç)
#   "halka"   dış halka: yerden kalkan kısa, dışa eğik alev dişleri (geç çöker)
#   "kaya0..3"  fırlayan toprak / kaya parçaları (katı, iki tonlu), "yanik" dokusu: kalan iz
# Çıkış: godot/data/fx_katon_enshin_bakuha.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(60)
RMAX = 5.0

# ---------------------------------------------------------------- 1) çatlaklar: 9 kırık kol dıştan merkeze, ara dallar (R = içe ilerleme)
c = Yap()
for k in range(9):
    a = k / 9 * math.tau + random.uniform(-0.2, 0.2)
    r0 = RMAX * random.uniform(0.75, 1.0)
    pts = []
    n = 9
    for i in range(n):
        u = i / (n - 1)
        r = r0 * (1 - u) + 0.35 * u
        aa = a + 0.18 * math.sin(i * 2.3 + k) * (1 - u)     # kırık, zikzak
        pts.append(Vector((math.cos(aa) * r, math.sin(aa) * r, 0.03)))
    y = tup(pts, lambda u: (0.07 + 0.11 * u, 0.025), m=4, bas=1.0, ton=0.55, kapa_bas=True)
    y.R = [min(1.0, max(0.0, 1.0 - (v.xy.length - 0.35) / (r0 - 0.35))) for v in y.V]
    c.ekle(y)
    for j in range(2):   # yan dal
        i0 = random.randint(2, 5)
        p0 = pts[i0]
        bd = Vector((math.cos(a + (j * 2 - 1) * 0.9), math.sin(a + (j * 2 - 1) * 0.9), 0)) * random.uniform(0.6, 1.2)
        ps = [p0 + bd * (q / 3) + Vector((0, 0, 0)) for q in range(4)]
        y2 = tup(ps, lambda u: (0.05 * (1 - u) + 0.01, 0.02), m=4, bas=1.0, ton=0.45)
        rr = p0.xy.length
        y2.R = [min(1.0, max(0.0, 1.0 - (rr - 0.35) / (r0 - 0.35))) - 0.05 for _ in y2.V]
        c.ekle(y2)
ob = c.kur("catlak")
vc = ob.data.color_attributes["Col"].data
for i in range(len(ob.data.vertices)):   # A = R: Godot'da ısı dıştan merkeze yürür (yayılma eşiği)
    cc = list(vc[i].color); cc[3] = cc[0]; vc[i].color = cc

# ---------------------------------------------------------------- 2) koyu boşluk: alçak, kesik kenarlı çöküntü (birim yarıçap)
b = Yap()
M = 20
merk = b.nokta(Vector((0, 0, -0.02)), 0.0, 0.1, 0.0, (0.5, 0.5))
dis = []
for j in range(M):
    a = j / M * math.tau
    r = 1.0 + 0.22 * math.sin(a * 5 + 1.3) + random.uniform(-0.1, 0.1)
    dis.append(b.nokta(Vector((math.cos(a) * r, math.sin(a) * r, 0.02)), 0.0, 0.1, 0.15, (0.5 + 0.5 * math.cos(a), 0.5 + 0.5 * math.sin(a))))
for j in range(M):
    b.F.append((merk, dis[j], dis[(j + 1) % M]))
b.kur("bosluk")

# ---------------------------------------------------------------- 3) kamalar: tabanı geniş, yukarı sivrilen yassı alev bıçakları (kenar dişli)
for v in range(3):
    random.seed(600 + v)
    y = Yap()
    H = [7.5, 6.0, 9.0][v]
    W = [1.3, 1.0, 1.5][v]
    pts = []
    for i in range(12):
        u = i / 11
        pts.append(Vector((0.25 * math.sin(u * 4 + v) * u, 0.12 * math.sin(u * 3) * u, H * u)))
    # yassı kesit (bas küçük) = bıçak; kök geniş, uç sivri; bir yan biraz kısa (asimetri)
    y.ekle(tup(pts, lambda u: (W * (1 - u) ** 1.15 + 0.02, W * (1 - u) ** 1.15 + 0.02), m=8, bas=0.28, ton=0.72, evre=v * 0.3))
    for j in range(3):   # bıçak kenarından ayrılan sivri diller (yırtık tepe)
        i0 = 4 + j * 2
        p0 = pts[i0] + Vector(((j % 2 * 2 - 1) * W * (1 - i0 / 11) * 0.8, 0, 0))
        d = Vector(((j % 2 * 2 - 1) * 0.45, 0, 1)).normalized()
        yy = [p0 + d * H * 0.22 * (q / 6) + Vector((0, 0, 0.25 * (q / 6) ** 2)) for q in range(7)]
        y.ekle(tup(yy, lambda u: (0.28 * (1 - u) ** 0.9 + 0.01, 0.28 * (1 - u) ** 0.9 + 0.01), m=5, bas=0.4, ton=0.55, kapa_bas=False))
    y.kur("kama%d" % v)

# ---------------------------------------------------------------- 4) dış halka: 14 kısa, dışa eğik diş + alçak taban (yarıçap 1, Godot'ta 4.6 m)
random.seed(610)
h = Yap()
N = 14
for k in range(N):
    a = k / N * math.tau + random.uniform(-0.08, 0.08)
    p0 = Vector((math.cos(a), math.sin(a), 0.0))
    boy = random.uniform(0.25, 0.45)
    pts = [p0 + Vector((math.cos(a), math.sin(a), 0)) * 0.12 * (i / 6) + Vector((0, 0, boy * (i / 6)))
           + Vector((-math.sin(a), math.cos(a), 0)) * 0.03 * math.sin(i + k) for i in range(7)]
    h.ekle(tup(pts, lambda u: (0.07 * (1 - u) ** 0.8 + 0.004, 0.07 * (1 - u) ** 0.8 + 0.004), m=5, bas=0.4, ton=0.55))
cem = [Vector((math.cos(i / 40 * math.tau), math.sin(i / 40 * math.tau), 0.015)) for i in range(41)]
h.ekle(tup(cem, lambda u: (0.06, 0.03), m=4, bas=1.0, ton=0.45, kapa_bas=False))
h.kur("halka")

# ---------------------------------------------------------------- 5) kaya / toprak parçaları: köşeli, üstü açık kahve altı koyu (katı malzeme)
for v in range(4):
    random.seed(620 + v)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.25)
    o = bpy.context.active_object
    o.name = "kaya%d" % v
    for vx in o.data.vertices:
        vx.co *= random.uniform(0.6, 1.35)
        vx.co.z *= random.uniform(0.45, 0.8)
        vx.co.x *= [1.4, 1.0, 0.8, 1.2][v]
    vc = o.data.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
    for i, vx in enumerate(o.data.vertices):
        ust = vx.co.z > 0.02
        # K/Y paleti: üst kuru toprak, alt kızgın kenar (yerin altından gelen ısı)
        col = (0.48, 0.39, 0.33) if ust else ((0.73, 0.35, 0.1) if random.random() < 0.5 else (0.22, 0.18, 0.2))
        vc.data[i].color = (*col, 1.0)
    bpy.ops.object.shade_flat()

# ---------------------------------------------------------------- yanık / kavruk iz dokusu: merkez koyu, ışınsal kırık lekeler
S = 256
px = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S * 2 - 1
        r = math.hypot(x, z); a = math.atan2(z, x)
        isin = abs(math.sin(a * 4.5 + 0.7 * noise.noise(Vector((x * 3, z * 3, 0.4)))))
        sinir = 0.55 + 0.3 * isin ** 6 + 0.08 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 1.1)))
        i = (yy_ * S + xx) * 4
        if r < sinir:
            k = r / sinir
            ton = 0.04 if k < 0.45 else (0.1 if k < 0.8 else 0.17)
            px[i:i + 4] = [ton * 1.3, ton * 0.9, ton * 0.65, 0.95 if k < 0.8 else 0.7]
disa_aktar("katon_enshin_bakuha", {"yanik": (S, px)})
if "--onizle" in sys.argv:
    onizle("katon_enshin_bakuha", "Y", yerlesim={"bosluk": (0, 0, 0.05), "kama0": (12, 0, 0), "kama1": (14, 0, 0), "kama2": (16, 0, 0), "halka": (0, 0, 0.1),
                                                 "kaya0": (19, 0, 0), "kaya1": (20, 0, 0), "kaya2": (21, 0, 0), "kaya3": (22, 0, 0)},
           acilar=[("ust", (0, -0.1, 20), (0, 0, 0), 12.0), ("yan", (16, -22, 4.5), (16, 0, 4.5), 14.0)], renkler={"bosluk": "K"})
