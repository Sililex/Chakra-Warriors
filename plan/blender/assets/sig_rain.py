"""İmza modülü: YAĞMUR • Kuru üst cadde — 16×4×5 perçinli menfez (çelik kutu su kanalı), iki kavisli boru, bağımsız
3 m ızgara platform, metal parapet. Kaynak: _tmp/cw04/x imza.csv / bolge.csv / Atlas s.06 kesiti (çelik kafes ayaklar,
iki boru). U=75 (boru üstü), L=61 (tahliye rafı), fark 14 m; kesişim 84°.
Mantık: menfez iki yamaç arasında yağmur suyunu taşır, üstü ızgara kaplı yürüyüş (boruya basılmaz: yol menfezin üstünde);
iki boru menfezin iki yanında askılarla asılı, uçları yamaca girer. Uçlarda çelik ayak çiftleri alt yolu açık bırakır.
Bağımsız ızgara platform kendi kolonunda durur, 12 rıhtlı çelik merdiven tabliye kenarından iner (dış seyirlik).
Hareket: boru flanşından sızan tek damla (kapalı raf altındaki damla ritmi) 4 sn'de 2 kez düşer.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _sig_kit import *

S = Sig("rain", 14.0, 84.0)
H = S.H; G = S.G
m_steel = K.mat("M_sig_rain_steel", (0.36, 0.40, 0.44), rough=0.55, metal=0.5)
m_steel2 = K.mat("M_sig_rain_steel_dark", (0.22, 0.25, 0.28), rough=0.6, metal=0.5)
m_rust = K.mat("M_sig_rain_rust", (0.55, 0.30, 0.18))
m_moss = K.mat("M_sig_rain_moss", (0.28, 0.40, 0.26))
m_pipe = K.mat("M_sig_rain_pipe", (0.30, 0.42, 0.46), rough=0.5, metal=0.4)
m_grate = K.mat("M_sig_rain_grate", (0.18, 0.20, 0.22), rough=0.5, metal=0.6)
m_conc = K.mat("M_sig_rain_concrete", (0.52, 0.54, 0.55))
m_wa, m_foam = A.water_mats()
mc = mats_common()

ZB, ZT = H - 5.0, H - 0.1          # menfez alt / üst
XL = 8.0
# ---------------------------------------------------------------- menfez kutusu + levha ekleri + perçin sıraları + pas
G.box(m_steel, (0, 0, (ZB + ZT) / 2), (2 * XL, 4.0, ZT - ZB))
rnd = random.Random(3)
for x in [-XL + 2.0 * i for i in range(9)]:
    G.box(m_steel2, (x, 0, (ZB + ZT) / 2), (0.16, 4.12, ZT - ZB + 0.06))              # levha eki kuşağı
for sy in (-1, 1):
    for z in (ZB + 0.25, ZB + 2.5, ZT - 0.25):
        x = -XL + 0.25
        while x < XL:
            G.box(m_steel2, (x, sy * 2.03, z), (0.07, 0.06, 0.07)); x += 0.5
    for i in range(6):                                                              # pas izleri (perçin altından akan)
        x = -7 + i * 2.7 + rnd.uniform(-0.4, 0.4)
        G.box(m_rust, (x, sy * 2.012, ZB + 2.0), (0.22, 0.03, 2.6))
    G.box(m_moss, (0, sy * 2.012, ZB + 0.2), (2 * XL, 0.03, 0.35))
G.box(m_steel2, (0, 0, ZB - 0.15), (2 * XL + 0.2, 4.3, 0.3))       # alt başlık
# üst ızgara yürüyüş (ayrı çubuklar)
for i in range(30):
    y = -1.9 + i * 0.131
    G.box(m_grate, (0, y, H - 0.05), (2 * XL + 4, 0.04, 0.1))
for x in [-XL - 2 + 1.0 * i for i in range(21)]:
    G.box(m_grate, (x, 0, H - 0.07), (0.05, 3.9, 0.06))
S.deck("grate", (-XL - 3.0, 0, H), (XL + 3.0, 0, H), 3.8)
S.col("W", "culvert", (0, 0, (ZB + ZT) / 2 - 0.1), (2 * XL, 4.0, ZT - ZB - 0.2))

# ---------------------------------------------------------------- metal parapet (1,05 m), merdiven ağzında açıklık
S.rail([(-XL - 2, -1.95, H), (4.25, -1.95, H)], m_steel2, m_steel, tag="parS1", spacing=1.5, mids=(0.35, 0.7))
S.rail([(6.75, -1.95, H), (XL + 2, -1.95, H)], m_steel2, m_steel, tag="parS2", spacing=1.5, mids=(0.35, 0.7))
S.rail([(-XL - 2, 1.95, H), (XL + 2, 1.95, H)], m_steel2, m_steel, tag="parN", spacing=1.5, mids=(0.35, 0.7))

# ---------------------------------------------------------------- iki kavisli boru (askılı), uçları yamaca girer
def pipe_pts(sy):
    pts = []
    for i in range(15):
        t = i / 14
        x = -XL - 3 + (2 * XL + 6) * t
        z = ZB - 0.9 - 1.3 * math.sin(math.pi * t) + 1.6 * (1 - math.sin(math.pi * t)) ** 3
        pts.append(Vector((x, sy * 2.75, z)))
    return pts
for sy in (-1, 1):
    pts = pipe_pts(sy)
    G.tube(m_pipe, pts, 0.42, segs=12)
    for i in range(1, 14, 2):                 # flanşlar + askılar
        p = pts[i]
        G.cyl(m_steel2, p, 0.5, 0.12, segs=12, axis='X')
        G.seg_box(m_steel2, p + Vector((0, 0, 0.4)), Vector((p.x, sy * 2.1, ZB + 0.3)), 0.08, 0.08)
    S.col_hull("W", "pipe%d" % (sy + 1), [p + Vector((0, dy, dz)) for p in pts[::2] for dy in (-0.45, 0.45) for dz in (-0.45, 0.45)])

# ---------------------------------------------------------------- çelik ayaklar (uçlarda, alt yolu açık bırakır)
for sx in (-1, 1):
    x = sx * 6.3
    for sy in (-1.6, 1.6):
        G.box(m_steel2, (x, sy, ZB / 2 - 0.2), (0.4, 0.4, ZB - 0.3))
        G.box(m_conc, (x, sy, 0.2), (1.0, 1.0, 0.4))
    G.seg_box(m_steel, (x, -1.6, 0.5), (x, 1.6, ZB - 0.6), 0.14, 0.14, up=(1, 0, 0))
    G.seg_box(m_steel, (x, 1.6, 0.5), (x, -1.6, ZB - 0.6), 0.14, 0.14, up=(1, 0, 0))
    G.box(m_steel2, (x, 0, ZB - 0.45), (0.5, 3.8, 0.3))
    S.col("W", "legs%d" % (sx + 1), (x, 0, ZB / 2), (0.5, 3.6, ZB))

# ---------------------------------------------------------------- bağımsız 3 m ızgara platform + kolon + merdiven
PZ = H - 12 * RISE
PC = Vector((5.5, -7.6, PZ))
G.box(m_steel2, (PC.x, PC.y, PZ - 0.15), (3.0, 3.0, 0.2))
for i in range(20):
    G.box(m_grate, (PC.x - 1.45 + i * 0.153, PC.y, PZ - 0.03), (0.04, 2.95, 0.06))
G.cyl(m_steel2, (PC.x, PC.y, PZ / 2), 0.25, PZ, segs=10)
G.box(m_conc, (PC.x, PC.y, 0.25), (1.2, 1.2, 0.5))
for k in range(4):
    a = math.pi / 4 + k * math.pi / 2
    G.seg_box(m_steel, (PC.x, PC.y, PZ - 2.2), (PC.x + 1.3 * math.cos(a), PC.y + 1.3 * math.sin(a), PZ - 0.25), 0.1, 0.1)
S.col("U", "platform", (PC.x, PC.y, PZ - 0.15), (3.0, 3.0, 0.3))
S.col("W", "column", (PC.x, PC.y, PZ / 2), (0.5, 0.5, PZ - 0.3))
S.rail([(PC.x - 1.45, PC.y + 1.45, PZ), (PC.x - 1.45, PC.y - 1.45, PZ), (PC.x + 1.45, PC.y - 1.45, PZ), (PC.x + 1.45, PC.y + 1.45, PZ)],
       m_steel2, m_steel, tag="parP", spacing=1.0, mids=(0.35, 0.7))
for sx in (-1, 1):   # merdiven yan kirişleri
    G.seg_box(m_steel2, (PC.x + sx * 1.22, PC.y + 1.5, PZ - 0.2), (PC.x + sx * 1.22, -2.0, H - 0.2), 0.1, 0.3)
S.stair("U", (PC.x, PC.y + 1.5, PZ), (0, 1), 12, 2.4, m_grate, m_steel2, m_steel, tag="stairP")

S.lower_path(20.0, mc["path"], mc["edge"])
G.flush()

# ---------------------------------------------------------------- damla: -Y borusunun flanşından sızar
pp = pipe_pts(-1)
DP = pp[3] + Vector((0, 0, -0.5))
drop = S.part("drip", lambda g: g.sphere(m_wa, DP, 0.06, segs=8, rings=5, scale=(1, 1, 1.6)))
S.measure()

m_slope = K.mat("_ctx_slope_wet", (0.33, 0.40, 0.38))
S.ctx_cut(6.9, 6.9, m_slope, batter=0.02)
S.figure(S.P(0, 4.0, 0)); S.figure((0.0, 0.0, H)); S.figure((PC.x, PC.y, PZ)); S.C.flush()

rig = S.rig_begin()
rig.bone("drip", DP, DP + Vector((0, 0, 0.1)), roll_z=(0, 1, 0))
rig.done()
rig.bind_rigid(drop, "drip")
FALL = DP.z - 0.05
def pose(f, ph):
    u = (2 * f / N) % 1.0           # 4 sn'de 2 damla
    if u < 0.55:                    # flanşta büyüyerek birikir
        dz = 0.0; sc = 0.2 + 0.8 * (u / 0.55)
    else:
        t = (u - 0.55) / 0.45 * math.sqrt(2 * FALL / 9.81)
        dz = -min(4.905 * t * t, FALL); sc = 1.0 if dz > -FALL + 0.01 else 0.001
    if f == N or f == 0:
        dz, sc = 0.0, 0.2
    return {"drip": {'mat': Matrix.Translation((0, 0, dz)) @ S.rest("drip"), 'scale': sc}}
S.finish(pose)
