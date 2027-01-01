"""Konoha Hokage Kulesi (yönetim yapısı).
Kaynak: refs/konoha/Academy.png + _sheet.jpg sol üst (gündüz cephe), refs/konoha/Hokage_Residence.png (gece, tepeden çatı).
Ölçülen: önde alçak turuncu idari kanat (eğik turuncu kiremit çatılar, küçük ikili pencereler, dipte kalın boru), arkada
kırmızı tambur: alt turuncu saçak → pencereli kırmızı gövde → büyük turuncu saçak (üstünde yatay beyaz boru) → üst kırmızı
tambur + beyaz silme + düz çatı (çatıda 火, küçük yuvarlak çatı köşkü), tepede dışa kıvrık beyaz boynuzlar; önde çerçeveli
yuvarlak 火 levhası. Solda beyaz sivri kule: pencereli beyaz kaide, mavi-yeşil saçak, kırmızı bantlı gri koni, tepede top.
Orijin = idari kanat ana kapısı önü zemin; giriş -Y.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import asset_kit as K
import big_kit as BK
from mathutils import Vector

K.reset()
root = K.root("konoha_hokage_tower")
G = BK.Geo(root)
m_wall = K.mat("M_plaster_orange", (0.86, 0.62, 0.38))
m_wall_d = K.mat("M_plaster_orange_dark", (0.70, 0.46, 0.27))
m_tile = K.mat("M_roof_tile_orange", (0.96, 0.64, 0.22))
m_rib = K.mat("M_roof_tile_orange_rib", (0.80, 0.46, 0.14))
m_red = K.mat("M_paint_red", (0.80, 0.24, 0.17))
m_red_d = K.mat("M_paint_red_dark", (0.58, 0.16, 0.12))
m_white = K.mat("M_trim_white", (0.92, 0.91, 0.88))
m_pipe = K.mat("M_metal_pipe", (0.66, 0.66, 0.68), rough=0.5, metal=0.3)
m_glass = K.mat("M_glass_dark", (0.16, 0.17, 0.20), rough=0.3)
m_teal = K.mat("M_roof_teal", (0.26, 0.58, 0.70))
m_teal_d = K.mat("M_roof_teal_rib", (0.17, 0.40, 0.52))
m_grey = K.mat("M_stone_grey", (0.80, 0.81, 0.83))
m_ink = K.mat("M_ink", (0.18, 0.08, 0.06))
m_sign = K.mat("M_sign_stone", (0.90, 0.88, 0.84))

# ------------------------------------------------------------------ ana tambur
CX, CY = 4.0, 31.0
# kaide tamburu (idari kanadın arkasından yükselir)
G.lathe(m_red, CX, CY, [(0, 0), (19.0, 0), (19.0, 7.4), (0, 7.4)], segs=56, col=True)
G.ring_band(m_white, CX, CY, 19.0, 0.0, 0.5, depth=0.2, segs=56)
for i in range(44):
    a = 2 * math.pi * i / 44
    if math.sin(a) < -0.55:   # önü kanat kapatıyor
        continue
    G.curved_window(m_glass, None, CX, CY, 19.0, a, 4.6, 0.6, 0.9)
    G.curved_window(m_glass, None, CX, CY, 19.0, a + 0.035, 4.6, 0.6, 0.9)
# alt saçak A
G.lathe(m_tile, CX, CY, [(16.4, 9.9), (21.2, 7.45), (21.2, 7.05), (16.4, 7.05)], segs=64, col=True)
G.skirt_ribs(m_rib, CX, CY, 16.9, 9.65, 21.2, 7.45, 150, w=0.16, h=0.09)
G.lathe(m_rib, CX, CY, [(21.0, 6.95), (21.35, 6.95), (21.35, 7.5), (21.0, 7.5)], segs=64)   # saçak alnı
# orta tambur B (pencereli)
G.lathe(m_red, CX, CY, [(0, 7.0), (17.0, 7.0), (17.0, 15.6), (0, 15.6)], segs=56, col=True)
G.ring_band(m_red_d, CX, CY, 17.0, 10.0, 10.3, depth=0.12, segs=56)
for i in range(36):
    a = 2 * math.pi * i / 36
    G.curved_window(m_glass, m_red_d, CX, CY, 17.0, a, 12.2, 0.55, 0.85, sill=False)
    if i % 3 == 0:
        G.curved_window(m_glass, m_red_d, CX, CY, 17.0, a + 0.05, 12.2, 0.55, 0.85, sill=False)
# dikey beyaz borular (tambur B)
for i in range(10):
    a = 2 * math.pi * (i + 0.3) / 10
    p = lambda z, r=17.18: (CX + r * math.cos(a), CY + r * math.sin(a), z)
    G.tube(m_white, [p(9.8), p(15.4)], 0.12, segs=8)
# levha (cephede tabela)
a = -math.pi / 2 + 0.28
ca, sa = math.cos(a), math.sin(a)
out = Vector((ca, sa, 0)); tang = Vector((-sa, ca, 0))
c = Vector((CX, CY, 0)) + out * 17.15
G.obox(m_sign, c + Vector((0, 0, 13.2)) + out * 0.1, tang, Vector((0, 0, 1)), (3.6, 1.3, 0.2))
G.obox(m_ink, c + Vector((0, 0, 13.2)) + out * 0.22, tang, Vector((0, 0, 1)), (3.2, 0.06, 0.05))
for k in range(4):
    G.obox(m_ink, c + Vector((0, 0, 13.2)) + out * 0.22 + tang * (-1.1 + k * 0.72), tang, Vector((0, 0, 1)), (0.42, 0.8, 0.06))
# büyük saçak B
G.lathe(m_tile, CX, CY, [(14.0, 20.2), (20.0, 15.35), (20.0, 14.95), (14.0, 14.95)], segs=72, col=True)
G.skirt_ribs(m_rib, CX, CY, 14.6, 19.75, 20.0, 15.35, 170, w=0.18, h=0.1)
G.lathe(m_rib, CX, CY, [(19.8, 14.85), (20.2, 14.85), (20.2, 15.45), (19.8, 15.45)], segs=72)
# saçak üstündeki yatay beyaz boru + dikmeler
ring = [(CX + 17.6 * math.cos(2 * math.pi * k / 48), CY + 17.6 * math.sin(2 * math.pi * k / 48), 17.45) for k in range(49)]
G.tube(m_white, ring, 0.16, segs=8)
for k in range(12):
    a = 2 * math.pi * (k + 0.5) / 12
    G.tube(m_pipe, [(CX + 17.6 * math.cos(a), CY + 17.6 * math.sin(a), 16.9), (CX + 17.6 * math.cos(a), CY + 17.6 * math.sin(a), 19.6)], 0.08, segs=6)
# üst tambur C + düz çatı + beyaz silme
G.lathe(m_red, CX, CY, [(0, 19.5), (14.5, 19.5), (14.5, 23.2), (0, 23.2)], segs=64, col=True)
G.lathe(m_white, CX, CY, [(13.8, 23.1), (14.95, 23.1), (14.95, 23.85), (13.8, 23.85)], segs=64, col=True)
G.ring_band(m_white, CX, CY, 14.5, 19.5, 19.8, depth=0.15, segs=64)
for i in range(16):   # havalandırma menfezleri
    a = 2 * math.pi * (i + 0.5) / 16
    G.curved_window(m_red_d, None, CX, CY, 14.5, a, 21.6, 1.0, 0.35)
# düz gri beton çatı (çatı yazısı kaldırıldı: kimlik ön cephedeki yuvarlak 火 levhasında)
up = (0, 0, 1)
G.lathe(m_grey, CX, CY, [(0, 23.2), (13.85, 23.2), (13.85, 23.32), (0, 23.32)], segs=64, col=True)   # gri beton çatı
# çatı köşkü (gece görüntüsü)
G.cyl(m_grey, (CX + 5.5, CY + 6.5, 24.0), 1.2, 1.6, segs=16, col=True)
G.lathe(m_rib, CX + 5.5, CY + 6.5, [(0, 24.8), (1.5, 24.8), (1.2, 25.3), (0.4, 25.6), (0, 25.65)], segs=16, col=True)
G.curved_window(m_glass, None, CX + 5.5, CY + 6.5, 1.2, -math.pi / 2, 24.1, 0.35, 0.6)
# boynuzlar: tepe silmesinden yükselip dışa kıvrılan beyaz dişler
for i in range(8):
    a = 2 * math.pi * (i + 0.5) / 8
    ca, sa = math.cos(a), math.sin(a)
    prof = [(14.2, 23.6), (14.0, 25.0), (14.15, 26.4), (14.7, 27.6), (15.5, 28.6), (16.2, 29.2)]
    pts = [(CX + r * ca, CY + r * sa, z) for r, z in prof]
    G.tube(m_white, pts, [0.95, 0.8, 0.62, 0.45, 0.26, 0.05], segs=10, col=True)
# yuvarlak 火 levhası (büyük saçağın önünde, hafif sola)
a = -math.pi / 2 - 0.32
out = Vector((math.cos(a), math.sin(a), 0)); tang = Vector((-math.sin(a), math.cos(a), 0))
dc = Vector((CX, CY, 0)) + out * 18.4 + Vector((0, 0, 21.3))
tilt = out * math.cos(math.radians(10)) + Vector((0, 0, 1)) * math.sin(math.radians(10))
upv = Vector((0, 0, 1)) * math.cos(math.radians(10)) - out * math.sin(math.radians(10))
# disk: tang/upv düzleminde
import bmesh
def disc(m, c, r, th, n=32):
    pts = []
    for k in range(n):
        t = 2 * math.pi * k / n
        pts.append(c + tang * (r * math.cos(t)) + upv * (r * math.sin(t)))
    bm = G._bm(m, True)
    f0 = [bm.verts.new(p - tilt * th / 2) for p in pts]
    f1 = [bm.verts.new(p + tilt * th / 2) for p in pts]
    bm.faces.new(list(reversed(f1))); bm.faces.new(f0)
    for k in range(n):
        l = (k + 1) % n
        bm.faces.new((f0[k], f0[l], f1[l], f1[k]))
disc(m_red, dc, 4.3, 0.6)
rp = [dc + tang * (4.35 * math.cos(2 * math.pi * k / 48)) + upv * (4.35 * math.sin(2 * math.pi * k / 48)) + tilt * 0.15 for k in range(49)]
G.tube(m_white, rp, 0.34, segs=10)
for p0, p1, w in [((-1.25, 0.55), (-0.8, -0.15), 0.28), ((1.25, 0.55), (0.85, -0.12), 0.28),
                  ((0.05, 1.55), (0.0, 0.2), 0.32), ((0.0, 0.2), (-1.45, -1.45), 0.3), ((0.05, -0.15), (1.45, -1.45), 0.3)]:
    G.stroke(m_ink, dc + tilt * 0.3, tang * 1.68, upv * 1.68, tilt, p0, p1, w * 1.68, 0.14)
# levha ayağı (saçağa basar)
for sg in (-1, 1):   # arkadan üst tambura bağlanan iki taşıyıcı kiriş
    G.seg_box(m_pipe, dc - tilt * 0.3 + tang * sg * 1.6 + upv * 0.8, Vector((CX, CY, 0)) + out * 14.4 + tang * sg * 1.6 + Vector((0, 0, 21.8)), 0.35, 0.35, col=True)

# ------------------------------------------------------------------ beyaz sivri kule (solda)
TX, TY = -22.0, 33.0
G.lathe(m_white, TX, TY, [(0, 0), (6.2, 0), (6.2, 7.6), (0, 7.6)], segs=40, col=True)
for zz in (2.4, 4.2, 6.0):
    G.ring_band(m_grey, TX, TY, 6.2, zz - 0.62, zz - 0.5, depth=0.12, segs=40)
    for i in range(30):
        a = 2 * math.pi * i / 30
        if zz < 3 and abs(a - 1.5 * math.pi) < 0.35:
            continue   # kapı yeri
        G.curved_window(m_glass, None, TX, TY, 6.2, a, zz, 0.55, 0.7)
# kule kapısı (öne bakar) + üstünde küçük saçak
G.curved_window(m_glass, m_wall_d, TX, TY, 6.2, -math.pi / 2, 1.3, 1.6, 2.6, sill=False)
G.box(m_teal, (TX, TY - 6.75, 2.85), (2.4, 1.1, 0.15), col=True)
G.lathe(m_teal, TX, TY, [(4.2, 11.4), (7.8, 7.75), (7.8, 7.45), (4.2, 7.45)], segs=48, col=True)
G.skirt_ribs(m_teal_d, TX, TY, 4.6, 11.0, 7.8, 7.75, 64, w=0.16, h=0.09)
G.lathe(m_white, TX, TY, [(7.6, 7.35), (7.95, 7.35), (7.95, 7.8), (7.6, 7.8)], segs=48)
tprof = [(0, 11.2), (4.4, 11.2), (3.9, 13.6), (3.3, 16.4), (2.6, 19.2), (1.9, 21.8), (1.3, 23.6), (0, 23.6)]
G.lathe(m_grey, TX, TY, tprof, segs=32, col=True)
def tower_r(z):
    for (r0, z0), (r1, z1) in zip(tprof[1:-1], tprof[2:-1]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return 1.3
for zb in (13.9, 16.8, 19.7, 22.3):
    r0 = tower_r(zb); r1 = tower_r(zb + 0.6)
    G.lathe(m_red, TX, TY, [(r0 - 0.1, zb), (r0 + 0.18, zb), (r1 + 0.18, zb + 0.6), (r1 - 0.1, zb + 0.6)], segs=32)
for zw in (15.2, 18.1):
    for i in range(10):
        a = 2 * math.pi * i / 10
        G.curved_window(m_glass, None, TX, TY, tower_r(zw) - 0.02, a, zw, 0.35, 0.55)
G.cyl(m_grey, (TX, TY, 24.0), 0.9, 0.9, segs=16)
G.sphere(m_grey, (TX, TY, 25.4), 1.45, segs=20, rings=12, col=True)

# ------------------------------------------------------------------ önde alçak idari kanat
YF, YB = 1.0, 13.2   # ön / arka duvar (arka duvar tamburun içine girer: kanat tambura bağlı)
segs_ = [(-26.0, -12.0, 5.0), (-12.0, 4.5, 5.7), (4.5, 18.5, 5.2), (18.5, 30.0, 5.9)]
for i, (x0, x1, h) in enumerate(segs_):
    G.box(m_wall, ((x0 + x1) / 2, (YF + YB) / 2, h / 2), (x1 - x0, YB - YF, h), col=True)
    G.box(m_wall_d, ((x0 + x1) / 2, YF - 0.06, 0.35), (x1 - x0, 0.14, 0.7))            # dip pervazı
    G.box(m_wall_d, ((x0 + x1) / 2, YF - 0.05, h - 0.2), (x1 - x0, 0.12, 0.3))          # üst silme
    G.roof(m_tile, m_rib, (x0 + x1) / 2, (YF + YB) / 2, h, x1 - x0, YB - YF, 1.7, ov=0.7, kind='shed',
           shed_dir='-Y', rib=0.55, rib_w=0.16, rib_h=0.09)
    # panel derzleri + ikili küçük pencereler
    n = int((x1 - x0) / 3.2)
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / max(n, 1)
        G.box(m_wall_d, (x, YF - 0.04, h / 2), (0.08, 0.1, h - 0.6))
    for k in range(n):
        xc = x0 + (x1 - x0) * (k + 0.5) / n
        if abs(xc) < 2.6 or (8.5 < xc < 13.5):
            continue
        for dx in (-0.45, 0.45):
            G.flat_window(m_glass, None, (xc + dx, YF, h - 1.6), 0.45, 0.6, '-Y')
    # yan / arka yüzde pencereler
    for k in range(n):
        xc = x0 + (x1 - x0) * (k + 0.5) / n
        G.flat_window(m_glass, None, (xc, YB, h - 1.6), 0.5, 0.6, '+Y', sill=False)
for x, f in ((-26.0, '-X'), (30.0, '+X')):
    for yy in (3.5, 6.3, 9.1):
        G.flat_window(m_glass, None, (x, yy, 3.4), 0.5, 0.6, f, sill=False)
# sol alçak kanat + dış merdiven (çatıya çıkış)
G.box(m_wall, (-28.5, 7.3, 1.75), (5.0, 8.6, 3.5), col=True)
G.roof(m_tile, m_rib, -28.5, 7.3, 3.5, 5.0, 8.6, 0.9, ov=0.5, kind='shed', shed_dir='-Y', rib=0.55, rib_w=0.16, rib_h=0.09)
R_, T_ = 0.175, 0.3
n = int(3.5 / R_)
for i in range(n):
    G.box(m_wall_d, (-31.75, 1.5 + T_ * (i + 0.5), R_ * (i + 1) / 2), (1.5, T_, R_ * (i + 1)), col=False)
G.xprism(m_wall, [(1.5, 0), (1.5, 0.9), (1.5 + n * T_, 3.5 + 0.9), (1.5 + n * T_, 0)], -32.6, -32.45, col=True)  # yanak
K.ramp_col(root, "stair_ramp", -32.5, -31.0, 1.5, 1.5 + n * T_, 0.0, 3.5)
G.box(m_wall_d, (-31.75, 1.5 + n * T_ + 0.6, 3.5 / 2), (1.5, 1.2, 3.5), col=True)   # sahanlık
# ana kapı: girintili koyu kapı + çerçeve + sundurma + taş levha
G.box(m_glass, (0.0, YF + 0.02, 1.45), (3.0, 0.1, 2.9))
G.box(m_wall_d, (0.0, YF - 0.12, 3.05), (3.7, 0.3, 0.3))
for dx in (-1.7, 1.7):
    G.box(m_wall_d, (dx, YF - 0.12, 1.5), (0.3, 0.3, 3.0))
G.box(m_wall_d, (0.0, YF + 0.0, 1.45), (0.08, 0.14, 2.9))
G.roof(m_tile, m_rib, 0.0, YF - 1.1, 3.6, 5.0, 2.2, 0.6, ov=0.3, kind='shed', shed_dir='-Y', rib=0.5, rib_w=0.14, rib_h=0.08)
for dx in (-2.3, 2.3):
    G.cyl(m_wall_d, (dx, YF - 2.0, 1.75), 0.14, 3.5, segs=8, col=True)
G.box(m_sign, (10.8, YF - 0.15, 2.9), (4.2, 0.3, 3.2))
G.box(m_wall_d, (10.8, YF - 0.33, 2.9), (3.8, 0.08, 2.8))
G.box(m_sign, (10.8, YF - 0.36, 2.9), (3.5, 0.08, 2.5))
for k, (dx, dz) in enumerate([(-0.9, 0.7), (0.0, 0.7), (0.9, 0.7), (-0.9, -0.5), (0.0, -0.5), (0.9, -0.5)]):
    G.box(m_ink, (10.8 + dx, YF - 0.42, 2.9 + dz), (0.55, 0.05, 0.75))
# dipte kalın boru (kaynakta cephe boyunca uzanır) + dikey inişler
G.tube(m_pipe, [(-26.0, YF - 0.45, 0.55), (-3.0, YF - 0.45, 0.55)], 0.32, segs=10)
G.tube(m_pipe, [(3.0, YF - 0.45, 0.55), (30.0, YF - 0.45, 0.55)], 0.32, segs=10)
for x in (-20.0, -9.0, 7.0, 16.0, 24.0):
    G.tube(m_pipe, [(x, YF - 0.2, 4.4), (x, YF - 0.2, 0.8)], 0.1, segs=6)
    G.tube(m_pipe, [(x - 2.4, YF - 0.2, 2.6), (x, YF - 0.2, 2.6)], 0.08, segs=6)

G.flush()
BK.bevel_big(root, 0.04)
BK.eval_tris(root)
K.finish(root, "konoha_hokage_tower")
