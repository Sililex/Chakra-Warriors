"""İmza modülü: ŞELALE • Asılı kökler — 21×5×5 boş kök kabuğu, iç geçit 3,2×3,5 m, kabukta üç kırık ışık deliği, altta
taş mesnet. Kaynak: _tmp/cw04/x imza.csv / bolge.csv / Atlas s.10 kesiti (iki ucu yamaçta kök gövdesi, altında şelale
perdesi ve alt yol). U=196,73 (yüksek raf), L=174 (perde arkası), fark 22,73 m; kesişim 76°.
Mantık: dev ağacın içi boşalmış yatay kökü yarığın üstünden geçer; üst yol kökün İÇİNDEN (3,2×3,5 m tüp, düz taban)
geçer, iki uç ağız yamaca açılır. Kök uçları iki taş mesnede (yığma, yamaca gömülü) oturur. Tepe kabuğunda üç kırık delik
içeri gün ışığı düşürür. Kökün altından ince asılı kökler sarkar ve rüzgârla salınır (alt yoldan 15 m yukarıda).
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _sig_kit import *

S = Sig("waterfall", 22.73, 76.0)
H = S.H; G = S.G
m_bark = K.mat("M_sig_root_bark", (0.46, 0.34, 0.24))
m_bark2 = K.mat("M_sig_root_bark_dark", (0.32, 0.24, 0.17))
m_in = K.mat("M_sig_root_inner", (0.30, 0.22, 0.15))
m_moss = K.mat("M_sig_root_moss", (0.30, 0.46, 0.28))
m_st = K.mat("M_sig_fall_stone", (0.50, 0.53, 0.52))
m_st2 = K.mat("M_sig_fall_stone_dark", (0.36, 0.39, 0.39))
mc = mats_common()

XL = 10.5
ZC = H + 1.6
def shell(g):
    rnd = random.Random(2)
    bm_o = g._bm(m_bark, False); bm_i = g._bm(m_in, False)
    NS, NK = 15, 18
    outer, inner = [], []
    for i in range(NS):
        u = i / (NS - 1); x = -XL + 2 * XL * u
        fl = 1.0 + 0.22 * (abs(2 * u - 1) ** 4)          # uçlarda kök şişkinliği
        ro, ri = [], []
        for k in range(NK):
            a = 2 * math.pi * k / NK
            j = 1.0 + 0.06 * math.sin(3 * a + i * 0.9) + rnd.uniform(-0.03, 0.03)
            ro.append(bm_o.verts.new((x, 2.5 * fl * j * math.cos(a), ZC + 2.5 * fl * j * math.sin(a) * (1.0 if math.sin(a) > 0 else 1.0))))
            yi = 1.6 * math.cos(a); zi = H + 1.5 + 2.0 * math.sin(a)
            ri.append(bm_i.verts.new((x, yi, max(zi, H))))
        outer.append(ro); inner.append(ri)
    for i in range(NS - 1):
        for k in range(NK):
            l = (k + 1) % NK
            bm_o.faces.new((outer[i][k], outer[i][l], outer[i + 1][l], outer[i + 1][k]))
            bm_i.faces.new((inner[i][k], inner[i + 1][k], inner[i + 1][l], inner[i][l]))
    # uç halkaları (kabuk kesiti): dış ve iç halka arası, iç bmesh'e köprü yüzleri
    for i, rev in ((0, True), (NS - 1, False)):
        o = [bm_i.verts.new(v.co.copy()) for v in outer[i]]
        for k in range(NK):
            l = (k + 1) % NK
            q = (o[k], o[l], inner[i][l], inner[i][k])
            bm_i.faces.new(q if not rev else tuple(reversed(q)))
    # kabuk sırtları (lif) + tepede yosun
    for k in range(10):
        a = -0.6 + k * 0.42
        G_ = g
        y = 2.55 * math.cos(a); z = ZC + 2.55 * math.sin(a)
        g.seg_box(m_bark2, (-XL + 1 + rnd.uniform(0, 2), y, z), (XL - 1 - rnd.uniform(0, 2), y * 1.01, z), 0.22, 0.14)
    g.box(m_moss, (0, 0, ZC + 2.52), (16.0, 1.6, 0.12))
root = S.part("rootshell", shell)
# üç kırık ışık deliği (tepede, düzensiz)
S.carve(root, [S.boxcut((x, y, ZC + 2.6), (sx, sy, 1.6), xa=(math.cos(r), math.sin(r), 0), ya=(-math.sin(r), math.cos(r), 0))
               for x, y, sx, sy, r in ((-5.0, 0.3, 1.3, 0.9, 0.4), (0.8, -0.2, 1.7, 1.1, -0.3), (5.6, 0.4, 1.0, 0.8, 0.9))])
S.col_from(root, "W", "rootshell", floor_z=H)
S.deck("inside", (-XL - 2.0, 0, H), (XL + 2.0, 0, H), 3.0)

# taş mesnetler (yığma, yamaca gömülü) — kök uçları üzerine oturur
for sx in (-1, 1):
    x0, x1 = (sx * 7.0, sx * 11.0) if sx > 0 else (-11.0, -7.0)
    S.masonry(G, m_st, m_st2, x0, x1, -2.6, 2.6, H - 7.0, ZC - 2.3, faces=("-Y", "+Y", "+X" if sx < 0 else "-X"), block=(1.0, 0.6), seed=31 + sx)
    S.col("W", "bearing%d" % (sx + 1), ((x0 + x1) / 2, 0, (H - 7.0 + ZC - 2.3) / 2), (4.0, 5.2, ZC - 2.3 - H + 7.0))
    # uç ağızlarında kök tabanı ile yamaç arasında eşik taşı (yürüyüş devamlılığı)
    G.box(m_st2, (sx * (XL + 1.0), 0, H - 0.15), (2.0, 3.2, 0.3))
S.lower_path(26.0, mc["path"], mc["edge"])
G.flush()

# asılı kökler (alt yüzden sarkar)
hangs = []
rnd = random.Random(7)
for i in range(9):
    x = -8.0 + i * 2.0 + rnd.uniform(-0.5, 0.5)
    y = rnd.uniform(-1.6, 1.6)
    top = Vector((x, y, ZC - math.sqrt(max(0.0, 6.25 - y * y)) + 0.15))
    L = rnd.uniform(2.5, 6.0)
    def mk(g, top=top, L=L, i=i):
        pts = [top + Vector((0.08 * math.sin(k * 1.3 + i), 0.08 * math.cos(k * 1.1), -L * k / 5)) for k in range(6)]
        g.tube(m_bark2 if i % 2 else m_bark, pts, [0.13, 0.11, 0.09, 0.07, 0.05, 0.03], segs=5)
    hangs.append(("hang%d" % i, top, L, S.part("hang%d" % i, mk)))
S.measure()

m_slope = K.mat("_ctx_mossy", (0.27, 0.42, 0.33))
m_wf = K.mat("_ctx_fall", (0.55, 0.80, 0.90))
S.ctx_cut(7.0, 7.0, m_slope, batter=0.02)
S.pbox(S.C, m_wf, -6.4, 3.0, H / 2, (0.25, 4.0, H))       # bağlam: yamaç dudağından inen şelale perdesi (glb dışı)
S.figure(S.P(-4.6, 3.0, 0)); S.figure((1.5, 0.0, H)); S.C.flush()

rig = S.rig_begin()
for nm, top, L, o in hangs:
    rig.bone(nm, top, top + Vector((0, 0, -L)), roll_z=(0, 1, 0))
rig.done()
for nm, top, L, o in hangs:
    rig.bind_rigid(o, nm)
def pose(f, p):
    out = {}
    for i, (nm, top, L, o) in enumerate(hangs):
        out[nm] = (math.radians(4) * math.sin(p + i * 0.8), 0, math.radians(3) * math.sin(2 * p + i * 1.7))
    return out
S.finish(pose)
