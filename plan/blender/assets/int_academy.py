"""İç mekân: Akademi dersliği — OYUNUN MEVCUT ÇEKİRDEĞİ korunur: interiors.gd _academy W 16, D 18, H 4,6 (tek oda, basamaklı 5 sıra).
CW03 "academy" 40 x 32 x 3,9 iki kat (sınıf A/B, öğretmen, kütüphane, arşiv...) hedef -> "yeni kanatları ders çekirdeğinin etrafına
kur" notu: kanatlar bu adımda YAPILMADI, yalnız 16 x 18 ders çekirdeği (rapora yazıldı).
Oyundaki yerleşim: sıralar kapı tarafında en yüksek (0,4 m basamak), d = 3,2 + 2,1·sıra, iki blok x ±4,2 (6,4 geniş), ortada zemin
seviyesinde koridor (kapıdan tahtaya); öğrenci oturağı d-0,15 (oyunda bank), sıra masası d+0,45. Kara tahta arka duvarda (6,2 x 1,6,
alt 0,95), kürsü (0, D-2,0) 1,8 x 0,7 x 1,0 (ref Irukas_1st_Day.png: düz ahşap kutu kürsü), giriş solunda ayakkabılık, sağ duvarda
duyuru panosu. CW03 kitleri: öğrenci 'chair' + 'school' (CW03'teki gibi sandalye -> sıra +0,86 değil, oyunun bank/masa aralığına göre
sandalye d-0,2, sıra d+0,6), 'board'. Basamak platformları + kürsü + tahta oda kabuğunun parçası.
Hareket: tahta üstündeki asılı köy sancağı hafif dalgalanır; yan duvar şeritleri çıtayla gergin (sabit). Işık: tavan panelleri.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _cw03 as C
import _life as Lf
from _cw03 import I, K, A

import json
KOY = os.environ.get("INT_KOY", "konoha")   # 2026-12-21: her köyün kendi dersliği (renk, tahta, kanji, sancak: interiors.gd ACADEMY ile aynı tema)
TEMA = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_akademi_tema.json"), encoding="utf8"))[KOY]
NAME = "int_academy" if KOY == "konoha" else "int_%s_academy" % KOY
W, D, H = 16.0, 18.0, 4.6
ROWS, STEP = 5, 0.4
zones = [(0, "0A1", "Sol sıralar ön", "school", -8.0, -1.0, 1.8, 6.0, -1.0, 4.0), (0, "0A2", "Sol sıralar", "school", -8.0, -1.0, 6.0, 10.0, -1.0, 8.0),
         (0, "0A3", "Sol sıralar arka", "school", -8.0, -1.0, 10.0, 14.0, -1.0, 12.0),
         (0, "0B1", "Sağ sıralar ön", "school", 1.0, 8.0, 1.8, 6.0, 1.0, 4.0), (0, "0B2", "Sağ sıralar", "school", 1.0, 8.0, 6.0, 10.0, 1.0, 8.0),
         (0, "0B3", "Sağ sıralar arka", "school", 1.0, 8.0, 10.0, 14.0, 1.0, 12.0),
         (0, "0CL", "Tahta önü sol", "desk", -8.0, -3.2, 14.0, 18.0, 0.0, 14.0), (0, "0CR", "Tahta önü sağ", "desk", 3.2, 8.0, 14.0, 18.0, 0.0, 14.0)]
furn = []
for row in range(ROWS):
    ry = (ROWS - 1 - row) * STEP
    d = 3.2 + row * 2.1
    for bx in (-4.2, 4.2):
        for off in (-2.1, -1.05, 0.0, 1.05, 2.1):
            furn += [(0, "0A", "chair", bx + off, d - 0.2, ry, 0), (0, "0A", "school", bx + off, d + 0.6, ry, 0)]
furn += [(0, "0B", "board", W / 2 - 0.12, 2.0, 0.85, 270)]
lights = [(0, "0A", x, d, H - 0.05, "ana aday" if (x, d) == (-4.2, 8.0) else "gölgesiz / dekor") for x in (-4.2, 4.2) for d in (4.0, 9.0, 14.5)]
P = C.manual(zones, furn, lights)


def extra(root, mv, M, hide_up):
    wood = K.mat("M_wood_class", (0.50, 0.35, 0.20)); wood_d = K.mat("M_wood_class_dark", (0.42, 0.29, 0.17)); wood_l = K.mat("M_wood_light", (0.70, 0.54, 0.36))
    board = K.mat("M_blackboard", tuple(TEMA["board"]), rough=0.95); chalk = K.mat("M_chalk", (0.93, 0.93, 0.90))
    red = K.mat("M_koy_renk", tuple(TEMA["acc"])); grey = K.mat("M_metal_grey", (0.62, 0.64, 0.66), rough=0.5, metal=0.4)
    lower = K.mat("M_wall_lower_mint", (0.78, 0.86, 0.82))
    # basamaklı platformlar (yürünür, oyundaki çarpışma ile aynı)
    for row in range(ROWS):
        ry = (ROWS - 1 - row) * STEP
        d = 3.2 + row * 2.1
        if ry <= 0:
            continue
        for bx in (-4.2, 4.2):
            K.box(root, "tier_%d_%d" % (row, int(bx)), (bx, d + 0.2, ry / 2), (6.4, 2.1, ry), wood_d, col=True)
            K.box(root, "tier_nose_%d_%d" % (row, int(bx)), (bx, d + 0.2 - 1.04, ry - 0.015), (6.4, 0.05, 0.03), wood_l)
            for s in (-1, 1):   # koridor yanında platform yan yüzü (kenar pervazı)
                K.box(root, "tier_edge_%d_%d_%d" % (row, int(bx), s), (bx + s * 3.2, d + 0.2, ry / 2), (0.04, 2.1, ry), wood)
    # duvar alt bandı (ref: açık mint lambri) — arka duvar ve yanlar
    K.box(root, "lower_B", (0, D - 0.01, 0.6), (W, 0.02, 1.2), lower)
    for s in (-1, 1):
        K.box(root, "lower_%d" % s, (s * (W / 2 - 0.01), D / 2, 0.6), (0.02, D, 1.2), lower)
    # kara tahta + tebeşir tablası + tebeşir 火 + mühür çizimleri
    K.box(root, "board_frame", (0, D - 0.04, 1.75), (6.4, 0.05, 1.8), grey)
    K.box(root, "blackboard", (0, D - 0.07, 1.75), (6.2, 0.02, 1.6), board)
    K.box(root, "chalk_tray", (0, D - 0.13, 0.94), (6.4, 0.14, 0.04), grey)
    for k in range(4):
        K.cyl(root, "chalk_%d" % k, (-2.0 + k * 0.4, D - 0.13, 0.97), 0.008, 0.08, chalk, segs=6, axis='X')
    K.box(root, "eraser", (1.6, D - 0.13, 0.98), (0.14, 0.06, 0.04), K.mat("M_eraser", (0.30, 0.30, 0.34)))
    I.kanji(root, "board_kanji", TEMA["kanji"], (0, D - 0.085, 1.8), 0.9, chalk, depth=0.002)
    for k in range(4):   # tebeşirle el mührü çizimleri (kısa çizgiler)
        x = -2.4 + k * 1.6 + (0.8 if k >= 2 else 0.0) - 0.4
        K.box(root, "chalk_line_a%d" % k, (x, D - 0.085, 2.0), (0.8, 0.004, 0.035), chalk)
        K.box(root, "chalk_line_b%d" % k, (x, D - 0.085, 1.6), (0.45, 0.004, 0.035), chalk)
    # kürsü (oyun: (0, D-2,0) 1,8 x 0,7 x 1,0) — düz ahşap kutu, üstte çerçeveli tabla
    K.box(root, "lectern", (0, D - 2.0, 0.5), (1.8, 0.7, 1.0), wood_l, col=True)
    K.box(root, "lectern_top", (0, D - 2.0, 1.01), (1.86, 0.76, 0.03), wood)
    K.box(root, "lectern_book", (0.3, D - 2.0, 1.04), (0.3, 0.22, 0.04), red)
    # giriş solunda ayakkabılık (gözlü)
    SX, SY = -W / 2 + 0.25, 1.6
    K.box(root, "shoe_cubby", (SX, SY, 0.5), (0.4, 1.6, 1.0), wood_l)
    I.colonly(root, "shoe_cubby", (SX, SY, 0.5), (0.4, 1.6, 1.0))
    for j in range(4):
        K.box(root, "shoe_cubby_sh%d" % j, (SX + 0.2, SY, 0.08 + j * 0.27), (0.02, 1.58, 0.03), wood)
    for k in range(5):
        K.box(root, "shoe_cubby_v%d" % k, (SX + 0.2, SY - 0.8 + k * 0.4, 0.5), (0.02, 0.03, 1.0), wood)
    # tahta üstünde köy sancağı (asılı, dalgalanır) + yan duvar kumaş şeritleri (oyunda 3'er, 2,6 m)
    I.noren(root, mv, "banner", 0.0, D - 0.16, 3.65, 1, 2.2, 0.85, red, m_rod=wood, text=[TEMA["kanji"]], m_text=K.mat("M_cloth_white", (0.95, 0.95, 0.92)),
            text_size=0.5, amp=0.25)
    for s in (-1, 1):   # yan duvar şeritleri: duvara üstten ve alttan çıtayla tutturulmuş (gergin, sallanmaz)
        for k in range(3):
            y = 5.0 + k * 5.0   # pencerelerin (d 8 / 12) arasında
            K.box(root, "wstrip_%d_%d" % (s, k), (s * (W / 2 - 0.02), y, 2.6), (0.01, 0.7, 1.4), red)
            for z in (3.31, 1.89):
                K.box(root, "wstrip_bar_%d_%d_%d" % (s, k, int(z * 10)), (s * (W / 2 - 0.03), y, z), (0.03, 0.76, 0.03), wood)
    # yaşam ayrıntısı: takvim (ön duvar), şemsiyelik, arka köşelerde saksı
    Lf.calendar(Lf.wall(root, "cal", "F", 4.5, W, D), "cal", z=1.7)
    Lf.umbrella_stand(root, "umb", 1.4, 0.3)
    for k, x in enumerate((-7.4, 7.4)):
        C.place_model(root, dict(model="plant", x=x, d=17.4, y=0.0, yon=0, en=0.56, dep=0.56, h=1.2, kat=0, alan="0C"), 900 + k)

C.build(NAME, P, W, D, H, extra=extra, lamp="panel", skip_windows=("0A1", "0B1", "0CL", "0CR"),
        style=dict(wall=tuple(TEMA["wall"]), floor=tuple(TEMA["floor"]), ceil=(0.80, 0.76, 0.66), wood=(0.42, 0.29, 0.18)),
        cams=[((0.0, 0.5, 1.7), (0.0, 17.0, 1.6), 16), ((-6.5, 3.6, 3.3), (1.5, 16.5, 1.2), 18), ((5.5, 16.8, 1.7), (-2.0, 3.0, 1.2), 16)],
        video=((0.0, 0.5, 1.7), (0.0, 13.5, 1.7), (0.0, 17.5, 1.6), (-4.0, 4.0, 1.0), 16))
