"""İç mekân: Konoha hastanesi KOĞUŞ odası — oyundaki _hospital_full (26 x 34, iki kat, FH 3,8) zemin kat koğuşu: hastane yerelinde
x -13..-2, d 8..21; kapısı koridor duvarında (x -2, d 12, 1,4 m). Hastanenin tamamı (CW03 "hospital" 40 x 28 hedef, oyunda 26 x 34)
bu adımda yapılmadı: yalnız koğuş modülü (rapora yazıldı).
YEREL ÇERÇEVE (bu glb): orijin = koğuş kapısı eşiği ortası (hastane x -2, d 12), yerel +d' = hastane -x (koğuşun içine), yerel +x' =
hastane +d. Hastaneye yerleştirme: konum L(-2, 0, 12), Y ekseni etrafında -90 derece (yerel ileri hastane -x'e baksın).
Yataklar oyundaki 10 yatağın yerinde: hastane (x -10,4 / -5,0 ; d 9,6 + 2,3k) -> yerel (x' -2,4 + 2,3k ; d' 8,4 / 3,0); baş arka duvara.
Pencereler dış duvarda (oyun: d 10,5 / 14,5 / 18,5, 2,6 m geniş). CW03 kuralı: yatak başına lamba (başlığa tutturulmuş okuma lambası),
yanında refakat yeri ('bench'), yataklar arasında tavan rayından perde (dalgalanır), serum askıları, dolaplar.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _cw03 as C
import _life as Lf
from _cw03 import I, K, A

NAME = "int_hospital_ward"
XL, XR, D, H = -4.0, 9.0, 11.0, 3.8
W = XR - XL
BX = [-2.4 + 2.3 * k for k in range(5)]
ROWD = (3.0, 8.4)
zones = [(0, "W1", "Koğuş", "bed", -4.0, 0.5, 5.6, 11.0, 0.0, 5.6), (0, "W2", "Koğuş", "bed", 0.5, 4.5, 5.6, 11.0, 0.0, 5.6),
         (0, "W3", "Koğuş", "bed", 4.5, 9.0, 5.6, 11.0, 0.0, 5.6), (0, "W0", "Koğuş ön", "bed", -4.0, 9.0, 0.0, 5.6, 0.0, 0.0)]
furn = []
for d in ROWD:
    for bx in BX:
        furn += [(0, "W", "bed", bx, d, 0.0, 180), (0, "W", "bench", bx + 0.85, d - 0.55, 0.0, 270)]
furn += [(0, "W", "cab", 8.55, 1.2, 0.0, 270), (0, "W", "cab", 8.55, 5.6, 0.0, 270), (0, "W", "plant", -3.5, 0.6, 0.0, 0)]
lights = [(0, "W", x, d, H - 0.05, "ana aday" if (x, d) == (2.2, 5.6) else "gölgesiz / dekor") for x in (-1.25, 2.2, 5.65) for d in (2.2, 5.6, 9.0)]
P = C.manual(zones, furn, lights)


def extra(root, mv, M, hide_up):
    metal = K.mat("M_metal_grey", (0.62, 0.64, 0.66), rough=0.5, metal=0.4)
    curtain = K.mat("M_curtain_mint", (0.72, 0.84, 0.80), rough=0.95)
    lowc = K.mat("M_wall_lower_green", (0.70, 0.80, 0.72))
    lamp = K.mat("M_bed_lamp_glow", (1.0, 0.95, 0.85), emit=(1.0, 0.93, 0.80))
    bag = K.mat("M_iv_bag", (0.85, 0.92, 0.95), rough=0.2)
    # duvar alt bandı (oyundaki 'low' renk, 1,2 m)
    K.box(root, "low_B", ((XL + XR) / 2, D - 0.03, 0.6), (W, 0.06, 1.2), lowc)
    K.box(root, "low_L", (XL + 0.03, D / 2, 0.6), (0.06, D, 1.2), lowc)
    K.box(root, "low_R", (XR - 0.03, D / 2, 0.6), (0.06, D, 1.2), lowc)
    for d in ROWD:
        hd = d + 1.06   # yatak başı (arka duvara doğru)
        for i, bx in enumerate(BX):
            # başlığa tutturulmuş okuma lambası: dikme + kol + emissive başlık
            A.pipe(root, "blamp_pole_%d_%d" % (i, int(d)), (bx - 0.45, hd + 0.02, 0.6), (bx - 0.45, hd + 0.02, 1.35), 0.012, metal, segs=6)
            A.pipe(root, "blamp_arm_%d_%d" % (i, int(d)), (bx - 0.45, hd + 0.02, 1.35), (bx - 0.25, hd - 0.15, 1.42), 0.01, metal, segs=6)
            A.lathe(root, "blamp_head_%d_%d" % (i, int(d)), [(0, 1.44), (0.03, 1.44), (0.07, 1.37), (0.0, 1.37)], lamp, segs=10, center=(bx - 0.25, hd - 0.15, 0))
            # yatak arası perde (tavan rayından, yatak boyunca) — sonuncudan sonra yok
            if i < len(BX) - 1:
                I.curtain_y(root, mv, "cur_%d_%d" % (i, int(d)), bx + 1.15, d + 0.1, 2.45, 3, 0.7, 1.85, curtain, m_rod=metal, amp=0.12, m_ring=metal)
                for s in (-1, 1):   # ray askısı tavana
                    A.pipe(root, "rail_hang_%d_%d_%d" % (i, int(d), s), (bx + 1.15, d + 0.1 + s * 1.1, 2.48), (bx + 1.15, d + 0.1 + s * 1.1, H), 0.008, metal, segs=4)
    # serum askıları (iki yatak başında)
    for (bx, d) in ((BX[1], ROWD[1]), (BX[3], ROWD[0])):
        x, y = bx + 0.55, d + 0.75
        A.pipe(root, "iv_pole_%d" % int(bx * 10), (x, y, 0.05), (x, y, 1.9), 0.012, metal, segs=6)
        for k in range(4):
            a = k * math.pi / 2
            A.pipe(root, "iv_foot_%d_%d" % (int(bx * 10), k), (x, y, 0.06), (x + math.cos(a) * 0.22, y + math.sin(a) * 0.22, 0.03), 0.01, metal, segs=4)
        A.pipe(root, "iv_hook_%d" % int(bx * 10), (x - 0.12, y, 1.9), (x + 0.12, y, 1.9), 0.008, metal, segs=4)
        K.box(root, "iv_bag_%d" % int(bx * 10), (x + 0.1, y, 1.75), (0.1, 0.03, 0.2), bag)
        I.colonly(root, "iv_%d" % int(bx * 10), (x, y, 0.95), (0.1, 0.1, 1.9))
    # yaşam ayrıntısı: takvim + 静 levhası (ön duvar)
    Lf.calendar(Lf.wall(root, "cal", "F", 2.6, W, D, XL, XR), "cal", z=1.6)
    Lf.framed(Lf.wall(root, "quiet", "F", 5.5, W, D, XL, XR), "quiet", 1.9, 0.6, 0.4, text="静")

C.build(NAME, P, W, D, H, extra=extra, xr=(XL, XR), door=(1.4, 2.4), lamp="panel", window_w=2.6, skip_windows=("W0",), front_windows=False, window_sides="B",
        style=dict(wall=(0.95, 0.95, 0.93), floor=(0.78, 0.76, 0.70), ceil=(0.92, 0.92, 0.90), wood=(0.40, 0.30, 0.22)),
        cams=[((0.0, 0.5, 1.65), (2.5, 9.0, 0.9), 16), ((8.3, 10.3, 1.7), (-1.0, 1.5, 0.8), 16), ((-3.4, 5.5, 1.7), (6.0, 3.0, 0.9), 18)],
        video=((0.0, 0.5, 1.65), (2.0, 5.6, 1.65), (2.5, 9.0, 0.9), (8.0, 8.0, 0.8), 16))
