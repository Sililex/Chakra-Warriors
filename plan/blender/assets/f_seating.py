"""CW03 mobilya: oturma + masa grubu (bench chair pad stool low table desk school office nightstand).
Ölçüler modeller.csv; oturum temas yüzeyi koltuk.csv ust_yerel ile aynı (chair/bench 0,46, stool 0,48, pad 0,12).
Ön = +Y (oturanın baktığı yön; masada oturanın tarafı / çekmece yüzü). Çalıştır:
  blender -b --python f_seating.py -- [id ...]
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


# ------------------------------------------------------------------ oturma
def b_chair():
    r, m = start("chair")
    SEAT = 0.46
    # oturak: 0,035 kalas, üst yüz tam 0,46
    F.B(r, "seat", (0, 0.015, SEAT - 0.0175), (0.56, 0.53, 0.035), m["wl"], 0.008)
    F.B(r, "seat_apron_f", (0, 0.26, SEAT - 0.065), (0.50, 0.02, 0.06), m["wm"])
    F.B(r, "seat_apron_b", (0, -0.24, SEAT - 0.065), (0.50, 0.02, 0.06), m["wm"])
    for s in (-1, 1):
        F.B(r, "seat_apron_s%d" % s, (s * 0.25, 0.01, SEAT - 0.065), (0.02, 0.48, 0.06), m["wm"])
        # ön ayak
        F.leg(r, "legf%d" % s, s * 0.26, 0.25, 0.04, 0.04, SEAT - 0.035, m["wm"], m["ct"])
        # arka ayak = sırt dikmesi (iki ince dikme, 0,9'a kadar)
        F.leg(r, "legb%d" % s, s * 0.26, -0.265, 0.035, 0.03, 0.88, m["wd"], m["ct"])
        F.B(r, "str%d" % s, (s * 0.26, -0.005, 0.15), (0.022, 0.49, 0.025), m["wm"])   # yan kayıt
    F.B(r, "back_top", (0, -0.265, 0.875), (0.58, 0.032, 0.05), m["wd"], 0.006)      # sırt üst kayıtı
    F.B(r, "back_mid", (0, -0.265, 0.68), (0.50, 0.02, 0.035), m["wd"])
    F.B(r, "str_f", (0, 0.25, 0.20), (0.50, 0.02, 0.022), m["wm"])
    F.col_full(r, "seat", 0.56, 0.53, SEAT, y=0.0)
    F.fin(r, "f_chair")


def b_bench():
    r, m = start("bench")
    SEAT = 0.46
    o = F.B(r, "seat", (0, 0, SEAT - 0.03), (0.65, 0.56, 0.06), m["wl"])
    F.bv(o, 0.025, 3)                         # yuvarlak kenar
    for s in (-1, 1):
        F.B(r, "side%d" % s, (s * 0.27, 0, 0.015 + 0.1925), (0.05, 0.46, 0.385), m["wm"], 0.008)
        F.B(r, "side_ct%d" % s, (s * 0.27, 0, 0.0075), (0.048, 0.44, 0.015), m["ct"])
        # modül bağlantı pimleri (yan yana dizilince komşu modüle geçen koyu dübel)
        F.B(r, "pin%d_f" % s, (s * 0.3175, 0.14, SEAT - 0.03), (0.015, 0.04, 0.025), m["wd"])
        F.B(r, "pin%d_b" % s, (s * 0.3175, -0.14, SEAT - 0.03), (0.015, 0.04, 0.025), m["wd"])
    F.B(r, "stretch", (0, -0.12, 0.12), (0.49, 0.04, 0.05), m["wd"])
    F.B(r, "apron_f", (0, 0.24, SEAT - 0.09), (0.49, 0.025, 0.05), m["wm"])
    F.col_full(r, "seat", 0.65, 0.56, SEAT)
    F.fin(r, "f_bench")


def b_pad():
    r, m = start("pad")
    W, D, H = 0.65, 0.62, 0.12
    F.pillow(r, "cushion", 0, 0, 0, W - 0.012, D - 0.012, H + 0.015, 0.015, m["indigo"], nx=6, ny=6, edge_drop=0.3)
    # dikiş şeridi: yan yüzlerde koyu bant
    for s in (-1, 1):
        F.B(r, "band_x%d" % s, (s * (W / 2 - 0.004), 0, 0.055), (0.008, D - 0.02, 0.018), m["wd"])
        F.B(r, "band_y%d" % s, (0, s * (D / 2 - 0.004), 0.055), (W - 0.02, 0.008, 0.018), m["wd"])
    # basık merkez: düğüm (tuft)
    K.cyl(r, "tuft", (0, 0, H + 0.002), 0.016, 0.012, m["linen"], segs=8)
    F.fin(r, "f_pad")


def b_stool():
    r, m = start("stool")
    SEAT = 0.48
    A.lathe(r, "seat", [(0.0, SEAT - 0.045), (0.225, SEAT - 0.045), (0.24, SEAT - 0.03), (0.238, SEAT - 0.008),
                        (0.22, SEAT), (0.0, SEAT)], m["wl"], segs=20)
    for i in range(4):
        a = math.radians(45 + 90 * i)
        top = (math.cos(a) * 0.15, math.sin(a) * 0.15, SEAT - 0.045)
        bot = (math.cos(a) * 0.205, math.sin(a) * 0.205, 0.015)
        A.pipe(r, "leg%d" % i, bot, top, 0.019, m["wm"], segs=8)
        A.pipe(r, "leg_ct%d" % i, (bot[0], bot[1], 0.0), bot, 0.018, m["ct"], segs=8)
    # ayak halkası (z 0,18'de bacak eksenine oturur)
    zr = 0.18
    rr = 0.205 + (0.15 - 0.205) * (zr - 0.015) / (SEAT - 0.045 - 0.015)
    F.torus(r, "ring", (0, 0, zr), rr, 0.012, m["wd"], maj=16, mnr=4)
    F.colonly(r, "seat_col", (0, 0, SEAT / 2), (0.42, 0.42, SEAT))
    F.fin(r, "f_stool")


# ------------------------------------------------------------------ masalar
def b_low():
    r, m = start("low")
    W, D, H = 1.1, 0.72, 0.37
    F.B(r, "top", (0, 0, H - 0.0175), (W, D, 0.035), m["wm"], 0.012)          # pahlı tabla
    for s in (-1, 1):   # koyu kenar bandı (tabla altı etek)
        F.B(r, "edge_y%d" % s, (0, s * (D / 2 - 0.045), H - 0.06), (W - 0.1, 0.025, 0.05), m["wd"])
        F.B(r, "edge_x%d" % s, (s * (W / 2 - 0.05), 0, H - 0.06), (0.025, D - 0.1, 0.05), m["wd"])
    hz = H - 0.085
    L = math.hypot(0.56, hz - 0.03)
    ang = math.atan2(hz - 0.03, 0.56)
    for s in (-1, 1):
        x = s * 0.42
        for k in (-1, 1):   # kısa çapraz ayak (yandan X)
            F.B(r, "x%d_%d" % (s, k), (x + k * 0.022, 0, 0.03 + (hz - 0.03) / 2), (0.035, L, 0.045), m["wd"], rot=(k * ang, 0, 0))
        F.B(r, "run%d" % s, (x, 0, 0.0225), (0.08, 0.62, 0.03), m["wd"], 0.004)   # taban kızağı
        F.B(r, "run_ct%d" % s, (x, 0, 0.004), (0.078, 0.6, 0.008), m["ct"])
    F.col_full(r, "top", W, D, H)
    F.fin(r, "f_low")


def b_table():
    r, m = start("table")
    W, D, H = 1.1, 0.78, 0.74
    pw = (D - 0.008) / 2
    for s in (-1, 1):   # iki kalas
        F.B(r, "plank%d" % s, (0, s * (pw / 2 + 0.004), H - 0.02), (W, pw, 0.04), m["wm"], 0.006)
    F.B(r, "groove", (0, 0, H - 0.024), (W - 0.01, 0.012, 0.03), m["wd"])        # kalas arası derz
    for sx in (-1, 1):
        for sy in (-1, 1):
            F.leg(r, "leg%d%d" % (sx, sy), sx * 0.47, sy * 0.30, 0.06, 0.06, H - 0.04, m["wd"], m["ct"])
        F.B(r, "apr_x%d" % sx, (sx * 0.47, 0, H - 0.08), (0.025, 0.54, 0.08), m["wd"])
    for sy in (-1, 1):
        F.B(r, "apr_y%d" % sy, (0, sy * 0.30, H - 0.08), (0.88, 0.025, 0.08), m["wd"])
    F.col_full(r, "top", W, D, H)
    F.fin(r, "f_table")


def b_desk():
    r, m = start("desk")
    W, D, H = 1.15, 0.65, 0.73
    F.B(r, "top", (0, 0, H - 0.0175), (W, D, 0.035), m["wl"], 0.006)
    for sx in (-1, 1):
        for sy in (-1, 1):
            F.leg(r, "leg%d%d" % (sx, sy), sx * 0.54, sy * 0.285, 0.05, 0.05, H - 0.035, m["wm"], m["ct"])
        F.B(r, "side%d" % sx, (sx * 0.54, 0, H - 0.08), (0.025, 0.52, 0.09), m["wm"])
        F.B(r, "low_str%d" % sx, (sx * 0.54, 0, 0.12), (0.025, 0.52, 0.03), m["wm"])
    # arka çıta (oturana karşı taraf: -Y), diz boşluğunu kapatmaz
    F.B(r, "back_rail", (0, -0.285, 0.60), (1.03, 0.025, 0.10), m["wd"])
    F.B(r, "back_low", (0, -0.285, 0.12), (1.03, 0.025, 0.03), m["wd"])
    # tek çekmece (sağda, oturan tarafa +Y açılır)
    F.B(r, "drw_box", (0.33, 0.0, H - 0.035 - 0.06), (0.38, 0.56, 0.12), m["wm"])
    F.B(r, "drw_front", (0.33, 0.288, H - 0.035 - 0.06), (0.36, 0.02, 0.10), m["wl"], 0.004)
    F.B(r, "drw_gap", (0.33, 0.281, H - 0.035 - 0.06), (0.375, 0.006, 0.112), m["wd"])
    K.cyl(r, "drw_pull", (0.33, 0.305, H - 0.035 - 0.06), 0.014, 0.018, m["wd"], segs=8, axis='Y')
    # mürekkep lekesi (düz koyu ton, tabla yüzünde)
    K.cyl(r, "ink", (0.36, -0.16, H + 0.0008), 0.05, 0.0016, m["ink"], segs=12)
    K.cyl(r, "ink2", (0.43, -0.11, H + 0.0008), 0.018, 0.0016, m["ink"], segs=8)
    F.col_full(r, "top", W, D, H)
    F.fin(r, "f_desk")


def b_school():
    r, m = start("school")
    W, D, H = 1.05, 0.56, 0.68
    # arka düz şerit (kalem oluğu) + öğrenciye (+Y) doğru eğimli tabla
    F.B(r, "flat", (0, -0.24, H - 0.015), (W, 0.08, 0.03), m["wd"], 0.004)
    F.B(r, "pen_groove", (0, -0.24, H - 0.0005), (W - 0.2, 0.02, 0.002), m["ct"])
    yb, yf, zb, zf = -0.20, 0.28, H, H - 0.045
    ang = math.atan2(zb - zf, yf - yb)
    F.B(r, "slope", (0, (yb + yf) / 2, (zb + zf) / 2 - 0.015), (W, math.hypot(yf - yb, zb - zf), 0.03), m["wl"], 0.005,
        rot=(-ang, 0, 0))
    for sx in (-1, 1):
        for sy, hh in ((-1, H - 0.03), (1, H - 0.075)):
            F.leg(r, "leg%d%d" % (sx, sy), sx * 0.48, sy * 0.24, 0.045, 0.045, hh, m["wm"], m["ct"])
        F.B(r, "side_str%d" % sx, (sx * 0.48, 0, 0.13), (0.025, 0.44, 0.03), m["wm"])
        F.B(r, "side_apr%d" % sx, (sx * 0.48, -0.02, H - 0.10), (0.025, 0.44, 0.05), m["wm"])
    F.B(r, "back_str", (0, -0.24, 0.13), (0.92, 0.025, 0.03), m["wd"])    # alt açık: yalnız arkada ayak çıtası
    F.col_full(r, "top", W, D, H)
    F.fin(r, "f_school")


def b_office():
    r, m = start("office")
    W, D, H = 1.9, 0.8, 0.76
    F.B(r, "top", (0, 0, H - 0.02), (W, D, 0.04), m["wm"], 0.01)
    F.B(r, "top_edge", (0, 0, H - 0.05), (W - 0.04, D - 0.04, 0.02), m["wd"])
    # sol uç paneli
    F.B(r, "end_L", (-0.91, 0, 0.015 + (H - 0.06 - 0.015) / 2), (0.05, D - 0.06, H - 0.06 - 0.015), m["wm"], 0.006)
    F.B(r, "end_L_ct", (-0.91, 0, 0.0075), (0.05, D - 0.08, 0.015), m["ct"])
    # sağda geniş yan tabla: üç çekmece, oturan tarafa (+Y)
    px0, px1 = 0.33, 0.92
    pw = px1 - px0
    F.B(r, "ped", ((px0 + px1) / 2, 0, 0.06 + (H - 0.06 - 0.06) / 2), (pw, D - 0.06, H - 0.12), m["wm"], 0.006)
    F.B(r, "ped_plinth", ((px0 + px1) / 2, 0.01, 0.03 + 0.0075), (pw - 0.04, D - 0.1, 0.045), m["wd"])
    F.B(r, "ped_ct", ((px0 + px1) / 2, 0.01, 0.0075), (pw - 0.04, D - 0.1, 0.015), m["ct"])
    zs = [0.16, 0.37, 0.56]
    hs = [0.19, 0.19, 0.15]
    for i, (z, h) in enumerate(zip(zs, hs)):
        F.B(r, "drw%d" % i, ((px0 + px1) / 2, D / 2 - 0.03 + 0.008, z), (pw - 0.05, 0.016, h - 0.02), m["wl"], 0.004)
        F.B(r, "pull%d" % i, ((px0 + px1) / 2, D / 2 - 0.03 + 0.02, z + h / 2 - 0.045), (0.14, 0.012, 0.02), m["wd"])
    # sade ön levha (ziyaretçi tarafı -Y), diz boşluğu +Y'den açık
    F.B(r, "modesty", ((-0.885 + px0) / 2, -D / 2 + 0.06, 0.45), (px0 + 0.885, 0.025, 0.46), m["wd"])
    F.col_full(r, "top", W, D, H)
    F.fin(r, "f_office")


def b_nightstand():
    r, m = start("nightstand")
    W, D, H = 0.52, 0.48, 0.62
    F.B(r, "top", (0, 0, H - 0.0125), (W, D, 0.025), m["wl"], 0.006)
    F.B(r, "body", (0, -0.01, 0.06 + (H - 0.025 - 0.06) / 2), (W - 0.03, D - 0.04, H - 0.025 - 0.06), m["wm"])
    for sx in (-1, 1):
        for sy in (-1, 1):
            F.leg(r, "foot%d%d" % (sx, sy), sx * 0.21, sy * 0.18, 0.05, 0.05, 0.06, m["wd"], m["ct"])
    for i, z in enumerate((0.19, 0.42)):
        F.B(r, "drw%d" % i, (0, D / 2 - 0.03 + 0.006, z), (W - 0.07, 0.014, 0.2), m["wl"], 0.004)
        # içe çekik kulp: çekmece yüzünde koyu oyuk + iç dudak
        F.B(r, "pull%d" % i, (0, D / 2 - 0.03 + 0.012, z + 0.06), (0.12, 0.004, 0.03), m["ct"])
        F.B(r, "pull_lip%d" % i, (0, D / 2 - 0.03 + 0.008, z + 0.072), (0.12, 0.012, 0.006), m["wd"])
    F.col_full(r, "box", W, D, H)
    F.fin(r, "f_nightstand")


F.run({"chair": b_chair, "bench": b_bench, "pad": b_pad, "stool": b_stool, "low": b_low, "table": b_table,
       "desk": b_desk, "school": b_school, "office": b_office, "nightstand": b_nightstand}, argv)
