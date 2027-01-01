"""İmza modülü: SES • Toprağın altındaki yankı — 9×5×4 bazalt galeri, geçmeli kil borular, 1 m çaplı ışıklık ve üstünde
ahşap ızgara. Kaynak: _tmp/cw04/x imza.csv / bolge.csv ("tarlanın yüzeyini düz tut", "su tarlası tavanı delmesin") /
Atlas s.11 kesiti (kütle içinde galeri, üstte iki ışıklık ağzı). U=148 (çeltik yolu), L=135 (yeraltı sarnıcı), fark 13 m;
kesişim 79°.
Mantık: alt yol bazalt sütunlu galeriden (alt yol yönünde 9 m) geçer, tavan bazalt kirişler. Galerinin ortasından 1 m
çaplı ışıklık kuyusu 9 m toprak örtüyü delip çeltik yolunun (toprak set) ortasına çıkar; ağzı yükseltilmiş taş bilezik
+ üstünden yürünen ahşap ızgara (tarla suyu sete girmez). Tarlanın drenajı geçmeli kil borularla galeriye iner, döşeme
oluğunda ilerleyip galeri ucundaki sarnıç teknesine dökülür (su akar).
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _sig_kit import *

S = Sig("sound", 13.0, 79.0)
H = S.H; G = S.G
m_bas = K.mat("M_sig_basalt", (0.25, 0.26, 0.28))
m_bas2 = K.mat("M_sig_basalt_light", (0.36, 0.37, 0.39))
m_earth = K.mat("M_sig_paddy_earth", (0.48, 0.38, 0.28))
m_bund = K.mat("M_sig_paddy_bund", (0.56, 0.47, 0.32))
m_clay = K.mat("M_sig_clay_pipe", (0.72, 0.42, 0.26))
m_clay2 = K.mat("M_sig_clay_pipe_joint", (0.58, 0.32, 0.20))
m_wood = K.mat("M_sig_wood_post", (0.52, 0.38, 0.25))
m_st = K.mat("M_sig_river_stone", (0.60, 0.58, 0.52))
m_wa, m_foam = A.water_mats()
mc = mats_common()

GL, GW, GH = 9.0, 5.0, 4.0       # galeri (alt yol boyu, en, yükseklik)
CW = 1.95                        # iç yarı genişlik (sütun iç yüzü)
SH = S.P(0, 0, 0)                # ışıklık ekseni (kesişim noktası)

def plug(g):
    S.lump(g, m_earth, S.P(0, 0, H / 2), (11.0, 9.6, H + 0.4), seed=3, rough=0.1, cuts=3, xa=S.pdir, flat_top=H - 0.35, flat_bot=-0.4)   # tarla tabanı H-0,35
body = S.part("plug", plug)
S.carve(body, [S.bore([(-2.5, -1.0), (2.5, -1.0), (2.5, GH), (-2.5, GH)]),
               lambda g, m: g.cyl(m, (SH.x, SH.y, H / 2 + 1), 0.78, H + 4, segs=16)])
S.col_from(body, "W", "plug")

# bazalt sütun duvarları (altıgen prizmalar) + tavan kirişleri
rnd = random.Random(4)
for sx in (-1, 1):
    y = -GL / 2 + 0.25
    while y < GL / 2:
        r = rnd.uniform(0.24, 0.3)
        c = S.P(sx * (CW + r), y, 0)
        G.cyl(m_bas if rnd.random() > 0.3 else m_bas2, (c.x, c.y, (GH - 0.6) / 2), r, GH - 0.6 + rnd.uniform(-0.05, 0.1), segs=6, smooth=False)
        y += 2 * r * 0.95
    S.col("W", "wall%d" % (sx + 1), S.P(sx * (CW + 0.3), 0, (GH - 0.6) / 2), (0.6, GL, GH - 0.6), S.pdir, S.ldir)
for i in range(9):
    y = -GL / 2 + 0.5 + i * 1.0
    if abs(y) < 0.9:
        continue                                                  # ışıklık açıklığı
    S.pbox(G, m_bas2 if i % 2 else m_bas, 0, y, GH - 0.3, (2 * CW + 1.2, 0.85, 0.6))
for sy in (-1, 1):                                                # ışıklık çevresinde başlık kirişleri
    S.pbox(G, m_bas, 0, sy * 0.95, GH - 0.3, (2 * CW + 1.2, 0.5, 0.6))
S.col("W", "roof", S.P(0, 0, GH - 0.3), (2 * CW + 1.2, GL, 0.6), S.pdir, S.ldir)
# portal yüzleri: bazalt lento
for sy in (-1, 1):
    S.pbox(G, m_bas, 0, sy * (GL / 2 + 0.2), GH - 0.2, (2 * CW + 1.6, 0.5, 0.8))
# ışıklık: taş bilezik (kuyu astarı), set üstünde yükseltilmiş ağız, ahşap ızgara
G.lathe(m_st, SH.x, SH.y, [(0.5, GH - 0.6), (0.78, GH - 0.6), (0.78, H - 0.4), (0.5, H - 0.4)], segs=16)
G.lathe(m_st, SH.x, SH.y, [(0.5, H), (0.95, H), (0.95, H + 0.12), (0.5, H + 0.12)], segs=16)
for k in range(7):
    o = -0.6 + k * 0.2
    G.box(m_wood, (SH.x + o, SH.y, H + 0.16), (0.08, 1.5, 0.08))
    G.box(m_wood, (SH.x, SH.y + o, H + 0.22), (1.5, 0.08, 0.06))
# çeltik yolu (toprak set, 3 m, yüzey H) — iki yanda tarla (bağlamda)
G.box(m_bund, (0, 0, H - 0.2), (22.0, 3.2, 0.4))      # set tarladan 0,35 m yüksek
S.deck("bund", (-11.0, 0, H), (11.0, 0, H), 3.0)

# geçmeli kil borular: tavandan inen düşey kol + döşeme oluğunda yatay kol -> sarnıç teknesi
PX = 1.75
def clay_run(p0, p1, r=0.15):
    p0 = Vector(p0); p1 = Vector(p1); L = (p1 - p0).length; n = max(1, int(L / 0.9))
    for k in range(n):
        a = p0.lerp(p1, k / n); b = p0.lerp(p1, (k + 1) / n)
        G.tube(m_clay, [a, b], r, segs=8)
        G.tube(m_clay2, [b - (b - a).normalized() * 0.12, b + (b - a).normalized() * 0.02], r * 1.3, segs=8)   # geçme ağzı
top_v = S.P(PX, -3.6, GH - 0.6); bot_v = S.P(PX, -3.6, 0.05)
clay_run(top_v + Vector((0, 0, 0.6)), bot_v)
S.pprism(G, m_bas2, [(PX - 0.25, -0.02), (PX + 0.25, -0.02), (PX + 0.25, 0.03), (PX - 0.25, 0.03)], -GL / 2, GL / 2 + 0.6)
clay_run(S.P(PX, -3.6, -0.06), S.P(PX, GL / 2 + 0.35, -0.06), r=0.13)
# sarnıç teknesi (galeri ucunda, oluğun bittiği yer)
TC = S.P(PX, GL / 2 + 1.15, 0)
S.pbox(G, m_st, PX, GL / 2 + 1.15, -0.25, (1.4, 1.4, 0.7))
S.pbox(G, m_wa, PX, GL / 2 + 1.15, 0.02, (1.1, 1.1, 0.06))
S.col("W", "basin", TC + Vector((0, 0, -0.25)), (1.4, 1.4, 0.7), S.pdir, S.ldir)
S.lower_path(GL + 6.0, mc["path"], mc["edge"], width=3.0)
# alt yol şeridi oluğun soluna kayık değil: şerit merkezde, oluk şerit kenarının dışında (x'=1,62 > 1,5)
G.flush()

spill_pts = [S.P(PX, GL / 2 + 0.42, -0.02) + Vector((0, 0, 0.1 - 0.4 * t * t)) + S.ldir * (0.35 * t) for t in (0, 0.25, 0.5, 0.75, 1.0)]
spill, spill_path = A.ribbon(S.root, "spill", spill_pts, 0.16, 0.03, m_wa)
fl_s = A.Flow(None, S.root, "fs", spill_path, [(0.0, 1.0)], 3, 3, m_foam, length=0.12, width=0.03, lift=0.02, fade=0.05, side=S.pdir)
fl_b = A.Flow(None, S.root, "fb", A.Path([TC + Vector((0, 0, 0.055)) - S.ldir * 0.4, TC + Vector((0, 0, 0.055)) + S.ldir * 0.45]),
              [(-0.3, 1.0), (0.0, 0.8), (0.3, 1.1)], 2, 1, m_foam, length=0.18, width=0.03, lift=0.0, fade=0.15, side=S.pdir)
S.measure()

m_pad = K.mat("_ctx_paddy", (0.45, 0.62, 0.55))
for sy in (-1, 1):
    S.C.box(m_pad, (0, sy * 8.0, H - 0.35), (22.0, 12.8, 0.1))
S.figure(S.P(-0.3, -2.0, 0)); S.figure((-3.0, 0, H)); S.C.flush()

rig = S.rig_begin()
for fl in (fl_s, fl_b):
    fl.rig = rig; fl.bones()
rig.done()
for fl in (fl_s, fl_b):
    fl.build()
def pose(f, p):
    out = {}
    for fl in (fl_s, fl_b):
        fl.pose(f, N, out)
    return out
S.finish(pose)
