"""Köye özgü mobilya (09_IC_MEKANLAR / 10_ASSET_LISTESI §I): oyuncu evi iç mekânlarında kullanılır.
  f_konoha_tansu        kaidan-dansu (basamaklı sandık-dolap): Konoha geleneksel evi (tatami, engawa) — merdiven altı dolabı
  f_suna_low_table      alçak sekizgen minder masası (kumtaşı tabla, oyma ayak, çay tepsisi) — Suna kubbe evi, yerde oturulur
  f_kiri_leather_chair  koyu deri kulaklı koltuk, düğmeli sırt (Mizukage ofisi deri koltuk referansının ev boyu)
  f_kumo_halter         halter sehpası + halter + dambıl çiftleri (Raikage ofisi halter / ağırlık referansı, Kumo dövüş kültürü)
  f_iwa_stone_bed       kayaya oyulmuş yatak nişi: taş seki + hasır + yorgan, oyma arka / baş duvarı ve sarkan tavan kemeri
  f_ame_metal_bunk      metal ranza (boru çerçeve, perçinli bağlantı, iki şilte, merdiven), Ame kule dairesi
Kurallar _furn_kit ile aynı: pivot taban ortası, ön +Y, sade -colonly çarpışma, M_f* palet + koyu temas izi.
Çalıştır: blender -b --python f_village.py -- [id ...]
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _furn_kit as F
import asset_kit as K
import _prop_anim as A

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
K.OUT_SHOT = os.path.join(K.ROOT_DIR, "Ekran görüntüleri", "2026-12-16", "ic_mekan")


def start(id_):
    K.reset()
    os.makedirs(K.OUT_SHOT, exist_ok=True)
    return K.root("f_" + id_), F.M()


def b_konoha_tansu():
    r, m = start("konoha_tansu")
    W, D = 1.5, 0.5
    steps = [(0.0, 0.75, 1.5), (0.75, 1.5, 0.75)]       # (x0, x1, yükseklik) basamak kütleleri (soldan sağa alçalır)
    for i, (h, x0, x1) in enumerate(((1.5, -0.75, 0.0), (1.05, 0.0, 0.375), (0.6, 0.375, 0.75))):
        cx = (x0 + x1) / 2; w = x1 - x0
        F.B(r, "body%d" % i, (cx, 0, h / 2 + 0.015), (w, D, h - 0.03), m["wm"], 0.006)
        F.B(r, "top%d" % i, (cx, 0, h - 0.01), (w + 0.02, D + 0.02, 0.025), m["wd"])
        F.B(r, "ct%d" % i, (cx, 0, 0.0075), (w, D, 0.015), m["ct"])
        n = int(h / 0.3)
        for k in range(n):
            z = 0.05 + (h - 0.08) * (k + 0.5) / n
            F.B(r, "dr%d_%d" % (i, k), (cx, D / 2 + 0.006, z), (w - 0.06, 0.012, (h - 0.08) / n - 0.03), m["wl"])
            F.B(r, "hd%d_%d" % (i, k), (cx, D / 2 + 0.025, z), (0.12, 0.02, 0.025), m["metal"])
            for s in (-1, 1):
                F.B(r, "cr%d_%d_%d" % (i, k, s), (cx + s * (w / 2 - 0.05), D / 2 + 0.014, z + ((h - 0.08) / n - 0.03) / 2 - 0.02),
                    (0.06, 0.006, 0.04), m["metal"])
    # üstte duran eşyalar: çay kutusu, katlı kumaş
    K.cyl(r, "tin", (0.55, 0.0, 0.6 + 0.09), 0.07, 0.18, m["brass"], segs=12)
    F.pillow(r, "cloth", -0.4, 0.0, 1.5, 0.4, 0.3, 0.06, 0.0, m["indigo"], nx=3, ny=3, edge_drop=0.5)
    F.colonly(r, "c0", (-0.375, 0, 0.75), (0.75, D, 1.5)); F.colonly(r, "c1", (0.1875, 0, 0.525), (0.375, D, 1.05))
    F.colonly(r, "c2", (0.5625, 0, 0.3), (0.375, D, 0.6))
    F.fin(r, "f_konoha_tansu")


def b_suna_low_table():
    r, m = start("suna_low_table")
    sand = K.mat("M_fstone_sand", (0.82, 0.68, 0.50), rough=0.95)
    sand_d = K.mat("M_fstone_sand_dark", (0.62, 0.48, 0.34), rough=0.95)
    R, H = 0.56, 0.34
    o = K.cyl(r, "top", (0, 0, H - 0.03), R, 0.06, sand, segs=8)
    o.rotation_euler = (0, 0, math.pi / 8)
    o2 = K.cyl(r, "top_rim", (0, 0, H - 0.065), R + 0.02, 0.025, sand_d, segs=8)
    o2.rotation_euler = (0, 0, math.pi / 8)
    # oyma ayaklar: 4 kalın kıvrık ayak (dışa basık)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        x, y = math.cos(a) * 0.34, math.sin(a) * 0.34
        A.lathe(r, "leg%d" % i, [(0.0, 0.015), (0.07, 0.015), (0.05, 0.1), (0.075, 0.2), (0.055, H - 0.07), (0.0, H - 0.07)], m["wd"], segs=8,
                center=(x, y, 0))
        F.B(r, "leg_ct%d" % i, (x, y, 0.0075), (0.12, 0.12, 0.015), m["ct"])
    # ortada geometrik kakma (Suna desen: iç sekizgen + 4 elmas)
    o3 = K.cyl(r, "inlay", (0, 0, H + 0.002), 0.3, 0.004, sand_d, segs=8); o3.rotation_euler = (0, 0, math.pi / 8)
    for i in range(4):
        a = i * math.pi / 2
        F.B(r, "dia%d" % i, (math.cos(a) * 0.42, math.sin(a) * 0.42, H + 0.002), (0.07, 0.07, 0.004), m["red"], rot=(0, 0, math.pi / 4))
    # çay tepsisi: pirinç tepsi + demlik + 2 bardak
    K.cyl(r, "tray", (0.1, -0.05, H + 0.01), 0.18, 0.015, m["brass"], segs=16)
    A.lathe(r, "pot", [(0.0, 0.0), (0.07, 0.0), (0.085, 0.05), (0.07, 0.1), (0.03, 0.13), (0.035, 0.15), (0.0, 0.15)], m["brass"], segs=12,
            center=(0.12, -0.05, H + 0.018))
    for i, (x, y) in enumerate(((-0.02, 0.05), (0.24, 0.06))):
        K.cyl(r, "glass%d" % i, (x, y, H + 0.05), 0.025, 0.07, m["ceramic"], segs=10)
    F.col_full(r, "tbl", 1.1, 1.1, H)
    F.fin(r, "f_suna_low_table")


def b_kiri_leather_chair():
    r, m = start("kiri_leather_chair")
    lea = K.mat("M_fleather", (0.30, 0.17, 0.12), rough=0.55)
    lea_d = K.mat("M_fleather_dark", (0.18, 0.10, 0.07), rough=0.55)
    W, D, SEAT = 0.86, 0.82, 0.44
    F.pillow(r, "base", 0, 0.02, 0.1, W - 0.04, D - 0.06, SEAT - 0.18, 0.0, lea, nx=4, ny=4, edge_drop=0.12)
    F.pillow(r, "cushion", 0, 0.06, SEAT - 0.1, W - 0.28, D - 0.2, 0.13, 0.025, lea, nx=5, ny=5, edge_drop=0.4)
    for s in (-1, 1):   # kalın yuvarlak kollar
        F.pillow(r, "arm%d" % s, s * (W / 2 - 0.08), 0.02, 0.1, 0.16, D - 0.04, 0.52, 0.0, lea, nx=3, ny=5, edge_drop=0.25)
        K.cyl(r, "arm_roll%d" % s, (s * (W / 2 - 0.08), 0.02, 0.64), 0.085, D - 0.04, lea, segs=12, axis='Y')
        K.cyl(r, "arm_end%d" % s, (s * (W / 2 - 0.08), 0.02 + D / 2 - 0.02, 0.64), 0.07, 0.02, lea_d, segs=12, axis='Y')
    # sırt (kulaklı, düğmeli)
    F.pillow(r, "back", 0, -D / 2 + 0.1, 0.1, W - 0.04, 0.2, 0.92, 0.0, lea, nx=4, ny=3, edge_drop=0.2)
    for s in (-1, 1):
        F.pillow(r, "wing%d" % s, s * (W / 2 - 0.09), -D / 2 + 0.2, 0.55, 0.12, 0.3, 0.45, 0.0, lea, nx=3, ny=3, edge_drop=0.35)
    for i in range(3):
        for j in range(3):
            K.cyl(r, "btn%d%d" % (i, j), (-0.2 + i * 0.2 + (0.1 if j % 2 else 0) * 0, -D / 2 + 0.205, 0.62 + j * 0.13), 0.015, 0.012, lea_d, segs=8, axis='Y')
    for sx in (-1, 1):
        for sy in (-1, 1):
            F.leg(r, "leg%d%d" % (sx, sy), sx * (W / 2 - 0.08), sy * (D / 2 - 0.08), 0.06, 0.06, 0.1, m["wd"], m["ct"])
    F.col_full(r, "chair", W, D, SEAT)
    F.colonly(r, "back_c", (0, -D / 2 + 0.1, 0.55), (W, 0.2, 1.1))
    F.fin(r, "f_kiri_leather_chair")


def b_kumo_halter():
    r, m = start("kumo_halter")
    iron = K.mat("M_firon_black", (0.14, 0.14, 0.15), rough=0.45, metal=0.6)
    chrome = K.mat("M_fsteel", (0.62, 0.64, 0.66), rough=0.3, metal=0.8)
    W, D = 1.9, 0.6
    # sehpa: iki A ayak + alt kızak + üstte halter yuvası
    for s in (-1, 1):
        x = s * 0.72
        for t in (-1, 1):
            A.pipe(r, "leg%d%d" % (s, t), (x, t * 0.26, 0.02), (x, 0.0, 1.12), 0.03, iron, segs=8)
        A.pipe(r, "skid%d" % s, (x, -0.3, 0.03), (x, 0.3, 0.03), 0.032, iron, segs=8)
        F.B(r, "cradle%d" % s, (x, 0.0, 1.15), (0.08, 0.14, 0.06), iron)
        F.B(r, "cradle_l%d" % s, (x, 0.07, 1.2), (0.08, 0.02, 0.1), iron)
    A.pipe(r, "brace", (-0.72, 0.0, 0.35), (0.72, 0.0, 0.35), 0.025, iron, segs=8)
    # halter: bar + plakalar (iki boy) + kilit
    A.pipe(r, "bar", (-W / 2 - 0.05, 0.0, 1.23), (W / 2 + 0.05, 0.0, 1.23), 0.016, chrome, segs=10)
    for s in (-1, 1):
        for k, (rr, th) in enumerate(((0.22, 0.05), (0.22, 0.05), (0.16, 0.04))):
            K.cyl(r, "plate%d%d" % (s, k), (s * (0.82 + k * 0.055), 0.0, 1.23), rr, th, iron, segs=16, axis='X')
        K.cyl(r, "collar%d" % s, (s * 0.99, 0.0, 1.23), 0.035, 0.04, chrome, segs=10, axis='X')
    # alt raf: dambıllar
    F.B(r, "rack", (0, 0.0, 0.3), (1.3, 0.36, 0.04), m["wd"])
    for i in range(3):
        x = -0.45 + i * 0.45
        rr = 0.06 + i * 0.015
        A.pipe(r, "db%d" % i, (x - 0.14, 0.0, 0.32 + rr), (x + 0.14, 0.0, 0.32 + rr), 0.014, chrome, segs=8)
        for s in (-1, 1):
            K.cyl(r, "dbp%d%d" % (i, s), (x + s * 0.12, 0.0, 0.32 + rr), rr, 0.05, iron, segs=12, axis='X')
    # yere bırakılmış tek plaka (yaşam izi) + havlu
    K.cyl(r, "floor_plate", (0.6, 0.22, 0.026), 0.2, 0.05, iron, segs=16)
    F.pillow(r, "towel", -0.72, 0.0, 1.05, 0.2, 0.45, 0.02, 0.0, m["white"], nx=2, ny=3, edge_drop=0.5)
    F.col_full(r, "rack", W, D, 1.35)
    F.fin(r, "f_kumo_halter")


def b_iwa_stone_bed():
    r, m = start("iwa_stone_bed")
    import _small_kit2 as S2
    rock = K.mat("M_frock_iwa", (0.55, 0.45, 0.36), rough=0.95)
    rock_d = K.mat("M_frock_iwa_dark", (0.38, 0.31, 0.25), rough=0.95)
    straw = m["tatami"]
    W, D, H = 1.25, 2.2, 0.45
    # taş seki: yontulmuş kaya (kaba yan yüz, düz üst)
    S2.rock_mass(r, "plinth", (0, 0, H / 2), (W + 0.1, D + 0.1, H + 0.3), rock, seed=3, sub=2, rough=0.06, flat_top=H, bottom=0.0, col=False)
    # niş: kayaya oyulmuş arka (+X) ve baş (-Y) duvarı, üstte sarkan kaya kemer (kaba)
    S2.rock_mass(r, "back", (W / 2 + 0.35, 0, 0.95), (0.8, D + 0.6, 2.1), rock, seed=5, sub=2, rough=0.1, bottom=0.0, col=False)
    S2.rock_mass(r, "head", (0.05, -D / 2 - 0.2, 0.85), (W + 0.7, 0.5, 1.9), rock, seed=6, sub=2, rough=0.1, bottom=0.0, col=False)
    S2.rock_mass(r, "arch", (0.25, -0.1, 1.85), (W + 0.9, D + 0.6, 0.55), rock_d, seed=7, sub=2, rough=0.14, col=False)
    # oyma raf (arka duvarda girinti: üstte koyu çizgi + kandil + taş tablet)
    F.B(r, "shelf", (W / 2 - 0.02, 0.4, 1.05), (0.05, 0.7, 0.04), rock_d)
    A.lathe(r, "oil_lamp", [(0.0, 0.0), (0.06, 0.0), (0.07, 0.03), (0.04, 0.05), (0.0, 0.05)], m["clay"], segs=10, center=(W / 2 - 0.08, 0.2, 1.07))
    K.cyl(r, "flame", (W / 2 - 0.08, 0.2, 1.14), 0.012, 0.05, K.mat("M_fflame_glow", (1.0, 0.75, 0.35), emit=(1.0, 0.62, 0.2)), segs=6)
    F.B(r, "tablet", (W / 2 - 0.06, 0.6, 1.14), (0.04, 0.16, 0.2), rock_d)
    # hasır + yorgan + yastık
    F.pillow(r, "mat", 0, 0.02, H, W - 0.12, D - 0.12, 0.03, 0.0, straw, nx=3, ny=6, edge_drop=0.3)
    F.pillow(r, "quilt", 0, 0.25, H + 0.03, W - 0.18, 1.45, 0.07, 0.0, K.mat("M_fcloth_earth", (0.55, 0.38, 0.26), rough=0.95), nx=4, ny=6,
             edge_drop=0.5, crown=0.015)
    F.pillow(r, "pillow", 0, -0.78, H + 0.03, 0.5, 0.3, 0.1, 0.02, m["linen"], nx=3, ny=3, edge_drop=0.7)
    F.col_full(r, "bed", W, D, H)
    F.colonly(r, "back_c", (W / 2 + 0.3, 0, 0.95), (0.6, D + 0.4, 1.9))
    F.colonly(r, "head_c", (0.1, -D / 2 - 0.15, 0.85), (W + 0.6, 0.3, 1.7))
    F.fin(r, "f_iwa_stone_bed")


def b_ame_metal_bunk():
    r, m = start("ame_metal_bunk")
    steel = K.mat("M_fsteel_green", (0.36, 0.42, 0.40), rough=0.5, metal=0.6)
    rust = K.mat("M_frust", (0.48, 0.30, 0.20), rough=0.8, metal=0.2)
    W, D = 1.0, 2.0
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (W / 2 - 0.03), sy * (D / 2 - 0.03)
            A.pipe(r, "post%d%d" % (sx, sy), (x, y, 0.0), (x, y, 1.78), 0.025, steel, segs=8)
            K.cyl(r, "foot%d%d" % (sx, sy), (x, y, 0.0075), 0.035, 0.015, m["ct"], segs=8)
            K.cyl(r, "cap%d%d" % (sx, sy), (x, y, 1.79), 0.03, 0.02, rust, segs=8)
    for z in (0.32, 1.22):
        for sx in (-1, 1):
            A.pipe(r, "rail_y%d_%d" % (sx, int(z * 100)), (sx * (W / 2 - 0.03), -D / 2, z), (sx * (W / 2 - 0.03), D / 2, z), 0.02, steel, segs=6)
        for sy in (-1, 1):
            A.pipe(r, "rail_x%d_%d" % (sy, int(z * 100)), (-W / 2, sy * (D / 2 - 0.03), z), (W / 2, sy * (D / 2 - 0.03), z), 0.02, steel, segs=6)
        for k in range(6):   # yaylı ızgara çıtaları
            yy = -D / 2 + 0.2 + k * (D - 0.4) / 5
            F.B(r, "slat%d_%d" % (k, int(z * 100)), (0, yy, z - 0.01), (W - 0.06, 0.04, 0.012), steel)
        F.pillow(r, "mat%d" % int(z * 100), 0, 0, z + 0.01, W - 0.1, D - 0.08, 0.12, 0.01, K.mat("M_fcloth_grey", (0.58, 0.58, 0.56), rough=0.95),
                 nx=4, ny=8, edge_drop=0.35)
        F.pillow(r, "pil%d" % int(z * 100), 0, -0.75, z + 0.13, 0.55, 0.32, 0.09, 0.02, m["white"], nx=3, ny=3, edge_drop=0.7)
        F.pillow(r, "blk%d" % int(z * 100), 0, 0.45, z + 0.13, W - 0.14, 0.9, 0.05, 0.0, m["indigo"] if z < 1 else m["green"], nx=4, ny=4, edge_drop=0.5)
    # üst kat korkuluğu + merdiven (+X yanda, ön yüz +Y ucunda)
    A.pipe(r, "guard", (W / 2 - 0.03, -D / 2 + 0.1, 1.5), (W / 2 - 0.03, D / 2 - 0.6, 1.5), 0.018, steel, segs=6)
    for k in range(4):
        z = 0.5 + k * 0.28
        A.pipe(r, "rung%d" % k, (W / 2 - 0.03, D / 2 - 0.03 - 0.0, z), (W / 2 - 0.03, D / 2 - 0.42, z), 0.014, steel, segs=6)
    A.pipe(r, "lad_post", (W / 2 - 0.03, D / 2 - 0.42, 0.0), (W / 2 - 0.03, D / 2 - 0.42, 1.5), 0.02, steel, segs=6)
    # perçin + pas akıntısı (yağmur köyü)
    for sy in (-1, 1):
        F.B(r, "rust%d" % sy, (-W / 2 + 0.03, sy * (D / 2 - 0.03), 0.9), (0.055, 0.055, 0.25), rust)
    F.col_full(r, "low", W, D, 0.45)
    F.colonly(r, "up", (0, 0, 1.3), (W, D, 0.15))
    for sx in (-1, 1):
        for sy in (-1, 1):
            F.colonly(r, "pc%d%d" % (sx, sy), (sx * (W / 2 - 0.03), sy * (D / 2 - 0.03), 0.9), (0.06, 0.06, 1.8))
    F.fin(r, "f_ame_metal_bunk")


B = {k[2:]: v for k, v in globals().items() if k.startswith("b_")}
F.run(B, argv)
