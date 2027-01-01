"""Bina dışına yaslanan dış merdiven (Naruto'nun apartmanı tipi): ince koyu metal taşıyıcı (limon + dikme), açık rıhtlı
ahşap basamaklar, geri dönüşlü iki kol (10'ar rıht), 2,6x1,2 m ara sahanlık, üst katta 1,4x1,2 m balkon.
Ölçü: rıht 0,16, basış 0,34, kol genişliği 1,2 m, kat yüksekliği 3,2 m, korkuluk basamak burnundan 1,1 m.
Kaynak: refs/konoha_kat (Naruto'nun evi: krem sıva, kiremit başlık), refs/konoha (Ichiraku sokağı: ince metal,
ahşap). Arkadaki 6 m sıvalı duvar yalnız bağlam (_ctx_, glb'ye girmez).
Orijin = 1. kolun ilk basamağının önü, ortada; 1. kol +X'te çıkar, duvar yüzü y = 2,0'da.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
import asset_kit as K
import _pass_helpers as H

R, T, N, W, GAP = 0.16, 0.34, 10, 1.2, 0.2
RUN, Z1 = N * T, N * R            # 3,4 / 1,6
LAND = 1.2                        # sahanlık X derinliği
WALL_Y = W / 2 + GAP + W          # 2,0: duvar yüzü
L2Y = W / 2 + GAP + W / 2         # 2. kol orta çizgisi 1,4
BAL = 1.4                         # balkon X boyu
K.reset()
root = K.root("stair_ext_wood")
m_wood = K.mat("M_wood", (0.58, 0.40, 0.25))
m_wood_d = K.mat("M_wood_dark", (0.36, 0.24, 0.15))
m_steel = K.mat("M_metal_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6)
m_conc = K.mat("M_concrete", (0.70, 0.68, 0.63))
hw = W / 2


def handrail(par, tag, path, h=1.1):
    """İnce metal dikme + iki ara çubuk + üstte ahşap tutamak (kutu kesit)."""
    H.rail(par, tag, path, m_steel, h=h - 0.04, spacing=1.0, r_top=0.018, r_post=0.022, mids=(0.35, 0.7))
    up = (0, 0, h - 0.02)
    for i, (a, b) in enumerate(zip(path[:-1], path[1:])):
        H.beam(par, "%s_wood%d" % (tag, i), [a[j] + up[j] for j in range(3)], [b[j] + up[j] for j in range(3)], 0.08, 0.05, m_wood_d)
    H.rail_col(par, tag + "_c", path, h=h, t=0.08)


def flight(par, tag, z0, sides):
    """Yerel +Y'de çıkan açık rıhtlı kol. sides: korkuluk konacak yanlar (-1 / +1)."""
    for s in (-1, 1):   # limon (taşıyıcı lama): basamak burnu çizgisini izleyen eğik bant
        x0 = s * hw - 0.03; x1 = s * hw + 0.03
        top0 = z0 + R + 0.06; top1 = z0 + R + 0.06 + RUN * R / T
        K.side_prism(par, "%s_stringer%d" % (tag, s), [(0, top0 - 0.3), (0, top0), (RUN, top1), (RUN, top1 - 0.3)],
                     min(x0, x1), max(x0, x1), m_steel)
    for i in range(N):
        zt = z0 + (i + 1) * R
        K.box(par, "%s_tread%02d" % (tag, i), (0, i * T + T / 2, zt - 0.025), (W - 0.08, T + 0.02, 0.05), m_wood)
        K.box(par, "nb_%s_bracket%02d" % (tag, i), (0, i * T + T / 2, zt - 0.065), (W - 0.08, 0.04, 0.03), m_steel)
    for s in sides:
        x = s * (hw + 0.0)
        path = [(x, 0.08, z0 + R + 0.08 * R / T), (x, (N - 1) * T, z0 + N * R)]
        handrail(par, "%s_rail%d" % (tag, s), path)
    K.ramp_col(par, tag + "_ramp", -hw, hw, 0, RUN, z0, z0 + Z1)


