"""Hyūga konağı (Konoha).
Kaynak: ayrıntılı dış çekim bulunamadı (naruto.fandom'da yalnız iç / karakter kareleri). Görevdeki tarif uygulandı:
içe dönük bahçe etrafında iki alçak kanat (+ arkada bağlayan ana salon), beyaz çevre duvarı (kiremit başlıklı),
taş bahçe, ön kapı. Biçim dili Konoha'daki geleneksel yapılardan (Naka Tapınağı / Uchiha mahallesi): koyu ahşap
dikme, beyaz sıva, kâğıt shoji, koyu kiremit kırma çatı, bahçeye bakan engawa (ahşap veranda).
Orijin = ön kapı önü zemin; giriş -Y. Kapıdaki iki kâğıt fener (chōchin) salınır, ışığı emissive.
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import asset_kit as K
import big_kit as BK
from mathutils import Vector

NAME = "konoha_hyuga_compound"
K.reset()
root = K.root(NAME)
G = BK.Geo(root)
m_wall = K.mat("M_plaster_white", (0.94, 0.93, 0.90))
m_wood = K.mat("M_wood_dark", (0.36, 0.26, 0.19))
m_wood_l = K.mat("M_wood_deck", (0.58, 0.45, 0.32))
m_roof = K.mat("M_roof_tile_dark", (0.36, 0.38, 0.43))
m_rib = K.mat("M_roof_tile_dark_rib", (0.26, 0.28, 0.32))
m_shoji = K.mat("M_shoji_paper", (0.95, 0.93, 0.85))
m_stone = K.mat("M_stone", (0.66, 0.66, 0.63))
m_stone_d = K.mat("M_stone_dark", (0.50, 0.50, 0.48))
m_gravel = K.mat("M_gravel_light", (0.84, 0.82, 0.76))
m_gravel_r = K.mat("M_gravel_rake", (0.76, 0.74, 0.68))
m_rock = K.mat("M_rock", (0.52, 0.51, 0.48))
m_moss = K.mat("M_moss", (0.36, 0.50, 0.26))
m_water = K.mat("M_water_pond", (0.24, 0.40, 0.46), rough=0.15)
m_pine = K.mat("M_leaf_pine", (0.20, 0.38, 0.22))
m_bark = K.mat("M_bark", (0.36, 0.26, 0.18))
m_lamp = K.mat("M_lantern_paper", (0.95, 0.88, 0.70), emit=(1.0, 0.80, 0.45))
m_lamp_r = K.mat("M_lantern_red", (0.78, 0.20, 0.16))
rnd = random.Random(7)

W0, W1, D0, D1 = -44.0, 44.0, 0.0, 72.0
WH = 2.7
# ------------------------------------------------------------------ çevre duvarı (taş kaide + beyaz sıva + kiremit başlık)
def wall_run(p0, p1):
    p0 = Vector((p0[0], p0[1], 0.0)); p1 = Vector((p1[0], p1[1], 0.0))
    d = p1 - p0; L = d.length; t = d.normalized(); n = Vector((-t.y, t.x, 0))
    c = (p0 + p1) / 2
    G.obox(m_stone_d, c + Vector((0, 0, 0.4)), t, n, (L, 0.75, 0.8), col=True)
    G.obox(m_wall, c + Vector((0, 0, 0.8 + (WH - 0.8) / 2)), t, n, (L, 0.6, WH - 0.8), col=True)
    G.obox(m_wood, c + Vector((0, 0, WH - 0.1)), t, n, (L, 0.66, 0.15))
    zc = WH + 0.05
    G.hull(m_roof, [p0 + n * s * 0.75 + Vector((0, 0, zc)) for s in (-1, 1)] + [p1 + n * s * 0.75 + Vector((0, 0, zc)) for s in (-1, 1)] +
           [p0 + n * s * 0.75 + Vector((0, 0, zc + 0.12)) for s in (-1, 1)] + [p1 + n * s * 0.75 + Vector((0, 0, zc + 0.12)) for s in (-1, 1)] +
           [p0 + Vector((0, 0, zc + 0.55)), p1 + Vector((0, 0, zc + 0.55))], col=True)
    G.obox(m_rib, c + Vector((0, 0, zc + 0.6)), t, n, (L + 0.2, 0.3, 0.2))
    nseg = int(L / 2.0)
    for k in range(nseg):   # başlıkta kiremit sırası (iki yüz)
        u = -L / 2 + (k + 0.5) * L / nseg
        for s in (-1, 1):
            a = c + t * u + Vector((0, 0, zc + 0.5)); b = c + t * u + n * s * 0.75 + Vector((0, 0, zc + 0.12))
            G._rib(m_rib, a, b, 0.1, 0.05)
    for k in range(int(L / 6)):   # sıva panel dikmeleri
        u = -L / 2 + (k + 0.5) * L / int(L / 6)
        for s in (-1, 1):
            G.obox(m_wood, c + t * u + n * s * 0.31 + Vector((0, 0, 0.8 + (WH - 0.8) / 2)), t, n, (0.18, 0.06, WH - 0.8))
GATE_W = 4.6
wall_run((W0, D0), (-GATE_W / 2 - 0.6, D0))
wall_run((GATE_W / 2 + 0.6, D0), (W1, D0))
wall_run((W1, D0), (W1, D1))
wall_run((W1, D1), (W0, D1))
wall_run((W0, D1), (W0, D0))

# ------------------------------------------------------------------ ön kapı (yakuimon tarzı: dört dikme, kırma çatı, açık ağır kanatlar)
for dx in (-GATE_W / 2 - 0.3, GATE_W / 2 + 0.3):
    for dy in (-0.7, 0.9):
        G.box(m_wood, (dx, D0 + dy, 2.2), (0.42, 0.42, 4.4), col=True)
G.box(m_wood, (0, D0 - 0.7, 4.1), (GATE_W + 1.4, 0.4, 0.5))
G.box(m_wood, (0, D0 + 0.9, 4.1), (GATE_W + 1.4, 0.4, 0.5))
G.box(m_wood, (0, D0 + 0.1, 4.45), (GATE_W + 1.2, 2.0, 0.25))
G.roof(m_roof, m_rib, 0, D0 + 0.1, 4.6, GATE_W + 1.4, 2.0, 1.8, ov=1.1, kind='hip', hip_frac=0.7, rib=0.35, rib_w=0.11, rib_h=0.06, ridge_m=m_rib)
for s in (-1, 1):   # açık kapı kanatları (içe dönük)
    G.box(m_wood, (s * (GATE_W / 2 - 0.05), D0 + 1.9, 1.9), (0.14, 2.1, 3.6), col=True)
    for k in range(4):
        G.box(m_rib, (s * (GATE_W / 2 - 0.14), D0 + 1.9, 0.6 + k * 0.95), (0.06, 2.1, 0.1))
G.box(m_stone, (0, D0 + 0.1, 0.06), (GATE_W, 2.4, 0.12))   # eşik taşı
G.box(m_wood, (0, D0 + 0.1, 0.12), (GATE_W, 0.25, 0.24))

# ------------------------------------------------------------------ yapılar (yükseltilmiş taban + shoji + engawa + kırma çatı)
FL = 0.7   # taban yüksekliği
def building(x0, x1, y0, y1, h, rise, axis, face, ov=1.6, engawa=1.4):
    """face: bahçeye bakan yüz ('+X','-X','+Y','-Y') — engawa + shoji o yüzde, diğer yüzler sıva + küçük pencere."""
    G.box(m_stone_d, ((x0 + x1) / 2, (y0 + y1) / 2, FL / 2), (x1 - x0 + 0.3, y1 - y0 + 0.3, FL), col=True)
    G.box(m_wall, ((x0 + x1) / 2, (y0 + y1) / 2, FL + h / 2), (x1 - x0, y1 - y0, h), col=True)
    G.box(m_wood, ((x0 + x1) / 2, (y0 + y1) / 2, FL + h - 0.15), (x1 - x0 + 0.1, y1 - y0 + 0.1, 0.3))
    G.box(m_wood, ((x0 + x1) / 2, (y0 + y1) / 2, FL + 0.1), (x1 - x0 + 0.1, y1 - y0 + 0.1, 0.2))
    # dikmeler her yüzde
    for side in ('-X', '+X', '-Y', '+Y'):
        if side in ('-X', '+X'):
            L0, L1 = y0, y1; fx = x0 if side == '-X' else x1
        else:
            L0, L1 = x0, x1; fx = y0 if side == '-Y' else y1
        nb = max(1, int(round((L1 - L0) / 1.8)))
        bw = (L1 - L0) / nb
        sg = -1 if side[0] == '-' else 1
        def P(u, z, d=0.0):
            return (fx + sg * d, u, z) if side in ('-X', '+X') else (u, fx + sg * d, z)
        def S(a, b, c):
            return (b, a, c) if side in ('-X', '+X') else (a, b, c)
        for k in range(nb + 1):
            G.box(m_wood, P(L0 + k * bw, FL + h / 2, 0.08), S(0.2, 0.18, h))
        if side == face:
            # shoji: her bölmede kâğıt + ızgara
            for k in range(nb):
                u = L0 + (k + 0.5) * bw
                G.box(m_shoji, P(u, FL + 0.2 + (h - 0.7) / 2, 0.03), S(bw - 0.2, 0.06, h - 0.7))
                for j in range(1, 4):
                    G.box(m_wood, P(u - bw / 2 + j * bw / 4, FL + 0.2 + (h - 0.7) / 2, 0.07), S(0.04, 0.04, h - 0.7))
                for j in range(1, 4):
                    G.box(m_wood, P(u, FL + 0.2 + j * (h - 0.7) / 4, 0.07), S(bw - 0.2, 0.04, 0.04))
            # engawa güvertesi + saçak dikmeleri + basamak taşları
            G.box(m_wood_l, P((L0 + L1) / 2, FL - 0.05, engawa / 2), S(L1 - L0, engawa, 0.14), col=True)
            for k in range(int((L1 - L0) / 0.9)):
                G.box(m_wood, P(L0 + 0.45 + k * 0.9, FL + 0.025, engawa / 2), S(0.03, engawa, 0.02))
            for k in range(0, nb + 1, 2):
                G.box(m_wood, P(L0 + k * bw, FL + h / 2, engawa - 0.1), S(0.18, 0.18, h + 0.1), col=True)
            G.box(m_wood, P((L0 + L1) / 2, FL + h - 0.1, engawa - 0.1), S(L1 - L0, 0.2, 0.25))
            for k in range(1, nb, 4):
                G.box(m_stone, P(L0 + k * bw, 0.22, engawa + 0.5), S(1.0, 0.6, 0.44), col=True)   # kutsunugi-ishi
        else:
            for k in range(1, nb, 3):   # küçük kafesli pencereler
                u = L0 + (k + 0.5) * bw
                G.box(m_wood, P(u, FL + h * 0.6, 0.02), S(1.0, 0.06, 0.8))
                for j in range(5):
                    G.box(m_rib, P(u - 0.4 + j * 0.2, FL + h * 0.6, 0.07), S(0.05, 0.05, 0.8))
    G.roof(m_roof, m_rib, (x0 + x1) / 2, (y0 + y1) / 2, FL + h, x1 - x0, y1 - y0, rise, ov=ov + (engawa if False else 0),
           kind='hip', axis=axis, hip_frac=0.8, rib=0.75, rib_w=0.16, rib_h=0.07, thick=0.35, ridge_m=m_rib)

# iki alçak kanat (bahçeye bakar) + arkada ana salon
building(-38.0, -24.0, 10.0, 50.0, 3.4, 3.9, 'Y', '+X', ov=1.9)
building(24.0, 38.0, 10.0, 50.0, 3.4, 3.9, 'Y', '-X', ov=1.9)
building(-30.0, 30.0, 52.0, 66.0, 4.4, 6.2, 'X', '-Y', ov=2.0)
# kanatları salona bağlayan örtülü geçitler
for s in (-1, 1):
    G.box(m_wood_l, (s * 27.0, 51.0, FL - 0.05), (5.0, 2.4, 0.14), col=True)
    for dx in (-2.0, 2.0):
        for dy in (-1.0, 1.0):
            G.box(m_wood, (s * 27.0 + dx, 51.0 + dy, FL + 1.5), (0.16, 0.16, 3.0))
    G.roof(m_roof, m_rib, s * 27.0, 51.0, FL + 3.0, 5.0, 2.2, 0.9, ov=0.5, kind='gable', axis='X', rib=0.4, rib_w=0.1, rib_h=0.05, ridge_m=m_rib)

# ------------------------------------------------------------------ taş bahçe (tırmıklı çakıl, kaya kümeleri, havuz, basamak taşları, çam)
GX0, GX1, GY0, GY1 = -21.0, 21.0, 8.0, 49.0
G.box(m_gravel, ((GX0 + GX1) / 2, (GY0 + GY1) / 2, 0.05), (GX1 - GX0, GY1 - GY0, 0.1), col=True)
for k in range(int((GY1 - GY0) / 0.5)):   # tırmık çizgileri (X yönünde)
    y = GY0 + 0.25 + k * 0.5
    G.box(m_gravel_r, ((GX0 + GX1) / 2, y, 0.11), (GX1 - GX0 - 0.4, 0.09, 0.04))
G.box(m_stone_d, ((GX0 + GX1) / 2, GY0 - 0.15, 0.12), (GX1 - GX0 + 0.3, 0.3, 0.24))   # çakıl kenar taşı
G.box(m_stone_d, ((GX0 + GX1) / 2, GY1 + 0.15, 0.12), (GX1 - GX0 + 0.3, 0.3, 0.24))
# kapıdan salona yürüyüş: kare taş levhalar
for k in range(int((52.0 - 1.4) / 1.6)):
    y = 1.8 + k * 1.6
    G.box(m_stone, (0, y, 0.14), (2.2, 1.35, 0.18), col=True)
# kaya kümeleri (yosun etekli)
def rock(c, s):
    pts = []
    for i in range(14):
        a = rnd.uniform(0, 2 * math.pi); e = rnd.uniform(-0.2, 1.0)
        pts.append((c[0] + s * math.cos(a) * math.cos(e) * rnd.uniform(0.8, 1.2), c[1] + s * 0.8 * math.sin(a) * math.cos(e) * rnd.uniform(0.8, 1.2), max(0.0, s * 0.9 * math.sin(e))))
    G.hull(m_rock, pts, col=True)
    G.cyl(m_moss, (c[0], c[1], 0.12), s * 1.25, 0.08, segs=12, smooth=False)
for grp in (((-13.0, 18.0), (1.5, 0.9, 0.7)), ((11.0, 30.0), (1.8, 1.0, 0.6)), ((-9.0, 40.0), (1.2, 0.8)), ((14.0, 14.0), (1.0, 0.6))):
    (cx, cy), sizes = grp
    for j, s in enumerate(sizes):
        rock((cx + j * 1.6 * (1 if j % 2 else -1) * 0.8, cy + j * 0.9), s)
# havuz (sığ, kaya kenarlı) + taş köprü
PX, PY = -10.0, 30.0
G.lathe(m_stone_d, PX, PY, [(0, 0.0), (6.0, 0.0), (6.0, 0.25), (0, 0.25)], segs=28, col=True)
G.lathe(m_water, PX, PY, [(0, 0.2), (5.3, 0.2), (5.3, 0.27), (0, 0.27)], segs=28)
for i in range(16):
    a = 2 * math.pi * i / 16
    G.hull(m_rock, [(PX + 5.7 * math.cos(a) + rnd.uniform(-0.35, 0.35), PY + 5.7 * math.sin(a) + rnd.uniform(-0.35, 0.35), rnd.uniform(0.0, 0.55)) for _ in range(8)] +
           [(PX + 5.7 * math.cos(a), PY + 5.7 * math.sin(a), 0.0)])
G.xprism(m_stone, [(-0.5, 0.28), (0.0, 0.62), (0.5, 0.28)], PX - 6.6, PX + 6.6, col=False)
G.box(m_stone, (PX, PY, 0.5), (13.0, 1.2, 0.16), col=True)
# çamlar (budanmış, katlı yaprak kümeleri)
for (tx, ty, h) in ((16.0, 42.0, 6.5), (-17.0, 12.0, 5.5), (5.0, 22.0, 4.8)):
    G.tube(m_bark, [(tx, ty, 0), (tx + 0.4, ty, h * 0.4), (tx - 0.3, ty + 0.3, h * 0.75), (tx, ty, h)], [0.35, 0.28, 0.2, 0.12], segs=8, col=True)
    for j, (dx, dy, z, r) in enumerate(((1.6, 0.4, h * 0.45, 1.6), (-1.4, 0.6, h * 0.65, 1.4), (0.3, -0.2, h * 0.95, 1.3), (0.8, 1.2, h * 0.8, 1.0))):
        G.tube(m_bark, [(tx, ty, z), (tx + dx * 0.8, ty + dy * 0.8, z + 0.2)], [0.12, 0.07], segs=5)
        G.sphere(m_pine, (tx + dx, ty + dy, z + 0.3), r, segs=10, rings=6, scale=(1.0, 1.0, 0.45))
# taş fenerler (bahçe)
for (lx, ly) in ((4.0, 36.0), (-4.0, 46.0)):
    G.box(m_stone, (lx, ly, 0.2), (0.9, 0.9, 0.4), col=True)
    G.cyl(m_stone, (lx, ly, 0.95), 0.16, 1.1, segs=8, col=True)
    G.box(m_stone_d, (lx, ly, 1.75), (0.55, 0.55, 0.5))
    G.hull(m_stone, [(lx + a * 0.6, ly + b * 0.6, 2.0) for a in (-1, 1) for b in (-1, 1)] + [(lx, ly, 2.4)])

# ------------------------------------------------------------------ salınan kâğıt fenerler (kapı saçağı altında)
items = []
for k, sx in enumerate((-1.6, 1.6)):
    p = BK.pivot(root, "chochin_%d" % k, (sx, D0 - 1.1, 4.25))
    GL = BK.Geo(p)
    GL.cyl(m_rib, (0, 0, -0.15), 0.02, 0.3, segs=5)
    GL.cyl(m_lamp_r, (0, 0, -0.34), 0.2, 0.08, segs=12)
    GL.lathe(m_lamp, 0, 0, [(0, -0.38)] + [(0.34 * math.sin(math.radians(a)), -0.38 - 0.42 * (1 - math.cos(math.radians(a)))) for a in range(15, 180, 15)] + [(0, -1.22)], segs=14)
    for j in range(5):   # kâğıt fenerin halka kaburgaları
        a = math.radians(30 + j * 30)
        GL.lathe(m_lamp_r, 0, 0, [(0.34 * math.sin(a) - 0.01, -0.38 - 0.42 * (1 - math.cos(a)) - 0.015), (0.34 * math.sin(a) + 0.015, -0.38 - 0.42 * (1 - math.cos(a)) - 0.015),
                                  (0.34 * math.sin(a) + 0.015, -0.38 - 0.42 * (1 - math.cos(a)) + 0.015), (0.34 * math.sin(a) - 0.01, -0.38 - 0.42 * (1 - math.cos(a)) + 0.015)], segs=14)
    GL.cyl(m_lamp_r, (0, 0, -1.24), 0.18, 0.08, segs=12)
    GL.cyl(m_lamp_r, (0, 0, -1.36), 0.03, 0.18, segs=5)
    GL.flush()
    items.append((p, 'X', 5.0, 1, 0.37 * k))
G.flush()
BK.loop_anim(NAME, items, seconds=3.0)
BK.bevel_big(root, 0.03)
BK.eval_tris(root)
K.finish(root, NAME)
BK.export_loop(root, NAME)
