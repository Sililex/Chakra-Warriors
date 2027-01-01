"""İmza modülü: DON • Kar altında eski yol — 15×5×5 kütük galeri, asimetrik 48 derece çatı, tek tarafa yığılmış kar ve
ikili çapraz payanda. Kaynak: _tmp/cw04/x imza.csv / bolge.csv ("saçak altından geçen kızak yolu", "buz sarkıtları baş
hizasından uzak", "kar yağışı galeri içinde kesilir") / Atlas s.13 kesiti (çatılı köprü, dirsekli kafes).
U=360 (kar galerisi), L=347 (eski geçit), fark 13 m; kesişim 105°.
Mantık: üstü kapalı kütük köprü; rüzgâr yüzü (+Y) dik 48° çatı (kar tutmaz), rüzgâr altı (-Y) yatık geniş saçak: kar o
tarafa yığılır, saçak ucunda saçak kar kornişi ve sarkıtlar (yürüyüş çizgisinin 0,6 m dışında, tabandan 2,1 m yukarıda).
Tabliye iki uçta yamaca oturur, altında her iki uçta ikili çapraz payanda (yamaç yüzüne basar) alt yolu açık bırakır.
Galeri içinde asılı fener sallanır (emissive).
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _sig_kit import *

S = Sig("frost", 13.0, 105.0)
H = S.H; G = S.G
m_log = K.mat("M_sig_frost_log", (0.42, 0.32, 0.24))
m_log2 = K.mat("M_sig_frost_log_dark", (0.29, 0.22, 0.17))
m_end = K.mat("M_sig_frost_log_end", (0.70, 0.56, 0.40))
m_shingle = K.mat("M_sig_frost_shingle", (0.34, 0.30, 0.28))
m_snow = K.mat("M_sig_snow", (0.94, 0.96, 1.0), rough=0.6)
m_ice = K.mat("M_sig_icicle", (0.78, 0.90, 0.98), rough=0.1)
m_iron = K.mat("M_sig_iron_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6)
m_glow = K.mat("M_sig_lantern_glow", (1.0, 0.78, 0.45), emit=(1.0, 0.72, 0.38))
m_st = K.mat("M_sig_fall_stone", (0.50, 0.53, 0.52))
mc = mats_common()

XL = 7.5
def log(p0, p1, r=0.17, m=m_log):
    G.tube(m, [Vector(p0), Vector(p1)], r, segs=7)
# ---------------------------------------------------------------- tabliye: iki ana kütük kiriş + enine kütük döşeme
for gy in (-2.0, 2.0):
    log((-XL - 1.5, gy, H - 0.55), (XL + 1.5, gy, H - 0.55), 0.32, m_log2)
x = -XL - 1.5
while x < XL + 1.5:
    G.tube(m_log, [Vector((x + 0.15, -2.6, H - 0.15)), Vector((x + 0.15, 2.6, H - 0.15))], 0.15, segs=6)
    x += 0.3
G.box(m_log2, (0, 0, H - 0.02), (2 * XL + 3.0, 4.6, 0.04))      # üstte rendelenmiş tahta (kızak yolu)
S.deck("sled", (-XL - 2.5, 0, H), (XL + 2.5, 0, H), 4.4)
# uç mesnet taşları (yamaca gömülü)
for sx in (-1, 1):
    S.lump(G, m_st, (sx * (XL + 0.5), 0, H - 1.6), (3.0, 5.6, 2.2), seed=40 + sx, rough=0.15, flat_top=H - 0.85)
    S.col("W", "seat%d" % (sx + 1), (sx * (XL + 0.5), 0, H - 1.6), (3.0, 5.6, 1.5))
# ---------------------------------------------------------------- ikili çapraz payanda (her uçta, iki kiriş hattında)
for sx in (-1, 1):
    for gy in (-2.0, 2.0):
        for dy in (-0.22, 0.22):
            foot = Vector((sx * 5.9, gy + dy, H - 5.2)); head = Vector((sx * 2.2, gy + dy, H - 0.75))
            log(foot, head, 0.14, m_log)
        log((sx * 5.9, gy, H - 5.2), (sx * 5.9, gy, H - 0.75), 0.16, m_log)        # dikme
        log((sx * 5.9, gy - 0.3, H - 3.0), (sx * 4.0, gy - 0.3, H - 0.8), 0.1, m_log2)
    log((sx * 5.9, -2.2, H - 2.0), (sx * 5.9, 2.2, H - 4.0), 0.1, m_log2)          # enine çapraz
    log((sx * 5.9, 2.2, H - 2.0), (sx * 5.9, -2.2, H - 4.0), 0.1, m_log2)
    S.col("W", "brace%d" % (sx + 1), (sx * 5.9, 0, H - 3.0), (0.5, 4.6, 4.4))
# ---------------------------------------------------------------- galeri: kütük dikmeler + korkuluk kütükleri + çatı
ZE_W, ZE_L, ZR, YR = H + 2.85, H + 2.6, H + 4.4, 1.0
for x in [-XL + 1.25 * i for i in range(13)]:
    for sy in (-1, 1):
        log((x, sy * 2.35, H), (x, sy * 2.35, ZE_W if sy > 0 else ZE_L), 0.13)
    log((x, -2.5, ZE_L - 0.1), (x, 2.5, ZE_W - 0.1), 0.11, m_log2)                 # bağ kirişi
for sy in (-1, 1):
    log((-XL, sy * 2.35, H + 0.5), (XL, sy * 2.35, H + 0.5), 0.11)
    log((-XL, sy * 2.35, H + RAIL_H - 0.1), (XL, sy * 2.35, H + RAIL_H - 0.1), 0.12)
    S.col("U", "rail%d" % (sy + 1), (0, sy * 2.35, H + RAIL_H / 2), (2 * XL, 0.25, RAIL_H))
    for x in (-XL, XL):
        G.cyl(m_end, (x, sy * 2.35, H + RAIL_H - 0.1), 0.12, 0.02, segs=7, axis='X')
S.notes.append("kütük korkuluk h=1.05 (iki yanda)")
log((-XL - 0.6, YR, ZR), (XL + 0.6, YR, ZR), 0.18, m_log2)                          # mahya
# çatı yüzleri: dik rüzgâr yüzü (+Y, 48°) ve yatık rüzgâr altı (-Y)
def roof_face(y0, z0, y1, z1, rows):
    for r in range(rows):
        t0 = r / rows; t1 = (r + 1) / rows
        ya = y0 + (y1 - y0) * t0; za = z0 + (z1 - z0) * t0
        yb = y0 + (y1 - y0) * t1; zb = z0 + (z1 - z0) * t1
        G.seg_box(m_shingle, (-XL - 0.6, ya, za + 0.06), (XL + 0.6, yb, zb + 0.06 + 0.04 * (r % 2)), (Vector((0, yb - ya, zb - za))).length + 0.12, 0.08, up=(0, 0, 1))
ZWE = ZR - (2.95 - YR) * math.tan(math.radians(48.0))    # rüzgâr yüzü tam 48°
roof_face(2.95, ZWE, YR, ZR, 7)
roof_face(-3.4, ZE_L - 0.35, YR, ZR, 10)
print("ROOF_ANGLE_DEG windward=%.1f lee=%.1f" % (math.degrees(math.atan2(ZR - ZWE, 2.95 - YR)), math.degrees(math.atan2(ZR - (ZE_L - 0.35), YR + 3.4))))
# rüzgâr altı kar yığını (yatık çatıda kalın kar + saçak kornişi) — dik yüzde yalnız ince şerit
S.lump(G, m_snow, (0, (-3.4 + YR) / 2 - 0.1, (ZE_L - 0.35 + ZR) / 2 + 0.35), (2 * XL + 1.6, 4.6, 0.7), seed=7, rough=0.1, cuts=2)
for k in range(9):
    S.lump(G, m_snow, (-XL + k * 1.9, -3.45, ZE_L - 0.3), (2.1, 0.7, 0.55), seed=60 + k, rough=0.3, cuts=1)
G.box(m_snow, (0, 2.0, (ZE_W + ZR) / 2 + 0.1), (2 * XL + 1.0, 0.4, 0.08), rot=(math.radians(48), 0, 0))
# sarkıtlar: rüzgâr altı saçak ucunda (y=-3,5, yürüyüş kenarından 1,1 m dışarıda), uçları H+2,1'in üstünde
rnd = random.Random(3)
for k in range(22):
    x = -XL + 0.3 + k * 0.7
    L = rnd.uniform(0.25, 0.48)
    G.cyl(m_ice, (x, -3.5, ZE_L - 0.45 - L / 2), 0.07, L, segs=5, r2=0.005)
S.col("W", "roof", (0, (-3.4 + 2.95) / 2, (ZE_L + ZR) / 2 + 0.2), (2 * XL + 1.2, 6.4, ZR - ZE_L + 0.6))
HOOK = Vector((0.0, YR, ZR - 0.2))          # mahyadan asılı: fener altı H+2,5 (baş hizasının üstünde)
G.box(m_iron, HOOK + Vector((0, 0, 0.05)), (0.06, 0.06, 0.15))
S.lower_path(20.0, mc["path"], mc["edge"])
G.flush()

def mk_lantern(g):
    g.tube(m_iron, [HOOK, HOOK + Vector((0, 0, -1.25))], 0.012, segs=4)
    c = HOOK + Vector((0, 0, -1.5))
    g.cyl(m_iron, c + Vector((0, 0, 0.2)), 0.14, 0.06, segs=8)
    g.cyl(m_glow, c, 0.12, 0.32, segs=8)
    g.cyl(m_iron, c + Vector((0, 0, -0.18)), 0.14, 0.05, segs=8)
lantern = S.part("lantern", mk_lantern)
S.measure()

m_slope = K.mat("_ctx_snow_slope", (0.86, 0.90, 0.94))
S.ctx_cut(4.5, 4.5, m_slope, batter=0.05)
S.figure(S.P(0, 3.0, 0)); S.figure((-3.0, 0.0, H)); S.C.flush()

rig = S.rig_begin()
rig.bone("lantern", HOOK, HOOK + Vector((0, 0, -0.5)), roll_z=(0, 1, 0))
rig.done()
rig.bind_rigid(lantern, "lantern")
def pose(f, p):
    return {"lantern": (math.radians(5) * math.sin(p), 0, math.radians(3) * math.sin(2 * p + 0.5))}
S.finish(pose)
