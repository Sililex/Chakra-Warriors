"""YU prop: KIRMIZI KEMER KÖPRÜ + SICAK SU DERESİ — Kaynak: refs/villages_small/yu/Yugakure.PNG (köy içinde kırmızı köprüler ve
vermilyon korkuluklar), cities2 Yu: açık taş oluklar. Mantık: kaynaklardan gelen sıcak su taş duvarlı dereden akar
(yukarı uç -> aşağı uç, akış yönü tek), köprü iki yakadaki taş ayaklara oturur, kemerin altından su geçer; korkuluk 1,1 m,
uçlarında bronz giboshi başlıkları. Yürüme yüzeyi kemer boyunca eğimli çarpışma (dik değil: en çok ~14°).
Hareket: akan su (köpük çizgileri), iki köprü feneri.
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
import _rural_kit as RK
import _small_kit as S

NAME = "yu_red_bridge"
K.reset()
root = K.root(NAME)
P = S.pal('yu')
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)

# dere: X boyunca akar (+X'ten -X'e), yataklar Y = ±1.6
CW = 3.2
L = 9.0
ZB = -1.1
RK.block(root, "bed", -L, L, -CW / 2, CW / 2, ZB - 0.2, ZB, P['stone_dk'])
for s in (-1, 1):
    RK.block(root, "bank%d" % s, -L, L, s * CW / 2 - (0.6 if s < 0 else 0.0), s * CW / 2 + (0.6 if s > 0 else 0.0), ZB, 0.0, P['stone'])
    RK.stone_face(root, "bf%d" % s, (-L, s * CW / 2), (L, s * CW / 2), ZB, 0.0, P['stone_dk'], out=(0, -s), seed=4 + s)
random.seed(3)
for i in range(6):
    RK.rock(root, "brk%d" % i, (-L + 1.5 + i * 3.0, (random.random() - 0.5) * 1.6, ZB + 0.1), 0.25 + random.random() * 0.15, P['stone_dk'], seed=20 + i)
bm = bmesh.new(); nx, ny = 12, 3
WZ = ZB + 0.35
vs = [[bm.verts.new((-L + 2 * L * i / nx, -CW / 2 + CW * j / ny, WZ)) for i in range(nx + 1)] for j in range(ny + 1)]
for j in range(ny):
    for i in range(nx):
        bm.faces.new([vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]])
w = K.mesh_obj(root, "stream", bm, P['hotw'])
RK.ripple(an, "rp", w, -L, L, -CW / 2, CW / 2, WZ, nx=4, ny=2, amp=0.015, k=2)
S.flow(an, "fl", [(L, 0.0, WZ + 0.005), (-L, 0.0, WZ + 0.005)], P, w=CW - 0.3, lanes=(-0.6, -0.2, 0.2, 0.6), per_lane=5, k=3, side=(0, 0, 1),
       th=0.0, body=False)
# ---------------------------------------------------------------- köprü (Y boyunca), kemer
BW = 2.0
SPAN = CW + 2 * 0.6 + 1.6           # ayaktan ayağa
RISE = 0.55
N = 16
y0, y1 = -SPAN / 2, SPAN / 2


def arc_z(y):
    t = (y - y0) / (y1 - y0)
    return RISE * math.sin(math.pi * t)


for s in (-1, 1):       # taş ayaklar (abutment)
    RK.block(root, "abut%d" % s, -BW / 2 - 0.3, BW / 2 + 0.3, s * (CW / 2 + 0.6) - (0.8 if s < 0 else 0.0), s * (CW / 2 + 0.6) + (0.8 if s > 0 else 0.0), ZB, 0.05, P['stone_dk'])
for i in range(N):
    ya = y0 + (y1 - y0) * i / N; yb = y0 + (y1 - y0) * (i + 1) / N
    za, zb = arc_z(ya), arc_z(yb)
    PH.beam(root, "plank%d" % i, (0.0, ya, za + 0.05), (0.0, yb, zb + 0.05), BW, 0.1, P['cedar_lt'])
    for s in (-1, 1):
        PH.beam(root, "girder%d_%d" % (s, i), (s * (BW / 2 - 0.1), ya, za - 0.2), (s * (BW / 2 - 0.1), yb, zb - 0.2), 0.18, 0.3, P['vermil'])
# yürüme çarpışması: iki eğimli rampa (kemer yarıları) + tepe
K.ramp_col(root, "ramp_a", -BW / 2, BW / 2, y0, 0.0, 0.1, RISE + 0.1, thick=0.3)
K.ramp_col(root, "ramp_b", -BW / 2, BW / 2, y1, 0.0, 0.1, RISE + 0.1, thick=0.3)
# kemer altı dikmeler (su dışında, ayaklara)
for s in (-1, 1):
    for yy in (y0 + 0.5, y1 - 0.5):
        K.box(root, "leg%d_%d" % (s, int(yy * 10)), (s * (BW / 2 - 0.1), yy, (ZB + arc_z(yy)) / 2), (0.2, 0.2, arc_z(yy) - ZB), P['vermil'], col=True)
# korkuluk: kemeri izler (vermilyon), uçlarda giboshi
for s in (-1, 1):
    x = s * (BW / 2 + 0.02)
    pts = [(x, y0 + (y1 - y0) * k / 8, arc_z(y0 + (y1 - y0) * k / 8) + 0.1) for k in range(9)]
    for k, (px, py, pz) in enumerate(pts):
        K.box(root, "rp%d_%d" % (s, k), (px, py, pz + 0.55), (0.12, 0.12, 1.1), P['vermil'])
    for k in range(8):
        a, b = pts[k], pts[k + 1]
        PH.beam(root, "rt%d_%d" % (s, k), (a[0], a[1], a[2] + 1.05), (b[0], b[1], b[2] + 1.05), 0.1, 0.08, P['vermil'])
        PH.beam(root, "rm%d_%d" % (s, k), (a[0], a[1], a[2] + 0.55), (b[0], b[1], b[2] + 0.55), 0.06, 0.06, P['vermil'])
    PH.rail_col(root, "rcol%d" % s, [(x, y0, 0.1), (x, 0.0, RISE + 0.1), (x, y1, 0.1)], h=1.1)
    for k in (0, 8):
        px, py, pz = pts[k]
        A.lathe(root, "gibo%d_%d" % (s, k), [(0.0, 0.0), (0.08, 0.0), (0.09, 0.06), (0.06, 0.12), (0.02, 0.2), (0.0, 0.24)], P['bronze'], segs=10,
                center=(px, py, pz + 1.1))
# fenerler (köprü başlarında taş kaideli)
for i, (s, yy) in enumerate(((-1, y0 - 0.8), (1, y1 + 0.8))):
    x = s * (BW / 2 + 0.7)
    K.box(root, "lpost%d" % i, (x, yy, 1.1), (0.14, 0.14, 2.2), P['cedar'], col=True)
    PH.beam(root, "larm%d" % i, (x, yy, 2.1), (x - s * 0.6, yy, 2.1), 0.06, 0.06, P['cedar'])
    KK.hang_lantern(an, root, "lan%d" % i, (x - s * 0.55, yy, 2.07), P, r=0.16, h=0.45, phase=i * 1.9)
S.plant(root, NAME, "flora_egrelti_A", (4.0, CW / 2 + 1.2, 0.0), scale=0.7)
S.plant(root, NAME, "flora_egrelti_A", (-4.5, -CW / 2 - 1.2, 0.0), scale=0.7)

RK.figure(cx, "fig_top", 0.4, 0.0, RISE + 0.15)
RK.figure(cx, "fig_end", 1.8, y1 + 1.4, 0.0)
PH.ground_at(ZB - 0.4)
S.ctx_ground(cx, -40, 40, -40, 40, [(-L, L, -CW / 2 - 0.6, CW / 2 + 0.6)])
RK.finish(root, NAME, an, view=(35, 20), zoom=0.85, details=(
    ("detail_arch", (5.0, -1.5, 0.6), (0.0, 0.0, 0.0), 30),
))
