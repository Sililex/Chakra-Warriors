# Doton: Iwadeppō no Jutsu v2 (Doton rehberi kart 072): ağızdan çıkıp uçarken BÜYÜYEN üç sert kaya. Palet T.
# Kaya altı kama parçadan kurulur (tas_yuz0..5): her biri merkezden dışa bir yüz; birlikte tek kapalı kaya (r ~0.95 = oyundaki son
# çarpışma yarıçapı, burun +Y = uçuş yönü, Godot -Z). Oyunda yüzler büyürken dışa açılıp kapanır; isabette ayrı ayrı saçılır.
# tas_centik: isabet noktasında kalan sert çentik (kırık dudaklı küçük çukur, yüzey normaline göre döner).
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/doton/v2")
from v2_kit import *
from d65_yardim import *
import bmesh
from mathutils import Vector

ID = "doton_iwadeppo_no_jutsu"
basla(72)
rnd = random.Random(72)

# kaya: burnu öne (+Y) sivri, arkası küt; seyrek nokta → geniş düzlemler
pts = []
for i in range(22):
    u = rnd.uniform(-1, 1); a = rnd.uniform(0, math.tau)
    r = math.sqrt(1 - u * u)
    pts.append(Vector((math.cos(a) * r * 0.8, u * 0.95, math.sin(a) * r * 0.72)))
pts += [Vector((0.05, 1.12, 0.05)), Vector((-0.1, -0.85, 0.0)), Vector((0.5, 0.4, 0.5)), Vector((-0.55, 0.3, -0.4))]

YON = [Vector((1, 0.1, 0.05)), Vector((-1, -0.05, 0.1)), Vector((0.05, 1, 0.05)), Vector((-0.1, -1, 0.0)), Vector((0.1, 0.05, 1)), Vector((-0.05, 0.1, -1))]
YON = [y.normalized() for y in YON]


def kama(i):
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts[:])
    for j in range(len(YON)):
        if j == i:
            continue
        no = (YON[j] - YON[i]).normalized()
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        r = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=no, clear_outer=True)
        kenar = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if kenar:
            bmesh.ops.holes_fill(bm, edges=kenar, sides=0)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(4), verts=bm.verts[:], edges=bm.edges[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    d = YON[i]
    def rf(p, n, ph):
        ic = abs(n.dot(p)) < 0.03 and not ph   # kesit yüzü merkezden geçer → iç kırık yüz
        r = 0.08 if ic else 0.55 + 0.45 * min(1.0, p.length / 0.95)    # iç kırık yüzler koyu
        g = 0.82 if ph else (0.7 if n.z > 0.6 and not ic else 0.3)
        return (r, g, i / 6.0, 0.3 + 0.6 * (1 - min(1.0, p.length)))
    return sert_bm("tas_yuz%d" % i, bm, pah=0.035, renk_fn=rf)


for i in range(6):
    kama(i)

# çentik: kırık dudaklı küçük sert çukur (yerel +Z yüzey normali)
alt = []; ust = []
for i in range(7):
    a = i / 7 * math.tau + rnd.uniform(-0.2, 0.2)
    rr = 0.55 * (0.8 + 0.35 * rnd.random())
    alt.append(Vector((math.cos(a) * rr * 1.1, math.sin(a) * rr * 1.1, -0.2)))
    ust.append(Vector((math.cos(a) * rr, math.sin(a) * rr, 0.08 + rnd.uniform(0, 0.06))))
bm = prizma_bm(alt, ust)
ust_yuz = [f for f in bm.faces if all(v.co.z > 0.0 for v in f.verts)]
r = bmesh.ops.inset_region(bm, faces=ust_yuz, thickness=0.16, depth=-0.14)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
def rf_c(p, n, ph):
    ic = p.z < 0.02 and p.xy.length < 0.42
    return (0.05 if ic else 0.5 + 0.5 * min(1.0, (p.z + 0.2) / 0.3), 0.82 if ph else (0.68 if n.z > 0.7 and not ic else 0.3), 0.5, 0.5)
sert_bm("tas_centik", bm, pah=0.03, renk_fn=rf_c)

for ob in bpy.context.scene.objects:
    if ob.type == 'MESH':
        print("UCGEN", ob.name, say(ob))
disa_aktar(ID)

if "--onizle" in sys.argv:
    # solda kapalı kaya, sağda açılan yüzler
    for i in range(6):
        o = bpy.data.objects["tas_yuz%d" % i]
        o.location = (-1.6, 0, 1.2)
        k = o.copy(); bpy.context.scene.collection.objects.link(k)
        k.location = Vector((1.6, 0, 1.2)) + YON[i] * 0.35
        k.scale = (0.7, 0.7, 0.7)
    bpy.data.objects["tas_centik"].location = (4.2, 0, 0.0)
    onizle_d(ID, "dT", acilar=[("on", (0, -12, 1.4), (1, 0, 1.0), 8.0), ("yan", (12, 0, 1.4), (0, 0, 1.0), 6.0),
                               ("omuz", (-4, -8, 5), (1, 0, 0.8), 8.0), ("ust", (1, 0, 12), (1, 0, 0), 8.0)])
