"""İmza modülü: TOPRAK • Eski ocak — 24×6×7 taş viyadük modülü, dikdörtgen ana bloklar, alt yüzde üç ton tüf, yığma yan
dolgular. Kaynak: _tmp/cw04/x imza.csv / bolge.csv ("kemer üzerinden geçerken aşağıdaki iz hâlâ görünsün") / Atlas s.09.
U=312 (taş viyadük), L=292 (galeri), fark 20 m; kesişim 98°.
Mantık: üç kemerli viyadük modülü (z 13..20); orta 6 m'lik kemerin ayakları (kesme dikdörtgen bloklar) ocak tabanına
(alt yol) iner, yan kemerler yamaç üstünde, uç ayaklar yamaca gömülür. Kemer içleri üç ton tüf şeritli, ayak araları
yığma moloz dolgu. Tabliye taş döşeli, iki yanda 1,05 m taş korkuluk. Eski ocak vinci: korkuluktaki ahşap kol + makara,
ipte taş kovası (yol dışına sarkar) sallanır.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _sig_kit import *

S = Sig("earth", 20.0, 98.0)
H = S.H; G = S.G
m_blk = K.mat("M_sig_earth_block", (0.72, 0.62, 0.50))
m_jnt = K.mat("M_sig_earth_joint", (0.52, 0.44, 0.36))
m_rub = K.mat("M_sig_earth_rubble", (0.60, 0.52, 0.44))
m_t1 = K.mat("M_sig_tuff_tone1", (0.86, 0.76, 0.58))
m_t2 = K.mat("M_sig_tuff_tone2", (0.76, 0.58, 0.44))
m_t3 = K.mat("M_sig_tuff_tone3", (0.62, 0.50, 0.46))
m_pave = K.mat("M_sig_earth_paving", (0.66, 0.60, 0.52))
m_wood = K.mat("M_sig_wood_post", (0.52, 0.38, 0.25))
m_rope = K.mat("M_sig_grass_rope", (0.55, 0.42, 0.26))
m_iron = K.mat("M_sig_iron_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6)
mc = mats_common()

ZS = 13.0                       # kemer üzengisi
ARCH = [(-7.5, 2.5), (0.0, 3.0), (7.5, 2.5)]     # (merkez x, yarıçap)
def solid(g):
    # ayaklar: orta ikisi tabana iner, uçtakiler (yamaca gömülü) üzengi altında 4 m
    for x0, x1, z0 in ((-12.0, -10.0, ZS - 5.0), (-5.0, -3.0, 0.0), (3.0, 5.0, 0.0), (10.0, 12.0, ZS - 5.0)):
        S.masonry(g, m_blk, m_jnt, x0, x1, -3.0, 3.0, z0, ZS, faces=("-Y", "+Y", "-X", "+X"), block=(1.9, 0.95), seed=int(x0 * 3) & 255)
        g.box(m_jnt, ((x0 + x1) / 2, 0, z0 + 0.4), (x1 - x0 + 0.6, 6.6, 0.8))     # taban basamağı
    # kemer üstü gövde (yan dolgular yığma moloz, kemer çevresi kesme blok)
    S.masonry(g, m_rub, m_jnt, -12.0, 12.0, -3.0, 3.0, ZS, H - 0.3, faces=("-Y", "+Y"), block=(1.4, 0.7), proud=0.08, seed=17, top=m_blk)
    g.box(m_blk, (0, 0, H - 0.75), (24.4, 6.4, 0.5))                          # korniş
body = S.part("body", solid)
def arch_cut(cx, r):
    prof = [(cx - r, -1.0), (cx + r, -1.0)] + [(cx + r * math.cos(math.pi * k / 16), ZS + r * math.sin(math.pi * k / 16)) for k in range(17)]
    return lambda g, m: g.yprism(m, prof, -5.0, 5.0)
S.carve(body, [arch_cut(cx, r) for cx, r in ARCH])
S.col_from(body, "W", "body")

# kemer taşları (iki yüz) + iç yüzde üç ton tüf şeritleri
tones = (m_t1, m_t2, m_t3)
for cx, r in ARCH:
    n = 13
    for k in range(n):
        a0 = math.pi * k / n; a1 = math.pi * (k + 1) / n
        p0 = Vector((cx + r * math.cos(a0), 0, ZS + r * math.sin(a0))); p1 = Vector((cx + r * math.cos(a1), 0, ZS + r * math.sin(a1)))
        mid = (p0 + p1) / 2; rad = (mid - Vector((cx, 0, ZS))).normalized()
        for sy in (-1, 1):
            G.seg_box(m_blk, mid - (p1 - p0) / 2 + rad * 0.4 + Vector((0, sy * 3.08, 0)), mid + (p1 - p0) / 2 + rad * 0.4 + Vector((0, sy * 3.08, 0)), 0.78, 0.36, up=(0, 1, 0))
        G.seg_box(tones[k % 3], p0 + rad * 0.02, p1 + rad * 0.02, 6.0, 0.06, up=-rad)
    G.box(m_t2, (cx, 0, ZS + r + 0.62), (0.7, 6.3, 0.95))                    # kilit taşı
# döşeme + korkuluk (taş babalar + üst taş kuşak)
x = -12.0
k = 0
while x < 12.0:
    G.box(m_pave if k % 2 else m_t1, (x + 0.4, 0, H - 0.1), (0.78, 5.0, 0.2)); x += 0.8; k += 1
for sy in (-1, 1):
    for i in range(13):
        G.box(m_blk, (-11.5 + i * 23.0 / 12, sy * 2.75, H + 0.45), (0.45, 0.5, 0.9))
    G.box(m_blk, (0, sy * 2.75, H + RAIL_H - 0.08), (24.0, 0.55, 0.16))
    S.col("U", "parapet%d" % (sy + 1), (0, sy * 2.75, H + RAIL_H / 2), (24.0, 0.5, RAIL_H))
S.notes.append("taş korkuluk h=1.05")
S.deck("viaduct", (-14.0, 0, H), (14.0, 0, H), 5.0)

# ocak vinci: korkuluğa bağlı ahşap kol + makara (kova +Y dışına, yamaç üstüne sarkar)
JB = Vector((7.6, 2.75, H + 1.0)); TIP = Vector((7.6, 4.9, H + 2.6))
G.box(m_wood, (JB.x, 2.35, H + 1.4), (0.3, 0.3, 2.8))
G.seg_box(m_wood, (JB.x, 2.35, H + 2.6), TIP, 0.22, 0.22)
G.seg_box(m_wood, (JB.x, 2.45, H + 0.6), TIP + Vector((0, -0.4, -0.2)), 0.16, 0.16)
G.cyl(m_iron, TIP + Vector((0, 0, -0.15)), 0.2, 0.12, segs=10, axis='X')
G.cyl(m_wood, (JB.x - 0.2, 2.2, H + 1.2), 0.18, 0.5, segs=8, axis='X')          # çıkrık
S.col("U", "crane", (JB.x, 2.35, H + 1.4), (0.35, 0.35, 2.8))
S.lower_path(22.0, mc["path"], mc["edge"])
G.flush()

HOOK = TIP + Vector((0, 0, -0.3))
def mk_bucket(g):
    g.tube(m_rope, [HOOK, HOOK + Vector((0, 0, -3.2))], 0.02, segs=4)
    c = HOOK + Vector((0, 0, -3.6))
    g.cyl(m_wood, c, 0.42, 0.6, segs=10, r2=0.5)
    g.cyl(m_iron, c + Vector((0, 0, 0.22)), 0.51, 0.06, segs=10)
    g.seg_box(m_iron, c + Vector((-0.48, 0, 0.3)), HOOK + Vector((0, 0, -3.15)), 0.03, 0.03)
    g.seg_box(m_iron, c + Vector((0.48, 0, 0.3)), HOOK + Vector((0, 0, -3.15)), 0.03, 0.03)
    for k in range(4):
        g.box(m_rub, c + Vector((0.15 * math.cos(k * 1.6), 0.15 * math.sin(k * 1.6), 0.32)), (0.25, 0.22, 0.2))
bucket = S.part("bucket", mk_bucket)
S.measure()

m_slope = K.mat("_ctx_quarry", (0.62, 0.55, 0.45))
S.ctx_cut(5.6, 5.6, m_slope, top_l=ZS - 1.0, top_r=ZS - 1.0, batter=0.25)
S.figure(S.P(0, 3.5, 0)); S.figure((-2.0, 0.0, H)); S.C.flush()

rig = S.rig_begin()
rig.bone("bucket", HOOK, HOOK + Vector((0, 0, -0.5)), roll_z=(0, 1, 0))
rig.done()
rig.bind_rigid(bucket, "bucket")
def pose(f, p):
    return {"bucket": (math.radians(4) * math.sin(p), 0, math.radians(3) * math.sin(p + 1.4))}
S.finish(pose)
