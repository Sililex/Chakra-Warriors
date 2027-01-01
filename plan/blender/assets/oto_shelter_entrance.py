"""OTO simge yapısı: TARLA ALTI SIĞINAK GİRİŞİ + REZONANS ODASI AĞZI — cities2: "1'de ambarın arkasından çift dönüşle 4'teki
sığınağa in. 7 rezonans odası ... Tünel üstünde gerçek toprak tavan." spec2: "Oto yeraltı ayrı geometri."
Kaynak: refs/villages_small/oto/Otogakure_Hideout.png (toprağa oturan üçgen / A biçimli kiremitli giriş yapısı, iki eğimli
çatı yere iner, ortada kapı) + Orochimaru sığınakları (bazalt koridor, loş, mor).
Düzen: kuzeyde ayaklı pirinç ambarı (ambar arkası = giriş); A-çatılı giriş kulübesi (çatı yere iner, mahya Y, kapı kuzey
alnında). İçeride bazalt kuyu: ÇİFT DÖNÜŞLÜ iniş = 3 kol x 12 rıht (0,16 / 0,34), iki U sahanlığı, en dipte -5,76.
Dipten güneye 12 m bazalt tünel (2,6 m geniş, 2,6 m yüksek); tavan bazalt levha + üstünde 2,9 m GERÇEK TOPRAK ve pirinç seti
(tarla altı). Tünel sonunda rezonans odası ağzı: içe doğru daralan dört halkalı bazalt huni (ses odası), ötesinde kubbeli oda başı.
Tünel duvarı diplerinde ince ışık şeridi, mor bezler.
Hareket: giriş perdesi (mor), tünelde 3 mor bez, kuyuda fener.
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
import _small_kit as S

NAME = "oto_shelter_entrance"
K.reset()
root = K.root(NAME)
P = S.pal('oto')
P['roof'] = K.mat("M_roof_oto", (0.38, 0.34, 0.33), rough=0.8)
P['roof_rib'] = K.mat("M_roof_oto_rib", (0.27, 0.24, 0.24), rough=0.8)
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)

W, GAP = 1.2, 0.15
X0, Y0 = 0.0, 0.0                       # dip başlangıcı (1. kolun ayağı)
ZB = -5.76
RUN = 12 * 0.34
st = RK.stairs(root, "st", (X0, Y0), 0, W, ZB, 0.0, P, kind='stone', turn='U', rails=(False, True), fill=ZB - 0.3,
               m=P['basalt_lt'], m_side=P['basalt'])
ex, ey, ez = st['end']
print("STAIR_END", st['end'])
# ---------------------------------------------------------------- kuyu duvarları (bazalt) -5,76 .. 0
SX0, SX1 = X0 - W / 2 - 0.1, X0 + 2 * (W + GAP) + W / 2 + 0.1
SY0, SY1 = Y0 - 0.2, Y0 + RUN + W + 0.1
TW = 2.6
for nm, a0, a1, b0, b1 in (("w", SX0 - 0.5, SX0, SY0, SY1 + 2.5), ("e", SX1, SX1 + 0.5, SY0 - 0.5, SY1 + 2.5)):
    RK.block(root, "sh_" + nm, a0, a1, b0, b1, ZB - 0.3, 0.0, P['basalt'])
RK.block(root, "sh_s_r", X0 + TW / 2, SX1, SY0 - 0.5, SY0, ZB - 0.3, 0.0, P['basalt'])
RK.block(root, "sh_s_top", SX0, X0 + TW / 2, SY0 - 0.5, SY0, ZB + 2.6, 0.0, P['basalt'])
RK.block(root, "sh_floor", SX0, SX1, SY0 - 0.5, SY1 + 2.5, ZB - 0.3, ZB, P['basalt'])
# kuyunun kuzeyi: 3. kolun üstünden kapıya kadar düz zemin (0) — kuyunun üstünü kapatan döşeme (1. ve 2. kol üstü)
RK.block(root, "top_slab", SX0, X0 + W + GAP + W / 2 + 0.05, SY0, SY1, -0.3, 0.0, P['basalt_lt'])
RK.block(root, "top_land", SX0, SX1, SY1, SY1 + 2.5, -0.3, 0.0, P['basalt_lt'])
S.walk_col(root, "top_land", SX0, SX1, SY1, SY1 + 2.5, 0.0)
RK.rail(root, "top_rl", [(X0 + W + GAP + W / 2 + 0.05, SY0 + 0.1, 0.0), (X0 + W + GAP + W / 2 + 0.05, SY1, 0.0)], P, h=1.1, m=P['wood_dk'])
# ---------------------------------------------------------------- A çatılı giriş kulübesi (çatı yere iner)
AX0, AX1 = SX0 - 0.6, SX1 + 0.6
AY0, AY1 = SY0 - 0.6, SY1 + 2.5
AH = 4.2
xc = (AX0 + AX1) / 2; hx = (AX1 - AX0) / 2
for s in (-1, 1):
    ang = math.atan2(AH, hx)
    L = math.hypot(hx, AH)
    K.box(root, "aroof%d" % s, (xc + s * hx / 2, (AY0 + AY1) / 2, AH / 2), (L + 0.3, AY1 - AY0 + 0.6, 0.22), P['roof'], col=True, rot=(0, s * ang, 0))
    nr = 9
    for i in range(nr + 1):
        y = AY0 - 0.2 + (AY1 - AY0 + 0.4) * i / nr
        PH.beam(root, "arib%d_%d" % (s, i), (xc + s * (hx + 0.1), y, -0.05 + 0.15), (xc + s * 0.1, y, AH + 0.12), 0.1, 0.08, P['roof_rib'])
    PH.beam(root, "aeave%d" % s, (xc + s * (hx + 0.1), AY0 - 0.3, 0.12), (xc + s * (hx + 0.1), AY1 + 0.3, 0.12), 0.25, 0.25, P['stone_dk'])
PH.beam(root, "aridge", (xc, AY0 - 0.35, AH + 0.2), (xc, AY1 + 0.35, AH + 0.2), 0.4, 0.3, P['roof_rib'])
# alınlar: kuzey kapılı, güney kapalı
PH.front_prism(root, "agab_s", [(AX0 + 0.2, 0.0), (AX1 - 0.2, 0.0), (xc, AH - 0.2)], AY0 + 0.1, AY0 + 0.4, P['adobe'], col=True)
DX = ex
door_w, door_h = 1.4, 2.3
gab = [(AX0 + 0.2, 0.0), (DX - door_w / 2, 0.0), (DX - door_w / 2, door_h), (DX + door_w / 2, door_h), (DX + door_w / 2, 0.0), (AX1 - 0.2, 0.0), (xc, AH - 0.2)]
PH.front_prism(root, "agab_n", gab, AY1 - 0.3, AY1, P['adobe'], col=True)
RK.door_frame(root, "adf", DX, AY1 - 0.15, 0.0, door_w, door_h, P, t=0.3)
S.threshold(root, "athr", DX, AY1 + 0.02, 0.0, door_w, P, out=1, ground=0.0)
cur = A.cloth(root, "anoren", door_w, 0.8, 5, 2, [P['purple']], origin=(DX, AY1 + 0.08, door_h - 0.02), thick=0.006)
an.sheet("anor", cur, (DX - door_w / 2, AY1 + 0.08, door_h - 0.02), (DX + door_w / 2, AY1 + 0.08, door_h - 0.02), 0.8, cols=2, nseg=2, amp=8.0, k=1, lag=0.5)
K.box(root, "amark", (xc, AY1 + 0.03, AH - 1.3), (0.6, 0.04, 0.6), P['black'], rot=(0, math.radians(45), 0))
KK.hang_lantern(an, root, "slan", (X0 + W + GAP / 2, Y0 + RUN / 2, ZB + 4.6), P, r=0.15, h=0.4, phase=0.5)
PH.beam(root, "slan_bar", (SX0, Y0 + RUN / 2, ZB + 4.7), (SX1, Y0 + RUN / 2, ZB + 4.7), 0.08, 0.08, P['wood_dk'])
# ---------------------------------------------------------------- ambar (kuzeyde, ayaklı)
GX0, GX1, GY0, GY1 = AX1 + 1.5, AX1 + 6.5, AY1 + 0.5, AY1 + 4.0
for i, (x, y) in enumerate(((GX0, GY0), (GX1, GY0), (GX0, GY1), (GX1, GY1))):
    K.cyl(root, "gleg%d" % i, (x, y, 0.5), 0.14, 1.0, P['wood_dk'], segs=8, col=True)
    K.cyl(root, "grat%d" % i, (x, y, 1.0), 0.32, 0.06, P['stone'], segs=10)       # fare taşı
RK.block(root, "gbody", GX0 - 0.1, GX1 + 0.1, GY0 - 0.1, GY1 + 0.1, 1.05, 3.2, P['adobe'])
RK.roof(root, "groof", GX0 - 0.1, GX1 + 0.1, GY0 - 0.1, GY1 + 0.1, 3.2, P, axis='X', pitch=35, ov=0.5, kind='thatch')
grise = 1.85 * math.tan(math.radians(35))
for xx in (GX0 - 0.1, GX1 + 0.1):
    RK.gable_wall(root, "ggab%d" % int(xx), GY0 - 0.1, GY1 + 0.1, xx, 3.2, grise, P['adobe'], t=0.2, axis='Y')
K.box(root, "gdoor", ((GX0 + GX1) / 2, GY0 - 0.14, 2.05), (1.0, 0.06, 1.6), P['wood'])
PH.beam(root, "gladder", ((GX0 + GX1) / 2, GY0 - 1.3, 0.0), ((GX0 + GX1) / 2, GY0 - 0.2, 1.05), 0.5, 0.06, P['wood_lt'])
# ---------------------------------------------------------------- tünel (güney) + toprak tavan + tarla
TY1 = SY0 - 0.5
TY0 = TY1 - 12.0
ZT = ZB + 2.6
RK.block(root, "t_floor", X0 - TW / 2 - 0.5, X0 + TW / 2 + 0.5, TY0, TY1, ZB - 0.3, ZB, P['basalt'])
for s in (-1, 1):
    RK.block(root, "t_wall%d" % s, X0 + s * TW / 2 - (0.5 if s < 0 else 0.0), X0 + s * TW / 2 + (0.0 if s < 0 else 0.5), TY0, TY1, ZB, ZT, P['basalt'])
    for k in range(5):      # kemer kaburgaları
        y = TY1 - 1.2 - k * 2.4
        K.box(root, "t_rib%d_%d" % (s, k), (X0 + s * (TW / 2 - 0.08), y, (ZB + ZT) / 2), (0.16, 0.4, ZT - ZB), P['basalt_lt'])
    PH.beam(root, "t_glow%d" % s, (X0 + s * (TW / 2 - 0.03), TY0 + 0.2, ZB + 0.07), (X0 + s * (TW / 2 - 0.03), TY1, ZB + 0.07), 0.03, 0.03, P['glow_low'])
RK.block(root, "t_ceil", X0 - TW / 2 - 0.5, X0 + TW / 2 + 0.5, TY0, TY1, ZT, ZT + 0.35, P['basalt_lt'])
RK.block(root, "t_earth", X0 - TW / 2 - 2.0, X0 + TW / 2 + 2.0, TY0, TY1, ZT + 0.35, -0.15, P['earth'])
RK.block(root, "t_paddy", X0 - TW / 2 - 2.0, X0 + TW / 2 + 2.0, TY0, TY1, -0.15, 0.0, P['paddy'])
for k in range(3):
    S.plant(root, NAME, "flora_tarla_seti_A", (X0, TY1 - 2.2 - k * 3.8, 0.0), rot=math.pi / 2, scale=1.0)
for k in range(3):
    y = TY1 - 2.4 - k * 3.6
    c = A.cloth(root, "tcl%d" % k, 0.9, 1.6, 2, 4, [P['purple']], origin=(0, 0, 0), thick=0.006)
    from mathutils import Matrix as _M
    xw = X0 - TW / 2 + 0.06
    c.data.transform(_M.Translation((xw, y, ZT - 0.25)) @ _M.Rotation(math.radians(90), 4, 'Z'))
    an.sheet("tcl%d" % k, c, (xw, y - 0.45, ZT - 0.25), (xw, y + 0.45, ZT - 0.25), 1.6, cols=2, nseg=3, amp=3.0, k=1, lag=0.5, col_lag=0.6 + k)
# ---------------------------------------------------------------- rezonans odası ağzı (içe daralan halkalar) + oda başı
MY = TY0
for i in range(4):
    r_in = 2.0 - i * 0.15
    y = MY - 0.15 - i * 0.45
    o = A.lathe(root, "horn%d" % i, [(r_in, 0.0), (2.45, 0.0), (2.45, 0.32), (r_in, 0.32), (r_in, 0.0)], P['basalt_lt'] if i % 2 == 0 else P['basalt'],
                segs=20, center=(0, 0, 0), cap=False, col=True)
    o.rotation_euler = (math.radians(90), 0, 0)
    o.location = (X0, y + 0.3, ZB + 1.4)
RK.block(root, "mouth_wall", X0 - 3.5, X0 + 3.5, MY - 2.2, MY, ZB - 0.3, ZB + 0.0, P['basalt'])
RK.block(root, "mouth_face_top", X0 - 3.5, X0 + 3.5, MY - 0.3, MY, ZB + 3.6, ZT + 0.35, P['basalt'])
for s in (-1, 1):
    RK.block(root, "mouth_face%d" % s, X0 + s * 2.2 - (1.3 if s < 0 else 0.0), X0 + s * 2.2 + (0.0 if s < 0 else 1.3), MY - 0.3, MY, ZB, ZB + 3.6, P['basalt'])
# kubbeli oda başı (yarım kubbe, ağzın ötesinde)
RO = 5.0
A.lathe(root, "dome", [(RO, 0.0)] + [(RO * math.cos(math.pi / 2 * k / 6), 4.2 * math.sin(math.pi / 2 * k / 6)) for k in range(1, 7)], P['basalt'], segs=20, center=(X0, MY - 2.2 - RO, ZB), cap=False, col=True)
RK.block(root, "room_floor", X0 - RO, X0 + RO, MY - 2.2 - 2 * RO, MY - 2.2, ZB - 0.3, ZB, P['basalt_lt'])
S.walk_col(root, "room", X0 - RO, X0 + RO, MY - 2.2 - 2 * RO, MY, ZB)
K.ramp_col(root, "mouth_ramp", X0 - 1.0, X0 + 1.0, MY - 2.2, MY, ZB, ZB, thick=0.3)

RK.figure(cx, "fig_door", DX + 1.5, AY1 + 1.5, 0.0)
RK.figure(cx, "fig_tunnel", X0, TY1 - 5.0, ZB)
RK.figure(cx, "fig_stair", X0 + W + GAP, Y0 + 2.0, ZB + 2.2)
RK.finish(root, NAME, an, view=(150, 26), zoom=0.85, details=(
    ("detail_entry", (DX - 5.0, AY1 + 8.5, 2.6), (xc + 1.0, AY1, 1.8), 32),
))
from mathutils import Vector as _V
for o in root.children_recursive:
    if o.type != 'MESH':
        continue
    zs = [(o.matrix_world @ _V(c)).z for c in o.bound_box]
    nm = o.name
    if min(zs) > -0.4 or nm.startswith(("t_earth", "t_paddy", "t_ceil", "top_slab", "sh_e", "mouth_face_top", "t_wall1")) or "M_earth" in nm or "M_paddy" in nm:
        o.hide_render = True
for o in bpy.data.objects:
    if o.name.startswith("_ctx_g"):
        o.hide_render = True
RK.detail_shot(root, NAME, "cutaway", (14.0, -16.0, 6.0), (0.0, -4.0, -3.5), lens=22)
