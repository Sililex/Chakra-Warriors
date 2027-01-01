"""Konoha yaya köprüsü: 14 m net açıklık, yatay ahşap tabliye 2,8 m (yan yol), tabliye 1,2 m (kiriş 1,0 + kalas 0,2),
altında 5,5 m net yükseklik (ana yol 7 m geçer), iki ucta taş örgü ayak + 4x5 m sahanlık, 1,1 m korkuluk
(ahşap tırabzan + ahşap dikmeler, uçlarda başlıklı büyük dikme; sahanlıkta taş dikmeler).
Kaynak: refs/konoha (taş kaide, ahşap), refs/konoha_kat (krem / kiremit dili). Kot uçlarda kazanılır (merdiven / teras başka parça).
Orijin = açıklığın ortası, zeminde; köprü Y ekseninde uzanır.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
import asset_kit as K
import _pass_helpers as H

SPAN, DW, DT, CLR = 14.0, 2.8, 1.2, 5.5
TOPZ = CLR + DT                  # 6,7 yürüme kotu
LW, LL = 4.0, 5.0                # sahanlık
RH = 1.1
K.reset()
root = K.root("bridge_foot")
m_wood = K.mat("M_wood", (0.58, 0.40, 0.25))
m_wood_d = K.mat("M_wood_dark", (0.36, 0.24, 0.15))
m_stone = K.mat("M_stone", (0.56, 0.53, 0.48))
m_mortar = K.mat("M_concrete_dark", (0.45, 0.43, 0.40))
m_slab = K.mat("M_concrete", (0.70, 0.68, 0.63))
m_iron = K.mat("M_metal_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6)
m_cap = K.mat("M_roof_tile", (0.72, 0.38, 0.22))
hs, hw = SPAN / 2, DW / 2

# ---- tabliye: iki yan kiriş (dış yüz), orta kiriş, enine kirişler, üstte enine kalaslar
GZ0, GZ1 = CLR, TOPZ - 0.2
for s in (-1, 1):
    K.box(root, "girder%d" % s, (s * (hw - 0.15), 0, (GZ0 + GZ1) / 2), (0.3, SPAN, GZ1 - GZ0), m_wood_d)
    for k in range(5):   # demir bağlantı lamaları (kiriş dış yüzünde)
        y = -hs + 1.4 + k * (SPAN - 2.8) / 4
        K.box(root, "nb_strap%d_%d" % (s, k), (s * (hw + 0.005), y, (GZ0 + GZ1) / 2), (0.02, 0.16, GZ1 - GZ0 - 0.1), m_iron)
    K.box(root, "fascia%d" % s, (s * (hw - 0.02), 0, GZ1 + 0.1), (0.06, SPAN, 0.2), m_wood_d)   # kalas ucunu örten alın tahtası
K.box(root, "girder_mid", (0, 0, (GZ0 + 0.2 + GZ1) / 2), (0.25, SPAN, GZ1 - GZ0 - 0.2), m_wood_d)
nx = 8
for k in range(nx + 1):
    y = -hs + 0.2 + k * (SPAN - 0.4) / nx
    K.box(root, "nb_xbeam%d" % k, (0, y, GZ1 - 0.25), (DW - 0.6, 0.18, 0.45), m_wood)
pw, gap = 0.28, 0.02
n_pl = int(SPAN / (pw + gap))
for k in range(n_pl):
    y = -hs + (SPAN - n_pl * (pw + gap)) / 2 + (k + 0.5) * (pw + gap)
    K.box(root, "nb_plank%02d" % k, (0, y, TOPZ - 0.1), (DW - 0.12, pw, 0.2 - (0.01 if k % 3 == 1 else 0.0)), m_wood)
# payandalar: ayak yüzünden kiriş altına (yol üstünde 5,5 m net yükseklik y ∈ [-4,5 , 4,5] içinde korunur)
for sy in (-1, 1):
    for s in (-1, 0, 1):
        x = s * (hw - 0.15)
        H.beam(root, "strut%d_%d" % (sy, s), (x, sy * (hs - 0.05), 3.4), (x, sy * (hs - 2.4), GZ0 + 0.05), 0.24, 0.24, m_wood_d)
K.box(root, "deck_c", (0, 0, (GZ0 + TOPZ) / 2), (DW, SPAN + 0.1, DT), m_wood).name = "deck-colonly"

# ---- ayaklar (taş örgü) + sahanlık
for sy in (-1, 1):
    y0 = sy * hs; yc = sy * (hs + LL / 2)
    mz = TOPZ - 0.04 - 0.3
    K.courses(root, "nb_abutF%d" % sy, (0, yc, mz / 2), (LW - 0.06, LL, mz), m_stone, m_mortar, block=(1.1, 0.55), axis='X', jitter=0.03, seed=5 + sy)
    K.courses(root, "nb_abutS%d" % sy, (0, yc, mz / 2), (LW, LL - 0.06, mz), m_stone, m_mortar, block=(1.1, 0.55), axis='Y', jitter=0.03, seed=9 + sy)
    K.box(root, "abut_cornice%d" % sy, (0, yc, mz + 0.15), (LW + 0.16, LL + 0.16, 0.3), m_slab)
    K.box(root, "abut_c%d" % sy, (0, yc, TOPZ / 2), (LW, LL, TOPZ), m_stone).name = "abut%d-colonly" % sy
    # bridge seat: kirişin oturduğu taş yastık (ayak yüzünde)
    K.box(root, "seat%d" % sy, (0, y0 + sy * 0.2, GZ0 - 0.15), (DW + 0.2, 0.5, 0.3), m_slab)
    # sahanlık döşemesi: 1 m taş plakalar, 2 cm derz
    for i in range(4):
        for j in range(5):
            K.box(root, "nb_slab%d_%d_%d" % (sy, i, j), (-LW / 2 + 0.5 + i, y0 + sy * (0.5 + j), TOPZ - 0.02), (0.98, 0.98, 0.04), m_slab)

# ---- korkuluklar
def wood_rail(tag, a, b, posts=True):
    """Ahşap tırabzan: üst tutamak (kasagi) + ara kuşak (nuki) + alt kuşak; aralarda dikmeler."""
    a = list(a); b = list(b)
    L = math.dist(a[:2], b[:2])
    n = max(1, int(math.ceil(L / 1.75)))
    if posts:
        for k in range(1, n):
            t = k / n
            p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            K.box(root, "nb_%s_post%d" % (tag, k), (p[0], p[1], TOPZ + RH / 2 - 0.03), (0.13, 0.13, RH - 0.06), m_wood_d)
    for nm, z, w, h in (("top", TOPZ + RH - 0.05, 0.16, 0.1), ("nuki", TOPZ + 0.6, 0.07, 0.1), ("low", TOPZ + 0.15, 0.07, 0.08)):
        H.beam(root, ("%s_%s" if nm == "top" else "nb_%s_%s") % (tag, nm), (a[0], a[1], z), (b[0], b[1], z), w, h, m_wood)
    H.rail_col(root, tag + "_c", [(a[0], a[1], TOPZ), (b[0], b[1], TOPZ)], h=RH, t=0.12)


def end_post(tag, x, y):
    """Köprü başı büyük dikme + giboshi (soğan başlık)."""
    K.box(root, tag, (x, y, TOPZ + (RH + 0.15) / 2), (0.22, 0.22, RH + 0.15), m_wood_d, col=True)
    K.cyl(root, "nb_%s_neck" % tag, (x, y, TOPZ + RH + 0.19), 0.09, 0.08, m_iron, segs=8)
    K.cyl(root, "nb_%s_bulb" % tag, (x, y, TOPZ + RH + 0.31), 0.13, 0.16, m_iron, segs=8, r2=0.0)
    K.cyl(root, "nb_%s_bulb_l" % tag, (x, y, TOPZ + RH + 0.255), 0.09, 0.05, m_iron, segs=8, r2=0.13)


def stone_post(tag, x, y):
    K.box(root, tag, (x, y, TOPZ + RH / 2), (0.32, 0.32, RH), m_stone, col=True)
    K.box(root, tag + "_cap", (x, y, TOPZ + RH + 0.05), (0.4, 0.4, 0.1), m_cap)


xr = hw - 0.08
for s in (-1, 1):
    wood_rail("drail%d" % s, (s * xr, -hs + 0.12), (s * xr, hs - 0.12))
    for sy in (-1, 1):
        end_post("epost%d_%d" % (s, sy), s * xr, sy * (hs - 0.11))
    # sahanlık kenarları: taş dikmeler + ahşap tırabzan
    xs = s * (LW / 2 - 0.16)
    for sy in (-1, 1):
        y0 = sy * hs
        for j, yy in enumerate((y0 + sy * 0.16, y0 + sy * LL / 2, y0 + sy * (LL - 0.16))):
            stone_post("spost%d_%d_%d" % (s, sy, j), xs, yy)
        wood_rail("lrail%d_%d" % (s, sy), (xs, y0 + sy * 0.32), (xs, y0 + sy * (LL - 0.32)), posts=True)
        wood_rail("lfront%d_%d" % (s, sy), (s * (xr + 0.11), y0 + sy * 0.16), (s * (LW / 2 - 0.32), y0 + sy * 0.16), posts=False)

# ---- asılı parçalar (tek aksiyon "bridge_foot_loop"): köprü başı dikmelerinde dışa uzanan dirsekte fener + ortada bez şerit
m_paper = K.mat("M_paper_lantern", (0.86, 0.30, 0.18), rough=0.7, emit=(0.32, 0.10, 0.04))
m_black = K.mat("M_lantern_black", (0.10, 0.10, 0.11), rough=0.6)
m_cloth = K.mat("M_cloth", (0.86, 0.84, 0.78), rough=0.9)
sw = H.Swing(root, "bridge_foot")
for i, (s, sy, ph) in enumerate(((-1, -1, 0.0), (1, 1, 2.1))):
    hp = H.bracket(root, "brk%d" % i, (s * (xr + 0.11), sy * (hs - 0.11), TOPZ + RH + 0.05), (s, -sy * 0.6, 0), m_iron, reach=0.5)
    sw.add("lan%d" % i, hp, H.lantern(root, "lan%d" % i, hp, m_paper, m_black, m_black, cord=0.2),
           amp=(4, 6), cycles=(2, 1), phase=(ph, ph + 0.8))
H.hang_cloth(sw, root, "strip", (xr + 0.02, 1.0, TOPZ + RH - 0.05), m_cloth, m_black, n=4, seg_len=0.2, w=0.13,
             axis='Y', cycles=2, lag=0.7, off=(0.16, 0))
sw.build()

K.bevel_all(0.015)
H.no_bevel()
H.eval_tris(root)
K.finish(root, "bridge_foot", views=((35, 18), (-70, 8), (10, 62)))
