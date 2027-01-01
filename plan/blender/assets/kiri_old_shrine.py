"""Sarmaşıklı eski küçük tapınak (Kiri, küçük ada): göl içinde düzensiz kayalık adacık (üst kot +2 m, yosunlu çimen
düzlük, kıyıda kaya blokları), sudaki taş iskeleden 11 rıhtlı taş merdivenle çıkılır. Tapınak: taş kaide + basamak,
koyu ahşap küçük hol (kafes ön kapılar), yosun bağlamış yeşil kiremit beşik çatı; duvarlara tırmanan sarmaşık kütleleri,
saçaktan sarkan sarmaşıklar (salınır), ön kirişte shimenawa halatı + zikzak shide kâğıtları (salınır), yanında yosunlu
taş fener (tōrō), adak sandığı, eğik eski çam.
Kaynak: DUNYA_PLANI §4.3 (sarmaşıklı eski tapınak, küçük ada), refs/kiri/Land_of_Water_Island.png (yeşil kayalık
adacıklar), Kiri ıslak taş / yosun dokusu. Orijin = taş iskele önü, su seviyesi z=0; tapınak +Y'de.
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
import _nature as NA
from mathutils import Vector, Matrix, noise

NAME = "kiri_old_shrine"
K.reset()
root = K.root(NAME)
p = KK.pal()
KK.lantern_mat_paper_glow(p)
an = KK.Anim(root, NAME)
rnd = random.Random(12)
BED = -2.5
IZ = 2.0
# ---------------- adacık: düzensiz çokgen kaya kütle + yosun üst
cy = 7.5
pts = []
for k in range(20):
    a = 2 * math.pi * k / 20
    r = 7.0 * (1 + 0.18 * noise.noise(Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, 0.3))))
    pts.append((r * math.cos(a), cy + r * 0.85 * math.sin(a)))
# merdiven kertiği: ön kenarda 2,5 m genişlikte merdivenin oturduğu oyuk
i0 = min(i for i, (x, y) in enumerate(pts) if y < cy and abs(x) < 2.2)
pts = [q for q in pts if not (q[1] < cy and abs(q[0]) < 2.2)]
pts[i0:i0] = [(-2.2, 2.4), (-1.25, 2.0), (-1.25, 5.3), (1.25, 5.3), (1.25, 2.0), (2.2, 2.4)]
K.poly_prism(root, "isle", pts, BED, IZ - 0.15, p["rock"], col=True)
top = [(cx_ * 0.97, cy + (cy_ - cy) * 0.97) for cx_, cy_ in pts]
K.poly_prism(root, "isle_top", top, IZ - 0.16, IZ, p["moss"], col=True)
# su çizgisi ıslak bant
wb = [(x * 1.006, cy + (y - cy) * 1.006) for x, y in pts]
bm = bmesh.new()
lo = [bm.verts.new((x, y, -0.05)) for x, y in wb]; hi = [bm.verts.new((x, y, 0.4)) for x, y in wb]
for i in range(len(wb)):
    j = (i + 1) % len(wb)
    bm.faces.new([lo[i], lo[j], hi[j], hi[i]])
K.mesh_obj(root, "isle_wet", bm, p["wet"])
for k in range(9):
    a = rnd.uniform(0, 2 * math.pi)
    if abs(math.sin(a) + 1) < 0.35:
        continue
    r = 7.3
    NA.rock_obj(root, "boulder%d" % k, (rnd.uniform(1.4, 2.6), rnd.uniform(1.2, 2.2), rnd.uniform(1.4, 2.6)), 50 + k,
                (r * math.cos(a), cy + r * 0.85 * math.sin(a), -0.6), rnd.uniform(0, 3), p["rock"], p["moss"], tile=1.6, sink=0.3)
# ---------------- sudaki taş iskele + merdiven (11 rıht x 0,16 -> +1,76 ... üst kot)
LZ = IZ - 11 * 0.16
K.box(root, "landing", (0, 0.2, (BED + LZ) / 2), (2.6, 2.4, LZ - BED), p["stone"], col=True)
K.box(root, "landing_wet", (0, -1.0, 0.12), (2.62, 0.05, 0.45), p["wet"])
e, zt, yt = KK.stair_run(root, "stair", -1.0, 1.0, 1.4, LZ, 11, p, mat=p["stone"], solid=True)
for s in (-1, 1):
    K.box(root, "cheek%d" % s, (s * 1.12, 1.4 + 11 * 0.34 / 2, (LZ + IZ) / 2), (0.25, 11 * 0.34, IZ - LZ + 0.4), p["stone_dk"], col=True)
# ---------------- tapınak
SY = cy + 1.0
K.box(root, "base", (0, SY, IZ + 0.3), (4.6, 5.4, 0.6), p["stone"], col=True)
K.box(root, "base_step", (0, SY - 2.95, IZ + 0.15), (1.6, 0.5, 0.3), p["stone_dk"], col=True)
HW_, HD = 1.6, 2.0
WZ0, WZ1 = IZ + 0.6, IZ + 3.0
K.box(root, "hall", (0, SY + 0.2, (WZ0 + WZ1) / 2), (2 * HW_, 2 * HD - 0.4, WZ1 - WZ0), p["wood"], col=True)
fr = []
for s in (-1, 1):
    fr.append(K.box(root, "post%d" % s, (s * HW_, SY - HD + 0.2, (WZ0 + WZ1) / 2), (0.2, 0.2, WZ1 - WZ0), p["wood"]))
fr.append(K.box(root, "beam_f", (0, SY - HD + 0.2, WZ1 - 0.1), (2 * HW_ + 0.3, 0.22, 0.2), p["wood"]))
for i in range(9):                          # kafes kapı çıtaları
    x = -HW_ + 0.3 + i * (2 * HW_ - 0.6) / 8
    fr.append(K.box(root, "lat_v%d" % i, (x, SY - HD + 0.36, (WZ0 + WZ1 - 0.3) / 2), (0.04, 0.04, WZ1 - WZ0 - 0.4), p["wood_lt"]))
for j in range(5):
    fr.append(K.box(root, "lat_h%d" % j, (0, SY - HD + 0.36, WZ0 + 0.3 + j * 0.45), (2 * HW_ - 0.5, 0.04, 0.04), p["wood_lt"]))
KK.merge(root, "hall_front", fr)
K.box(root, "hall_dark", (0, SY - HD + 0.42, (WZ0 + WZ1 - 0.3) / 2), (2 * HW_ - 0.5, 0.04, WZ1 - WZ0 - 0.4), p["glass"])
# beşik çatı (mahya Y boyunca), 30°, yosunlu
ov = 0.7
half = HW_ + ov
rise = half * math.tan(math.radians(30))
Lr = half / math.cos(math.radians(30))
RL = 2 * HD + 1.4
for s in (-1, 1):
    K.box(root, "roof%d" % s, (s * half / 2, SY, WZ1 + rise / 2), (Lr, RL, 0.18), p["roof"], col=True, rot=(0, s * math.radians(30), 0))
PH.pipe(root, "ridge", (0, SY - RL / 2, WZ1 + rise + 0.1), (0, SY + RL / 2, WZ1 + rise + 0.1), 0.14, p["roof"], segs=8)
gf = PH.front_prism(root, "gable_f", [(-HW_, WZ1), (HW_, WZ1), (0, WZ1 + rise * HW_ / half)], SY - HD + 0.1, SY - HD + 0.3, p["wood"])
gb = PH.front_prism(root, "gable_b", [(-HW_, WZ1), (HW_, WZ1), (0, WZ1 + rise * HW_ / half)], SY + HD - 0.3, SY + HD - 0.1, p["wood"])
# çatıda yosun yamaları (kiremit üstünde kabarık kütleler)
mb = NA.MB()
for k in range(14):
    s = rnd.choice((-1, 1)); t = rnd.uniform(0.15, 0.95)
    x = s * half * t; z = WZ1 + rise * (1 - t) + 0.12
    y = SY + rnd.uniform(-RL / 2 + 0.3, RL / 2 - 0.3)
    r = rnd.uniform(0.25, 0.55)
    NA.blob(mb, (x, y, z), (r, r * 1.3, r * 0.35), 0.6, k % 2, {}, seed=k, subdiv=1)
mb.build(root, "roof_moss", [p["moss"], p["moss_dk"]], smooth=True)
# duvara tırmanan sarmaşık kütleleri (yan + arka duvar)
mb = NA.MB()
for k in range(26):
    side = rnd.choice(('l', 'r', 'b'))
    zz = WZ0 + rnd.uniform(0.0, 2.2) ** 1.0
    if side == 'b':
        c = (rnd.uniform(-HW_, HW_), SY + HD - 0.15, zz)
        rr = (0.3, 0.12, 0.35)
    else:
        sx = -1 if side == 'l' else 1
        c = (sx * (HW_ + 0.05), SY + rnd.uniform(-HD + 0.4, HD - 0.4), zz)
        rr = (0.12, 0.32, 0.36)
    NA.blob(mb, c, rr, 1.0, k % 2, {}, seed=100 + k, subdiv=1)
mb.build(root, "wall_ivy", [p["leaf"], p["moss_dk"]], smooth=True)
# ---------------- saçaktan sarkan sarmaşıklar (salınır)
k = 0
for s in (-1, 1):
    for yy in (-1.6, -0.2, 1.3):
        topv = Vector((s * (half - 0.15), SY + yy + rnd.uniform(-0.3, 0.3), WZ1 + rise * 0.15 / half * 0 + 0.05))
        v, vp = KK.vine(root, "vine%d" % k, topv, rnd.uniform(1.0, 1.8), 70 + k, p, n=6)
        an.strand("vn%d" % k, v, vp, nb=3, amp=6.0, k=1, lag=0.8, phase=k * 0.9, axis_mix=0.4)
        k += 1
# ---------------- shimenawa + shide
fy = SY - HD + 0.05
a = Vector((-HW_ + 0.1, fy, WZ1 - 0.25)); b = Vector((HW_ - 0.1, fy, WZ1 - 0.25))
rope, rp = A.sag_rope(root, "shimenawa", a, b, 0.25, 0.07, p["rope"], n=16, segs=8)
def zig(nm, top):
    bm = bmesh.new()
    pts = [(0.0, 0.0), (0.09, -0.12), (0.0, -0.24), (0.09, -0.36), (0.0, -0.48)]
    w = 0.07
    rows = []
    for x, z in pts:
        rows.append([bm.verts.new((top.x + x - w / 2, top.y - 0.08, top.z + z)), bm.verts.new((top.x + x + w / 2, top.y - 0.08, top.z + z))])
    for i in range(len(rows) - 1):
        bm.faces.new([rows[i][0], rows[i][1], rows[i + 1][1], rows[i + 1][0]])
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.006)
    return K.mesh_obj(root, nm, bm, p["paper"])
for i, t in enumerate((0.2, 0.5, 0.8)):
    q = a.lerp(b, t); q.z -= 0.25 * 4 * t * (1 - t) + 0.03
    o = zig("shide%d" % i, q)
    an.sway("sd%d" % i, q, [o], amp=(10.0, 6.0), k=(2, 1), phase=(i * 1.7, i))
# halat püskülleri (asılı ip uçları)
for i, t in enumerate((0.33, 0.67)):
    q = a.lerp(b, t); q.z -= 0.25 * 4 * t * (1 - t) + 0.05
    o = PH.pipe(root, "tassel%d" % i, q, q + Vector((0, 0, -0.45)), 0.035, p["rope"], segs=6)
    an.sway("ts%d" % i, q, [o], amp=(6.0, 4.0), k=(1, 1), phase=(i * 2.0 + 0.5, i))
# ---------------- tōrō + adak sandığı + eski çam
tl = Vector((-2.6, SY - 2.8, IZ))
toro = [K.box(root, "toro_base", (tl.x, tl.y, IZ + 0.15), (0.6, 0.6, 0.3), p["stone_dk"]),
        K.cyl(root, "toro_shaft", (tl.x, tl.y, IZ + 0.75), 0.13, 0.9, p["stone"], segs=8),
        K.box(root, "toro_light", (tl.x, tl.y, IZ + 1.42), (0.45, 0.45, 0.42), p["stone"]),
        K.box(root, "toro_win", (tl.x, tl.y - 0.21, IZ + 1.42), (0.22, 0.04, 0.22), p["warm"]),
        K.cyl(root, "toro_roof", (tl.x, tl.y, IZ + 1.78), 0.48, 0.3, p["stone_dk"], segs=6, r2=0.08),
        K.cyl(root, "toro_moss", (tl.x, tl.y, IZ + 1.86), 0.3, 0.12, p["moss"], segs=6, r2=0.08)]
KK.merge(root, "toro", toro)
K.box(root, "toro_col", (tl.x, tl.y, IZ + 1.0), (0.6, 0.6, 2.0), p["stone"]).name = "toro_col-colonly"
K.box(root, "offering", (0, SY - 3.4, IZ + 0.35), (1.0, 0.5, 0.7), p["wood"], col=True)
for i in range(5):
    K.box(root, "off_slat%d" % i, (-0.4 + i * 0.2, SY - 3.4, IZ + 0.71), (0.06, 0.52, 0.03), p["wood_lt"])
tr, tb = KK.tree(root, "pine", (3.4, SY + 1.6, IZ), 5.5, 2.4, 77, p)
an.sway("pine", tb, [tr], amp=(1.5, 1.0), k=(1, 1), phase=(0.3, 1.2), length=1.0)

KK.water_ctx("shrine", -14, 14, -6, 20, z=0.0, bed=BED)
an.build()
KK.finish(root, NAME, an, view=(25, 20), zoom=0.55, aim=(0, SY - 1.5, IZ + 1.5))
