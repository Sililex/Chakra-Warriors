# Bubble Clone Technique v2 (Suiton rehberi kart 054): insan silüetini tutan köpük klonu. Palet B (kabarcık).
# kab: tek kabarcık (yarıçap 1, hafif dalgalı; oyunda kendi kabarcık gölgelendiricisiyle: içi berrak = kesik, yalnız kenar ve yaylar)
# zar0..2: patlayan zarın kıvrık ince parçaları (kenarları açık); halka: patlama anındaki ince, düzensiz zar halkası
# Eksen: +Y ileri (Godot -Z), +Z yukarı. Çıkış: godot/data/fx_bubble_clone_technique.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s51_yardim import *

basla(54)

# ---------------------------------------------------------------- 1) kabarcık: ico 2, çok hafif dalga (tam küre değil, yüzey titrer)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0)
ob = bpy.context.active_object
ob.name = "kab"
ob["sert"] = 1   # ico 2 yeterince yuvarlak; bölünmesin (üçgen bütçesi: çok kabarcık)
me = ob.data
for p in me.polygons:
    p.use_smooth = True
vc = me.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
for i, vx in enumerate(me.vertices):
    co = vx.co
    k = 1.0 + 0.035 * noise.noise(co * 1.7 + Vector((0.3, 0.1, 0.7)))
    vx.co = co * k
    vc.data[i].color = (0.5 + 0.5 * co.z, 0.0, (math.atan2(co.y, co.x) / math.tau) % 1.0, 1.0)
uvl = me.uv_layers.new(name="UV")
for poly in me.polygons:
    for li in poly.loop_indices:
        co = me.vertices[me.loops[li].vertex_index].co
        uvl.data[li].uv = (0.5 + 0.5 * co.z, (math.atan2(co.y, co.x) / math.tau) % 1.0)

# ---------------------------------------------------------------- 2) zar parçaları: küre kabuğundan kopmuş, kıvrık, düzensiz kenarlı ince yamalar
for v in range(3):
    random.seed(540 + v)
    y = Yap()
    NA, NB = 7, 6
    a0, a1 = random.uniform(0.5, 0.8), random.uniform(0.45, 0.75)
    halka = []
    for ic in (0, 1):
        hk = []
        for i in range(NA + 1):
            row = []
            for j in range(NB + 1):
                u, w = i / NA - 0.5, j / NB - 0.5
                kenar = max(abs(u), abs(w)) * 2
                # düzensiz kenar: köşeler içe çekilir (yaprak / kırık zar)
                kis = 1.0 - 0.35 * (abs(u * 2) * abs(w * 2)) ** 1.2 - 0.1 * noise.noise(Vector((u * 3, w * 3, v)))
                th, ph = u * a0 * kis, w * a1 * kis
                n = Vector((math.sin(th) * math.cos(ph), math.cos(th) * math.cos(ph), math.sin(ph)))
                kv = 1.0 + 0.25 * (u * u + w * w) * (1 if v % 2 else -1)   # kıvrılma
                p = n * kv - Vector((0, 1, 0)) + n * (-0.025 if ic else 0.0)
                row.append(y.nokta(p, kenar, 0.85 if kenar > 0.8 else 0.05, v / 3, (u + 0.5, w + 0.5)))
            hk.append(row)
        halka.append(hk)
    for i in range(NA):
        for j in range(NB):
            o = halka[0]; q = halka[1]
            y.F.append((o[i][j], o[i + 1][j], o[i + 1][j + 1], o[i][j + 1]))
            y.F.append((q[i][j + 1], q[i + 1][j + 1], q[i + 1][j], q[i][j]))
    for i in range(NA):   # kenar duvarları
        for j in (0, NB):
            o, q = halka[0], halka[1]
            y.F.append((o[i][j], q[i][j], q[i + 1][j], o[i + 1][j]))
    for j in range(NB):
        for i in (0, NA):
            o, q = halka[0], halka[1]
            y.F.append((o[i][j + 1], q[i][j + 1], q[i][j], o[i][j]))
    y.A = [1.0 - 0.8 * r for r in y.R]
    kur(y, "zar%d" % v)

# ---------------------------------------------------------------- 3) halka: patlama anı ince zar halkası (yarıçap 1, XZ düzlemi = Godot'ta -Z'ye bakar)
h = Yap()
NR = 40
for i in range(NR + 1):
    a = i / NR * math.tau
    gen = 0.06 + 0.05 * max(0.0, math.sin(a * 3 + 0.4)) + 0.03 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 1.0)))
    for j, (dr, dy) in enumerate(((-gen, 0.0), (0.0, 0.03), (gen, 0.0), (0.0, -0.03))):
        p = Vector((math.cos(a) * (1 + dr), dy, math.sin(a) * (1 + dr)))
        h.nokta(p, abs(dr) / max(gen, 1e-3), 0.85 if j == 2 else 0.1, 0.5, (i / NR, j / 4))
for i in range(NR):
    for j in range(4):
        a, b = i * 4 + j, i * 4 + (j + 1) % 4
        h.F.append((a, b, b + 4, a + 4))
h.A = [1.0 - 0.5 * r for r in h.R]
kur(h, "halka")

print("UCGEN (bölmeden önce)", ucgen_say())
disa_aktar("bubble_clone_technique")
if "--onizle" in sys.argv:
    onizle_su("bubble_clone_technique", "B", yerlesim={"kab": (-3, 0, 1), "zar0": (0, 1, 1), "zar1": (1.5, 1, 1), "zar2": (3, 1, 1), "halka": (6, 0, 1)},
              acilar=[("on", (1, -8, 1.5), (1, 0, 1), 11.0), ("capraz", (-6, -6, 5), (1, 0, 1), 11.0)])
