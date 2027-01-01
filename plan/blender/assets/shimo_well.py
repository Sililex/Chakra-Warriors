"""SHIMO prop: ÇATILI KUYU + ÇIKRIK — kar köyünde su kaynağı (DUNYA_PLANI 8.5: taş temeller, buz). Mantık: taş bilezikli kuyu
ağzı; kar ve buz suya girmesin diye dik (52°) küçük kar çatısı ve yarım kapak; iki direk arasında çıkrık (kollu silindir),
silindire sarılı ip -> kova ağız üstünde asılı (sallanır). Kova kenarı ve kuyu bileziğinde buz, döküntü suyun aktığı tarafta
(oluk ağzı) buz dili; yanında taş yalak (hayvan suyu) — su kovadan yalağa dökülür, yalak taşınca küçük buz birikintisi.
Kar rüzgâraltında (güney) bileziğe yaslanır; çatı karı, saçak sarkıtları.
Hareket: kova + ip sallanır, çıkrık kolu hafif boşlukla titreşir, çatı ucundaki kırmızı şerit.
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
import _small_kit as S

NAME = "shimo_well"
K.reset()
root = K.root(NAME)
P = S.pal('shimo')
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)

RW = 0.75
A.lathe(root, "ring", [(RW, 0.0), (RW + 0.3, 0.0), (RW + 0.3, 0.8), (RW + 0.22, 0.88), (RW, 0.88), (RW, 0.0)], P['stone'], segs=16, center=(0, 0, 0), cap=False, col=True)
K.cyl(root, "dark", (0.0, 0.0, 0.3), RW + 0.02, 0.04, P['black'], segs=16)
K.cyl(root, "ice_rim", (0.0, 0.0, 0.89), RW + 0.16, 0.04, P['ice'], segs=16, cap=False)
K.box(root, "lid", (0.0, 0.58, 0.93), (1.7, 0.62, 0.06), P['tar_lt'])
for s in (-1, 1):
    K.box(root, "post%d" % s, (s * 1.25, 0.0, 1.35), (0.18, 0.18, 2.7), P['tar'], col=True)
    K.box(root, "post_foot%d" % s, (s * 1.25, 0.0, 0.1), (0.4, 0.4, 0.2), P['stone_dk'])
RK.roof(root, "roof", -1.35, 1.35, -0.4, 0.4, 2.7, P, axis='X', pitch=52, ov=0.45)
S.icicles(root, "ice_s", (-1.7, -0.85, 2.05), (1.7, -0.85, 2.05), 7, P['ice'], seed=3, lmax=0.3)
S.icicles(root, "ice_n", (-1.7, 0.85, 2.05), (1.7, 0.85, 2.05), 6, P['ice'], seed=4, lmax=0.3)
# çıkrık
WZ = 1.75
wl = [K.cyl(root, "drum", (0.0, 0.0, WZ), 0.13, 2.3, P['wood'], segs=10, axis='X'),
      K.cyl(root, "rope_coil", (0.25, 0.0, WZ), 0.16, 0.5, P['rope'], segs=10, axis='X'),
      PH.beam(root, "crank_a", (1.4, 0.0, WZ), (1.4, 0.0, WZ - 0.4), 0.05, 0.05, P['iron']),
      PH.beam(root, "crank_h", (1.4, 0.0, WZ - 0.4), (1.65, 0.0, WZ - 0.4), 0.05, 0.05, P['wood_dk'])]
wg = A.merge(root, "windlass", wl)
an.rigid("windlass", (0.0, 0.0, WZ), [wg], tail=(0.5, 0.0, WZ), roll=(0, 0, 1))
an.pose(lambda f, ph, out: out.__setitem__("windlass", (math.radians(2.5) * math.sin(ph * 2), 0.0, 0.0)))
# kova + ip
top = (0.25, 0.0, WZ - 0.16)
bk = [PH.pipe(root, "brope", top, (0.25, 0.0, 1.25), 0.012, P['rope'], segs=4),
      A.lathe(root, "bucket", [(0.0, 0.0), (0.16, 0.0), (0.2, 0.32), (0.17, 0.32), (0.13, 0.03), (0.0, 0.03)], P['wood'], segs=10, center=(0.25, 0.0, 0.93)),
      K.cyl(root, "bhoop", (0.25, 0.0, 1.13), 0.19, 0.04, P['iron'], segs=10, cap=False),
      PH.beam(root, "bhandle", (0.06, 0.0, 1.25), (0.44, 0.0, 1.25), 0.02, 0.02, P['iron']),
      K.cyl(root, "bice", (0.25, 0.0, 1.24), 0.2, 0.02, P['ice'], segs=10, cap=False)]
bg = A.merge(root, "bucket_all", bk)
an.sway("bucket", top, [bg], amp=(4.0, 3.0), k=(1, 1), phase=(0.0, 1.3), length=0.4)
# taş yalak + oluk + buz dili
RK.block(root, "trough", 1.3, 2.9, -1.6, -0.9, 0.0, 0.55, P['stone'])
K.box(root, "trough_ice", (2.1, -1.25, 0.5), (1.4, 0.5, 0.04), P['ice'])
PH.beam(root, "chute", (0.85, -0.35, 0.95), (1.45, -1.1, 0.62), 0.14, 0.06, P['wood_lt'])
S.snow_drift(root, "spill_ice", (2.95, -1.25, 0.0), 0.5, 0.9, 0.08, P['ice'], yaw=-math.pi / 2, seed=6, col=False)
S.snow_drift(root, "drift", (-0.3, -1.6, 0.0), 2.2, 1.8, 0.5, P['snow'], yaw=math.pi, seed=8, skew=0.3)
st = A.cloth(root, "strip", 0.07, 0.5, 1, 3, [P['red']], origin=(-1.75, -0.85, 2.0), thick=0.004)
an.sheet("strip", st, (-1.785, -0.85, 2.0), (-1.715, -0.85, 2.0), 0.5, cols=2, nseg=3, amp=14.0, k=2, lag=0.6)

RK.figure(cx, "fig", -1.8, -1.5, 0.0)
RK.finish(root, NAME, an, view=(35, 18), zoom=0.85, details=(
    ("detail_bucket", (2.2, -2.8, 1.9), (0.3, 0.0, 1.2), 34),
))
