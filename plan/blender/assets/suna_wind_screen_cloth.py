"""Ara sokak rüzgâr perdesi: dar sokağın iki yanındaki kerpiç duvar uçları arasına gerili kalın kiriş, kirişten
yere 0,35 m kalana dek sarkan 4 şerit kalın bez (üst üste binen yarıklı perde: insan iterek geçer, kum taşıyan rüzgârı
keser); her şeridin altında kalın koyu kıvrık kenar (ağırlık baskısı), kiriş iki yanda duvara gömülü ve demir kelepçeli. Şeritler rüzgârda dalgalanır.
Kaynak: plan §3.3 (ara sokaklarda rüzgâr kırıcı kumaş perdeler, ikincil hareket); kerpiç dili refs/suna/Kazekage_Residence.jpg.
Kanonda yakın görseli yok. Orijin = sokak zemini ortası; sokak Y boyunca, perde X boyunca (3,2 m açıklık).
Çarpışma: yalnız duvar uçları; bez çarpışmasız (içinden geçilir).
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asset_kit as K
import _suna_kit as S
import _pass_helpers as P
import _prop_anim as A

NAME = "suna_wind_screen_cloth"
root, G = S.setup(NAME)
M = S.mats("apricot")
W, B = M["wall"], M["band"]
cl = [K.mat("M_cloth_screen_tan", (0.74, 0.60, 0.42), rough=1.0), K.mat("M_cloth_screen_brown", (0.48, 0.32, 0.20), rough=1.0)]

GAPW = 3.2
ZB = 3.3
for sx in (-1, 1):
    x = sx * (GAPW / 2 + 0.6)
    G.box(W, (x, 0, 2.2), (1.2, 2.4, 4.4), col=True)                    # duvar ucu (sokağı kuran evlerin köşesi)
    G.box(B, (x, 0, 0.15), (1.3, 2.5, 0.3), col=True)
    G.box(B, (x, 0, 4.45), (1.3, 2.5, 0.18), col=True)
    G.box(M["iron"], (sx * (GAPW / 2 + 0.02), -0.0, ZB), (0.05, 0.36, 0.36))   # kelepçe plakası
P.beam(root, "nb_beam", (-GAPW / 2 - 0.4, 0, ZB), (GAPW / 2 + 0.4, 0, ZB), 0.22, 0.24, M["wood"])
for k in range(5):   # perde halkaları
    x = -GAPW / 2 + 0.1 + k * (GAPW - 0.2) / 4
    K.cyl(root, "nb_ring%d" % k, (x, -0.14, ZB - 0.02), 0.04, 0.02, M["iron"], segs=8, axis='X')
G.flush()

an = S.Anim(root, NAME)
NS = 4
sw = GAPW / NS + 0.12              # şeritler 12 cm üst üste biner
H = ZB - 0.12 - 0.35
for k in range(NS):
    xc = -GAPW / 2 + (k + 0.5) * GAPW / NS
    y = -0.16 - 0.012 * (k % 2)    # bindirme için ön / arka sıra
    o = an.hang("strip%d" % k, (xc, y, ZB - 0.12), sw, H, cl, mat_fn=lambda u, v: 1 if (v > 0.9 or v < 0.05) else 0,
                axis='X', ncol=2, nb=5, amp=5.0, cyc=2, phase=k * 0.9, nu=4, nv=16, thick=0.012, gust=1.2)
rig = an.done()
S.box_uv(root, scale=3.0)
S.report(root)
A.finish_anim(root, NAME, rig, S.N_LOOP, check_frames=(0, 60, 120, 180), view=(15, 6), zoom=0.8)
