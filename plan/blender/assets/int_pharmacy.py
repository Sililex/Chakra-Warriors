"""İç mekân: Eczane (Konoha) — OYUNUN MEVCUT ÖLÇÜSÜ: interiors.gd _pharmacy W 8, D 8, H 3,3 (CW03 "pharmacy" 14 x 9 x 3,1 hedef; fark
rapora). Oyundaki noktalar: banko (0, 5,6) 4 m, usta (0, 6,4), etkileşim (0, 4,8); arka duvar kavanoz rafı (0, 7,7) 6 m, sol duvar rafı
(-3,7 , 3,5), tavandan kurutulmuş otlar (x -2,4..2,4 , d 2,2), havan + terazi bankoda. CW03 kitleri: 2 'counter', 3 'jar' (arka duvar),
'cab' (sol duvar), bekleme 'bench' x2 (CW03 notu: teslim önünde hasta / refakatçi sahanlığı), 'plant'.
Sabit ayrıntı: otlar tavana çakılı kancadan iple sarkar ve hafif sallanır; havan-tokmak, terazi, kâğıt paketler. Yaşam: takvim,
şemsiyelik, 薬 levhası, bitki, noren.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _cw03 as C
import _life as Lf
from _cw03 import I, K, A

NAME = "int_pharmacy"
W, D, H = 8.0, 8.0, 3.3
zones = [(0, "0A", "Bekleme", "bench", -4.0, 4.0, 0.0, 4.6, 0.0, 0.0), (0, "0B", "Teslim", "counter", -4.0, 4.0, 4.6, 8.0, 0.0, 4.6)]
furn = [(0, "0B", "counter", -1.1, 5.6, 0.0, 0), (0, "0B", "counter", 1.1, 5.6, 0.0, 0),
        (0, "0B", "jar", -1.7, 7.75, 0.0, 180), (0, "0B", "jar", 0.0, 7.75, 0.0, 180), (0, "0B", "jar", 1.7, 7.75, 0.0, 180),
        (0, "0A", "cab", -3.65, 3.5, 0.0, 90), (0, "0A", "bench", 3.6, 2.4, 0.0, 270), (0, "0A", "bench", 3.6, 3.15, 0.0, 270),
        (0, "0A", "plant", -3.5, 0.55, 0.0, 0)]
lights = [(0, "0A", 0.0, 3.5, H - 0.8, "ana aday")]
P = C.manual(zones, furn, lights)


def extra(root, mv, M, hide_up):
    cord = K.mat("M_rope", (0.30, 0.22, 0.15)); iron = K.mat("M_metal_dark", (0.20, 0.20, 0.22), rough=0.5, metal=0.6)
    herbs = [K.mat("M_herb_%d" % i, c, rough=0.95) for i, c in enumerate(((0.35, 0.55, 0.25), (0.30, 0.46, 0.22), (0.42, 0.50, 0.26)))]
    stone = K.mat("M_mortar_stone", (0.50, 0.50, 0.52)); brass = K.mat("M_brass", (0.75, 0.62, 0.30), rough=0.35, metal=0.7)
    paper = K.mat("M_packet_paper", (0.90, 0.86, 0.74))
    # tavandan kurutulmuş ot demetleri: kanca + ip + baş aşağı demet (sap bağı) — sallanır
    for k in range(7):
        x = -2.4 + k * 0.8
        top = H
        K.cyl(root, "herb_hook_%d" % k, (x, 2.2, top - 0.02), 0.01, 0.04, iron, segs=6)
        parts = [A.pipe(root, "herb_cord_%d" % k, (x, 2.2, top - 0.03), (x, 2.2, top - 0.5), 0.004, cord, segs=4),
                 K.cyl(root, "herb_tie_%d" % k, (x, 2.2, top - 0.52), 0.03, 0.05, cord, segs=8),
                 A.lathe(root, "herb_bunch_%d" % k, [(0.0, top - 0.54), (0.025, top - 0.56), (0.07, top - 0.66), (0.085, top - 0.78), (0.05, top - 0.9), (0.0, top - 0.95)],
                         herbs[k % 3], segs=7, center=(x, 2.2, 0))]
        o = A.merge(root, "herb_%d" % k, parts)
        mv.rigid("herb_b%d" % k, (x, 2.2, top - 0.03), (x, 2.2, top - 0.6), [o],
                 lambda ph, p=k * 0.9: (math.radians(2.0) * math.sin(ph + p), 0, math.radians(1.2) * math.sin(2 * ph + p)))
    # bankoda havan + tokmak, terazi (iki kefe, kol, dikme), kâğıt ilaç paketleri
    TZ = 1.0
    A.lathe(root, "mortar", [(0, TZ), (0.14, TZ), (0.16, TZ + 0.1), (0.15, TZ + 0.14), (0.11, TZ + 0.14), (0.09, TZ + 0.05), (0, TZ + 0.05)], stone, segs=14,
            center=(-1.2, 5.55, 0))
    g = I.group(root, "pestle", (-1.2, 5.55, TZ + 0.06), 0); g.rotation_euler[1] = 0.5
    A.pipe(g, "pestle_p", (0, 0, 0), (0, 0, 0.2), 0.018, stone, segs=6)
    K.box(root, "scale_base", (1.0, 5.55, TZ + 0.015), (0.3, 0.14, 0.03), brass)
    A.pipe(root, "scale_post", (1.0, 5.55, TZ + 0.03), (1.0, 5.55, TZ + 0.3), 0.01, brass, segs=6)
    A.pipe(root, "scale_beam", (0.78, 5.55, TZ + 0.3), (1.22, 5.55, TZ + 0.3), 0.006, brass, segs=5)
    for s in (-1, 1):
        A.pipe(root, "scale_str_%d" % s, (1.0 + s * 0.22, 5.55, TZ + 0.3), (1.0 + s * 0.22, 5.55, TZ + 0.12), 0.002, brass, segs=4)
        K.cyl(root, "scale_pan_%d" % s, (1.0 + s * 0.22, 5.55, TZ + 0.11), 0.09, 0.012, brass, segs=12)
    for k in range(4):
        K.box(root, "packet_%d" % k, (0.2 + (k % 2) * 0.16, 5.5 + (k // 2) * 0.12, TZ + 0.02 + (k // 2) * 0.0), (0.13, 0.1, 0.035), paper)
    # arka duvar üstünde 薬 levhası, takvim (sağ duvar), şemsiyelik, noren
    Lf.framed(Lf.wall(root, "sign", "B", 0.0, W, D), "sign", 2.75, 0.9, 0.5, text="薬")
    Lf.calendar(Lf.wall(root, "cal", "R", 5.2, W, D), "cal", z=1.6)
    Lf.umbrella_stand(root, "umb", 1.3, 0.3)
    Lf.tea_set(root, "tea", -1.75, 5.55, TZ, 0)
    I.noren(root, mv, "noren", 0.0, 0.24, 2.33, 3, 0.55, 0.6, K.mat("M_cloth_green", (0.22, 0.42, 0.30), rough=0.95),
            m_band=K.mat("M_cloth_white", (0.93, 0.92, 0.88)), m_rod=K.mat("M_wood_light", (0.70, 0.54, 0.36)), text=" 薬 ",
            m_text=K.mat("M_cloth_white", (0.93, 0.92, 0.88)), text_size=0.28)


C.build(NAME, P, W, D, H, extra=extra, lamp="pendant", style=dict(wall=(0.95, 0.94, 0.90), floor=(0.60, 0.48, 0.34), ceil=(0.62, 0.50, 0.36)),
        cams=[((0.0, 0.5, 1.6), (0.0, 7.0, 1.2), 16), ((3.3, 6.9, 1.7), (-2.0, 1.5, 1.0), 16), ((-3.3, 1.0, 1.7), (2.0, 6.5, 1.1), 18)],
        video=((0.0, 0.5, 1.6), (1.5, 4.0, 1.6), (0.0, 7.0, 1.2), (-3.0, 3.0, 1.4), 16))
