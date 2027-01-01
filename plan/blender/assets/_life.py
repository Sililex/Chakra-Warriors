"""Oda yaşam ayrıntıları (küçük süs; çarpışmasız): duvar takvimi, şemsiyelik, çay takımı, raf eşyası, saksı, asılı fener değil.
Duvar eşyaları yerel çerçevede kurulur: duvar yüzü yerel y=0, oda yerel -Y yönünde. wall(root, side, ...) bu çerçeveyi verir:
side 'B' arka duvar (Blender y=D), 'L' sol (x=XL), 'R' sağ (x=XR), 'F' ön (y=0)."""
import math, random
import _int_kit as I
from _int_kit import K, A


def wall(root, name, side, u, W, D, XL=None, XR=None):
    """u: duvar boyunca konum (B/F için x, L/R için d). Dönen grup: yerel x duvar boyunca, -y odaya, z yukarı."""
    XL = -W / 2 if XL is None else XL
    XR = W / 2 if XR is None else XR
    if side == "B":
        return I.group(root, name, (u, D, 0), 0)
    if side == "F":
        return I.group(root, name, (u, 0.0, 0), 180)
    if side == "L":
        return I.group(root, name, (XL, u, 0), 90)
    return I.group(root, name, (XR, u, 0), -90)


def calendar(g, name, z=1.55, x=0.0):
    """Kâğıt duvar takvimi: çivi + ip, üst kırmızı şerit, 5x7 gün ızgarası, altta yırtılmış sayfa izi."""
    paper = K.mat("M_cal_paper", (0.95, 0.93, 0.86)); red = K.mat("M_cal_red", (0.74, 0.16, 0.12)); ink = K.mat("M_ink", (0.10, 0.09, 0.09))
    K.box(g, name + "_sheet", (x, -0.006, z), (0.34, 0.004, 0.48), paper)
    K.box(g, name + "_band", (x, -0.009, z + 0.19), (0.34, 0.003, 0.08), red)
    for r in range(5):
        for c in range(7):
            K.box(g, "%s_d%d_%d" % (name, r, c), (x - 0.135 + c * 0.045, -0.009, z + 0.1 - r * 0.05), (0.018, 0.002, 0.018), red if c == 0 else ink)
    K.box(g, name + "_tear", (x, -0.004, z - 0.255), (0.32, 0.003, 0.02), paper)
    K.cyl(g, name + "_nail", (x, -0.012, z + 0.3), 0.008, 0.024, K.mat("M_metal_dark", (0.2, 0.2, 0.22), metal=0.6), segs=6, axis='Y')
    for s in (-1, 1):   # ip: çividen kâğıdın iki üst köşesine
        A.pipe(g, "%s_str%d" % (name, s), (x, -0.012, z + 0.3), (x + s * 0.15, -0.008, z + 0.235), 0.002, ink, segs=4)


def umbrella_stand(root, name, x, y):
    """Kapı yanında seramik şemsiyelik + iki kapalı wagasa (bambu sap, yağlı kâğıt), duvara/kenara yaslı."""
    pot = K.mat("M_ceramic_indigo", (0.20, 0.27, 0.40), rough=0.35)
    A.lathe(root, name + "_pot", [(0.0, 0.0), (0.13, 0.0), (0.14, 0.05), (0.13, 0.5), (0.145, 0.52), (0.12, 0.52), (0.11, 0.06), (0.0, 0.06)], pot,
            segs=14, center=(x, y, 0))
    cols = [K.mat("M_wagasa_red", (0.70, 0.18, 0.14)), K.mat("M_wagasa_ochre", (0.78, 0.60, 0.28))]
    bamboo = K.mat("M_bamboo", (0.66, 0.55, 0.32))
    for i, (dx, dy, tilt) in enumerate(((-0.04, 0.02, 0.10), (0.05, -0.03, -0.12))):
        g = I.group(root, "%s_u%d" % (name, i), (x + dx, y + dy, 0.06), 30 + i * 70)
        g.rotation_euler[0] = tilt
        A.lathe(g, "%s_u%d_c" % (name, i), [(0.0, 0.25), (0.05, 0.3), (0.065, 0.55), (0.05, 0.85), (0.0, 0.92)], cols[i], segs=10)
        A.pipe(g, "%s_u%d_s" % (name, i), (0, 0, 0.0), (0, 0, 1.0), 0.008, bamboo, segs=5)


