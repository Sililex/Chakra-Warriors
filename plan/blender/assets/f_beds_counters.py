"""CW03 mobilya: yataklar + tezgâhlar (futon bed med counter kitchen ramen bath crock).
Ön = +Y. Yataklarda baş (yastık) -Y ucunda (duvar tarafı), sedirde baş -X ucunda.
Bankoda (counter / ramen) +Y = görevli tarafı (çekmece, raf), -Y = müşteri paneli / diz nişi
(plan: görevli d+1,1'de 180'e bakar, ayakta müşteri d-1,1).
Renk varyantları: aynı geometri, ayrı glb (<ad>_v2 / _v3), değişen malzeme M_<ad>_v1 -> _v2 / _v3.
  blender -b --python f_beds_counters.py -- [id ...]
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _furn_kit as F
import asset_kit as K
import _prop_anim as A

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def start(id_):
    K.reset()
    return K.root("f_" + id_), F.M()


def water():
    return K.mat("M_fwater", (0.46, 0.68, 0.70), rough=0.3)


# ------------------------------------------------------------------ yataklar
def b_futon():
    r, m = start("futon")
    W, D, H = 1.05, 2.0, 0.22
    v = [K.mat("M_futon_v1", (0.90, 0.87, 0.80)), K.mat("M_futon_v2", (0.58, 0.64, 0.76)), K.mat("M_futon_v3", (0.74, 0.55, 0.45))]
    F.pillow(r, "mat1", 0, 0, 0, W, D, 0.055, 0.0, m["linen"], nx=4, ny=8, edge_drop=0.35)           # alt kat
    F.pillow(r, "mat2", 0, 0, 0.05, W - 0.05, D - 0.05, 0.06, 0.0, m["white"], nx=4, ny=8, edge_drop=0.35)  # üst kat
    # örtü (kakebuton): ayak ucundan göğse; üst kenarı geri katlanmış bant
    F.pillow(r, "cover", 0, 0.22, 0.10, W - 0.01, 1.54, 0.05, 0.0, v[0], nx=5, ny=8, edge_drop=0.5, crown=0.012)
    F.pillow(r, "cover_fold", 0, -0.50, 0.135, W - 0.02, 0.12, 0.03, 0.0, m["white"], nx=4, ny=2, edge_drop=0.5)
    # yuvarlak yastık baş ucunda (-Y), üst = 0,22
    K.cyl(r, "pillow", (0, -0.78, 0.11 + 0.055), 0.055, 0.48, m["white"], segs=12, axis='X')
    for s in (-1, 1):
        K.cyl(r, "pillow_end%d" % s, (s * 0.243, -0.78, 0.165), 0.05, 0.006, m["linen"], segs=12, axis='X')
    F.colonly(r, "futon_col", (0, 0, 0.08), (W, D, 0.16))
    F.fin(r, "f_futon", variants={"v2": {"M_futon_v1": v[1]}, "v3": {"M_futon_v1": v[2]}})


def b_bed():
    r, m = start("bed")
    W, D, H = 1.1, 2.12, 0.66
    v = [K.mat("M_bed_v1", (0.62, 0.74, 0.72)), K.mat("M_bed_v2", (0.88, 0.83, 0.70)), K.mat("M_bed_v3", (0.80, 0.62, 0.58))]
    for sx in (-1, 1):
        for sy in (-1, 1):
            F.leg(r, "leg%d%d" % (sx, sy), sx * 0.51, sy * 1.02, 0.05, 0.05, 0.42, m["wd"], m["ct"])
        F.B(r, "rail%d" % sx, (sx * 0.51, 0, 0.36), (0.04, 1.99, 0.10), m["wm"], 0.005)
    F.B(r, "slats", (0, 0, 0.40), (0.98, 1.98, 0.02), m["wm"])
    F.B(r, "head", (0, -1.035, 0.38 + 0.14), (1.1, 0.05, 0.28), m["wm"], 0.008)      # alçak başlık (üst 0,66)
    F.B(r, "head_cap", (0, -1.035, 0.654), (1.1, 0.05, 0.012), m["wd"])
    F.B(r, "foot", (0, 1.035, 0.38 + 0.07), (1.1, 0.05, 0.14), m["wm"], 0.008)
    F.pillow(r, "mattress", 0, 0, 0.41, 1.0, 1.96, 0.15, 0.0, m["white"], nx=4, ny=8, edge_drop=0.3)
    F.pillow(r, "pillow", 0, -0.78, 0.555, 0.60, 0.34, 0.105, 0.02, m["white"], nx=4, ny=3, edge_drop=0.7)
    # katlı çarşaf / battaniye ayak ucunda (iki kat görünür)
    F.pillow(r, "fold1", 0, 0.70, 0.555, 0.98, 0.46, 0.04, 0.0, v[0], nx=4, ny=3, edge_drop=0.5)
    F.pillow(r, "fold2", 0, 0.66, 0.59, 0.94, 0.36, 0.035, 0.0, v[0], nx=4, ny=3, edge_drop=0.5)
    F.col_full(r, "bed", W, D, 0.56)
    F.fin(r, "f_bed", variants={"v2": {"M_bed_v1": v[1]}, "v3": {"M_bed_v1": v[2]}})


def b_med():
    r, m = start("med")
    W, D, H = 1.85, 0.85, 0.78
    padm = K.mat("M_fmed_pad", (0.36, 0.50, 0.50))
    F.B(r, "plinth", (0, -0.02, 0.0075 + 0.03), (W - 0.12, D - 0.14, 0.06), m["wd"])
    F.B(r, "plinth_ct", (0, -0.02, 0.0075), (W - 0.12, D - 0.14, 0.015), m["ct"])
    F.B(r, "body", (0, -0.01, 0.06 + 0.28), (W - 0.06, D - 0.08, 0.56), m["wm"])
    F.B(r, "frame", (0, 0, 0.64), (W, D, 0.04), m["wd"], 0.006)
    # etek paneli (+Y ön, kumaş) + dikiş çizgileri
    F.B(r, "skirt", (0, D / 2 - 0.035, 0.335), (W - 0.1, 0.014, 0.53), m["linen"])
    for i in range(5):
        F.B(r, "skirt_seam%d" % i, (-0.72 + i * 0.36, D / 2 - 0.027, 0.335), (0.012, 0.004, 0.50), m["wm"])
    F.pillow(r, "mattress", 0, 0, 0.66, W - 0.05, D - 0.05, 0.07, 0.0, padm, nx=8, ny=4, edge_drop=0.3)
    F.pillow(r, "head", -0.70, 0, 0.725, 0.34, 0.56, 0.055, 0.01, padm, nx=3, ny=4, edge_drop=0.6)   # baş -X
    F.B(r, "paper", (0.18, 0, 0.7315), (1.26, 0.50, 0.003), m["paper"])   # muayene kâğıdı
    F.col_full(r, "med", W, D, 0.73)
    F.fin(r, "f_med")


# ------------------------------------------------------------------ tezgâhlar
def b_counter():
    r, m = start("counter")
    W, D, H = 2.2, 0.74, 1.0
    F.B(r, "top", (0, 0, H - 0.02), (W, D, 0.04), m["wm"], 0.008)
    # müşteri ön paneli (-Y) + çift çıta
    F.B(r, "front", (0, -D / 2 + 0.05, 0.06 + 0.45), (W - 0.06, 0.03, 0.90), m["wl"])
    for z in (0.70, 0.78):
        F.B(r, "slat%.2f" % z, (0, -D / 2 + 0.03, z), (W - 0.1, 0.02, 0.035), m["wd"], 0.003)
    for s in (-1, 1):
        F.B(r, "stile%d" % s, (s * (W / 2 - 0.05), -D / 2 + 0.03, 0.06 + 0.45), (0.06, 0.03, 0.90), m["wd"])
    F.B(r, "kick", (0, -D / 2 + 0.08, 0.0075 + 0.025), (W - 0.06, 0.03, 0.05), m["wd"])
    F.B(r, "kick_ct", (0, -D / 2 + 0.08, 0.0075), (W - 0.06, 0.03, 0.015), m["ct"])
    # sol uç kapalı, sağ uç açık (yan dönüş açık: görevli rafı yandan görünür / erişilir)
    F.B(r, "end_L", (-W / 2 + 0.02, 0.02, 0.48), (0.04, D - 0.04, 0.96), m["wm"])
    F.B(r, "end_L_ct", (-W / 2 + 0.02, 0.02, 0.0075), (0.04, D - 0.06, 0.015), m["ct"])
    F.B(r, "end_R_post", (W / 2 - 0.03, -D / 2 + 0.1, 0.48), (0.05, 0.05, 0.96), m["wd"])
    F.B(r, "end_R_post_b", (W / 2 - 0.03, D / 2 - 0.04, 0.48), (0.05, 0.05, 0.96), m["wd"])
    # görevli tarafı (+Y): raflar + orta bölme + para çekmecesi
    F.B(r, "shelf_lo", (0, 0.02, 0.07), (W - 0.1, D - 0.16, 0.025), m["wm"])
    F.B(r, "shelf_mid", (0, 0.02, 0.45), (W - 0.1, D - 0.16, 0.025), m["wm"])
    F.B(r, "divider", (0, 0.02, 0.48), (0.03, D - 0.16, 0.86), m["wm"])
    F.B(r, "drawer", (-0.5, D / 2 - 0.03, H - 0.09), (0.6, 0.02, 0.09), m["wl"], 0.004)
    K.cyl(r, "drawer_pull", (-0.5, D / 2 - 0.012, H - 0.09), 0.013, 0.02, m["wd"], segs=8, axis='Y')
    # görevli rafında birkaç düz ton kutu (stok)
    for i, (x, w, h, mm) in enumerate(((-0.8, 0.28, 0.2, "linen"), (-0.45, 0.22, 0.28, "wl"), (0.35, 0.3, 0.16, "indigo"), (0.7, 0.24, 0.22, "linen"))):
        F.B(r, "stock%d" % i, (x, 0.05, 0.4625 + h / 2 if i < 2 else 0.0825 + h / 2), (w, 0.3, h), m[mm], 0.004)
    F.col_full(r, "counter", W, D, H)
    F.fin(r, "f_counter")


def b_kitchen():
    r, m = start("kitchen")
    W, D, H = 1.9, 0.62, 0.92
    T = 0.04
    sx0, sx1, sy0, sy1 = -0.78, -0.26, -0.18, 0.17      # evye çukuru
    zt = H - T
    F.B(r, "top_L", ((-W / 2 + sx0) / 2, 0, H - T / 2), (sx0 + W / 2, D, T), m["stone"], 0.004)
    F.B(r, "top_R", ((sx1 + W / 2) / 2, 0, H - T / 2), (W / 2 - sx1, D, T), m["stone"], 0.004)
    F.B(r, "top_B", ((sx0 + sx1) / 2, (-D / 2 + sy0) / 2, H - T / 2), (sx1 - sx0, sy0 + D / 2, T), m["stone"])
    F.B(r, "top_F", ((sx0 + sx1) / 2, (sy1 + D / 2) / 2, H - T / 2), (sx1 - sx0, D / 2 - sy1, T), m["stone"])
    # çukur (seramik iç yüzler + taban + tahliye)
    bz = zt - 0.16
    F.B(r, "basin_bot", ((sx0 + sx1) / 2, (sy0 + sy1) / 2, bz - 0.01), (sx1 - sx0, sy1 - sy0, 0.02), m["ceramic"])
    for s, (cx, cy, w, d) in enumerate((((sx0 + sx1) / 2, sy0 + 0.01, sx1 - sx0, 0.02), ((sx0 + sx1) / 2, sy1 - 0.01, sx1 - sx0, 0.02),
                                         (sx0 + 0.01, (sy0 + sy1) / 2, 0.02, sy1 - sy0), (sx1 - 0.01, (sy0 + sy1) / 2, 0.02, sy1 - sy0))):
        F.B(r, "basin_w%d" % s, (cx, cy, (bz + zt) / 2), (w, d, zt - bz), m["ceramic"])
    K.cyl(r, "drain", ((sx0 + sx1) / 2, (sy0 + sy1) / 2, bz + 0.001), 0.028, 0.002, m["ct"], segs=10)
    K.cyl(r, "drain_ring", ((sx0 + sx1) / 2, (sy0 + sy1) / 2, bz + 0.0015), 0.036, 0.002, m["metal"], segs=10)
    # arka sıçrama levhası + musluk (çukurun arkasından)
    F.B(r, "splash", (0, -D / 2 + 0.01, H + 0.06), (W, 0.02, 0.12), m["ceramic"])
    fx = (sx0 + sx1) / 2
    A.pipe(r, "tap_riser", (fx, -0.26, H), (fx, -0.26, H + 0.20), 0.014, m["brass"], segs=8)
    A.pipe(r, "tap_arm", (fx, -0.26, H + 0.19), (fx, -0.06, H + 0.19), 0.012, m["brass"], segs=8)
    A.pipe(r, "tap_spout", (fx, -0.06, H + 0.195), (fx, -0.06, H + 0.14), 0.011, m["brass"], segs=8)
    F.B(r, "tap_handle", (fx, -0.26, H + 0.215), (0.09, 0.016, 0.014), m["wd"])
    # gövde
    # gövde: çukurun altında alçak (çukur tabanı 0,72), iki yanda tam boy
    F.B(r, "body_L", ((-W / 2 + 0.02 + sx0) / 2, -0.02, 0.06 + (zt - 0.06) / 2), (sx0 + W / 2 - 0.02, D - 0.1, zt - 0.06), m["wm"])
    F.B(r, "body_S", ((sx0 + sx1) / 2, -0.02, 0.06 + (bz - 0.02 - 0.06) / 2), (sx1 - sx0, D - 0.1, bz - 0.02 - 0.06), m["wm"])
    F.B(r, "body_R", ((sx1 + W / 2 - 0.02) / 2, -0.02, 0.06 + (zt - 0.06) / 2), (W / 2 - 0.02 - sx1, D - 0.1, zt - 0.06), m["wm"])
    F.B(r, "plinth", (0, -0.03, 0.0075 + 0.0225), (W - 0.06, D - 0.12, 0.045), m["wd"])
    F.B(r, "plinth_ct", (0, -0.03, 0.0075), (W - 0.06, D - 0.12, 0.015), m["ct"])
    # evye altı: keten etek (pileli) + çubuk
    ex0, ex1 = -W / 2 + 0.04, -0.12
    n = 14
    pts = []
    for i in range(n + 1):
        pts.append((ex0 + (ex1 - ex0) * i / n, D / 2 - 0.035 + (0.012 if i % 2 else -0.004)))
    back = [(x, y - 0.006) for x, y in pts[::-1]]
    K.poly_prism(r, "skirt", pts + back, 0.06, zt - 0.03, m["linen"])
    K.cyl(r, "skirt_rod", ((ex0 + ex1) / 2, D / 2 - 0.035, zt - 0.025), 0.008, ex1 - ex0 + 0.04, m["metal"], segs=6, axis='X')
    # sağ: seramik ön yüz + derzler
    tx0, tx1 = -0.10, W / 2 - 0.02
    F.B(r, "tiles", ((tx0 + tx1) / 2, D / 2 - 0.045, 0.06 + (zt - 0.06) / 2), (tx1 - tx0, 0.014, zt - 0.06), m["ceramic"])
    for k in range(1, 6):
        F.B(r, "gh%d" % k, ((tx0 + tx1) / 2, D / 2 - 0.037, 0.06 + k * (zt - 0.06) / 6), (tx1 - tx0, 0.003, 0.008), m["grout"])
    for k in range(1, 7):
        F.B(r, "gv%d" % k, (tx0 + k * (tx1 - tx0) / 7, D / 2 - 0.037, 0.06 + (zt - 0.06) / 2), (0.008, 0.003, zt - 0.06), m["grout"])
    F.B(r, "board", (0.45, 0.04, H + 0.01), (0.42, 0.26, 0.02), m["wl"], 0.004)    # kesme tahtası
    F.col_full(r, "kitchen", W, D, H)
    F.fin(r, "f_kitchen")


def b_ramen():
    r, m = start("ramen")
    W, D, H = 4.8, 0.66, 1.0
    LEDGE = 0.76
    # müşteri yeme rafı (-Y), altı açık diz nişi
    F.B(r, "ledge", (0, -0.15, LEDGE - 0.02), (W - 0.08, 0.36, 0.04), m["wl"], 0.008)
    F.B(r, "riser", (0, 0.035, (LEDGE + H - 0.04) / 2), (W - 0.08, 0.03, H - 0.04 - LEDGE), m["wd"])
    F.B(r, "serve", (0, 0.18, H - 0.02), (W - 0.08, 0.30, 0.04), m["wm"], 0.008)
    F.B(r, "body_front", (0, 0.01, 0.06 + (LEDGE - 0.04 - 0.06) / 2), (W - 0.08, 0.03, LEDGE - 0.1), m["wm"])
    for i in range(9):   # ön panelde düşey çıtalar
        F.B(r, "bf_slat%d" % i, (-2.2 + i * 0.55, -0.01, 0.06 + (LEDGE - 0.1) / 2), (0.03, 0.015, LEDGE - 0.1), m["wd"])
    for k in range(5):   # görevli tarafı açık raf: yalnız taşıyıcı dikmeler
        F.B(r, "staff_post%d" % k, (-2.0 + k * 1.0, 0.30, 0.06 + (H - 0.04 - 0.06) / 2), (0.04, 0.04, H - 0.1), m["wd"])
    F.B(r, "staff_shelf", (0, 0.17, 0.42), (W - 0.1, 0.26, 0.025), m["wm"])
    F.B(r, "staff_bot", (0, 0.17, 0.07), (W - 0.1, 0.26, 0.025), m["wm"])
    F.B(r, "kick", (0, 0.17, 0.0075 + 0.025), (W - 0.1, 0.3, 0.05), m["wd"])
    F.B(r, "kick_ct", (0, 0.17, 0.0075), (W - 0.1, 0.3, 0.015), m["ct"])
    for s in (-1, 1):   # uç panelleri (L profil)
        K.side_prism(r, "end%d" % s, [(-0.33, 0.0), (-0.33, LEDGE), (0.0, LEDGE), (0.0, H), (0.33, H), (0.33, 0.0)],
                     s * W / 2 - 0.04 if s > 0 else -W / 2, s * W / 2 if s > 0 else -W / 2 + 0.04, m["wd"])
    # ayak dayama borusu (müşteri)
    K.cyl(r, "footrail", (0, -0.25, 0.18), 0.018, W - 0.12, m["metal"], segs=8, axis='X')
    for k in range(3):
        F.B(r, "fr_brk%d" % k, (-1.6 + 1.6 * k, -0.12, 0.18), (0.03, 0.26, 0.025), m["metal"])
    # 4 oturma yeri: servis rafında baharat kabı + çubuk kutusu, görevli rafında kâse yığınları
    for i, x in enumerate((-1.8, -0.6, 0.6, 1.8)):
        K.cyl(r, "pepper%d" % i, (x - 0.18, 0.12, H + 0.05), 0.025, 0.10, m["clay_d"], segs=8)
        F.B(r, "chop%d" % i, (x + 0.12, 0.12, H + 0.06), (0.14, 0.07, 0.12), m["wd"], 0.004)
        F.B(r, "chop_in%d" % i, (x + 0.12, 0.12, H + 0.125), (0.12, 0.05, 0.012), m["wl"])
        for b in range(3):
            A.lathe(r, "bowl%d_%d" % (i, b), [(0.0, 0.445 + b * 0.045), (0.05, 0.445 + b * 0.045), (0.09, 0.49 + b * 0.045),
                                              (0.08, 0.49 + b * 0.045), (0.0, 0.46 + b * 0.045)], m["ceramic"], segs=12, center=(x, 0.17, 0))
    F.colonly(r, "ramen_hi", (0, 0.0, (LEDGE - 0.04 + H) / 2), (W, D, H - LEDGE + 0.04))
    F.colonly(r, "ramen_body", (0, 0.17, (LEDGE - 0.04) / 2), (W, 0.32, LEDGE - 0.04))
    F.fin(r, "f_ramen")


def b_bath():
    r, m = start("bath")
    W0, D0, H = 1.55, 0.95, 0.65
    W, D = W0 - 0.067, D0 - 0.024    # kabuk; çember + gider kabuk dışında kalır (toplam 1,55 x 0,95)
    CX = 0.0215
    T = 0.06
    RIM = 0.06
    zr = H - RIM
    for s in (-1, 1):
        F.B(r, "wall_y%d" % s, (0, s * (D / 2 - T / 2), 0.04 + (zr - 0.04) / 2), (W, T, zr - 0.04), m["wm"])
        F.B(r, "wall_x%d" % s, (s * (W / 2 - T / 2), 0, 0.04 + (zr - 0.04) / 2), (T, D - 2 * T, zr - 0.04), m["wm"])
    F.B(r, "floor", (0, 0, 0.07), (W - 2 * T, D - 2 * T, 0.06), m["wm"])
    # tahta dikme çizgileri (kabuk kalasları)
    for i in range(1, 9):
        x = -W / 2 + i * W / 9
        for s in (-1, 1):
            F.B(r, "stave%d_%d" % (i, s), (x, s * (D / 2 + 0.001), 0.04 + (zr - 0.04) / 2), (0.008, 0.004, zr - 0.06), m["wd"])
    # iki çember
    for z in (0.14, 0.48):
        for s in (-1, 1):
            F.B(r, "hoop_y%.2f_%d" % (z, s), (0, s * (D / 2 + 0.006), z), (W + 0.012, 0.012, 0.035), m["metal"])
            F.B(r, "hoop_x%.2f_%d" % (z, s), (s * (W / 2 + 0.006), 0, z), (0.012, D + 0.012, 0.035), m["metal"])
    # taş dudak
    for s in (-1, 1):
        F.B(r, "rim_y%d" % s, (0, s * (D / 2 - 0.045), zr + RIM / 2), (W, 0.09, RIM), m["stone"], 0.008)
        F.B(r, "rim_x%d" % s, (s * (W / 2 - 0.045), 0, zr + RIM / 2), (0.09, D - 0.18, RIM), m["stone"], 0.008)
    # su yüzeyi (dudağın 13 cm altında)
    F.B(r, "water", (0, 0, 0.51), (W - 2 * T, D - 2 * T, 0.01), water())
    # taban kızakları + temas
    for s in (-1, 1):
        F.B(r, "runner%d" % s, (s * 0.55, 0, 0.0075 + 0.0125), (0.08, D - 0.04, 0.025), m["wd"])
        F.B(r, "runner_ct%d" % s, (s * 0.55, 0, 0.0075), (0.08, D - 0.06, 0.015), m["ct"])
    # tahliye: -X ucunda dipte pirinç flanş + ahşap tıpa, aşağı yere inen gider borusu
    K.cyl(r, "drain_flange", (-W / 2 - 0.004, 0.2, 0.11), 0.035, 0.008, m["brass"], segs=10, axis='X')
    K.cyl(r, "drain_plug", (-W / 2 - 0.03, 0.2, 0.11), 0.022, 0.05, m["wl"], segs=8, axis='X')
    A.pipe(r, "drain_pipe", (-W / 2 - 0.02, 0.32, 0.10), (-W / 2 - 0.02, 0.32, 0.0), 0.018, m["metal"], segs=8)
    A.pipe(r, "drain_pipe2", (-W / 2 - 0.004, 0.32, 0.11), (-W / 2 - 0.02, 0.32, 0.10), 0.018, m["metal"], segs=8)
    for o in list(r.children):
        o.location.x += CX
    F.col_full(r, "bath", W0, D0, H)
    F.fin(r, "f_bath")


def b_crock():
    r, m = start("crock")
    prof = [(0.0, 0.0), (0.15, 0.0), (0.17, 0.03), (0.205, 0.17), (0.21, 0.26), (0.195, 0.38), (0.165, 0.46),
            (0.20, 0.47), (0.21, 0.50), (0.195, 0.53), (0.155, 0.53), (0.145, 0.50), (0.148, 0.45)]
    A.lathe(r, "crock", prof + [(0.0, 0.45)], m["clay"], segs=12)
    A.lathe(r, "water", [(0.0, 0.47), (0.149, 0.47), (0.149, 0.472), (0.0, 0.472)], water(), segs=12, smooth=False)
    F.torus(r, "line", (0, 0, 0.33), 0.204, 0.006, m["clay_d"], maj=12, mnr=3)
    A.lathe(r, "foot_ct", [(0.0, 0.0), (0.152, 0.0), (0.152, 0.012), (0.0, 0.012)], m["ct"], segs=12, smooth=False)
    F.fin(r, "f_crock")


F.run({"futon": b_futon, "bed": b_bed, "med": b_med, "counter": b_counter, "kitchen": b_kitchen,
       "ramen": b_ramen, "bath": b_bath, "crock": b_crock}, argv)
