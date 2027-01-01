"""SHIMO simge yapısı: KIRIK ANTLAŞMA TAŞI MEYDANI — cities2 Shimo: "7 Kırık Antlaşma Taşı için kar savrulan boş meydan."
Kanon Shimo görseli yok; tarif + DUNYA_PLANI 8.5 (taş temeller, kar, rüzgâr). Mantık:
  * Meydan açık ve rüzgâra açık (kuzeyden +Y esiyor): taş döşeme kuzey yarıda rüzgârla süpürülmüş (çıplak taş + rüzgâr
    yönünde uzamış ince kar dilleri), kar yalnız engellerin rüzgâraltında (güney) birikir: taşın, kaidenin ve fenerlerin
    arkasında kuyruklu birikinti.
  * Antlaşma taşı: üç basamaklı kaide (0,16 rıht) üstünde 3,6 m dikili taş, çapraz kırık: üst parça düşmüş, kırık yüzü
    yukarı bakarak kaidenin yanına devrilmiş (kırık yüzler birbirine uyan aynı eğim). Yüzde kazınmış iki sütun yazı oluğu
    (kırıkta kesilir). Kaidenin çevresinde shimenawa ipi + shide kâğıtları (kırık taşın hâlâ kutsal sayıldığı).
  * Dört köşede taş fener (tōrō): ateş haznesinde amber ışık. Kuzey kenarda alçak tahta kar çiti (rüzgâr kesici).
Hareket: shide kâğıtları ve ip, çitte bağlı kırmızı uyarı şeritleri.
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

NAME = "shimo_treaty_stone"
K.reset()
root = K.root(NAME)
P = S.pal('shimo')
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)

R = 9.0                         # meydan yarı boyu
# ---------------------------------------------------------------- döşeme (taş plakalar, hafif kabarık)
RK.block(root, "plaza", -R, R, -R, R, -0.1, 0.0, P['stone_dk'])
random.seed(5)
for i in range(12):
    for j in range(12):
        x = -R + 0.75 + i * 1.5; y = -R + 0.75 + j * 1.5
        if abs(x) < 2.6 and abs(y) < 2.6:
            continue
        K.box(root, "pv%d_%d" % (i, j), (x + random.uniform(-0.05, 0.05), y, 0.02), (1.4, 1.4, 0.05), P['stone'] if (i + j) % 3 else P['stone_dk'])
# kaide: 3 basamak (0,16) kare
for k in range(3):
    h = 0.16 * (k + 1)
    a = 2.4 - k * 0.5
    RK.block(root, "base%d" % k, -a, a, -a, a, 0.0, h, P['stone'])
ZT = 0.48
# dikili taş: alt parça (kırık üst yüz eğik)
W, D = 1.3, 0.55
HB_lo, HB_hi = 1.7, 2.5                  # kırık hattı: -X tarafta 1.7, +X tarafta 2.5
lo = [(-W / 2, 0.0), (W / 2, 0.0), (W / 2, HB_hi), (-W / 2, HB_lo)]
PH.front_prism(root, "stele_lo", [(x, z + ZT) for x, z in lo], -D / 2, D / 2, P['stone_lt'] if 'stone_lt' in P else P['stone'], col=True)
# devrilmiş üst parça: kendi şekli (kırık alt yüz aynı eğim) yere yatırılmış, kırık yüz yukarı-yana
H_top = 3.6
up = [(-W / 2, HB_lo), (W / 2, HB_hi), (W / 2 - 0.1, H_top), (-W / 2 + 0.1, H_top)]
top = PH.front_prism(root, "stele_up", up, -D / 2, D / 2, P['stone_lt'] if 'stone_lt' in P else P['stone'], col=True)
# devir: taşın üst parçası doğuya (+X) düşmüş, kaide basamaklarının yanına yaslanmış
top.data.transform(Matrix.Translation((0, 0, -HB_lo)))
top.data.transform(Matrix.Rotation(math.radians(90), 4, 'X'))
top.data.transform(Matrix.Rotation(math.radians(90 + 14), 4, 'Z'))
top.data.transform(Matrix.Translation((2.65, -0.2, D / 2 + 0.02)))
# yazı olukları (alt parçada, kırıkta kesilir) — ön yüz
for c, x in enumerate((-0.25, 0.25)):
    for k in range(6):
        z = ZT + 0.3 + k * 0.24
        lim = HB_lo + (HB_hi - HB_lo) * ((x + W / 2) / W)
        if z > ZT + lim - 0.1:
            continue
        K.box(root, "glyph%d_%d" % (c, k), (x, -D / 2 - 0.005, z), (0.16, 0.02, 0.12), P['stone_dk'])
# shimenawa (kaide üst basamak çevresinde, taşın beline sarılı) + shide
for s, (p0, p1) in enumerate((((-W / 2 - 0.05, -D / 2 - 0.05, ZT + 1.1), (W / 2 + 0.05, -D / 2 - 0.05, ZT + 1.1)),
                              ((W / 2 + 0.05, D / 2 + 0.05, ZT + 1.1), (-W / 2 - 0.05, D / 2 + 0.05, ZT + 1.1)))):
    S.shide_rope(an, root, "shime%d" % s, p0, p1, 0.04, P, n_shide=2, r=0.06, phase=s * 1.3)
for s, x in ((-1, -W / 2 - 0.05), (1, W / 2 + 0.05)):
    PH.pipe(root, "shime_side%d" % s, (x, -D / 2 - 0.05, ZT + 1.1), (x, D / 2 + 0.05, ZT + 1.1), 0.06, P['rope'], segs=6)
# ---------------------------------------------------------------- dört taş fener (tōrō)
for i, (x, y) in enumerate(((-6.0, -6.0), (6.0, -6.0), (-6.0, 6.0), (6.0, 6.0))):
    K.box(root, "tr_base%d" % i, (x, y, 0.15), (0.8, 0.8, 0.3), P['stone'], col=True)
    K.cyl(root, "tr_shaft%d" % i, (x, y, 0.75), 0.16, 0.9, P['stone'], segs=8, col=True)
    K.box(root, "tr_plat%d" % i, (x, y, 1.25), (0.7, 0.7, 0.12), P['stone'])
    K.box(root, "tr_fire%d" % i, (x, y, 1.52), (0.42, 0.42, 0.42), P['stone_dk'])
    for s in (-1, 1):
        K.box(root, "tr_win%d_%d" % (i, s), (x, y + s * 0.215, 1.52), (0.22, 0.02, 0.24), P['amber'])
    A.lathe(root, "tr_roof%d" % i, [(0.0, 0.0), (0.55, 0.0), (0.5, 0.06), (0.15, 0.3), (0.05, 0.42), (0.0, 0.45)], P['stone'], segs=4, center=(x, y, 1.73))
    S.snow_drift(root, "tr_drift%d" % i, (x, y - 0.9, 0.0), 1.0, 1.8, 0.35, P['snow'], yaw=math.pi, seed=40 + i, skew=0.4, col=False)
# ---------------------------------------------------------------- kar: rüzgâraltı birikintileri + süpürülmüş diller
S.snow_drift(root, "drift_stone", (0.3, -3.6, 0.0), 3.4, 4.0, 0.7, P['snow'], yaw=math.pi, seed=3, skew=0.4)
S.snow_drift(root, "drift_top", (3.6, -1.4, 0.0), 1.6, 1.6, 0.35, P['snow'], yaw=math.pi, seed=4, skew=0.4, col=False)
for i in range(9):
    x = -R + 1.5 + i * 1.9
    if abs(x) < 3.0:
        continue
    S.snow_drift(root, "tongue%d" % i, (x, 4.0 + (i % 3) * 1.3, 0.0), 0.5, 3.2, 0.06, P['snow'], yaw=math.pi, seed=60 + i, skew=0.2, col=False)
# ---------------------------------------------------------------- kuzey kar çiti + uyarı şeritleri
for i in range(17):
    x = -R + 0.5 + i * (2 * R - 1.0) / 16
    K.box(root, "fpost%d" % i, (x, R + 0.6, 0.75), (0.1, 0.1, 1.5), P['tar'], col=False)
for k in range(5):
    PH.beam(root, "fboard%d" % k, (-R + 0.4, R + 0.55, 0.25 + k * 0.28), (R - 0.4, R + 0.55, 0.25 + k * 0.28), 0.03, 0.16, P['tar_lt'])
K.box(root, "fence_col", (0.0, R + 0.58, 0.75), (2 * R - 0.8, 0.12, 1.5), P['tar'], col=True)
for i, x in enumerate((-6.0, -1.0, 4.5)):
    st = A.cloth(root, "fstrip%d" % i, 0.07, 0.6, 1, 3, [P['red']], origin=(x, R + 0.5, 1.45), thick=0.004)
    an.sheet("fs%d" % i, st, (x - 0.035, R + 0.5, 1.45), (x + 0.035, R + 0.5, 1.45), 0.6, cols=2, nseg=3, amp=14.0, k=2, lag=0.6, col_lag=i * 0.9)
S.snow_drift(root, "fence_drift", (0.0, R + 1.2, 0.0), 2 * R, 1.2, 0.6, P['snow'], yaw=0.0, seed=80, col=False)
S.plant(root, NAME, "flora_kar_cebi_C", (R + 2.0, -3.0, 0.0), scale=1.0)

RK.figure(cx, "fig", -4.0, -1.2, 0.0)
RK.finish(root, NAME, an, view=(200, 22), zoom=0.85, details=(
    ("detail_stone", (-3.2, -5.6, 1.9), (0.6, 0.0, 1.4), 34),
))
