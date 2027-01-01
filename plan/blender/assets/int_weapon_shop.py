"""İç mekân: Silahçı (Konoha) — OYUNUN MEVCUT ÖLÇÜSÜ: interiors.gd _weapon_shop W 9, D 9, H 3,4 (CW03 "weapon_shop" 16 x 10 x 3,5 hedef;
fark rapora). Oyundaki noktalar: banko (0, 6,4) 5 m, usta (0, 7,3), etkileşim (0, 5,6), müşteri (-2,4 , 3,5); yan duvar silah panoları
(x ±4,45, d 1..8; oyun gerçek silah modellerini x ±4,35, d 2,2 / 4,2 / 6,2, y 1,9'a asar -> panoda o noktalarda çift kanca), zırh
mankenleri (±3,3 , 8,0), sopa fıçısı (2,8 , 1,6), arka duvar parşömeni (0). CW03 kitleri: 2 'counter', 'chest' (sandık), 'plant'.
Sabit ayrıntı (dükkânın kendi donanımı): kancalı silah panoları, manken (dikme + göğüslük), sopa fıçısı, bankoda kunai / shuriken
kutuları ve bileği taşı. Yaşam: kapı yanı şemsiyelik, ön duvarda takvim, bitki, kakemono 武, kapıda noren.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _cw03 as C
import _life as Lf
from _cw03 import I, K, A

NAME = "int_weapon_shop"
W, D, H = 9.0, 9.0, 3.4
zones = [(0, "0A", "Dükkân", "case", -4.5, 4.5, 0.0, 5.6, 0.0, 0.0), (0, "0B", "Satış", "counter", -4.5, 4.5, 5.6, 9.0, 0.0, 5.6)]
furn = [(0, "0B", "counter", -1.15, 6.4, 0.0, 0), (0, "0B", "counter", 1.15, 6.4, 0.0, 0),
        (0, "0A", "chest", -3.4, 0.75, 0.0, 0), (0, "0A", "plant", 3.95, 0.5, 0.0, 0)]
lights = [(0, "0A", 0.0, 3.0, H - 0.9, "ana aday"), (0, "0B", 0.0, 7.0, H - 0.9, "gölgesiz / dekor")]
P = C.manual(zones, furn, lights)


def extra(root, mv, M, hide_up):
    wood = K.mat("M_wood_panel", (0.38, 0.26, 0.16)); iron = K.mat("M_metal_dark", (0.20, 0.20, 0.22), rough=0.5, metal=0.6)
    steel = K.mat("M_steel", (0.75, 0.77, 0.80), rough=0.3, metal=0.8); cloth = K.mat("M_armor_green", (0.38, 0.48, 0.28))
    pale = K.mat("M_mannequin", (0.85, 0.80, 0.70)); box = K.mat("M_box_grey", (0.30, 0.30, 0.33))
    # yan duvar silah panoları (oyundaki pano boyutu) + oyunun silah astığı noktalarda çift kanca
    for s in (-1, 1):
        x = s * (W / 2 - 0.025)
        K.box(root, "rack_%d" % s, (x, D / 2, 1.7), (0.05, D - 2.0, 2.2), wood)
        for k in range(3):
            d = 2.2 + k * 2.0
            for dz in (-0.25, 0.25):
                K.cyl(root, "rack_peg_%d_%d_%d" % (s, k, int(dz * 10)), (x - s * 0.07, d + dz, 1.9), 0.012, 0.12, iron, segs=6, axis='X')
        K.box(root, "rack_rail_%d" % s, (x - s * 0.04, D / 2, 0.9), (0.03, D - 2.2, 0.04), wood)   # alt çıta (küçük aletler)
    # zırh mankenleri: taban + dikme + göğüslük + baş
    for s in (-1, 1):
        x = s * 3.3
        K.cyl(root, "mq_base_%d" % s, (x, 8.0, 0.04), 0.28, 0.08, wood, segs=12)
        K.cyl(root, "mq_pole_%d" % s, (x, 8.0, 0.75), 0.04, 1.4, wood, segs=8)
        K.box(root, "mq_vest_%d" % s, (x, 8.0, 1.3), (0.6, 0.35, 0.6), cloth)
        for q in range(3):
            K.box(root, "mq_pouch_%d_%d" % (s, q), (x - 0.18 + q * 0.18, 7.81, 1.2), (0.14, 0.04, 0.16), cloth)
        A.lathe(root, "mq_head_%d" % s, [(0, 1.62), (0.1, 1.64), (0.13, 1.76), (0.1, 1.88), (0, 1.9)], pale, segs=12, center=(x, 8.0, 0))
        I.colonly(root, "mq_%d" % s, (x, 8.0, 0.95), (0.6, 0.4, 1.9))
    # sopa fıçısı
    A.lathe(root, "barrel", [(0, 0), (0.55, 0), (0.6, 0.45), (0.55, 0.9), (0.5, 0.9), (0.5, 0.1), (0, 0.1)], wood, segs=16, center=(2.8, 1.6, 0))
    for z in (0.15, 0.75):
        K.cyl(root, "barrel_hoop_%d" % int(z * 100), (2.8, 1.6, z), 0.585, 0.04, iron, segs=16, cap=False)
    for k in range(5):
        g = I.group(root, "staff_%d" % k, (2.7 + (k % 3) * 0.12, 1.55 + (k // 3) * 0.15, 0.1), k * 40)
        g.rotation_euler[0] = math.radians(-8 + k * 4)
        A.pipe(g, "staff_%d_p" % k, (0, 0, 0), (0, 0, 1.45), 0.025, wood, segs=6)
    I.colonly(root, "barrel", (2.8, 1.6, 0.45), (1.2, 1.2, 0.9))
    # bankoda kunai / shuriken kutuları + bileği taşı
    for k in range(5):
        x = -2.0 + k * 1.0
        K.box(root, "tray_%d" % k, (x, 6.25, 1.06), (0.6, 0.4, 0.12), box)
        for q in range(3):
            if k % 2:
                K.cyl(root, "shu_%d_%d" % (k, q), (x - 0.18 + q * 0.18, 6.25, 1.125), 0.08, 0.012, steel, segs=4)
            else:
                K.box(root, "kunai_%d_%d" % (k, q), (x - 0.18 + q * 0.18, 6.25, 1.125), (0.04, 0.26, 0.012), steel)
    K.box(root, "whetstone", (1.9, 6.6, 1.03), (0.24, 0.08, 0.05), K.mat("M_whetstone", (0.45, 0.42, 0.38)))
    # arka duvar: kakemono 武 (oyunda parşömen x 0), kapı noreni, takvim, şemsiyelik
    I.kakemono(root, mv, "kakemono", 0.0, D, 2.9, text="武", w=0.5, h=1.1)
    I.noren(root, mv, "noren", 0.0, 0.24, 2.33, 3, 0.55, 0.6, K.mat("M_cloth_black", (0.12, 0.12, 0.14), rough=0.95),
            m_band=K.mat("M_cloth_white", (0.93, 0.92, 0.88)), m_rod=wood, text=" 武 ", m_text=K.mat("M_cloth_white", (0.93, 0.92, 0.88)), text_size=0.28)
    Lf.calendar(Lf.wall(root, "cal", "F", -2.4, W, D), "cal", z=1.6)
    Lf.umbrella_stand(root, "umb", 1.3, 0.3)


C.build(NAME, P, W, D, H, extra=extra, window_sides="F", style=dict(wall=(0.86, 0.80, 0.68), floor=(0.48, 0.35, 0.22), ceil=(0.50, 0.38, 0.26)),
        cams=[((0.0, 0.5, 1.6), (0.0, 8.0, 1.2), 16), ((3.6, 7.6, 1.7), (-2.0, 1.5, 0.9), 16), ((-3.6, 1.2, 1.7), (2.5, 7.0, 1.0), 18)],
        video=((0.0, 0.5, 1.6), (-1.5, 4.5, 1.6), (0.0, 8.0, 1.2), (-4.0, 4.0, 1.6), 16))
