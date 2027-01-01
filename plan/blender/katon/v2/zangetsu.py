# Zangetsu v2 (Katon rehberi kart 64): yakın darbeyle rakibe yapışan ve üstünde büyüyen karanlık odak.
# Palet O. Gudō jiù Hikari'den ayrı biçimler:
#   "top"    birim yarıçaplı, ikosahedral (kesintisiz) küre: hedefin göğüs kemiğine yapışır, nabızla büyür (ışık hilali gölgelendiricide)
#   "hilal"  vuruş şeridi: kol tabanından uca gerilen tek, incelen yay (birim yarıçap, 110°; Godot'ta gerçek kol örneklerine)
#   "halka"  patlamadan sonra dışa dağılan soluk, kesik halka (birim yarıçap)
#   "pul"    nabız atımında kopan ince silinme kıymığı
# Çıkış: godot/data/fx_zangetsu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(64)

bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0, calc_uvs=False)
o = bpy.context.active_object
o.name = "top"
vc = o.data.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
for i in range(len(o.data.vertices)):
    vc.data[i].color = (0.0, 0.61, 0.5, 1.0)
uv = o.data.uv_layers.new(name="UV")
for lp in o.data.loops:
    co = o.data.vertices[lp.vertex_index].co
    uv.data[lp.index].uv = (0.5 + math.atan2(co.y, co.x) / math.tau, 0.5 + co.z * 0.5)
bpy.ops.object.shade_smooth()

# vuruş yayı: ortası kalın, iki ucu sivri, iç kenarı keskin (yassı şerit). Yay XY düzleminde, +X taban yönü.
y = Yap()
N = 18
ic = []; dis = []; ust = []
for i in range(N + 1):
    u = i / N
    a = math.radians(-55 + 110 * u)
    kal = 0.2 * math.sin(math.pi * u) ** 0.8 + 0.004
    pi_ = Vector((math.cos(a), math.sin(a), 0)) * (1.0 - kal)
    pd = Vector((math.cos(a), math.sin(a), 0)) * (1.0 + kal * 0.35)
    ic.append(y.nokta(pi_, u, 0.2, 0.25, (u, 0.0)))
    dis.append(y.nokta(pd, u, 0.2, 0.85, (u, 1.0)))
for i in range(N):
    y.F.append((ic[i], ic[i + 1], dis[i + 1], dis[i]))
y.kur("hilal")

h = Yap()
for k in range(6):   # kesik halka: altı ayrı yay
    a0 = k / 6 * math.tau + 0.1
    pts = [Vector((math.cos(a0 + 0.8 * j / 7), math.sin(a0 + 0.8 * j / 7), 0)) for j in range(8)]
    h.ekle(tup(pts, lambda u: (0.012, 0.06 * math.sin(math.pi * u) + 0.005), m=4, bas=1.0, ton=0.75))
h.kur("halka")

p = Yap()
kos = [Vector((0.0, 0.0, 0.0)), Vector((0.09, -0.02, 0.0)), Vector((0.11, 0.06, 0.0)), Vector((0.02, 0.05, 0.0))]
ids = [p.nokta(v, 0.0, 0.5, 0.55, (v.x * 5, v.y * 5)) for v in kos]
p.F.append(tuple(ids))
p.kur("pul")

disa_aktar("zangetsu")
if "--onizle" in sys.argv:
    onizle("zangetsu", "O", yerlesim={"hilal": (3, 0, 0), "halka": (6, 0, 0), "pul": (8, 0, 0)}, acilar=[("ust", (4, 0, 10), (4, 0, 0), 10.0)])
