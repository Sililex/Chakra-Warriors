"""Ramen tezgâhı (Ichiraku tipi) — oyunda İÇ ODA YOK: sokağa açık tezgâh (build_konoha.gd + konoha_b/ichiraku.gd, elle modellenmiş).
CW03 "ramen" planı 12 x 7 x 3,0 da "içeri ışınlanma yok, tezgâha göre yerel" der. Bu glb tezgâhın İÇ yarısı (tezgâh, mutfak, saçak altı):
YEREL ÇERÇEVE: d = 4 - v (ichiraku.gd'de v sokağa doğru). Eşik (0,0) = oyunun etkileşim noktası (x, n + dn*4).
Oyundaki noktalar korunur: 4 tabure x -3 / -1 / 1 / 3, d 1,8 (v 2,2), oturma 0,48, yüz tezgâha (+d); usta (0, 4,3) (v -0,3);
tezgâh üst levha d 2,0..3,15; arka (mutfak) duvar d 5,2; direkler x ±4,55 (d 1,7 / 4,9); tavan 3,72; noren çıtası d 1,55 y 3,55.
CW03 kitleri: iki 'ramen' tezgâh modülü yan yana (4,8 m + 4,8 m = oyundaki 9 m tezgâh; CW03'te tek modül 4 tabure 1,14 aralıklı,
oyunda 2,0 aralık -> oyunun tabure noktaları korundu), 4 'stool', mutfak tarafında 2 'kitchen' (evye / tezgâh).
Sabit ayrıntı (mantık): üç et suyu kazanı ocağın ÜSTÜNDE (ocak gövdesinde kor parıltısı, nabız atar), üstünde davlumbaz ve
tavandan çıkan baca; kase rafı, çubuk kutuları ve baharat (tezgâhta), arka duvarda menü şeritleri, sol direkte kırmızı chōchin (sallanır),
önde ラーメン一楽 noren (dalgalanır). Ön taraf açık (sokak); yan duvarlar yarım boy tahta + üstü sıva.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _cw03 as C
import _life as Lf
from _cw03 import I, K, A

NAME = "int_ramen"
W, D, H = 9.4, 5.4, 3.72
XL, XR = -4.7, 4.7

I.reset()
C.REPORT["imported"].clear(); C.REPORT["placeholder"].clear(); C._imported.clear()
root = K.root(NAME)
mv = I.Mover(root, NAME)
wall = K.mat("M_plaster", (0.88, 0.82, 0.70)); wood = K.mat("M_wood_dark", (0.42, 0.29, 0.18)); dark = K.mat("M_wood_black", (0.26, 0.18, 0.12))
board = K.mat("M_wood_board", (0.55, 0.42, 0.28)); ground = K.mat("M_ground_earth", (0.56, 0.50, 0.42), rough=1.0)
steel = K.mat("M_steel", (0.72, 0.73, 0.74), rough=0.3, metal=0.8); broth = K.mat("M_broth", (0.78, 0.60, 0.35), rough=0.2)
ember = K.mat("M_ember_glow", (1.0, 0.42, 0.12), emit=(1.0, 0.38, 0.08)); iron = K.mat("M_metal_dark", (0.20, 0.20, 0.22), rough=0.5, metal=0.6)
red = K.mat("M_lacquer_red", (0.75, 0.18, 0.14)); white = K.mat("M_ceramic_white", (0.93, 0.92, 0.88), rough=0.35)
navy = K.mat("M_cloth_navy_ramen", (0.14, 0.20, 0.32), rough=0.95); yellow = K.mat("M_text_yellow", (0.98, 0.90, 0.45))
out = K.mat("M_outside_glow", (0.92, 0.94, 0.90), emit=(0.92, 0.94, 0.90))
# zemin (sıkıştırılmış toprak / taş), arka mutfak duvarı, yan duvarlar (alt yarı dikey tahta), tavan
K.box(root, "ground", (0, 1.8, -0.1), (11.2, 9.0, 0.2), ground, col=True)
K.box(root, "back_wall", (0, D + 0.1, H / 2), (W + 0.4, 0.2, H), wall, col=True)
for k in range(7):
    K.box(root, "back_joint_%d" % k, (-4.2 + k * 1.4, D - 0.01, H / 2), (0.08, 0.04, H), wood)
for s in (-1, 1):
    x = s * (W / 2 + 0.1)
    K.box(root, "side_%d" % s, (x, (1.7 + D) / 2, H / 2), (0.2, D - 1.7, H), wall, col=True)
    for k in range(int((D - 1.7) / 0.22)):
        K.box(root, "side_plank_%d_%d" % (s, k), (x - s * 0.11, 1.8 + k * 0.22, 0.6), (0.02, 0.2, 1.2), board)
    for d in (1.7, 4.9):
        K.box(root, "post_%d_%d" % (s, int(d * 10)), (s * 4.55, d, H / 2), (0.3, 0.3, H), dark, col=True)
I.HIDE_TOP.append(K.box(root, "ceiling", (0, (1.4 + D) / 2, H - 0.12), (W + 0.4, D - 1.4 + 0.2, 0.25), K.mat("M_wood_ceiling", (0.36, 0.25, 0.16))))
I.HIDE_TOP.append(K.box(root, "noren_beam", (0, 1.55, 3.55), (9.6, 0.12, 0.3), dark))
# arkada sokak ışığı yok; mutfak duvarında küçük pencere (dışı aydınlık)
K.box(root, "kwin_frame", (2.6, D - 0.02, 2.3), (1.0, 0.05, 0.7), wood)
K.box(root, "kwin_glow", (2.6, D - 0.05, 2.3), (0.86, 0.01, 0.56), out)
# tezgâh: iki 'ramen' modülü (yon 0: servis yüzü +d, müşteri -d) — oyunun tezgâhı 9 m, tabure d 1,8
for k, x in enumerate((-2.4, 2.4)):
    C.place_model(root, dict(model="ramen", x=x, d=2.6, y=0.0, yon=0, en=4.8, dep=0.66, h=1.0, kat=0, alan="0A"), k)
for i in range(4):
    C.place_model(root, dict(model="stool", x=-3.0 + i * 2.0, d=1.8, y=0.0, yon=0, en=0.48, dep=0.48, h=0.48, kat=0, alan="0A"), 10 + i)
# tezgâh üstü: çubuk kutuları + baharat (oyundaki yerlerde) + peçete
for k in range(4):
    cx = -2.0 + k * 2.0 - 1.0 + 1.0
    K.cyl(root, "chop_box_%d" % k, (cx, 2.75, 1.08), 0.06, 0.14, steel, segs=8)
    for q in range(5):
        K.box(root, "chop_%d_%d" % (k, q), (cx - 0.03 + q * 0.015, 2.75, 1.2), (0.01, 0.01, 0.2), K.mat("M_bamboo", (0.86, 0.72, 0.5)))
    A.lathe(root, "spice_%d" % k, [(0, 1.0), (0.035, 1.0), (0.035, 1.09), (0.02, 1.11), (0, 1.11)], red, segs=8, center=(cx + 0.18, 2.75, 0))
# mutfak: ocak gövdesi (kor parıltılı ağız) + 3 kazan üstünde + davlumbaz + baca
SX0, SD = -3.0, 4.85
K.box(root, "stove", (SX0 + 1.3, SD, 0.45), (3.9, 0.7, 0.9), K.mat("M_stove_brick", (0.45, 0.32, 0.26)), col=True)
K.box(root, "stove_top", (SX0 + 1.3, SD, 0.91), (4.0, 0.76, 0.04), iron)
em = []
for k in range(3):
    px = SX0 + k * 1.3
    K.box(root, "stove_mouth_%d" % k, (px, SD - 0.36, 0.35), (0.34, 0.02, 0.22), iron)
    em += [K.box(root, "stove_ember_%d_%d" % (k, j), (px - 0.1 + j * 0.1, SD - 0.37, 0.3 + (j % 2) * 0.05), (0.08, 0.01, 0.06), ember) for j in range(3)]
    A.lathe(root, "pot_%d" % k, [(0, 0.93), (0.31, 0.93), (0.31, 1.45), (0.33, 1.48), (0.29, 1.48), (0.29, 0.97), (0, 0.97)], steel, segs=16, center=(px, SD, 0))
    K.cyl(root, "broth_%d" % k, (px, SD, 1.4), 0.29, 0.02, broth, segs=16)
    for s in (-1, 1):
        K.box(root, "pot_h_%d_%d" % (k, s), (px + s * 0.34, SD, 1.38), (0.06, 0.04, 0.03), iron)
eo = A.merge(root, "stove_embers", em)
mv.rigid("ember_b", (SX0 + 1.3, SD - 0.37, 0.3), (SX0 + 1.3, SD - 0.37, 0.45), [eo],
         lambda ph: {'rot': (0, 0, 0), 'scl': (1 + 0.05 * math.sin(2 * ph), 1.0, 1 + 0.25 * math.sin(3 * ph + 0.4))})
I.colonly(root, "pots", (SX0 + 1.3, SD, 1.2), (3.9, 0.7, 0.6))
hood = K.mat("M_hood_steel", (0.55, 0.55, 0.56), rough=0.4, metal=0.6)
K.box(root, "hood", (SX0 + 1.3, SD + 0.05, 2.55), (4.0, 0.8, 0.08), hood)
for s in (-1, 1):
    K.box(root, "hood_side_%d" % s, (SX0 + 1.3 + s * 2.0, SD + 0.05, 2.35), (0.04, 0.8, 0.4), hood)
K.box(root, "hood_front", (SX0 + 1.3, SD - 0.35, 2.35), (4.0, 0.04, 0.4), hood)
K.box(root, "flue", (SX0 + 1.3, SD + 0.2, (2.6 + H) / 2), (0.35, 0.35, H - 2.6), hood)
# mutfak sağ: 'kitchen' modülü (evye) + kase rafı (duvara çivili konsollu iki raf)
C.place_model(root, dict(model="kitchen", x=2.6, d=4.95, y=0.0, yon=180, en=1.9, dep=0.62, h=0.92, kat=0, alan="0B"), 20)
for r in range(2):
    K.box(root, "bowl_shelf_%d" % r, (2.6, D - 0.15, 1.75 + r * 0.45), (2.4, 0.3, 0.04), wood)
    for s in (-1, 1):
        K.box(root, "bowl_brk_%d_%d" % (r, s), (2.6 + s * 1.1, D - 0.1, 1.68 + r * 0.45), (0.04, 0.2, 0.12), wood)
    for k in range(6):
        A.lathe(root, "bowl_%d_%d" % (r, k), [(0, 1.77 + r * 0.45), (0.06, 1.77 + r * 0.45), (0.1, 1.86 + r * 0.45), (0, 1.86 + r * 0.45)],
                red if (k + r) % 2 == 0 else white, segs=10, center=(1.6 + k * 0.4, D - 0.15, 0))
# arka duvar menü şeritleri (gerçek 3B yazı)
for k, t in enumerate(("味噌", "塩", "豚骨", "醤油", "替玉")):
    x = -3.4 + k * 0.45
    K.box(root, "menu_%d" % k, (x, D - 0.03, 2.95), (0.36, 0.03, 0.7), K.mat("M_wood_light", (0.80, 0.68, 0.48)))
    I.kanji(root, "menu_t%d" % k, "\n".join(t), (x, D - 0.05, 2.95), 0.15, K.mat("M_ink", (0.08, 0.08, 0.10)), depth=0.002)
Lf.calendar(Lf.wall(root, "cal", "B", 4.1, W, D), "cal", z=2.0)
# önde noren: 6 lacivert perde ラーメン一楽 (sokaktan soldan sağa okunur), dalgalanır
I.noren(root, mv, "noren", 0.0, 1.5, 3.42, 6, 1.42, 1.0, navy, m_rod=dark, gap=0.04, text=["ラ", "ー", "メ", "ン", "一", "楽"], m_text=yellow,
        text_size=0.55, amp=0.6)
# sol direkte kırmızı chōchin (direğe çakılı kol + kanca, sallanır)
K.box(root, "lan_arm", (-4.55 - 0.3, 1.7, 3.1), (0.6, 0.05, 0.05), dark)
I.hang_lantern(root, mv, "chochin", -4.95, 1.7, 3.08, 0.18, 0.7, 0.33, K.mat("M_chochin_red", (0.85, 0.20, 0.12), emit=(0.9, 0.3, 0.15)),
               K.mat("M_lacquer_black", (0.08, 0.07, 0.07), rough=0.4), K.mat("M_rope", (0.30, 0.22, 0.15)), amp=2.0)
# iki gaz tüpü (ガス) yan duvar önünde
for k in range(2):
    A.lathe(root, "gas_%d" % k, [(0, 0), (0.16, 0), (0.17, 0.8), (0.1, 0.92), (0.05, 0.95), (0, 0.95)], K.mat("M_gas_grey", (0.62, 0.64, 0.66), rough=0.4),
            segs=12, center=(4.1 - k * 0.38, 4.6, 0))
I.colonly(root, "gas", (3.9, 4.6, 0.47), (0.8, 0.4, 0.95))
I.bevel_static(root, 0.01)
lights = [((0.0, 3.2, 3.3), 120, (1.0, 0.85, 0.62)), ((-1.7, 4.4, 2.4), 60, (1.0, 0.7, 0.45))]
I.finish_interior(root, NAME, W, D, H, mv, 240,
                  cams=[((0.0, -1.6, 1.6), (0.0, 4.5, 1.2), 16), ((3.0, 1.2, 1.3), (-2.5, 4.6, 1.2), 16), ((-2.6, 4.2, 1.7), (2.5, 1.0, 0.9), 18)],
                  video=((-3.0, -1.8, 1.6), (3.0, -1.0, 1.6), (0.0, 4.5, 1.2), (0.0, 3.0, 1.0), 16), lights=lights, top_sets=((),), top_z=[0.3])
print("CW03_MODELS", NAME, "imported=%s" % sorted(set(C.REPORT["imported"])), "placeholder=%s" % sorted(set(C.REPORT["placeholder"])))
