"""Boru köprü (Kiri K1 asma yolu): iki bina arasında 14 m açıklık; 4'lü boru demeti (2 x 70 cm ana hat, altta 50 cm,
yanda 30 cm) iki binanın duvarına flanş bilezikle girer; boruların üstüne oturan semer kirişlerin üstünde çelik yürüme
ızgarası (ızgara çubukları gerçek geometri) + iki yanda 1,1 m korkuluk. Ortada boruları taşıyan A ayaklı çelik sehpa
kanal tabanına iner. Bir flanş ekinden sızan su ağız damlası olarak kanala düşer (sıçrama halkası). Korkulukta asılı fener.
İki uçta köprünün bağlandığı bina parçaları (2. kat kapısı) asset'e dahil (kendi başına havada durmasın).
Kaynak: DUNYA_PLANI §4.2 K1 (boru köprüler: boruların üstüne yürüme ızgarası), §4.3 boru-mahalle, köyler/Current_Kirigakure.webp
(binalar arası ince köprü). Orijin = açıklık ortası, su seviyesi z=0; köprü X boyunca.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
from mathutils import Vector

NAME = "kiri_pipe_bridge"
K.reset()
root = K.root(NAME)
p = KK.pal()
KK.lantern_mat_paper_glow(p)
an = KK.Anim(root, NAME)
dr = KK.Drips(an, p)

S = 7.0                         # yarım açıklık
DZ = 6.6                        # yürüme kotu (2. kat döşemesi)
W = 1.6
BED = -2.0
# ---------------- iki uç bina parçası (cephe dilimi, kat bandı, kapı, kiremit harpuşta)
for s in (-1, 1):
    x0 = s * S
    cx = x0 + s * 2.0
    K.box(root, "bld%d" % s, (cx, 0, (BED + 12.0) / 2), (4.0, 7.0, 12.0 - BED), p["plaster"], col=True)
    K.box(root, "bld_cope%d" % s, (cx, 0, 12.06), (4.3, 7.3, 0.12), p["roof"])
    K.box(root, "bld_band%d" % s, (cx, 0, DZ - 0.1), (4.12, 7.12, 0.18), p["plaster_dk"])
    K.box(root, "bld_wet%d" % s, (x0 - s * 0.01, 0, 0.15), (0.04, 7.0, 0.5), p["wet"])
    KK.door(root, "door%d" % s, x0, 0.0, DZ, -s * math.pi / 2, p, w=1.2, h=2.2)
    KK.box_windows(root, "win%d" % s, 'Y', x0, -s, (-2.5, 2.5), (DZ + 1.5, 9.8, 3.4), 0.9, 0.9, p)
    KK.moss_strip(root, "moss%d" % s, (x0 - s * 0.05, -3.5), (x0 - s * 0.05, 3.5), (-s, 0, 0), 0.3, 0.9, 3 + s, p["moss_dk"], n=12)
# ---------------- boru demeti (iki uç duvara girer)
pipes = [(-0.42, DZ - 0.62, 0.35), (0.42, DZ - 0.62, 0.35), (0.0, DZ - 1.25, 0.25), (0.98, DZ - 0.55, 0.15)]
for i, (y, z, r) in enumerate(pipes):
    o, _ = KK.elbow_pipe(root, "pipe%d" % i, [(-S - 0.05, y, z), (S + 0.05, y, z)], r, p, flanges=False, segs=16, col=True)
    fl = []
    for s in (-1, 1):
        fl.append(PH.pipe(root, "collar%d_%d" % (i, s), (s * (S - 0.2), y, z), (s * (S + 0.05), y, z), r + 0.12, p["stone_dk"], segs=16))
    for xj in (-3.5, 0.0, 3.5):          # boru ekleri (flanş çifti)
        fl.append(PH.pipe(root, "fl%d_%d" % (i, int(xj * 10)), (xj - 0.06, y, z), (xj + 0.06, y, z), r * 1.22, p["iron"], segs=16))
    KK.merge(root, "pipe_rings%d" % i, fl)
# ---------------- semer kirişleri + ızgara + korkuluk
sad = []
for i in range(8):
    x = -S + 1.0 + i * 1.71
    sad.append(K.box(root, "saddle%d" % i, (x, 0, DZ - 0.2), (0.14, W + 0.25, 0.16), p["iron"]))
    sad.append(K.box(root, "saddle_v%d" % i, (x, 0, DZ - 0.3), (0.1, 0.12, 0.16), p["iron"]))
for s in (-1, 1):
    sad.append(K.box(root, "chan%d" % s, (0, s * (W / 2), DZ - 0.08), (2 * S, 0.08, 0.16), p["iron"]))
nb = int(2 * S / 0.12)
for i in range(nb):
    x = -S + 0.06 + i * 0.12
    sad.append(K.box(root, "bar%d" % i, (x, 0, DZ - 0.03), (0.03, W - 0.05, 0.05), p["metal"]))
for j in (-0.4, 0.0, 0.4):
    sad.append(K.box(root, "lbar%d" % int(j * 10), (0, j, DZ - 0.06), (2 * S, 0.02, 0.04), p["metal"]))
KK.merge(root, "deck_frame", sad)
K.box(root, "deck_col", (0, 0, DZ - 0.05), (2 * S + 0.1, W, 0.1), p["metal"]).name = "deck_col-colonly"
for s in (-1, 1):
    path = [(-S + 0.05, s * (W / 2), DZ), (S - 0.05, s * (W / 2), DZ)]
    PH.rail(root, "rail%d" % s, path, p["iron"], h=1.1, spacing=1.4, col=False, mids=(0.55,))
    PH.rail_col(root, "railc%d" % s, path, h=1.1)
# ---------------- orta sehpa (A ayak, kanal tabanına)
tr = []
for s in (-1, 1):
    tr.append(PH.beam(root, "leg%d" % s, (0, s * 1.6, BED), (0, s * 0.55, DZ - 1.5), 0.2, 0.2, p["iron"]))
tr.append(K.box(root, "trestle_cap", (0, 0, DZ - 1.45), (0.3, 2.4, 0.18), p["iron"]))
tr.append(PH.beam(root, "tie", (0, -1.2, 1.5), (0, 1.2, 1.5), 0.12, 0.12, p["iron"]))
for s in (-1, 1):
    tr.append(K.cyl(root, "legwet%d" % s, (0, s * 1.37, 0.12), 0.16, 0.4, p["wet"], segs=8, cap=False))
KK.merge(root, "trestle", tr)
for s in (-1, 1):
    PH.pipe(root, "leg_col%d" % s, (0, s * 1.6, BED), (0, s * 0.55, DZ - 1.5), 0.12, p["iron"], segs=6).name = "leg_col%d-colonly" % s
# ---------------- sızan flanş: alt borunun x=3,5 ekinden damla
y, z, r = pipes[2]
dr.add((3.5, y, z - r * 1.22 - 0.01), 0.0, n=3, k=1, phase=0.0, r=0.03)
# sızıntı izi: flanşın altında koyu ıslak leke
K.box(root, "leak_stain", (3.5, y, z - r * 0.6), (0.16, r * 1.6, r * 0.9), p["wet"])
# ---------------- fener (korkuluk ortasına dirsek)
hook = PH.bracket(root, "lbr", (0.0, W / 2 + 0.02, DZ + 1.1), (0, 1, 0), p["iron"], reach=0.45)
KK.hang_lantern(an, root, "lant", hook, p, phase=0.3)

KK.water_ctx("pipeb", -12, 12, -6, 6, z=0.0, bed=BED)
an.build()
KK.finish(root, NAME, an, view=(28, 16), zoom=0.55, aim=(0, 0, 4.5))
