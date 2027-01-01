"""İç mekân: oyuncu evi — OYUNUN MEVCUT ÖLÇÜSÜ korunur: interiors.gd _home(true) W 8, D 8, H 3,0 tek kat.
CW03 "home_player" planı 12 x 10 x 3,15 iki kat + U merdiven (hedef) -> uyuşmuyor; oyundaki etkileşim noktaları korunarak CW03
kitleriyle kuruldu: yatak/uyku [F] (2,8 , 3,0) -> futon; not masası (-2,8 , 5,6) -> alçak masa + üstünde YAŞ YUVASI ('family' kutusu:
çocukta oyuncak, öğrencide defter/çanta, yetişkinde görev evrakı/hatıra — oyun profile göre değiştirir, masa yeri sabit); örgüt masası
(-3,25 , 3,8) -> yazı masası (önü +x, oyuncu x -2,65'te durur); sofra (0, 4,5) + 4 minder (oyundaki oturma noktaları ±0,95 / ±0,75);
dolap (-3,6 , 7,0); bitki (3,5 , 7,4); tavan feneri (0, 4,0). Evlilikte oyunun eklediği mutfak (sol duvar x -3,55, d 2,25..4,35)
oyunda örgüt masasıyla çakışıyor (oyun kodu sorunu; rapora yazıldı) — burada boş bırakılmadı, örgüt masası yerinde.
Sabit ayrıntılar: genkan taşı, tokonoma (kakemono + vazo), yatak başında andon, kapı içinde noren.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _cw03 as C
import _life as Lf
from _cw03 import I, K, A

NAME = "int_home_player"
W, D, H = 8.0, 8.0, 3.0
zones = [(0, "0A", "Oturma", "low", -4.0, 1.9, 1.8, 8.0, 0.0, 1.8),
         (0, "0B", "Yatak", "futon", 1.9, 4.0, 1.8, 5.2, 1.9, 3.0),
         (0, "0C", "Tokonoma", "seal", 1.9, 4.0, 5.2, 8.0, 1.9, 6.6)]
furn = [(0, "0A", "low", 0.0, 4.5, 0.0, 0),
        (0, "0A", "pad", 0.0, 5.25, 0.0, 180), (0, "0A", "pad", 0.0, 3.75, 0.0, 0), (0, "0A", "pad", 0.95, 4.5, 0.0, 270), (0, "0A", "pad", -0.95, 4.5, 0.0, 90),
        (0, "0A", "low", -2.8, 5.6, 0.0, 90), (0, "0A", "family", -2.8, 5.6, 0.37, 90),
        (0, "0A", "desk", -3.25, 3.8, 0.0, 90),
        (0, "0A", "cab", -3.65, 7.0, 0.0, 90),
        (0, "0B", "futon", 2.8, 3.0, 0.0, 0),
        (0, "0C", "plant", 3.5, 7.4, 0.0, 180)]
lights = [(0, "0A", 0.0, 4.0, 2.4, "ana aday")]
P = C.manual(zones, furn, lights)


def extra(root, mv, M, hide_up):
    m_stone = K.mat("M_stone", (0.52, 0.49, 0.45)); m_stone_d = K.mat("M_stone_dark", (0.38, 0.36, 0.34))
    m_wood_l = K.mat("M_wood_light", (0.70, 0.54, 0.36)); m_lamp = K.mat("M_paper_lamp_glow", (1.0, 0.90, 0.70), emit=(1.0, 0.82, 0.55))
    m_vase = K.mat("M_ceramic_blue", (0.30, 0.40, 0.60), rough=0.35); m_flower = K.mat("M_flower_pink", (0.88, 0.40, 0.50))
    m_leaf = K.mat("M_leaf", (0.30, 0.50, 0.28))
    # genkan (oyun: basamak y 0,4..1,6, 0,12)
    K.box(root, "genkan_floor", (0, 0.8, 0.012), (1.8, 1.6, 0.024), m_stone_d)
    K.box(root, "genkan_step", (0, 1.0, 0.06), (1.8, 1.2, 0.12), m_stone, col=True)
    # tokonoma (oyun: x 2,0 , d D-0,35; parşömen 1,6 m; vazo x 2,5) — sağ arka köşede, bitkiyle çakışmasın diye x 2,0..2,9
    TK = 2.15
    K.box(root, "tokoita", (TK, D - 0.3, 0.1), (1.3, 0.6, 0.2), M["wood"], col=True)
    A.lathe(root, "tokobashira", [(0.07, 0.0), (0.065, 1.2), (0.072, 2.2), (0.068, H)], m_wood_l, segs=10, center=(TK - 0.68, D - 0.62, 0))
    K.box(root, "otoshigake", (TK, D - 0.62, 2.05), (1.4, 0.08, 0.12), M["wood"])
    K.box(root, "toko_wall_above", (TK, D - 0.62, 2.55), (1.4, 0.04, 0.9), M["wall"])
    I.kakemono(root, mv, "kakemono", TK, D, 1.98, text="忍", w=0.46, h=1.15)
    VX, VY = TK + 0.38, D - 0.3
    A.lathe(root, "vase", [(0, 0.2), (0.07, 0.2), (0.1, 0.28), (0.09, 0.4), (0.04, 0.5), (0.05, 0.55), (0.04, 0.56)], m_vase, segs=14, center=(VX, VY, 0))
    for k, (dx, dz) in enumerate(((0.12, 0.42), (-0.16, 0.3), (0.02, 0.5))):
        A.pipe(root, "branch_%d" % k, (VX, VY, 0.54), (VX + dx, VY - 0.05, 0.54 + dz), 0.006, M["wood"], segs=5)
        for j in range(3):
            t = 0.5 + j * 0.25
            K.box(root, "bloom_%d_%d" % (k, j), (VX + dx * t, VY - 0.05 * t, 0.54 + dz * t), (0.05, 0.05, 0.04), m_flower if j != 1 else m_leaf, rot=(0.4 * j, 0.3, 0.2 * k))
    # yatak başında andon (futon başı d 4,0 tarafında)
    AX, AY = 3.6, 4.35
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.box(root, "andon_leg_%d_%d" % (sx, sy), (AX + sx * 0.12, AY + sy * 0.12, 0.31), (0.03, 0.03, 0.62), M["wood"])
    K.box(root, "andon_paper", (AX, AY, 0.4), (0.22, 0.22, 0.38), m_lamp)
    K.box(root, "andon_top", (AX, AY, 0.62), (0.28, 0.28, 0.02), M["wood"])
    K.box(root, "andon_base", (AX, AY, 0.12), (0.28, 0.28, 0.02), M["wood"])
    I.noren(root, mv, "noren", 0.0, 0.24, 2.33, 3, 0.55, 0.6, K.mat("M_cloth_navy", (0.20, 0.28, 0.52), rough=0.95),
            m_band=K.mat("M_cloth_white", (0.93, 0.92, 0.88)), m_rod=m_wood_l)
    # yaşam ayrıntısı: takvim, şemsiyelik, alçak masada çay takımı
    Lf.calendar(Lf.wall(root, "cal", "L", 2.2, W, D), "cal", z=1.6)
    Lf.umbrella_stand(root, "umb", 1.3, 0.3)
    Lf.tea_set(root, "tea", 0.0, 4.5, 0.37, 0)

C.build(NAME, P, W, D, H, extra=extra, private=set(), skip_windows=("0C",),
        cams=[((0.0, 0.45, 1.6), (0.0, 7.0, 0.8), 16), ((-1.6, 7.4, 1.65), (2.5, 2.0, 0.6), 16), ((3.3, 1.6, 1.6), (-2.8, 5.0, 0.6), 16)],
        video=((0.0, 0.5, 1.6), (1.0, 6.0, 1.6), (0.0, 7.0, 0.8), (-3.0, 4.5, 0.6), 16))
