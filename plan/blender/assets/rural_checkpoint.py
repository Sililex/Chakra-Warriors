"""Kırsal kit: CHECKPOINT (karakol) — kit.csv: kotlar 0 / 0,32 / 3,2; "Yol iki yanda açık. Bir yanda kayıt saçağı, diğerinde dış
merdivenli gözetleme." Model: "4x5x6,8 taş kaide, ahşap üst, köşesi kesik korkuluk. Cadde ortasında ayak yok."
Kot noktaları: L0 (0, -4, 0) yol; L1 (0, 0, 0,32) karakol sekisi (2 rıht); L2 gözetleme katı 3,2 (18 rıht, 9 + 2,4+ m sahanlık + 9).
Düzen: yol X boyunca önden (-Y) geçer, iki ucu açık; yolun üstünden tek açıklıklı kapı kirişi (5,8 m, ortada ayak yok) +
zincirle asılı tabela. Sekinin solunda yola bakan kayıt saçağı (tezgâh, kayıt defteri, tabure), sağında 4x5 taş kaide üstünde
ahşap gözetleme odası (köşeleri kesik 1,05 korkuluk), dış taş merdiven kaidenin solundan çıkıp arkasından kata ulaşır.
Hareket: asılı tabela, gözetleme saçağındaki fener, nobori bayrağı (banner_flag), çöl varyantında gölgelik bezi.
Varyant: orman (temel) / col (kerpiç kaide, düz çatı, bez gölgelik) / kar (dik çatı, kar örtüsü).
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
import _rural_kit as RK

V = RK.variant('orman')
NAME = RK.asset_name("checkpoint", V, 'orman')
K.reset()
root = K.root(NAME)
P = RK.pal(V)
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)
DES, SNOW = V == 'col', V == 'kar'

Z1, Z2 = 0.32, 3.2
PX0, PX1, PY0, PY1 = -6.0, 6.6, -1.3, 7.0
# ---------------------------------------------------------------- seki (L1) + ön basamak (2 rıht, yol boyunca)
RK.block(root, "plat", PX0, PX1, PY0, PY1, 0.0, Z1, P['stone'] if not DES else P['plaster'])
K.box(root, "step0", ((PX0 + PX1) / 2, PY0 - 0.17, 0.08), (PX1 - PX0, 0.34, 0.16), P['stone_dk'] if not DES else P['plaster'], col=True)
K.ramp_col(root, "step_r", PX0, PX1, PY0 - 0.34, PY0, 0.0, Z1, thick=0.2)
if not DES:
    RK.stone_face(root, "pf_f", (PX0, PY0), (PX1, PY0), 0.16, Z1, P['stone'], P['stone_dk'], out=(0, -1), seed=1, bh=0.16, bw=1.0, d=0.03)
# yol (bağlam, glb'ye girmez): toprak şerit
K.box(cx, "_road", (0.3, -4.2, 0.01), (40, 5.2, 0.02), K.mat("_road", (0.62, 0.55, 0.42)))

# ---------------------------------------------------------------- kapı kirişi (yolun üstünde, tek açıklık)
GX = -0.55
for i, y in enumerate((-6.9, -1.05)):
    K.box(root, "gpost%d" % i, (GX, y, 2.2), (0.32, 0.32, 4.4), P['wood_dk'], col=True)
    K.box(root, "gfoot%d" % i, (GX, y, 0.2), (0.6, 0.6, 0.4), P['stone_dk'], col=True)
K.box(root, "g_kasagi", (GX, -3.98, 4.55), (0.4, 7.4, 0.3), P['wood_dk'], col=True)
K.box(root, "g_nuki", (GX, -3.98, 3.85), (0.24, 6.1, 0.22), P['wood'], col=True)
if SNOW:
    K.box(root, "g_snow", (GX, -3.98, 4.75), (0.42, 7.2, 0.12), P['snow'])
elif not DES:
    K.box(root, "g_cap", (GX, -3.98, 4.78), (0.55, 7.8, 0.16), P['roof'])
# zincirle asılı tabela (nuki'nin ortasında, yol ekseninde: geçen herkes altından geçer, alt kenarı 2,9 m)
sx = GX - 0.2
chains = [PH.pipe(root, "sg_ch%d" % s, (sx, -3.98 + s * 0.55, 3.74), (sx, -3.98 + s * 0.55, 3.35), 0.012, P['iron'], segs=4) for s in (-1, 1)]
board = K.box(root, "sg_board", (sx, -3.98, 3.1), (0.06, 1.4, 0.5), P['wood_lt'])
ink = K.box(root, "sg_ink", (sx - 0.035, -3.98, 3.1), (0.01, 1.0, 0.22), P['black'])
an.sway("sign", (sx, -3.98, 3.74), chains + [board, ink], amp=(0.0, 6.0), k=(1, 1), phase=(0.0, 0.4), length=0.6)

# ---------------------------------------------------------------- kayıt saçağı (sol, yola bakar)
BX0, BX1, BY0, BY1 = -5.4, -1.6, -0.6, 3.0
Hb = 2.6
for i, (x, y) in enumerate(((BX0, BY0), (BX1, BY0), (BX0, BY1), (BX1, BY1))):
    RK.frame_post(root, "bpost%d" % i, x, y, Z1, Z1 + Hb, P, s=0.2)
bw_m = P['plaster']
RK.block(root, "bwall_back", BX0, BX1, BY1 - 0.1, BY1 + 0.1, Z1, Z1 + Hb, bw_m)
RK.block(root, "bwall_l", BX0 - 0.1, BX0 + 0.1, BY0 + 1.0, BY1, Z1, Z1 + Hb, bw_m)
# tezgâh (yola bakar) + kayıt defteri + fırça + tabure
RK.block(root, "counter", BX0 + 0.3, BX1 - 0.9, BY0 - 0.05, BY0 + 0.5, Z1, Z1 + 1.0, P['wood'])
K.box(root, "counter_top", ((BX0 + BX1 - 0.6) / 2, BY0 + 0.2, Z1 + 1.03), (BX1 - BX0 - 1.0, 0.75, 0.06), P['wood_dk'])
K.box(root, "ledger", (-3.6, BY0 + 0.2, Z1 + 1.08), (0.42, 0.3, 0.05), P['paper'])
K.box(root, "ledger_c", (-3.6, BY0 + 0.2, Z1 + 1.065), (0.44, 0.32, 0.02), P['cloth_b'])
K.cyl(root, "inkstone", (-3.1, BY0 + 0.25, Z1 + 1.08), 0.07, 0.04, P['black'], segs=8)
for i, x in enumerate((-4.4, -3.0)):
    K.cyl(root, "stool%d" % i, (x, BY0 + 1.2, Z1 + 0.25), 0.18, 0.5, P['wood_lt'], segs=8, col=True)
# arka duvarda ilan tahtası (aranan ninja kâğıtları)
K.box(root, "board", (-3.5, BY1 - 0.13, Z1 + 1.6), (1.6, 0.04, 0.9), P['wood_lt'])
for i in range(4):
    K.box(root, "poster%d" % i, (-4.05 + i * 0.37, BY1 - 0.16, Z1 + 1.6 + (0.1 if i % 2 else -0.08)), (0.28, 0.01, 0.38), P['paper'])
# saçak: yola doğru uzanır
if DES:
    # kerpiç: düz tavan + önde bez gölgelik (iki dikmeye gergin, şişer)
    RK.roof(root, "broof", BX0, BX1, BY0, BY1, Z1 + Hb, P, pitch=0)
    for i, x in enumerate((BX0 + 0.1, BX1 - 0.1)):
        K.box(root, "aw_post%d" % i, (x, BY0 - 2.0, Z1 + 1.15), (0.1, 0.1, 2.3), P['wood'], col=True)
    bm = bmesh.new()
    nu, nv = 8, 5
    vs = [[bm.verts.new((BX0 + 0.1 + (BX1 - BX0 - 0.2) * i / nu, BY0 - 2.0 * j / nv, Z1 + Hb - 0.1 - 0.35 * j / nv - 0.08 * math.sin(math.pi * i / nu) * math.sin(math.pi * j / nv)))
           for i in range(nu + 1)] for j in range(nv + 1)]
    for j in range(nv):
        for i in range(nu):
            f = bm.faces.new([vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]])
            f.material_index = 1 if i % 2 else 0
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.01)
    aw = K.mesh_obj(root, "awning", bm, P['cloth_a']); aw.data.materials.append(P['cloth_b'])
    for i, x in enumerate((BX0 + 0.1, BX1 - 0.1)):
        A.sag_rope(root, "aw_rope%d" % i, (x, BY0 - 2.0, Z1 + Hb - 0.45), (x + (0.4 if i else -0.4), BY0 - 2.6, 0.0), 0.05, 0.012, P['rope'], n=4, segs=4)
    def aedge(p):
        u = (p.x - BX0) / (BX1 - BX0); v = (BY0 - p.y) / 2.0
        return max(0.0, math.sin(math.pi * min(1, max(0, u)))) * max(0.0, math.sin(math.pi * min(1, max(0, v))))
    RK.billow(an, "aw", aw, [((BX0 + BX1) / 2 - 0.9, BY0 - 1.0, Z1 + Hb - 0.3), ((BX0 + BX1) / 2 + 0.9, BY0 - 1.0, Z1 + Hb - 0.3)], (0, 0, 1), 1.1, amp=0.06, edge_fn=aedge)
else:
    RK.roof(root, "broof", BX0, BX1, BY0 - 1.0, BY1, Z1 + Hb, P, axis='X', ov=0.6)
    for i, x in enumerate((BX0, BX1)):
        RK.frame_post(root, "bpost_f%d" % i, x, BY0 - 1.0, Z1, Z1 + Hb, P, s=0.16)
RK.import_prop(root, NAME, "banner_flag", (BX1 + 0.6, BY0 - 0.5, Z1), rot_z=math.radians(90))

# ---------------------------------------------------------------- gözetleme: taş kaide 4x5 + ahşap oda (3,2 -> 6,8)
TX0, TX1, TY0, TY1 = 1.6, 5.6, 0.0, 5.0
RK.block(root, "tbase", TX0, TX1, TY0, TY1, Z1, Z2, P['plaster'] if DES else P['stone_dk'])
if DES:
    for i in range(4):
        K.cyl(root, "viga%d" % i, (TX0 + 0.6 + i * 0.95, TY0 - 0.15, Z2 - 0.25), 0.09, 0.4, P['wood'], segs=8, axis='Y')
else:
    for nm, a, b, o, sd in (("tf_f", (TX0, TY0), (TX1, TY0), (0, -1), 11), ("tf_r", (TX1, TY0), (TX1, TY1), (1, 0), 12),
                            ("tf_b", (TX0, TY1), (TX1, TY1), (0, 1), 13), ("tf_l", (TX0, TY0), (TX0, TY1), (-1, 0), 14)):
        RK.stone_face(root, nm, a, b, Z1, Z2, P['stone'], P['stone_dk'], out=o, seed=sd, bw=0.95, bh=0.48)
# kaide kapısı (alt depo) önden
K.box(root, "tb_door", ((TX0 + TX1) / 2, TY0 - 0.04, Z1 + 1.0), (1.0, 0.08, 2.0), P['wood_dk'])
K.box(root, "tb_lintel", ((TX0 + TX1) / 2, TY0 - 0.08, Z1 + 2.1), (1.5, 0.16, 0.2), P['wood'])
# dış merdiven: kaidenin solunda +Y (9 rıht), 3,9 m sahanlık, arkada +X (9 rıht)
SW = 1.3
s1 = RK.stairs(root, "st_a", (TX0 - SW / 2 - 0.05, -0.7), 0, SW, Z1, Z1 + 9 * 0.16, P, kind='stone', fill=Z1, rails=(True, False),
               m=P['plaster'] if DES else None, m_side=P['plaster'] if DES else None)
zl = Z1 + 9 * 0.16
ly0 = s1['end'][1]
LY1 = TY1 + 0.05 + SW
RK.block(root, "st_land", TX0 - SW - 0.05, TX0 - 0.05, ly0, LY1, Z1, zl, P['plaster'] if DES else P['stone'])
RK.rail(root, "st_land_rl", [(TX0 - SW - 0.0, ly0, zl), (TX0 - SW - 0.0, LY1 - 0.05, zl), (TX0 - 0.05, LY1 - 0.05, zl)], P)
s2 = RK.stairs(root, "st_b", (TX0 - 0.05, TY1 + 0.05 + SW / 2), -90, SW, zl, Z2, P, kind='stone', fill=Z1, rails=(True, False),
               m=P['plaster'] if DES else None, m_side=P['plaster'] if DES else None)
# arka balkon (merdiven çıkışı) kaide arkasına bitişik
bx0 = s2['end'][0]
RK.block(root, "bbal", bx0, TX1, TY1 + 0.05, LY1, Z1, Z2, P['plaster'] if DES else P['stone'])
RK.rail(root, "bbal_rl", [(bx0, LY1 - 0.06, Z2), (TX1 - 0.06, LY1 - 0.06, Z2), (TX1 - 0.06, TY1 + 0.05, Z2)], P)
# oda zemini (L2, ayrı yürüme yüzeyi)
RK.block(root, "deck", TX0 - 0.3, TX1 + 0.3, TY0 - 0.3, TY1 + 0.05, Z2, Z2 + 0.12, P['wood'])
ZD = Z2 + 0.12
# köşeleri kesik korkuluk (pah 0,6) — arka kenarda merdiven çıkışı açık
c = 0.6
x0, x1, y0, y1 = TX0 - 0.22, TX1 + 0.22, TY0 - 0.22, TY1 - 0.03
oct_pts = [(x0 + c, y0, ZD), (x1 - c, y0, ZD), (x1, y0 + c, ZD), (x1, y1, ZD)]
RK.rail(root, "deck_rl_a", oct_pts, P, spacing=1.2)
RK.rail(root, "deck_rl_b", [(x0, y1 - 0.1, ZD), (x0, y0 + c, ZD), (x0 + c, y0, ZD)], P, spacing=1.2)
RK.rail(root, "deck_rl_c", [(x0, y1 - 0.1, ZD), (4.5, y1 - 0.1, ZD)], P, spacing=1.2)
PT = 5.6 if DES else (5.75 if SNOW else 5.95)
# dikmeler (köşelerde, pahın iç noktasında) + çatı
for i, (x, y) in enumerate(((x0 + 0.35, y0 + 0.35), (x1 - 0.35, y0 + 0.35), (x0 + 0.35, y1 - 0.35), (x1 - 0.35, y1 - 0.35))):
    RK.frame_post(root, "tpost%d" % i, x, y, ZD, PT, P, s=0.18)
# odanın arka yarısı kapalı (sırtı rüzgâra) — ön görüş tarafı açık
RK.block(root, "twall_b", x0 + 0.35, 4.45, y1 - 0.45, y1 - 0.3, ZD, ZD + 2.1, P['wood_dk'] if not DES else P['plaster'])
PH.beam(root, "tbeam_f", (x0 + 0.35, y0 + 0.35, PT - 0.12), (x1 - 0.35, y0 + 0.35, PT - 0.12), 0.14, 0.18, P['wood_dk'])
if DES:
    RK.roof(root, "troof", x0 + 0.2, x1 - 0.2, y0 + 0.2, y1 - 0.2, 5.6, P, pitch=0)
elif SNOW:
    RK.roof(root, "troof", x0 + 0.1, x1 - 0.1, y0 + 0.1, y1 - 0.1, 5.4, P, axis='Y', ov=0.5)
else:
    RK.roof(root, "troof", x0 + 0.1, x1 - 0.1, y0 + 0.1, y1 - 0.1, 5.75, P, axis='Y', ov=0.5, pitch=24)
# saçak altında asılı fener
KK.hang_lantern(an, root, "tlan", ((x0 + x1) / 2, y0 + 0.35, PT - 0.21), P, r=0.16, h=0.42, phase=0.7)
RK.import_prop(root, NAME, "paper_lantern", (BX1 + 0.4, BY1 + 0.7, Z1), rot_z=math.radians(180))
if SNOW:
    rnd = random.Random(5)
    for i in range(10):
        x = rnd.uniform(PX0 + 0.4, PX1 - 0.4); y = rnd.choice((PY1 - 0.4, PY0 + 0.4))
        if -1.4 < x < 1.0:
            continue
        RK.rock(root, "drift%d" % i, (x, y, Z1), 0.6, P['snow'], seed=i, flat=0.45, col=False)
    K.box(root, "booth_snow", ((BX0 + BX1) / 2, BY1 + 0.25, Z1 + 0.05), (BX1 - BX0, 0.4, 0.1), P['snow'])

RK.figure(cx, "fig_road", 2.0, -4.0, 0.0)
RK.figure(cx, "fig_counter", -3.6, -1.5, Z1)
RK.figure(cx, "fig_stair", TX0 - SW / 2, 1.2, Z1 + 4 * 0.16 + 0.68 * 0)
RK.figure(cx, "fig_deck", 3.6, 0.2, ZD)
RK.finish(root, NAME, an, view=(35, 22), zoom=0.75, details=(
    ("detail_gate", (6.5, -14.0, 3.0), (-1.5, -2.0, 2.2), 28),
    ("detail_stair", (-6.0, 9.5, 7.0), (2.6, 3.0, 2.5), 30),
))