# kol 1: yerel +Y = dünya +X; yerel +X = dünya -Y (dış), yerel -X = dünya +Y (kollar arası)
f1 = H.empty(root, "flight1", (0, 0, 0), -math.pi / 2)
flight(f1, "f1", 0.0, (-1, 1))
K.box(root, "f1_pad", (0.15, 0, 0.04), (0.5, W + 0.2, 0.08), m_conc, col=True)   # dip beton tabla
# kol 2: sahanlıktan -X yönünde döner, duvara bitişik şeritte; yerel +Y = dünya -X, yerel -X = dünya -Y (dış)
f2 = H.empty(root, "flight2", (RUN, L2Y, 0), math.pi / 2)
flight(f2, "f2", Z1, (-1,))

# ara sahanlık: çelik çerçeve + ahşap döşeme kalasları + 4 dikme + beton tablalar
y_lo, y_hi = -hw, WALL_Y
lx0, lx1 = RUN, RUN + LAND
ly = y_hi - y_lo
for k in range(6):
    w = (LAND - 0.05) / 6
    K.box(root, "land_board%d" % k, (lx0 + 0.025 + w * (k + 0.5), (y_lo + y_hi) / 2, Z1 - 0.025), (w - 0.012, ly, 0.05), m_wood)
for nm, c, s in (("lb_a", (lx0 + 0.04, (y_lo + y_hi) / 2, Z1 - 0.15), (0.08, ly, 0.2)),
                 ("lb_b", (lx1 - 0.04, (y_lo + y_hi) / 2, Z1 - 0.15), (0.08, ly, 0.2)),
                 ("lb_c", ((lx0 + lx1) / 2, y_lo + 0.04, Z1 - 0.15), (LAND, 0.08, 0.2)),
                 ("lb_d", ((lx0 + lx1) / 2, y_hi - 0.04, Z1 - 0.15), (LAND, 0.08, 0.2))):
    K.box(root, "land_" + nm, c, s, m_steel)
for i, (px, py) in enumerate(((lx0 + 0.05, y_lo + 0.05), (lx1 - 0.05, y_lo + 0.05), (lx1 - 0.05, y_hi - 0.05), (lx0 + 0.05, y_hi - 0.05))):
    K.box(root, "land_post%d" % i, (px, py, (Z1 - 0.25) / 2), (0.09, 0.09, Z1 - 0.25), m_steel, col=True)
    K.box(root, "land_pad%d" % i, (px, py, 0.05), (0.3, 0.3, 0.1), m_conc)
H.beam(root, "land_brace", (lx1 - 0.05, y_lo + 0.05, 0.15), (lx1 - 0.05, y_hi - 0.05, Z1 - 0.3), 0.05, 0.05, m_steel)
K.box(root, "land_c", ((lx0 + lx1) / 2, (y_lo + y_hi) / 2, Z1 - 0.12), (LAND, ly, 0.24), m_wood).name = "landing-colonly"
handrail(root, "land_rail", [((N - 1) * T, y_lo, Z1), (lx1, y_lo, Z1), (lx1, y_hi - 0.05, Z1)])

# üst balkon: 2. kolun ucunda (x 0..-1,4), duvara bitişik
Z2 = 2 * Z1
by0, by1 = W / 2 + GAP, WALL_Y
bx0, bx1 = -BAL, 0.0
for k in range(7):
    w = BAL / 7
    K.box(root, "bal_board%d" % k, (bx0 + w * (k + 0.5), (by0 + by1) / 2, Z2 - 0.025), (w - 0.012, by1 - by0, 0.05), m_wood)
K.box(root, "bal_beam_a", ((bx0 + bx1) / 2, by0 + 0.04, Z2 - 0.15), (BAL, 0.08, 0.2), m_steel)
K.box(root, "bal_beam_b", (bx0 + 0.04, (by0 + by1) / 2, Z2 - 0.15), (0.08, by1 - by0, 0.2), m_steel)
K.box(root, "bal_beam_c", (bx1 - 0.04, (by0 + by1) / 2, Z2 - 0.15), (0.08, by1 - by0, 0.2), m_steel)
for i, px in enumerate((bx0 + 0.05, bx1 - 0.05)):
    K.box(root, "bal_post%d" % i, (px, by0 + 0.05, (Z2 - 0.25) / 2), (0.09, 0.09, Z2 - 0.25), m_steel, col=True)
    K.box(root, "bal_pad%d" % i, (px, by0 + 0.05, 0.05), (0.3, 0.3, 0.1), m_conc)
    H.beam(root, "bal_knee%d" % i, (px, by1, Z2 - 0.9), (px, by0 + 0.4, Z2 - 0.25), 0.05, 0.05, m_steel)   # duvara dirsek
