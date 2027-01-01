"""Konoha çatı su deposu: bantlı silindir tank, hafif kubbe kapak + menhol kapağı + havalandırma şapkası, çatıdan yükselip tepeden giren dolum borusu, çelik ayak
çerçevesi (4 ayak + çapraz bağ), tank dibinden çıkıp çatıya inen besleme/dağıtım borusu (vana ile), tepeden inen taşma
borusu (ucu çatıda süzgece döker), kapağa çıkan ahşap-çelik merdiven + tepe korkuluğu.
Kaynak: refs/konoha/_sheet.jpg (çatı silindirleri: açık gri-mavi gövde, yatay bantlar, düz kapak), shop_Ichiraku_Ramen.png
arka plan tankları. Orijin = çatı yüzeyi, ayak çerçevesi ortası. Çarpışma: tank gövdesi + ayaklar (-col).
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _prop_anim as A

NAME = "water_tank"
K.reset()
root = K.root(NAME)
m_tank = K.mat("M_tank_metal", (0.72, 0.76, 0.78), rough=0.5, metal=0.3)
m_band = K.mat("M_tank_band", (0.52, 0.56, 0.60), rough=0.5, metal=0.4)
m_steel = K.mat("M_metal_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6)
m_pipe = K.mat("M_pipe_rust", (0.50, 0.36, 0.26), rough=0.6, metal=0.4)
m_conc = K.mat("M_concrete", (0.70, 0.68, 0.63))
m_wood = K.mat("M_wood_dark", (0.36, 0.24, 0.15))

R, TH, LEG = 1.0, 1.9, 0.7
Z0 = LEG + 0.08                         # tank tabanı
# beton kaideler + çelik ayak çerçevesi
for sx in (-1, 1):
    for sy in (-1, 1):
        x, y = sx * 0.62, sy * 0.62
        K.box(root, "pad%d%d" % (sx, sy), (x, y, 0.05), (0.26, 0.26, 0.1), m_conc, col=True)
        K.box(root, "leg%d%d" % (sx, sy), (x, y, (LEG + 0.1) / 2 + 0.05), (0.09, 0.09, LEG), m_steel, col=True)
for k, (p0, p1) in enumerate((((-0.62, -0.62, 0.15), (0.62, -0.62, LEG)), ((0.62, -0.62, 0.15), (-0.62, -0.62, LEG)),
                               ((-0.62, 0.62, 0.15), (0.62, 0.62, LEG)), ((0.62, 0.62, 0.15), (-0.62, 0.62, LEG)),
                               ((-0.62, -0.62, 0.15), (-0.62, 0.62, LEG)), ((0.62, -0.62, 0.15), (0.62, 0.62, LEG)))):
    A.pipe(root, "xbrace%d" % k, p0, p1, 0.018, m_steel, segs=6)
K.box(root, "deck", (0, 0, LEG + 0.12), (1.5, 1.5, 0.08), m_steel)
for i in range(-2, 3):     # tank oturma kirişleri
    K.box(root, "joist%d" % i, (i * 0.32, 0, LEG + 0.04), (0.07, 1.5, 0.08), m_steel)
# tank gövdesi + bantlar + kapak
K.cyl(root, "tank", (0, 0, Z0 + TH / 2), R, TH, m_tank, segs=28, col=True)
for i in range(4):
    K.cyl(root, "band%d" % i, (0, 0, Z0 + 0.12 + i * (TH - 0.24) / 3), R + 0.025, 0.07, m_band, segs=28)
A.lathe(root, "roof", [(R + 0.04, Z0 + TH), (R + 0.04, Z0 + TH + 0.05), (R * 0.7, Z0 + TH + 0.17), (0.3, Z0 + TH + 0.22), (0.0, Z0 + TH + 0.23)], m_band, segs=28)
K.box(root, "hatch", (0.42, 0, Z0 + TH + 0.17), (0.5, 0.5, 0.08), m_tank, rot=(0, -0.2, 0))
K.box(root, "hatch_handle", (0.5, 0, Z0 + TH + 0.23), (0.04, 0.2, 0.03), m_steel, rot=(0, -0.2, 0))
K.cyl(root, "vent", (-0.35, 0.2, Z0 + TH + 0.32), 0.05, 0.25, m_pipe, segs=10)
A.lathe(root, "vent_cap", [(0.12, Z0 + TH + 0.44), (0.0, Z0 + TH + 0.52)], m_band, segs=10)
# besleme/dağıtım borusu: tank dibi -> aşağı -> çatıya girer (çatı geçiş flanşı)
A.pipe(root, "out_drop", (0.25, -0.2, Z0 + 0.02), (0.25, -0.2, 0.25), 0.05, m_pipe, segs=10)
A.pipe(root, "out_run", (0.25, -0.2, 0.25), (0.25, -1.2, 0.25), 0.05, m_pipe, segs=10)
A.pipe(root, "out_down", (0.25, -1.2, 0.25), (0.25, -1.2, -0.05), 0.05, m_pipe, segs=10)
K.cyl(root, "out_flange", (0.25, -1.2, 0.02), 0.11, 0.04, m_steel, segs=12)
K.cyl(root, "valve", (0.25, -0.75, 0.25), 0.075, 0.12, m_steel, segs=10, axis='Y')
A.pipe(root, "valve_stem", (0.25, -0.75, 0.3), (0.25, -0.75, 0.42), 0.012, m_steel, segs=5)
K.cyl(root, "valve_wheel", (0.25, -0.75, 0.43), 0.08, 0.015, m_pipe, segs=12)
# taşma borusu: tepeden çıkar, gövde boyunca iner, çatıda beton süzgeç kutusuna döker
TOPZ = Z0 + TH - 0.12
A.pipe(root, "of_out", (-R + 0.05, 0, TOPZ), (-R - 0.18, 0, TOPZ), 0.035, m_pipe, segs=8)
A.pipe(root, "of_down", (-R - 0.18, 0, TOPZ), (-R - 0.18, 0, 0.22), 0.035, m_pipe, segs=8)
for z in (0.9, 1.9):
    K.box(root, "of_clamp%d" % int(z * 10), (-R - 0.09, 0, z), (0.2, 0.05, 0.04), m_steel)
K.box(root, "drain_box", (-R - 0.18, 0, 0.08), (0.3, 0.3, 0.16), m_conc, col=True)
K.box(root, "drain_grate", (-R - 0.18, 0, 0.165), (0.22, 0.22, 0.01), m_steel)
# dolum borusu (pompadan gelir): çatıdan çıkar, gövde yanında yükselir, tepeden tanka girer (içte şamandıralı vana)
ix, iy = 0.78, -0.78
A.pipe(root, "in_rise", (ix, iy, -0.05), (ix, iy, Z0 + TH + 0.24), 0.03, m_pipe, segs=8)
A.pipe(root, "in_elbow", (ix, iy, Z0 + TH + 0.24), (0.55, -0.55, Z0 + TH + 0.24), 0.03, m_pipe, segs=8)
A.pipe(root, "in_enter", (0.55, -0.55, Z0 + TH + 0.24), (0.55, -0.55, Z0 + TH - 0.02), 0.03, m_pipe, segs=8)
K.cyl(root, "in_flange", (ix, iy, 0.02), 0.08, 0.04, m_steel, segs=10)
for z in (0.5, 1.5, 2.4):
    K.box(root, "in_clamp%d" % int(z * 10), ((ix + 0.7) / 2, (iy - 0.7) / 2, z), (0.12, 0.12, 0.04), m_steel)
# merdiven (+Y yanında, kapağa çıkar) + tepe tutamak halkası
LX = 0.0; LY = R + 0.18
for sx in (-1, 1):
    A.pipe(root, "lad_rail%d" % sx, (LX + sx * 0.2, LY, 0.0), (LX + sx * 0.2, LY, Z0 + TH + 0.5), 0.022, m_steel, segs=6)
    A.pipe(root, "lad_arm%d" % sx, (LX + sx * 0.2, LY, Z0 + TH + 0.0), (LX + sx * 0.2, R - 0.05, Z0 + TH + 0.0), 0.016, m_steel, segs=5)
    A.pipe(root, "lad_arm_b%d" % sx, (LX + sx * 0.2, LY, Z0 + 0.4), (LX + sx * 0.2, R - 0.05, Z0 + 0.4), 0.016, m_steel, segs=5)
n = int((Z0 + TH + 0.3) / 0.3)
for i in range(1, n + 1):
    A.pipe(root, "rung%d" % i, (LX - 0.2, LY, i * 0.3), (LX + 0.2, LY, i * 0.3), 0.014, m_steel, segs=5)
A.pipe(root, "lad_top", (LX - 0.2, LY, Z0 + TH + 0.5), (LX + 0.2, LY, Z0 + TH + 0.5), 0.022, m_steel, segs=6)
K.bevel_all(0.01)
K.finish(root, NAME)
