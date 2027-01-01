"""İç mekân: Kuchiyose sözleşme salonu — CW03 "contract_hall" (11 x 11 x 3,8 = oyundaki _contract_hall ile aynı ölçü).
Çekirdek korunur: merkez (0, 5,5) r 2,6 çağırma halkası BOŞ (yalnız zemine işlenmiş motif, üstünden yürünür); banko (0, 8,4),
usta (0, 9,2) arkada, ziyaretçi bankı sağ önde (4,4 , 2,75). Alanlar açık (renk / motifle ayrılır, bölme yok).
Sabit ayrıntılar (oyundaki salondan): zemine işlenmiş iç içe halkalar + ışınsal formül çizgileri, arka duvarda dev sözleşme parşömeni
(iki ahşap merdane, yazı sütunları, kan imzaları), tavandan sarkan mühür kâğıtları (dalgalanır), kapı içinde noren.
Mobilya mobilya.csv'den (f_<id>.glb / ph_<id>). Işık yuvaları isik.csv.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _cw03 as C
import _life as Lf
from _cw03 import I, K, A

NAME = "int_contract_hall"
P = C.load("contract_hall")
W, D, H = P["meta"]["W"], P["meta"]["D"], P["meta"]["H"]


def extra(root, mv, M, hide_up):
    ink = K.mat("M_ink", (0.08, 0.06, 0.06))
    paper = K.mat("M_scroll_paper", (0.93, 0.88, 0.74))
    red = K.mat("M_blood_seal", (0.70, 0.10, 0.08))
    wood = K.mat("M_wood_red", (0.50, 0.32, 0.20))
    cx, cy = 0.0, 5.5
    # çağırma çemberi: zemine kakma halkalar (gerçek 3B, 3 mm) + ışınsal çizgiler + merkez mühür
    for r, wdt in ((2.6, 0.06), (2.2, 0.04), (1.0, 0.045)):
        I.annulus(root, "ring_%d" % int(r * 10), (cx, cy), r - wdt / 2, r + wdt / 2, 0.02, 0.004, ink)
    for k in range(16):
        a = 2 * math.pi * k / 16
        K.box(root, "ray_%d" % k, (cx + math.cos(a) * 1.6, cy + math.sin(a) * 1.6, 0.022), (1.0, 0.035, 0.004), ink, rot=(0, 0, a))
        for j in range(3):   # formül harfleri (kısa çizgi kümeleri) halka arasında
            aa = a + 0.12 + j * 0.06
            K.box(root, "glyph_%d_%d" % (k, j), (cx + math.cos(aa) * 2.4, cy + math.sin(aa) * 2.4, 0.022), (0.12, 0.025, 0.004), ink, rot=(0, 0, aa + 1.2 * j))
    I.kanji(root, "center_seal", "契", (cx, cy, 0.024), 0.7, ink, rot=(0, 0, 0), depth=0.002)
    # arka duvar: dev sözleşme parşömeni (oyun: x 0, 2,0 m, 4,4 m)
    K.box(root, "contract_scroll", (0, D - 0.04, 2.0), (4.4, 0.02, 2.4), paper)
    for z in (3.25, 0.8):
        K.cyl(root, "contract_roll_%d" % int(z * 10), (0, D - 0.12, z), 0.09, 4.8, wood, segs=12, axis='X')
        for s in (-1, 1):
            K.cyl(root, "contract_knob_%d_%d" % (int(z * 10), s), (s * 2.45, D - 0.12, z), 0.06, 0.1, ink, segs=10, axis='X')
    for k in range(6):
        x = -1.6 + k * 0.62
        K.box(root, "contract_col_%d" % k, (x, D - 0.055, 2.15), (0.05, 0.006, 1.7), ink)
        K.cyl(root, "blood_print_%d" % k, (x, D - 0.056, 1.05), 0.085, 0.006, red, segs=12, axis='Y')
    I.kanji(root, "contract_title", "口寄契約", (0, D - 0.056, 2.95), 0.26, ink, depth=0.002)
    # tavandan sarkan mühür kâğıtları (oyun: d 2,4, x -4..4)
    for k in range(9):
        I.seal_strip(root, mv, "ofuda%d" % k, -4.0 + k * 1.0, 2.4, H, K.mat("M_paper_seal", (0.96, 0.90, 0.70)), red, phase=k * 0.8)
    # kapı içi noren (koyu kırmızı)
    I.noren(root, mv, "noren", 0.0, 0.24, 2.33, 3, 0.55, 0.6, K.mat("M_cloth_maroon", (0.42, 0.12, 0.10), rough=0.95),
            m_band=K.mat("M_cloth_white", (0.93, 0.92, 0.88)), m_rod=wood)
    # yaşam ayrıntısı: takvim (ön duvar), şemsiyelik
    Lf.calendar(Lf.wall(root, "cal", "F", -3.4, W, D), "cal", z=1.6)
    Lf.umbrella_stand(root, "umb", 1.3, 0.3)

C.build(NAME, P, W, D, H, extra=extra, style=dict(wall=(0.52, 0.38, 0.28), floor=(0.40, 0.29, 0.20), ceil=(0.30, 0.21, 0.15), wood=(0.28, 0.18, 0.11),
                                                    part=(0.6, 0.45, 0.32)),
        cams=[((0.0, 0.45, 1.65), (0.0, 9.0, 1.2), 16), ((-4.6, 10.2, 1.7), (1.5, 2.0, 0.6), 16), ((3.8, 1.0, 1.7), (-1.5, 7.5, 0.8), 18)],
        video=((0.0, 0.5, 1.65), (-1.2, 4.0, 1.75), (0.0, 9.0, 1.2), (2.5, 9.0, 1.0), 16))
