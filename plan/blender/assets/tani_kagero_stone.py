"""TANI — Kagerō Taşı (cities2.txt: "7 Kagerō Taşı", yarığın üst mahallesinde simge taş). Kanon görseli yok -> köy simgesi
olarak kutsal dikili taş düzeni (Japon iwakura geleneği: şimenava ipi + şide kâğıtları, taş fenerler, arınma teknesi).
"Kagerō" (sıcak hava titremesi): yarığa vuran sıcak rüzgârda ısınan koyu, cilalı yüzlü dikili taş.
Düzen: 7×7 m taş platform, 3 rıhtlı (0,16 / 0,34) basamak dört yanda; ortada 4,2 m dikili taş (tabanı platforma gömülü,
kendi taş yatağında), beline şimenava ipi + 5 şide (zikzak kâğıt) şeridi; önde iki taş fener (ışık odası emissive),
yanda bambu oluklu taş arınma teknesi (oluktan su damlar, teknede halka).
Hareket: şide şeritleri ve ip püskülleri sıcak rüzgârda dalgalanır, oluktan damla düşer.
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
import _rural_kit as RK
import _small_kit2 as S

NAME = "tani_kagero_stone"
root, P, an, cx = S.setup(NAME, 'kaya')
S.village(P, 'tani')
P['drop'] = K.mat("M_water_drop", (0.55, 0.80, 0.90), rough=0.05)
st, sd = P['stone'], P['stone_dk']
H = 0.48                     # platform üstü (3 × 0,16)
HW = 3.5

# ---------------------------------------------------------------- platform + dört yanda 3 rıhtlı basamak (kademeli bordür)
for i in range(3):
    o = HW + 0.34 * (2 - i) + 0.0
    RK.block(root, "tier%d" % i, -o - 0.34 * 0 , o, -o, o, 0.0, 0.16 * (i + 1), st if i % 2 == 0 else sd)
# üst döşeme taşları (derz)
rnd = random.Random(4)
for i in range(5):
    for j in range(5):
        K.box(root, "pv%d_%d" % (i, j), (-HW + 0.7 + i * 1.4, -HW + 0.7 + j * 1.4, H + 0.015), (1.36, 1.36, 0.03), st if rnd.random() > 0.3 else sd)
S.colonly(root, "plat_top", (0, 0, H - 0.1), (2 * HW, 2 * HW, 0.2))
for s_, yaw in ((0, 0), (1, 90), (2, 180), (3, 270)):
    a = math.radians(yaw)
    d = Vector((math.sin(a), -math.cos(a), 0))
    rgt = Vector((math.cos(a), math.sin(a), 0))
    # rampa çarpışması: platform kenarından 3 basamak aşağı (her yan)
    p_in = d * HW; p_out = d * (HW + 3 * 0.34)
    bm = bmesh.new()
    w = 2 * HW + 2 * 0.34 * 3
    pts = [p_out - rgt * w / 2, p_out + rgt * w / 2, p_in + rgt * w / 2, p_in - rgt * w / 2]
    vt = [bm.verts.new((p.x, p.y, z)) for p, z in zip(pts, (0.0, 0.0, H, H))]
    vb = [bm.verts.new((p.x, p.y, -0.3)) for p in pts]
    bm.faces.new(vt); bm.faces.new(vb[::-1])
    for e in range(4):
        f = (e + 1) % 4
        bm.faces.new([vt[e], vb[e], vb[f], vt[f]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("ramp%d" % s_); bm.to_mesh(me); bm.free()
    K._link(bpy.data.objects.new("ramp%d-colonly" % s_, me), root)

# ---------------------------------------------------------------- dikili taş (yatağına gömülü) + cilalı ön yüz
bed = K.cyl(root, "stone_bed", (0, 0.6, H + 0.2), 1.15, 0.4, sd, segs=10, col=True)
monolith = S.rock_mass(root, "kagero", (0, 0.6, H + 2.1), (1.5, 0.95, 4.4), K.mat("M_tani_kagero_dark", (0.30, 0.27, 0.26), rough=0.35),
                       seed=21, sub=3, rough=0.08, bottom=H + 0.1)
# cilalı yüz (ön, -Y): ince levha, taşın içine oturur
face = S.rock_mass(root, "kagero_face", (0, 0.27, H + 2.2), (1.0, 0.12, 2.6), K.mat("M_tani_kagero_polish", (0.42, 0.36, 0.30), rough=0.12, metal=0.15),
                   seed=22, sub=2, rough=0.05, col=False)
# şimenava: taşın beline sarılı kalın ip (elips halka) + ön düğüm + iki püskül
zr = H + 2.75
pts = [Vector((0.86 * math.cos(2 * math.pi * k / 20), 0.6 + 0.56 * math.sin(2 * math.pi * k / 20), zr + 0.05 * math.sin(4 * math.pi * k / 20))) for k in range(21)]
A.tube(root, "shimenawa", pts, 0.085, P['rope'], segs=8)
pts2 = [Vector((0.86 * math.cos(2 * math.pi * k / 20 + 0.15), 0.6 + 0.56 * math.sin(2 * math.pi * k / 20 + 0.15), zr - 0.1)) for k in range(21)]
A.tube(root, "shimenawa2", pts2, 0.05, P['rope'], segs=6)
K.box(root, "knot", (0, 0.02, zr - 0.02), (0.36, 0.16, 0.24), P['rope'])
for s2 in (-1, 1):
    tas = K.cyl(root, "tassel%d" % s2, (s2 * 0.16, -0.02, zr - 0.38), 0.05, 0.55, P['rope'], segs=6, r2=0.09)
    an.sway("tassel%d" % s2, (s2 * 0.16, -0.02, zr - 0.1), [tas], amp=(7.0, 4.0), k=(1, 1), phase=(s2 * 0.8, 0.3), length=0.5)
# şide (zikzak kâğıt): 5 şerit, ipin önünde ve yanlarında; her biri 4 basamaklı zikzak gerçek ince levha
paper = K.mat("M_tani_shide", (0.97, 0.96, 0.92), rough=0.8)
for i, ang in enumerate((-1.9, -1.25, -0.6, 0.0, 0.6)):
    a = -math.pi / 2 + ang * 0.75
    top = Vector((0.9 * math.cos(a), 0.6 + 0.62 * math.sin(a), zr - 0.05))
    bm = bmesh.new()
    zz = 0.0
    for k in range(4):
        off = 0.05 if k % 2 else -0.05
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Vector((off, 0, -0.08 - 0.13 * k))) @ Matrix.Diagonal(Vector((0.12, 0.006, 0.12, 1))))
        if k < 3:
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Vector((0.0, 0, -0.145 - 0.13 * k))) @ Matrix.Diagonal(Vector((0.04, 0.006, 0.03, 1))))
    tang = math.atan2(math.cos(a) * 0.62, -math.sin(a) * 0.9)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(top) @ Matrix.Rotation(tang, 4, 'Z'), verts=bm.verts)
    o = S.obj_from_bm(root, "shide%d" % i, bm, paper)
    an.strand("shide%d_" % i, o, [top, top + Vector((0, 0, -0.27)), top + Vector((0, 0, -0.56))], nb=2, amp=13.0, k=1, lag=0.9, phase=i * 1.1)

# ---------------------------------------------------------------- taş fenerler (iki)
def toro(tag, x, y):
    K.box(root, tag + "_base", (x, y, H + 0.12), (0.7, 0.7, 0.24), sd, col=True)
    K.cyl(root, tag + "_post", (x, y, H + 0.75), 0.14, 1.0, st, segs=8, col=True)
    K.box(root, tag + "_plat", (x, y, H + 1.3), (0.6, 0.6, 0.12), sd)
    K.box(root, tag + "_light", (x, y, H + 1.55), (0.4, 0.4, 0.38), st)
    for s2 in (-1, 1):
        K.box(root, tag + "_win%d" % s2, (x, y + s2 * 0.2, H + 1.56), (0.2, 0.02, 0.2), P['warm'])
        K.box(root, tag + "_winx%d" % s2, (x + s2 * 0.2, y, H + 1.56), (0.02, 0.2, 0.2), P['warm'])
    bm = bmesh.new()
    v = [bm.verts.new((x + a, y + b, H + 1.74)) for a, b in ((-0.46, -0.46), (0.46, -0.46), (0.46, 0.46), (-0.46, 0.46))]
    t = bm.verts.new((x, y, H + 2.05))
    bm.faces.new(v[::-1])
    for e in range(4):
        bm.faces.new([v[e], v[(e + 1) % 4], t])
    S.obj_from_bm(root, tag + "_roof", bm, sd)
    K.cyl(root, tag + "_fin", (x, y, H + 2.12), 0.07, 0.16, st, segs=6)


toro("toro_l", -2.2, -2.0)
toro("toro_r", 2.2, -2.0)

# ---------------------------------------------------------------- arınma teknesi + bambu oluk (damla)
bx, by = 2.4, 1.8
K.box(root, "basin", (bx, by, H + 0.35), (1.1, 0.7, 0.7), st, col=True)
K.box(root, "basin_water", (bx, by, H + 0.66), (0.9, 0.5, 0.03), P['water'])
for s2 in (-1, 1):
    K.box(root, "basin_rim%d" % s2, (bx, by + s2 * 0.3, H + 0.71), (1.1, 0.1, 0.06), st)
    K.box(root, "basin_rimx%d" % s2, (bx + s2 * 0.5, by, H + 0.71), (0.1, 0.7, 0.06), st)
K.box(root, "spout_post", (bx + 0.85, by, H + 0.55), (0.14, 0.14, 1.1), P['wood_dk'], col=True)
PH.pipe(root, "spout", (bx + 0.85, by, H + 1.05), (bx + 0.15, by, H + 0.98), 0.045, K.mat("M_bamboo", (0.62, 0.66, 0.38), rough=0.6), segs=8)
dr = KK.Drips(an, P, name="drip")
dr.add((bx + 0.16, by, H + 0.94), H + 0.68, n=2, k=2)
K.box(root, "ladle", (bx - 0.2, by - 0.22, H + 0.76), (0.4, 0.03, 0.03), P['bamboo'] if 'bamboo' in P else P['wood_lt'])

# platform köşelerinde çakıl / ot öbekleri
for i, (x, y) in enumerate(((-4.3, 4.3), (4.3, 4.3), (-4.3, -4.3), (4.3, -4.3))):
    RK.bush(root, "bush%d" % i, (x, y, 0.0), 0.45, P, seed=i, n=2)

RK.figure(cx, "fig_front", 0.9, -2.6, H)
RK.figure(cx, "fig_step", -3.0, -4.6, 0.0)
RK.finish(root, NAME, an, view=(30, 16), zoom=0.75, details=(
    ("detail_shide", (1.6, -3.4, H + 3.0), (0.0, 0.4, H + 2.5), 35),
    ("detail_basin", (4.8, -0.5, H + 1.6), (bx, by, H + 0.8), 35),
))
