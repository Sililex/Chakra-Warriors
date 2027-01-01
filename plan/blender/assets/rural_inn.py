"""Kırsal kit: INN (yol hanı) — kit.csv: kotlar 0 / 0,48 / 3,84; "Yük avlusu -> veranda -> iç balkon. Yolcu kapısına arka eğimli
yol da gelir." Model: "14x9x8 U kütle; yük yanı açık, çatı altında kesintisiz kiriş, iki bez fener."
Kot noktaları: L0 (-8, -8, 0) yük avlusu; L1 (0, -4, 0,48) veranda (avludan 3 rıht); L2 (0, 2, 3,84) iç balkon (21 rıht).
Düzen: U kütle 14 x 9, açık ağız önde (-Y). U'nun içi 0,48 kotlu ahşap veranda (önden 3 rıht, iki yanında bez fener);
sol kanadın zemin katı yük yanı: duvarsız, avluya (0) açık, el arabası + sandıklar; sağ kanat merdiven holü: veranda
kotundan U dönüşlü iç merdiven (11 + 10 rıht) 3,84'teki galeriye; galeri sağ kanat iç yüzünden arka kanadın girintili iç
balkonuna dolaşır (korkuluk 1,05). Arka kanadın arka kapısına 1:12 eğimli yol (5,8 m) iner. Çatı altında U'yu saran
kesintisiz saçak kirişi. Hareket: iki kağıt-bez fener (paper_lantern), arka kapı perdesi, balkonda asılı bez.
Varyant: orman (temel) / kar (dik çatı, kar, koyu kütük) / kaya (alçak arduvaz çatı, taş zemin kat).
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
NAME = RK.asset_name("inn", V, 'orman')
K.reset()
root = K.root(NAME)
P = RK.pal(V)
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)
SNOW, ROCK = V == 'kar', V == 'kaya'

Z1, Z2 = 0.48, 3.84
X0, X1, Y0, Y1 = -7.0, 7.0, -4.5, 4.5
WI = 3.0                       # kanat genişliği
BY = 1.0                       # arka kanat ön yüzü
GY = 2.3                       # arka kanat üst kat duvarı (önünde girintili iç balkon)
EAVE = 6.5
T = 0.2
wm = P['plaster'] if not SNOW else P['wood_dk']
gm = P['stone'] if ROCK else wm          # zemin kat duvarı
FL = 0.18                                # kat döşemesi kalınlığı

# ---------------------------------------------------------------- zemin: taş kaide (0,48), avlu (0), veranda döşemesi
RK.block(root, "plinth_back", X0, X1, BY, Y1, 0.0, Z1, P['stone_dk'])
RK.block(root, "plinth_r", X1 - WI, X1, Y0, BY, 0.0, Z1, P['stone_dk'])
RK.block(root, "veranda", X0 + WI, X1 - WI, Y0, BY, 0.0, Z1 - 0.06, P['stone_dk'])
K.box(root, "veranda_deck", (0, (Y0 + BY) / 2, Z1 - 0.03), (2 * (X1 - WI), BY - Y0, 0.06), P['wood_lt'])
for i in range(1, 8):
    K.box(root, "vd_line%d" % i, (X0 + WI + i * 1.0, (Y0 + BY) / 2, Z1 + 0.002), (0.03, BY - Y0, 0.004), P['wood'])
RK.stone_face(root, "pf_back", (X0, Y1), (X1, Y1), 0.0, Z1, P['stone'], P['stone_dk'], out=(0, 1), seed=1, bw=1.2, bh=0.48)
RK.stone_face(root, "pf_r", (X1, Y0), (X1, Y1), 0.0, Z1, P['stone'], P['stone_dk'], out=(1, 0), seed=2, bw=1.2, bh=0.48)
# önde 3 rıht (avlu -> veranda), tüm U ağzı boyunca
RK.stairs(root, "st_front", (0.0, Y0 - 3 * 0.34), 0, 2 * (X1 - WI), 0.0, Z1, P, kind='stone', rails=(False, False))
# yük avlusu (0): sıkıştırılmış toprak + sol kanat altı
RK.block(root, "yard", -12.5, 4.0, -11.5, Y0 - 1.02, 0.0, 0.03, P['gravel'])
RK.block(root, "yard_bay", X0, X0 + WI, Y0 - 1.02, BY, 0.0, 0.03, P['gravel'])

# ---------------------------------------------------------------- dış duvarlar (zemin kat + üst kat)
def walls_x(name, x0, x1, y, z0, z1, m, holes=()):
    return RK.wall(root, name, x0, x1, y - T / 2, y + T / 2, z0, z1, m, holes=holes)


def walls_y(name, x, y0, y1, z0, z1, m, holes=()):
    return RK.wall(root, name, x - T / 2, x + T / 2, y0, y1, z0, z1, m, holes=holes)


def win_holes(u0, u1, n, z0, w=1.0, h=1.0, zc=1.6):
    step = (u1 - u0) / n
    return [(u0 + step * (i + 0.5) - w / 2, u0 + step * (i + 0.5) + w / 2, z0 + zc - h / 2, z0 + zc + h / 2) for i in range(n)]


# arka kanat: arka duvar (arka kapı ortada), ön duvar (veranda) sürme kapılar
back_holes = win_holes(X0, -1.0, 2, Z1) + [(-0.6, 0.6, Z1, Z1 + 2.1)] + win_holes(1.0, X1, 2, Z1)
walls_x("w_back0", X0, X1, Y1 - T / 2, Z1, Z2, gm, back_holes)
walls_x("w_back1", X0, X1, Y1 - T / 2, Z2, EAVE, wm, win_holes(X0, X1, 5, Z2, w=0.9, h=0.9, zc=1.4))
walls_x("w_bfront0", X0 + WI, X1 - WI, BY + T / 2, Z1, Z2, wm, [(-3.2, -0.4, Z1, Z1 + 2.0), (0.4, 3.2, Z1, Z1 + 2.0)])
walls_x("w_bfront1", X0 + WI, X1 - WI, GY, Z2, EAVE, wm, [(-0.5, 0.5, Z2, Z2 + 2.05)] + win_holes(-3.6, -1.0, 1, Z2, w=1.2, h=0.9, zc=1.4) + win_holes(1.0, 3.6, 1, Z2, w=1.2, h=0.9, zc=1.4))
for x in (X0 + WI, X1 - WI):     # kanat / arka kanat arası iç bölme (üst kat)
    walls_y("w_div%d" % int(x), x, GY, Y1, Z2, EAVE, wm)
# sürme kapı kağıtları (veranda yüzü) + üst kat iç balkon kapısı
for i, xc in enumerate((-1.8, 1.8)):
    K.box(root, "shoji%d" % i, (xc, BY + T / 2, Z1 + 1.0), (2.8, 0.06, 2.0), P['paper'])
    for j in range(5):
        K.box(root, "shoji%d_k%d" % (i, j), (xc - 1.4 + 0.56 * (j + 0.5), BY + T / 2 - 0.05, Z1 + 1.0), (0.04, 0.04, 2.0), P['wood_dk'])
    for j in range(3):
        K.box(root, "shoji%d_h%d" % (i, j), (xc, BY + T / 2 - 0.05, Z1 + 0.5 + 0.5 * j), (2.8, 0.04, 0.04), P['wood_dk'])
# sol kanat (yük yanı): zemin kat duvarsız — yalnız dış (batı) duvar yarım boy + dikmeler; üst kat kapalı
walls_y("w_left0", X0 + T / 2, Y0, BY, 0.0, 1.2, gm)
walls_y("w_left1", X0 + T / 2, Y0, Y1, Z2, EAVE, wm, win_holes(Y0, Y1, 3, Z2, w=0.9, h=0.9, zc=1.4))
walls_y("w_left0b", X0 + T / 2, BY, Y1, Z1, Z2, gm, win_holes(BY, Y1, 1, Z1))
walls_x("w_lfront1", X0, X0 + WI, Y0 + T / 2, Z2, EAVE, wm, win_holes(X0, X0 + WI, 1, Z2, w=1.0, h=0.9, zc=1.4))
walls_y("w_linner1", X0 + WI - T / 2, Y0, BY, Z2, EAVE, wm, win_holes(Y0, BY, 2, Z2, w=0.9, h=0.9, zc=1.4))
for i, y in enumerate((Y0 + 0.1, (Y0 + BY) / 2, BY - 0.1)):
    for j, x in enumerate((X0 + 0.15, X0 + WI - 0.15)):
        RK.frame_post(root, "bay_p%d_%d" % (i, j), x, y, 0.0, Z2, P, s=0.24)
RK.block(root, "floor_l1", X0, X0 + WI, Y0, BY, Z2 - FL, Z2, P['wood'])
# sağ kanat (merdiven holü): dış duvar + ön duvar; avlu yüzü açık (veranda ile bir)
walls_y("w_right0", X1 - T / 2, Y0, Y1, Z1, Z2, gm, win_holes(Y0, BY, 1, Z1))
walls_y("w_right1", X1 - T / 2, Y0, Y1, Z2, EAVE, wm, win_holes(Y0, Y1, 3, Z2, w=0.9, h=0.9, zc=1.4))
walls_x("w_rfront0", X1 - WI, X1, Y0 + T / 2, Z1, Z2, gm, [(X1 - WI + 0.8, X1 - 0.8, Z1 + 0.9, Z1 + 1.9)])
walls_x("w_rfront1", X1 - WI, X1, Y0 + T / 2, Z2, EAVE, wm, win_holes(X1 - WI, X1, 1, Z2, w=1.0, h=0.9, zc=1.4))
# pencere kağıtları + kafes (dış yüzlerde) — ortak: delikleri kağıt panelle kapat
def fill_windows(prefix, holes, axis, fixed, out):
    for i, (u0, u1, z0, z1) in enumerate(holes):
        if z0 <= Z1 + 0.01 or z0 <= Z2 + 0.01 and z1 - z0 > 1.9:
            continue
        c = ((u0 + u1) / 2, fixed, (z0 + z1) / 2) if axis == 'X' else (fixed, (u0 + u1) / 2, (z0 + z1) / 2)
        s = (u1 - u0, 0.05, z1 - z0) if axis == 'X' else (0.05, u1 - u0, z1 - z0)
        K.box(root, "%s_p%d" % (prefix, i), c, s, P['paper'])
        for j in range(3):
            q = ((u0 + (u1 - u0) * (j + 1) / 4, fixed + out * 0.04, (z0 + z1) / 2) if axis == 'X' else (fixed + out * 0.04, u0 + (u1 - u0) * (j + 1) / 4, (z0 + z1) / 2))
            K.box(root, "%s_k%d_%d" % (prefix, i, j), q, (0.04, 0.04, z1 - z0) if axis == 'X' else (0.04, 0.04, z1 - z0), P['wood_dk'])


fill_windows("wb0", win_holes(X0, -1.0, 2, Z1) + win_holes(1.0, X1, 2, Z1), 'X', Y1 - T / 2, 1)
fill_windows("wb1", win_holes(X0, X1, 5, Z2, w=0.9, h=0.9, zc=1.4), 'X', Y1 - T / 2, 1)
fill_windows("wl1", win_holes(Y0, Y1, 3, Z2, w=0.9, h=0.9, zc=1.4), 'Y', X0 + T / 2, -1)
fill_windows("wr1", win_holes(Y0, Y1, 3, Z2, w=0.9, h=0.9, zc=1.4), 'Y', X1 - T / 2, 1)
fill_windows("wbf1", win_holes(-3.6, -1.0, 1, Z2, w=1.2, h=0.9, zc=1.4) + win_holes(1.0, 3.6, 1, Z2, w=1.2, h=0.9, zc=1.4), 'X', GY, -1)
# arka kanat üst kat döşemesi (iç balkon dahil, ayrı yürüme yüzeyi)
RK.block(root, "floor_b1", X0 + WI, X1 - WI, BY - 0.0, Y1, Z2 - FL, Z2, P['wood'])
RK.block(root, "floor_b1_l", X0, X0 + WI, BY, Y1, Z2 - FL, Z2, P['wood'])
RK.block(root, "floor_b1_r", X1 - WI, X1, BY + 0.4, Y1, Z2 - FL, Z2, P['wood'])
# köşe dikmeleri (ahşap çerçeve) + kat kuşağı
for i, (x, y) in enumerate(((X0, Y0), (X1, Y0), (X0, Y1), (X1, Y1), (X0 + WI, Y0), (X1 - WI, Y0), (X0 + WI, BY), (X1 - WI, BY))):
    RK.frame_post(root, "cp%d" % i, x, y, 0.0 if x == X0 else Z1, EAVE, P, s=0.26)
for nm, a, b in (("belt_b", (X0, Y1 + 0.12, Z2), (X1, Y1 + 0.12, Z2)), ("belt_l", (X0 - 0.12, Y0, Z2), (X0 - 0.12, Y1, Z2)),
                 ("belt_r", (X1 + 0.12, Y0, Z2), (X1 + 0.12, Y1, Z2))):
    PH.beam(root, nm, a, b, 0.12, 0.18, P['wood_dk'])

# ---------------------------------------------------------------- sağ kanat: U dönüşlü iç merdiven (0,48 -> 3,84)
SW = 1.3
s1 = RK.stairs(root, "st_in", (X1 - WI + 0.12 + SW / 2, Y0 + 0.85), 0, SW, Z1, Z2, P, kind='wood', turn='U', rails=(True, True), fill=Z1)
end = s1['end']
# merdiven başı sahanlığı (ön duvar dibinde) + sağ kanat iç galerisi + arka iç balkon (hepsi 3,84)
RK.block(root, "top_land", X1 - WI, X1 - 0.1, Y0 + 0.1, end[1], Z2 - FL, Z2, P['wood'])
GX0 = X1 - WI - 1.2
RK.block(root, "gal_r", GX0, X1 - WI, Y0 + 0.1, BY, Z2 - FL, Z2, P['wood'])
RK.block(root, "gal_l", X0 + WI, X0 + WI + 1.2, Y0 + 0.1, BY, Z2 - FL, Z2, P['wood'])
for i, y in enumerate((Y0 + 0.3, (Y0 + BY) / 2)):
    for j, x in enumerate((GX0 + 0.1, X0 + WI + 1.1)):
        RK.frame_post(root, "gal_p%d_%d" % (i, j), x, y, Z1, Z2 - FL, P, s=0.16)
# iç balkon korkulukları (galeri iç kenarı + arka balkon ön kenarı; merdiven boşluğu korkuluklu)
RK.rail(root, "gal_rl", [(GX0 + 0.06, Y0 + 0.16, Z2), (GX0 + 0.06, BY - 0.06, Z2), (X0 + WI + 1.14, BY - 0.06, Z2), (X0 + WI + 1.14, Y0 + 0.16, Z2),
                         (X0 + WI + 0.06, Y0 + 0.16, Z2)], P)
RK.rail(root, "gal_rf", [(GX0 + 0.06, Y0 + 0.16, Z2), (X1 - WI - 0.06, Y0 + 0.16, Z2)], P)
RK.rail(root, "well_rl", [(X1 - WI + 0.06, end[1] + 0.06, Z2), (X1 - WI + 0.06, BY + 0.34, Z2), (X1 - 0.16, BY + 0.34, Z2)], P)
# arka kanadın girintili iç balkonunda asılı bez (kurutma)
PH.beam(root, "bal_bar", (-2.6, GY - 0.25, Z2 + 2.1), (2.6, GY - 0.25, Z2 + 2.1), 0.04, 0.04, P['wood_dk'])
for s in (-1, 1):
    K.box(root, "bal_bar_h%d" % s, (s * 2.6, GY - 0.17, Z2 + 2.1), (0.06, 0.16, 0.06), P['wood_dk'])
for i, x in enumerate((-1.6, 1.6)):
    c = A.cloth(root, "bal_cloth%d" % i, 1.1, 1.1, 4, 4, [P['cloth_b'] if i else P['cloth_a']], origin=(x, GY - 0.25, Z2 + 2.07), thick=0.006)
    an.sheet("balc%d" % i, c, (x - 0.55, GY - 0.25, Z2 + 2.07), (x + 0.55, GY - 0.25, Z2 + 2.07), 1.1, cols=2, nseg=3, amp=7.0, k=1, lag=0.6, col_lag=0.7 + i)

# ---------------------------------------------------------------- çatı (U: arka kanat X boyunca, yan kanatlar Y boyunca) + kesintisiz saçak kirişi
pitch = 48 if SNOW else (20 if ROCK else 40)
kind = 'slate' if ROCK else 'tile'
RK.roof(root, "roof_b", X0, X1, BY, Y1, EAVE, P, axis='X', pitch=pitch, ov=0.8, kind=kind)
RK.roof(root, "roof_l", X0, X0 + WI, Y0, BY, EAVE, P, axis='Y', pitch=pitch, ov=0.8, kind=kind)
RK.roof(root, "roof_r", X1 - WI, X1, Y0, BY, EAVE, P, axis='Y', pitch=pitch, ov=0.8, kind=kind)
rb = ((Y1 - BY) / 2) * math.tan(math.radians(pitch)); rs = (WI / 2) * math.tan(math.radians(pitch))
for xe in (X0, X1):
    RK.gable_wall(root, "gab_b%d" % int(xe), BY, Y1, xe, EAVE, rb, wm, t=0.2, axis='Y')
for xc0, xc1 in ((X0, X0 + WI), (X1 - WI, X1)):
    RK.gable_wall(root, "gab_f%d" % int(xc0), xc0, xc1, Y0, EAVE, rs, wm, t=0.2, axis='X')
# kesintisiz kiriş: U'nun dış ve iç çevresi boyunca, saçak altında
ring_out = [(X0, Y0), (X0, Y1), (X1, Y1), (X1, Y0)]
ring_in = [(X0 + WI, Y0), (X0 + WI, BY), (X1 - WI, BY), (X1 - WI, Y0)]
for k, ring in enumerate((ring_out, ring_in)):
    for j in range(len(ring) - 1):
        a, b = ring[j], ring[j + 1]
        PH.beam(root, "keta%d_%d" % (k, j), (a[0], a[1], EAVE - 0.12), (b[0], b[1], EAVE - 0.12), 0.24, 0.24, P['wood_dk'])
PH.beam(root, "keta_f0", (X0, Y0, EAVE - 0.12), (X0 + WI, Y0, EAVE - 0.12), 0.24, 0.24, P['wood_dk'])
PH.beam(root, "keta_f1", (X1 - WI, Y0, EAVE - 0.12), (X1, Y0, EAVE - 0.12), 0.24, 0.24, P['wood_dk'])
# üst kat iç tavanı / avlu üstü açık: veranda göğe açık değil — galerinin üstünü kanat saçakları örter

# ---------------------------------------------------------------- arka eğimli yol (1:12) -> arka (yolcu) kapısı
RL = Z1 * 12
K.side_prism(root, "back_ramp", [(Y1, 0.0), (Y1, Z1), (Y1 + RL, 0.0)], -1.0, 1.0, P['stone'])
K.ramp_col(root, "back_ramp_r", -1.0, 1.0, Y1 + RL, Y1, 0.0, Z1, thick=0.3)
for s in (-1, 1):
    K.side_prism(root, "back_ramp_curb%d" % s, [(Y1, 0.0), (Y1, Z1 + 0.12), (Y1 + RL, 0.1), (Y1 + RL, 0.0)], s * 1.0 - 0.06, s * 1.0 + 0.06, P['stone_dk'])
RK.door_frame(root, "bdoor", 0.0, Y1 - T / 2, Z1, 1.2, 2.1, P)
cur = A.cloth(root, "bdoor_noren", 1.15, 0.8, 4, 3, [P['cloth_b']], origin=(0, Y1 + 0.06, Z1 + 2.06), thick=0.006)
an.sheet("bnor", cur, (-0.575, Y1 + 0.06, Z1 + 2.06), (0.575, Y1 + 0.06, Z1 + 2.06), 0.8, cols=2, nseg=2, amp=8.0, k=1, lag=0.5)
# kapı üstü küçük saçak
K.box(root, "bdoor_hood", (0, Y1 + 0.45, Z1 + 2.5), (2.0, 0.9, 0.08), P['roof'] if not SNOW else P['snow'], rot=(-0.25, 0, 0))

# ---------------------------------------------------------------- iki bez fener (veranda ağzında) + yük yanı eşyası
RK.import_prop(root, NAME, "paper_lantern", (-3.6, Y0 - 1.25, 0.0), rot_z=math.radians(0))
RK.import_prop(root, NAME, "paper_lantern", (3.6, Y0 - 1.25, 0.0), rot_z=math.radians(180))
for i, (x, y, s) in enumerate(((-6.0, -3.3, 0.9), (-5.0, -3.4, 0.7), (-6.1, -2.2, 0.8), (-5.9, 0.0, 0.9))):
    K.box(root, "crate%d" % i, (x, y, 0.03 + s / 2), (s, s, s), P['wood_lt'], col=True)
    K.box(root, "crate%d_b" % i, (x, y, 0.03 + s / 2), (s + 0.04, s * 0.15, s + 0.04), P['wood'])
K.box(root, "crate_top", (-6.0, -3.3, 0.93 + 0.3), (0.6, 0.6, 0.6), P['wood_lt'], col=True)
# el arabası (yük yanı önünde)
K.box(root, "cart_bed", (-8.6, -6.8, 0.78), (1.3, 2.2, 0.12), P['wood'])
for s in (-1, 1):
    K.box(root, "cart_side%d" % s, (-8.6 + s * 0.65, -6.8, 0.98), (0.06, 2.2, 0.35), P['wood'])
    K.cyl(root, "cart_wh%d" % s, (-8.6 + s * 0.78, -7.1, 0.48), 0.48, 0.08, P['wood_dk'], segs=12, axis='X')
    PH.beam(root, "cart_sh%d" % s, (-8.6 + s * 0.42, -5.7, 0.82), (-8.6 + s * 0.42, -4.7, 0.35), 0.06, 0.06, P['wood_dk'])
RK.colonly_box(root, "cart_c", (-8.6, -6.8, 0.65), (1.5, 2.3, 1.3))
# han tabelası (veranda ağzı üstünde kirişte sabit)
K.box(root, "sign", (0, Y0 - 0.05, Z2 + 0.6), (2.6, 0.08, 0.7), P['wood_lt'])
K.box(root, "sign_ink", (0, Y0 - 0.1, Z2 + 0.6), (1.8, 0.01, 0.35), P['black'])
PH.beam(root, "sign_beam", (X0 + WI, Y0, Z2 + 1.05), (X1 - WI, Y0, Z2 + 1.05), 0.16, 0.2, P['wood_dk'])
if SNOW:
    rnd = random.Random(2)
    for i in range(10):
        RK.rock(root, "drift%d" % i, (rnd.uniform(-12, 3.5), rnd.choice((-11.0, -6.2)), 0.0), 0.7, P['snow'], seed=i, flat=0.4, col=False)

RK.figure(cx, "fig_yard", -8.0, -8.0, 0.0)
RK.figure(cx, "fig_ver", 0.0, -4.0, Z1)
RK.figure(cx, "fig_bal", 0.0, 1.7, Z2)
RK.figure(cx, "fig_ramp", 0.6, Y1 + 3.0, Z1 * (1 - 3.0 / RL))
RK.finish(root, NAME, an, view=(25, 24), zoom=0.8, details=(
    ("detail_court", (1.5, -12.0, 4.5), (0.5, 0.0, 2.6), 28),
    ("detail_stair", (-1.5, -2.5, 5.6), (5.3, -0.5, 2.0), 24),
    ("detail_back", (8.0, 13.0, 3.5), (0.0, 5.5, 1.0), 30),
))
