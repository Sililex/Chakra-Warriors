"""TANI (Tanigakure, Nehirler Ülkesi) — yarıktaki nehir kıyısı taş evi, 2 tip.
Kaynak: _tmp/cw02/x/cities2.txt tani satırı mimari tarif: "6×9 taş ev, suya 1 m ahşap cumba; yukarıda oyma balkon. Alt sokakta su
yansıması, üstte sıcak rüzgâr." + DUNYA_PLANI §8.6 (vadi köyü, nehir kıyısı, yamaç evleri). Kanon Tanigakure görseli yok
(Narutopedia'da yalnız Nehirler Ülkesi manzarası: refs/villages_small/tani) -> tarif uygulanır.
Düzen: 6 (x) × 9 (y) m taş ev. Ön (-Y) sokak, kot 0. Arka (+Y) nehir: su -2,2, taban -3,4; evin arka temeli taş rıhtım olarak suya iner.
  Tip A: zemin (0-3) + üst kat (3-5,8) taş; ARKADA üst katta suya 1 m çıkan ahşap cumba (3 eğik payanda + 3 kiriş başı taşır);
         ÖNDE üst katta sokağa bakan oyma balkon (taş konsollar üstünde, oyma panelli korkuluk 1,1 m). Beşik çatı mahya Y boyunca.
  Tip B: aynı taban; arka yarıda nehir kotunda (-2,0) kayık kapısı + suya inen taş iskele basamağı; cumba ZEMİN katta arkada;
         oyma balkon üst katta yan (+X) cephede; çatı mahyası X boyunca (alınlar yanlarda).
Hareket: kapı nöreni dalgalanır, kapı feneri sallanır, balkonda havalanan yatak örtüsü, (B) kayık kapısında bağlı sandal yüzer.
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
import _small_kit2 as S

V = RK.variant('a')
NAME = "tani_house_" + V
root, P, an, cx = S.setup(NAME, 'kaya')
S.village(P, 'tani')
B_ = V == 'b'

X0, X1, Y0, Y1 = -3.0, 3.0, -4.5, 4.5
WL, BED = -2.2, -3.4
F1, F2 = 3.0, 5.8          # üst kat döşemesi, saçak
T = 0.5                    # taş duvar kalınlığı
st, sd, mo = P['stone'], P['stone_dk'], P['mortar']

# ---------------------------------------------------------------- temel + nehir rıhtımı (arka temel suya iner)
RK.block(root, "plinth", X0 - 0.15, X1 + 0.15, Y0 - 0.15, Y1 + 0.15, -0.6, 0.12, sd)
RK.block(root, "quay", X0 - 0.4, X1 + 0.4, 1.0, Y1 + 0.4, BED, -0.6, sd)
S.coursed(root, "quay_f", (X0 - 0.4, Y1 + 0.4), (X1 + 0.4, Y1 + 0.4), WL - 0.8, 0.12, sd, st, out=(0, 1), bw=1.7, bh=0.6, seed=3,
          holes=((0.4, 2.6, WL - 1.0, 0.2),) if B_ else ())
for sx, nm in ((-1, "quay_l"), (1, "quay_r")):
    xx = X0 - 0.4 if sx < 0 else X1 + 0.4
    S.coursed(root, nm, (xx, 1.0), (xx, Y1 + 0.4), WL - 0.8, 0.12, sd, st, out=(sx, 0), bw=1.7, bh=0.6, seed=4 + sx)
# su çizgisinde yosun bandı
K.box(root, "quay_moss", (0, Y1 + 0.43, WL + 0.05), (X1 - X0 + 0.8, 0.04, 0.3), P['moss'])

# ---------------------------------------------------------------- duvarlar
door_u = 3.6 if not B_ else 1.4                 # ön kapı (u = X0'dan)
holes_front0 = [(door_u - 0.6, door_u + 0.6, 0.12, 2.35), (0.7, 1.6, 1.0, 2.1) if not B_ else (3.7, 4.6, 1.0, 2.1)]
holes_front1 = [(2.3, 3.7, F1 + 0.1, F1 + 2.35), (0.6, 1.4, F1 + 0.9, F1 + 2.0), (4.6, 5.4, F1 + 0.9, F1 + 2.0)] if not B_ else \
               [(1.0, 1.9, F1 + 0.9, F1 + 2.0), (4.1, 5.0, F1 + 0.9, F1 + 2.0)]
holes_back0 = [(1.85, 2.55, 0.9, 1.8), (3.45, 4.15, 0.9, 1.8)] if not B_ else [(3.3, 5.7, 0.7, 2.6)]
holes_back1 = [(1.6, 4.4, F1 + 0.2, F1 + 2.4)] if not B_ else [(1.2, 2.0, F1 + 0.9, F1 + 2.0), (4.0, 4.8, F1 + 0.9, F1 + 2.0)]
holes_side0 = [(3.0, 3.8, 1.0, 2.0)]                                     # u = Y0'dan
holes_side1R = [(2.0, 2.8, F1 + 0.9, F1 + 2.0), (6.0, 6.8, F1 + 0.9, F1 + 2.0)] if not B_ else [(3.8, 5.2, F1 + 0.1, F1 + 2.35)]
holes_side1L = [(4.0, 4.8, F1 + 0.9, F1 + 2.0)]


def wall_side(tag, y0w, y1w, x, out, z0, z1, holes, face_m, stone=True):
    RK.wall(root, tag, x - T / 2 if out < 0 else x - T / 2, x + T / 2, y0w, y1w, z0, z1, mo, holes=[(Y0 + a, Y0 + b, c, d) for a, b, c, d in holes])
    if stone:
        S.coursed(root, tag + "_st", (x + out * T / 2, Y0), (x + out * T / 2, Y1), z0, z1, face_m, sd, out=(out, 0), holes=holes, seed=len(tag) * 7, bw=1.3, bh=0.55)
    else:
        K.box(root, tag + "_skin", (x + out * (T / 2 + 0.015), 0, (z0 + z1) / 2), (0.03, Y1 - Y0, z1 - z0), face_m)


def wall_front(tag, y, out, z0, z1, holes, face_m, stone=True):
    RK.wall(root, tag, X0, X1, y - T / 2, y + T / 2, z0, z1, mo, holes=[(X0 + a, X0 + b, c, d) for a, b, c, d in holes])
    if stone:
        S.coursed(root, tag + "_st", (X0, y + out * T / 2), (X1, y + out * T / 2), z0, z1, face_m, sd, out=(0, out), holes=holes, seed=len(tag) * 11, bw=1.3, bh=0.55)
    else:
        sk = []
        K.box(root, tag + "_skin", (0, y + out * (T / 2 + 0.015), (z0 + z1) / 2), (X1 - X0, 0.03, z1 - z0), face_m)


# zemin kat: kaba kesme taş sıraları; üst kat: düz sıva-taş + köşe taşları (üçgen bütçesi)
wall_front("wf0", Y0 + T / 2, -1, 0.12, F1, holes_front0, st)
wall_front("wb0", Y1 - T / 2, 1, 0.12, F1, holes_back0, st)
wall_side("wl0", Y0 + T, Y1 - T, X0 + T / 2, -1, 0.12, F1, holes_side0, st)
wall_side("wr0", Y0 + T, Y1 - T, X1 - T / 2, 1, 0.12, F1, holes_side0, st)
upper = K.mat("M_tani_upper_wall", (0.80, 0.73, 0.62))
# üst kat duvarları sıvalı (sıva deliklerle bölünmüş: dış kabuk RK.wall malzemesi)
for tag, fn, args in (("wf1", wall_front, (Y0 + T / 2, -1, F1, F2, holes_front1)), ("wb1", wall_front, (Y1 - T / 2, 1, F1, F2, holes_back1))):
    RK.wall(root, tag, X0, X1, args[0] - T / 2, args[0] + T / 2, args[2], args[3], upper, holes=[(X0 + a, X0 + b, c, d) for a, b, c, d in args[4]])
RK.wall(root, "wl1", X0, X0 + T, Y0 + T, Y1 - T, F1, F2, upper, holes=[(Y0 + a, Y0 + b, c, d) for a, b, c, d in holes_side1L])
RK.wall(root, "wr1", X1 - T, X1, Y0 + T, Y1 - T, F1, F2, upper, holes=[(Y0 + a, Y0 + b, c, d) for a, b, c, d in holes_side1R])
for i, (x, y, sx, sy) in enumerate(((X0, Y0, -1, -1), (X1, Y0, 1, -1), (X0, Y1, -1, 1), (X1, Y1, 1, 1))):
    S.quoins(root, "qn%d" % i, x, y, F1, F2, st, sx=(sx, sy))
# kat silmesi (taş kuşak) + saçak altı kiriş başları
for i, (a, b, c_, d_) in enumerate(((X0 - 0.08, X1 + 0.08, Y0 - 0.08, Y0 + 0.1), (X0 - 0.08, X1 + 0.08, Y1 - 0.1, Y1 + 0.08),
                                    (X0 - 0.08, X0 + 0.1, Y0, Y1), (X1 - 0.1, X1 + 0.08, Y0, Y1))):
    RK.block(root, "band%d" % i, a, b, c_, d_, F1 - 0.12, F1 + 0.1, sd, col=False)
# iç döşemeler (kapalı ev; kat ayrımı + çatı arası)
RK.block(root, "floor1", X0 + T, X1 - T, Y0 + T, Y1 - T, F1 - 0.15, F1, P['wood_dk'])

# ---------------------------------------------------------------- pencereler + kapılar
def win_front(y, out, holes, skip_door=None):
    for i, (a, b, c, d) in enumerate(holes):
        if skip_door is not None and i in skip_door:
            continue
        S.window(root, "wn_%s_%d" % (str(y)[:4], i), (X0 + (a + b) / 2, y + out * 0.0, (c + d) / 2), b - a, d - c, '-Y' if out < 0 else '+Y', P)


def win_side(x, out, holes, skip=()):
    for i, (a, b, c, d) in enumerate(holes):
        if i in skip:
            continue
        S.window(root, "ws_%d_%d_%d" % (int(x * 10), i, int(c)), (x, Y0 + (a + b) / 2, (c + d) / 2), b - a, d - c, '-X' if out < 0 else '+X', P)


S.door(root, "door", (X0 + door_u, Y0, 0.12), 1.15, 2.2, '-Y', P)
K.box(root, "door_step", (X0 + door_u, Y0 - 0.35, 0.07), (1.6, 0.5, 0.14), st, col=True)
win_front(Y0, -1, holes_front0, skip_door=(0,))
win_front(Y0, -1, holes_front1, skip_door=(0,) if not B_ else ())
win_side(X0, -1, holes_side0); win_side(X1, 1, holes_side0)
win_side(X0, -1, holes_side1L)
win_side(X1, 1, holes_side1R, skip=(0,) if B_ else ())
if not B_:
    win_front(Y1, 1, holes_back0)
else:
    win_front(Y1, 1, holes_back1)

# ---------------------------------------------------------------- CUMBA (suya 1 m ahşap çıkma; konsollarla taşınır)
def cumba(zf, zt, x0c, x1c, depth=1.0):
    yb, yo = Y1, Y1 + depth
    wd, wdd, wl_ = P['wood'], P['wood_dk'], P['wood_lt']
    # kiriş başları duvardan çıkar (3) + eğik payandalar (3), duvardaki taş yastıklara oturur
    for i, x in enumerate((x0c + 0.25, (x0c + x1c) / 2, x1c - 0.25)):
        PH.beam(root, "cb_joist%d" % i, (x, yb - 0.3, zf - 0.12), (x, yo + 0.12, zf - 0.12), 0.18, 0.24, wdd)
        PH.beam(root, "cb_brace%d" % i, (x, yb + 0.02, zf - 1.35), (x, yo - 0.12, zf - 0.22), 0.14, 0.16, wdd)
        K.box(root, "cb_pad%d" % i, (x, yb + 0.1, zf - 1.42), (0.34, 0.2, 0.22), st)
    # döşeme + çerçeve
    RK.block(root, "cb_floor", x0c, x1c, yb, yo, zf - 0.02, zf + 0.12, wdd)
    RK.block(root, "cb_sill", x0c - 0.05, x1c + 0.05, yo - 0.12, yo + 0.04, zf + 0.12, zf + 0.85, wd, col=False)
    for s in (-1, 1):
        RK.block(root, "cb_side%d" % s, (x0c if s < 0 else x1c - 0.1), (x0c + 0.1 if s < 0 else x1c), yb, yo, zf + 0.12, zt, wd, col=False)
    n = 4
    for i in range(n + 1):
        x = x0c + (x1c - x0c) * i / n
        K.box(root, "cb_post%d" % i, (min(max(x, x0c + 0.06), x1c - 0.06), yo - 0.04, (zf + zt) / 2), (0.12, 0.12, zt - zf), wdd)
    for i in range(n):
        xa = x0c + (x1c - x0c) * i / n; xb = x0c + (x1c - x0c) * (i + 1) / n
        K.box(root, "cb_shoji%d" % i, ((xa + xb) / 2, yo - 0.06, (zf + 0.85 + zt - 0.15) / 2), (xb - xa - 0.12, 0.03, zt - zf - 1.0), P['shoji'])
        for j in range(1, 4):
            K.box(root, "cb_kumiko%d_%d" % (i, j), ((xa + xb) / 2, yo - 0.03, zf + 0.85 + (zt - zf - 1.0) * j / 4), (xb - xa - 0.12, 0.025, 0.025), wdd)
        K.box(root, "cb_kv%d" % i, ((xa + xb) / 2, yo - 0.03, (zf + 0.85 + zt - 0.15) / 2), (0.025, 0.025, zt - zf - 1.0), wdd)
        # alt yüzde ahşap pano
        K.box(root, "cb_panel%d" % i, ((xa + xb) / 2, yo - 0.02, zf + 0.48), (xb - xa - 0.16, 0.03, 0.55), wl_)
    RK.block(root, "cb_head", x0c - 0.05, x1c + 0.05, yb, yo + 0.04, zt - 0.15, zt, wdd, col=False)
    S.colonly(root, "cb_vol", ((x0c + x1c) / 2, (yb + yo) / 2, (zf + zt) / 2), (x1c - x0c, yo - yb, zt - zf))
    # tek eğimli küçük çatı (duvara yaslı)
    rise = 0.32
    pts = [(yb, zt + rise + 0.1), (yo + 0.35, zt - 0.02), (yo + 0.35, zt - 0.14), (yb, zt + rise - 0.02)]
    K.side_prism(root, "cb_roof", pts, x0c - 0.3, x1c + 0.3, P['roof'], col=True)
    for i in range(int((x1c - x0c + 0.6) / 0.4) + 1):
        x = x0c - 0.25 + i * 0.4
        PH.beam(root, "cb_rib%d" % i, (x, yb + 0.05, zt + rise + 0.13), (x, yo + 0.33, zt + 0.01), 0.07, 0.05, P['roof_rib'])


if not B_:
    cumba(F1, F1 + 2.5, -2.0, 2.0)
else:
    cumba(0.6, 2.85, 0.3, 2.7, depth=1.4)   # rıhtım 0,4 taşar: suya net 1 m

# ---------------------------------------------------------------- OYMA BALKON
def balcony_front(x0b, x1b, y_wall, depth, zf):
    yo = y_wall - depth
    for i, x in enumerate((x0b + 0.3, (x0b + x1b) / 2, x1b - 0.3)):      # kademeli taş konsollar
        for j in range(3):
            K.box(root, "bc_cons%d_%d" % (i, j), (x, y_wall - (0.25 + 0.3 * j) / 2 - 0.02, zf - 0.2 - 0.22 * (2 - j)),
                  (0.32, 0.25 + 0.3 * j + (0.2 if j == 2 else 0), 0.22), st)
    S.deck(root, "bc_deck", x0b, x1b, yo, y_wall, zf + 0.1, [P['wood'], P['wood_lt']], along='X', step=0.28, t=0.1, seed=5)
    RK.block(root, "bc_edge", x0b, x1b, yo - 0.02, yo + 0.12, zf - 0.12, zf, P['wood_dk'], col=False)
    S.carved_rail(root, "bc_rail_f", (x0b + 0.06, yo + 0.06, zf + 0.1), (x1b - 0.06, yo + 0.06, zf + 0.1), zf + 0.1, P)
    S.carved_rail(root, "bc_rail_l", (x0b + 0.06, y_wall, zf + 0.1), (x0b + 0.06, yo + 0.06, zf + 0.1), zf + 0.1, P, panel=1.0)
    S.carved_rail(root, "bc_rail_r", (x1b - 0.06, yo + 0.06, zf + 0.1), (x1b - 0.06, y_wall, zf + 0.1), zf + 0.1, P, panel=1.0)
    return yo


def balcony_side(y0b, y1b, x_wall, depth, zf):
    xo = x_wall + depth
    for i, y in enumerate((y0b + 0.3, (y0b + y1b) / 2, y1b - 0.3)):
        for j in range(3):
            K.box(root, "bs_cons%d_%d" % (i, j), (x_wall + (0.25 + 0.3 * j) / 2 + 0.02, y, zf - 0.2 - 0.22 * (2 - j)),
                  (0.25 + 0.3 * j + (0.2 if j == 2 else 0), 0.32, 0.22), st)
    S.deck(root, "bs_deck", x_wall, xo, y0b, y1b, zf + 0.1, [P['wood'], P['wood_lt']], along='Y', step=0.28, t=0.1, seed=6)
    S.carved_rail(root, "bs_rail_f", (xo - 0.06, y0b + 0.06, zf + 0.1), (xo - 0.06, y1b - 0.06, zf + 0.1), zf + 0.1, P)
    S.carved_rail(root, "bs_rail_a", (x_wall, y0b + 0.06, zf + 0.1), (xo - 0.06, y0b + 0.06, zf + 0.1), zf + 0.1, P, panel=1.0)
    S.carved_rail(root, "bs_rail_b", (xo - 0.06, y1b - 0.06, zf + 0.1), (x_wall, y1b - 0.06, zf + 0.1), zf + 0.1, P, panel=1.0)
    return xo


if not B_:
    yo = balcony_front(-2.3, 2.3, Y0, 1.2, F1)
    S.door(root, "bdoor", (0.0, Y0, F1 + 0.1), 1.2, 2.15, '-Y', P, leaf_m=P['shoji'])
    # havalanan yatak örtüsü korkulukta (üst kenar tutamakta, iki yana sarkar)
    quilt = A.cloth(root, "quilt", 1.3, 0.9, 6, 5, [K.mat("M_tani_quilt", (0.32, 0.42, 0.62), rough=0.95)], origin=(1.1, yo - 0.02, F1 + 0.1 + 1.12), thick=0.012)
    K.cyl(root, "quilt_roll", (1.1, yo + 0.06, F1 + 1.24), 0.07, 1.3, quilt.data.materials[0], segs=8, axis='X')
    an.sheet("quilt", quilt, (0.45, yo - 0.02, F1 + 1.22), (1.75, yo - 0.02, F1 + 1.22), 0.9, cols=3, nseg=3, amp=6.0, k=1, lag=0.5, col_lag=0.6)
else:
    xo = balcony_side(-2.6, 2.6, X1, 1.2, F1)
    S.door(root, "bdoor", (X1, Y0 + 4.5, F1 + 0.1), 1.2, 2.15, '+X', P, leaf_m=P['shoji'])
    quilt = A.cloth(root, "quilt", 1.3, 0.9, 6, 5, [K.mat("M_tani_quilt", (0.62, 0.34, 0.26), rough=0.95)], origin=(0, 0, 0), thick=0.012)
    quilt.rotation_euler = (0, 0, math.pi / 2); quilt.location = (xo + 0.02, -0.9, F1 + 1.22)
    bpy.context.view_layer.update()
    K.cyl(root, "quilt_roll", (xo - 0.06, -0.9, F1 + 1.24), 0.07, 1.3, quilt.data.materials[0], segs=8, axis='Y')
    an.sheet("quilt", quilt, (xo + 0.02, -1.55, F1 + 1.22), (xo + 0.02, -0.25, F1 + 1.22), 0.9, cols=3, nseg=3, amp=6.0, k=1, lag=0.5, col_lag=0.6)

# ---------------------------------------------------------------- çatı (sıcak rüzgâr: alçak eğimli kiremit)
if not B_:
    zr = RK.roof(root, "roof", X0, X1, Y0, Y1, F2, P, axis='Y', pitch=22, ov=0.6, kind='tile')
    rise = (X1 - X0) / 2 * math.tan(math.radians(22))
    for y in (Y0 + T / 2, Y1 - T / 2):
        RK.gable_wall(root, "gab%d" % int(y), X0, X1, y, F2, rise, upper, t=T, axis='X')
        S.window(root, "gw%d" % int(y), (0, y - T / 2 if y < 0 else y + T / 2, F2 + 0.55), 0.6, 0.45, '-Y' if y < 0 else '+Y', P, sill=False, bars=1)
else:
    zr = RK.roof(root, "roof", X0, X1, Y0, Y1, F2, P, axis='X', pitch=22, ov=0.6, kind='tile')
    rise = (Y1 - Y0) / 2 * math.tan(math.radians(22))
    for x in (X0 + T / 2, X1 - T / 2):
        RK.gable_wall(root, "gab%d" % int(x), Y0, Y1, x, F2, rise, upper, t=T, axis='Y')
# baca (taş, sıcak iklimde mutfak bacası)
K.box(root, "chimney", (X0 + 1.0, 1.5, F2 + 1.4), (0.55, 0.55, 2.2), sd, col=True)
K.box(root, "chimney_cap", (X0 + 1.0, 1.5, F2 + 2.55), (0.75, 0.75, 0.1), st)

# ---------------------------------------------------------------- (B) kayık kapısı + suya inen iskele basamağı + bağlı sandal
if B_:
    gx0, gx1 = X0 - 0.4 + 0.4, X0 - 0.4 + 2.6
    RK.block(root, "wg_void_back", gx0, gx1, Y1 + 0.2, Y1 + 0.3, WL - 1.0, 0.2, P['glass'], col=False)
    for s, x in ((-1, gx0), (1, gx1)):
        K.box(root, "wg_jamb%d" % s, (x, Y1 + 0.45, (WL - 0.6 + 0.3) / 2), (0.2, 0.15, 0.3 - WL + 0.6), P['wood_dk'])
    K.box(root, "wg_lintel", ((gx0 + gx1) / 2, Y1 + 0.45, 0.3), (gx1 - gx0 + 0.4, 0.2, 0.25), P['wood_dk'])
    # su kapısı kanatları (ızgara)
    for i in range(7):
        x = gx0 + 0.15 + (gx1 - gx0 - 0.3) * i / 6
        K.box(root, "wg_bar%d" % i, (x, Y1 + 0.42, WL + 0.95), (0.06, 0.06, 2.3), P['wood'])
    for z in (WL + 0.3, WL + 1.3, WL + 2.0):
        K.box(root, "wg_rail%d" % int(z * 10), ((gx0 + gx1) / 2, Y1 + 0.4, z), (gx1 - gx0 - 0.2, 0.06, 0.08), P['wood'])
    # iskele: rıhtım dibinde 1,4 m tahta platform (su üstü 0,3) + taş merdiven yan kenarda sokağa (0) çıkar
    S.deck(root, "landing", X1 + 0.4, X1 + 2.0, Y1 + 0.4, Y1 + 1.6, WL + 0.4, [P['wood'], P['wood_dk']], along='Y', seed=9)
    for i, (x, y) in enumerate(((X1 + 0.55, Y1 + 0.55), (X1 + 1.85, Y1 + 0.55), (X1 + 0.55, Y1 + 1.45), (X1 + 1.85, Y1 + 1.45))):
        S.pile(root, "lpile%d" % i, x, y, WL + 0.3, BED, 0.1, P['wood_dk'], moss=P['moss'], wl=WL)
    # rıhtım yüzü boyunca (+X) suya paralel taş merdiven: iskeleden sokak kotuna; üstte kıyıya basılan sahanlık
    st_ = RK.stairs(root, "land_st", (X1 + 2.0, Y1 + 1.0), -90, 1.2, WL + 0.4, 0.12, P, kind='stone', rails=(True, False), fill=BED)
    ex = st_['end'][0]
    RK.block(root, "land_top", ex, ex + 1.4, Y1 + 0.4, Y1 + 1.6, BED, 0.12, P['stone_dk'])
    RK.rail(root, "land_top_rl", [(ex, Y1 + 1.54, 0.12), (ex + 1.34, Y1 + 1.54, 0.12), (ex + 1.34, Y1 + 0.4, 0.12)], P)
    # sandal (kayık kapısının önünde, iskeleye bağlı) — yüzer
    boat = []
    hull = A.lathe(root, "boat_hull", [(0.0, -0.18), (0.42, -0.12), (0.55, 0.12), (0.58, 0.28), (0.52, 0.28), (0.47, 0.1), (0.35, -0.05), (0.0, -0.09)], P['wood'], segs=10, center=(0, 0, 0))
    hull.scale = (1.0, 3.6, 1.0); hull.location = (-1.5, Y1 + 2.2, WL)
    bpy.context.view_layer.update()
    boat.append(hull)
    boat.append(K.box(root, "boat_seat", (-1.5, Y1 + 2.2, WL + 0.18), (1.0, 0.25, 0.05), P['wood_dk']))
    boat.append(K.cyl(root, "boat_oar", (-1.5, Y1 + 2.0, WL + 0.27), 0.03, 2.4, P['wood_lt'], segs=6, axis='Y'))
    S.bob(an, "boat", (-1.5, Y1 + 2.2, WL), boat, heave=0.04, roll=3.0, pitch=1.5)
    A.sag_rope(root, "boat_rope", (-1.5, Y1 + 0.95, WL + 0.25), (-0.4, Y1 + 0.55, WL + 0.6), 0.25, 0.015, P['rope'], n=10)

# ---------------------------------------------------------------- kapı nöreni + fener
noren_x = X0 + door_u
nor = A.cloth(root, "noren", 1.25, 0.62, 6, 4, [K.mat("M_tani_noren", (0.24, 0.36, 0.48), rough=0.95)], origin=(noren_x, Y0 - 0.17, 2.42), thick=0.008)
an.sheet("noren", nor, (noren_x - 0.62, Y0 - 0.17, 2.42), (noren_x + 0.62, Y0 - 0.17, 2.42), 0.62, cols=3, nseg=2, amp=9.0, k=1, lag=0.6, col_lag=0.7)
PH.pipe(root, "noren_rod", (noren_x - 0.75, Y0 - 0.17, 2.45), (noren_x + 0.75, Y0 - 0.17, 2.45), 0.025, P['wood_dk'], segs=6)
for s in (-1, 1):
    K.box(root, "noren_hook%d" % s, (noren_x + s * 0.72, Y0 - 0.1, 2.47), (0.04, 0.16, 0.04), P['iron'])
lx = noren_x + 1.05 if not B_ else noren_x - 1.05
PH.beam(root, "lan_arm", (lx, Y0 - 0.02, 2.6), (lx, Y0 - 0.5, 2.6), 0.05, 0.05, P['iron'])
S.lantern(an, root, "lan", (lx, Y0 - 0.48, 2.58), P, r=0.15, h=0.38)

# saksı / küp: kapı yanında
RK.jar(root, "jar", (X0 + door_u + (-1.1 if not B_ else 1.1), Y0 - 0.45, 0.0), P, h=0.55, r=0.2)

# ---------------------------------------------------------------- bağlam (glb dışı): sokak düzlemi + nehir
RK.water_plane(cx, -14, 14, Y1 + 0.4, 22, z=WL, bed=BED)
K.box(cx, "street", (0, (-30 + Y1 + 0.4) / 2, (BED + 0.0) / 2), (30, 30 + Y1 + 0.4, -BED), K.mat("_ctx_street", (0.66, 0.60, 0.50)))
RK.figure(cx, "fig_door", X0 + door_u + 0.9, Y0 - 0.9, 0.0)
if not B_:
    RK.figure(cx, "fig_bal", -1.2, Y0 - 0.6, F1 + 0.1)
else:
    RK.figure(cx, "fig_bal", X1 + 0.6, 1.5, F1 + 0.1)
    RK.figure(cx, "fig_land", X1 + 1.2, Y1 + 1.0, WL + 0.4)
    RK.figure(cx, "fig_top", X1 + 7.0, Y1 - 1.0, 0.0)
RK.finish(root, NAME, an, view=(35, 20), zoom=0.8, details=(
    ("detail_cumba", (7.5, Y1 + 9.0, 1.5 if not B_ else -0.5), (0.0 if not B_ else 1.5, Y1 + 0.5, F1 if not B_ else 0.4), 30),
    ("detail_balcony", (4.5, -12.0, 4.5) if not B_ else (12.0, -4.0, 4.5), (0.0, Y0 - 0.6, F1 + 0.6) if not B_ else (X1 + 0.6, 0.0, F1 + 0.6), 32),
))
