"""İmza modülü: YILDIRIM • Bulut yarığı — 26×4×5 asma geçit, iki kaya ankrajı, ortada 0,45 m sehim; çarpışma eğriyi izler,
ayak yok (alt çizgiden uzak). Kaynak: _tmp/cw04/x imza.csv / bolge.csv / Atlas s.14 kesiti (iki uç direği, sarkan taşıyıcı
halat, askılar, iki yanda bazalt kaya). U=414 (askı geçidi), L=384 (bazalt taban), fark 30 m; kesişim 73°.
Mantık: iki bazalt kaya ankrajı yarığın iki dudağında; her birinde iki taş direk, taşıyıcı halatlar direk tepesinden
geçip arkadaki kaya ankraj halkalarına bağlanır (geri gergi), açıklıkta sarkıp askılarla tabliyeyi taşır. Tabliye ortada
0,45 m sehimli; çarpışma bu eğriyi 10 parçayla izler. El halatı 1,05 m. Köprü rüzgârda hafif yanal salınır + iner-kalkar
(uçlarda sıfır), kayalar ve direkler sabit. Yarığın tabanından ayak yok.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _sig_kit import *

S = Sig("lightning", 30.0, 73.0)
H = S.H; G = S.G
m_bas = K.mat("M_sig_cloud_basalt", (0.34, 0.36, 0.40))
m_bas2 = K.mat("M_sig_cloud_basalt_light", (0.48, 0.50, 0.54))
m_post = K.mat("M_sig_cloud_post", (0.58, 0.58, 0.56))
m_rope = K.mat("M_sig_cloud_rope", (0.52, 0.42, 0.30))
m_plank = K.mat("M_sig_cloud_plank", (0.56, 0.44, 0.32))
m_plank2 = K.mat("M_sig_cloud_plank_dark", (0.40, 0.31, 0.22))
m_iron = K.mat("M_sig_iron_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6)
mc = mats_common()

HL = 13.0                    # yarı açıklık (26 m)
SAG = 0.45
XT = 12.2                    # direk ekseni
def dz(x):                   # tabliye kotu: uçlarda H+0,45, ortada H
    t = min(abs(x) / HL, 1.0)
    return H + SAG * t * t
ZTOP = dz(XT) + 4.6          # direk tepesi (modül yüksekliği 5 m: tabliye altı -> direk tepesi)
def zc(x, y):                # taşıyıcı halat: direk tepesinden ortada el halatı hizasına iner
    t = min(abs(x) / XT, 1.0)
    return (dz(x) + RAIL_H + 0.15) + (ZTOP - (H + RAIL_H + 0.15)) * t * t - SAG * t * t

# ---------------------------------------------------------------- kaya ankrajları + taş direkler + geri gergi halkaları
for sx in (-1, 1):
    S.lump(G, m_bas, (sx * 16.5, 0, dz(HL) - 3.5), (8.0, 7.5, 7.0), seed=5 + sx, rough=0.12, cuts=2, flat_top=dz(HL))
    S.lump(G, m_bas2, (sx * 19.0, 0, dz(HL) + 0.8), (3.0, 6.0, 2.2), seed=9 + sx, rough=0.25, cuts=1)
    S.col("W", "anchor%d" % (sx + 1), (sx * 16.5, 0, dz(HL) - 3.6), (8.0, 7.0, 6.8))
    S.deck("pad%d" % (sx + 1), (sx * 13.0, 0, dz(HL)), (sx * 20.5, 0, dz(HL)), 3.6)
    for sy in (-1, 1):
        G.box(m_post, (sx * XT, sy * 1.95, (dz(HL) + ZTOP) / 2 - 0.3), (0.55, 0.55, ZTOP - dz(HL) + 0.6))
        G.box(m_bas2, (sx * XT, sy * 1.95, ZTOP + 0.12), (0.75, 0.75, 0.25))
        G.box(m_post, (sx * XT, sy * 1.95, dz(HL) + 0.25), (0.9, 0.9, 0.5))
        ring = Vector((sx * 18.2, sy * 1.95, dz(HL) + 0.35))
        G.lathe(m_iron, ring.x, ring.y, [(0.16, 0.25), (0.26, 0.25), (0.26, 0.35), (0.16, 0.35)], segs=10, cz=ring.z - 0.3)
        G.tube(m_rope, [Vector((sx * XT, sy * 1.95, ZTOP)), ring + Vector((0, 0, 0.05))], 0.06, segs=6)   # geri gergi
        S.col("W", "post%d%d" % (sx + 1, sy + 1), (sx * XT, sy * 1.95, (dz(HL) + ZTOP) / 2), (0.55, 0.55, ZTOP - dz(HL)))
    G.box(m_post, (sx * XT, 0, ZTOP - 0.25), (0.45, 4.4, 0.4))      # direk başlığı (kapı)
S.lower_path(24.0, mc["path"], mc["edge"])
G.flush()

# ---------------------------------------------------------------- salınan tabliye (tek parça): kalaslar + taşıyıcı halatlar + askılar + el halatı
NB = 11
BX = [-XT + 2 * XT * i / (NB - 1) for i in range(NB)]
def bridge(g):
    x = -HL + 0.15
    k = 0
    while x < HL:
        g.box(m_plank if k % 3 else m_plank2, (x, 0, dz(x) - 0.05), (0.26, 3.4, 0.08), rot=(0, -math.atan(2 * SAG * x / HL / HL), 0)); x += 0.3; k += 1
    for sy in (-1, 1):
        pts = [Vector((x_, sy * 1.75, dz(x_) - 0.14)) for x_ in [-HL + 2 * HL * i / 26 for i in range(27)]]
        g.tube(m_rope, pts, 0.07, segs=6, cap=True)                                    # tabliye taşıyıcı (alt) halatı
        cpts = [Vector((x_, sy * 1.95, zc(x_, sy))) for x_ in [-XT + 2 * XT * i / 24 for i in range(25)]]
        g.tube(m_rope, cpts, 0.075, segs=6)                                            # taşıyıcı (üst) halat
        hp = [Vector((x_, sy * 1.85, dz(x_) + RAIL_H)) for x_ in [-HL + 2 * HL * i / 26 for i in range(27)]]
        g.tube(m_rope, hp, 0.035, segs=5)                                              # el halatı 1,05 m
        hm = [Vector((x_, sy * 1.85, dz(x_) + 0.5)) for x_ in [-HL + 2 * HL * i / 26 for i in range(27)]]
        g.tube(m_rope, hm, 0.025, segs=4)
        for i in range(1, 20):                                                         # askılar
            x_ = -XT + 2 * XT * i / 20
            g.tube(m_rope, [Vector((x_, sy * 1.95, zc(x_, sy))), Vector((x_, sy * 1.75, dz(x_) - 0.1))], 0.02, segs=4)
bridge_o = S.part("bridge", bridge)
# çarpışma: eğriyi izleyen 10 tabliye parçası + 10 el halatı parçası (sabit, dinlenme şekli)
for i in range(10):
    x0 = -HL + 2 * HL * i / 10; x1 = -HL + 2 * HL * (i + 1) / 10
    S.deck("span%d" % i, (x0, 0, dz(x0)), (x1, 0, dz(x1)), 3.4)
    for sy in (-1, 1):
        a = Vector((x0, sy * 1.85, dz(x0) + RAIL_H / 2)); b = Vector((x1, sy * 1.85, dz(x1) + RAIL_H / 2))
        d = b - a
        S.col("U", "hand%d_%d" % (sy + 1, i), (a + b) / 2, (d.length, 0.08, RAIL_H), d.normalized(), (0, 1, 0))
S.notes.append("el halatı 1,05 m + ara halat 0,5 m; sehim %.2f m (uç %.2f, orta %.2f)" % (SAG, dz(HL), dz(0)))
S.measure()

m_slope = K.mat("_ctx_cliff", (0.44, 0.46, 0.50))
S.ctx_cut(11.6, 11.6, m_slope, batter=0.0, top_l=dz(HL), top_r=dz(HL))
S.figure(S.P(0, 3.0, 0)); S.figure((-0.8, 0.0, H)); S.C.flush()

rig = S.rig_begin()
for i, x in enumerate(BX):
    rig.bone("b%d" % i, (x, 0, H), (x, 0, H + 0.6), roll_z=(0, 1, 0))
rig.done()
def wfn(p):
    u = (p.x + XT) / (2 * XT) * (NB - 1)
    u = min(max(u, 0.0), NB - 1.0)
    k0 = int(math.floor(u)); k1 = min(k0 + 1, NB - 1); f = u - k0
    out = {"b%d" % k0: 1 - f}
    out["b%d" % k1] = out.get("b%d" % k1, 0) + f
    return out
rig.bind_weights(bridge_o, wfn)
def pose(f, p):
    out = {}
    for i, x in enumerate(BX):
        sh = max(0.0, 1 - (x / XT) ** 2)
        dy = 0.14 * sh * math.sin(p) + 0.03 * sh * math.sin(3 * p + 0.6)
        dzv = -0.05 * sh * math.sin(2 * p + 0.3)
        out["b%d" % i] = S.move("b%d" % i, (0, dy, dzv))
    return out
S.finish(pose)
