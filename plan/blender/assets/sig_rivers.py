"""İmza modülü: NEHİRLER • Çarkın arkası — 9×4×8 yığma taş ayak, 5 m çaplı ahşap su çarkı, parçalı ince su kanalı
(su kemeri). Kaynak: _tmp/cw04/x imza.csv / bolge.csv / Atlas s.04 kesiti (ahşap kafes + çark altta, su alt kotta).
U=31 (su kemeri), L=14 (söğüt dibi), fark 17 m; kesişim 103°.
Mantık: batı yamacındaki kanaldan gelen su, tabliye kenarındaki açık oluktan (bağlantı yerleri görünür parçalı oluk)
doğuya akar; taş ayağın üstünde yan ağızdan dikey olukla 11 m iner, çarkın tepesine dökülür (üstten beslemeli çark),
kovalar doğu yarıda boşalır, kuyruk kanalı doğuya akıp gider. Alt yol, batı mesnet ile taş ayak arasından geçer;
ayağın alt yola bakan köşesinde yan niş (sığınak + taş sedir) — çarkın altından geçilmez. Üst yol yanında oluk,
iki yanda 1,05 m korkuluk. Çark döner (45° / 4 sn, 8 katlı simetri), su akar.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _sig_kit import *

S = Sig("rivers", 17.0, 103.0)
H = S.H; G = S.G
m_st = K.mat("M_sig_river_stone", (0.60, 0.58, 0.52))
m_st2 = K.mat("M_sig_river_stone_dark", (0.44, 0.43, 0.40))
m_moss = K.mat("M_sig_river_moss", (0.36, 0.45, 0.26))
m_wd = K.mat("M_sig_river_wood", (0.48, 0.33, 0.20))
m_wd2 = K.mat("M_sig_river_wood_dark", (0.33, 0.22, 0.14))
m_wet = K.mat("M_sig_river_wood_wet", (0.27, 0.19, 0.12), rough=0.45)
m_iron = K.mat("M_sig_iron_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6)
m_wa, m_foam = A.water_mats()
mc = mats_common()

# ---------------------------------------------------------------- taş ayak 9×4×8 (x 3,4..12,4) + alt yola bakan yan niş
PX0, PX1 = 3.4, 12.4
S.masonry(G, m_st, m_st2, 5.4, PX1, -2.0, 2.0, 0.0, 8.0, faces=("-Y", "+Y", "+X"), seed=3, top=m_moss)
S.masonry(G, m_st, m_st2, PX0, 5.4, -1.0, 2.0, 0.0, 8.0, faces=("-X", "+Y", "-Y"), seed=4, top=m_moss)
S.masonry(G, m_st, m_st2, PX0, 5.4, -2.0, -1.0, 3.4, 8.0, faces=("-X", "-Y"), seed=5)
G.box(m_st2, (4.4, -1.5, 3.32), (2.2, 1.2, 0.16))                    # niş lentosu
G.box(m_st, (4.4, -1.25, 0.22), (1.6, 0.45, 0.44))                    # taş sedir
G.box(m_st2, ((PX0 + PX1) / 2, 0, 8.15), (PX1 - PX0 + 0.3, 4.3, 0.3))  # ayak başlığı
S.col("W", "pier_a", (8.9, 0, 4.0), (7.0, 4.0, 8.3))
S.col("W", "pier_b", (4.4, 0.5, 4.0), (2.0, 3.0, 8.3))
S.col("W", "pier_c", (4.4, -1.5, 5.8), (2.0, 1.0, 4.8))
S.col("W", "bench", (4.4, -1.25, 0.22), (1.6, 0.45, 0.44))

# ---------------------------------------------------------------- kuyruk kanalı (ayağın +Y yanında, doğuya akar)
G.box(m_st2, (10.0, 2.85, -0.6), (12.4, 1.7, 0.1))
G.box(m_st, (10.0, 3.8, -0.25), (12.4, 0.3, 0.8))
G.box(m_st, (14.2, 1.97, -0.25), (3.6, 0.25, 0.8))
G.box(m_st, (3.95, 2.85, -0.25), (0.3, 1.7, 0.8))
G.box(m_wa, (10.0, 2.85, -0.35), (12.3, 1.6, 0.4))
S.col("W", "chan_out", (10.0, 3.8, -0.25), (12.4, 0.3, 0.8))

# ---------------------------------------------------------------- mesnetler (uzatma: yamaca gömülür) + ahşap kafes
for x0, x1 in ((-9.5, -6.0), (13.0, 16.5)):
    S.masonry(G, m_st, m_st2, x0, x1, -2.4, 2.4, H - 4.5, H - 0.92, faces=("-Y", "+Y", "-X" if x0 > 0 else "+X"), seed=int(x0 * 7) & 255)
    S.col("W", "seat%d" % int(x0), ((x0 + x1) / 2, 0, H - 2.7), (x1 - x0, 4.8, 3.6))
ZG = H - 0.12          # kiriş üstü
for gy in (-1.2, 1.2):
    G.box(m_wd2, (3.5, gy, ZG - 0.4), (25.0, 0.42, 0.8))
for tx in (4.2, 8.0, 11.8):
    for ty in (-1.3, 1.3):
        G.box(m_wd, (tx, ty, (8.3 + ZG - 0.8) / 2), (0.32, 0.32, ZG - 0.8 - 8.3))
    G.box(m_wd2, (tx, 0, ZG - 0.95), (0.3, 3.2, 0.3))
    G.box(m_wd2, (tx, 0, 12.5), (0.22, 2.9, 0.22))
for ty in (-1.3, 1.3):           # boyuna çapraz bağlar
    for xa, xb in ((4.2, 8.0), (8.0, 11.8)):
        G.seg_box(m_wd2, (xa, ty, 8.4), (xb, ty, ZG - 1.0), 0.18, 0.18)
        G.seg_box(m_wd2, (xb, ty, 8.4), (xa, ty, ZG - 1.0), 0.18, 0.18)
    G.seg_box(m_wd, (4.2, ty, H - 5.0), (1.0, ty, ZG - 0.85), 0.26, 0.26)     # dirsekler (açıklığı kısaltır)
    G.seg_box(m_wd, (-6.0, ty, H - 4.2), (-2.6, ty, ZG - 0.85), 0.26, 0.26)
S.col("W", "trestle", (8.0, 0, (8.3 + ZG - 0.8) / 2), (8.0, 2.9, ZG - 0.8 - 8.3))
# tabliye kalasları (yürüyüş y -1,6..0,8) — tek tek kalas
x = -9.4
while x < 16.4:
    G.box(m_wd, (x + 0.14, -0.4, H - 0.06), (0.26, 2.4, 0.12)); x += 0.3
S.deck("walk", (-11.0, -0.4, H), (17.0, -0.4, H), 2.4)
S.rail([(-9.4, -1.55, H), (16.3, -1.55, H)], m_wd, m_wd2, tag="railS")

# ---------------------------------------------------------------- açık su oluğu (parçalı: 3 m'lik parçalar, bağlantı kuşakları)
FY0, FY1 = 0.85, 1.75; FZ = H
seg = 3.0
xs = -11.0
while xs < 7.3:
    xe = min(xs + seg, 7.3)
    G.box(m_wet, ((xs + xe) / 2, (FY0 + FY1) / 2, FZ + 0.05), (xe - xs - 0.04, FY1 - FY0, 0.1))
    for yy in (FY0 + 0.05, FY1 - 0.05):
        G.box(m_wd, ((xs + xe) / 2, yy, FZ + 0.3), (xe - xs - 0.04, 0.1, 0.5))
    G.box(m_iron, (xe, (FY0 + FY1) / 2, FZ + 0.28), (0.08, FY1 - FY0 + 0.08, 0.6))
    xs = xe
G.box(m_wd, (7.25, (FY0 + FY1) / 2, FZ + 0.3), (0.1, FY1 - FY0, 0.5))        # oluk sonu
G.box(m_wa, (-1.85, (FY0 + FY1) / 2, FZ + 0.32), (18.3, FY1 - FY0 - 0.2, 0.06))
S.col("W", "flume", (-1.85, (FY0 + FY1) / 2, FZ + 0.3), (18.3, FY1 - FY0, 0.55))
# yan ağız: oluk sonundan +Y'ye çıkar, dikey oluk çarkın tepesine iner
G.box(m_wet, (6.95, 2.25, FZ + 0.12), (0.6, 1.3, 0.08))
for xx in (6.67, 7.23):
    G.box(m_wd, (xx, 2.25, FZ + 0.3), (0.08, 1.3, 0.4))
G.box(m_wa, (6.95, 2.2, FZ + 0.2), (0.45, 1.2, 0.05))
CH = Vector((6.95, 2.85, 0))
G.box(m_wd, (CH.x, CH.y, (6.25 + FZ + 0.15) / 2), (0.6, 0.6, FZ + 0.15 - 6.25))
for zz in (8.0, 11.0, 14.0):
    G.box(m_iron, (CH.x, CH.y, zz), (0.68, 0.68, 0.08))
    G.seg_box(m_wd2, (CH.x + 0.3, CH.y - 0.3, zz), (8.0, 1.45, zz), 0.14, 0.14)
G.seg_box(m_wd, (CH.x, CH.y, 6.35), (7.55, CH.y, 6.1), 0.5, 0.12)      # çıkış ağzı
S.col("W", "chute", (CH.x, CH.y, (6.25 + FZ) / 2), (0.6, 0.6, FZ - 6.25))
S.rail([(-9.4, FY1 + 0.05, H), (6.4, FY1 + 0.05, H)], m_wd, m_wd2, tag="railN1")
S.rail([(7.6, FY1 + 0.05, H), (16.3, FY1 + 0.05, H)], m_wd, m_wd2, tag="railN2")

# ---------------------------------------------------------------- çark yatakları (ayak yüzünde + kanal dış duvarında)
WC = Vector((8.0, 2.85, 2.75)); R = 2.5; WW = 1.0
G.box(m_wd2, (WC.x, 2.1, WC.z), (0.6, 0.2, 0.6))
for sx in (-1, 1):
    G.seg_box(m_wd, (WC.x + sx * 0.9, 3.85, -0.2), (WC.x + sx * 0.1, 3.85, WC.z + 0.1), 0.2, 0.2)
G.box(m_wd2, (WC.x, 3.85, WC.z + 0.12), (0.5, 0.25, 0.25))
G.cyl(m_iron, (WC.x, 3.0, WC.z), 0.09, 1.9, segs=10, axis='Y')
S.col("W", "wheel", (WC.x, WC.y, WC.z), (2 * R, WW + 0.2, 2 * R))

S.lower_path(24.0, mc["path"], mc["edge"])
G.flush()

# ---------------------------------------------------------------- çark (dönen)
def build_wheel(g):
    for sy in (-1, 1):
        y = WC.y + sy * WW / 2
        ring = [WC + Vector((R * math.cos(2 * math.pi * k / 24), sy * WW / 2, R * math.sin(2 * math.pi * k / 24))) for k in range(25)]
        g.tube(m_wd, ring, 0.07, segs=5, cap=False)
        ring2 = [WC + Vector(((R - 0.45) * math.cos(2 * math.pi * k / 24), sy * WW / 2, (R - 0.45) * math.sin(2 * math.pi * k / 24))) for k in range(25)]
        g.tube(m_wd, ring2, 0.05, segs=5, cap=False)
        for k in range(8):
            a = 2 * math.pi * k / 8
            g.seg_box(m_wd2, WC + Vector((0.2 * math.cos(a), sy * WW / 2, 0.2 * math.sin(a))),
                      WC + Vector(((R - 0.05) * math.cos(a), sy * WW / 2, (R - 0.05) * math.sin(a))), 0.1, 0.12, up=(0, 1, 0))
    for k in range(16):              # kova kanatları (iki halka arasında, eğik)
        a = 2 * math.pi * (k + 0.5) / 16
        p0 = WC + Vector(((R - 0.45) * math.cos(a), 0, (R - 0.45) * math.sin(a)))
        p1 = WC + Vector((R * math.cos(a + 0.12), 0, R * math.sin(a + 0.12)))
        g.seg_box(m_wet, p0, p1, WW, 0.05, up=(0, 1, 0))
    g.cyl(m_wd2, WC, 0.3, WW + 0.15, segs=10, axis='Y')
wheel = S.part("wheel", build_wheel)

# ---------------------------------------------------------------- su: dökülen perde + akış çizgileri
pour_pts = [(7.55, CH.y, 6.05)]
for i in range(1, 6):
    t = 0.32 * i / 5
    pour_pts.append((7.55 + 1.4 * t, CH.y, 6.05 - 4.9 * t * t))
pour, pour_path = A.ribbon(S.root, "pour", pour_pts, 0.42, 0.05, m_wa)
SIDE = Vector((0, -1, 0))
fl_f = A.Flow(None, S.root, "ff", A.Path([(-11.0, 1.3, FZ + 0.355), (7.1, 1.3, FZ + 0.355)]), [(-0.22, 1.0), (0.0, 1.3), (0.2, 0.9)], 7, 2, m_foam,
              length=0.5, width=0.05, lift=0.0, fade=0.4, side=SIDE)
fl_p = A.Flow(None, S.root, "fp", pour_path, [(-0.1, 0.8), (0.1, 1.0)], 2, 4, m_foam, length=0.25, width=0.04, lift=0.03, fade=0.1, side=SIDE)
fl_t = A.Flow(None, S.root, "ft", A.Path([(9.6, 2.85, -0.145), (16.0, 2.85, -0.145)]), [(-0.5, 1.0), (-0.15, 1.3), (0.2, 0.9), (0.5, 1.1)], 4, 2, m_foam,
              length=0.45, width=0.05, lift=0.0, fade=0.4, side=SIDE)
S.measure()

# ---------------------------------------------------------------- bağlam
m_slope = K.mat("_ctx_slope", (0.42, 0.47, 0.30))
S.ctx_cut(6.0, 12.7, m_slope, batter=0.02)
S.figure(S.P(0, 4.0, 0))
S.figure((0.0, -0.4, H))
S.figure((4.4, -1.4, 0.0))
S.C.flush()

rig = S.rig_begin()
rig.bone("wheel", WC - Vector((0, 0.3, 0)), WC + Vector((0, 0.3, 0)), roll_z=(0, 0, 1))
for fl in (fl_f, fl_p, fl_t):
    fl.rig = rig; fl.bones()
rig.done()
rig.bind_rigid(wheel, "wheel")
for fl in (fl_f, fl_p, fl_t):
    fl.build()
def pose(f, ph):
    out = {"wheel": S.rot_about("wheel", WC, (0, 1, 0), math.radians(45.0) * f / N)}
    for fl in (fl_f, fl_p, fl_t):
        fl.pose(f, N, out)
    return out
S.finish(pose)
