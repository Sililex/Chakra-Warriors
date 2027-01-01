"""Konoha çatı yolu: iki düz çatı arasında 6 m net açıklıklı ahşap kalas yol (1,2 m), iki uçta çatıya oturan ayaklık
(çatı üstünde iki travers + taş ağırlık yastıkları + bir basamak), kenarda alçak (0,7 m) korkuluk. Korkuluk dikmeleri
arasındaki çaprazlar yan kafes kiriş işi görür (6 m açıklığı taşır). Ninjalar çatıdan çatıya buradan / üstünden geçer.
Kaynak: refs/konoha_kat (çatıda ninjalar, düz çatı + kiremit saçak kenarı), refs/konoha (ahşap / koyu metal).
Bağlam: iki bina çatısı (_ctx_, glb'ye girmez). Orijin = 1. çatının kenarı, çatı yüzeyi kotunda, yolun ortası;
yol +Y'ye uzanır, karşı çatı kenarı y = 6.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asset_kit as K
import _pass_helpers as H

SPAN, W, BEAR = 6.0, 1.2, 1.0      # net açıklık, genişlik, çatıya oturma boyu
SL = 0.15                          # travers yüksekliği
SD = 0.28                          # limon (taşıyıcı kiriş) yüksekliği
DZ = SL + SD + 0.05                # yürüme kotu 0,48
RH = 0.7
K.reset()
root = K.root("roof_walk")
m_wood = K.mat("M_wood", (0.58, 0.40, 0.25))
m_wood_d = K.mat("M_wood_dark", (0.36, 0.24, 0.15))
m_iron = K.mat("M_metal_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6)
m_stone = K.mat("M_stone", (0.52, 0.49, 0.45))
y0, y1 = -BEAR, SPAN + BEAR
hw = W / 2

# ayaklıklar: her uçta iki travers (X yönünde) + altında taş yastıklar
for e, ys in enumerate(((-0.85, -0.2), (SPAN + 0.2, SPAN + 0.85))):
    for k, y in enumerate(ys):
        K.box(root, "sleeper%d_%d" % (e, k), (0, y, SL / 2 + 0.03), (W + 0.5, 0.16, SL - 0.0), m_wood_d)
        for s in (-1, 1):
            K.box(root, "pad%d_%d_%d" % (e, k, s), (s * (hw + 0.1), y, 0.015), (0.3, 0.26, 0.03), m_stone)
    # basamak (çatıdan yol kotuna: 0,24 + 0,24)
    ye = y0 - 0.2 if e == 0 else y1 + 0.2
    K.box(root, "step%d" % e, (0, ye, DZ / 4), (W - 0.1, 0.4, DZ / 2), m_wood, col=True)
    K.box(root, "nb_step_tread%d" % e, (0, ye, DZ / 2 - 0.01), (W - 0.06, 0.42, 0.03), m_wood_d)
# limonlar (iki taşıyıcı kiriş) + demir bağlantı
for s in (-1, 1):
    K.box(root, "stringer%d" % s, (s * (hw - 0.08), (y0 + y1) / 2, SL + 0.03 + SD / 2), (0.14, y1 - y0, SD), m_wood_d)
    for k, y in enumerate((-0.52, SPAN + 0.52)):
        K.box(root, "nb_clamp%d_%d" % (s, k), (s * (hw - 0.08), y, SL + 0.03 + SD / 2), (0.17, 0.06, SD + 0.06), m_iron)
# kalaslar (enine), aralıklı
pw, gap = 0.22, 0.025
n = int((y1 - y0) / (pw + gap))
for k in range(n):
    y = y0 + ((y1 - y0) - n * (pw + gap)) / 2 + (k + 0.5) * (pw + gap)
    K.box(root, "nb_plank%02d" % k, (0, y, DZ - 0.025), (W + (0.04 if k % 2 else 0.0), pw, 0.05), m_wood)
K.box(root, "deck_c", (0, (y0 + y1) / 2, (SL + DZ) / 2), (W, y1 - y0, DZ - SL), m_wood).name = "deck-colonly"

# alçak korkuluk = yan kafes: dikmeler limonun dış yüzüne cıvatalı, üst tutamak, bölmelerde çapraz
nb = 8
for s in (-1, 1):
    x = s * (hw + 0.05)
    for k in range(nb + 1):
        y = k * SPAN / nb
        K.box(root, "nb_rpost%d_%d" % (s, k), (x, y, (SL + 0.05 + DZ + RH) / 2), (0.08, 0.08, DZ + RH - SL - 0.05), m_wood_d)
    H.beam(root, "rtop%d" % s, (x, -0.1, DZ + RH), (x, SPAN + 0.1, DZ + RH), 0.1, 0.06, m_wood)
    for k in range(nb):
        ya, yb = k * SPAN / nb, (k + 1) * SPAN / nb
        a, b = (ya, DZ + 0.06), (yb, DZ + RH - 0.06)
        if k >= nb // 2:
            a, b = (ya, DZ + RH - 0.06), (yb, DZ + 0.06)
        H.beam(root, "nb_rdiag%d_%d" % (s, k), (x, a[0], a[1]), (x, b[0], b[1]), 0.04, 0.05, m_wood)
    H.rail_col(root, "rail_c%d" % s, [(x, -0.1, DZ), (x, SPAN + 0.1, DZ)], h=RH, t=0.1)

# asılı parçalar (tek aksiyon "roof_walk_loop"): orta dikmeden dışa uzanan dirsekte fener + korkulukta bez şerit
m_paper = K.mat("M_paper_lantern", (0.86, 0.30, 0.18), rough=0.7, emit=(0.32, 0.10, 0.04))
m_black = K.mat("M_lantern_black", (0.10, 0.10, 0.11), rough=0.6)
m_cloth = K.mat("M_cloth", (0.86, 0.84, 0.78), rough=0.9)
sw = H.Swing(root, "roof_walk")
hp = H.bracket(root, "brk", (-(hw + 0.09), SPAN / 2, DZ + RH - 0.05), (-1, 0, 0), m_iron, reach=0.45)
sw.add("lan", hp, H.lantern(root, "lan", hp, m_paper, m_black, m_black, cord=0.15), amp=(7, 5), cycles=(2, 1), phase=(0.0, 0.9))
H.hang_cloth(sw, root, "strip", (hw + 0.05, SPAN * 0.3, DZ + RH), m_cloth, m_black, n=3, seg_len=0.18, w=0.12,
             axis='Y', cycles=3, lag=0.8, off=(0.14, 0))
sw.build()

# bağlam: iki bina çatısı (düz beton çatı, kiremit başlıklı alçak kenar, sıvalı gövde) — glb'ye girmez
cx = H.ctx_root("roofs")
m_pl = K.mat("M_plaster", (0.88, 0.82, 0.70))
m_roof = K.mat("M_concrete", (0.70, 0.68, 0.63))
m_tile = K.mat("M_roof_tile", (0.72, 0.38, 0.22))
for i, (ya, yb) in enumerate(((-6.0, 0.0), (SPAN, SPAN + 6.0))):
    yc = (ya + yb) / 2
    K.box(cx, "_ctx_body%d" % i, (0, yc, -3.25), (7.0, 6.0, 6.5), m_pl)
    K.box(cx, "_ctx_roof%d" % i, (0, yc, -0.05), (7.2, 6.2, 0.1), m_roof)
    ye = yb if i == 0 else ya
    K.box(cx, "_ctx_rim%d" % i, (0, ye, -0.1), (7.4, 0.35, 0.2), m_tile)          # saçak kenarı (çatı kotunun altında)
    K.box(cx, "_ctx_band%d" % i, (0, yc, -1.0), (7.06, 6.06, 0.15), m_tile)

K.bevel_all(0.012)
H.no_bevel()
H.eval_tris(root)
H.ground_at(-6.5, fig_xy=(1.6, -2.0))
K.finish(root, "roof_walk", views=((40, 20), (-60, 12), (10, 60)))
