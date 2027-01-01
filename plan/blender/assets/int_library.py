"""İç mekân: Kütüphane = oyundaki PARŞÖMENCİ (interiors.gd _scrolls, W 9, D 8, H 3,4; oyunda ayrı kütüphane odası yok — en yakın oda bu,
CW03 "scrolls" 14 x 10 x 3,3 hedef; fark rapora). Oyundaki noktalar: iki yan duvar boyu 4 katlı parşömen rafları (x ±4,2, d 1,5..6,5),
banko (0, 5,6) 4,4 m, usta (0, 6,4), etkileşim (0, 4,8), tavandan 7 mühür kâğıdı (d 3,0), köşelerde parşömen sepetleri (±2,8 , 1,2),
fenerler (±2 , 5,0) ve (0, 3,5). CW03 kitleri: yan duvarlarda 'scroll' (parşömen gözü) x3, arka duvarda 'shelf' x2, okuma köşesi
'desk' + 'chair' (CW03 0A Okuma), basamak için 'stool' (üst göz 1,85 m: tabure yeter, merdiven gerekmez), 'plant'.
Sabit ayrıntı: bankoda açık parşömen + mürekkep + fırça, sallanan mühür kâğıtları, sepetlerde rulolar. Yaşam: kakemono 巻, takvim,
okuma masasında çay takımı ve kâğıt yığını, şemsiyelik, noren.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _cw03 as C
import _life as Lf
from _cw03 import I, K, A

NAME = "int_library"
W, D, H = 9.0, 8.0, 3.4
zones = [(0, "0A", "Okuma", "desk", -4.5, 4.5, 0.0, 5.0, 0.0, 0.0), (0, "0B", "Kâtip", "counter", -4.5, 4.5, 5.0, 8.0, 0.0, 5.0)]
furn = [(0, "0B", "counter", -1.1, 5.6, 0.0, 0), (0, "0B", "counter", 1.1, 5.6, 0.0, 0),
        (0, "0B", "shelf", -2.6, 7.75, 0.0, 180), (0, "0B", "shelf", 2.6, 7.75, 0.0, 180),
        (0, "0A", "desk", -2.3, 3.4, 0.0, 180), (0, "0A", "chair", -2.3, 2.8, 0.0, 0), (0, "0A", "stool", 3.6, 1.6, 0.0, 0),
        (0, "0A", "plant", 4.0, 0.5, 0.0, 0)]
for s in (-1, 1):
    for d in (2.1, 3.8, 5.5):
        furn.append((0, "0A", "scroll", s * (W / 2 - 0.25), d, 0.0, 90 if s < 0 else 270))
lights = [(0, "0A", 0.0, 3.5, H - 0.8, "ana aday"), (0, "0B", -2.0, 5.0, H - 0.6, "gölgesiz / dekor"), (0, "0B", 2.0, 5.0, H - 0.6, "gölgesiz / dekor")]
P = C.manual(zones, furn, lights)


def extra(root, mv, M, hide_up):
    paper = K.mat("M_scroll_paper", (0.95, 0.93, 0.86)); ink = K.mat("M_ink", (0.08, 0.08, 0.10)); red = K.mat("M_seal_red", (0.75, 0.12, 0.10))
    seal = K.mat("M_ofuda_paper", (0.96, 0.90, 0.70)); wicker = K.mat("M_wicker", (0.62, 0.48, 0.30), rough=0.95)
    cols = [K.mat("M_roll_%d" % i, c) for i, c in enumerate(((0.85, 0.30, 0.20), (0.25, 0.50, 0.85), (0.35, 0.65, 0.35), (0.90, 0.82, 0.35)))]
    TZ = 1.0
    # bankoda açık parşömen (yazı satırları), mürekkep kabı, fırça, fırça askısı
    K.box(root, "open_scroll", (-0.6, 5.5, TZ + 0.004), (1.2, 0.5, 0.008), paper)
    for k in range(5):
        K.box(root, "open_line_%d" % k, (-1.0 + k * 0.2, 5.5, TZ + 0.01), (0.06, 0.32, 0.003), ink)
    for s in (-1, 1):
        K.cyl(root, "open_roll_%d" % s, (-0.6 + s * 0.62, 5.5, TZ + 0.03), 0.03, 0.52, paper, segs=10, axis='Y')
    A.lathe(root, "ink_stone", [(0, TZ), (0.07, TZ), (0.08, TZ + 0.04), (0.06, TZ + 0.04), (0.05, TZ + 0.015), (0, TZ + 0.015)], K.mat("M_inkstone", (0.12, 0.12, 0.13)),
            segs=12, center=(0.85, 5.5, 0))
    g = I.group(root, "brush", (1.15, 5.45, TZ + 0.01), 30)
    A.pipe(g, "brush_h", (0, -0.16, 0), (0, 0.12, 0), 0.007, K.mat("M_bamboo", (0.66, 0.55, 0.32)), segs=5)
    A.lathe(g, "brush_tip", [(0.0, 0.0), (0.009, 0.0), (0.0, 0.05)], ink, segs=6, center=(0, 0, 0)).rotation_euler[0] = -math.pi / 2
    # tavandan mühür kâğıtları (oyun: 7 adet, d 3,0) — sallanır
    for k in range(7):
        I.seal_strip(root, mv, "ofuda_%d" % k, -3.0 + k * 1.0, 3.0, H, seal, red, phase=k * 0.8)
    # köşe sepetleri + rulolar
    for s in (-1, 1):
        x = s * 2.8
        A.lathe(root, "basket_%d" % s, [(0, 0), (0.35, 0), (0.4, 0.55), (0.37, 0.55), (0.32, 0.05), (0, 0.05)], wicker, segs=14, center=(x, 1.2, 0))
        for j in range(4):
            g = I.group(root, "basket_roll_%d_%d" % (s, j), (x + (j - 1.5) * 0.14, 1.2 + ((j % 2) - 0.5) * 0.1, 0.05), 0)
            g.rotation_euler[1] = math.radians(10 * (j - 1.5))
            K.cyl(g, "basket_roll_%d_%d_c" % (s, j), (0, 0, 0.35), 0.06, 0.7, cols[j], segs=8)
        I.colonly(root, "basket_%d" % s, (x, 1.2, 0.3), (0.8, 0.8, 0.6))
    # okuma masası: çay takımı + kâğıt yığını; arka duvarda kakemono 巻; ön duvarda takvim; şemsiyelik; noren
    Lf.tea_set(root, "tea", -2.65, 3.4, 0.73, 180)
    I.paper_stack(root, "desk_papers", (-1.95, 3.35, 0.73), 6, (0.3, 0.22, 0.012), [paper, K.mat("M_paper_old", (0.88, 0.82, 0.66))])
    I.kakemono(root, mv, "kakemono", 0.0, D, 2.85, text="巻", w=0.5, h=1.0)
    Lf.calendar(Lf.wall(root, "cal", "F", 2.6, W, D), "cal", z=1.6)
    Lf.umbrella_stand(root, "umb", -1.3, 0.3)
    I.noren(root, mv, "noren", 0.0, 0.24, 2.33, 3, 0.55, 0.6, K.mat("M_cloth_brown", (0.45, 0.28, 0.16), rough=0.95),
            m_band=K.mat("M_cloth_white", (0.93, 0.92, 0.88)), m_rod=K.mat("M_wood_light", (0.70, 0.54, 0.36)), text=" 巻 ",
            m_text=K.mat("M_cloth_white", (0.93, 0.92, 0.88)), text_size=0.28)


C.build(NAME, P, W, D, H, extra=extra, window_sides="F", style=dict(wall=(0.92, 0.86, 0.72), floor=(0.50, 0.36, 0.24), ceil=(0.52, 0.40, 0.27)),
        cams=[((0.0, 0.5, 1.6), (0.0, 7.0, 1.2), 16), ((3.4, 6.8, 1.7), (-2.5, 1.5, 1.0), 16), ((-3.4, 1.0, 1.7), (2.5, 6.0, 1.2), 18)],
        video=((0.0, 0.5, 1.6), (1.2, 4.0, 1.6), (0.0, 7.0, 1.2), (-4.0, 3.0, 1.4), 16))
