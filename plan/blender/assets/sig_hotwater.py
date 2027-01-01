"""İmza modülü: SICAK SU • Beyaz merdiven — 8×5×1,4 traverten kase; kırık beyaz kabuk, ıslak ince dudak, yanda ayrı
ahşap yürüme şeridi. Kaynak: _tmp/cw04/x imza.csv / bolge.csv / Atlas s.12 kesiti (ahşap kafes köprü, altta su).
U=112 (kireç basamağı), L=100 (ılık dere), fark 12 m; kesişim 105°.
Mantık: sıcak kaynak traverten kasenin dibinden kaynar (kabarcık halkaları), kase yarığın batı dudağında oturur; taşan su
ıslak ince dudaktan kireç basamaklarına (beyaz traverten şev) dökülüp alt yolun YANINDAKİ ılık dereye iner, dere alt yol
boyunca akar (yol suyun içinde değil). Üst yol kasenin yanında ayrı ahşap yürüme şeridi: yarığı dirsekli kirişlerle geçer,
iki yanda 1,05 m korkuluk. Buhar kartı yok.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _sig_kit import *

S = Sig("hotwater", 12.0, 105.0)
H = S.H; G = S.G
m_tr = K.mat("M_sig_travertine", (0.93, 0.92, 0.88))
m_tr2 = K.mat("M_sig_travertine_ochre", (0.86, 0.76, 0.58))
m_wetlip = K.mat("M_sig_travertine_wet", (0.62, 0.66, 0.66), rough=0.25)
m_wd = K.mat("M_sig_onsen_wood", (0.55, 0.40, 0.27))
m_wd2 = K.mat("M_sig_onsen_wood_dark", (0.36, 0.26, 0.18))
m_hot = K.mat("M_sig_hotwater", (0.45, 0.80, 0.82), rough=0.05)
b = m_hot.node_tree.nodes["Principled BSDF"]; b.inputs["Alpha"].default_value = 0.8; m_hot.surface_render_method = 'BLENDED'
m_wa, m_foam = A.water_mats()
mc = mats_common()

BC = Vector((-7.2, 0.0, H))           # kase merkezi (üst dudak kotu H)
AX, AY = 4.0, 2.5
def ring(sc, z, noise, seed):
    rnd = random.Random(seed)
    pts = []
    for k in range(28):
        a = 2 * math.pi * k / 28
        c, s = math.cos(a), math.sin(a)
        r = 1.0 / ((abs(c) ** 3 + abs(s) ** 3) ** (1 / 3))     # yumuşak dikdörtgen
        j = 1.0 + rnd.uniform(-noise, noise)
        pts.append(Vector((BC.x + AX * sc * r * c * j, BC.y + AY * sc * r * s * j, z)))
    return pts
def bowl(g):
    bm = g._bm(m_tr, False)
    R = [ring(0.82, H - 1.4, 0.03, 1), ring(1.0, H - 0.35, 0.05, 2), ring(1.0, H - 0.06, 0.04, 3), ring(0.9, H - 0.06, 0.02, 4), ring(0.78, H - 1.15, 0.02, 5)]
    V = [[bm.verts.new(p) for p in r] for r in R]
    for i in range(len(V) - 1):
        for k in range(28):
            l = (k + 1) % 28
            bm.faces.new((V[i][k], V[i][l], V[i + 1][l], V[i + 1][k]))
    bm.faces.new(list(reversed(V[0])))
    bm.faces.new(V[-1])
    # kırık beyaz kabuk: dış yüzde pul pul kırık traverten levhalar + oker damarlar
    rnd = random.Random(8)
    for k in range(0, 28, 2):
        p = R[1][k]; q = R[0][k]
        d = (p - BC); d.z = 0; d.normalize()
        c = p.lerp(q, rnd.uniform(0.2, 0.7)) + d * 0.12
        g.obox(m_tr if k % 4 else m_tr2, c, Vector((-d.y, d.x, 0)), Vector((0, 0, 1)), (rnd.uniform(0.5, 0.9), rnd.uniform(0.35, 0.6), 0.12))
    # ıslak ince dudak (üst kenar şeridi)
    for k in range(28):
        a = V[2][k].co; bb = V[2][(k + 1) % 28].co
        g.seg_box(m_wetlip, a + Vector((0, 0, 0.02)), bb + Vector((0, 0, 0.02)), 0.14, 0.05)
    # kireç basamakları: kaseden yarık yüzüne inen beyaz traverten setler (her birinde sığ teras)
    for i, (dz, w) in enumerate(((2.0, 2.6), (4.6, 2.3), (7.2, 2.0), (9.8, 1.8))):
        c = S.P(-3.55 + 0.12 * i, 0.2, H - dz)
        S.lump(g, m_tr if i % 2 == 0 else m_tr2, c, (1.6, w + 0.8, 2.6), seed=30 + i, rough=0.15, cuts=1, xa=S.pdir, flat_top=H - dz + 1.2)
        g.obox(m_wetlip, c + Vector((0, 0, 1.22)), S.pdir, S.ldir, (1.2, w, 0.04))
    g.obox(m_tr2, S.P(-4.3, 0.2, (H - 1.4) / 2), S.pdir, S.ldir, (1.4, 3.4, H - 1.4))      # şev çekirdeği
bowl_o = S.part("bowl", bowl)
S.col_from(bowl_o, "W", "bowl", floor_z=H - 0.06)
# kase içi sıcak su
G.prism(m_hot, [(p.x, p.y) for p in ring(0.92, 0, 0.0, 6)], H - 1.1, H - 0.16)

# ---------------------------------------------------------------- ılık dere: alt yolun yanında taş kenarlı yatak
CRX = -2.95
S.pprism(G, m_tr2, [(CRX - 0.7, -0.45), (CRX + 0.7, -0.45), (CRX + 0.7, -0.35), (CRX - 0.7, -0.35)], -9.0, 9.0)
for sx in (-1, 1):
    S.pprism(G, m_tr, [(CRX + sx * 0.6 - 0.12, -0.45), (CRX + sx * 0.6 + 0.12, -0.45), (CRX + sx * 0.6 + 0.12, 0.08), (CRX + sx * 0.6 - 0.12, 0.08)], -9.0, 9.0)
S.pprism(G, m_hot, [(CRX - 0.48, -0.36), (CRX + 0.48, -0.36), (CRX + 0.48, -0.12), (CRX - 0.48, -0.12)], -9.0, 9.0)
S.col("W", "creek_edge", S.P(CRX + 0.6, 0, -0.18), (0.24, 18.0, 0.53), S.pdir, S.ldir)

# ---------------------------------------------------------------- ahşap yürüme şeridi (kasenin yanında, y=+3,8)
WY = 3.8
ZW = H
x = -13.0
while x < 9.0:
    G.box(m_wd, (x + 0.13, WY, ZW - 0.05), (0.24, 2.4, 0.1)); x += 0.28
for gy in (WY - 0.9, WY + 0.9):
    G.box(m_wd2, (-2.0, gy, ZW - 0.4), (22.0, 0.3, 0.6))
for xb in (-4.6, 6.0):        # yarık dudaklarındaki ahşap ayak + dirsekler
    for gy in (WY - 0.9, WY + 0.9):
        G.box(m_wd2, (xb, gy, ZW - 2.5), (0.3, 0.3, 4.2))
        sg = 1 if xb < 0 else -1
        G.seg_box(m_wd, (xb, gy, ZW - 3.6), (xb + sg * 2.6, gy, ZW - 0.72), 0.22, 0.22)
    G.box(m_wd2, (xb, WY, ZW - 4.5), (0.6, 2.4, 0.4))
for xs in (-12.0, -7.0):      # kase yanındaki kısa ayaklar (yamaç üstü)
    for gy in (WY - 0.9, WY + 0.9):
        G.box(m_wd2, (xs, gy, ZW - 0.9), (0.24, 0.24, 1.2))
S.deck("strip", (-13.0, WY, ZW), (9.0, WY, ZW), 2.4)
S.rail([(-13.0, WY + 1.15, ZW), (9.0, WY + 1.15, ZW)], m_wd2, m_wd, tag="railO", spacing=1.8)
S.rail([(-4.6, WY - 1.15, ZW), (9.0, WY - 1.15, ZW)], m_wd2, m_wd, tag="railI", spacing=1.8)
S.lower_path(18.0, mc["path"], mc["edge"])
G.flush()

# ---------------------------------------------------------------- hareket: kaynak halkaları, taşan su perdesi, dere akışı
SPR = BC + Vector((-1.0, -0.4, -0.155))
def mk_ring(g, i):
    bm = g._bm(m_foam, False)
    rr = [(0.2, 0.0), (0.26, 0.008), (0.32, 0.0)]
    rings = [[bm.verts.new((SPR.x + r * math.cos(2 * math.pi * k / 16), SPR.y + r * math.sin(2 * math.pi * k / 16), SPR.z + z)) for k in range(16)] for r, z in rr]
    for a in range(2):
        for k in range(16):
            bm.faces.new([rings[a][k], rings[a][(k + 1) % 16], rings[a + 1][(k + 1) % 16], rings[a + 1][k]])
rings_o = [S.part("spring%d" % i, lambda g, i=i: mk_ring(g, i)) for i in range(3)]
lip = S.P(-3.35, 0.2, H - 0.02)
pts = [lip]
for i, (dz, w) in enumerate(((2.0, 2.6), (4.6, 2.3), (7.2, 2.0), (9.8, 1.8))):
    pts.append(S.P(-3.55 + 0.12 * i + 0.55, 0.2, H - dz + 1.25))
pts.append(S.P(CRX, 0.2, -0.1))
cas, cas_path = A.ribbon(S.root, "cascade", pts, 1.1, 0.04, m_hot, side=S.ldir)
fl_c = A.Flow(None, S.root, "fc", cas_path, [(-0.35, 1.0), (0.0, 1.2), (0.35, 0.9)], 3, 2, m_foam, length=0.35, width=0.05, lift=0.03, fade=0.3, side=S.ldir)
fl_k = A.Flow(None, S.root, "fk", A.Path([S.P(CRX, -8.5, -0.115), S.P(CRX, 8.5, -0.115)]), [(-0.25, 1.0), (0.05, 1.2), (0.3, 0.9)], 4, 1, m_foam,
              length=0.4, width=0.04, lift=0.0, fade=0.4, side=-S.pdir)
S.measure()

m_slope = K.mat("_ctx_maple_slope", (0.50, 0.52, 0.32))
S.ctx_cut(3.7, 3.9, m_slope, batter=0.08)
S.figure(S.P(0, 3.0, 0)); S.figure((0.0, WY, H)); S.C.flush()

rig = S.rig_begin()
for i in range(3):
    rig.bone("spring%d" % i, SPR, SPR + Vector((0, 0.1, 0)), roll_z=(0, 0, 1))
for fl in (fl_c, fl_k):
    fl.rig = rig; fl.bones()
rig.done()
for i, o in enumerate(rings_o):
    rig.bind_rigid(o, "spring%d" % i)
for fl in (fl_c, fl_k):
    fl.build()
def pose(f, p):
    out = {}
    for i in range(3):
        u = (2 * f / N + i / 3) % 1.0
        sc = 0.15 + 3.0 * (1 - (1 - u) ** 2)
        dz = -0.03 * max(0.0, (u - 0.75) / 0.25) ** 2
        out["spring%d" % i] = {'mat': Matrix.Translation(Vector((0, 0, dz))) @ S.rest("spring%d" % i), 'scale': (sc, sc, 1.0)}
    for fl in (fl_c, fl_k):
        fl.pose(f, N, out)
    return out
S.finish(pose)
