"""Konoha teras kenarı modülü (8 m, uç uca eklenir): 4 m kot farkı istinat duvarı (taş örgü alt 1,6 m + pervaz +
krem sıva üst + üstte taş korniş), üst seviyede kiremit başlıklı alçak sıva parapet + koyu boru korkuluk (yürüme kotundan
1,1 m), arkasında 2,8 m taş plakalı yürüme şeridi. Sıvada iki pilaster, taş kaidede su delikleri.
Kaynak: refs/konoha_kat (Naruto'nun evi bahçe duvarı: krem sıva + kiremit başlık), refs/konoha (taş kaide).
Orijin = modülün bir ucu, alt zemin + duvar yüzü (x=0, y=0, z=0); modül +X'e 8 m uzanır, alt yol -Y tarafında.
Tekrar adımı: dikmeler x = 1,3,5,7; pilaster 2 / 6 → yan yana konunca aralık bozulmaz.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asset_kit as K
import _pass_helpers as H

L, HZ, WT, WALK, RH = 8.0, 4.0, 0.6, 2.8, 1.1
PAR_T, PAR_H = 0.3, 0.35
K.reset()
root = K.root("terrace_edge")
m_wall = K.mat("M_plaster", (0.88, 0.82, 0.70))
m_stone = K.mat("M_stone", (0.52, 0.49, 0.45))
m_dark = K.mat("M_concrete_dark", (0.55, 0.53, 0.50))
m_slab = K.mat("M_concrete", (0.70, 0.68, 0.63))
m_fill = K.mat("M_earth", (0.50, 0.42, 0.32))
m_cap = K.mat("M_roof_tile", (0.72, 0.38, 0.22))
m_rail = K.mat("M_metal_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6)
xc = L / 2

# istinat duvarı
BASE = 1.6
K.courses(root, "nb_base", (xc, WT / 2, BASE / 2), (L, WT, BASE), m_stone, m_dark, block=(0.75, 0.4), axis='X', jitter=0.02, seed=4)
K.box(root, "wall", (xc, WT / 2 + 0.01, HZ / 2), (L, WT - 0.02, HZ), m_wall, col=True)
K.box(root, "band", (xc, WT / 2 - 0.03, BASE + 0.04), (L, WT + 0.02, 0.08), m_dark)
K.box(root, "cornice", (xc, 0.3, HZ - 0.08), (L, 0.76, 0.16), m_slab)          # yürüme kotu altında taş korniş (dışa 8 cm taşar)
for x in (2.0, 6.0):   # sıva pilasterleri
    K.box(root, "pilaster%d" % int(x), (x, -0.03, (BASE + 0.08 + HZ - 0.16) / 2), (0.45, 0.08, HZ - 0.16 - BASE - 0.08), m_wall)
    K.box(root, "nb_pil_base%d" % int(x), (x, -0.05, BASE + 0.14), (0.55, 0.12, 0.12), m_dark)
for x in (1.0, 4.0, 7.0):   # su delikleri (kaideden çıkan kısa borular)
    K.cyl(root, "nb_weep%d" % int(x), (x, -0.06, 0.95), 0.05, 0.2, m_dark, segs=8, axis='Y')
for x in (4.0,):   # sıvada dikey derz
    K.box(root, "nb_joint%d" % int(x), (x, -0.012, (BASE + HZ) / 2), (0.03, 0.03, HZ - BASE - 0.3), m_dark)

# parapet + korkuluk
pz0 = HZ
K.box(root, "parapet", (xc, PAR_T / 2, pz0 + PAR_H / 2), (L, PAR_T, PAR_H), m_wall, col=True)
K.box(root, "parapet_cap", (xc, PAR_T / 2, pz0 + PAR_H + 0.04), (L, PAR_T + 0.14, 0.08), m_cap)
K.cyl(root, "nb_parapet_ridge", (xc, PAR_T / 2, pz0 + PAR_H + 0.09), 0.07, L, m_cap, segs=8, axis='X')
rz = pz0 + PAR_H + 0.08
for x in (1.0, 3.0, 5.0, 7.0):
    H.pipe(root, "nb_post%d" % int(x), (x, PAR_T / 2, rz), (x, PAR_T / 2, HZ + RH), 0.03, m_rail, segs=6)
    K.box(root, "nb_post_foot%d" % int(x), (x, PAR_T / 2, rz + 0.02), (0.1, 0.1, 0.04), m_rail)
H.pipe(root, "nb_rail_top", (0, PAR_T / 2, HZ + RH), (L, PAR_T / 2, HZ + RH), 0.035, m_rail, segs=8)
H.pipe(root, "nb_rail_mid", (0, PAR_T / 2, (rz + HZ + RH) / 2), (L, PAR_T / 2, (rz + HZ + RH) / 2), 0.025, m_rail, segs=6)
H.rail_col(root, "rail_c", [(0, PAR_T / 2, rz), (L, PAR_T / 2, rz)], h=HZ + RH - rz, t=0.1)

# yürüme şeridi: dolgu + 1x0,9 taş plakalar (parapet arkasından 2,8 m)
y0 = PAR_T
K.box(root, "fill", (xc, (WT + y0 + WALK) / 2, (HZ - 0.06) / 2), (L, y0 + WALK - WT, HZ - 0.06), m_fill)
nrow, ncol = 3, 8
for i in range(ncol):
    for j in range(nrow):
        K.box(root, "nb_slab%d_%d" % (i, j), (i + 0.5, y0 + WALK / nrow * (j + 0.5), HZ - 0.03),
              (0.98, WALK / nrow - 0.02, 0.06), m_slab)
K.box(root, "walk_c", (xc, (y0 + WALK + y0) / 2, HZ / 2), (L, WALK, HZ), m_slab).name = "walk-colonly"
K.box(root, "edge_c", (xc, (WT + y0 + WALK) / 2, HZ / 2), (L, y0 + WALK - WT, HZ), m_slab).name = "fill-colonly"

# asılı parçalar (tek aksiyon "terrace_edge_loop"): duvar dirseğinde fener, korkuluktan sarkan bez afiş
m_paper = K.mat("M_paper_lantern", (0.86, 0.30, 0.18), rough=0.7, emit=(0.32, 0.10, 0.04))
m_black = K.mat("M_lantern_black", (0.10, 0.10, 0.11), rough=0.6)
m_cloth = K.mat("M_cloth_indigo", (0.24, 0.32, 0.52), rough=0.9)
sw = H.Swing(root, "terrace_edge")
hp = H.bracket(root, "brk", (4.0, 0.0, 3.5), (0, -1, 0), m_rail, reach=0.5)
sw.add("lan", hp, H.lantern(root, "lan", hp, m_paper, m_black, m_black, cord=0.2), amp=(6, 4), cycles=(2, 1), phase=(0.2, 1.3))
H.hang_cloth(sw, root, "banner", (6.6, PAR_T / 2, HZ + RH - 0.04), m_cloth, m_black, n=4, seg_len=0.24, w=0.42,
             axis='X', cycles=2, lag=0.6, off=(0, -0.5))

sw.build()
K.bevel_all(0.015)
H.no_bevel()
H.eval_tris(root)
K.finish(root, "terrace_edge", views=((30, 18), (-150, 25), (15, 55)))
