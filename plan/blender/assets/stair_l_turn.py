"""Konoha L dönüşlü merdiven: 12 rıht kol + 4x5 m dönüş sahanlığı + 90° sağa dönüp 12 rıht + 2 m çıkış eşiği.
Ölçü (plan): rıht 0,16, basış 0,34, kol genişliği 4 m (ikincil yol), korkuluk basamak burnundan 1,1 m.
Kaynak: refs/konoha_kat (Naruto'nun evi bahçe duvarı: krem sıva + kiremit başlık), refs/konoha: gri beton basamak,
taş örgü kaide, koyu ince boru korkuluk. Dış köşede (sol / arka) istinat duvarı, iç tarafta yanak + korkuluk.
Orijin = ilk basamağın önü, ortada; 1. kol +Y'de çıkar, 2. kol +X'te.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
import asset_kit as K
import _pass_helpers as H

R, T, N, W = 0.16, 0.34, 12, 4.0
LX, LY = 4.0, 5.0          # dönüş sahanlığı (X genişlik = kol genişliği, Y derinlik)
EXIT = 2.0
CH = 0.30                  # yanak, basamak çizgisinin üstünde
WALL_T = 0.45
K.reset()
root = K.root("stair_l_turn")
m_step = K.mat("M_concrete", (0.70, 0.68, 0.63))
m_nose = K.mat("M_concrete_dark", (0.55, 0.53, 0.50))
m_wall = K.mat("M_plaster", (0.88, 0.82, 0.70))
m_base = K.mat("M_stone", (0.52, 0.49, 0.45))
m_cap = K.mat("M_roof_tile", (0.72, 0.38, 0.22))
m_rail = K.mat("M_metal_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6)

hw = W / 2
RUN = N * T                # 4,08
Z1 = N * R                 # 1,92
TOP = 2 * Z1               # 3,84
WALL_TOP = TOP + 1.1   # çıkış eşiğinde de 1,1 m korkuluk yüksekliği


def flight(par, tag, z0, cheek_len, wall_y0, wall_y1, exit_len=0.0):
    """Yerel çerçevede bir kol: +Y'de çıkar, sol (-X) dış duvar, sağ (+X) yanak + korkuluk."""
    H.stair_mass(par, "%s_mass" % tag, N, R, T, -hw, hw, z0, m_step)
    for i in range(N):
        K.box(par, "nb_%s_nose%02d" % (tag, i), (0, i * T + 0.01, z0 + (i + 1) * R - 0.02), (W, 0.06, 0.04), m_nose)
    if exit_len > 0:
        K.box(par, "%s_exit" % tag, (0, RUN + exit_len / 2, (z0 + Z1) / 2), (W, exit_len, z0 + Z1), m_step)
        K.box(par, "nb_%s_exit_edge" % tag, (0, RUN + exit_len - 0.05, z0 + Z1 + 0.01), (W, 0.1, 0.02), m_nose)
    # dış istinat duvarı: taş örgü kaide (1 m) + sıva gövde + pervaz + kiremit başlık (yarım yuvarlak mahya)
    L = wall_y1 - wall_y0; yc = (wall_y0 + wall_y1) / 2; xc = -hw - WALL_T / 2
    K.courses(par, "nb_%s_wbase" % tag, (xc, yc, 0.5), (WALL_T, L, 1.0), m_base, m_nose, block=(0.7, 0.33), axis='Y', seed=7 + len(tag))
    K.box(par, "%s_wall" % tag, (xc, yc, WALL_TOP / 2), (WALL_T - 0.05, L, WALL_TOP), m_wall, col=True)
    K.box(par, "%s_wband" % tag, (xc, yc, 1.03), (WALL_T + 0.04, L, 0.06), m_nose)
    K.box(par, "%s_wcap" % tag, (xc, yc, WALL_TOP + 0.05), (WALL_T + 0.16, L, 0.1), m_cap)
    K.cyl(par, "nb_%s_wridge" % tag, (xc, yc, WALL_TOP + 0.1), 0.09, L, m_cap, segs=8, axis='Y')
    for k in range(int(L / 2.6)):
        y = wall_y0 + 1.3 + k * 2.6
        K.box(par, "nb_%s_wjoint%d" % (tag, k), (-hw - 0.012, y, (WALL_TOP + 1.06) / 2), (0.03, 0.03, WALL_TOP - 1.1), m_nose)
    # iç yanak: basamak burnu çizgisini CH üstten izler, kol bitince düz devam eder
    flat_end = cheek_len
    prof = [(0, 0), (0, z0 + CH), (RUN, z0 + Z1 + CH), (flat_end, z0 + Z1 + CH), (flat_end, 0)]
    K.side_prism(par, "%s_cheek" % tag, prof, hw, hw + 0.25, m_wall, col=True)
    capp = [(-0.03, z0 + CH), (-0.03, z0 + CH + 0.06), (RUN, z0 + Z1 + CH + 0.06), (flat_end + 0.03, z0 + Z1 + CH + 0.06),
            (flat_end + 0.03, z0 + Z1 + CH), (RUN, z0 + Z1 + CH)]
    K.side_prism(par, "%s_cheek_cap" % tag, capp, hw - 0.03, hw + 0.28, m_nose)
    K.courses(par, "nb_%s_cheek_base" % tag, (hw + 0.125, flat_end / 2, 0.25), (0.27, flat_end, 0.5), m_base, m_nose,
              block=(0.7, 0.25), axis='Y', seed=11 + len(tag))
    b = 0.06 + CH
    path = [(hw + 0.125, 0.15, z0 + b + 0.15 * R / T), (hw + 0.125, RUN, z0 + Z1 + b), (hw + 0.125, flat_end - 0.1, z0 + Z1 + b)]
    H.rail(par, tag + "_rail", path, m_rail, h=0.9, spacing=1.3, mids=(0.45,))
    H.rail_col(par, tag + "_railc", path, h=0.9, t=0.1)
    # yürüme çarpışması: basamak yerine rampa
    K.ramp_col(par, tag + "_ramp", -hw, hw, 0, RUN, z0, z0 + Z1)
    if exit_len > 0:
        K.box(par, tag + "_exitc", (0, RUN + exit_len / 2, (z0 + Z1) / 2), (W, exit_len, z0 + Z1), m_step).name = tag + "_exit-colonly"


