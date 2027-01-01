"""İç mekân: Konoha kompakt konut — CW03 "home" planı (7,4 x 7,4 x 3,0; oyundaki _home rastgele W 7-9 / D 7-9,5 aralığında).
Alanlar (alanlar.csv): 0A Sofra (alçak masa + 2 minder) sol ön, 0B Ocak sağ ön, 0C Uyku (12 cm bölme, 1,35 m sürgü) sol arka,
0D Banyo (bölme + sürgü) sağ arka; ortada x±1,0 koridor, girişte x±0,9 d 0..1,8 boş. Mobilya mobilya.csv'den (f_<id>.glb / ph_<id>).
Odaya özgü sabit ayrıntılar: ayakkabı taşı + alçak ayakkabı rafı (dar evde dolap yerine duvar rafı), evye yanında kamado ocak
(kor nabız) + davlumbaz + tavandan çıkan baca, yatak başında andon, kapı içinde noren. Işık yuvaları isik.csv (sarkan kâğıt armatür).
İşleyiş: kapı -> koridor -> sofra / mutfak / sürgüyle uyku ve banyo; ocak dumanı bacadan; yatağın yanında ışık; pencereler dış duvarda.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _cw03 as C
import _life as Lf
from _cw03 import I, K, A

NAME = "int_home"
P = C.load("home")
W, D, H = P["meta"]["W"], P["meta"]["D"], P["meta"]["H"]


def extra(root, mv, M, hide_up):
    m_stone = K.mat("M_stone", (0.52, 0.49, 0.45)); m_stone_d = K.mat("M_stone_dark", (0.38, 0.36, 0.34))
    m_iron = K.mat("M_metal_dark", (0.20, 0.20, 0.22), rough=0.5, metal=0.6)
    m_clay = K.mat("M_clay", (0.62, 0.46, 0.34)); m_ember = K.mat("M_ember_glow", (1.0, 0.42, 0.12), emit=(1.0, 0.38, 0.08))
    m_wood_l = K.mat("M_wood_light", (0.70, 0.54, 0.36)); m_cap = K.mat("M_lacquer_black", (0.08, 0.07, 0.07), rough=0.4)
    m_lamp = K.mat("M_paper_lamp_glow", (1.0, 0.90, 0.70), emit=(1.0, 0.82, 0.55))
    # genkan: taş zemin + ayakkabı taşı (0,1 m, üstünden yürünür)
    K.box(root, "genkan_floor", (0, 0.5, 0.012), (1.8, 1.0, 0.024), m_stone_d)
    K.box(root, "kutsunugi", (0, 1.15, 0.05), (0.8, 0.38, 0.1), m_stone, col=True)
    # alçak ayakkabı rafı ön duvarda (giriş aksının dışında)
    K.box(root, "shoe_rack", (-1.45, 0.17, 0.22), (0.7, 0.3, 0.44), m_wood_l)
    I.colonly(root, "shoe_rack", (-1.45, 0.17, 0.22), (0.7, 0.3, 0.44))
    for k in range(2):
        K.box(root, "shoe_shelf_%d" % k, (-1.45, 0.17, 0.12 + k * 0.2), (0.66, 0.28, 0.02), M["wood"])
        K.box(root, "zori_%d" % k, (-1.6 + k * 0.3, 0.17, 0.46), (0.1, 0.24, 0.02), M["wood"])
    # kamado (evyenin yanında, ön duvar dibi) + kor + tencere + davlumbaz + tavandan çıkan baca
    KX, KY = 3.3, 0.42
    K.box(root, "kamado", (KX, KY, 0.35), (0.62, 0.6, 0.7), m_clay, col=True)
    K.box(root, "kamado_top", (KX, KY, 0.71), (0.66, 0.64, 0.03), m_stone)
    K.box(root, "kamado_mouth", (KX, KY + 0.305, 0.22), (0.26, 0.02, 0.22), m_cap)
    em = [K.box(root, "ember_%d" % j, (KX - 0.08 + j * 0.04, KY + 0.28, 0.14 + (j % 2) * 0.02), (0.05, 0.05, 0.035), m_ember, rot=(0.3 * j, 0.5, 0.2)) for j in range(5)]
    eo = A.merge(root, "embers", em)
    mv.rigid("ember_b", (KX, KY + 0.28, 0.12), (KX, KY + 0.28, 0.3), [eo],
             lambda ph: {'rot': (0, 0, 0), 'scl': (1 + 0.1 * math.sin(2 * ph), 1 + 0.06 * math.sin(3 * ph + 0.5), 1 + 0.14 * math.sin(2 * ph + 1.0))})
    A.lathe(root, "pot", [(0, 0.725), (0.12, 0.73), (0.16, 0.81), (0.15, 0.9), (0, 0.9)], m_iron, segs=14, center=(KX, KY, 0))
    K.cyl(root, "pot_lid", (KX, KY, 0.91), 0.14, 0.02, M["wood"], segs=14)
    A.lathe(root, "hood", [(0.42, 1.8), (0.1, 2.15), (0.08, 2.17)], m_iron, segs=4, center=(KX, KY, 0))
    A.pipe(root, "flue", (KX, KY, 2.15), (KX, KY, H + 0.02), 0.08, m_iron, segs=10)
    K.cyl(root, "flue_collar", (KX, KY, H - 0.02), 0.13, 0.04, m_iron, segs=10)
    # yatak başında andon (yerde kâğıt fener)
    AX, AY = -3.38, 4.12
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.box(root, "andon_leg_%d_%d" % (sx, sy), (AX + sx * 0.12, AY + sy * 0.12, 0.31), (0.03, 0.03, 0.62), M["wood"])
    K.box(root, "andon_paper", (AX, AY, 0.4), (0.22, 0.22, 0.38), m_lamp)
    K.box(root, "andon_top", (AX, AY, 0.62), (0.28, 0.28, 0.02), M["wood"])
    K.box(root, "andon_base", (AX, AY, 0.12), (0.28, 0.28, 0.02), M["wood"])
    # kapı içi noren (oyundaki gibi 3 lacivert şerit, alt ucu 1,72 m)
    I.noren(root, mv, "noren", 0.0, 0.24, 2.33, 3, 0.55, 0.6, K.mat("M_cloth_navy", (0.20, 0.28, 0.52), rough=0.95),
            m_band=K.mat("M_cloth_white", (0.93, 0.92, 0.88)), m_rod=m_wood_l)
    # yaşam ayrıntısı: takvim, şemsiyelik, alçak masada çay takımı
    Lf.calendar(Lf.wall(root, "cal", "F", -2.6, W, D), "cal", z=1.6)
    Lf.umbrella_stand(root, "umb", 1.25, 0.3)
    Lf.tea_set(root, "tea", -2.512, 1.85, 0.37, 0)

C.build(NAME, P, W, D, H, extra=extra,
        cams=[((0.0, 0.45, 1.6), (0.0, 6.5, 0.9), 16), ((0.2, 6.9, 1.6), (-1.2, 0.8, 0.9), 16), ((-0.6, 3.6, 1.6), (2.6, 0.9, 0.9), 18)],
        video=((0.0, 0.5, 1.6), (0.1, 5.2, 1.6), (0.0, 6.5, 0.9), (-3.0, 5.6, 0.6), 16))
