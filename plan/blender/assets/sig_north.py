"""İmza modülü: KUZEY • Buzun iç sesi — 12×6×6 yarı opak mavi buz kabuğu; altta koyu taş iç yüzey, uçta donmuş kar kırığı.
Kaynak: _tmp/cw04/x imza.csv / bolge.csv ("buza oyulmuş alt geçitte moren üstünden kuru yürüyüş", "buz düzlüğünde gereksiz
basamak yok") / Atlas s.16 kesiti (buz kütlesi içinden geçit). U=388 (buz boynu), L=369 (mavi oyuk), fark 19 m; kesişim 75°.
Mantık: buzul boynu (0..19 m) içinden alt yol yönünde 12 m'lik oyuk; oyuğun yüzü yarı saydam mavi buz kabuğu, dibinde
iki yanda koyu moren taşı iç yüz (1,2 m), zemin kuru moren çakılı. Kabuğun bir ucunda donmuş kar kırığı (saçak parçaları,
yol dışında yanlara düşmüş). Üst yol buz boynunun düz sırtından basamaksız geçer; yön direkleri (bambu + bez) rüzgârda
dalgalanır.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _sig_kit import *

S = Sig("north", 19.0, 75.0)
H = S.H; G = S.G
m_ice = K.mat("M_sig_glacier", (0.80, 0.90, 0.96), rough=0.35)
m_snow = K.mat("M_sig_snow", (0.94, 0.96, 1.0), rough=0.6)
m_shell = K.mat("M_sig_ice_shell", (0.42, 0.68, 0.90), rough=0.08)
bb = m_shell.node_tree.nodes["Principled BSDF"]; bb.inputs["Alpha"].default_value = 0.72; m_shell.surface_render_method = 'BLENDED'
m_dark = K.mat("M_sig_moraine_stone", (0.22, 0.23, 0.26))
m_mor = K.mat("M_sig_moraine_gravel", (0.40, 0.40, 0.42))
m_pole = K.mat("M_sig_bamboo_old", (0.74, 0.64, 0.38))
m_flag = K.mat("M_sig_north_flag", (0.85, 0.20, 0.16))
mc = mats_common()

HW, HS = 2.6, 3.0
YS = 6.0                                     # kabuk boyu 12 m (y' -6..6)
arc = [(HW * math.cos(math.pi * k / 14), HS + HW * math.sin(math.pi * k / 14)) for k in range(15)]
prof = [(-HW, -1.0), (HW, -1.0)] + arc
def mass(g):
    for i, (x, w) in enumerate(((-4.6, 6.0), (0.0, 5.6), (4.6, 6.0))):
        S.lump(g, m_ice, S.P(x, 0, H / 2), (w + 0.4, 2 * YS + 0.2, H + 0.3), seed=70 + i, rough=0.1, cuts=3, xa=S.pdir, flat_top=H - 0.3, flat_bot=-0.3)
    S.lump(g, m_snow, S.P(0, 0, H - 0.15), (14.4, 2 * YS + 0.6, 0.5), seed=80, rough=0.08, cuts=2, xa=S.pdir, flat_bot=H - 0.6)
body = S.part("ice", mass)
S.carve(body, [S.bore(prof)])
S.col_from(body, "W", "ice", top_clip=H - 0.25)
# yarı opak kabuk (oyuk yüzü, 0,35 m kalın) — kendi kesit profilinden
T = 0.35
inner = [(x * (HW - T) / HW, HS + (z - HS) * (HW - T) / HW) if z > HS else (x * (HW - T) / HW, z) for x, z in arc]
ring = arc + list(reversed(inner))
S.pprism(G, m_shell, ring, -YS, YS)
for sx in (-1, 1):
    S.pprism(G, m_shell, [(sx * (HW - T), 0.0), (sx * HW, 0.0), (sx * HW, HS), (sx * (HW - T), HS)][::(1 if sx > 0 else -1)], -YS, YS)
# koyu taş iç yüz (moren duvarı, 1,2 m) — iri bloklar
rnd = random.Random(3)
for sx in (-1, 1):
    y = -YS + 0.3
    while y < YS - 0.3:
        l = rnd.uniform(0.7, 1.2)
        S.pbox(G, m_dark, sx * (HW - T - 0.22), y + l / 2, 0.6, (0.45, l - 0.06, 1.2 + rnd.uniform(-0.15, 0.15)))
        y += l
# uçta donmuş kar kırığı (+y' ucunda kırık saçak + yanlara düşmüş parçalar; yol şeridinin dışında)
for k in range(6):
    a = math.pi * (k + 0.5) / 6
    c = S.P(HW * 1.05 * math.cos(a), YS + 0.4, HS + HW * 1.05 * math.sin(a) + 0.2)
    S.lump(G, m_snow, c, (1.2, 0.9, 0.7), seed=90 + k, rough=0.4, cuts=1, xa=S.pdir)
for sx in (-1, 1):
    S.lump(G, m_snow, S.P(sx * 3.4, YS + 1.6, 0.4), (1.4, 1.2, 0.8), seed=97 + sx, rough=0.4, cuts=1, xa=S.pdir)
S.deck("neck", (-10.0, 0, H), (10.0, 0, H), 3.6)
S.lower_path(2 * YS + 6.0, m_mor, m_dark)
G.flush()

# yön direkleri + bayraklar (üst yol kenarında)
flags = []
for i, x in enumerate((-6.0, 0.5, 7.0)):
    base = Vector((x, -2.2, H - 0.3))
    G.tube(m_pole, [base, base + Vector((0, 0, 2.8))], 0.04, segs=5)
    top = base + Vector((0, 0, 2.7))
    o = S.part("flag%d" % i, lambda g, top=top: g.box(m_flag, top + Vector((0.32, 0, -0.18)), (0.6, 0.015, 0.36)))
    flags.append((top, o))
G.flush()
S.measure()
S.figure(S.P(0, -2.0, 0)); S.figure((2.5, 0, H)); S.C.flush()

rig = S.rig_begin()
for i, (top, o) in enumerate(flags):
    rig.bone("flag%d" % i, top, top + Vector((0, 0, -0.4)), roll_z=(0, 1, 0))
rig.done()
for i, (top, o) in enumerate(flags):
    rig.bind_rigid(o, "flag%d" % i)
def pose(f, p):
    out = {}
    for i, (top, o) in enumerate(flags):
        ang = math.radians(18) * math.sin(2 * p + i) + math.radians(8) * math.sin(5 * p + 2 * i)
        out["flag%d" % i] = S.rot_about("flag%d" % i, top, (0, 0, 1), ang)
    return out
S.finish(pose)
