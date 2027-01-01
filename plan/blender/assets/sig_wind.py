"""İmza modülü: RÜZGÂR • Göçük kervansarayı — 14×6×9 kumtaşı kemer (batı yüzü aşınmış, tabanda üç koyu bant) +
3,2 m kare baca, gözenekli üst kapak. Kaynak: _tmp/cw04/x imza.csv / bolge.csv / Atlas s.05 kesiti (kütle içinden kemerli
serin geçit). U=135 (kum kemeri üstü), L=119 (kuyu gölgesi), fark 16 m; kesişim 64°.
Mantık: kumun altında kalmış eski kervansaray kapı kemeri; üstü kum taşlaşmış kaya (9..16 m), üst yol bunun sırtından
geçer. Alt yol kemerden geçer (geçit alt yol yönünde, verev). Baca gerçek bir rüzgâr tutucu: yanındaki gövdeye oyulmuş
düşey kuyu + alt ağız geçide açılır, üstte gözenekli kapak; kapağın flamaları rüzgârda dalgalanır.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _sig_kit import *

S = Sig("wind", 16.0, 64.0)
H = S.H; G = S.G
m_ss = K.mat("M_sig_sandstone", (0.86, 0.68, 0.45))
m_ss2 = K.mat("M_sig_sandstone_joint", (0.70, 0.53, 0.34))
m_band = K.mat("M_sig_sandstone_band", (0.42, 0.30, 0.22))
m_rock = K.mat("M_sig_sand_rock", (0.80, 0.62, 0.40))
m_tile = K.mat("M_sig_blue_ceramic", (0.25, 0.47, 0.62))
m_cloth = K.mat("M_sig_wind_cloth", (0.82, 0.30, 0.18))
m_cloth2 = K.mat("M_sig_wind_cloth2", (0.90, 0.82, 0.60))
mc = mats_common()

HW, HS = 3.0, 4.0          # geçit yarı genişliği, düz duvar yüksekliği (tepe 7,0 m)
arc = [(HW * math.cos(math.pi * k / 12), HS + HW * math.sin(math.pi * k / 12)) for k in range(13)]
prof = [(-HW, -1.0), (HW, -1.0)] + arc
CX, CY = 6.9, -3.0         # baca ekseni

def solid(g):
    # kemer gövdesi 14×6×9 (kesme kumtaşı), batı (-Y) yüzü üst köşelerde aşınmış
    S.masonry(g, m_ss, m_ss2, -7.0, 7.0, -3.0, 3.0, 0.0, 9.0, faces=("+Y", "-Y"), block=(1.1, 0.55), seed=8)
    rnd = random.Random(4)
    for i in range(10):                      # aşınma: -Y yüzünün üst kenarında eksik / yuvarlanmış taş kütleleri
        x = -6.5 + i * 1.4
        S.lump(g, m_ss2, (x, -3.15, 8.6 - rnd.uniform(0, 1.2)), (1.3, 0.6, 0.9), seed=20 + i, rough=0.5, cuts=1)
    for z in (0.35, 1.0, 1.65):              # tabanda üç koyu bant
        for sy in (-1, 1):
            g.box(m_band, (0, sy * 3.08, z), (14.0, 0.16, 0.32))
    # üstte taşlaşmış kum / kaya (9..16) — üst yol sırtı
    for i, (x, w) in enumerate(((-5.2, 5.0), (0.0, 6.0), (5.4, 5.0))):
        S.lump(g, m_rock, (x, 0.0, 12.4), (w + 0.6, 7.4, 7.2), seed=40 + i, rough=0.18, cuts=2, flat_top=H, flat_bot=8.9)
    # baca gövdesi (3,2 m kare) H+2,0'a kadar dolu duvar
    g.box(m_ss, (CX, CY, (6.0 + H + 2.0) / 2), (3.2, 3.2, H + 2.0 - 6.0))
    # üstte alçak korkuluk duvarı (1,05 m) — kat yüzü kenarları
    for sy, x0, x1 in ((1, -7.0, 7.0), (-1, -7.0, CX - 1.6)):
        g.box(m_ss2, ((x0 + x1) / 2, sy * 2.75, H + RAIL_H / 2), (x1 - x0, 0.5, RAIL_H))
body = S.part("body", solid)
S.carve(body, [S.bore(prof),
               S.boxcut((CX, CY, (1.0 + H + 3.0) / 2), (2.2, 2.2, H + 2.0)),     # düşey hava kuyusu
               S.boxcut((4.6, CY + 0.2, 1.9), (3.4, 1.4, 1.8))])                 # kuyunun geçide açılan ağzı
S.col_from(body, "W", "body", top_clip=H - 0.25)

# kemer taşları (iki portal yüzünde) + mavi seramik iz (gölgede, kilit taşı çevresi)
for fy in (3.0, -3.0):
    S.voussoirs(G, m_ss, arc, fy, w=0.75, depth=0.35)
    S.voussoirs(G, m_ss2, [(-HW, 0.0), (-HW, HS)], fy, w=0.5, depth=0.25)
    S.voussoirs(G, m_ss2, [(HW, HS), (HW, 0.0)], fy, w=0.5, depth=0.25)
    G.obox(m_tile, S.face_pt(0, HS + HW + 0.95, fy) + Vector((0, math.copysign(0.2, fy), 0)), (1, 0, 0), (0, 1, 0), (1.2, 0.1, 0.5))
# gözenekli kapak: 4 yüzde 4 dikme + delikli üst tabla
for k in range(4):
    for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        u = -1.35 + k * 0.9
        px = CX + (sx * 1.45 if sx else u); py = CY + (sy * 1.45 if sy else u)
        G.box(m_ss, (px, py, H + 2.6), (0.32, 0.32, 1.2))
G.box(m_ss2, (CX, CY, H + 3.3), (3.5, 3.5, 0.2))
for i in range(3):
    for j in range(3):
        G.box(m_ss, (CX - 1.0 + i, CY - 1.0 + j, H + 3.5), (0.7, 0.7, 0.2))
S.col("W", "chimney", (CX, CY, (6 + H + 3.4) / 2), (3.2, 3.2, H + 3.4 - 6))

S.deck("ridge", (-9.0, 0.3, H), (9.0, 0.3, H), 3.6)
S.col("U", "parapetN", (0, 2.75, H + RAIL_H / 2), (14.0, 0.5, RAIL_H))
S.col("U", "parapetS", ((-7 + CX - 1.6) / 2, -2.75, H + RAIL_H / 2), (CX - 1.6 + 7, 0.5, RAIL_H))
S.notes.append("korkuluk duvarı h=1.05 (iki kenar)")
S.lower_path(18.0, mc["path"], mc["edge"])
G.flush()

# flamalar (kapak köşelerinden sarkan bez şeritler; rüzgâr altına dalgalanır)
strips = []
for i, (dx, dy) in enumerate(((1.75, 1.75), (1.75, -1.75), (-1.75, -1.75))):
    top = Vector((CX + dx, CY + dy, H + 3.2))
    segs = []
    for k in range(3):
        mm = m_cloth if k % 2 == 0 else m_cloth2
        o = S.part("strip%d_%d" % (i, k), lambda g, k=k, top=top, mm=mm: g.box(mm, top + Vector((0, 0, -0.3 - 0.6 * k)), (0.3, 0.02, 0.58)))
        segs.append(o)
    strips.append((top, segs))

S.measure()
m_slope = K.mat("_ctx_dune", (0.88, 0.72, 0.48))
S.figure(S.P(0.5, 0.0, 0)); S.figure((-2.0, 0.3, H)); S.C.flush()

rig = S.rig_begin()
chains = []
for i, (top, segs) in enumerate(strips):
    chains.append(rig.chain("st%d_" % i, top, (0, 0, -1), 1.8, 3))
rig.done()
for (top, segs), ch in zip(strips, chains):
    for o, b in zip(segs, ch):
        rig.bind_rigid(o, b)
def pose(f, ph):
    out = {}
    for i, ch in enumerate(chains):
        for k, b in enumerate(ch):
            lag = 0.8 * k + i * 1.3
            out[b] = (math.radians(14 + 6 * k) * math.sin(2 * ph - lag) + math.radians(18), 0,
                      math.radians(8 + 4 * k) * math.sin(4 * ph - lag * 1.3))
    return out
S.finish(pose)
