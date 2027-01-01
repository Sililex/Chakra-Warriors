"""Nobori bayrağı: taş ağırlıklı ayağa dikili direk + tepede yatay kol (yokobō); uzun bez üst kenarından kola,
direk yanı kenarından halkalarla (chichi) direğe bağlı. Serbest dış kenar ve alt uç rüzgârda dalgalanır. 4 sn döngü.
Kaynak: dükkân önü nobori bayrakları (refs/konoha_kat dükkân sokakları, festival sahneleri); krem bez + kırmızı kenar + kırmızı daire.
Orijin = direk dibi. Çarpışma: direk + taş ayak (-col); bez yok.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import asset_kit as K
import _prop_anim as A
from mathutils import Vector

NAME = "banner_flag"
N = 240
K.reset()
root = K.root(NAME)
m_pole = K.mat("M_bamboo_dark", (0.45, 0.36, 0.22), rough=0.6)
m_stone = K.mat("M_stone", (0.52, 0.49, 0.45))
m_cloth = K.mat("M_cloth_cream", (0.94, 0.90, 0.80), rough=0.95)
m_red = K.mat("M_cloth_red", (0.78, 0.12, 0.10), rough=0.95)
m_rope = K.mat("M_rope", (0.55, 0.45, 0.32))

PH = 3.5
K.cyl(root, "weight", (0, 0, 0.11), 0.2, 0.22, m_stone, segs=12, col=True)
K.cyl(root, "pole", (0, 0, PH / 2), 0.03, PH, m_pole, segs=10, col=True)
for z in (0.6, 1.4, 2.2, 3.0):   # bambu boğumları
    K.cyl(root, "node%d" % int(z * 10), (0, 0, z), 0.034, 0.025, m_pole, segs=10)
CW, CH = 0.52, 2.3
TOP = PH - 0.12
A.pipe(root, "yokobo", (0, 0, TOP + 0.01), (CW + 0.06, 0, TOP + 0.01), 0.013, m_pole, segs=6)
K.cyl(root, "pole_cap", (0, 0, PH + 0.02), 0.036, 0.04, m_pole, segs=10)

X0 = 0.045   # bez direkten halkaların payı kadar uzak
NR, NB = 6, 3
rig = A.Rig(root, NAME)
rig.bone("root", (0, 0, 0), (0, 0, 0.3), roll_z=(0, -1, 0))
rows = []
for r in range(NR):
    z = TOP - 0.02 - CH * r / (NR - 1)
    rows.append(rig.chain("r%d_" % r, (X0, 0, z), (1, 0, 0), CW, NB, parent="root", roll_z=(0, 0, 1)))
rig.done()

def fn(p):
    a = (TOP - 0.02 - p.z) / (CH / (NR - 1))
    k = (p.x - X0) / (CW / NB)
    return a, k

cloth = A.cloth(root, "cloth", CW, CH, 6, 24, [m_cloth, m_red],
                mat_fn=lambda u, v: 1 if u < 0.16 or v > 0.94 else 0, origin=(X0 + CW / 2, 0, TOP - 0.02), thick=0.005)
parts = [cloth]
m_pink = K.mat("M_cloth_pink", (0.93, 0.62, 0.68), rough=0.95)
m_green = K.mat("M_cloth_green", (0.42, 0.62, 0.36), rough=0.95)
m_stick = K.mat("M_cloth_brown", (0.45, 0.30, 0.18), rough=0.95)
def disc(name, cx, cz, rr, y, mm=m_red):
    bm = bmesh.new(); seg = 20
    c = bm.verts.new((cx, y, cz))
    ring = [bm.verts.new((cx + rr * math.cos(2 * math.pi * k / seg), y, cz + rr * math.sin(2 * math.pi * k / seg))) for k in range(seg)]
    mid = [bm.verts.new((cx + rr * 0.5 * math.cos(2 * math.pi * k / seg), y, cz + rr * 0.5 * math.sin(2 * math.pi * k / seg))) for k in range(seg)]
    for k in range(seg):
        bm.faces.new([c, mid[k], mid[(k + 1) % seg]])
        bm.faces.new([mid[k], ring[k], ring[(k + 1) % seg], mid[(k + 1) % seg]])
    return K.mesh_obj(root, name, bm, mm)
for side, sg in (("f", -1), ("b", 1)):
    yl = lambda lv, sg=sg: (-0.0015 - 0.0015 * lv) if sg < 0 else (0.0065 + 0.0015 * lv)
    y = yl(2)
    # hanami dango amblemi (dango dükkânı): şişte pembe / beyaz / yeşil üç top
    cx = X0 + CW * 0.58
    for k, mm in enumerate((m_pink, m_cloth, m_green)):
        parts.append(disc("dango%s%d" % (side, k), cx, TOP - 0.38 - k * 0.2, 0.095, yl(3 if mm is m_cloth else 2), mm))
    parts.append(disc("ring%s" % side, cx, TOP - 0.58, 0.112, yl(1), m_red))  # beyaz topun kırmızı kenarı
    bmx = bmesh.new()
    vs = [bmx.verts.new((cx + dx, yl(0), z)) for dx, z in ((-0.012, TOP - 0.25), (0.012, TOP - 0.25), (0.012, TOP - 0.95), (-0.012, TOP - 0.95))]
    bmx.faces.new(vs)
    parts.append(K.mesh_obj(root, "stick" + side, bmx, m_stick))
for p in parts:
    rig.bind_grid(p, rows, fn)
# chichi halkaları: direğe sabit (bez kenarı orada kıpırdamaz)
for r in range(7):
    z = TOP - 0.02 - (CH - 0.1) * r / 6
    bpy.ops.mesh.primitive_torus_add(major_radius=0.042, minor_radius=0.006, major_segments=10, minor_segments=4, location=(0.012, 0, z))
    t = bpy.context.object
    for c_ in t.users_collection:
        c_.objects.unlink(t)
    t.name = "chichi%d" % r; t.data.materials.append(m_cloth)
    K._link(t, root)

def pose(f, ph):
    out = {}
    for r, chain in enumerate(rows):
        amp = (r / (NR - 1)) ** 0.8          # üst kenar kola bağlı: 0
        for i, b in enumerate(chain):
            lag = i * 0.9 + r * 0.55          # dışa ve aşağı doğru ilerleyen dalga
            rz = amp * (math.radians(9 + 5 * i) * math.sin(2 * ph - lag) + math.radians(4 + 2 * i) * math.sin(3 * ph - lag * 1.3 + 0.8)) \
                + amp * math.radians(4 if i == 0 else 0)
            rx = amp * math.radians(2 + 2 * i) * math.sin(ph * 2 - lag + 1.0)
            out[b] = (rx, 0, rz)
    return out

rig.animate(N, pose)
A.finish_anim(root, NAME, rig, N, check_frames=(0, 60, 120, 180, 240), view=(20, 10), zoom=0.8)
