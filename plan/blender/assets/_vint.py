"""Köy oyuncu evi iç mekânları (GECE 2026-12-16): int_<köy>_player_home — Konoha / Suna / Kiri / Kumo / Iwa / Ame.
OYUNUN ETKİLEŞİM NOKTALARI int_home_player ile birebir aynı (interiors.gd _home(true) W 8, D 8): yatak [F] (2,8 , 3,0), not
masası + aile yuvası (-2,8 , 5,6), örgüt masası (-3,25 , 3,8), sofra (0, 4,5) + 4 minder, dolap (-3,65 , 7,0), tavan feneri (0, 4,0).
Böylece kabuk değiştirmek kod değiştirmez. Köye göre değişen: duvar / döşeme / tavan malzemesi, oda yüksekliği, köy mimarisi
(09_IC_MEKANLAR §D: "köyün dış mimarisi içeride devam eder") ve köye özgü mobilya (f_village.py):
  konoha : geleneksel (tatami, tokonoma 火 kakemono, kaidan-dansu, uçiva yelpaze)           H 3,0
  suna   : kumtaşı sıva, iki kemer kaburga + tepe ışık gözü, duvar nişleri + küpler, kilim, alçak minder masa     H 3,2
  kiri   : dar-yüksek, gri-mavi sıva, koyu tahta, deri koltuk, duvarda ağ + şamandıra, nem izi       H 3,6
  kumo   : beyaz sıva, köşeleri yuvarlatılmış (silindir ev içi), halter sehpası, sallanan kum torbası, 雷 levha   H 3,2
  iwa    : oyma kaya duvar levhaları, taş döşeme, taş yatak nişi, asılı kandil               H 2,9
  ame    : metal levha duvar + perçin bandı, beton döşeme, tavanda borular + damlayan oluk + kova, metal ranza   H 2,8
"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("ASSET_NOVIDEO", "1")
os.environ.setdefault("BLDWX", "1")
import _cw03 as C
import _life as Lf
from _cw03 import I, K, A
import bpy
import _small_kit2 as S2

W, D = 8.0, 8.0
K.OUT_SHOT = os.path.join(K.ROOT_DIR, "Ekran görüntüleri", "2026-12-16", "ic_mekan")
os.makedirs(K.OUT_SHOT, exist_ok=True)

STYLE = {
    'konoha': dict(wall=(0.93, 0.88, 0.76), floor=(0.60, 0.45, 0.30), ceil=(0.62, 0.48, 0.33), wood=(0.40, 0.27, 0.16), part=(0.90, 0.85, 0.72)),
    'suna': dict(wall=(0.86, 0.72, 0.54), floor=(0.74, 0.60, 0.44), ceil=(0.82, 0.68, 0.50), wood=(0.52, 0.38, 0.25), part=(0.84, 0.70, 0.52)),
    'kiri': dict(wall=(0.70, 0.74, 0.76), floor=(0.34, 0.28, 0.24), ceil=(0.58, 0.62, 0.64), wood=(0.26, 0.22, 0.20), part=(0.72, 0.76, 0.78)),
    'kumo': dict(wall=(0.94, 0.94, 0.92), floor=(0.72, 0.60, 0.44), ceil=(0.90, 0.90, 0.88), wood=(0.46, 0.34, 0.22), part=(0.92, 0.92, 0.90)),
    'iwa': dict(wall=(0.60, 0.53, 0.46), floor=(0.52, 0.48, 0.44), ceil=(0.50, 0.44, 0.38), wood=(0.36, 0.26, 0.18), part=(0.62, 0.55, 0.48)),
    'ame': dict(wall=(0.50, 0.55, 0.54), floor=(0.46, 0.47, 0.47), ceil=(0.40, 0.44, 0.44), wood=(0.30, 0.30, 0.30), part=(0.52, 0.56, 0.55)),
}
HGT = dict(konoha=3.0, suna=3.2, kiri=3.6, kumo=3.2, iwa=2.9, ame=2.8)
REPLACE = dict(suna="low", iwa="futon", ame="futon")   # oyun noktasında köye özgü mobilya


ZK = dict(konoha=("low", "futon"), suna=("bench", "seal"), kiri=("counter", "seal"), kumo=("low", "bench"), iwa=("kitchen", "seal"),
          ame=("kitchen", "seal"))


def plan(v):
    za, zb = ZK[v]
    zones = [(0, "0A", "Oturma", za, -4.0, 1.9, 1.8, 8.0, 0.0, 1.8),
             (0, "0B", "Yatak", zb, 1.9, 4.0, 1.8, 5.2, 1.9, 3.0),
             (0, "0C", "Köşe", "seal", 1.9, 4.0, 5.2, 8.0, 1.9, 6.6)]
    furn = [(0, "0A", "low", 0.0, 4.5, 0.0, 0),
            (0, "0A", "pad", 0.0, 5.25, 0.0, 180), (0, "0A", "pad", 0.0, 3.75, 0.0, 0), (0, "0A", "pad", 0.95, 4.5, 0.0, 270),
            (0, "0A", "pad", -0.95, 4.5, 0.0, 90),
            (0, "0A", "low", -2.8, 5.6, 0.0, 90), (0, "0A", "family", -2.8, 5.6, 0.37, 90),
            (0, "0A", "desk", -3.25, 3.8, 0.0, 90),
            (0, "0A", "cab", -3.65, 7.0, 0.0, 90),
            (0, "0B", "futon", 2.8, 3.0, 0.0, 0)]
    if v not in ('kumo',):
        furn.append((0, "0C", "plant", 3.5, 7.4, 0.0, 180))
    rep = REPLACE.get(v)
    if rep == "low":
        furn = [f for f in furn if not (f[2] == "low" and f[3] == 0.0)]
    elif rep == "futon":
        furn = [f for f in furn if f[2] != "futon"]
    lights = [(0, "0A", 0.0, 4.0, 2.4, "ana aday")]
    return C.manual(zones, furn, lights)


def fmodel(root, model, x, d, yon, k, en=1.0, dep=1.0, h=1.0):
    return C.place_model(root, dict(model=model, x=x, d=d, y=0.0, yon=yon, en=en, dep=dep, h=h, kat=0, alan="0A"), 900 + k)


def build(v, extra_fn, cams=None):
    name = "int_%s_player_home" % v
    H = HGT[v]
    P = plan(v)

    def extra(root, mv, M, hide_up):
        m_stone = K.mat("M_stone", (0.52, 0.49, 0.45)); m_stone_d = K.mat("M_stone_dark", (0.38, 0.36, 0.34))
        # genkan (oyun: basamak y 0,4..1,6) — her evde, köy malzemesiyle
        K.box(root, "genkan_floor", (0, 0.8, 0.012), (1.8, 1.6, 0.024), m_stone_d)
        K.box(root, "genkan_step", (0, 1.0, 0.06), (1.8, 1.2, 0.12), m_stone, col=True)
        Lf.umbrella_stand(root, "umb", 1.3, 0.3)
        extra_fn(root, mv, M, hide_up, H)

    cams = cams or [((0.0, 0.45, 1.6), (0.0, 7.0, 0.8), 16), ((-1.6, 7.4, 1.65), (2.5, 2.0, 0.6), 16), ((3.3, 1.6, 1.6), (-2.8, 5.0, 0.6), 16)]
    C.build(name, P, W, D, H, style=STYLE[v], extra=extra, private=set(), skip_windows=("0C",), cams=cams)
    print("VB_INFO %s oda=8x8x%.1f kapi=esik_ortasi(0,0,0) oyun_noktalari=int_home_player_ile_ayni" % (name, H))
    with open(os.path.join(K.ROOT_DIR, "_tmp", "n16", "info.txt"), "a", encoding="utf-8") as f:
        f.write("VB_INFO %s oda=8x8x%.1f kapi=esik_ortasi; etkilesim noktalari int_home_player ile ayni\n" % (name, H))


def kakemono_corner(root, mv, M, H, text, m_vase=None):
    TK = 2.15
    K.box(root, "tokoita", (TK, D - 0.3, 0.1), (1.3, 0.6, 0.2), M["wood"], col=True)
    I.kakemono(root, mv, "kakemono", TK, D, 1.98, text=text, w=0.46, h=1.15)


# ====================================================================== köy ayrıntıları
def mm():
    return dict(stone=K.mat("M_stone", (0.52, 0.49, 0.45)), stone_d=K.mat("M_stone_dark", (0.38, 0.36, 0.34)),
                lamp=K.mat("M_paper_lamp_glow", (1.0, 0.90, 0.70), emit=(1.0, 0.82, 0.55)), white=K.mat("M_cloth_white", (0.93, 0.92, 0.88)),
                iron=K.mat("M_metal_dark", (0.22, 0.23, 0.25), rough=0.5, metal=0.5), clay=K.mat("M_clay_pot", (0.62, 0.38, 0.24)),
                rope=K.mat("M_rope", (0.70, 0.60, 0.42)), leaf=K.mat("M_leaf", (0.30, 0.50, 0.28)))


def x_konoha(root, mv, M, hide_up, H):
    Q = mm()
    kakemono_corner(root, mv, M, H, "火")
    A.lathe(root, "vase", [(0, 0.2), (0.07, 0.2), (0.1, 0.28), (0.09, 0.4), (0.04, 0.5), (0.05, 0.55)], K.mat("M_ceramic_blue", (0.30, 0.40, 0.60)),
            segs=14, center=(2.55, D - 0.3, 0))
    fmodel(root, "konoha_tansu", -3.65, 2.2, 90, 1)
    I.noren(root, mv, "noren", 0.0, 0.24, 2.33, 3, 0.55, 0.6, K.mat("M_cloth_navy", (0.20, 0.28, 0.52), rough=0.95), m_band=Q['white'],
            m_rod=M["wood"])
    Lf.calendar(Lf.wall(root, "cal", "L", 2.2, W, D), "cal", z=1.6)
    Lf.tea_set(root, "tea", 0.0, 4.5, 0.37, 0)
    # uchiwa yelpaze + andon
    K.cyl(root, "uchiwa", (W / 2 - 0.03, 2.4, 1.7), 0.17, 0.01, K.mat("M_paper_red", (0.80, 0.22, 0.18)), segs=14, axis='X')
    _andon(root, M, Q, 3.6, 4.35)


def _andon(root, M, Q, AX, AY):
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.box(root, "andon_leg_%d_%d" % (sx, sy), (AX + sx * 0.12, AY + sy * 0.12, 0.31), (0.03, 0.03, 0.62), M["wood"])
    K.box(root, "andon_paper", (AX, AY, 0.4), (0.22, 0.22, 0.38), Q['lamp'])
    K.box(root, "andon_top", (AX, AY, 0.62), (0.28, 0.28, 0.02), M["wood"])


def x_suna(root, mv, M, hide_up, H):
    Q = mm()
    fmodel(root, "suna_low_table", 0.0, 4.5, 0, 1)
    kilim = K.mat("M_cloth_kilim", (0.66, 0.28, 0.20), rough=1.0); kilim2 = K.mat("M_cloth_kilim_b", (0.86, 0.66, 0.36), rough=1.0)
    K.box(root, "kilim", (0.0, 4.5, 0.02), (2.8, 2.2, 0.012), kilim)
    for k in range(4):
        K.box(root, "kilim_b%d" % k, (0.0, 3.55 + k * 0.63, 0.027), (2.6, 0.08, 0.004), kilim2)
    # tepe ışık gözü (kumtaşı kubbe evlerin tavan deliği)
    o = K.cyl(root, "skylight", (0.0, 4.5, H - 0.01), 0.5, 0.02, K.mat("M_sky_glow", (1.0, 0.95, 0.82), emit=(1.0, 0.92, 0.75)), segs=16)
    hide_up.append(o)
    o = K.cyl(root, "skylight_rim", (0.0, 4.5, H - 0.06), 0.62, 0.1, M["part"], segs=16)
    hide_up.append(o)
    # duvar nişleri (sağ duvar, kemerli) + küp
    for k, y in enumerate((5.8, 7.0)):
        K.box(root, "niche%d" % k, (W / 2 - 0.06, y, 1.35), (0.12, 0.6, 0.8), K.mat("M_niche_shadow", (0.55, 0.44, 0.32)))
        A.lathe(root, "jar%d" % k, [(0, 0), (0.08, 0), (0.12, 0.12), (0.06, 0.26), (0.07, 0.3)], Q['clay'], segs=12, center=(W / 2 - 0.1, y, 1.0))
    for k in range(3):
        A.lathe(root, "fjar%d" % k, [(0, 0), (0.16, 0), (0.22, 0.25), (0.12, 0.52), (0.14, 0.58)], Q['clay'], segs=12,
                center=(-3.5 + k * 0.5, 0.6, 0))
    I.noren(root, mv, "noren", 0.0, 0.24, 2.33, 3, 0.55, 0.6, K.mat("M_cloth_sand", (0.72, 0.44, 0.26), rough=0.95), m_band=Q['white'],
            m_rod=M["wood"])
    Lf.tea_set(root, "tea", 0.0, 4.5, 0.5, 0)
    # taş yatak sekisi (futon üstünde, çöl evi gibi alçak seki)
    K.box(root, "bed_ledge", (2.8, 3.0, 0.1), (1.6, 2.4, 0.2), M["part"], col=True)


def x_kiri(root, mv, M, hide_up, H):
    Q = mm()
    fmodel(root, "kiri_leather_chair", -2.6, 2.6, 45, 1)
    kakemono_corner(root, mv, M, H, "水")
    # duvarda balık ağı + şamandıralar (sağ duvar), nem izi, sis lambası
    net = K.mat("M_fishing_net", (0.42, 0.44, 0.40), rough=1.0)
    for i in range(7):
        A.pipe(root, "net_v%d" % i, (W / 2 - 0.05, 5.4 + i * 0.25, 2.6), (W / 2 - 0.08, 5.5 + i * 0.22, 1.2), 0.006, net, segs=4)
    for j in range(5):
        A.pipe(root, "net_h%d" % j, (W / 2 - 0.06, 5.4, 2.5 - j * 0.28), (W / 2 - 0.06, 6.9, 2.45 - j * 0.28), 0.006, net, segs=4)
    for k in range(3):
        K.cyl(root, "float%d" % k, (W / 2 - 0.1, 5.6 + k * 0.5, 1.25), 0.08, 0.12, K.mat("M_float_glass", (0.40, 0.62, 0.58), rough=0.2), segs=10)
    K.box(root, "damp", (-W / 2 + 0.02, 6.0, 0.3), (0.01, 2.5, 0.6), K.mat("M_damp_stain", (0.50, 0.55, 0.56)))
    I.noren(root, mv, "noren", 0.0, 0.24, 2.33, 3, 0.55, 0.6, K.mat("M_cloth_mist", (0.40, 0.52, 0.58), rough=0.95), m_band=Q['white'],
            m_rod=M["wood"])
    # yüksek tavan: kiriş + asılı kurutulmuş balık ipi (sallanır)
    for k, y in enumerate((2.5, 5.5)):
        o = K.box(root, "beam%d" % k, (0, y, H - 0.15), (W, 0.18, 0.2), M["wood"]); hide_up.append(o)
    fish = K.mat("M_dried_fish", (0.62, 0.55, 0.42))
    for k in range(4):
        x = -1.2 + k * 0.8
        objs = [A.pipe(root, "fcord%d" % k, (x, 5.5, H - 0.25), (x, 5.5, H - 0.75), 0.004, Q['rope'], segs=3),
                K.box(root, "fish%d" % k, (x, 5.5, H - 0.9), (0.05, 0.12, 0.3), fish)]
        mv.rigid("fish_b%d" % k, (x, 5.5, H - 0.25), (x, 5.5, H - 0.5), objs,
                 lambda ph, p=k: (0.06 * math.sin(ph + p), 0.04 * math.sin(2 * ph + p), 0.0))
    Lf.tea_set(root, "tea", 0.0, 4.5, 0.37, 0)


def x_kumo(root, mv, M, hide_up, H):
    Q = mm()
    fmodel(root, "kumo_halter", 2.8, 6.6, 180, 1)
    # köşe pahları (yuvarlak-silindir ev dili)
    for k, (x, y) in enumerate(((-W / 2, 0), (W / 2, 0), (-W / 2, D), (W / 2, D))):
        o = K.cyl(root, "corner%d" % k, (x, y, H / 2), 0.55, H, M["wall"], segs=12); hide_up.append(o)
    # sallanan kum torbası (tavan kancası)
    bag = K.mat("M_leather_bag", (0.55, 0.22, 0.16), rough=0.8)
    bx, by = 3.2, 5.1
    objs = [A.pipe(root, "bag_chain", (bx, by, H), (bx, by, H - 0.6), 0.01, Q['iron'], segs=4),
            K.cyl(root, "bag", (bx, by, H - 1.15), 0.2, 1.0, bag, segs=12)]
    K.cyl(root, "bag_hook", (bx, by, H - 0.02), 0.05, 0.04, Q['iron'], segs=8)
    mv.rigid("bag_b", (bx, by, H), (bx, by, H - 0.4), objs, lambda ph: (0.05 * math.sin(ph), 0.03 * math.sin(ph + 1.3), 0.0))
    # 雷 levha + ağırlık kayışı + ter havlusu
    I.kakemono(root, mv, "kakemono", -1.5, D, 2.1, text="雷", w=0.5, h=1.0)
    K.box(root, "towel", (W / 2 - 0.05, 4.2, 1.3), (0.02, 0.35, 0.55), Q['white'])
    K.box(root, "mat_train", (2.8, 6.4, 0.015), (2.2, 1.4, 0.02), K.mat("M_mat_train", (0.30, 0.34, 0.42)))
    I.noren(root, mv, "noren", 0.0, 0.24, 2.33, 3, 0.55, 0.6, K.mat("M_cloth_kumo", (0.86, 0.72, 0.30), rough=0.95), m_band=Q['white'],
            m_rod=M["wood"])
    Lf.tea_set(root, "tea", 0.0, 4.5, 0.37, 0)


def x_iwa(root, mv, M, hide_up, H):
    Q = mm()
    fmodel(root, "iwa_stone_bed", 2.95, 3.0, 0, 1)
    rock = K.mat("M_stone_wall_iwa", (0.58, 0.48, 0.38)); rock_d = K.mat("M_stone_wall_iwa_dark", (0.44, 0.36, 0.29))
    rnd = random.Random(4)
    # duvar taş levhaları (sol + arka duvar, kaba ızgara)
    for j in range(1):                     # alt sıra taş kaplama (pencereleri kapatmaz)
        for i in range(7):
            y = 1.9 + i * 0.86 + (0.43 if j % 2 else 0)
            if y > D - 0.3: continue
            K.box(root, "slabL%d_%d" % (j, i), (-W / 2 + 0.04, y, 0.45 + j * 0.85), (0.06, 0.8, 0.78), rock if (i + j) % 3 else rock_d,
                  rot=(rnd.uniform(-0.03, 0.03), 0, 0))
    for j in range(1):
        for i in range(9):
            x = -3.6 + i * 0.86 + (0.43 if j % 2 else 0)
            if x > 1.6: continue
            K.box(root, "slabB%d_%d" % (j, i), (x, D - 0.04, 0.45 + j * 0.85), (0.8, 0.06, 0.78), rock if (i + j) % 3 else rock_d)
    # asılı kandil (zincirle, sallanır) + taş havan
    lx, ly = -1.6, 2.4
    objs = [A.pipe(root, "lch", (lx, ly, H), (lx, ly, H - 0.5), 0.008, Q['iron'], segs=4),
            A.lathe(root, "lamp_iron", [(0, 0), (0.12, 0.02), (0.1, 0.12), (0.02, 0.16)], Q['iron'], segs=10, center=(lx, ly, H - 0.68)),
            K.cyl(root, "lamp_fl", (lx, ly, H - 0.52), 0.015, 0.05, Q['lamp'], segs=6)]
    mv.rigid("lamp_b", (lx, ly, H), (lx, ly, H - 0.3), objs, lambda ph: (0.04 * math.sin(ph), 0.03 * math.sin(ph + 2), 0.0))
    A.lathe(root, "mortar", [(0, 0), (0.18, 0), (0.2, 0.22), (0.15, 0.24), (0.14, 0.08), (0, 0.08)], Q['stone'], segs=12, center=(-3.4, 1.0, 0))
    I.noren(root, mv, "noren", 0.0, 0.24, 2.2, 3, 0.55, 0.6, K.mat("M_cloth_iwa", (0.52, 0.32, 0.22), rough=0.95), m_band=Q['white'],
            m_rod=M["wood"])
    Lf.tea_set(root, "tea", 0.0, 4.5, 0.37, 0)


def x_ame(root, mv, M, hide_up, H):
    Q = mm()
    fmodel(root, "ame_metal_bunk", 3.3, 3.0, 0, 1)
    pipe_m = K.mat("M_pipe_rust", (0.42, 0.34, 0.28), rough=0.6, metal=0.4)
    # perçinli bant (duvar dibi + üst), tavan boruları
    for side in (-1, 1):
        K.box(root, "band_lo%d" % side, (side * (W / 2 - 0.03), D / 2, 0.5), (0.03, D, 0.08), Q['iron'])
        K.box(root, "band_hi%d" % side, (side * (W / 2 - 0.03), D / 2, H - 0.4), (0.03, D, 0.08), Q['iron'])
    for k, (x, r) in enumerate(((-2.4, 0.07), (-2.1, 0.05), (1.2, 0.09))):
        o = A.pipe(root, "cpipe%d" % k, (x, 0.2, H - 0.18 - k * 0.04), (x, D - 0.2, H - 0.18 - k * 0.04), r, pipe_m, segs=8); hide_up.append(o)
    # damlayan oluk + kova (damla animasyonlu)
    K.box(root, "gutter", (1.2, 6.2, H - 0.32), (0.2, 0.6, 0.06), Q['iron'])
    A.lathe(root, "bucket", [(0, 0), (0.15, 0), (0.18, 0.3), (0.17, 0.3)], Q['iron'], segs=12, center=(1.2, 6.2, 0))
    K.cyl(root, "bucket_w", (1.2, 6.2, 0.24), 0.16, 0.01, K.mat("M_water_dark", (0.24, 0.30, 0.34), rough=0.05), segs=12)
    drop = K.cyl(root, "drip", (1.2, 6.2, H - 0.4), 0.015, 0.04, K.mat("M_water_drop", (0.6, 0.7, 0.8), rough=0.05), segs=6)
    mv.rigid("drip_b", (1.2, 6.2, H - 0.4), (1.2, 6.2, H - 0.6), [drop],
             lambda ph: {'loc': (0.0, ((ph / (2 * math.pi) * 3) % 1.0) * (H - 0.65), 0.0)})
    # duvarda yağmurluk (kasa) + kâğıt çiçek (Ame: Konan) + metal dolap üstü
    K.box(root, "raincoat", (-W / 2 + 0.05, 1.3, 1.4), (0.03, 0.5, 0.9), K.mat("M_cloth_raincoat", (0.30, 0.36, 0.40)))
    K.cyl(root, "kasa", (-W / 2 + 0.2, 1.3, 1.95), 0.32, 0.06, K.mat("M_straw_hat", (0.80, 0.66, 0.40)), segs=14, r2=0.04, axis='X')
    for k in range(5):
        a = k * 2 * math.pi / 5
        K.box(root, "pflower%d" % k, (2.5 + math.cos(a) * 0.05, D - 0.3 + math.sin(a) * 0.05, 0.62), (0.07, 0.04, 0.01), Q['white'], rot=(0, 0, a))
    K.box(root, "pflower_table", (2.5, D - 0.3, 0.3), (0.5, 0.4, 0.6), Q['iron'], col=True)
    I.noren(root, mv, "noren", 0.0, 0.24, 2.2, 3, 0.55, 0.6, K.mat("M_cloth_ame", (0.36, 0.40, 0.46), rough=0.95), m_band=Q['white'],
            m_rod=Q['iron'])
    Lf.tea_set(root, "tea", 0.0, 4.5, 0.37, 0)


X = dict(konoha=x_konoha, suna=x_suna, kiri=x_kiri, kumo=x_kumo, iwa=x_iwa, ame=x_ame)


CAMS = dict(iwa=[((0.0, 0.45, 1.6), (0.0, 7.0, 0.8), 16), ((-1.6, 7.4, 1.65), (2.5, 2.0, 0.6), 16), ((-3.0, 1.2, 1.6), (2.8, 3.4, 0.5), 16)])


def run(v):
    build(v, X[v], CAMS.get(v))
