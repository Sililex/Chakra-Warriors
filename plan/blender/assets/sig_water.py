"""İmza modülü: SU • Sis altında eski liman — 16×4×3,5 kazık galeri; 4 m'de bir çift ayak, üstte ağ kasnağı, yanda mor
kiremit saçak. Kaynak: _tmp/cw04/x imza.csv / bolge.csv ("köprü altından ikinci yaya yolu geçer") / Atlas s.17 kesiti
(kafes ayaklar, altta su). U=12 (ağ galerisi), L=2 (kayık yolu), fark 10 m; kesişim 104°.
Mantık: kazık çiftleri (x = -6,3 / -2,3 / 2,3 / 6,3; orta aralık 4,6 m alt yolu açık bırakır) taş pabuçlarla zemine
oturur, çapraz bağlı. Tabliye üstünde 3,5 m galeri: +Y yanında mor kiremit tek eğimli saçak (Kiri tarzı), üstünde ağ
kasnağı (ağ sarma tamburu) iki dirsekte; çözülmüş ağ kasnaktan galerinin dışına (alt yoldan uzakta) sarkar ve sisli
rüzgârla dalgalanır. Korkuluk 1,05 m.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _sig_kit import *

S = Sig("water", 10.0, 104.0)
H = S.H; G = S.G
m_pile = K.mat("M_sig_harbor_pile", (0.36, 0.30, 0.26))
m_wd = K.mat("M_sig_harbor_wood", (0.50, 0.42, 0.34))
m_wd2 = K.mat("M_sig_harbor_wood_dark", (0.30, 0.26, 0.23))
m_tile = K.mat("M_sig_purple_tile", (0.42, 0.30, 0.52))
m_tile2 = K.mat("M_sig_purple_tile_dark", (0.30, 0.21, 0.38))
m_net = K.mat("M_sig_net", (0.30, 0.36, 0.34))
m_st = K.mat("M_sig_wet_stone", (0.40, 0.42, 0.44), rough=0.4)
m_float = K.mat("M_sig_net_float", (0.85, 0.55, 0.20))
mc = mats_common()

XL = 8.0
PX = (-7.2, -3.5, 3.5, 7.2)      # orta açıklık 7 m: 104° çapraz alt yol + pabuçlar arası ≥0,6 m pay
# ---------------------------------------------------------------- kazık çiftleri + taş pabuç + çapraz bağ
for x in PX:
    for sy in (-1, 1):
        G.cyl(m_st, (x, sy * 1.6, 0.25), 0.55, 0.5, segs=8)
        G.cyl(m_pile, (x, sy * 1.6, H / 2), 0.22, H - 0.2, segs=8)
    G.seg_box(m_wd2, (x, -1.6, 0.9), (x, 1.6, H - 1.0), 0.14, 0.14, up=(1, 0, 0))
    G.seg_box(m_wd2, (x, 1.6, 0.9), (x, -1.6, H - 1.0), 0.14, 0.14, up=(1, 0, 0))
    G.box(m_wd2, (x, 0, H - 0.75), (0.35, 4.4, 0.3))
    S.col("W", "piles%d" % int(x * 10 + 100), (x, 0, H / 2 - 0.5), (0.5, 3.7, H - 1.0))
for sy in (-1, 1):
    G.box(m_wd2, (0, sy * 1.6, H - 0.45), (2 * XL + 1, 0.3, 0.3))
    for xa, xb in ((-7.2, -3.5), (3.5, 7.2)):            # boyuna dirsek (orta açıklık boş)
        G.seg_box(m_wd2, (xa, sy * 1.6, H - 3.0), (xb, sy * 1.6, H - 0.8), 0.14, 0.14, up=(0, 1, 0))
x = -XL - 1
while x < XL + 1:
    G.box(m_wd, (x + 0.15, 0, H - 0.06), (0.28, 4.0, 0.12)); x += 0.31
S.deck("gallery", (-XL - 2.0, 0, H), (XL + 2.0, 0, H), 3.8)
# ---------------------------------------------------------------- galeri: dikmeler, tek eğimli mor kiremit saçak (+Y)
for x in [-XL + 2.0 * i for i in range(9)]:
    G.box(m_wd2, (x, 1.85, H + 1.6), (0.2, 0.2, 3.2))
    G.box(m_wd2, (x, -1.85, H + 1.2), (0.18, 0.18, 2.4))
    G.seg_box(m_wd2, (x, -1.95, H + 2.45), (x, 2.9, H + 3.25), 0.16, 0.2)
rows = 9
for r in range(rows):
    t0 = r / rows; t1 = (r + 1) / rows
    ya = -1.95 + 4.85 * t0; yb = -1.95 + 4.85 * t1
    za = H + 2.55 + 0.8 * t0; zb = H + 2.55 + 0.8 * t1
    G.seg_box(m_tile if r % 2 else m_tile2, (-XL - 0.6, yb, zb + 0.08), (XL + 0.6, ya, za + 0.08 + 0.05), (Vector((0, yb - ya, zb - za))).length + 0.1, 0.1, up=(0, 0, 1))
for x in [-XL - 0.5 + 0.5 * i for i in range(34)]:          # saçak ucu yuvarlak kiremit başları
    G.cyl(m_tile2, (x, 2.95, H + 3.38), 0.11, 0.18, segs=6, axis='Y')
S.col("W", "roof", (0, 0.5, H + 3.0), (2 * XL + 1.2, 5.0, 0.6))
# ağ kasnağı: saçak sırtında iki dirsek üstünde tambur
DR = Vector((4.6, -1.3, H + 3.15))
for dx in (-1.6, 1.6):
    G.box(m_wd2, (DR.x + dx, DR.y, DR.z - 0.15), (0.2, 0.3, 0.9))
G.cyl(m_wd, DR + Vector((0, 0, 0.45)), 0.55, 3.0, segs=12, axis='X')
G.cyl(m_net, DR + Vector((0, 0, 0.45)), 0.6, 2.6, segs=12, axis='X')
for dx in (-1.5, 1.5):
    G.cyl(m_wd2, DR + Vector((dx, 0, 0.45)), 0.72, 0.1, segs=12, axis='X')
# korkuluk
S.rail([(-XL - 1, -1.95, H), (XL + 1, -1.95, H)], m_wd2, m_wd, tag="railS", spacing=2.0)
S.rail([(-XL - 1, 1.95, H), (XL + 1, 1.95, H)], m_wd2, m_wd, tag="railN", spacing=2.0)
S.lower_path(18.0, mc["path"], mc["edge"])
G.flush()

# ---------------------------------------------------------------- sarkan ağ: kasnaktan galeri dışına (-Y), 3 şerit zincir
TOP = DR + Vector((0, -0.6, 0.45))
nets = []
for j, dx in enumerate((-1.0, 0.0, 1.0)):
    segs = []
    for k in range(3):
        top = TOP + Vector((dx, -0.15, -0.9 * k))
        def mk(g, top=top, k=k):
            for i in range(5):
                g.box(m_net, top + Vector((-0.45 + i * 0.225, 0, -0.45)), (0.02, 0.02, 0.9))
            for i in range(5):
                g.box(m_net, top + Vector((0, 0, -0.1 - i * 0.2)), (0.95, 0.02, 0.02))
            if k == 2:
                for i in range(3):
                    g.sphere(m_float, top + Vector((-0.3 + i * 0.3, 0, -0.88)), 0.06, segs=6, rings=4)
        segs.append(S.part("net%d_%d" % (j, k), mk))
    nets.append((TOP + Vector((dx, -0.15, 0)), segs))
S.measure()
m_sea = K.mat("_ctx_sea", (0.30, 0.48, 0.55))
m_slope = K.mat("_ctx_harbor_rock", (0.42, 0.44, 0.45))
S.ctx_cut(7.8, 7.8, m_slope, batter=0.1)
S.pbox(S.C, m_sea, 4.5, 0, -0.3, (5.0, 10.0, 0.2))
S.figure(S.P(0, 3.0, 0)); S.figure((-3.0, 0, H)); S.C.flush()

rig = S.rig_begin()
chains = []
for j, (top, segs) in enumerate(nets):
    chains.append(rig.chain("n%d_" % j, top, (0, 0, -1), 2.7, 3))
rig.done()
for (top, segs), ch in zip(nets, chains):
    for o, b in zip(segs, ch):
        rig.bind_rigid(o, b)
def pose(f, p):
    out = {}
    for j, ch in enumerate(chains):
        for k, b in enumerate(ch):
            out[b] = (math.radians(5 + 3 * k) * math.sin(p - 0.7 * k + j * 0.9) - math.radians(4), 0, math.radians(3) * math.sin(2 * p + j))
    return out
S.finish(pose)
