"""İmza modülü: ÇİMEN • Bambu perdesi — 12×4×4 iki açıklıklı bambu raf (kurutma köprüsü); arka yarıda lifli hasır,
ön uç açık ve çapraz bağlantılı. Kaynak: _tmp/cw04/x imza.csv / bolge.csv / Atlas s.07 kesiti (ayaklı kafes, dirsekler).
U=89 (kurutma köprüsü), L=80 (çayır), fark 9 m; kesişim 78°.
Mantık: üç bambu ayak demeti (x=-3, 3, 9) iki açıklık verir; alt yol ön (açık, çapraz bağlı) açıklıktan, kurutma kafesinin
altından geçer. Raf kafesi (z 5..9) köprünün kendisidir: üstü bambu kalas yürüyüş, içinde ot / şifalı bitki demetleri
asılı kurur (rüzgârla sallanır), arka açıklıkta yan yüzler lifli hasırla kapalı (rüzgâr / güneş perdesi), hasır uçları
dalgalanır. Uçlar yamaca bambu sahanlıkla oturur. Korkuluk 1,05 m.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _sig_kit import *

S = Sig("grass", 9.0, 78.0)
H = S.H; G = S.G
m_bam = K.mat("M_sig_bamboo", (0.66, 0.68, 0.34))
m_bam2 = K.mat("M_sig_bamboo_old", (0.74, 0.64, 0.38))
m_node = K.mat("M_sig_bamboo_node", (0.45, 0.48, 0.22))
m_rope = K.mat("M_sig_grass_rope", (0.55, 0.42, 0.26))
m_mat = K.mat("M_sig_straw_mat", (0.82, 0.70, 0.42))
m_mat2 = K.mat("M_sig_straw_mat_dark", (0.66, 0.54, 0.30))
m_herb = K.mat("M_sig_herb_dry", (0.62, 0.62, 0.30))
m_herb2 = K.mat("M_sig_herb_dry2", (0.76, 0.66, 0.36))
m_stone = K.mat("M_sig_grass_footstone", (0.55, 0.53, 0.48))
mc = mats_common()

def pole(p0, p1, r=0.07, m=m_bam, nodes=True):
    p0 = Vector(p0); p1 = Vector(p1)
    G.tube(m, [p0, p1], r, segs=6)
    if nodes:
        L = (p1 - p0).length
        n = int(L / 0.9)
        for k in range(1, n + 1):
            c = p0.lerp(p1, k / (n + 1))
            d = (p1 - p0).normalized()
            G.tube(m_node, [c - d * 0.03, c + d * 0.03], r * 1.18, segs=6)

def lash(p):
    G.sphere(m_rope, p, 0.11, segs=6, rings=4, scale=(1, 1, 0.8))

X0, X1 = -3.0, 9.0
BENTS = (-3.0, 3.0, 9.0)
ZR = H - 4.0          # raf altı
W2 = 2.0
# ---------------------------------------------------------------- ayak demetleri (3 bambu / bacak) + X bağlar + taş ayak
for x in BENTS:
    for sy in (-1, 1):
        y = sy * 1.8
        G.cyl(m_stone, (x, y, 0.15), 0.45, 0.3, segs=8)
        for k, (dx, dy) in enumerate(((0.0, 0.0), (0.13, 0.08), (-0.1, 0.11))):
            pole((x + dx, y + dy, 0.25), (x + dx, y + dy, H + 0.02), 0.075, nodes=(k == 0))
        for z in (1.2, ZR - 0.3, H - 1.0):
            lash((x, y, z))
    pole((x, -1.8, 0.6), (x, 1.8, ZR - 0.4), 0.06, nodes=False)
    pole((x, 1.8, 0.6), (x, -1.8, ZR - 0.4), 0.06, nodes=False)
    pole((x, -2.0, ZR), (x, 2.0, ZR), 0.08)
    S.col("W", "bent%d" % int(x + 3), (x, 0, H / 2), (0.4, 3.9, H))
# ---------------------------------------------------------------- raf kafesi 12×4×4: alt / üst boyuna kirişler, dikmeler
for sy in (-1, 1):
    for z in (ZR, ZR + 2.0, H - 0.12):
        pole((X0 - 0.3, sy * W2, z), (X1 + 0.3, sy * W2, z), 0.08)
    for x in [X0 + 1.5 * i for i in range(9)]:
        pole((x, sy * W2, ZR), (x, sy * W2, H), 0.06, nodes=False)
# ön açıklık (x -3..3): açık, çapraz bağlı (iki yan yüzde X), arka açıklık (3..9): lifli hasır perdeler
for sy in (-1, 1):
    for xa, xb in ((-3.0, 0.0), (0.0, 3.0)):
        pole((xa, sy * W2, ZR + 0.1), (xb, sy * W2, H - 0.2), 0.05, m_bam2, nodes=False)
        pole((xb, sy * W2, ZR + 0.1), (xa, sy * W2, H - 0.2), 0.05, m_bam2, nodes=False)
# raf çubukları (kurutma: enine, bitki demetleri buradan sarkar)
for x in [X0 + 0.75 + 1.5 * i for i in range(8)]:
    pole((x, -W2, H - 0.45), (x, W2, H - 0.45), 0.045, m_bam2, nodes=False)
# yürüyüş kalasları (yarılmış bambu, enine)
x = X0 - 2.4
while x < X1 + 2.4:
    G.box(m_bam2, (x, 0, H - 0.04), (0.11, 2 * W2 + 0.1, 0.08)); x += 0.13
S.deck("walk", (X0 - 2.5, 0, H), (X1 + 2.5, 0, H), 3.9)
S.col("W", "rack", ((X0 + X1) / 2, 0, (ZR + H - 0.4) / 2), (X1 - X0, 2 * W2, H - 0.4 - ZR))
# uç sahanlıkları (yamaca oturan bambu sal + taş)
for xe, sg in ((X0, -1), (X1, 1)):
    for y in (-1.6, 0, 1.6):
        pole((xe, y, H - 0.2), (xe + sg * 2.4, y, H - 0.2), 0.09, nodes=False)
    G.box(m_stone, (xe + sg * 1.8, 0, H - 0.75), (1.4, 4.2, 0.9))
# korkuluk (bambu dikme + iki kuşak)
for sy in (-1, 1):
    S.rail([(X0 - 2.3, sy * 1.95, H), (X1 + 2.3, sy * 1.95, H)], m_bam, m_bam2, spacing=1.5, tag="rail%d" % (sy + 1), post=0.1, bar=0.07)

S.lower_path(20.0, mc["path"], mc["edge"])
G.flush()

# ---------------------------------------------------------------- hareketli: hasır perde parçaları (arka açıklık), bitki demetleri
movers = []
rnd = random.Random(5)
for sy in (-1, 1):
    for i in range(4):
        x0 = 3.0 + i * 1.5
        top = Vector((x0 + 0.75, sy * (W2 + 0.07), H - 0.25))
        def mk(g, top=top, i=i):
            g.box(m_mat if i % 2 == 0 else m_mat2, top + Vector((0, 0, -1.65)), (1.42, 0.035, 3.3))
            for k in range(7):
                g.box(m_mat2, top + Vector((0, 0, -0.3 - k * 0.47)), (1.44, 0.05, 0.04))
        movers.append(("mat%d_%d" % (sy + 1, i), top, S.part("mat%d_%d" % (sy + 1, i), mk), 'mat'))
for i in range(12):
    x = X0 + 0.75 + 1.5 * (i % 8)
    y = -1.2 + 0.8 * (i // 8) + rnd.uniform(-0.3, 0.3) + (0.6 if i % 2 else 0)
    top = Vector((x, y, H - 0.5))
    L = rnd.uniform(0.6, 0.9)
    def mkh(g, top=top, L=L, i=i):
        g.tube(m_rope, [top, top + Vector((0, 0, -0.25))], 0.012, segs=4)
        g.cyl(m_herb if i % 2 else m_herb2, top + Vector((0, 0, -0.25 - L / 2)), 0.07, L, segs=6, r2=0.17)
    movers.append(("herb%d" % i, top, S.part("herb%d" % i, mkh), 'herb'))
S.measure()

m_slope = K.mat("_ctx_meadow", (0.55, 0.62, 0.30))
S.ctx_cut(3.6, 9.4, m_slope, batter=0.35)
S.figure(S.P(0, 3.5, 0)); S.figure((0.0, 0.0, H)); S.C.flush()

rig = S.rig_begin()
for nm, top, o, kind in movers:
    rig.bone(nm, top, top + Vector((0, 0, -0.5)), roll_z=(0, 1, 0))
rig.done()
for nm, top, o, kind in movers:
    rig.bind_rigid(o, nm)
ph = {nm: random.Random(nm).uniform(0, 6.28) for nm, _, _, _ in movers}
def pose(f, p):
    out = {}
    for nm, top, o, kind in movers:
        if kind == 'mat':      # hasır alt ucu dışa / içe dalgalanır (üst kenarından asılı)
            out[nm] = (math.radians(5) * math.sin(p + ph[nm]) + math.radians(2) * math.sin(3 * p + ph[nm]), 0, 0)
        else:
            out[nm] = (math.radians(10) * math.sin(2 * p + ph[nm]), 0, math.radians(8) * math.sin(p + ph[nm] * 1.7))
    return out
S.finish(pose)
