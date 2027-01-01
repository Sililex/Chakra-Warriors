"""İç mekân: Hokage makam odası — OYUNUN MEVCUT ÖLÇÜSÜ: interiors.gd _hokage_office R 10 (20 x 20), H 6; ön yarı dikdörtgen (d 0..10),
arka yarı yarım daire (merkez (0,10), r 10, 14 dilim), |açı| < 1,25 rad dilimlerde 1,6 m bej duvar + üstte neredeyse kesintisiz cam
bandı (oyunda kule manzarası açıkken gerçek açıklık) + 0,6 m koyu saçak bandı, dilim kenarlarında ince sütun. CW03 "leader" planı
40 x 32 iki kat (yönetim binası) — bu oda onun "Makam" bölümü değil, oyunun mevcut makam odası korundu (fark rapora).
Oyundaki noktalar: masa (0, 15,8) (oyunda 5,6 x 1,6 ağır masa) -> CW03 'office' (1,9 x 0,8) aynı noktada, makam koltuğu (0, 17,6)
-> 'chair'; yan duvar parşömen dolapları (±9,5 , 4,5) -> 'scroll' x2 her yanda; yasak parşömen sandığı (8,6 , 8,6) -> 'chest' +
kırmızı örtü ve 禁; katip bankosu (5, 2,2) -> 'counter'; giriş duvarı iç yüzünde 4 eski Hokage portresi (x -6 / -2 / 2 / 6, y 3,6);
kâğıt fenerler (-4, 6) (4, 6) (0, 14). Ek CW03 kitleri: 'map' (görev haritası, sol duvar), 'plant' x2. Mobilya modellenmedi.
Yaşam: masada evrak yığınları + çay takımı + mühür, ön duvarda takvim, kapı yanında şemsiyelik, makamın arkasında 火 kakemono yerine
cam bant olduğundan sancak sütunda.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _cw03 as C
import _life as Lf
from _cw03 import I, K, A

NAME = "int_hokage_office"
R, H = 10.0, 6.0
W, D = 2 * R, 2 * R
I.reset()
C.REPORT["imported"].clear(); C.REPORT["placeholder"].clear(); C._imported.clear()
root = K.root(NAME)
mv = I.Mover(root, NAME)
tan = K.mat("M_tan_wall", (0.82, 0.72, 0.56)); tan_d = K.mat("M_tan_dark", (0.62, 0.54, 0.42)); tan_c = K.mat("M_tan_col", (0.74, 0.65, 0.50))
cream = K.mat("M_plaster", (0.92, 0.86, 0.74)); floor = K.mat("M_wood_floor", (0.55, 0.40, 0.26)); floor2 = K.mat("M_wood_floor_b", (0.51, 0.37, 0.24))
wood = K.mat("M_wood_dark", (0.42, 0.24, 0.14)); red = K.mat("M_konoha_red", (0.72, 0.16, 0.13))
out = K.mat("M_outside_glow", (0.82, 0.90, 0.98), emit=(0.82, 0.90, 0.98)); ceil = K.mat("M_ceiling", (0.62, 0.50, 0.36))
T = 0.3
# döşeme: ön dikdörtgen + arka yarım disk
K.box(root, "floor_front", (0, R / 2, -0.1), (W + 0.4, R, 0.2), floor, col=True)
K.cyl(root, "floor_back", (0, R, -0.1), R + 0.2, 0.2, floor, segs=28, col=True)
for i in range(40):
    K.box(root, "board_%d" % i, (-R + (i + 0.5) * W / 40, R / 2, 0.004), (W / 40 - 0.012, R, 0.008), floor2 if i % 2 else floor)
# giriş duvarı (kapı 1,8 x 2,4) + lambri + yan duvarlar (d 0..10) + yan lambri
dw, dh = 1.8, 2.4
for s in (-1, 1):
    I.HIDE_TOP.append(K.box(root, "wF_%d" % s, (s * (dw / 2 + (R - dw / 2) / 2), -T / 2, H / 2), (R - dw / 2, T, H), cream, col=True))
    K.box(root, "wainF_%d" % s, (s * ((W - 0.1) * 0.25 + 0.5), 0.03, 0.65), ((W - 0.1) * 0.5 - 1.0, 0.05, 1.3), tan)
    K.box(root, "wS_%d" % s, (s * (R + T / 2), R / 2, H / 2), (T, R, H), cream, col=True)
    K.box(root, "wainS_%d" % s, (s * (R - 0.025), R / 2, 0.65), (0.05, R, 1.3), tan)
I.HIDE_TOP.append(K.box(root, "wF_top", (0, -T / 2, (H + dh) / 2), (dw, T, H - dh), cream, col=True))
for s in (-1, 1):
    I.HIDE_TOP.append(K.box(root, "door_post_%d" % s, (s * (dw / 2 + 0.05), 0.0, dh / 2), (0.1, 0.34, dh), wood))
I.HIDE_TOP.append(K.box(root, "door_head", (0, 0.0, dh + 0.05), (dw + 0.2, 0.34, 0.1), wood))
I.HIDE_TOP.append(K.box(root, "door_outside", (0, -0.6, dh / 2), (dw + 0.6, 0.02, dh + 0.3), K.mat("M_hall_glow", (0.95, 0.90, 0.80), emit=(0.95, 0.90, 0.80))))
I.colonly(root, "door_gap", (0, -0.1, dh / 2), (dw, 0.2, dh))
# yarım daire arka duvar: 14 dilim; ortadaki dilimlerde cam bandı (gerçek açıklık + dışta gök / köy ışığı)
NS = 14
for i in range(NS):
    a = -math.pi / 2 + (i + 0.5) * math.pi / NS
    x, d = math.sin(a) * (R + T / 2), R + math.cos(a) * (R + T / 2)
    w = 2 * (R + T) * math.sin(math.pi / NS / 2) + 0.02
    g = I.group(root, "seg_%d" % i, (x, d, 0), -math.degrees(a))
    win = abs(a) < 1.25
    K.box(g, "seg_%d_lo" % i, (0, 0, 0.8), (w, T, 1.6), tan, col=True)
    K.box(g, "seg_%d_hi" % i, (0, 0, H - 0.3), (w, T, 0.6), tan_d, col=True)
    if win:
        K.box(g, "seg_%d_sill" % i, (0, -0.08, 1.62), (w, T, 0.06), tan_d)
        K.box(g, "seg_%d_out" % i, (0, 0.9, (1.6 + H - 0.6) / 2), (w + 0.2, 0.02, H - 2.0), out)
        I.colonly(g, "seg_%d_glass" % i, (0, 0, (1.6 + H - 0.6) / 2), (w, T, H - 2.2))
    else:
        K.box(g, "seg_%d_mid" % i, (0, 0, (1.6 + H - 0.6) / 2), (w, T, H - 2.2), tan, col=True)
    ae = a + math.pi / NS / 2
    if i < NS - 1:
        gc = I.group(root, "col_%d" % i, (math.sin(ae) * (R - 0.1), R + math.cos(ae) * (R - 0.1), 0), -math.degrees(ae))
        K.box(gc, "col_%d_b" % i, (0, 0, H / 2), (0.3, 0.3, H), tan_c)
# tavan: ön dikdörtgen + arka yarım disk
I.HIDE_TOP.append(K.box(root, "ceil_front", (0, R / 2, H + 0.1), (W + 0.6, R, 0.2), ceil, col=True))
I.HIDE_TOP.append(K.cyl(root, "ceil_back", (0, R, H + 0.1), R + 0.3, 0.2, ceil, segs=28, col=True))
# makam halısı (masa çevresi; oyunda ağır masa 5,6 m — CW03 'office' 1,9 m kaldığı için masa alanı halıyla belirgin)
K.cyl(root, "rug", (0, 15.6, 0.006), 3.4, 0.012, K.mat("M_rug_red", (0.55, 0.16, 0.13), rough=1.0), segs=40)
K.cyl(root, "rug_in", (0, 15.6, 0.008), 3.1, 0.012, K.mat("M_rug_cream", (0.85, 0.78, 0.62), rough=1.0), segs=40)
K.cyl(root, "rug_core", (0, 15.6, 0.010), 2.9, 0.012, K.mat("M_rug_red", (0.55, 0.16, 0.13), rough=1.0), segs=40)
# mobilya (CW03 kitleri, oyunun noktalarında)
furn = [("office", 0.0, 15.8, 180), ("chair", 0.0, 17.0, 180), ("counter", 5.0, 2.2, 0), ("chest", 8.6, 8.6, 270),
        ("scroll", -9.5, 3.7, 90), ("scroll", -9.5, 5.4, 90), ("scroll", 9.5, 3.7, 270), ("scroll", 9.5, 5.4, 270),
        ("map", -9.8, 8.0, 90), ("plant", -9.3, 0.6, 0), ("plant", 9.3, 0.6, 0), ("plant", -6.5, 16.8, 0), ("plant", 6.5, 16.8, 0)]
dims = {}
import csv
with open(os.path.join(C.CW, "modeller.csv"), encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        dims[r["id"]] = (float(r["en"]), float(r["derinlik"]), float(r["yukseklik"]))
for k, (m, x, d, yon) in enumerate(furn):
    C.place_model(root, dict(model=m, x=x, d=d, y=0.0, yon=yon, en=dims[m][0], dep=dims[m][1], h=dims[m][2], kat=0, alan="M"), k)
# masa üstü: evrak yığınları, çay takımı, mühür; yasak sandık örtüsü + 禁
paper = [K.mat("M_doc_white", (0.85, 0.85, 0.82)), K.mat("M_doc_green", (0.55, 0.62, 0.50)), K.mat("M_doc_grey", (0.62, 0.62, 0.66))]
I.paper_stack(root, "docs_a", (-0.6, 15.8, 0.76), 5, (0.32, 0.24, 0.025), paper)
I.paper_stack(root, "docs_b", (0.55, 15.75, 0.76), 4, (0.32, 0.24, 0.025), paper, seed=8)
Lf.tea_set(root, "tea", 0.0, 15.65, 0.76, 180)
K.cyl(root, "stamp", (0.85, 15.95, 0.8), 0.025, 0.08, red, segs=8)
for st in ((-2.8, 14.6, 6), (2.9, 14.8, 5)):   # oyundaki yer evrak yığınları (masa yanı, zeminde, sandık üstünde değil)
    I.paper_stack(root, "floor_docs_%d" % int(st[0]), (st[0], st[1], 0.0), st[2], (0.6, 0.42, 0.11), paper, seed=int(st[2]))
K.box(root, "chest_cloth", (8.6, 8.6, 0.7), (0.7, 1.2, 0.02), red)
I.kanji(root, "chest_kin", "禁", (8.28, 8.6, 0.45), 0.3, K.mat("M_gold", (0.95, 0.85, 0.5)), rot=(math.pi / 2, 0, -math.pi / 2), depth=0.002)
# giriş duvarı iç yüzü: 4 eski Hokage portresi (yaldız çerçeve, tuval, yüz, şapka / saç, kırmızı isim kuşağı)
gold = K.mat("M_gilt", (0.66, 0.52, 0.26), rough=0.4, metal=0.5); skin = K.mat("M_portrait_skin", (0.86, 0.74, 0.60))
canv = [K.mat("M_canvas_%d" % i, c) for i, c in enumerate(((0.36, 0.30, 0.26), (0.30, 0.32, 0.36), (0.34, 0.28, 0.30), (0.32, 0.30, 0.34)))]
hat = [K.mat("M_hat_%d" % i, c) for i, c in enumerate(((0.85, 0.85, 0.82), (0.20, 0.15, 0.12), (0.75, 0.55, 0.25), (0.85, 0.85, 0.82)))]
for k, px in enumerate((-6.0, -2.0, 2.0, 6.0)):
    K.box(root, "por_%d_fr" % k, (px, 0.04, 3.6), (1.3, 0.08, 1.7), gold)
    K.box(root, "por_%d_cv" % k, (px, 0.085, 3.65), (1.08, 0.02, 1.36), canv[k])
    K.box(root, "por_%d_face" % k, (px, 0.1, 3.86), (0.4, 0.01, 0.5), skin)
    K.box(root, "por_%d_hat" % k, (px, 0.105, 4.15), (0.5, 0.01, 0.16), hat[k])
    K.box(root, "por_%d_band" % k, (px, 0.105, 3.1), (0.72, 0.01, 0.14), red)
# köy sancağı makamın yanındaki sütunda (asılı, dalgalanır), takvim (ön duvar), şemsiyelik
I.noren(root, mv, "banner", -3.0, 18.9, 4.9, 1, 0.9, 1.6, red, m_rod=wood, text=["火"], m_text=K.mat("M_cloth_white", (0.95, 0.95, 0.92)), text_size=0.5, amp=0.3)
A.pipe(root, "banner_pole", (-3.0, 18.9, 0.0), (-3.0, 18.9, 5.0), 0.03, wood, segs=8)
K.cyl(root, "banner_base", (-3.0, 18.9, 0.05), 0.25, 0.1, wood, segs=12)
I.colonly(root, "banner_pole", (-3.0, 18.9, 2.5), (0.3, 0.3, 5.0))
Lf.calendar(Lf.wall(root, "cal", "F", -3.8, W, D), "cal", z=1.7)
Lf.umbrella_stand(root, "umb", 1.4, 0.35)
# fenerler (tavandan kordonla)
m_paper = K.mat("M_paper_lamp_glow", (1.0, 0.90, 0.70), emit=(1.0, 0.82, 0.55)); m_cap = K.mat("M_lacquer_black", (0.08, 0.07, 0.07), rough=0.4)
m_cord = K.mat("M_rope", (0.30, 0.22, 0.15))
for i, (x, d) in enumerate(((-4.0, 6.0), (4.0, 6.0), (0.0, 14.0))):
    I.hang_lantern(root, mv, "lamp%d" % i, x, d, H, 1.1, 0.6, 0.28, m_paper, m_cap, m_cord, amp=1.5, phase=i * 1.3)
I.bevel_static(root, 0.01)
lights = [((0.0, 8.0, 4.8), 300, (1.0, 0.86, 0.62)), ((0.0, 15.0, 4.8), 250, (0.92, 0.96, 1.0)), ((-4.0, 6.0, 4.6), 80, (1.0, 0.85, 0.6)),
          ((4.0, 6.0, 4.6), 80, (1.0, 0.85, 0.6))]
I.finish_interior(root, NAME, W, D, H, mv, 240,
                  cams=[((0.0, 0.6, 1.7), (0.0, 16.0, 1.4), 16), ((8.0, 15.5, 1.8), (-3.0, 4.0, 1.4), 16), ((-8.5, 3.0, 2.0), (2.0, 15.0, 1.6), 16)],
                  video=((0.0, 0.6, 1.7), (0.0, 12.5, 1.7), (0.0, 16.5, 1.2), (6.0, 18.0, 2.5), 16), lights=lights, top_sets=((),), top_z=[0.3])
print("CW03_MODELS", NAME, "imported=%s" % sorted(set(C.REPORT["imported"])), "placeholder=%s" % sorted(set(C.REPORT["placeholder"])))
