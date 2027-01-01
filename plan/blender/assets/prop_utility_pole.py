"""Elektrik / telgraf hattı açıklığı: iki ahşap direk (14 m ara), her birinde travers + 3 porselen izolatör, aralarında
sarkık 3 enerji teli + alçakta 1 telefon teli. Hat uçta kesik kalmaz: her iki direk "son direk" (dead-end) — teller
dış yandaki gergi izolatörlerine bağlanır, direği dışa doğru gergi teli (guy) yere gömülü beton ankraja çeker.
Akım yolu: B direğinde yer altı hattı borudan çıkar, kablo başlıklarıyla tellere bağlanır -> açıklık -> A direğinde iniş
telleri trafoya -> trafodan direk boyunca inen kablo yer altı borusuna girer. Telefon teli iki uçta uç kutusuna iner.
Direklerde basamak civataları. Kaynak: Konoha sokak direkleri ve telleri (refs/konoha_kat/_sheet.jpg sol alt: çatılar
üstünden geçen kalın teller; refs/konoha/_sheet.jpg Hokage binası önü direk). Orijin = iki direk ortası zemin (X ekseni).
Çarpışma: direkler + ankrajlar (-col); teller yok.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _prop_anim as A
from mathutils import Vector as V

NAME = "utility_pole"
K.reset()
root = K.root(NAME)
m_pole = K.mat("M_wood_pole", (0.40, 0.30, 0.22), rough=0.9)
m_arm = K.mat("M_wood_dark", (0.36, 0.24, 0.15))
m_ins = K.mat("M_porcelain", (0.92, 0.92, 0.90), rough=0.25)
m_wire = K.mat("M_cable_black", (0.06, 0.06, 0.06), rough=0.5)
m_steel = K.mat("M_metal_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6)
m_trafo = K.mat("M_trafo_grey", (0.55, 0.58, 0.60), rough=0.5, metal=0.4)
m_conc = K.mat("M_concrete", (0.70, 0.68, 0.63))

HALF, PH, XA = 7.0, 8.0, 7.1
YS = (-0.7, 0.0, 0.7)
pts = {}
for sx in (-1, 1):
    x = sx * HALF
    A.lathe(root, "pole%d" % sx, [(0.15, -0.0), (0.12, PH), (0.0, PH + 0.04)], m_pole, segs=12, center=(x, 0, 0)).name = "pole%d-col" % sx
    K.cyl(root, "collar%d" % sx, (x, 0, 0.05), 0.2, 0.1, m_conc, segs=12)
    K.box(root, "xarm%d" % sx, (x, 0, XA), (0.1, 1.8, 0.1), m_arm)
    for sy in (-1, 1):
        A.pipe(root, "xbrace%d%d" % (sx, sy), (x, 0, XA - 0.6), (x, sy * 0.6, XA - 0.04), 0.02, m_steel, segs=5)
    for k in range(10):   # basamak civataları
        z = 2.2 + k * 0.45
        a = (k % 2) * math.pi
        A.pipe(root, "step%d_%d" % (sx, k), (x, 0, z), (x + 0.32 * math.cos(a) * 0.0, 0.32 * (1 if k % 2 else -1), z), 0.012, m_steel, segs=4)
    for y in YS:
        # dead-end: iç yönde (+ öbür direğe) gergi izolatörü yatay, travers ucunda göz civatası
        inner = -sx
        eye = V((x + inner * 0.07, y, XA))
        A.pipe(root, "eye%d_%d" % (sx, int(y * 10)), (x, y, XA), tuple(eye), 0.012, m_steel, segs=4)
        for j in range(3):   # disk izolatör dizisi
            c = eye + V((inner * (0.06 + j * 0.07), 0, 0))
            K.cyl(root, "disc%d_%d_%d" % (sx, int(y * 10), j), tuple(c), 0.06, 0.025, m_ins, segs=10, axis='X')
        end = eye + V((inner * 0.24, 0, 0))
        A.pipe(root, "ins_rod%d_%d" % (sx, int(y * 10)), tuple(eye), tuple(end), 0.008, m_steel, segs=4)
        pts[(sx, y)] = end
    # telefon teli: alçakta tek kol + izolatör
    K.box(root, "tel_arm%d" % sx, (x - sx * 0.2, 0, 5.6), (0.4, 0.06, 0.06), m_arm)
    K.cyl(root, "tel_ins%d" % sx, (x - sx * 0.38, 0, 5.68), 0.035, 0.1, m_ins, segs=8)
    pts[(sx, "tel")] = V((x - sx * 0.38, 0, 5.74))
    # gergi teli: travers hizasından dışa, yere gömülü ankraja
    anc = V((x + sx * 3.2, 0, 0))
    A.pipe(root, "guy%d" % sx, (x + sx * 0.12, 0, XA - 0.15), tuple(anc + V((0, 0, 0.25))), 0.009, m_steel, segs=4)
    A.pipe(root, "guy_rod%d" % sx, tuple(anc + V((0, 0, 0.25))), tuple(anc + V((-sx * 0.1, 0, -0.05))), 0.015, m_steel, segs=5)
    K.box(root, "anchor%d" % sx, tuple(anc + V((-sx * 0.12, 0, 0.04))), (0.35, 0.35, 0.1), m_conc, col=True)
    K.box(root, "guy_guard%d" % sx, tuple(anc + V((-sx * 0.18, 0, 1.0))), (0.06, 0.06, 1.6), m_trafo, rot=(0, -sx * math.atan2(3.2, XA), 0))
# teller (sarkık)
for y in YS:
    A.sag_rope(root, "wire%d" % int(y * 10), tuple(pts[(-1, y)]), tuple(pts[(1, y)]), 0.35, 0.011, m_wire, n=28, segs=5)
A.sag_rope(root, "telwire", tuple(pts[(-1, "tel")]), tuple(pts[(1, "tel")]), 0.3, 0.009, m_wire, n=28, segs=5)
# A direğinde (-X) trafo + iniş telleri + yer altına inen kablo
TX = -HALF
K.box(root, "trafo_bracket", (TX + 0.15, 0, 5.0), (0.2, 0.2, 0.5), m_steel)
K.cyl(root, "trafo", (TX + 0.42, 0, 4.9), 0.24, 0.8, m_trafo, segs=14)
A.lathe(root, "trafo_lid", [(0.25, 5.3), (0.2, 5.38), (0.0, 5.4)], m_trafo, segs=14, center=(TX + 0.42, 0, 0))
for k, y in enumerate((-0.7, 0.7)):
    K.cyl(root, "bushing%d" % k, (TX + 0.42 + (k - 0.5) * 0.18, 0, 5.47), 0.03, 0.14, m_ins, segs=8)
    A.tube(root, "drop%d" % k, [pts[(-1, y)] + V((0.12, 0, 0)), V((TX + 0.5, y * 0.5, 6.4)), V((TX + 0.42 + (k - 0.5) * 0.18, 0, 5.55))], 0.007, m_wire, segs=4)
cable = [V((TX + 0.42, 0.25, 4.5)), V((TX + 0.18, 0.17, 4.3))] + [V((TX + 0.14, 0.15, z)) for z in (3.8, 2.8, 1.8, 0.9, 0.3)]
A.tube(root, "down_cable", cable, 0.02, m_wire, segs=6)
A.pipe(root, "riser", (TX + 0.14, 0.15, 2.4), (TX + 0.14, 0.15, -0.05), 0.04, m_steel, segs=8)   # koruma borusu yere girer
# B direği (+X) = besleme (riser) direği: yer altı hattı koruma borusuyla direğe çıkar, kablo başlıklarından (pothead)
# kısa atlama telleriyle üç tele bağlanır -> hat yer altından gelir, A'daki trafoya gider, oradan yine yer altına iner
BX = HALF
A.pipe(root, "riserB", (BX - 0.16, -0.15, -0.05), (BX - 0.16, -0.15, XA - 0.9), 0.05, m_steel, segs=8)
for z in (1.5, 3.5, 5.2):
    K.box(root, "riserB_clamp%d" % int(z), (BX - 0.08, -0.15, z), (0.16, 0.12, 0.05), m_steel)
K.box(root, "pothead_bracket", (BX - 0.3, 0, XA - 0.8), (0.08, 1.5, 0.08), m_steel)
A.pipe(root, "pothead_arm", (BX, 0, XA - 0.8), (BX - 0.3, 0, XA - 0.8), 0.03, m_steel, segs=6)
for y in YS:
    K.cyl(root, "pothead%d" % int(y * 10), (BX - 0.3, y, XA - 0.67), 0.05, 0.18, m_ins, segs=8)
    A.tube(root, "pcable%d" % int(y * 10), [V((BX - 0.16, -0.15, XA - 0.9)), V((BX - 0.3, y * 0.6, XA - 0.92)), V((BX - 0.3, y, XA - 0.77))], 0.012, m_wire, segs=4)
    A.tube(root, "pjump%d" % int(y * 10), [V((BX - 0.3, y, XA - 0.57)), V((BX - 0.3, y, XA - 0.3)), pts[(1, y)] + V((0, 0, 0))], 0.008, m_wire, segs=4)
# telefon teli: iki uçta direk boyunca inip uç kutusuna (bağlantı kutusu) girer, kutudan yer altına boru
for sx in (-1, 1):
    x = sx * HALF
    p = pts[(sx, "tel")]
    A.tube(root, "tel_down%d" % sx, [p, V((x - sx * 0.2, 0.17, 5.5)), V((x - sx * 0.05, 0.17, 5.2)), V((x - sx * 0.05, 0.17, 2.9))], 0.007, m_wire, segs=4)
    K.box(root, "tel_box%d" % sx, (x - sx * 0.05, 0.22, 2.7), (0.18, 0.12, 0.3), m_trafo)
    A.pipe(root, "tel_conduit%d" % sx, (x - sx * 0.05, 0.22, 2.55), (x - sx * 0.05, 0.22, -0.05), 0.02, m_steel, segs=6)
K.bevel_all(0.006)
K.finish(root, NAME)
