"""İç mekân: İzakaya = oyundaki YAKINIKU restoranı (interiors.gd _bbq, W 12, D 12, H 3,4; oyunda ayrı izakaya yok — en yakın oda bu,
CW03 "bbq" 18 x 13 x 3,4 hedef; fark rapora). Oyundaki noktalar: 6 ızgaralı masa (x -3,5 / 0 / 3,5 ; d 3,4 / 7,0; 1,6 x 1,2, tabla 0,72)
iki yanında bank (d ±0,95), müşteriler bankta yer, son masa (3,5 , 7,0) arkadaşla yemek için boş kalabilir; servis bankosu (0, 11,0)
6 m, garson (0, 11,6), etkileşim (0, 10,1); kırmızı davul fenerler (x -4,5..4,5 , d 1,6), lambalar (0, 4,0) ve (0, 9,0).
CW03 kitleri: her masa yanına 2 + 2 'bench' modülü, 3 'counter', 'plant'. Izgaralı masa oda donanımı (CW03 'table' ızgarasız ve 1,1 m):
masa içine gömülü ızgara + kor (nabız atar) + masanın üstünde tavana bağlı davlumbaz ve baca borusu (CW03 notu: masa üstünde
havalandırma başlığı; duman tavandan dışarı atılır). Yaşam: bankoda sake şişeleri ve bardaklar, arka duvarda menü tahtaları
(焼肉 酒 定食), takvim, şemsiyelik, bitki, kırmızı noren.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _cw03 as C
import _life as Lf
from _cw03 import I, K, A

NAME = "int_izakaya"
W, D, H = 12.0, 12.0, 3.4
TABLES = [(-3.5 + c * 3.5, 3.4 + r * 3.6) for r in range(2) for c in range(3)]
zones = [(0, "0A", "Masalar", "table", -6.0, 6.0, 0.0, 10.2, 0.0, 0.0), (0, "0B", "Servis", "counter", -6.0, 6.0, 10.2, 12.0, 0.0, 10.2)]
furn = [(0, "0B", "counter", -2.2, 11.0, 0.0, 0), (0, "0B", "counter", 0.0, 11.0, 0.0, 0), (0, "0B", "counter", 2.2, 11.0, 0.0, 0),
        (0, "0A", "plant", -5.5, 0.55, 0.0, 0), (0, "0A", "plant", 5.5, 0.55, 0.0, 0)]
for x, d in TABLES:
    for s in (-1, 1):
        for dx in (-0.4, 0.4):
            furn.append((0, "0A", "bench", x + dx, d + s * 0.95, 0.0, 180 if s < 0 else 0))
lights = [(0, "0A", -4.5 + k * 3.0, 1.6, H - 0.7, "gölgesiz / dekor") for k in range(4)] + [(0, "0A", 0.0, 9.0, H - 0.6, "ana aday")]
P = C.manual(zones, furn, lights)


def extra(root, mv, M, hide_up):
    wood = K.mat("M_grill_table", (0.35, 0.22, 0.12)); iron = K.mat("M_metal_dark", (0.20, 0.20, 0.22), rough=0.5, metal=0.6)
    grate = K.mat("M_grate", (0.12, 0.12, 0.13), rough=0.6, metal=0.7); ember = K.mat("M_ember_glow", (1.0, 0.42, 0.12), emit=(1.0, 0.38, 0.08))
    hood = K.mat("M_hood_soot", (0.18, 0.17, 0.17), rough=0.6, metal=0.5); meat = K.mat("M_meat", (0.72, 0.30, 0.28), rough=0.6)
    for i, (x, d) in enumerate(TABLES):
        # masa: tabla + 4 ayak; ortada gömülü ızgara (kor + ızgara teli) — kor nabız atar
        K.box(root, "gt_%d_top" % i, (x, d, 0.7), (1.6, 1.2, 0.06), wood)
        for cx, cy in ((-0.7, -0.5), (0.7, -0.5), (0.7, 0.5), (-0.7, 0.5)):
            K.box(root, "gt_%d_leg%d%d" % (i, int(cx * 10), int(cy * 10)), (x + cx, d + cy, 0.335), (0.08, 0.08, 0.67), wood)
        I.colonly(root, "gt_%d" % i, (x, d, 0.365), (1.6, 1.2, 0.73))
        K.cyl(root, "gt_%d_bowl" % i, (x, d, 0.66), 0.26, 0.16, iron, segs=14)
        em = [K.box(root, "gt_%d_ember%d" % (i, j), (x - 0.1 + (j % 3) * 0.1, d - 0.06 + (j // 3) * 0.12, 0.73), (0.08, 0.08, 0.03), ember, rot=(0.2 * j, 0.3, 0.5 * j))
              for j in range(6)]
        eo = A.merge(root, "gt_%d_embers" % i, em)
        mv.rigid("ember_b%d" % i, (x, d, 0.72), (x, d, 0.9), [eo],
                 lambda ph, p=i * 1.1: {'rot': (0, 0, 0), 'scl': (1 + 0.07 * math.sin(2 * ph + p), 1 + 0.07 * math.sin(2 * ph + p + 0.6), 1 + 0.25 * math.sin(3 * ph + p))})
        for q in range(7):
            K.box(root, "gt_%d_wire%d" % (i, q), (x - 0.21 + q * 0.07, d, 0.765), (0.008, 0.46, 0.008), grate)
        for q in range(3):
            K.box(root, "gt_%d_meat%d" % (i, q), (x - 0.12 + q * 0.12, d + 0.05 * (q - 1), 0.775), (0.09, 0.14, 0.012), meat)
        # davlumbaz: masanın 0,95 m üstünde koni başlık + tavana çıkan boru (havalandırma)
        A.lathe(root, "gt_%d_hood" % i, [(0.0, 1.95), (0.32, 1.95), (0.3, 2.0), (0.1, 2.25), (0.09, 2.25), (0.29, 1.99), (0.0, 1.99)], hood, segs=14,
                center=(x, d, 0))
        A.pipe(root, "gt_%d_duct" % i, (x, d, 2.24), (x, d, H), 0.09, hood, segs=10)
    # bankoda sake şişeleri + bardaklar, kırmızı tabaklar
    glass = K.mat("M_sake_bottle", (0.92, 0.90, 0.82), rough=0.3); cup = K.mat("M_cup_glaze", (0.80, 0.78, 0.70), rough=0.3)
    for k in range(5):
        A.lathe(root, "sake_%d" % k, [(0, 1.0), (0.05, 1.0), (0.055, 1.14), (0.02, 1.22), (0.016, 1.27), (0, 1.27)], glass, segs=10, center=(-2.6 + k * 0.16, 10.95, 0))
    for k in range(6):
        A.lathe(root, "ochoko_%d" % k, [(0, 1.0), (0.022, 1.0), (0.028, 1.04), (0, 1.04)], cup, segs=8, center=(-1.6 + k * 0.09, 10.8, 0))
    Lf.shelf_items(root, "ctr_items", 0.8, 3.0, 11.0, 1.0, seed=7)
    # arka duvar menü tahtaları (gerçek 3B yazı)
    tag = K.mat("M_wood_light", (0.70, 0.54, 0.36))
    for k, t in enumerate(("焼肉", "酒", "定食")):
        x = -1.5 + k * 1.5
        K.box(root, "menu_%d" % k, (x, D - 0.03, 2.4), (0.45, 0.03, 0.75), tag)
        I.kanji(root, "menu_t%d" % k, "\n".join(t), (x, D - 0.05, 2.4), 0.2, K.mat("M_ink", (0.08, 0.08, 0.10)), depth=0.002)
    Lf.calendar(Lf.wall(root, "cal", "R", 9.5, W, D), "cal", z=1.6)
    Lf.umbrella_stand(root, "umb", 1.4, 0.3)
    I.noren(root, mv, "noren", 0.0, 0.24, 2.33, 3, 0.55, 0.6, K.mat("M_cloth_red", (0.68, 0.16, 0.12), rough=0.95),
            m_band=K.mat("M_cloth_white", (0.93, 0.92, 0.88)), m_rod=tag, text=" 肉 ", m_text=K.mat("M_cloth_white", (0.93, 0.92, 0.88)), text_size=0.28)


C.build(NAME, P, W, D, H, extra=extra, style=dict(wall=(0.86, 0.74, 0.58), floor=(0.42, 0.30, 0.20), ceil=(0.40, 0.30, 0.22)),
        cams=[((0.0, 0.5, 1.6), (0.0, 10.0, 1.0), 16), ((5.2, 10.6, 1.7), (-2.0, 2.5, 0.8), 16), ((-5.3, 1.0, 1.7), (2.0, 8.0, 1.0), 18)],
        video=((0.0, 0.5, 1.6), (1.7, 5.2, 1.6), (0.0, 10.0, 1.0), (-3.5, 3.4, 0.9), 16))
