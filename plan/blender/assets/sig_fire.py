"""İmza modülü: ATEŞ • Sedirlerin ikinci yolu — 18×3,6×2,4 yarık sedir gövdesi (devrik), koyu oyuk, düzleşmiş tepe
kabuğu (2,6 m yürüyüş), üç payanda kökü. Kaynak: _tmp/cw04/x imza.csv / bolge.csv / Atlas s.03 kesiti (gövde iki şev
arasında, 18 m altında alt yol). U=83 (gövde üstü), L=65 (dere kıyısı), fark 18 m; kesişim açısı 76°.
Mantık: kök tabağı + 3 payanda kökü D (batı) şevine gömülü, kırık taç ucu B şevine oturur; B tarafı zemini 1,92 m
alçakta -> 12 rıhtlı ahşap basamak gövde üstüne çıkar. Kırmızı halat korkuluk (1,05 m) rüzgârda salınır.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _sig_kit import *

S = Sig("fire", 18.0, 76.0)
H = S.H
G = S.G
m_bark = K.mat("M_sig_cedar_bark", (0.45, 0.28, 0.19))
m_bark2 = K.mat("M_sig_cedar_bark_dark", (0.31, 0.20, 0.14))
m_core = K.mat("M_sig_cedar_core", (0.80, 0.62, 0.42))
m_hollow = K.mat("M_sig_cedar_hollow", (0.10, 0.07, 0.05), rough=1.0)
m_soil = K.mat("M_sig_root_soil", (0.36, 0.27, 0.19))
m_wood = K.mat("M_sig_wood_post", (0.52, 0.38, 0.25))
m_rope = K.mat("M_sig_rope_red", (0.80, 0.13, 0.10))
mc = mats_common()

# ---------------------------------------------------------------- gövde (yassı tepe, yanda yarık / oyuk)
X0, X1 = -9.0, 9.0
ZC = H - 1.2                     # tepe düzlemi H, taban H-2.4
def prof(x):
    """kesit (y, z) noktaları: üst düz 2,6 m, omuz 3,6 m, alt kavis. -Y omzunda boyuna yarık (derinlik x'e bağlı)."""
    u = (x - X0) / (X1 - X0)
    flare = 1.0 + 0.35 * max(0.0, 1 - u / 0.18) ** 2          # kök ucunda şişkin
    crack = 0.55 * math.sin(math.pi * min(max((u - 0.22) / 0.62, 0), 1))   # yarık 0..0,55 m
    pts = []
    pts.append((-1.3, 1.2)); pts.append((1.3, 1.2))
    pts.append((1.72, 0.75)); pts.append((1.8, 0.1)); pts.append((1.55, -0.65)); pts.append((0.85, -1.1)); pts.append((0.0, -1.2))
    pts.append((-0.85, -1.1)); pts.append((-1.55, -0.65)); pts.append((-1.8, -0.05))
    pts.append((-1.8 + crack, 0.22)); pts.append((-1.8 + crack * 0.25, 0.46))   # yarık V'si
    pts.append((-1.72, 0.75))
    return [(y * flare, z * (1 if z > 1.0 else flare)) for y, z in pts], crack

NS = 19
rnd = random.Random(11)
bm = G._bm(m_bark, False)
rings = []
for i in range(NS):
    x = X0 + (X1 - X0) * i / (NS - 1)
    pts, cr = prof(x)
    jag = 0.0
    ring = []
    for k, (y, z) in enumerate(pts):
        if i == NS - 1:          # kırık taç ucu: dişli kenar
            jag = rnd.uniform(-0.9, 0.5)
        zz = min(z, 1.2)
        ring.append(bm.verts.new((x + jag, y, ZC + zz)))
    rings.append(ring)
nk = len(rings[0])
for i in range(NS - 1):
    for k in range(nk):
        l = (k + 1) % nk
        bm.faces.new((rings[i][k], rings[i][l], rings[i + 1][l], rings[i + 1][k]))
# uç kapakları: açık öz rengi (kesilmiş / kırık sedir)
bmc = G._bm(m_core, False)
for i, rev in ((0, True), (NS - 1, False)):
    vs = [bmc.verts.new(v.co.copy()) for v in rings[i]]
    bmc.faces.new(list(reversed(vs)) if rev else vs)
# yarığın dibinde koyu oyuk astarı (gerçek iç boşluk görünümü: yarıktan 0,3 m içeride koyu yüzey)
for i in range(3, NS - 3):
    x = X0 + (X1 - X0) * (i + 0.5) / (NS - 1)
    _, cr = prof(x)
    if cr > 0.12:
        G.box(m_hollow, (x, -1.8 + cr * 0.62, ZC + 0.33), (((X1 - X0) / (NS - 1)) + 0.02, 0.06, 0.3 + cr * 0.4))
# kabuk sırtları (boyuna lifler) + tepe kabuğu düzleşmiş: üstte sırt yok
for k in range(9):
    a = -2.6 + k * 0.62
    y = 1.78 * math.cos(a) if abs(a) < 1.6 else 1.6 * math.cos(a)
    z = 1.15 * math.sin(a)
    if z > 0.6 or (y < -1.4 and 0.0 < z < 0.6):
        continue
    xa = X0 + 0.6 + rnd.uniform(0, 2); xb = X1 - 0.8 - rnd.uniform(0, 3)
    G.seg_box(m_bark2, (xa, y * 1.02, ZC + z), (xb, y * 1.02, ZC + z + rnd.uniform(-0.1, 0.1)), 0.16, 0.1)

# ---------------------------------------------------------------- kök tabağı (D şevine gömülü) + 3 payanda kökü
# devrik ağacın dik kök tabağı; yürüyüş hattında (2,6 m) toprak aşınmış -> iki yarım tabak, ortada geçit
for sy in (-1, 1):
    G.cyl(m_soil, (X0 - 0.6, sy * 2.55, ZC - 0.9), 2.15, 1.1, segs=12, axis='X')
G.box(m_soil, (X0 - 0.6, 0, (ZC - 3.6 + H - 0.05) / 2), (1.1, 2.8, H - 0.05 - (ZC - 3.6)))
G.cyl(m_bark2, (X0 - 0.05, 0, ZC - 0.6), 1.9, 0.4, segs=14, axis='X')
roots = [((X0 + 2.5, -1.7, ZC - 0.4), (X0 - 1.5, -4.6, ZC - 5.6)),
         ((X0 + 2.2, 1.7, ZC - 0.3), (X0 - 1.8, 4.4, ZC - 5.2)),
         ((X0 + 3.0, 0.0, ZC - 1.1), (X0 - 0.8, 0.3, ZC - 6.4))]
for a, b in roots:
    a = Vector(a); b = Vector(b); mid = a.lerp(b, 0.5) + Vector((0, 0, 0.9))
    pts = [a, a.lerp(mid, 0.5), mid, mid.lerp(b, 0.5), b]
    G.tube(m_bark, pts, [0.95, 0.85, 0.7, 0.5, 0.35], segs=9)
# taç ucunda iki kırık dal kütüğü B şevine dayanır
for sy in (-1, 1):
    a = Vector((X1 - 2.0, sy * 1.3, ZC - 0.5)); b = Vector((X1 + 1.0, sy * 2.6, ZC - 3.4))
    G.tube(m_bark, [a, a.lerp(b, 0.5), b], [0.45, 0.38, 0.3], segs=8)

# ---------------------------------------------------------------- B şevi basamağı (zemin H-1,92 -> gövde üstü H)
ZB = H - 12 * RISE
STX = X1 + 0.15 + 12 * TREAD            # basamak dibi
for py in (-1.12, 1.12):                # ahşap basamak yan kirişleri + üst uçta şeve oturan iki dikme
    G.seg_box(m_wood, (STX + 0.1, py, ZB + 0.05), (X1 + 0.15, py, H - 0.2), 0.14, 0.3)
    G.box(m_wood, (X1 + 0.5, py, (ZB - 0.6 + H - 0.3) / 2), (0.2, 0.2, H - 0.3 - ZB + 0.6))
top = S.stair("U", (STX, 0, ZB), (-1, 0), 12, 2.4, m_wood, m_wood, m_wood, tag="stairB")
G.box(m_wood, (X1 - 0.2, 0, H - 0.04), (0.8, 2.4, 0.08))   # gövdeye geçiş kalası

# ---------------------------------------------------------------- yürüyüş çarpışması + gövde katısı
S.deck("walk", (X0 - 2.5, 0, H), (X1 + 0.15, 0, H), 2.6)
S.col("W", "trunk", (0, 0, ZC - 0.3), (X1 - X0, 3.4, 1.8))
S.col("W", "rootplate", (X0 - 0.6, 0, ZC - 0.6), (1.1, 6.0, 5.6))

# ---------------------------------------------------------------- alt yol (dere kıyısı) + ölçüm
S.lower_path(26.0, mc["path"], mc["edge"])
G.flush()

# ---------------------------------------------------------------- kırmızı halat korkuluk (dikmeler sabit, halat salınır)
posts_x = [-9.6, -6.4, -3.2, 0.0, 3.2, 6.4, 8.7]
rope_parts = []
for sy in (-1, 1):
    yy = sy * 1.22
    for x in posts_x:
        S.G.cyl(m_wood, (x, yy, H + 0.6), 0.075, 1.25, segs=6)
        S.G.box(m_rope, (x, yy, H + RAIL_H - 0.04), (0.2, 0.2, 0.06))   # bağ
    S.G.flush()
    for i in range(len(posts_x) - 1):
        for hz, sag in ((RAIL_H - 0.05, 0.16), (0.55, 0.1)):
            a = (posts_x[i], yy, H + hz); b = (posts_x[i + 1], yy, H + hz)
            o, pts = A.sag_rope(S.root, "rope_%d_%d_%d" % (sy, i, int(hz * 100)), a, b, sag, 0.03, m_rope, n=10, segs=5)
            rope_parts.append((o, Vector(a), Vector(b)))
    S.col("U", "rope%d" % (sy + 1), ((posts_x[0] + posts_x[-1]) / 2, yy, H + RAIL_H / 2), (posts_x[-1] - posts_x[0], 0.08, RAIL_H))
S.notes.append("halat korkuluk üst ip 1,05 m (sehim 0,16), ara ip 0,55 m; dikme aralığı 3,2 m")

S.measure()

# ---------------------------------------------------------------- bağlam (glb dışı): iki şev, dere, ölçek figürleri
m_slope = K.mat("_ctx_slope", (0.30, 0.40, 0.22))
m_cw = K.mat("_ctx_creek", (0.30, 0.55, 0.62))
S.ctx_cut(7.2, 7.4, m_slope, top_l=H, top_r=ZB, batter=0.05)
S.pbox(S.C, m_cw, 3.6, 0, -0.2, (2.4, 10, 0.3))
S.figure(S.P(0, 4.0, 0))
S.figure((2.0, 0.4, H))
S.figure((STX + 1.0, 0.0, ZB))
S.C.flush()

# ---------------------------------------------------------------- iskelet: her halat açıklığı kendi kirişi çevresinde salınır
rig = S.rig_begin()
for o, a, b in rope_parts:
    rig.bone(o.name, a, b, roll_z=(0, 0, 1))
rig.done()
for o, a, b in rope_parts:
    rig.bind_rigid(o, o.name)
ph = [random.Random(i).uniform(0, 1) for i in range(len(rope_parts))]
def pose(f, p):
    out = {}
    for i, (o, a, b) in enumerate(rope_parts):
        t = f / N
        ang = math.radians(24.0) * math.sin(2 * math.pi * (1 * t + ph[i])) + math.radians(3.0) * math.sin(2 * math.pi * (3 * t + ph[i] * 2))
        out[o.name] = S.rot_about(o.name, a, b - a, ang)
    return out
S.finish(pose)
