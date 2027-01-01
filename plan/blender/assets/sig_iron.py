"""İmza modülü: DEMİR • Çift geçit — 18×6×6 granit kemer, kömür rengi üç kiriş, taşta gömülü su oluğu, ağır ahşap parapet.
Kaynak: _tmp/cw04/x imza.csv / bolge.csv ("tünelden avluya çık") / Atlas s.15 kesiti (granit kütle içinden tünel).
U=475 (kar siperi), L=452 (taş tünel), fark 23 m; kesişim 108°.
Mantık: alt yol granit kütleyi kesme granit kemerli tünelle (portal yüzleri 18 m geniş, 6,5 m yüksek) geçer. Tünel ağzının
üstünde kömür rengi üç ağır kiriş + tahta örtü = kar siperi (ağza kar / buz düşmesin). Üst yol kütlenin sırtında; yanında
taşa oyulmuş su oluğu kar suyunu toplar, portalın yanındaki (tünel ağzının 3 m dışında) taş çörtenden avluya döker.
Sırtın iki kenarı ağır ahşap parapet (1,05 m).
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _sig_kit import *

S = Sig("iron", 23.0, 108.0)
H = S.H; G = S.G
m_gr = K.mat("M_sig_granite", (0.62, 0.62, 0.64))
m_gr2 = K.mat("M_sig_granite_joint", (0.44, 0.44, 0.47))
m_rock = K.mat("M_sig_granite_rock", (0.52, 0.53, 0.56))
m_coal = K.mat("M_sig_charcoal_beam", (0.16, 0.15, 0.15))
m_wd = K.mat("M_sig_iron_wood", (0.45, 0.33, 0.23))
m_wd2 = K.mat("M_sig_iron_wood_dark", (0.30, 0.22, 0.16))
m_snow = K.mat("M_sig_snow", (0.94, 0.96, 1.0), rough=0.6)
m_wa, m_foam = A.water_mats()
mc = mats_common()

HW, HS = 2.8, 3.0
arc = [(HW * math.cos(math.pi * k / 12), HS + HW * math.sin(math.pi * k / 12)) for k in range(13)]
prof = [(-HW, -1.0), (HW, -1.0)] + arc
YF = 3.5
def solid(g):
    for i, (x, w) in enumerate(((-6.5, 8.0), (0.5, 7.5), (7.0, 7.0))):
        S.lump(g, m_rock, (x, 0, H / 2), (w, 2 * YF + 0.4, H + 0.3), seed=50 + i, rough=0.1, cuts=3, flat_top=H, flat_bot=-0.3)
    for sy in (-1, 1):   # kesme granit portal yüzleri (18 m x 7 m)
        S.masonry(g, m_gr, m_gr2, -9.0, 9.0, sy * YF - 0.35, sy * YF + 0.35, 0.0, 7.0, faces=("+Y",) if sy > 0 else ("-Y",), block=(1.5, 0.75), seed=7 + sy)
        g.box(m_gr2, (0, sy * (YF + 0.2), 7.15), (18.4, 0.9, 0.3))
body = S.part("body", solid)
S.carve(body, [S.bore(prof), S.boxcut((-1.25, 2.2, H), (17.5, 0.6, 0.8))])     # tünel + taşa oyulmuş oluk (x -10..7,5)
S.carve(body, [S.boxcut((7.5, 2.85, H), (0.6, 1.9, 0.8))])                       # oluğun portala dönen kolu
S.col_from(body, "W", "body", top_clip=H - 0.25)
for fy in (YF + 0.35, -YF - 0.35):
    S.voussoirs(G, m_gr, arc, fy, w=0.7, depth=0.35)
G.box(m_wa, (-1.25, 2.2, H - 0.25), (17.4, 0.5, 0.05))
G.box(m_wa, (7.5, 2.9, H - 0.25), (0.5, 1.8, 0.05))
# çörten (portal yüzünden 1 m dışa taşan oluklu taş)
G.box(m_gr2, (7.5, YF + 0.9, H - 0.45), (0.8, 1.4, 0.35))
# kar siperi: kömür rengi üç ağır kiriş (+Y yüzünde, tünel ağzı üstünde) + tahta örtü + üstünde kar
CXF = S.face_pt(0, 0, YF + 0.35).x
for k in range(3):
    x = CXF - 3.0 + 3.0 * k
    G.box(m_coal, (x, YF + 1.6, 7.9), (0.45, 3.6, 0.55))
    G.seg_box(m_coal, (x, YF + 0.4, 6.2), (x, YF + 2.9, 7.65), 0.3, 0.3)
for k in range(14):
    G.box(m_wd2, (CXF - 3.4 + k * 0.52, YF + 1.75, 8.27), (0.48, 3.3, 0.12))
G.box(m_snow, (CXF, YF + 1.75, 8.45), (7.2, 3.2, 0.25))
S.col("W", "snowshed", (CXF, YF + 1.75, 8.1), (7.4, 3.4, 0.6))
# ağır ahşap parapet (iki kenar), dikme + iki kuşak kalası
for sy in (-1, 1):
    y = sy * 3.15
    for x in [-9.6 + 1.6 * i for i in range(13)]:
        G.box(m_wd2, (x, y, H + 0.55), (0.34, 0.34, 1.1))
    G.box(m_wd, (0, y, H + RAIL_H - 0.12), (19.6, 0.36, 0.24))
    G.box(m_wd, (0, y, H + 0.45), (19.6, 0.3, 0.22))
    S.col("U", "parapet%d" % (sy + 1), (0, y, H + RAIL_H / 2), (19.6, 0.36, RAIL_H))
S.notes.append("ağır ahşap parapet h=1.05")
S.deck("ridge", (-11.0, -0.3, H), (11.0, -0.3, H), 3.6)
S.lower_path(20.0, mc["path"], mc["edge"])
G.flush()

# akan su: oluk boyunca, dönüş kolunda, çörtenden düşen ince perde
fl_g = A.Flow(None, S.root, "fg", A.Path([(-9.8, 2.2, H - 0.22), (7.5, 2.2, H - 0.22), (7.5, 3.8, H - 0.22)]), [(-0.12, 1.0), (0.12, 0.8)], 7, 2, m_foam,
              length=0.35, width=0.04, lift=0.0, fade=0.3, side=Vector((0, -1, 0)))
pts = [Vector((7.5, YF + 1.6, H - 0.35))]
for i in range(1, 9):
    t = i / 8 * math.sqrt(2 * (H - 0.4) / 9.81)
    pts.append(Vector((7.5, YF + 1.6 + 0.9 * t, H - 0.35 - 4.905 * t * t)))
fall, fall_path = A.ribbon(S.root, "fall", pts, 0.18, 0.04, m_wa)
fl_f = A.Flow(None, S.root, "ff", fall_path, [(0.0, 1.0)], 6, 4, m_foam, length=0.6, width=0.05, lift=0.03, fade=0.6, side=Vector((-1, 0, 0)))
S.measure()
G.box(m_gr2, (7.5, YF + 1.6 + 0.9 * 2.15, 0.05), (1.4, 1.4, 0.2))   # avlu süzgeç taşı (ölçümden sonra, yolda değil)
G.flush()
S.figure(S.P(0, -2.0, 0)); S.figure((-3.0, -0.3, H)); S.C.flush()

rig = S.rig_begin()
for fl in (fl_g, fl_f):
    fl.rig = rig; fl.bones()
rig.done()
for fl in (fl_g, fl_f):
    fl.build()
def pose(f, p):
    out = {}
    for fl in (fl_g, fl_f):
        fl.pose(f, N, out)
    return out
S.finish(pose)