K.box(root, "bal_c", ((bx0 + bx1) / 2, (by0 + by1) / 2, Z2 - 0.12), (BAL, by1 - by0, 0.24), m_wood).name = "balcony-colonly"
handrail(root, "bal_rail", [(RUN - (N - 1) * T, by0, Z2), (bx0, by0, Z2), (bx0, by1 - 0.05, Z2)])

# bağlam: arkadaki 6 m sıvalı duvar (glb'ye girmez)
cx = H.ctx_root("ext_wall")
m_pl = K.mat("M_plaster", (0.88, 0.82, 0.70))
m_st = K.mat("M_stone", (0.52, 0.49, 0.45))
m_tile = K.mat("M_roof_tile", (0.72, 0.38, 0.22))
wx0, wx1 = -1.6, 4.4
wy = WALL_Y + 0.15
K.box(cx, "_ctx_wall", ((wx0 + wx1) / 2, wy, 3.3), (wx1 - wx0, 0.3, 6.6), m_pl)
K.box(cx, "_ctx_wall_base", ((wx0 + wx1) / 2, wy - 0.02, 0.4), (wx1 - wx0, 0.32, 0.8), m_st)
K.box(cx, "_ctx_wall_band", ((wx0 + wx1) / 2, wy - 0.03, Z2 - 0.25), (wx1 - wx0, 0.34, 0.12), m_pl)
K.box(cx, "_ctx_eave", ((wx0 + wx1) / 2, wy - 0.3, 6.65), (wx1 - wx0 + 0.4, 0.9, 0.18), m_tile)
K.box(cx, "_ctx_door", (-0.7, WALL_Y - 0.01, Z2 + 1.0), (0.85, 0.04, 2.0), m_wood_d)
K.box(cx, "_ctx_win", (2.2, WALL_Y - 0.01, Z2 + 1.4), (1.2, 0.04, 0.9), m_wood_d)
K.box(cx, "_ctx_win2", (-0.4, WALL_Y - 0.01, 1.5), (1.2, 0.04, 0.9), m_wood_d)

# asılı parçalar (tek aksiyon "stair_ext_wood_loop"): balkon kirişi altında kağıt fener, korkuluklarda bez / havlu
m_paper = K.mat("M_paper_lantern", (0.86, 0.30, 0.18), rough=0.7, emit=(0.32, 0.10, 0.04))
m_black = K.mat("M_lantern_black", (0.10, 0.10, 0.11), rough=0.6)
m_cloth = K.mat("M_cloth", (0.86, 0.84, 0.78), rough=0.9)
m_cloth2 = K.mat("M_cloth_indigo", (0.24, 0.32, 0.52), rough=0.9)
sw = H.Swing(root, "stair_ext_wood")
hp = (-0.7, by0 + 0.04, Z2 - 0.25)
K.box(root, "nb_lan_hook", (hp[0], hp[1], hp[2] + 0.01), (0.04, 0.04, 0.03), m_steel)
sw.add("lan", hp, H.lantern(root, "lan", hp, m_paper, m_black, m_black, cord=0.15), amp=(5, 3), cycles=(2, 1), phase=(0.3, 1.1))
H.hang_cloth(sw, root, "towel", (-0.8, by0, Z2 + 1.08), m_cloth2, m_black, n=3, seg_len=0.2, w=0.32, axis='X', cycles=2, lag=0.6, off=(0, -0.11))
H.hang_cloth(sw, root, "rag", (lx1, 0.4, Z1 + 1.08), m_cloth, m_black, n=3, seg_len=0.16, w=0.12, axis='Y', cycles=3, lag=0.8, off=(0.11, 0))
sw.build()

K.bevel_all(0.012)
H.no_bevel()
H.eval_tris(root)
K.finish(root, "stair_ext_wood", views=((35, 22), (-40, 14), (10, 62)))
