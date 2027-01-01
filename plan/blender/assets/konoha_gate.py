"""Konoha A-Un ana kapısı (dev köy kapısı).
Kaynak: refs/konoha_kat/Naruto_at_Konoha_Gate.png (yakın plan: dikey tahtalı yeşil kanat, koyu yeşil yatay kuşaklar,
kırmızı boyalı büyük simge), refs/konoha_kat/konoha_wall_Zero_Hour.png (köy suru: yüksek kızıl-krem sıva, koyu dikey
derzler, üstte korkuluk), ana oturum incelemesi: açıklık ~8 m, yükseklik ~12-14 m; her kanatta kalın kırmızı daire içinde
阿 / 吽 yerine kalın kabartma şerit simge; kanatların üstünde kırmızı yatay kiriş ve üstünde 火 + あうん levha bloğu;
iki yandan sur devam eder; önde geniş taş meydan; yanda nöbetçi kulübesi (masa + çatı). Tam boy kapı görüntüsü fandom'da
bulunamadı (yalnız yakın plan), oranlar bu tariften.
Kanatlar dikmelere menteşeyle bağlı, içe (+Y) açık; kulübe perdeleri (noren) salınır.
Orijin = kapı açıklığının önü, ortada, zemin; giriş -Y (köye girerken +Y yönüne yürünür).
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import asset_kit as K
import big_kit as BK
from mathutils import Vector

NAME = "konoha_gate"
K.reset()
root = K.root(NAME)
G = BK.Geo(root)
m_green = K.mat("M_paint_green_gate", (0.27, 0.52, 0.36))
m_green_d = K.mat("M_paint_green_gate_dark", (0.18, 0.38, 0.26))
m_red = K.mat("M_paint_red", (0.74, 0.18, 0.17))
m_red_d = K.mat("M_paint_red_dark", (0.52, 0.12, 0.12))
m_wall = K.mat("M_plaster_cream", (0.92, 0.86, 0.72))
m_beam = K.mat("M_wood_dark", (0.36, 0.26, 0.19))
m_metal = K.mat("M_metal_dark", (0.28, 0.28, 0.30), rough=0.5, metal=0.6)
m_stone = K.mat("M_stone", (0.62, 0.61, 0.57))
m_stone_d = K.mat("M_stone_dark", (0.50, 0.49, 0.46))
m_roof = K.mat("M_roof_tile_dark", (0.36, 0.38, 0.43))
m_rib = K.mat("M_roof_tile_dark_rib", (0.26, 0.28, 0.32))
m_wood = K.mat("M_wood", (0.52, 0.38, 0.25))
m_sign = K.mat("M_sign_cream", (0.93, 0.90, 0.80))
m_ink = K.mat("M_ink", (0.15, 0.10, 0.10))
m_cloth = K.mat("M_cloth_navy", (0.20, 0.25, 0.42))
m_paper = K.mat("M_paper", (0.96, 0.95, 0.92))

OPEN = 8.0
PW, PD = 2.6, 3.0       # dikme genişliği / derinliği (surla aynı kalınlıkta kütle)
PX = OPEN / 2 + PW / 2
DH = 12.5               # kanat yüksekliği
GY = 1.5                # kapı düzlemi (sur ortası)
WT = 2.4                # sur kalınlığı
WH = 11.9               # sur yüksekliği
# ------------------------------------------------------------------ iki büyük dikme (sur kütlesi) + koyu kirişler
for s in (-1, 1):
    G.box(m_stone_d, (s * PX, GY, 0.6), (PW + 0.4, PD + 0.4, 1.2), col=True)
    G.box(m_wall, (s * PX, GY, 7.05), (PW, PD, 14.1), col=True)
    for dx in (-PW / 2 + 0.2, PW / 2 - 0.2):
        for sy in (-1, 1):
            G.box(m_beam, (s * PX + dx, GY + sy * (PD / 2 + 0.03), 7.5), (0.35, 0.1, 12.4))
    for sy in (-1, 1):
        G.box(m_beam, (s * PX, GY + sy * (PD / 2 + 0.04), 1.4), (PW, 0.1, 0.3))
# ------------------------------------------------------------------ kırmızı yatay kiriş + üstte 火 / あうん levha bloğu
G.box(m_red, (0, GY, 13.3), (OPEN + 2 * PW + 1.2, PD + 0.4, 1.6), col=True)
G.box(m_red_d, (0, GY - PD / 2 - 0.22, 13.3), (OPEN + 2 * PW + 1.0, 0.06, 0.25))
G.box(m_red_d, (0, GY, 12.45), (OPEN + 2 * PW + 1.4, PD + 0.6, 0.2))
G.box(m_red, (0, GY, 14.25), (OPEN + 2 * PW + 1.8, PD + 0.8, 0.3), col=True)    # üst başlık
# levha: krem pano, kırmızı çerçeve; solda kabartma 火, sağda あうん (üç hece bloğu)
SY = GY - PD / 2 - 0.35
G.box(m_red_d, (0, GY - 0.2, 15.25), (6.4, 0.9, 1.9), col=True)
G.box(m_sign, (0, SY, 15.25), (6.0, 0.15, 1.5))
for p0, p1, w in [((-0.5, 0.25), (-0.3, -0.05), 0.14), ((0.5, 0.25), (0.32, -0.03), 0.14), ((0.02, 0.6), (0.0, 0.05), 0.16),
                  ((0.0, 0.05), (-0.55, -0.6), 0.16), ((0.02, -0.02), (0.55, -0.6), 0.16)]:
    G.stroke(m_ink, (-1.7, SY - 0.08, 15.25), (1, 0, 0), (0, 0, 1), (0, -1, 0), p0, p1, w, 0.06)
for k, cx in enumerate((0.35, 1.25, 2.15)):   # あ う ん yerine kalın hece blokları
    G.box(m_ink, (cx, SY - 0.1, 15.45), (0.55, 0.06, 0.12))
    G.box(m_ink, (cx + (0.1 if k != 1 else 0.0), SY - 0.1, 15.15), (0.14, 0.06, 0.7))
    G.box(m_ink, (cx + (-0.15 if k == 0 else 0.15), SY - 0.1, 14.9), (0.4, 0.06, 0.12))
# ------------------------------------------------------------------ kanatlar: dikmeye menteşeli, içe (+Y) 72° açık
DW, DT = OPEN / 2, 0.4
ANG = math.radians(72)
for s in (-1, 1):
    hx = s * OPEN / 2
    hy = GY + PD / 2 - 0.3
    u = Vector((-s * math.cos(ANG), math.sin(ANG), 0))
    n = Vector((u.y, -u.x, 0))
    if n.x * (-s) < 0:
        n = -n          # dış yüz: kapı kapalıyken -Y'ye bakan yüz; açıkken açıklığın ortasına döner
    base = Vector((hx, hy, 0))
    c = base + u * (DW / 2)
    G.obox(m_green, c + Vector((0, 0, 0.1 + DH / 2)), u, Vector((0, 0, 1)), (DW, DH, DT), col=True)
    nb = 14
    for k in range(nb):
        for sg in (1, -1):
            p = base + u * (DW * (k + 0.5) / nb) + n * sg * (DT / 2 + 0.02)
            G.obox(m_green, p + Vector((0, 0, 0.1 + DH / 2)), u, Vector((0, 0, 1)), (DW / nb - 0.05, DH - 0.2, 0.05))
    for z in (1.2, 11.5):
        for sg in (1, -1):
            G.obox(m_green_d, c + n * sg * (DT / 2 + 0.07) + Vector((0, 0, z)), u, Vector((0, 0, 1)), (DW, 0.55, 0.1))
    for z in (1.2, 6.4, 11.5):   # menteşe kayışı + mil (dikmeye bağlı)
        G.obox(m_metal, base + u * 0.7 + n * (DT / 2 + 0.14) + Vector((0, 0, z)), u, Vector((0, 0, 1)), (1.4, 0.35, 0.05))
        G.cyl(m_metal, (hx, hy, z), 0.2, 0.7, segs=10)
    # kalın kırmızı daire + içinde kabartma şerit simge (sol 阿, sağ 吽 yerine)
    cc = base + u * (DW / 2) + n * (DT / 2 + 0.06) + Vector((0, 0, 7.0))
    up = Vector((0, 0, 1))
    dbm = G._bm(m_green_d, False)          # simge zemini: kanattan 6 cm kabarık koyu yeşil disk
    f0 = []; f1 = []
    for k in range(32):
        t = 2 * math.pi * k / 32
        q = cc + u * (1.75 * math.cos(t)) + up * (1.75 * math.sin(t))
        f0.append(dbm.verts.new(q - n * 0.06)); f1.append(dbm.verts.new(q + n * 0.02))
    dbm.faces.new(f0); dbm.faces.new(list(reversed(f1)))
    for k in range(32):
        l = (k + 1) % 32
        dbm.faces.new((f0[k], f0[l], f1[l], f1[k]))
    ring = [cc + n * 0.1 + u * (1.85 * math.cos(2 * math.pi * k / 40)) + up * (1.85 * math.sin(2 * math.pi * k / 40)) for k in range(41)]
    G.tube(m_red, ring, 0.3, segs=10)      # kalın kırmızı halka (kabartma)
    if s < 0:   # 阿 yerine: kalın kanca + kare (tek simge)
        strokes = [((-0.85, 0.95), (-0.85, -1.05), 0.5), ((-0.85, 0.95), (-0.2, 0.95), 0.45), ((-0.2, 0.95), (-0.55, 0.15), 0.42),
                   ((0.2, 0.55), (0.95, 0.55), 0.4), ((0.2, -0.35), (0.95, -0.35), 0.4), ((0.2, 0.55), (0.2, -0.35), 0.4), ((0.95, 0.55), (0.95, -0.35), 0.4)]
    else:       # 吽 yerine: kalın kare + çapraz çubuk (tek simge)
        strokes = [((-1.0, 0.45), (-0.35, 0.45), 0.4), ((-1.0, -0.35), (-0.35, -0.35), 0.4), ((-1.0, 0.45), (-1.0, -0.35), 0.4), ((-0.35, 0.45), (-0.35, -0.35), 0.4),
                   ((0.1, 0.3), (1.05, 0.3), 0.42), ((0.55, 1.05), (0.55, -1.1), 0.5)]
    for p0, p1, w in strokes:
        G.stroke(m_red, cc + n * 0.02, u, up, n, p0, p1, w, 0.18)
# eşik
G.box(m_stone, (0, GY, 0.06), (OPEN, PD, 0.12), col=True)
# ------------------------------------------------------------------ köy suru (iki yana devam)
for s in (-1, 1):
    x0 = s * (PX + PW / 2); x1 = s * (PX + PW / 2 + 12.0)
    xc = (x0 + x1) / 2; L = abs(x1 - x0)
    G.box(m_stone_d, (xc, GY, 0.6), (L, WT + 0.3, 1.2), col=True)
    G.box(m_wall, (xc, GY, WH / 2), (L, WT, WH), col=True)
    for k in range(3):     # aralıklı koyu dikey kirişler (iki yüz)
        x = x0 + (x1 - x0) * (k + 0.5) / 3
        for sy in (-1, 1):
            G.box(m_beam, (x, GY + sy * (WT / 2 + 0.03), WH / 2 + 0.6), (0.28, 0.08, WH - 1.2))
    for sy in (-1, 1):
        G.box(m_beam, (xc, GY + sy * (WT / 2 + 0.03), WH - 0.35), (L, 0.08, 0.22))       # üst kuşak
    zc = WH
    G.hull(m_roof, [(xa, GY + sy * (WT / 2 + 0.5), zc + dz) for xa in (x0, x1) for sy in (-1, 1) for dz in (0.0, 0.15)] +
           [(xa, GY, zc + 0.9) for xa in (x0, x1)], col=True)                          # koyu kiremit başlık
    G.box(m_rib, (xc, GY, zc + 0.95), (L, 0.35, 0.22))
    nseg = int(L / 0.55)
    for k in range(nseg):
        x = x0 + (x1 - x0) * (k + 0.5) / nseg
        for sy in (-1, 1):
            G._rib(m_rib, Vector((x, GY, zc + 0.85)), Vector((x, GY + sy * (WT / 2 + 0.5), zc + 0.15)), 0.13, 0.06)
# ------------------------------------------------------------------ önde taş meydan (derz alt katmanı + şaşırtmalı levhalar)
G.box(m_stone_d, (0, -7.5, 0.02), (31.0, 12.4, 0.04), col=True)
for i in range(6):
    for j in range(5):
        x = -12.5 + i * 5.0 + (2.5 if j % 2 else 0.0) * 0
        G.box(m_stone, (x + 2.5 + (1.2 if j % 2 else 0.0), -1.5 - j * 2.4 - 1.2, 0.04), (4.9, 2.3, 0.08), col=True)
G.box(m_stone, (0, GY + PD / 2 + 3.0, 0.04), (OPEN, 6.0, 0.08), col=True)    # içeri yol
# ------------------------------------------------------------------ nöbetçi kulübeleri (iç tarafta, kapının iki yanında; masa + çatı)
items = []
for s in (-1, 1):
    cx = s * 8.4; cy = GY + PD / 2 + 3.2
    hw, hd, hh = 1.9, 1.7, 2.6
    G.box(m_wood, (cx, cy, 0.1), (2 * hw + 0.2, 2 * hd + 0.2, 0.2), col=True)
    G.box(m_wall, (cx + s * hw, cy, hh / 2 + 0.2), (0.18, 2 * hd, hh), col=True)
    G.box(m_wall, (cx, cy + hd, hh / 2 + 0.2), (2 * hw, 0.18, hh), col=True)
    G.box(m_wall, (cx, cy - hd, hh / 2 + 0.2), (2 * hw, 0.18, hh), col=True)
    G.box(m_wall, (cx - s * hw, cy, 0.6), (0.18, 2 * hd, 0.8), col=True)
    G.box(m_wood, (cx - s * (hw + 0.2), cy, 1.05), (0.7, 2 * hd + 0.2, 0.08), col=True)    # nöbet masası (yola bakan tezgâh)
    for dy in (-hd, hd):
        G.box(m_beam, (cx - s * hw, cy + dy, hh / 2 + 0.2), (0.16, 0.16, hh))
    G.box(m_wood, (cx, cy, 0.85), (0.8, 1.2, 0.06))
    G.roof(m_roof, m_rib, cx, cy, hh + 0.2, 2 * hw, 2 * hd, 0.9, ov=0.45, kind='hip', rib=0.35, rib_w=0.1, rib_h=0.05, ridge_m=m_rib)
    G.box(m_beam, (cx - s * hw, cy, hh + 0.05), (0.18, 2 * hd + 0.2, 0.25))
    for j in range(3):
        y = cy - 1.1 + j * 1.1
        p = BK.pivot(root, "noren_%d_%d" % (0 if s < 0 else 1, j), (cx - s * (hw + 0.1), y, hh - 0.05))
        GN = BK.Geo(p)
        GN.box(m_cloth, (0, 0, -0.38), (0.03, 1.02, 0.76))
        if j == 1:
            GN.cyl(m_paper, (-s * 0.025, 0, -0.35), 0.18, 0.02, segs=14, axis='X')
        GN.flush()
        items.append((p, 'Y', 6.0 * s, 1, j * 0.15))
G.flush()
BK.loop_anim(NAME, items, seconds=3.0)
BK.bevel_big(root, 0.03)
BK.eval_tris(root)
K.finish(root, NAME)
BK.export_loop(root, NAME)
