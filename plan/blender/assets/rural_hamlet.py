"""Kırsal kit: HAMLET (mezra) — kit.csv: kotlar 0 / 1,6 / 4,8; "Alt çalışma düzlüğü, orta harman, üst konut. 9 m harman yarıçapı
boş." Model: "8x6x5 üç ev; kuyu, araç gölgeliği, ayrık oluk. Çöl tipinde su yalnız kapta."
Kot noktaları: L0 (0, -15, 0) alt çalışma düzlüğü; L1 (0, 0, 1,6) harman (r 9 boş); L2 (14, 12, 4,8) konut sekisi.
Düzen: alt düzlükte araç gölgeliği (el arabası, tırmık, saman), 10 rıhtlı (0,16) taş merdiven harmana; harman sekisi
24 x 20 m, merkez r9 tamamen boş (yalnız döşeme); sağda 10 + 2,4 m sahanlık + 10 rıhtla üst sekiye; üstte üç 8x6x5 ev
kapıları harmana bakar. Su: orman / sıcak su = taş kuyu (well_stone) + yanında ayrık taş oluk (yalak), kuyudan kovayla dolar;
evlere en uzak kapı 9 m. Çöl = kuyu yok, su yalnız küplerde (f_crock + büyük toprak küpler gölgede).
Hareket: kuyu kovası / ipi (prop), kapı perdeleri, kurutma sırığında bez; çölde gölgelik bezi şişer.
Varyant: orman (temel: saman çatı) / col (kerpiç, düz çatı) / sicak (traverten seki, koyu kiremit, kırmızı ahşap).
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
NAME = RK.asset_name("hamlet", V, 'orman')
K.reset()
root = K.root(NAME)
P = RK.pal(V)
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)
DES = V == 'col'

Z0, Z1, Z2 = 0.0, 1.6, 4.8
# ---------------------------------------------------------------- seki kütleleri
MX0, MX1, MY0, MY1 = -11.0, 14.0, -9.6, 10.6        # harman sekisi
UX0, UX1, UY0, UY1 = -3.4, 28.4, 10.6, 19.6         # konut sekisi
LX0, LX1, LY0, LY1 = -11.0, 11.0, -20.0, -9.6       # alt çalışma düzlüğü (0)
top_m = P['soil'] if not DES else P['gravel']
RK.block(root, "mid", MX0, MX1, MY0, MY1, 0.0, Z1, top_m)
RK.block(root, "up", UX0, UX1, UY0, UY1, 0.0, Z2, top_m)
RK.block(root, "low", LX0, LX1, LY0, LY1, 0.0, 0.04, P['gravel'])
fm, fm2 = (P['stone'], P['stone_dk']) if not DES else (P['plaster'], P['stone_dk'])
RK.stone_face(root, "mf", (MX0, MY0), (MX1, MY0), 0.0, Z1, fm, fm2, out=(0, -1), seed=1, bw=1.8, bh=0.8)
RK.stone_face(root, "uf", (UX0, UY0), (UX1, UY0), Z1, Z2, fm, fm2, out=(0, -1), seed=2, bw=2.0, bh=0.8)
# harman döşemesi: sıkıştırılmış toprak halkası (r 9) + kenarda taş bordür
K.cyl(root, "threshing", (0, 0, Z1 + 0.01), 9.0, 0.02, P['gravel'] if not DES else P['soil'], segs=32)
for i in range(16):
    a = 2 * math.pi * i / 16
    K.box(root, "curb%d" % i, (9.15 * math.cos(a), 9.15 * math.sin(a), Z1 + 0.04), (0.3, 2.3, 0.08), P['stone_dk'], rot=(0, 0, a))

# ---------------------------------------------------------------- merdivenler
RK.stairs(root, "st_low", (-6.0, MY0 - 10 * 0.34), 0, 2.4, Z0, Z1, P, kind='stone', rails=(False, False),
          m=P['plaster'] if DES else None, m_side=P['plaster'] if DES else None)
s_up = RK.stairs(root, "st_up", (12.3, UY0 - (20 * 0.34 + 2.4)), 0, 2.0, Z1, Z2, P, kind='stone', fill=0.0, rails=(True, True),
                 m=P['plaster'] if DES else None, m_side=P['plaster'] if DES else None)
# üst seki kenarı korkuluğu (merdiven ağzı açık); 3,2 m düşüş
RK.rail(root, "up_rl_a", [(UX0 + 0.08, UY1 - 0.08, Z2), (UX0 + 0.08, UY0 + 0.08, Z2), (11.25, UY0 + 0.08, Z2)], P)
RK.rail(root, "up_rl_b", [(13.35, UY0 + 0.08, Z2), (UX1 - 0.08, UY0 + 0.08, Z2), (UX1 - 0.08, UY1 - 0.08, Z2)], P)
# harman sekisi kenarı (1,6 m) korkuluk: alt düzlüğe bakan ön kenar, merdiven ağzı açık
RK.rail(root, "mid_rl_a", [(MX0 + 0.08, MY0 + 0.08, Z1), (-7.25, MY0 + 0.08, Z1)], P)
RK.rail(root, "mid_rl_b", [(-4.75, MY0 + 0.08, Z1), (MX1 - 0.08, MY0 + 0.08, Z1), (MX1 - 0.08, UY0 - 0.08, Z1)], P)

# ---------------------------------------------------------------- evler (8 x 6 x 5), kapılar harmana (-Y)
HW, HD, HH = 8.0, 6.0, 5.0
WALL = 2.7
HOUSES = [(1.0, 15.4), (12.3, 15.4), (23.6, 15.4)]


def house(k, hx, hy):
    x0, x1, y0, y1 = hx - HW / 2, hx + HW / 2, hy - HD / 2, hy + HD / 2
    z = Z2
    zt = z + WALL
    wm = P['plaster']
    # taş temel bandı
    K.box(root, "h%d_plinth" % k, (hx, hy, z + 0.2), (HW + 0.1, HD + 0.1, 0.4), P['stone_dk'])
    door = (hx - 0.55, hx + 0.55, z, z + 2.05)
    win = [(x0 + 1.0, x0 + 2.2, z + 1.0, z + 1.9), (x1 - 2.2, x1 - 1.0, z + 1.0, z + 1.9)]
    RK.wall(root, "h%d_wf" % k, x0, x1, y0 - 0.12, y0 + 0.12, z, zt, wm, holes=[door] + win)
    RK.block(root, "h%d_wb" % k, x0, x1, y1 - 0.12, y1 + 0.12, z, zt, wm)
    RK.block(root, "h%d_wl" % k, x0 - 0.12, x0 + 0.12, y0, y1, z, zt, wm)
    RK.block(root, "h%d_wr" % k, x1 - 0.12, x1 + 0.12, y0, y1, z, zt, wm)
    RK.block(root, "h%d_floor" % k, x0, x1, y0, y1, z, z + 0.15, P['wood'])
    RK.door_frame(root, "h%d_df" % k, hx, y0, z, 1.1, 2.05, P)
    for i, (a, b, c_, d_) in enumerate(win):
        K.box(root, "h%d_wn%d" % (k, i), ((a + b) / 2, y0 + 0.02, (c_ + d_) / 2), (b - a, 0.06, d_ - c_), P['paper'] if not DES else P['wood_dk'])
        for j in range(3):
            K.box(root, "h%d_wg%d_%d" % (k, i, j), (a + (b - a) * (j + 1) / 4, y0 - 0.06, (c_ + d_) / 2), (0.05, 0.06, d_ - c_), P['wood_dk'])
    if not DES:
        # ahşap çerçeve: köşe dikmeleri + kuşak
        for i, (x, y) in enumerate(((x0, y0), (x1, y0), (x0, y1), (x1, y1))):
            K.box(root, "h%d_cp%d" % (k, i), (x, y, (z + zt) / 2), (0.28, 0.28, WALL), P['wood_dk'])
        PH.beam(root, "h%d_belt" % k, (x0, y0 - 0.15, z + 2.35), (x1, y0 - 0.15, z + 2.35), 0.1, 0.16, P['wood_dk'])
        pitch = math.degrees(math.atan2(HH - WALL - 0.4, HD / 2))
        kind = 'thatch' if V == 'orman' else 'slate'
        RK.roof(root, "h%d_roof" % k, x0, x1, y0, y1, zt, P, axis='X', pitch=pitch, ov=0.7, kind=kind)
        rise = (HD / 2) * math.tan(math.radians(pitch))
        for xe in (x0, x1):
            RK.gable_wall(root, "h%d_gab%d" % (k, int(xe)), y0, y1, xe, zt, rise, wm, t=0.24, axis='Y')
    else:
        RK.roof(root, "h%d_roof" % k, x0, x1, y0, y1, zt, P, pitch=0, ov=0.4)
        # dış merdiven damına (çöl evi: dam = yazlık yatak / kurutma)
    # kapı perdesi (noren) — dalgalanır
    cur = A.cloth(root, "h%d_noren" % k, 1.0, 0.75, 4, 3, [P['cloth_b'] if k % 2 == 0 else P['cloth_c']], origin=(hx, y0 - 0.16, z + 2.02), thick=0.006)
    an.sheet("nor%d" % k, cur, (hx - 0.5, y0 - 0.16, z + 2.02), (hx + 0.5, y0 - 0.16, z + 2.02), 0.75, cols=2, nseg=2, amp=8.0, k=1, lag=0.5, col_lag=0.6 + k)
    # kapı önü taş basamak (eşik)
    K.box(root, "h%d_step" % k, (hx, y0 - 0.45, z + 0.08), (1.6, 0.6, 0.16), P['stone'], col=True)


for k, (hx, hy) in enumerate(HOUSES):
    house(k, hx, hy)

# ---------------------------------------------------------------- su: kuyu + ayrık oluk (orman / sıcak) ya da küpler (çöl)
if not DES:
    WX, WY = 6.85, 13.2
    RK.import_prop(root, NAME, "well_stone", (WX, WY, Z2), rot_z=0.0)
    # ayrık oluk: kuyudan 1,6 m ötede yontma taş yalak (kovayla doldurulur), altında taş takoz, içinde su
    OX, OY = WX, WY - 2.0
    RK.block(root, "trough", OX - 0.9, OX + 0.9, OY - 0.35, OY + 0.35, Z2 + 0.2, Z2 + 0.75, P['stone'])
    for s in (-1, 1):
        K.box(root, "trough_ft%d" % s, (OX + s * 0.6, OY, Z2 + 0.1), (0.3, 0.6, 0.2), P['stone_dk'], col=True)
    K.box(root, "trough_w", (OX, OY, Z2 + 0.7), (1.6, 0.5, 0.04), P['water'])
    K.box(root, "dipper", (OX + 0.75, OY - 0.3, Z2 + 0.8), (0.4, 0.06, 0.04), P['wood_lt'])
else:
    # su yalnız kapta: evlerin gölge yanında büyük küpler + f_crock
    for k, (hx, hy) in enumerate(HOUSES):
        for j in range(2):
            RK.jar(root, "bigjar%d_%d" % (k, j), (hx + 3.0 + j * 0.62, hy - 3.6, Z2), P, h=0.95, r=0.3)
        RK.import_prop(root, NAME, "f_crock", (hx - 3.2, hy - 3.6, Z2))
    # gölgelik: konut sekisinde iki ev arasında bez (şişer)
    gx0, gx1, gy0, gy1 = 5.6, 8.0, 11.8, 15.0
    for i, (x, y) in enumerate(((gx0, gy0), (gx1, gy0), (gx0, gy1), (gx1, gy1))):
        K.box(root, "sh_p%d" % i, (x, y, Z2 + 1.25), (0.1, 0.1, 2.5), P['wood'], col=True)
    bm = bmesh.new(); nu, nv = 6, 6
    vs = [[bm.verts.new((gx0 + (gx1 - gx0) * i / nu, gy0 + (gy1 - gy0) * j / nv, Z2 + 2.45 - 0.12 * math.sin(math.pi * i / nu) * math.sin(math.pi * j / nv))) for i in range(nu + 1)] for j in range(nv + 1)]
    for j in range(nv):
        for i in range(nu):
            f = bm.faces.new([vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]]); f.material_index = (i // 2) % 2
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.01)
    aw = K.mesh_obj(root, "shade", bm, P['cloth_a']); aw.data.materials.append(P['cloth_b'])
    def e_(p):
        u = (p.x - gx0) / (gx1 - gx0); v = (p.y - gy0) / (gy1 - gy0)
        return max(0.0, math.sin(math.pi * min(1, max(0, u)))) * max(0.0, math.sin(math.pi * min(1, max(0, v))))
    RK.billow(an, "shade", aw, [((gx0 + gx1) / 2, (gy0 + gy1) / 2, Z2 + 2.4)], (0, 0, 1), 1.4, amp=0.09, edge_fn=e_)
    for j in range(3):
        RK.jar(root, "shjar%d" % j, (gx0 + 0.7 + j * 0.8, gy1 - 0.6, Z2), P, h=1.0, r=0.32)

# ---------------------------------------------------------------- alt çalışma düzlüğü: araç gölgeliği (açık sundurma)
SX0, SX1, SY0, SY1 = 2.0, 8.5, -18.5, -14.5
for i, (x, y) in enumerate(((SX0, SY0), (SX1, SY0), (SX0, SY1), (SX1, SY1), ((SX0 + SX1) / 2, SY1))):
    RK.frame_post(root, "shp%d" % i, x, y, 0.0, 2.6, P, s=0.18)
RK.block(root, "sh_back", SX0, SX1, SY1 - 0.08, SY1 + 0.08, 0.0, 1.4, P['wood'])
RK.roof(root, "sh_roof", SX0, SX1, SY0, SY1, 2.6, P, axis='X', pitch=18 if not DES else 0, ov=0.5, kind='thatch' if V == 'orman' else 'slate')
# el arabası
K.box(root, "cart_bed", (4.2, -16.6, 0.75), (1.2, 2.0, 0.12), P['wood'])
for s in (-1, 1):
    K.box(root, "cart_side%d" % s, (4.2 + s * 0.6, -16.6, 0.95), (0.06, 2.0, 0.35), P['wood'])
    K.cyl(root, "cart_wh%d" % s, (4.2 + s * 0.72, -16.9, 0.45), 0.45, 0.08, P['wood_dk'], segs=12, axis='X')
    PH.beam(root, "cart_sh%d" % s, (4.2 + s * 0.4, -15.6, 0.8), (4.2 + s * 0.4, -14.6 + 0.0, 0.35), 0.06, 0.06, P['wood_dk'])
RK.colonly_box(root, "cart_c", (4.2, -16.6, 0.6), (1.4, 2.1, 1.2))
# saman yığını + tırmıklar duvara dayalı
for i in range(3):
    K.box(root, "hay%d" % i, (7.2, -17.6 + i * 0.95, 0.35 + (0.0 if i != 1 else 0.0)), (1.2, 0.9, 0.7), P['thatch'], col=True)
K.box(root, "hay_top", (7.2, -16.65, 0.95), (1.1, 0.85, 0.5), P['thatch'], col=True)
for i in range(3):
    PH.beam(root, "rake%d" % i, (2.6 + i * 0.5, SY1 - 0.15, 0.0), (2.75 + i * 0.5, SY1 - 0.15, 1.7), 0.04, 0.04, P['wood_lt'])
# alt düzlükte su fıçısı (iş yerinde el yıkama) — çölde küp
if DES:
    RK.jar(root, "lowjar", (-2.0, -14.0, 0.04), P, h=0.9, r=0.3)
else:
    K.cyl(root, "barrel", (-2.0, -14.0, 0.45), 0.35, 0.82, P['wood'], segs=12, col=True)
    for zz in (0.2, 0.7):
        K.cyl(root, "barrel_h%d" % int(zz * 10), (-2.0, -14.0, zz), 0.365, 0.05, P['iron'], segs=12)
    K.cyl(root, "barrel_w", (-2.0, -14.0, 0.84), 0.32, 0.02, P['water'], segs=12)
# kurutma sırığı (harman kenarında, r9 dışında): asılı bez / pirinç demeti
for s in (-1, 1):
    K.box(root, "dry_p%d" % s, (-10.2, 3.0 + s * 2.0, Z1 + 1.1), (0.1, 0.1, 2.2), P['wood_dk'], col=True)
PH.beam(root, "dry_bar", (-10.2, 0.8, Z1 + 2.1), (-10.2, 5.2, Z1 + 2.1), 0.05, 0.05, P['wood_dk'])
for i in range(2):
    c = A.cloth(root, "dry%d" % i, 1.2, 1.1, 4, 4, [P['cloth_a'] if i == 0 else P['cloth_c']], origin=(0, 0, 0), thick=0.006)
    from mathutils import Matrix as _M
    c.data.transform(_M.Translation((-10.2, 2.0 + i * 2.0, Z1 + 2.07)) @ _M.Rotation(math.radians(90), 4, 'Z'))
    an.sheet("dry%d" % i, c, (-10.2, 2.0 + i * 2.0 - 0.6, Z1 + 2.07), (-10.2, 2.0 + i * 2.0 + 0.6, Z1 + 2.07), 1.1, cols=2, nseg=3, amp=8.0, k=1, lag=0.6, col_lag=0.5 + i)

if V == 'sicak':
    # traverten seki kenarında kireç izi + akçaağaç (kırmızı yaprak kümeleri)
    K.box(root, "lime_band", ((UX0 + UX1) / 2, UY0 - 0.08, Z2 - 0.3), (UX1 - UX0, 0.06, 0.25), P['lime'])
    m_maple = K.mat("M_foliage_maple", (0.82, 0.30, 0.14), rough=0.95)
    for i, (x, y) in enumerate(((-6.0, 12.0), (24.5, 9.0))):
        K.cyl(root, "maple%d_t" % i, (x, y, (Z1 if y < UY0 else Z2) + 1.2), 0.16, 2.4, P['wood_dk'], segs=8, col=True)
        RK.rock(root, "maple%d_c" % i, (x, y, (Z1 if y < UY0 else Z2) + 2.3), 1.4, m_maple, seed=i, flat=0.7, col=False)

RK.figure(cx, "fig_low", 0.0, -15.0, 0.0)
RK.figure(cx, "fig_mid", 0.0, 0.0, Z1)
RK.figure(cx, "fig_up", 14.0, 12.0, Z2)
RK.figure(cx, "fig_door", 2.0, 11.7, Z2)
RK.finish(root, NAME, an, view=(28, 26), zoom=0.7, details=(
    ("detail_houses", (6.0, -4.0, 9.0), (12.0, 14.0, 6.0), 30),
    ("detail_stairs", (22.0, -6.0, 6.0), (11.0, 4.0, 2.5), 30),
))