# kol 1 (kök çerçevesi): dış duvar sahanlığın arkasına kadar uzanır; yanak sahanlığın açık 1 m kenarını da korur
flight(root, "f1", 0.0, RUN + 1.0 - 0.25, 0.0, RUN + LY + WALL_T)
# dönüş sahanlığı
K.box(root, "landing", (0, RUN + LY / 2, Z1 / 2), (LX, LY, Z1), m_step)
K.box(root, "nb_landing_edge", (0, RUN + 0.05, Z1 + 0.01), (LX, 0.1, 0.02), m_nose)
for k in range(1, 4):   # sahanlık döşeme derzi (ince çökük çizgi yerine hafif kabarık şerit)
    K.box(root, "nb_landing_joint%d" % k, (0, RUN + k * LY / 4, Z1 + 0.005), (LX, 0.03, 0.012), m_nose)
K.box(root, "land_c", (0, RUN + LY / 2, Z1 / 2), (LX, LY, Z1), m_step).name = "landing-colonly"
# kol 2: yerel +Y = dünya +X, yerel -X (dış) = dünya +Y (arka duvar)
f2 = H.empty(root, "flight2", (hw, RUN + LY - W / 2, 0), -math.pi / 2)
flight(f2, "f2", Z1, RUN + EXIT, -LX, RUN + EXIT, exit_len=EXIT)
# alt dikme (yanak başı): taş kaideli kare sütun
K.box(root, "newel", (hw + 0.125, 0.2, 0.6), (0.36, 0.4, 1.2), m_wall, col=True)
K.box(root, "newel_cap", (hw + 0.125, 0.2, 1.25), (0.44, 0.48, 0.1), m_cap)

# asılı parçalar (döngü animasyonu, tek aksiyon "stair_l_turn_loop"): sahanlık üstünde iki kağıt fener + korkulukta bez şerit
m_paper = K.mat("M_paper_lantern", (0.86, 0.30, 0.18), rough=0.7, emit=(0.32, 0.10, 0.04))
m_black = K.mat("M_lantern_black", (0.10, 0.10, 0.11), rough=0.6)
m_cloth = K.mat("M_cloth", (0.86, 0.84, 0.78), rough=0.9)
sw = H.Swing(root, "stair_l_turn")
hp = H.bracket(root, "brkA", (-hw, RUN + 2.0, WALL_TOP - 0.3), (1, 0, 0), m_rail)
sw.add("lanA", hp, H.lantern(root, "lanA", hp, m_paper, m_black, m_black), amp=(5, 3.5), cycles=(2, 1), phase=(0.0, 0.4))
hp = H.bracket(root, "brkB", (0.0, RUN + LY, WALL_TOP - 0.3), (0, -1, 0), m_rail)
sw.add("lanB", hp, H.lantern(root, "lanB", hp, m_paper, m_black, m_black), amp=(4, 5), cycles=(2, 1), phase=(1.7, 2.6))
H.hang_cloth(sw, root, "clothA", (hw + 0.125, RUN + 0.45, Z1 + CH + 0.06 + 0.9), m_cloth, m_black, axis='Y', off=(0.11, 0))
sw.build()

K.bevel_all(0.015)
H.no_bevel()
H.eval_tris(root)
K.finish(root, "stair_l_turn")
