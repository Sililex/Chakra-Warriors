"""Konoha 3. Antrenman Alanı.
Kaynak: refs/konoha/Third_Training_Ground.png (orman kenarında çimenli açıklık, toprak patika, kenarda kısa ahşap kazık
dizisi, çalılık, yanda dere) + refs/konoha_kat/Konoha_s_Memorial_Stone.png (anma taşı: koyu gri uzatılmış altıgen levha,
iki yanında eğimli kanat blokları, kırmızı-kahve taş döşeme) + ana oturum incelemesi 2: üç kütük yan yana, arkalarında
ağaç sırası (orman kenarı), yanında küçük dere, anma taşı; çıplak toprak oval değil, çimen zemin + patika.
Ağaçlar doğa ajanının hareketli ağaçları (tree_broadleaf_a/b glb, yapraklar salınır); dere akar (dalgacıklar akış
yönünde kayar, 1,5 m'lik yinelenen desen → kusursuz döngü). Kütük ve kazıklar zemine 0,7 m gömülü.
Orijin = patikanın giriş ucu (güney), zemin; giriş -Y.
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import asset_kit as K
import big_kit as BK
from mathutils import Vector

NAME = "konoha_training_ground"
K.reset()
root = K.root(NAME)
G = BK.Geo(root)
m_dirt = K.mat("M_ground_dirt_packed", (0.70, 0.55, 0.38))
m_dirt_d = K.mat("M_ground_dirt_dark", (0.56, 0.43, 0.30))
m_grass = K.mat("M_grass", (0.42, 0.60, 0.28))
m_grass_d = K.mat("M_grass_dark", (0.33, 0.50, 0.22))
m_log = K.mat("M_wood_log", (0.55, 0.40, 0.26))
m_log_top = K.mat("M_wood_endgrain", (0.80, 0.66, 0.46))
m_bark = K.mat("M_bark", (0.36, 0.26, 0.18))
m_rope = K.mat("M_rope", (0.78, 0.70, 0.52))
m_stone = K.mat("M_stone_memorial", (0.27, 0.29, 0.33), rough=0.4)
m_stone_l = K.mat("M_stone", (0.55, 0.56, 0.56))
m_rock = K.mat("M_rock", (0.52, 0.51, 0.48))
m_brick = K.mat("M_paving_brick", (0.58, 0.36, 0.32))
m_brick_d = K.mat("M_paving_brick_dark", (0.45, 0.27, 0.25))
m_wood = K.mat("M_wood", (0.52, 0.38, 0.25))
m_wood_d = K.mat("M_wood_dark", (0.36, 0.26, 0.19))
m_roof = K.mat("M_roof_tile_dark", (0.36, 0.38, 0.43))
m_rib = K.mat("M_roof_tile_dark_rib", (0.26, 0.28, 0.32))
m_bush = K.mat("M_leaf", (0.27, 0.48, 0.22))
m_bed = K.mat("M_stream_bed", (0.30, 0.30, 0.26))
m_water = K.mat("M_water_stream", (0.30, 0.52, 0.62), rough=0.1)
m_foam = K.mat("M_water_ripple", (0.78, 0.88, 0.92), rough=0.1)
rnd = random.Random(3)

# ------------------------------------------------------------------ çimen zemin (derenin iki yanı)
SX0, SX1 = 15.5, 20.5          # dere yatağı
Y0, Y1 = -1.0, 45.0
G.prism(m_grass, [(-25.0, Y0), (SX0, Y0), (SX0, Y1), (-25.0, Y1)], -0.3, 0.03, col=True)
G.prism(m_grass, [(SX1, Y0), (25.0, Y0), (25.0, Y1), (SX1, Y1)], -0.3, 0.03, col=True)

# ------------------------------------------------------------------ toprak patika + kütük açıklığı
def path(pts, w=1.7):
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        d = Vector((x1 - x0, y1 - y0, 0)); n = Vector((-d.y, d.x, 0)).normalized() * (w / 2)
        G.prism(m_dirt, [(x0 - n.x, y0 - n.y), (x0 + n.x, y0 + n.y), (x1 + n.x, y1 + n.y), (x1 - n.x, y1 - n.y)], -0.05, 0.06, col=True)
    for (x, y) in pts[1:-1]:
        G.cyl(m_dirt, (x, y, 0.005), w / 2, 0.11, segs=10, smooth=False)
path([(0.0, -0.8), (0.4, 6.0), (-2.2, 12.0), (-1.0, 18.0), (0.0, 22.5)])
path([(-1.0, 18.0), (-6.5, 21.0), (-11.0, 23.0)], w=1.3)
path([(-2.2, 12.0), (-9.0, 11.0)], w=1.2)
path([(0.4, 6.0), (8.0, 4.0), (15.0, 2.0), (21.5, 2.0)], w=1.4)      # dere üstündeki köprüye
clear = [(0.0 + r * math.cos(2 * math.pi * k / 20), 27.0 + 0.8 * r * math.sin(2 * math.pi * k / 20))
         for k, r in enumerate([6.0 + rnd.uniform(-0.8, 0.8) for _ in range(20)])]
G.prism(m_dirt, clear, -0.05, 0.065, col=True)
G.prism(m_dirt_d, [(x * 0.8, 27.0 + (y - 27.0) * 0.8) for x, y in clear], 0.06, 0.07)

# ------------------------------------------------------------------ üç kütük (yan yana, gömülü, halat sargılı, darbe izli)
for i, x in enumerate((-2.6, 0.0, 2.6)):
    y = 28.5
    G.cyl(m_log, (x, y, (1.55 - 0.7) / 2), 0.36, 1.55 + 0.7, segs=14, col=True)       # z -0.7 .. 1.55
    G.cyl(m_log_top, (x, y, 1.565), 0.33, 0.04, segs=14, smooth=False)
    for k in range(4):
        a = 2 * math.pi * k / 4 + i
        G.obox(m_bark, (x + 0.36 * math.cos(a), y + 0.36 * math.sin(a), 0.7), (0, 0, 1), (-math.sin(a), math.cos(a), 0), (1.3, 0.12, 0.05))
    for z in (0.9, 1.15):
        G.lathe(m_rope, x, y, [(0.34, z - 0.04), (0.42, z - 0.04), (0.42, z + 0.04), (0.34, z + 0.04)], segs=14)
    G.obox(m_log_top, (x, y - 0.36, 0.55), (1, 0, 0), (0, 0, 1), (0.25, 0.35, 0.04))

# ------------------------------------------------------------------ patika kenarında kısa kazık dizisi (kaynakta)
for k in range(6):
    t = k / 5
    x = 1.6 + 0.3 * math.sin(t * 3); y = 1.0 + t * 9.0
    G.cyl(m_log, (x, y, 0.1), 0.14, 1.4, segs=8, col=True)
    G.cyl(m_log_top, (x, y, 0.81), 0.13, 0.03, segs=8, smooth=False)

# ------------------------------------------------------------------ dere: yatak, kenar duvarları, su yüzü, kenar taşları, köprü
G.box(m_bed, ((SX0 + SX1) / 2, (Y0 + Y1) / 2, -0.55), (SX1 - SX0, Y1 - Y0, 0.1), col=True)
for x in (SX0, SX1):
    G.box(m_dirt_d, (x, (Y0 + Y1) / 2, -0.3), (0.3, Y1 - Y0, 0.62))
G.box(m_water, ((SX0 + SX1) / 2, (Y0 + Y1) / 2, -0.2), (SX1 - SX0, Y1 - Y0, 0.04))
for k in range(30):
    for x in (SX0 + 0.25, SX1 - 0.25):
        cy = Y0 + 0.8 + k * 1.5 + rnd.uniform(-0.3, 0.3)
        s = rnd.uniform(0.35, 0.7)
        G.hull(m_rock, [(x + rnd.uniform(-s, s), cy + rnd.uniform(-s, s), rnd.uniform(-0.4, 0.1 + s * 0.4)) for _ in range(9)], col=True)
for (x, y) in ((17.2, 12.0), (19.0, 25.0), (17.8, 37.0)):   # yatağın ortasında birkaç taş (atlama taşı)
    G.hull(m_rock, [(x + rnd.uniform(-0.6, 0.6), y + rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.12)) for _ in range(9)], col=True)
# ahşap köprü (patika dereyi geçer): iki kiriş kenarlara oturur
for dy in (-0.9, 0.9):
    G.box(m_wood_d, ((SX0 + SX1) / 2, 2.0 + dy, -0.05), (SX1 - SX0 + 1.6, 0.25, 0.25), col=True)
for k in range(int((SX1 - SX0 + 1.4) / 0.35)):
    G.box(m_wood, (SX0 - 0.7 + 0.175 + k * 0.35, 2.0, 0.12), (0.3, 2.2, 0.08), col=True)
# ------------------------------------------------------------------ anma taşı (koyu altıgen levha + kanat blokları + tuğla döşeme)
MX, MY = -13.0, 25.0
yaw = math.radians(30)
R = lambda dx, dy: (MX + dx * math.cos(yaw) - dy * math.sin(yaw), MY + dx * math.sin(yaw) + dy * math.cos(yaw))
pave = [R(-3.6, -3.0), R(3.6, -3.0), R(3.6, 2.2), R(-3.6, 2.2)]
G.prism(m_brick, pave, -0.05, 0.12, col=True)
for k in range(12):   # tuğla derzleri (kabarık dar şeritler)
    u = -3.4 + k * 0.62
    a = R(u, -2.9); b = R(u + 0.3, 2.1)
    G.seg_box(m_brick_d, (a[0], a[1], 0.13), (b[0], b[1], 0.13), 0.05, 0.02)
fwd = Vector((-math.sin(yaw), math.cos(yaw), 0)); side = Vector((math.cos(yaw), math.sin(yaw), 0))
# levha profili (yan görünüş genişliği): alt dar, ortada en geniş, üstte düz geniş — uzatılmış altıgen
hexp = [(-0.7, 0.12), (0.7, 0.12), (1.25, 1.3), (1.05, 2.9), (-1.05, 2.9), (-1.25, 1.3)]
bm = G._bm(m_stone, True)
th = 0.45
f0 = []; f1 = []
for (u, z) in hexp:
    p = Vector((MX, MY, 0)) + side * u
    f0.append(bm.verts.new(p + fwd * (-th / 2) + Vector((0, 0, z))))
    f1.append(bm.verts.new(p + fwd * (th / 2) + Vector((0, 0, z))))
bm.faces.new(f0); bm.faces.new(list(reversed(f1)))
for k in range(len(hexp)):
    l = (k + 1) % len(hexp)
    bm.faces.new((f0[k], f0[l], f1[l], f1[k]))
for k in range(7):   # kazınmış isim sıraları (ön yüzde ince kabartma çizgiler)
    z = 1.3 + k * 0.18
    for j in range(4):
        u = -0.65 + j * 0.42
        c = Vector((MX, MY, 0)) + side * u - fwd * (th / 2 + 0.005) + Vector((0, 0, z))
        G.obox(m_stone_l, c, side, Vector((0, 0, 1)), (0.3, 0.05, 0.01))
for s in (-1, 1):   # eğimli kanat blokları
    base = Vector((MX, MY, 0)) + side * s * 1.0
    pts = []
    for (du, dz, dv) in ((0.0, 0.12, -0.9), (0.0, 0.12, 0.9), (2.1, 0.12, -1.1), (2.1, 0.12, 1.1), (0.0, 0.75, -0.6), (0.0, 0.75, 0.6), (1.7, 0.45, -0.8), (1.7, 0.45, 0.8)):
        pts.append(base + side * s * du + fwd * dv + Vector((0, 0, dz)))
    G.hull(m_stone, pts, col=True)
for (dx, dy) in ((-3.3, 1.9), (3.3, 1.9)):   # köşelerde kısa taş babalar (kaynakta)
    p = R(dx, dy)
    G.cyl(m_stone_l, (p[0], p[1], 0.3), 0.25, 0.4, segs=10, col=True)

# ------------------------------------------------------------------ çeperde örtülü bank (gölgelik)
BX, BY = -11.0, 11.5
byaw = math.radians(-20)
fw = Vector((math.cos(byaw), math.sin(byaw), 0)); sd = Vector((-math.sin(byaw), math.cos(byaw), 0))
c0 = Vector((BX, BY, 0))
for du in (-2.0, 2.0):
    for dv in (-0.8, 0.8):
        p = c0 + sd * du + fw * dv
        G.cyl(m_wood_d, (p.x, p.y, (2.45 - 0.5) / 2), 0.1, 2.45 + 0.5, segs=8, col=True)
G.obox(m_wood, c0 + Vector((0, 0, 0.45)) - fw * 0.15, sd, fw, (4.6, 0.5, 0.08), col=True)        # oturak
G.obox(m_wood, c0 + Vector((0, 0, 0.45)) + fw * 0.35, sd, fw, (4.6, 0.5, 0.08), col=True)
for du in (-1.8, 0, 1.8):
    G.obox(m_wood_d, c0 + sd * du + Vector((0, 0, 0.22)), sd, fw, (0.1, 1.0, 0.44))
G.obox(m_wood, c0 + Vector((0, 0, 0.85)) + fw * 0.68, sd, Vector((0, 0, 1)), (4.6, 0.6, 0.06))   # sırtlık
for dv in (-0.8, 0.8):
    G.obox(m_wood_d, c0 + fw * dv + Vector((0, 0, 2.4)), sd, fw, (4.4, 0.16, 0.16))
# eğik tek yöne yağmur çatısı (arka yüksek)
rc = c0 + Vector((0, 0, 2.62))
G.obox(m_roof, rc, sd, (fw * math.cos(0.25) - Vector((0, 0, 1)) * math.sin(0.25)) * -1, (5.0, 2.4, 0.14), col=True)
for k in range(13):
    u = -2.3 + k * 0.38
    a = c0 + sd * u + fw * 1.15 + Vector((0, 0, 2.62 + 1.15 * math.tan(0.25) + 0.08))
    b = c0 + sd * u - fw * 1.15 + Vector((0, 0, 2.62 - 1.15 * math.tan(0.25) + 0.08))
    G._rib(m_rib, a, b, 0.1, 0.05)

# ------------------------------------------------------------------ orman kenarı: kütüklerin arkasında ağaç sırası + çalılar
TA = os.path.join(K.ROOT_DIR, "_tmp", "assets", "glb", "tree_broadleaf_a.glb")
TB = os.path.join(K.ROOT_DIR, "_tmp", "assets", "glb", "tree_broadleaf_b.glb")
for k, (x, y) in enumerate(((-21.0, 38.5), (-14.0, 40.5), (-7.5, 37.5), (-1.0, 40.0), (6.0, 38.0), (12.0, 40.5), (-22.5, 22.0), (-21.0, 6.5))):
    BK.import_tree(root, NAME, TA if k % 2 == 0 else TB, (x, y, 0.0), rot_z=rnd.uniform(0, 2 * math.pi), scale=rnd.uniform(0.9, 1.1))
for k in range(14):
    x = rnd.uniform(-23, 13); y = rnd.uniform(34.5, 43.5)
    for j in range(2):
        G.sphere(m_bush, (x + rnd.uniform(-0.7, 0.7), y + rnd.uniform(-0.7, 0.7), 0.4), rnd.uniform(0.6, 1.0), segs=8, rings=5, scale=(1, 1, 0.7))

# ------------------------------------------------------------------ akan dere dalgacıkları (1,5 m'lik desen akış yönünde kayar)
STEP = 1.5
fl = BK.pivot(root, "stream_flow", ((SX0 + SX1) / 2, 0.0, 0.0))
GF = BK.Geo(fl)
nrip = int((Y1 - 0.8 - STEP) / STEP)
for k in range(nrip):
    y = 0.2 + k * STEP
    for (dx, dy, w) in ((-1.1, 0.0, 1.4), (0.9, 0.55, 1.1), (-0.2, 1.05, 0.8)):   # her karoda aynı desen
        GF.box(m_foam, (dx, y + dy, -0.17), (w, 0.12, 0.02))
GF.flush()
BK.loop_move(NAME, [(fl, (0.0, STEP, 0.0))], seconds=3.0)
G.flush()
BK.bevel_big(root, 0.02)
BK.eval_tris(root)
_orig = K._scene_for_render
def _scene_low_ground(r):     # görüntü zemini z=0'da dere yatağını örtmesin: yalnız bu asset için 0,8 m aşağı
    out = _orig(r)
    import bpy
    g = bpy.data.objects.get("_scale_ground")
    if g:
        g.location.z = -0.8
    return out
K._scene_for_render = _scene_low_ground
K.finish(root, NAME)
BK.export_loop(root, NAME)
