"""İmza modülü: DALGALAR • Tersane rampası — 11×5×3 yarım tekne kabuğu, görünür eğri omurgalar, yama tahtaları; yürüyüş
kabuk dışında. Kaynak: _tmp/cw04/x imza.csv / bolge.csv ("kızak boyunca açık yol", "alt geçit kıyıya paralel", "yel geldikçe
bir bez şerit hareket eder") / Atlas s.18 kesiti (kafes ayaklı tabliye, altta kuru çakıl). U=9 (tekne terası), L=2 (taşlık),
fark 7 m; kesişim 68°.
Mantık: tersanenin yüksek tekne terası (ahşap kafes ayaklar, alt yol iki ayak sırası arasından kıyıya paralel geçer).
Terasın üstünde kızak takozlarına oturmuş yarısı kaplanmış tekne: -Y yarısı yama tahtalı kaplama, +Y yarısı çıplak eğri
omurgalar (kaburga), yanlardan payandalı. Yürüyüş teknenin dışında +Y şeridinde (2,4 m, iki yanda 1,05 m korkuluk).
Omurga tepesine bağlı tek bez şerit rüzgârda dalgalanır.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _sig_kit import *

S = Sig("waves", 7.0, 68.0)
H = S.H; G = S.G
m_wd = K.mat("M_sig_yard_wood", (0.58, 0.46, 0.33))
m_wd2 = K.mat("M_sig_yard_wood_dark", (0.36, 0.28, 0.20))
m_rib = K.mat("M_sig_hull_rib", (0.62, 0.48, 0.32))
m_plk = K.mat("M_sig_hull_plank", (0.50, 0.38, 0.27))
m_patch = K.mat("M_sig_hull_patch", (0.70, 0.60, 0.44))
m_tar = K.mat("M_sig_hull_tar", (0.20, 0.17, 0.15))
m_cloth = K.mat("M_sig_wind_cloth", (0.82, 0.30, 0.18))
m_st = K.mat("M_sig_wet_stone", (0.40, 0.42, 0.44), rough=0.4)
mc = mats_common()

XL = 8.0
YA, YB = -4.6, 3.4                    # teras eni (tekne + yürüyüş)
# ---------------------------------------------------------------- teras: ayak sıraları x=±4,6 (alt yol arasından), uçlar yamaçta
for x in (-4.6, 4.6):
    for y in (YA + 0.3, -1.6, 1.2, YB - 0.3):
        G.cyl(m_st, (x, y, 0.2), 0.45, 0.4, segs=8)
        G.box(m_wd2, (x, y, H / 2), (0.35, 0.35, H - 0.2))
    G.seg_box(m_wd2, (x, YA + 0.3, 0.6), (x, YB - 0.3, H - 0.8), 0.15, 0.15, up=(1, 0, 0))
    G.seg_box(m_wd2, (x, YB - 0.3, 0.6), (x, YA + 0.3, H - 0.8), 0.15, 0.15, up=(1, 0, 0))
    G.box(m_wd2, (x, (YA + YB) / 2, H - 0.55), (0.4, YB - YA + 0.4, 0.4))
    S.col("W", "bent%d" % (x > 0), (x, (YA + YB) / 2, H / 2 - 0.4), (0.5, YB - YA, H - 0.8))
for y in (YA + 0.3, -1.6, 1.2, YB - 0.3):
    G.box(m_wd2, (0, y, H - 0.35), (2 * XL + 1, 0.35, 0.3))
    for sx in (-1, 1):
        G.seg_box(m_wd, (sx * 4.6, y, H - 2.6), (sx * 2.4, y, H - 0.5), 0.16, 0.16, up=(0, 1, 0))
x = -XL - 1
while x < XL + 1:
    G.box(m_wd, (x + 0.16, (YA + YB) / 2, H - 0.07), (0.3, YB - YA, 0.14)); x += 0.33
S.deck("walk", (-XL - 2.0, 2.2, H), (XL + 2.0, 2.2, H), 2.4)
S.col("W", "terrace", (0, -1.6, H - 0.3), (2 * XL + 1, 5.6, 0.5))
S.rail([(-XL - 1, YB - 0.05, H), (XL + 1, YB - 0.05, H)], m_wd2, m_wd, tag="railO", spacing=2.0)
S.rail([(-XL - 1, 0.95, H), (XL + 1, 0.95, H)], m_wd2, m_wd, tag="railI", spacing=2.0)

# ---------------------------------------------------------------- tekne: 11 m, en 5, yükseklik 3 (omurga + kaburgalar)
HY = -1.8                                  # tekne ekseni (+Y küpeşte y=0,7: iç korkuluktan 0,25 m geride)
KZ = H + 0.55                              # omurga altı (takozların üstü)
HLEN = 5.5
def half_w(x):
    t = min(abs(x) / HLEN, 1.0)
    return 2.5 * math.sqrt(max(0.0, 1 - t ** 2.2))
def rib_pt(x, s, side):
    """s: 0 omurga -> 1 küpeşte. Kesit: yuvarlak karinalı U."""
    w = half_w(x)
    a = s * math.pi / 2
    y = HY + side * w * math.sin(a)
    z = KZ + 3.0 * (1 - math.cos(a)) * 0.75 + 0.75 * s
    return Vector((x, y, z))
G.box(m_tar, (0, HY, KZ - 0.15), (2 * HLEN + 0.6, 0.32, 0.4))            # omurga (salma)
G.seg_box(m_rib, (HLEN + 0.2, HY, KZ), (HLEN + 0.9, HY, KZ + 3.4), 0.3, 0.3, up=(0, 1, 0))   # baş bodoslama
G.seg_box(m_rib, (-HLEN - 0.2, HY, KZ), (-HLEN - 0.5, HY, KZ + 3.1), 0.3, 0.3, up=(0, 1, 0))  # kıç
for k in range(-6, 7):                                                     # kızak takozları
    if k % 2 == 0:
        G.box(m_wd2, (k * 0.8, HY, KZ - 0.42), (0.5, 1.2, 0.3))
stations = [-HLEN + 0.5 + 0.84 * i for i in range(13)]
NS = 9
for x in stations:
    for side in (-1, 1):
        pts = [rib_pt(x, i / (NS - 1), side) for i in range(NS)]
        G.tube(m_rib, pts, 0.07, segs=5, cap=True)
# -Y yarısı kaplama (strakes) + yama tahtaları; +Y yarısı çıplak
rnd = random.Random(4)
for j in range(8):
    s0 = j / 8; s1 = (j + 1) / 8
    for i in range(len(stations) - 1):
        xa, xb = stations[i], stations[i + 1]
        a0 = rib_pt(xa, (s0 + s1) / 2, -1); b0 = rib_pt(xb, (s0 + s1) / 2, -1)
        h = (rib_pt(xa, s1, -1) - rib_pt(xa, s0, -1)).length
        nrm = (a0 - Vector((xa, HY, KZ + 1.6))); nrm.x = 0; nrm.normalize()
        m = m_patch if rnd.random() < 0.12 else m_plk
        G.seg_box(m, a0 + nrm * 0.08, b0 + nrm * 0.08, h + 0.02, 0.05, up=nrm)
for side in (-1, 1):                                                       # küpeşte + yan payandalar
    G.tube(m_rib, [rib_pt(x, 1.0, side) + Vector((0, 0, 0.05)) for x in stations], 0.09, segs=5)
    for x in (-3.0, 0.0, 3.0):
        p = rib_pt(x, 0.55, side)
        G.seg_box(m_wd2, p, Vector((x, HY - 2.6, H + 0.05)), 0.14, 0.14) if side < 0 else \
            G.seg_box(m_wd2, p, Vector((x, 0.75, H + 0.05)), 0.14, 0.14)
S.col_hull("W", "hull", [rib_pt(x, s, sd) for x in (stations[0], 0.0, stations[-1]) for s in (0.0, 1.0) for sd in (-1, 1)])
S.lower_path(18.0, mc["path"], mc["edge"])
G.flush()

# bez şerit (orta kaburganın +Y küpeşte ucuna bağlı)
TOPC = rib_pt(stations[7], 1.0, -1) + Vector((0, -0.12, 0.05))   # dış (-Y) küpeşteye bağlı, yürüyüşten uzak
segs = []
for k in range(4):
    segs.append(S.part("cloth%d" % k, lambda g, k=k: g.box(m_cloth, TOPC + Vector((0, -0.03, -0.25 - 0.5 * k)), (0.22, 0.015, 0.48))))
S.measure()
m_slope = K.mat("_ctx_dune_grass", (0.62, 0.64, 0.45))
S.ctx_cut(5.2, 5.2, m_slope, batter=0.3)
S.figure(S.P(0, 3.0, 0)); S.figure((-2.0, 2.2, H)); S.C.flush()

rig = S.rig_begin()
ch = rig.chain("cl", TOPC, (0, 0, -1), 2.0, 4)
rig.done()
for o, b in zip(segs, ch):
    rig.bind_rigid(o, b)
def pose(f, p):
    return {b: (math.radians(12 + 5 * k) * math.sin(2 * p - 0.9 * k) - math.radians(10), 0, math.radians(6) * math.sin(3 * p - k)) for k, b in enumerate(ch)}
S.finish(pose)
