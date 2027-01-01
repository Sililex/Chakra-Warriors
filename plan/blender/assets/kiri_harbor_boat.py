"""Balıkçı teknesi (Kiri limanı): 6,6 m ahşap tekne (eğri omurga, yükselen pruva, bordada kaplama çıtaları, küpeşte,
oturaklar, kıçta kamış örtülü küçük kabin, pruvada fener direği, içinde sarılı ağ + sepet), su çizgisinde koyu ıslak bant.
Suda yüzer: kabarma + yalpa + baş-kıç vurma döngüsü (4 sn). Pruva halatı rıhtım kenarındaki babaya bağlı; halat tekneyle
birlikte gerilip gevşer (halat ucu tekneye, öbür ucu babaya ağırlıklı). Pruva fener direğindeki fener ayrıca sallanır.
Rıhtım kenarı parçası (taş, baba) halatın bağlandığı yer olarak dahil.
Kaynak: DUNYA_PLANI §4.3 (liman: balıkçı tekneleri), refs/kiri/Land_of_Water_Island.png (iskeleye yanaşmış tekneler).
Orijin = tekne orta noktası su seviyesinde (z=0). Tekne X boyunca, pruva +X; rıhtım +Y tarafında.
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
from mathutils import Vector, Matrix

NAME = "kiri_harbor_boat"
K.reset()
root = K.root(NAME)
p = KK.pal()
KK.lantern_mat_paper_glow(p)
an = KK.Anim(root, NAME)
m_hull = KK._tex_or_flat("M_wood_hull", "M_wood", (0.42, 0.30, 0.20), (0.9, 0.85, 0.8), tile=1.5)
m_reed = K.mat("M_reed", (0.66, 0.56, 0.36), rough=0.95)
L2 = 3.3
DRAFT = 0.32
def half_w(u):      # u -1 (kıç) .. 1 (pruva)
    return 0.92 * (1 - max(0.0, u) ** 2.2) ** 0.6 * (0.82 + 0.18 * (1 - max(0.0, -u) ** 2)) + 0.02
def sheer(u):
    return 0.55 + 0.45 * max(0.0, u) ** 2.5 + 0.08 * max(0.0, -u) ** 2
def keel(u):
    return -DRAFT + 0.25 * max(0.0, u) ** 3 + 0.12 * max(0.0, -u) ** 3
NS, NC = 22, 5
bm = bmesh.new()
rows = []
for i in range(NS + 1):
    u = -1 + 2 * i / NS
    x = u * L2
    w = half_w(u); zt = sheer(u); zk = keel(u)
    sec = []
    for side in (-1, 1):
        pts = []
        for j in range(NC + 1):
            t = j / NC
            # yuvarlak sintine: alt köşe yumuşak
            yy = w * math.sin(t * math.pi / 2) ** 0.7
            zz = zk + (zt - zk) * (1 - math.cos(t * math.pi / 2)) ** 0.9
            pts.append((x, side * yy, zz))
        sec.append(pts)
    ring = sec[0][::-1] + sec[1][1:]
    rows.append([bm.verts.new(q) for q in ring])
for i in range(NS):
    a, b = rows[i], rows[i + 1]
    for j in range(len(a) - 1):
        bm.faces.new([a[j], b[j], b[j + 1], a[j + 1]])
# kıç aynası
bm.faces.new(rows[0])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.05)
hull = K.mesh_obj(root, "hull", bm, m_hull, smooth=True)
boat = [hull]
def gun(u, side, dz=0.0, off=0.0):
    return Vector((u * L2, side * (half_w(u) + off), sheer(u) + dz))
# küpeşte + borda kaplama çıtaları + su çizgisi bandı
for side in (-1, 1):
    pts = [gun(-1 + 2 * i / 20, side, 0.02, 0.02) for i in range(21)]
    boat.append(A.tube(root, "gunwale%d" % side, pts, 0.045, p["wood"], segs=6))
    for k, f in enumerate((0.35, 0.7)):
        pts = []
        for i in range(21):
            u = -1 + 2 * i / 20
            zk, zt = keel(u), sheer(u)
            t = f
            yy = half_w(u) * math.sin(t * math.pi / 2) ** 0.7 + 0.025
            zz = zk + (zt - zk) * (1 - math.cos(t * math.pi / 2)) ** 0.9
            pts.append(Vector((u * L2, side * yy, zz)))
        boat.append(A.tube(root, "strake%d_%d" % (side, k), pts, 0.022, p["wood"], segs=5))
    wl = []
    for i in range(21):
        u = -0.97 + 1.94 * i / 20
        zk, zt = keel(u), sheer(u)
        # su çizgisi z=0 civarı: kesit üzerindeki t'yi bul
        best = None
        for q in range(41):
            t = q / 40
            zz = zk + (zt - zk) * (1 - math.cos(t * math.pi / 2)) ** 0.9
            if zz >= -0.02:
                best = t; break
        if best is None:
            continue
        yy = half_w(u) * math.sin(best * math.pi / 2) ** 0.7 + 0.028
        wl.append(Vector((u * L2, side * yy, 0.04)))
    if len(wl) > 2:
        boat.append(A.tube(root, "wetband%d" % side, wl, 0.07, p["wet"], segs=5))
# pruva bodoslaması
boat.append(A.tube(root, "stem", [Vector((L2 * u, 0, keel(u) + (sheer(u) - keel(u)) * 0.0)) for u in (0.7, 0.85, 0.95, 1.0)] + [Vector((L2 + 0.05, 0, sheer(1.0) + 0.12))], 0.06, p["wood"], segs=6))
# oturaklar
for u in (-0.35, 0.05, 0.45):
    boat.append(K.box(root, "thwart%d" % int(u * 100), (u * L2, 0, sheer(u) - 0.18), (0.24, 2 * half_w(u) - 0.08, 0.05), p["wood_lt"]))
boat.append(K.box(root, "floor", (-0.2, 0, keel(0) + 0.12), (L2 * 1.5, 1.0, 0.04), p["wood_lt"]))
# kıç kabini: 4 dikme + kavisli kamış örtü
cab = []
for sx in (-1, 1):
    for sy in (-1, 1):
        cab.append(K.box(root, "cpost%d%d" % (sx, sy), (-2.0 + sx * 0.55, sy * 0.62, sheer(-0.6) + 0.45), (0.06, 0.06, 0.95), p["wood"]))
bmr = bmesh.new()
segs = 8
ra = []
for xx in (-2.65, -1.35):
    ra.append([bmr.verts.new((xx, 0.78 * math.cos(math.pi * k / segs), sheer(-0.6) + 0.9 + 0.32 * math.sin(math.pi * k / segs))) for k in range(segs + 1)])
for k in range(segs):
    bmr.faces.new([ra[0][k], ra[0][k + 1], ra[1][k + 1], ra[1][k]])
bmesh.ops.solidify(bmr, geom=bmr.faces[:], thickness=0.04)
cab.append(K.mesh_obj(root, "cab_roof", bmr, m_reed, smooth=True))
for k in range(1, segs):
    a = math.pi * k / segs
    cab.append(A.tube(root, "cab_rib%d" % k, [Vector((-2.68, 0.79 * math.cos(a), sheer(-0.6) + 0.92 + 0.33 * math.sin(a))), Vector((-1.32, 0.79 * math.cos(a), sheer(-0.6) + 0.92 + 0.33 * math.sin(a)))], 0.012, p["wood"], segs=4))
boat += cab
# içindekiler: sarılı ağ (simit halkalar) + sepet + kürek
for k in range(4):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.32 - k * 0.05, minor_radius=0.06, major_segments=14, minor_segments=5, location=(0.6, 0.1, keel(0.2) + 0.2 + k * 0.08))
    t = bpy.context.object
    for c_ in t.users_collection:
        c_.objects.unlink(t)
    t.name = "netcoil%d" % k; t.data.materials.append(p["net"]); K._link(t, root); boat.append(t)
boat.append(A.lathe(root, "basket", [(0.18, 0), (0.24, 0.3), (0.26, 0.33), (0.0, 0.05)], K.mat("M_straw", (0.72, 0.60, 0.38)), segs=10, center=(-0.6, -0.35, keel(-0.2) + 0.14)))
boat.append(PH.beam(root, "oar", Vector((-1.0, 0.65, sheer(-0.3) + 0.05)), Vector((1.4, 0.55, sheer(0.4) - 0.05)), 0.05, 0.04, p["wood_lt"]))
boat.append(K.box(root, "oar_blade", (1.55, 0.55, sheer(0.4) - 0.07), (0.45, 0.16, 0.02), p["wood_lt"]))
# pruva babası (halat bağı) + fener direği
cleat = gun(0.8, 0, 0.05)
boat.append(K.cyl(root, "cleat", (cleat.x - 0.1, 0.0, cleat.z), 0.05, 0.16, p["iron"], segs=6))
mast_b = Vector((L2 * 0.62, 0, keel(0.62) + 0.1))
mast_t = mast_b + Vector((0.25, 0, 2.2))
boat.append(PH.pipe(root, "lamp_mast", mast_b, mast_t, 0.04, p["wood"], segs=6))
boat.append(PH.beam(root, "lamp_arm", mast_t, mast_t + Vector((0.45, 0, -0.05)), 0.04, 0.04, p["wood"]))
hull_m = A.merge(root, "boat", boat)
# ---------------- rıhtım kenarı parçası + baba
QY = 2.3
K.courses(root, "quay", (0, QY + 1.0, (-2.5 + 1.2) / 2), (7.0, 2.0, 3.7), p["stone"], p["stone_dk"], block=(0.9, 0.45), axis='X', seed=4)
K.box(root, "quay_col", (0, QY + 1.0, (-2.5 + 1.2) / 2), (7.0, 2.0, 3.7), p["stone"]).name = "quay_col-colonly"
K.box(root, "quay_wet", (0, QY - 0.02, 0.15), (7.02, 0.05, 0.5), p["wet"])
B = Vector((2.6, QY + 0.45, 1.2))
K.cyl(root, "bollard", (B.x, B.y, B.z + 0.25), 0.14, 0.5, p["iron"], segs=10, col=True)
K.cyl(root, "bollard_top", (B.x, B.y, B.z + 0.52), 0.19, 0.08, p["iron"], segs=10)
KK.moss_strip(root, "qmoss", (-3.5, QY - 0.05), (3.5, QY - 0.05), (0, -1, 0), 0.4, 0.5, 2, p["moss_dk"], n=12)
# halat: baba -> pruva babası (sarkık)
ra_ = B + Vector((0, 0, 0.3)); rb_ = Vector((cleat.x - 0.1, 0.0, cleat.z + 0.06))
rope, rpts = A.sag_rope(root, "rope", ra_, rb_, 0.35, 0.02, p["rope"], n=18, segs=5)
# ---------------- iskelet: anchor (sabit), boat (yüzme), lamp (pruva feneri)
BOAT_C = Vector((0, 0, 0))
an.rigid("anchor", ra_, [], tail=ra_ + Vector((0, 0.3, 0)))
an.rigid("boat", BOAT_C, [hull_m], tail=BOAT_C + Vector((0, 0.5, 0)))
lamp_top = mast_t + Vector((0.42, 0, -0.08))
lo = KK.merge(root, "lamp", A.chochin(root, "lampc", lamp_top, 0.36, 0.14, p["paper"], p["iron"]))
an.bone("lamp", lamp_top, lamp_top + Vector((0, 0, -0.3)), parent="boat", roll=(0, 1, 0))
an.binds.append(("rigid", lo, "lamp"))
seg = (rb_ - ra_)
def rope_w(q):
    t = max(0.0, min(1.0, (q - ra_).dot(seg) / seg.length_squared))
    w = t ** 1.6
    return {"boat": w, "anchor": 1.0 - w}
an.weights(rope, rope_w)
def pose(f, ph, out):
    heave = 0.05 * math.sin(ph) + 0.015 * math.sin(3 * ph + 0.7)
    roll = math.radians(2.8) * math.sin(ph + 0.9) + math.radians(0.8) * math.sin(2 * ph)
    pitch = math.radians(1.2) * math.sin(2 * ph + 0.3)
    drift = 0.04 * math.sin(ph + 2.0)       # halat boşunda hafif yanal kayma
    out["boat"] = {'rot': (roll, -pitch, 0.0), 'loc': (0.0, drift, heave)}
    out["anchor"] = (0.0, 0.0, 0.0)
    out["lamp"] = (math.radians(5) * math.sin(ph + 1.8), 0.0, math.radians(7) * math.sin(ph + 0.2))
an.pose(pose)

KK.water_ctx("boat", -7, 7, -5, 4, z=0.0, bed=-2.5)
an.build()
KK.finish(root, NAME, an, view=(-30, 18), zoom=0.7, aim=(0, 0.5, 0.5))
