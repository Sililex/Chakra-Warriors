"""OTO prop: BAKIR MENFEZ (yer altı kentin hava bacası) — cities2: "bakır menfez"; DUNYA_PLANI 8.3: yer altı koridorları,
yüzeyde pirinç tarlaları. Mantık: tarla seti (sedde) içinden çıkan bazalt bilezikli hava kuyusu -> 3,2 m bakır boru (perçinli
bilezikler, yeşil pas) -> üstte rüzgâra dönen dirsekli başlık (ağzı rüzgâraltına bakar, kuyruk kanadı rüzgârı tutar) ->
yağmur girmez. Dibinde bakım kapağı ve demir basamak halkaları (bakımcı tırmanır). Seddeye üç gergi teli.
Hareket: başlık + kanat rüzgârla ±35° döner (yavaş, iki yöne), gergi bezleri (mor uyarı şeritleri) dalgalanır.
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

NAME = "oto_vent"
K.reset()
root = K.root(NAME)
P = S.pal('oto')
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)

# sedde (tarla seti) + bazalt bilezik
K.side_prism(root, "bund", [(-2.2, 0.0), (-0.9, 0.55), (0.9, 0.55), (2.2, 0.0)], -2.5, 2.5, P['grass'], col=True)
K.cyl(root, "collar", (0.0, 0.0, 0.7), 0.6, 0.5, P['basalt'], segs=12, col=True)
K.cyl(root, "collar_top", (0.0, 0.0, 0.97), 0.66, 0.08, P['basalt_lt'], segs=12)
ZT = 4.1
PH.pipe(root, "pipe", (0.0, 0.0, 0.9), (0.0, 0.0, ZT), 0.24, P['copper'], segs=12, col=True)
for i, z in enumerate((1.3, 2.3, 3.3)):
    K.cyl(root, "band%d" % i, (0.0, 0.0, z), 0.27, 0.08, P['oxide'], segs=12)
for i in range(5):
    PH.beam(root, "rung%d" % i, (0.27, -0.12, 1.3 + i * 0.45), (0.27, 0.12, 1.3 + i * 0.45), 0.03, 0.03, P['iron'])
    for s in (-1, 1):
        PH.beam(root, "rung_leg%d_%d" % (i, s), (0.22, s * 0.12, 1.3 + i * 0.45), (0.32, s * 0.12, 1.3 + i * 0.45), 0.03, 0.03, P['iron'])
K.box(root, "hatch", (0.0, -0.62, 0.72), (0.5, 0.06, 0.36), P['iron'])
# gergi telleri + uyarı şeritleri
for i in range(3):
    a = 2 * math.pi * i / 3 + 0.4
    base = (2.0 * math.cos(a), 2.0 * math.sin(a) * 0.9, 0.12)
    PH.pipe(root, "guy%d" % i, (0.0, 0.0, 3.2), base, 0.008, P['iron'], segs=4)
    K.cyl(root, "peg%d" % i, base, 0.06, 0.25, P['wood_dk'], segs=6)
    mid = Vector(base).lerp(Vector((0, 0, 3.2)), 0.45)
    st = A.cloth(root, "strip%d" % i, 0.08, 0.45, 1, 3, [P['purple']], origin=tuple(mid), thick=0.004)
    an.sheet("strip%d" % i, st, tuple(mid + Vector((-0.04, 0, 0))), tuple(mid + Vector((0.04, 0, 0))), 0.45, cols=2, nseg=3, amp=12.0, k=1, lag=0.6, col_lag=i * 1.3)
# dönen başlık: dirsek + ağız + kuyruk kanadı
cowl = []
cowl.append(K.cyl(root, "swivel", (0.0, 0.0, ZT + 0.08), 0.3, 0.16, P['oxide'], segs=12))
cowl.append(PH.pipe(root, "elbow_up", (0.0, 0.0, ZT + 0.15), (0.0, 0.0, ZT + 0.7), 0.25, P['copper'], segs=12))
cowl.append(PH.pipe(root, "elbow_bend", (0.0, 0.0, ZT + 0.7), (0.0, -0.3, ZT + 0.95), 0.25, P['copper'], segs=12))
cowl.append(A.lathe(root, "mouth", [(0.25, 0.0), (0.34, 0.25), (0.37, 0.3)], P['copper'], segs=12, center=(0, 0, 0), cap=False))
mo = cowl[-1]
mo.rotation_euler = (math.radians(90), 0, 0)
mo.location = (0.0, -0.32, ZT + 0.98)
cowl.append(PH.beam(root, "vane_arm", (0.0, 0.1, ZT + 0.85), (0.0, 1.2, ZT + 0.85), 0.04, 0.04, P['iron']))
cowl.append(K.box(root, "vane", (0.0, 1.15, ZT + 0.85), (0.03, 0.55, 0.5), P['copper']))
cw = A.merge(root, "cowl", cowl)
an.rigid("cowl", (0.0, 0.0, ZT), [cw], tail=(0.0, 0.0, ZT + 0.3), roll=(0, 1, 0))
an.pose(lambda f, ph, out: out.__setitem__("cowl", (0.0, math.radians(35) * math.sin(ph) + math.radians(8) * math.sin(2 * ph + 0.7), 0.0)))
S.plant(root, NAME, "flora_tarla_seti_A", (0.0, -3.4, 0.0), rot=0.0)
S.plant(root, NAME, "flora_tarla_seti_B", (0.0, 3.4, 0.0), rot=0.0)

RK.figure(cx, "fig", 1.3, -1.6, 0.0)
RK.finish(root, NAME, an, view=(35, 16), zoom=0.85, details=(
    ("detail_cowl", (2.6, -2.6, 5.0), (0.0, 0.0, 4.5), 35),
))
