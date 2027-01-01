"""K1 kubbe çatıları birbirine bağlayan kerpiç kemer köprü (sokak üstünde).
Kaynak: plan §3.2 K1; refs/suna/Kazekage_Residence.jpg (kerpiç kütle, yuvarlak silme bandı, kalın söveler),
refs/suna/Sunagakure.jpg (sık dokulu tambur evler arasında dar sokaklar). Kanonda köprünün yakın görseli yok.
Ölçü: sokak 8 m; köprü güvertesi teras kotunda (+3,2 m = suna_house_dome_a/b/d teras yüksekliği), iki ucu 0,8 m
duvar tepesine oturur; altında kemer (sokakta 2,55 m+ geçiş yüksekliği), iki yanda 1,1 m kerpiç korkuluk.
Görüntüdeki iki tambur yalnız bağlam (glb'ye girmez). Orijin = köprü ortası, sokak zemini; köprü X boyunca.
Kemerin ortasından sarkan bez afiş rüzgârda dalgalanır.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asset_kit as K
import big_kit as BK
import _suna_kit as S
import _pass_helpers as P
import _prop_anim as A

NAME = "suna_dome_bridge"
root, G = S.setup(NAME)
M = S.mats("ochre")
W, B = M["wall"], M["band"]
m_ban = [K.mat("M_cloth_suna_cream", (0.93, 0.88, 0.76), rough=0.95), K.mat("M_cloth_suna_red", (0.66, 0.20, 0.14), rough=0.95)]

SPAN = 8.0
ZT = 3.2               # güverte yüzü
BW = 2.4               # köprü genişliği (iç 2,0)
XE = SPAN / 2 + 0.8    # duvara oturan uç
ZS = 1.9               # kemer üzengisi
ZK = 2.55              # kemer tepesi (alt yüz)
pts = [(-XE, ZT)]
pts.append((XE, ZT))
pts.append((XE, ZS - 0.2))
pts.append((SPAN / 2, ZS - 0.2))
n = 16
for k in range(n + 1):   # basık kemer (elips) alt yüz
    t = k / n
    a = math.pi * t
    pts.append((SPAN / 2 * math.cos(a), ZS + (ZK - ZS) * math.sin(a)))
pts.append((-SPAN / 2, ZS - 0.2))
pts.append((-XE, ZS - 0.2))
P.front_prism(root, "deck", [(x, z) for x, z in pts], -BW / 2, BW / 2, W, col=True)
# kemer alnı: iki yüzde kemer boyunca kabarık şerit (kaynaktaki yastık silme dili)
for sy in (-1, 1):
    band = []
    for k in range(n + 1):
        a = math.pi * k / n
        band.append((SPAN / 2 * math.cos(a) * 1.0, sy * (BW / 2 + 0.06), ZS + (ZK - ZS) * math.sin(a) + 0.12))
    G.tube(B, band, 0.13, segs=6)
    # güverte kenarı silmesi + korkuluk
    G.box(B, (0, sy * (BW / 2 + 0.05), ZT - 0.12), (2 * XE, 0.2, 0.22))
    P.front_prism(root, "par_%d" % (sy > 0), [(-XE + 0.4, ZT), (XE - 0.4, ZT), (XE - 0.4, ZT + 1.0), (XE - 0.5, ZT + 1.1),
                                                 (-XE + 0.5, ZT + 1.1), (-XE + 0.4, ZT + 1.0)],
                  sy * BW / 2 - (0.22 if sy > 0 else 0), sy * BW / 2 + (0.0 if sy > 0 else 0.22), W, col=True)
    for k in range(-2, 3):   # korkulukta yağmur / kum tahliye delikleri (yuvarlak, koyu)
        G.cyl(M["dark"], (k * 1.4, sy * (BW / 2 + 0.005), ZT + 0.08), 0.07, 0.06, segs=8, axis='Y')
# üzengi taşları (kemerin duvara oturduğu yer)
for sx in (-1, 1):
    G.box(B, (sx * (SPAN / 2 + 0.1), 0, ZS - 0.1), (0.5, BW + 0.2, 0.25))
# afiş askı demiri (kemer tepesinin altında)
G.box(M["iron"], (0, -BW / 2 - 0.02, ZK + 0.05), (1.5, 0.05, 0.05))
for sx in (-0.7, 0.7):
    G.box(M["iron"], (sx, -BW / 2 + 0.05, ZK + 0.1), (0.05, 0.2, 0.12))
G.flush()

# bağlam: iki ev tamburu (glb dışı)
ctx = P.ctx_root(NAME)
Gc = BK.Geo(ctx)
for sx in (-1, 1):
    S.drum(Gc, W, sx * (SPAN / 2 + 3.2), 0, 3.2, 0, ZT)
    S.parapet_ring(Gc, W, sx * (SPAN / 2 + 3.2), 0, 3.2, ZT, gaps=[(math.radians(160 if sx > 0 else -20), math.radians(200 if sx > 0 else 20))])
    S.dome(Gc, W, sx * (SPAN / 2 + 3.2), 0, 2.25, ZT, 2.0)
Gc.flush()

an = S.Anim(root, NAME)
an.hang("banner", (0, -BW / 2 - 0.06, ZK + 0.02), 1.3, 1.6, m_ban, mat_fn=lambda u, v: 1 if 0.25 < v < 0.75 and 0.2 < u < 0.8 else 0,
        axis='X', ncol=2, nb=4, amp=9, cyc=2, nu=8, nv=12)
rig = an.done()
S.box_uv(root, scale=3.0)
S.report(root)
A.finish_anim(root, NAME, rig, S.N_LOOP, check_frames=(0, 60, 120, 180), view=(15, 8), zoom=0.7)
