"""Hokage kayalığı içi zikzak merdiven: K3 yar sekisinden (40 m, orijin z=0) yar tepesine (75 m, z=35) çıkış.
Plan 02_KONOHA §3: "K3->K4: yarın içine oyulmuş zikzak merdiven (yüzlerin batısında, ışık pencereli)".
Yapı: kayalığın yüzünde 7,8 m genişliğinde, 4,3 m derinliğinde dikey yarık (kaya yarığı, tepeye kadar açık). Yarığın
içinde ortada ince taş omurga duvarı, iki yanında dönüşlü merdiven: 19 kol x 12 rıht (228 rıht x 0,1535 m, basış 0,34 m),
her kolun ucunda yarık boyunca 1,6+ m sahanlık. Ön kol (y 0,45..2,3) +X, arka kol (y 2,5..4,3) -X çıkar.
Yarığın ağzı kayadan bırakılmış / oyulmuş perde duvarla kapalı (kaya rengi): her ön kolun ortasında ve her sahanlıkta ışık pencereleri (koyu ahşap çerçeve,
kafes), dipte kapı + kiremit saçak; içerde her sahanlıkta duvar feneri; basamaklarda tırabzan. Tepede sahanlık kaya
tepesine (+X yönüne) açılır; üstünde dört dikmeli kiremit çatılı merdiven köşkü, açık yarık kenarında korkuluk.
Çarpışma: kaya kendi şekli (-col), basamaklar katı + her kolun altında eğik rampa (-colonly), duvarlar katı.
Ayrıca <ad>_cut.png: perde duvar gizli iç görünüş.
Orijin = yarık ağzı önü ortası, K3 sekisi zemini (z=0); kayalık yüzü -Y'ye bakar (yüz düzlemi y=0).
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import asset_kit as K
import _konoha_wall_kit as W

NAME = "konoha_cliff_stair"
root, G = W.setup(NAME)
p = W.pal()
m_front = K.mat("M_cliff_carved_front", (0.79, 0.65, 0.46))
m_spine = K.mat("M_stone_block_spine", (0.70, 0.62, 0.50))
rnd = random.Random(71)
H = 35.0
NFL, N = 19, 12
R = H / (NFL * N)
T = W.TREAD
XF = N * T / 2                 # kol yarı boyu (2,04)
CX = 3.9                       # yarık yarı genişliği
Y_IN, Y_SP0, Y_SP1, Y_BK = 0.42, 2.3, 2.5, 4.3
C = W.Cliff(26.0, H, 16.0, 7, zb=-2.0, batter=0.05, n_cracks=4, notches=[(-CX, CX, -1e9, 1e9, Y_BK)],
            flat=(-6.5, 6.5, 0.0), ledges=[(9.0, 1.6, -13, -7.5), (17.0, 1.4, 7.5, 13), (26.0, 1.8, -13, -8)], top_round=2.0)
C.build(root, p, NAME + "_rock")
# ---------------------------------------------------------------- merdiven
G.box(p["pave"], (0, (Y_IN + Y_BK) / 2, -0.15), (2 * CX + 0.2, Y_BK - Y_IN + 0.1, 0.3), col=True)       # taban
G.box(m_spine, (0, (Y_SP0 + Y_SP1) / 2, (H + 1.0) / 2), (2 * XF, Y_SP1 - Y_SP0, H + 1.0), col=True)   # omurga duvarı
landings = []
for k in range(NFL):
    z0 = k * N * R
    front = (k % 2 == 0)
    yc = (Y_IN + Y_SP0) / 2 if front else (Y_SP1 + Y_BK) / 2
    wd = (Y_SP0 - Y_IN) if front else (Y_BK - Y_SP1)
    sx = -XF if front else XF
    d = (1, 0, 0) if front else (-1, 0, 0)
    W.flight(G, root, "f%d" % k, (sx, yc, z0), d, N, R, wd - 0.02, p["stone_w"], p["stone_d"], under=0.3)
    zt = z0 + N * R
    lx0, lx1 = (XF, CX) if front else (-CX, -XF)
    G.box(p["stone_w"], ((lx0 + lx1) / 2, (Y_IN + Y_BK) / 2, zt - 0.16), (lx1 - lx0 + 0.02, Y_BK - Y_IN, 0.32), col=True)
    G.box(p["pave"], ((lx0 + lx1) / 2, (Y_IN + Y_BK) / 2, zt - 0.02), (lx1 - lx0 - 0.05, Y_BK - Y_IN - 0.05, 0.05))
    landings.append(((lx0 + lx1) / 2, zt))
    # tırabzan: ön kolda perde duvar, arka kolda kaya yüzü boyunca (dirsekli ahşap)
    yh = Y_IN + 0.08 if front else Y_BK - 0.08
    a = Vector((sx, yh, z0 + 0.95)); b = Vector((sx + d[0] * N * T, yh, zt + 0.95))
    G.seg_box(p["wood"], a, b, 0.07, 0.07)
    for t_ in (0.15, 0.5, 0.85):
        q = a + (b - a) * t_
        G.box(p["metal"], (q.x, (q.y + (Y_IN if front else Y_BK)) / 2, q.z - 0.05), (0.04, 0.1, 0.12))
    # sahanlık duvar feneri (kaya yüzünde)
    G.box(p["beam"], ((lx0 + lx1) / 2, Y_BK - 0.05, zt + 2.0), (0.34, 0.1, 0.5))
    G.box(p["warm"], ((lx0 + lx1) / 2, Y_BK - 0.16, zt + 2.0), (0.24, 0.14, 0.36))
print("STAIR", "R=%.4f top=%.3f" % (R, NFL * N * R))
# ---------------------------------------------------------------- perde duvar (pencereli)
holes = [(-3.55, -2.25, -0.1, 2.6)]                      # kapı (zemin sahanlığı)
for k in range(NFL):
    z0 = k * N * R
    if k % 2 == 0 and z0 + 6 * R + 2.4 < H:
        s = z0 + 6 * R + 1.0
        holes.append((-0.5, 0.5, s, s + 1.2))
for (lx, zt) in landings[:-1]:
    holes.append((lx - 0.45, lx + 0.45, zt + 1.05, zt + 2.0))
FY = (-0.32 + Y_IN) / 2; FT = Y_IN + 0.32
W.holes_wall(G, m_front, 'X', FY, FT, -CX - 0.25, CX + 0.25, -0.3, H + 1.1, holes, col=True)
for (ua, ub, za, zb) in holes:
    if za > 0:
        W.frame_hole(G, p["beam"], (0, FY), (1, 0, 0), FT, ua, ub, za, zb, bars=2 if ub - ua > 0.95 else 1, m_bar=p["beam"], sill=p["stone_d"])
    else:
        W.frame_hole(G, p["beam"], (0, FY), (1, 0, 0), FT, ua, ub, 0.0, zb, fw=0.14)
# perde duvarda kat silmeleri + tepe başlığı
for zz in (8.0, 17.0, 26.0):
    hs = [h for h in holes if h[2] < zz + 0.2 and h[3] > zz - 0.2]
    if not hs:
        G.box(p["stone_d"], (0, -0.36, zz), (2 * CX + 0.5, 0.12, 0.22))
G.box(p["red"], (0, FY, H + 1.17), (2 * CX + 0.7, FT + 0.2, 0.16), col=True)
# kapı saçağı + levha
G.roof(p["roof"], p["rib"], -2.9, -0.7, 2.95, 1.9, 0.9, 0.35, ov=0.3, kind='hip', rib=0.3, rib_w=0.08, rib_h=0.05, ridge_m=p["rib"])
for xx in (-3.75, -2.05):
    G.seg_box(p["beam"], (xx, -0.33, 2.2), (xx, -1.1, 2.75), 0.1, 0.1, up=(1, 0, 0))
G.box(p["paper"], (-2.9, -0.36, 3.45), (0.9, 0.05, 0.45))
G.box(p["ink" if "ink" in p else "beam"], (-2.9, -0.39, 3.45), (0.6, 0.02, 0.08))
G.box(p["pave"], (-2.9, -1.0, 0.04), (2.0, 1.4, 0.08), col=True)
# ---------------------------------------------------------------- tepe: köşk + korkuluk
ZT = H
for (x, y) in ((-CX, -0.1), (CX, -0.1), (-CX, Y_BK + 0.1), (CX, Y_BK + 0.1)):
    G.box(p["beam"], (x, y, ZT + 1.6), (0.26, 0.26, 3.2), col=True)
G.box(p["beam"], (0, -0.1, ZT + 3.1), (2 * CX + 0.3, 0.24, 0.24))
G.box(p["beam"], (0, Y_BK + 0.1, ZT + 3.1), (2 * CX + 0.3, 0.24, 0.24))
G.roof(p["roof"], p["rib"], 0, Y_BK / 2, ZT + 3.25, 2 * CX + 0.3, Y_BK + 0.5, 1.5, ov=0.9, kind='hip', ridge_m=p["rib"])
W.wood_rail(G, root, "rt_b", (-CX, Y_BK + 0.15, ZT), (CX - 0.2, Y_BK + 0.15, ZT), 1.05, p["beam"], p["rail_red"], step=1.6)
W.wood_rail(G, root, "rt_l", (-CX - 0.05, 0.3, ZT), (-CX - 0.05, Y_BK + 0.15, ZT), 1.05, p["beam"], p["rail_red"], step=1.6)
# kaya tepesinde çimen tutamları + çalılar, raflarda çam
for k, (x, y, z, dep) in enumerate(C.ledge_spots()):
    (W.pine if k % 2 == 0 else W.shrub)(G, p, (x, y, z), rnd.uniform(2.5, 4.5) if k % 2 == 0 else rnd.uniform(0.6, 1.1), 7100 + k)
for k in range(8):
    x = rnd.choice((-1, 1)) * rnd.uniform(6.0, 12.5); y = rnd.uniform(3, 14)
    if k < 3:
        W.pine(G, p, (x, y, H - 0.05), rnd.uniform(4.0, 6.5), 7200 + k, lean=(0, -0.15))
    else:
        W.shrub(G, p, (x, y, H), rnd.uniform(0.7, 1.3), 7200 + k)
G.flush()
W.finish(root, NAME, views=((25, 12), (-40, 20), (15, 55)))
# iç görünüş: perde duvarı gizle
for o in root.children_recursive:
    if "M_cliff_carved_front" in o.name:
        o.hide_render = True
W.closeup(NAME, (0, 2.3, 16), (-14, -36, 6), "cut", lens=30)
W.closeup(NAME, (0, 2.3, 34), (-9, -14, 8), "cut_top", lens=30)
