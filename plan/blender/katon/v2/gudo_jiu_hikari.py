# Gudō jiù Hikari v2 (Katon rehberi kart 63): gidip hedefte genişleyen, ışık saçıp aynı çekirdekle sahibine geri dönen tek siyah küre.
# Palet O (arayış küresi): kesintisiz eğrisel yüzey, dar kenar ışığı; ince beyaz yarıklar gölgelendiricide (yerel konumdan hücre kenarı).
#   "top"   birim yarıçaplı kesintisiz küre (yarık deseni yerel konumdan; R = 0, G = evre)
#   "iz"    arkada incelen kuyruk (birim boy, -Y geriye; Godot'ta anlık hıza göre döner)
#   "isin"  patlamada dışa saçılan 16 ince ışık iğnesi (birim boy)
#   "pul"   silinen maddenin gri pulları (küçük, yassı, köşeli)
#   "halka" patlama kenarında genişleyen ince halka; "yarik" dokusu: yerde kalan silinmiş, çatlak iz
# Çıkış: godot/data/fx_gudo_jiu_hikari.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(63)


def renkle(o, r=0.0, ton=0.5):
    vc = o.data.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
    for i in range(len(o.data.vertices)):
        vc.data[i].color = (r, 0.37, ton, 1.0)


# ---------------------------------------------------------------- 1) küre (32 x 16 kesintisiz yüzey)
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.0)
o = bpy.context.active_object
o.name = "top"
renkle(o)
bpy.ops.object.shade_smooth()

# ---------------------------------------------------------------- 2) kuyruk: küre arkasından incelerek uzayan, hafif burgulu tüp (birim boy)
pts = [Vector((0.04 * math.sin(i * 0.9) * (i / 9), -1.0 * i / 9, 0.04 * math.cos(i * 0.8) * (i / 9))) for i in range(10)]
tup(pts, lambda u: (0.95 * (1 - u) ** 1.4 + 0.01, 0.95 * (1 - u) ** 1.4 + 0.01), m=12, bas=1.0, ton=0.3, kapa_bas=False, dondur=1.0).kur("iz")

# ---------------------------------------------------------------- 3) ışık iğneleri: merkezden dışa, farklı boy, keskin uç (birim)
s = Yap()
for k in range(16):
    z = random.uniform(-0.6, 0.9)
    a = random.uniform(0, math.tau)
    d = Vector((math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z)).normalized()
    boy = random.uniform(0.55, 1.0)
    pts = [d * (0.15 + boy * i / 5) for i in range(6)]
    s.ekle(tup(pts, lambda u: (0.035 * (1 - u) + 0.003, 0.035 * (1 - u) + 0.003), m=4, bas=1.0, ton=1.0, kapa_bas=False))
s.kur("isin")

# ---------------------------------------------------------------- 4) pul: köşeli yassı kıymık
p = Yap()
kos = [Vector((0.0, 0.0, 0.0)), Vector((0.12, 0.02, 0.0)), Vector((0.08, 0.1, 0.01)), Vector((-0.03, 0.08, -0.01))]
ids = [p.nokta(v, 0.0, 0.2, 0.6, (v.x * 4, v.y * 4)) for v in kos]
p.F.append(tuple(ids))
p.kur("pul")

# ---------------------------------------------------------------- 5) halka (birim yarıçap, ince, yassı)
h = Yap()
h.ekle(tup([Vector((math.cos(i / 40 * math.tau), math.sin(i / 40 * math.tau), 0)) for i in range(41)], lambda u: (0.015, 0.05), m=4, bas=1.0, ton=0.8, kapa_bas=False))
h.kur("halka")

# ---------------------------------------------------------------- yer izi: silinmiş (gri, açık) halka + ışınsal ince çatlaklar
S = 256
px = [0.0] * (S * S * 4)
for yy in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy / S * 2 - 1
        r = math.hypot(x, z); a = math.atan2(z, x)
        i = (yy * S + xx) * 4
        sin_ = 0.7 + 0.06 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 0.5)))
        cat = abs(math.sin(a * 11 + 3 * noise.noise(Vector((x * 2, z * 2, 1.0))))) < 0.04 and r < 0.95
        if r < sin_:
            k = r / sin_
            ton = 0.62 if k > 0.88 else 0.5   # silinmiş, solgun gri (yanık değil)
            px[i:i + 4] = [ton, ton, ton * 1.04, 0.55 if k > 0.88 else 0.32]
        if cat:
            px[i:i + 4] = [0.05, 0.05, 0.06, 0.85]
disa_aktar("gudo_jiu_hikari", {"yarik": (S, px)})
if "--onizle" in sys.argv:
    onizle("gudo_jiu_hikari", "O", yerlesim={"iz": (0, 0, 0), "isin": (3.5, 0, 0), "pul": (6, 0, 0), "halka": (8, 0, 0)},
           acilar=[("yan", (4, -10, 0.5), (4, 0, 0), 11.0)])