def tea_set(root, name, x, y, z, rot=0.0):
    """Tepside çay takımı: kulpsuz demlik (yan sap), 3 yunomi, tepsi. Masa üstünde (z = tabla üstü)."""
    g = I.group(root, name, (x, y, z), rot)
    tray = K.mat("M_tray_lacquer", (0.25, 0.10, 0.08), rough=0.3); clay = K.mat("M_clay_pot", (0.42, 0.26, 0.17), rough=0.5)
    cup = K.mat("M_cup_glaze", (0.80, 0.78, 0.70), rough=0.3)
    K.box(g, name + "_tray", (0, 0, 0.008), (0.42, 0.26, 0.016), tray)
    A.lathe(g, name + "_pot", [(0.0, 0.016), (0.05, 0.016), (0.065, 0.05), (0.055, 0.09), (0.03, 0.1), (0.035, 0.115), (0.0, 0.118)], clay, segs=12,
            center=(-0.1, 0.0, 0))
    A.pipe(g, name + "_spout", (-0.05, 0.0, 0.06), (-0.0, 0.0, 0.09), 0.01, clay, segs=5)
    A.pipe(g, name + "_handle", (-0.15, 0.0, 0.07), (-0.24, 0.0, 0.085), 0.012, clay, segs=5)
    for k in range(3):
        A.lathe(g, "%s_cup%d" % (name, k), [(0.0, 0.016), (0.022, 0.016), (0.027, 0.07), (0.0, 0.07)], cup, segs=10, center=(0.06 + (k % 2) * 0.07, -0.05 + k * 0.05, 0))
    return g


def shelf_items(root, name, x0, x1, y, z, seed=5, depth=0.2):
    """Raf / tezgâh üstü karışık eşya: kavanoz, kutu, katlı bez, küçük çömlek."""
    rnd = random.Random(seed)
    mats = [K.mat("M_jar_green", (0.30, 0.45, 0.32), rough=0.3), K.mat("M_box_paper", (0.85, 0.80, 0.66)),
            K.mat("M_cloth_indigo", (0.18, 0.24, 0.38)), K.mat("M_clay_pot", (0.42, 0.26, 0.17), rough=0.5)]
    x = x0
    k = 0
    while x < x1 - 0.1:
        t = rnd.randrange(4)
        if t == 0:
            A.lathe(root, "%s_%d" % (name, k), [(0.0, z), (0.05, z), (0.055, z + 0.12), (0.035, z + 0.15), (0.0, z + 0.15)], mats[0], segs=10, center=(x + 0.06, y, 0))
            x += 0.14
        elif t == 1:
            K.box(root, "%s_%d" % (name, k), (x + 0.08, y, z + 0.05), (0.15, depth * 0.6, 0.1), mats[1])
            x += 0.19
        elif t == 2:
            K.box(root, "%s_%d" % (name, k), (x + 0.1, y, z + 0.03), (0.2, depth * 0.7, 0.06), mats[2])
            x += 0.23
        else:
            A.lathe(root, "%s_%d" % (name, k), [(0.0, z), (0.04, z), (0.06, z + 0.06), (0.03, z + 0.11), (0.0, z + 0.11)], mats[3], segs=10, center=(x + 0.07, y, 0))
            x += 0.15
        k += 1


def framed(g, name, z, w, h, text=None, x=0.0, m_ink=None):
    """Duvarda çerçeveli yazı / tablo (çivi + çerçeve + kâğıt + isteğe bağlı kanji)."""
    frame = K.mat("M_frame_wood", (0.30, 0.20, 0.12)); paper = K.mat("M_frame_paper", (0.93, 0.90, 0.80))
    K.box(g, name + "_fr", (x, -0.015, z), (w, 0.03, h), frame)
    K.box(g, name + "_pp", (x, -0.031, z), (w - 0.06, 0.003, h - 0.06), paper)
    if text:
        I.kanji(g, name + "_tx", text, (x, -0.034, z), min(w, h) * 0.55 / max(1, len(text)) * (1 if len(text) == 1 else 1.6), m_ink or K.mat("M_ink", (0.10, 0.09, 0.09)), depth=0.002)


def hanging_cord(root, name, x, y, z_top, z_bot, mat=None):
    A.pipe(root, name, (x, y, z_top), (x, y, z_bot), 0.004, mat or K.mat("M_rope", (0.30, 0.22, 0.15)), segs=4)
