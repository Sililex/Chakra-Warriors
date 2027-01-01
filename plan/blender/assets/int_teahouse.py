"""İç mekân: Konoha çay evi (dango) — OYUNUN MEVCUT ÖLÇÜSÜ korunur: interiors.gd _teahouse W 10, D 9, H 3,2.
CW03 "teahouse" planı 14 x 10 x 3,1 (hedef) -> bu farktan dolayı CW03 yerleşimi değil, oyundaki yerleşim CW03 kitleriyle kuruldu:
banko (0, 7,4) 4 m (iki 'counter' modülü), usta (0, 8,1), etkileşim (0, 6,5); sol sıra alçak masalar (-2,8 ; 2,4 / 4,1 / 5,8) iki ucunda
minder (-3,7 / -1,9), sağ sıra banklar (2,8 ; aynı d), çift oturma yerleri (2,4 / 3,2 ; d-0,35); bitki (4,5 , 8,5); fenerler (-2,8 , 3,0)
(2,8 , 5,0); parşömen arka duvar (-3,5). Banko arkası: sol dolap, sağ çay ocağı (evye modülü + kömürlü furo + demlik, kor nabız).
Sabit ayrıntı: bankoda dango şişleri, arka duvarda kakemono (茶), menü tahtaları, kapı içinde 茶 yazılı noren.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _cw03 as C
import _life as Lf
from _cw03 import I, K, A

NAME = "int_teahouse"
W, D, H = 10.0, 9.0, 3.2
zones = [(0, "0A", "Masalar", "low", -5.0, -1.0, 1.8, 6.8, -1.0, 4.0),
         (0, "0B", "Banklar", "bench", 1.0, 5.0, 1.8, 6.8, 1.0, 4.0),
         (0, "0C", "Banko", "counter", -5.0, 5.0, 6.8, 9.0, 0.0, 6.8)]
furn = [(0, "0C", "counter", -1.1, 7.4, 0.0, 0), (0, "0C", "counter", 1.1, 7.4, 0.0, 0),
        (0, "0C", "cab", -3.4, 8.68, 0.0, 180), (0, "0C", "kitchen", 3.0, 8.66, 0.0, 180), (0, "0C", "plant", 4.5, 8.5, 0.0, 180)]
for d in (2.4, 4.1, 5.8):
    furn += [(0, "0A", "low", -2.8, d, 0.0, 0), (0, "0A", "pad", -3.7, d, 0.0, 90), (0, "0A", "pad", -1.9, d, 0.0, 270),
             (0, "0B", "bench", 2.4, d, 0.0, 180), (0, "0B", "bench", 3.2, d, 0.0, 180)]
lights = [(0, "0A", -2.8, 3.0, H - 0.6, "ana aday"), (0, "0B", 2.8, 5.0, H - 0.6, "gölgesiz / dekor")]
P = C.manual(zones, furn, lights)


def extra(root, mv, M, hide_up):
    m_wood_l = K.mat("M_wood_light", (0.70, 0.54, 0.36))
    m_iron = K.mat("M_metal_dark", (0.20, 0.20, 0.22), rough=0.5, metal=0.6)
    m_ember = K.mat("M_ember_glow", (1.0, 0.42, 0.12), emit=(1.0, 0.38, 0.08))
    m_clay = K.mat("M_clay", (0.62, 0.46, 0.34))
    stick = K.mat("M_bamboo", (0.80, 0.70, 0.50))
    dango = [K.mat("M_dango_pink", (1.0, 0.75, 0.80)), K.mat("M_dango_white", (1.0, 1.0, 0.95)), K.mat("M_dango_green", (0.60, 0.85, 0.50))]
    # bankoda dango vitrini: tabak + 6 şiş (üç renk)
    A.lathe(root, "dango_plate", [(0, 1.0), (0.32, 1.0), (0.36, 1.03), (0, 1.03)], K.mat("M_ceramic_white", (0.92, 0.90, 0.85), rough=0.35), segs=18, center=(-0.4, 7.25, 0))
    for k in range(6):
        x = -0.65 + k * 0.1
        A.pipe(root, "dango_stick_%d" % k, (x, 7.25 - 0.18, 1.045), (x, 7.25 + 0.18, 1.045), 0.004, stick, segs=4)
        for q in range(3):
            K.cyl(root, "dango_%d_%d" % (k, q), (x, 7.25 - 0.08 + q * 0.07, 1.065), 0.03, 0.05, dango[q], segs=8, axis='Y')
    # çay ocağı (furo): kil gövde, kor (nabız), demir demlik — banko arkası sağda, evye modülünün yanında
    FX, FY = 1.6, 8.6
    A.lathe(root, "furo", [(0, 0), (0.2, 0), (0.24, 0.3), (0.2, 0.62), (0.16, 0.64), (0, 0.64)], m_clay, segs=16, center=(FX, FY, 0))
    I.colonly(root, "furo", (FX, FY, 0.32), (0.48, 0.48, 0.64))
    em = [K.box(root, "furo_ember_%d" % j, (FX - 0.06 + (j % 3) * 0.06, FY - 0.04 + (j // 3) * 0.08, 0.645), (0.05, 0.05, 0.03), m_ember, rot=(0.2 * j, 0.4, 0.3 * j)) for j in range(6)]
    eo = A.merge(root, "furo_embers", em)
    mv.rigid("furo_b", (FX, FY, 0.63), (FX, FY, 0.8), [eo], lambda ph: {'rot': (0, 0, 0), 'scl': (1 + 0.08 * math.sin(2 * ph), 1 + 0.08 * math.sin(2 * ph + 0.7), 1 + 0.2 * math.sin(3 * ph))})
    K.box(root, "furo_trivet", (FX, FY, 0.69), (0.3, 0.3, 0.015), m_iron)
    A.lathe(root, "kettle", [(0, 0.7), (0.12, 0.71), (0.16, 0.78), (0.14, 0.86), (0.05, 0.9), (0.03, 0.93), (0, 0.93)], m_iron, segs=16, center=(FX, FY, 0))
    A.pipe(root, "kettle_spout", (FX - 0.13, FY, 0.8), (FX - 0.22, FY, 0.86), 0.015, m_iron, segs=6)
    from mathutils import Vector
    A.tube(root, "kettle_handle", [Vector(p) for p in ((FX - 0.1, FY, 0.88), (FX - 0.06, FY, 1.0), (FX + 0.06, FY, 1.0), (FX + 0.1, FY, 0.88))], 0.008, m_iron, segs=5)
    # arka duvar: kakemono 茶 (oyunda parşömen x -3,5) — sallanır
    I.kakemono(root, mv, "kakemono", -1.9, D, 2.6, text="茶", w=0.5, h=1.1)
    # menü tahtaları (banko üstü, arka duvar) — gerçek 3B yazı
    for k, t in enumerate(("団子", "緑茶", "甘味")):
        x = -0.6 + k * 0.6
        K.box(root, "menu_%d" % k, (x, D - 0.03, 2.35), (0.42, 0.03, 0.62), m_wood_l)
        I.kanji(root, "menu_t%d" % k, t[0] + "\n" + t[1], (x, D - 0.05, 2.35), 0.17, K.mat("M_ink", (0.08, 0.08, 0.10)), depth=0.002)
    # kapı içi noren (lacivert, dango amblemi yerine 茶)
    I.noren(root, mv, "noren", 0.0, 0.24, 2.33, 3, 0.55, 0.6, K.mat("M_cloth_navy", (0.20, 0.28, 0.52), rough=0.95),
            m_band=K.mat("M_cloth_white", (0.93, 0.92, 0.88)), m_rod=m_wood_l, text=" 茶 ", m_text=K.mat("M_cloth_white", (0.93, 0.92, 0.88)), text_size=0.28)
    # yaşam ayrıntısı: takvim, şemsiyelik, masalarda çay takımı
    Lf.calendar(Lf.wall(root, "cal", "R", 7.6, W, D), "cal", z=1.6)
    Lf.umbrella_stand(root, "umb", 1.3, 0.3)
    for k, d in enumerate((2.4, 5.8)):
        Lf.tea_set(root, "tea%d" % k, -2.8, d, 0.37, 90 * k)

C.build(NAME, P, W, D, H, extra=extra, style=dict(wall=(0.93, 0.86, 0.72), floor=(0.50, 0.36, 0.22), ceil=(0.58, 0.44, 0.30), wood=(0.38, 0.25, 0.15)),
        cams=[((0.0, 0.45, 1.6), (0.0, 8.0, 1.0), 16), ((4.2, 8.0, 1.7), (-2.5, 2.0, 0.6), 16), ((-4.3, 1.0, 1.7), (1.0, 7.5, 0.9), 18)],
        video=((0.0, 0.5, 1.6), (0.2, 5.6, 1.6), (0.0, 8.5, 1.1), (-3.0, 3.0, 0.5), 16))
