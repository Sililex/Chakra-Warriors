"""Bakır konik çatılı kule (B-Ki4, Kiri K2): 3,2 m yarıçaplı tuğla silindir (15 m), yeşil bakır (patina) konik çatı
(35°, dikişli bakır şeritler, saçak halkası, tepede şiş + top), dışında sarmal taş merdiven: 6 kol x 12 rıht (0,16 / 0,34
yürüme çizgisinde), kollar arası 2,4 m sahanlık, duvardan demir konsollu basamaklar, dış kenarda sarmal korkuluk;
11,52 m'de kuleyi saran galeri (son kolun üstü açık) + kapı. Zemin kapısında ve galeride fener sallanır.
Kaynak: DUNYA_PLANI §4.2 K2 (iğnelere yaslı kuleler, yeşil bakır konik çatı A-R5, A-M4 sarmal merdiven),
köyler/Current_Kirigakure.webp (silindir kule gövdesi, tuğla örgü, yarık pencere). Orijin = kule merkezi zemin.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
from mathutils import Vector

NAME = "kiri_copper_tower"
K.reset()
root = K.root(NAME)
p = KK.pal()
KK.lantern_mat_paper_glow(p)
an = KK.Anim(root, NAME)

R = 3.2
H = 15.0
SW = 1.2                      # merdiven genişliği
RI, RO = R + 0.12, R + 0.12 + SW
RW = (RI + RO) / 2            # yürüme çizgisi
RS, TS = 0.16, 0.34
NF = 6
A0 = math.radians(-100)       # ilk basamağın açısı (ön kapının yanında)
KK.drum(root, "tower", 0, 0, R, 0.0, H, p["brick"], segs=32)
KK.ring(root, "plinth", 0, 0, R - 0.05, R + 0.12, 0.0, 0.5, p["stone_dk"], segs=32, col=True)
KK.ring(root, "top_band", 0, 0, R - 0.05, R + 0.1, H - 0.5, H, p["stone"], segs=32)
# ---------------- bakır konik çatı
OV = 0.7
RR = R + OV
rise = RR * math.tan(math.radians(35))
cone = A.lathe(root, "roof", [(RR, H - 0.1), (RR, H + 0.05), (0.0, H + 0.05 + rise)], p["copper"], segs=32, cap=False, smooth=False)
cone.name = "roof-col"
KK.ring(root, "eave_ring", 0, 0, RR - 0.05, RR + 0.08, H - 0.2, H + 0.08, p["copper_dk"], segs=32)
ribs = []
for k in range(24):
    a = 2 * math.pi * k / 24
    d = Vector((math.cos(a), math.sin(a), 0))
    b0 = d * (RR - 0.02) + Vector((0, 0, H + 0.1))
    b1 = Vector((0, 0, H + 0.05 + rise)) + d * 0.25 + Vector((0, 0, -0.15))
    ribs.append(PH.beam(root, "rib%d" % k, b0, b1, 0.05, 0.06, p["copper_dk"]))
KK.merge(root, "roof_ribs", ribs)
tz = H + 0.05 + rise
fin = [K.cyl(root, "fin_base", (0, 0, tz + 0.1), 0.18, 0.3, p["copper_dk"], segs=10),
       K.cyl(root, "fin_rod", (0, 0, tz + 0.9), 0.04, 1.4, p["iron"], segs=6)]
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16, segments=10, ring_count=6, location=(0, 0, tz + 1.0))
s = bpy.context.object
for c_ in s.users_collection:
    c_.objects.unlink(s)
s.name = "fin_ball"; s.data.materials.append(p["copper"]); K._link(s, root); fin.append(s)
KK.merge(root, "finial", fin)
# ---------------- sarmal merdiven
steps, brk, ang = [], [], A0
z = 0.0
rail_pts = []
land_objs = []
def pt(r, a, zz):
    return Vector((r * math.cos(a), r * math.sin(a), zz))
first = True
for f in range(NF):
    for i in range(12):
        da = TS / RW
        ac = ang + da / 2
        zt = z + (i + 1) * RS
        L_out = TS * RO / RW + 0.03
        o = K.box(root, "step%d_%d" % (f, i), pt(RW, ac, zt - 0.08), (SW, L_out, 0.16), p["stone"], rot=(0, 0, ac))
        steps.append(o)
        # konsol: duvardan basamak altına demir
        brk.append(PH.beam(root, "cb%d_%d" % (f, i), pt(R, ac, zt - 0.55), pt(RW + 0.2, ac, zt - 0.17), 0.06, 0.06, p["iron"]))
        e = PH.empty(root, "sr%d_%d" % (f, i), pt(RW, ac, 0), ac)
        K.ramp_col(e, "sramp%d_%d" % (f, i), -SW / 2, SW / 2, -TS / 2 - 0.01, TS / 2 + 0.01, zt - RS, zt + 0.01)
        rail_pts.append(pt(RO - 0.06, ang, zt - RS))
        ang += da
    z += 12 * RS
    rail_pts.append(pt(RO - 0.06, ang, z))
    if f < NF - 1:
        la = 2.4 / RW
        pts2 = [(RI * math.cos(ang + la * t / 6), RI * math.sin(ang + la * t / 6)) for t in range(7)] + \
               [(RO * math.cos(ang + la * t / 6), RO * math.sin(ang + la * t / 6)) for t in range(6, -1, -1)]
        land_objs.append(K.poly_prism(root, "land%d" % f, pts2, z - 0.2, z, p["stone"], col=True))
        for t in (0.25, 0.75):
            brk.append(PH.beam(root, "lb%d_%d" % (f, int(t * 4)), pt(R, ang + la * t, z - 0.8), pt(RO - 0.1, ang + la * t, z - 0.2), 0.07, 0.07, p["iron"]))
        for t in range(1, 7):
            rail_pts.append(pt(RO - 0.06, ang + la * t / 6, z))
        ang += la
KK.merge(root, "steps", steps)
KK.merge(root, "brackets", brk)
GZ = z
# ---------------- galeri (son kolun üstü açık) + kapı
last_span = 12 * TS / RW
g0 = ang                       # galeri, son kolun bittiği açıdan başlar
g1 = ang + 2 * math.pi - last_span - 0.25
ng = 28
pts2 = [(RI * math.cos(g0 + (g1 - g0) * t / ng), RI * math.sin(g0 + (g1 - g0) * t / ng)) for t in range(ng + 1)] + \
       [(RO * math.cos(g0 + (g1 - g0) * t / ng), RO * math.sin(g0 + (g1 - g0) * t / ng)) for t in range(ng, -1, -1)]
K.poly_prism(root, "gallery", pts2, GZ - 0.2, GZ, p["stone"], col=True)
gb = []
for t in range(0, ng + 1, 4):
    a = g0 + (g1 - g0) * t / ng
    gb.append(PH.beam(root, "gb%d" % t, pt(R, a, GZ - 0.9), pt(RO - 0.1, a, GZ - 0.2), 0.07, 0.07, p["iron"]))
KK.merge(root, "gallery_brk", gb)
gpath = [pt(RO - 0.06, g0 + (g1 - g0) * t / ng, GZ) for t in range(ng + 1)] + [pt(RI + 0.02, g1, GZ)]
PH.rail(root, "grail", gpath, p["iron"], h=1.1, spacing=1.2, col=False)
PH.rail_col(root, "grailc", gpath, h=1.1)
srail = rail_pts + [pt(RO - 0.06, ang, GZ)]
PH.rail(root, "srail", srail, p["iron"], h=1.0, spacing=1.0, col=False, mids=(0.5,))
PH.rail_col(root, "srailc", srail, h=1.0)
ad = g0 + 0.9
KK.door(root, "gdoor", R * math.cos(ad), R * math.sin(ad), GZ, ad + math.pi / 2, p, w=0.95, h=2.1)
d0 = A0 - 0.5
KK.door(root, "door", R * math.cos(d0), R * math.sin(d0), 0.0, d0 + math.pi / 2, p, w=1.1)
# yarık pencereler: merdivenin geçtiği yükseklikte, sarmalı izleyen
def skip(a):
    return False
win = []
for f in range(NF + 1):
    for j in range(3):
        a = A0 + 1.3 + f * 1.64 + j * 2.1
        zz = 2.3 + f * 1.92 + j * 0.3
        if zz > H - 1.5:
            continue
        d = Vector((math.cos(a), math.sin(a), 0))
        win.append(K.box(root, "w%d_%d" % (f, j), Vector((0, 0, zz)) + d * (R - 0.04), (0.5, 0.16, 0.9), p["glass"], rot=(0, 0, a + math.pi / 2)))
        win.append(K.box(root, "ws%d_%d" % (f, j), Vector((0, 0, zz - 0.5)) + d * (R + 0.03), (0.7, 0.12, 0.08), p["stone_dk"], rot=(0, 0, a + math.pi / 2)))
KK.merge(root, "windows", win)
# ---------------- fenerler
h1 = PH.bracket(root, "lb_door", pt(R, d0 - 0.35, 2.7), (math.cos(d0 - 0.35), math.sin(d0 - 0.35), 0), p["iron"], reach=0.45)
KK.hang_lantern(an, root, "lant0", h1, p, phase=0.2)
h2 = PH.bracket(root, "lb_gal", pt(R, ad + 0.4, GZ + 2.6), (math.cos(ad + 0.4), math.sin(ad + 0.4), 0), p["iron"], reach=0.5)
KK.hang_lantern(an, root, "lant1", h2, p, phase=1.9)
KK.moss_skirt(root, "moss", 0, 0, R + 0.12, 0.0, 1.4, 6, p["moss"], segs=32)

an.build()
KK.finish(root, NAME, an, view=(30, 12), zoom=0.6, aim=(0, 0, 9))
