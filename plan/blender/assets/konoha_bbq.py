"""Konoha yakiniku köşe restoranı (20 x 15 x 9 m). Tarif (plan): çatıda iki kısa baca, kiremit renkli lambri.
KAYNAK: refs/konoha_kat/shop_Yakiniku_Q.png (gündüz: turuncu kiremit, ampul dizili dikey tabela, ahşap kapı + korkuluk),
refs/konoha_kat/shop_Yakiniku_Q2.png (gece cephe: çatı eteğine oturan, kenarı ampullü büyük yatay tabela; ışıklı dikey
çıtalı giriş kapısı; kapının iki yanında çerçeveli yazı levhaları; küçük kare pencereler).
Mantık: bacalar ön pencerelerden görünen ızgaralı masaların tam üstünde (masa ızgarası → davlumbaz borusu → tavan →
çatı bacası); kapı ışıklı, eşikli; tabelalar direk / konsolla taşınır; kırmızı fenerler kancada, içleri ışıklı.
Orijin = kapı önü zemin ortası, giriş -Y.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import asset_kit as K
import konoha_shop_parts as P
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import duz_cati

K.reset()
NAME = "konoha_bbq"
root = K.root(NAME)
m_wall = K.mat("M_plaster", (0.88, 0.82, 0.70))
m_clad = K.mat("M_wood_clad_terracotta", (0.72, 0.38, 0.24))
m_clad_d = K.mat("M_wood_clad_terracotta_dark", (0.55, 0.27, 0.17))
m_wood = K.mat("M_wood", (0.52, 0.36, 0.22))
m_wood_d = K.mat("M_wood_dark", (0.28, 0.19, 0.12))
m_dark = K.mat("M_interior_dark", (0.09, 0.08, 0.08))
m_tile = K.mat("M_roof_tile_orange", (0.86, 0.45, 0.20))
m_tile_r = K.mat("M_roof_tile_orange_dark", (0.70, 0.33, 0.15))
m_ridge = K.mat("M_roof_ridge_dark", (0.35, 0.22, 0.16))
m_soffit = K.mat("M_wood_soffit", (0.42, 0.30, 0.21))
m_stone = K.mat("M_stone_dark", (0.36, 0.34, 0.34))
m_sign = K.mat("M_sign_gold", (0.92, 0.76, 0.32))
m_ink = K.mat("M_ink", (0.18, 0.08, 0.06))
m_q = K.mat("M_ink_magenta", (0.70, 0.18, 0.32))
m_bulb = K.mat("M_bulb_glow", (1.0, 0.92, 0.6), emit=(1.0, 0.85, 0.45))
m_door_glow = K.mat("M_door_panel_glow", (0.98, 0.95, 0.88), emit=(1.0, 0.92, 0.8))
m_metal = K.mat("M_metal_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6)
m_steel = K.mat("M_metal_steel", (0.62, 0.64, 0.68), rough=0.35, metal=0.8)
m_ember = K.mat("M_ember_glow", (0.9, 0.35, 0.1), emit=(1.0, 0.42, 0.12))
m_lantern = K.mat("M_paper_lantern_red_glow", (0.85, 0.22, 0.16), emit=(0.9, 0.25, 0.12))
m_lamp = K.mat("M_lamp_warm_glow", (1.0, 0.86, 0.6), emit=(1.0, 0.8, 0.5))
m_floor = K.mat("M_floor_wood", (0.45, 0.32, 0.22))

X0, X1, Y0, Y1 = -9.2, 9.2, 0.0, 13.6
H = 4.6
DX = 1.1
WINS = [(-7.6, -2.6), (2.6, 7.6)]
WZ = (0.9, 2.6)
CORE_IN = 2.3

P.body(root, "body", X0, X1, Y0, Y1, H, m_clad, m_dark,
       front=[(-DX, DX, 0, 2.5)] + [(a, b, WZ[0], WZ[1]) for a, b in WINS],
       right=[(2.0, 3.2, 1.5, 2.5), (5.0, 6.2, 1.5, 2.5), (8.0, 9.2, 1.5, 2.5)],
       left=[(3.0, 4.2, 1.5, 2.5), (7.0, 8.2, 1.5, 2.5)], core_in=CORE_IN)
duz_cati.kur(root, "roof", -10.00, 10.00, (Y0 + Y1) / 2 - 7.50, (Y0 + Y1) / 2 + 7.50, H, m_tile, m_tile_r, m_wall, tohum=13, esya=("depo", "kulube", "klima"))   # düz, yürünür çatı (sivri çatı yalnız önemli binada)

mb = P.MB()   # 0 ahşap 1 koyu ahşap 2 koyu iç 3 lambri koyu 4 taş 5 metal 6 çelik 7 kor 8 kapı ışığı 9 lamba 10 zemin
# lambri: yatay kiremit renkli tahtalar (her 0,25 m bir gölge çıtası) — ön / yan / arka
def slat_run(axis, fixed, a0, a1, z, holes):
    """Yatay lambri gölge çıtası; açıklıkları (a_lo, a_hi, z_lo, z_hi) atlar."""
    cuts = [(lo, hi) for lo, hi, zl, zh in holes if zl - 0.05 <= z <= zh + 0.05]
    segs, a = [], a0
    for lo, hi in sorted(cuts):
        if lo - 0.15 > a:
            segs.append((a, lo - 0.15))
        a = max(a, hi + 0.15)
    if a < a1:
        segs.append((a, a1))
    for u0, u1 in segs:
        if axis == 'X':
            mb.box(((u0 + u1) / 2, fixed, z), (u1 - u0, 0.03, 0.035), 3)
        else:
            mb.box((fixed, (u0 + u1) / 2, z), (0.03, u1 - u0, 0.035), 3)
FH = [(-DX, DX, 0, 2.5)] + [(a, b, WZ[0], WZ[1]) for a, b in WINS]
RH = [(2.0, 3.2, 1.5, 2.5), (5.0, 6.2, 1.5, 2.5), (8.0, 9.2, 1.5, 2.5)]
LH = [(3.0, 4.2, 1.5, 2.5), (7.0, 8.2, 1.5, 2.5)]
z = 0.75
while z < H - 0.2:
    slat_run('X', Y0 - 0.015, X0, X1, z, FH)
    slat_run('X', Y1 + 0.015, X0, X1, z, [])
    slat_run('Y', X0 - 0.015, Y0, Y1, z, LH)
    slat_run('Y', X1 + 0.015, Y0, Y1, z, RH)
    z += 0.25
# taş etek + köşe dikmeleri + saçak altı kuşak
mb.box((0, Y1 + 0.06, 0.3), (X1 - X0 + 0.12, 0.12, 0.6), 4)
for sx in (-1, 1):   # ön etek kapıda kesilir
    mb.box((sx * (DX + 0.12 + X1 + 0.06) / 2, Y0 - 0.06, 0.3), (X1 + 0.06 - DX - 0.12, 0.12, 0.6), 4)
for x in (X0 - 0.06, X1 + 0.06):
    mb.box((x, (Y0 + Y1) / 2, 0.3), (0.12, Y1 - Y0 + 0.12, 0.6), 4)
for x in (X0, X1):
    for y in (Y0, Y1):
        mb.box((x, y, H / 2), (0.3, 0.3, H), 1)
mb.box((0, Y0 - 0.07, H - 0.12), (X1 - X0 + 0.2, 0.14, 0.24), 1)
# giriş: pervaz + eşik + ışıklı dikey çıtalı sürgü kapı (kaynaktaki gece kapısı)
P.opening_frame(mb, 'X', Y0, -DX, DX, 0, 2.5, 1, 2, depth=0.85, sill=False)
mb.box((0, Y0 - 0.25, 0.07), (2 * DX + 0.5, 0.5, 0.14), 4)
mb.box((0, Y0 + 0.16, 1.25), (2 * DX, 0.03, 2.48), 8)            # ışıklı kâğıt / cam yüz
for k in range(11):
    x = -DX + 2 * DX * k / 10
    mb.box((x, Y0 + 0.12, 1.25), (0.06, 0.05, 2.48), 1)
mb.box((0, Y0 + 0.12, 2.0), (2 * DX, 0.05, 0.05), 1)
# vitrin pencereleri: arkasında ızgaralı masalar (bacaların altı) — masa, gömme ızgara (kor), davlumbaz + boru tavana
for a, b in WINS:
    P.opening_frame(mb, 'X', Y0, a, b, WZ[0], WZ[1], 1, 2, depth=CORE_IN - 0.05)
    for k in range(1, 5):
        mb.box((a + (b - a) * k / 5, Y0 + 0.03, (WZ[0] + WZ[1]) / 2), (0.05, 0.05, WZ[1] - WZ[0]), 1)
    mb.box(((a + b) / 2, (Y0 + 0.22 + CORE_IN) / 2, 0.02), (b - a + 0.6, CORE_IN - 0.22, 0.04), 10)       # iç zemin
    mb.box(((a + b) / 2, (Y0 + 0.22 + CORE_IN) / 2, H - 0.25), (b - a + 0.6, CORE_IN - 0.22, 0.06), 1)   # iç tavan
    for k, tx in enumerate((a + 1.25, b - 1.25)):
        ty = 1.25
        mb.box((tx, ty, 0.36), (1.5, 0.9, 0.06), 0)                 # masa tablası (h 0,72 → yarı)
        mb.box((tx, ty, 0.68), (1.6, 1.0, 0.06), 0)
        mb.box((tx, ty, 0.33), (0.3, 0.3, 0.66), 1)
        mb.tube((tx, ty, 0.62), (tx, ty, 0.73), 0.26, 5, segs=14)   # gömme ızgara çanağı
        mb.tube((tx, ty, 0.72), (tx, ty, 0.735), 0.22, 7, segs=14)  # kor
        for g in range(-3, 4):                                       # ızgara telleri
            mb.box((tx + g * 0.06, ty, 0.745), (0.012, 0.44, 0.012), 6)
        mb.tube((tx, ty, 1.6), (tx, ty, 1.95), 0.28, 6, segs=14, r2=0.09)   # davlumbaz
        mb.tube((tx, ty, 1.95), (tx, ty, H - 0.25), 0.09, 6, segs=10)     # egzoz borusu → tavan → baca
        for sx in (-0.95, 0.95):                                     # oturma minderli tabure
            mb.box((tx + sx, ty, 0.22), (0.35, 0.35, 0.44), 0)
        mb.ball((tx, ty - 0.4, H - 0.55), 0.14, (1, 1, 0.8), 9, segs=10, rings=6)   # tavan lambası
        mb.tube((tx, ty - 0.4, H - 0.45), (tx, ty - 0.4, H - 0.25), 0.01, 5, segs=4)
# yan pencereler (küçük kare, kaynaktaki gibi)
for x, s, spans in ((X1, 1, [(2.0, 3.2), (5.0, 6.2), (8.0, 9.2)]), (X0, -1, [(3.0, 4.2), (7.0, 8.2)])):
    for ya, yb in spans:
        P.opening_frame(mb, 'Y', x, ya, yb, 1.5, 2.5, 1, 2, depth=0.3, face=s)
        mb.box((x + s * 0.02, (ya + yb) / 2, 2.0), (0.04, yb - ya, 0.04), 1)
        mb.box((x + s * 0.02, (ya + yb) / 2, 2.0), (0.04, 0.04, 1.0), 1)
# kapının iki yanında çerçeveli yazı levhaları (pencerelerin üstünde)
mb.obj(root, "details", [m_wood, m_wood_d, m_dark, m_clad_d, m_stone, m_metal, m_steel, m_ember, m_door_glow, m_lamp, m_floor])

sg = P.MB()   # 0 tabla 1 çerçeve 2 yazı 3 ampul 4 metal 5 Q harfi
for cx in (-5.1, 5.1):
    P.sign(sg, (cx, Y0 - 0.06, 3.45), 3.0, 0.85, 0, 1, 2, 4, face='-Y', seed=int(cx * 10) + 200)
P.sign(sg, (0, Y0 - 0.12, 3.25), 2.6, 0.75, 0, 1, 2, 3, face='-Y', seed=300)    # kapı üstü (yakiniku + Q)
# çatı eteğine oturan büyük tabela: iki direk saçaktan yükselir, kenarları ampullü
BW, BH, BZ, BY = 6.2, 1.7, 6.3, -0.2
for sx in (-2.4, 2.4):
    sg.box((sx, BY + 0.2, (H + 0.2 + BZ - BH / 2) / 2), (0.16, 0.16, BZ - BH / 2 - H - 0.2), 4)
    sg.box((sx, BY + 1.0, 5.6), (0.1, 1.8, 0.1), 4, rot=(0.55, 0, 0))   # arka payanda (çatıya)
sg.box((0, BY, BZ), (BW, 0.14, BH), 0)
for s in (-1, 1):
    sg.box((0, BY - 0.02, BZ + s * BH / 2), (BW + 0.12, 0.18, 0.1), 1)
    sg.box((s * BW / 2, BY - 0.02, BZ), (0.1, 0.18, BH + 0.12), 1)
P.glyphs(sg, (-0.9, BY - 0.07, BZ), 1.15, 2, 2, 'X', False, '-Y', seed=310, depth=0.04)
# "Q" halkası (kaynaktaki büyük kuyruklu harf, kabartma)
for k in range(20):
    a0 = 2 * math.pi * k / 20; a1 = 2 * math.pi * (k + 1) / 20
    sg.tube((1.9 + 0.5 * math.cos(a0), BY - 0.1, BZ + 0.55 * math.sin(a0)), (1.9 + 0.5 * math.cos(a1), BY - 0.1, BZ + 0.55 * math.sin(a1)), 0.07, 5, segs=6)
sg.tube((2.1, BY - 0.1, BZ - 0.25), (2.55, BY - 0.1, BZ - 0.7), 0.07, 5, segs=6)
for k in range(26):   # kenar ampulleri
    t = k / 26
    per = 2 * (BW + BH)
    d = t * per
    if d < BW:
        p = (-BW / 2 + d, BZ + BH / 2 + 0.08)
    elif d < BW + BH:
        p = (BW / 2 + 0.08, BZ + BH / 2 - (d - BW))
    elif d < 2 * BW + BH:
        p = (BW / 2 - (d - BW - BH), BZ - BH / 2 - 0.08)
    else:
        p = (-BW / 2 - 0.08, BZ - BH / 2 + (d - 2 * BW - BH))
    sg.ball((p[0], BY - 0.1, p[1]), 0.06, (1, 1, 1), 3, segs=6, rings=4)
# köşe (ön sağ) dikey ampullü tabela: iki konsolla duvara bağlı, yola dik
VX, VY, VZ, VH = X1 + 0.75, Y0 + 0.6, 3.1, 2.6
for z in (VZ - VH / 2 + 0.3, VZ + VH / 2 - 0.3):
    sg.box(((X1 + VX) / 2, VY, z), (0.75, 0.1, 0.1), 4)
sg.box((VX, VY, VZ), (0.14, 0.7, VH), 0)
for s in (-1, 1):
    sg.box((VX, VY + s * 0.38, VZ), (0.18, 0.08, VH + 0.1), 1)
    for k in range(9):
        sg.ball((VX + 0.0, VY + s * 0.45, VZ - VH / 2 + 0.15 + k * (VH - 0.3) / 8), 0.05, (1, 1, 1), 3, segs=6, rings=4)
for side in ('-X', '+X'):
    s = -1 if side == '-X' else 1
    P.glyphs(sg, (VX + s * 0.07, VY, VZ), 0.55, 3, 2, 'Y', True, side, seed=320, depth=0.03)
sg.obj(root, "signs", [m_sign, m_wood_d, m_ink, m_bulb, m_metal, m_q])
K.box(root, "bigsign_c", (0, BY, BZ), (BW, 0.3, BH), m_sign).name = "bigsign-colonly"

# iki kısa baca (masaların tam üstünde, x = ±(5,1 ± 1,25) ortası → x = ±5,1), kapaklı, içi koyu
ch = P.MB()
for cx in (-5.1, 5.1):
    cy = 1.2
    zb = 5.2
    ch.box((cx, cy + 0.2, zb + 1.2), (0.9, 0.9, 2.4), 0)          # sıvalı baca gövdesi (çatı içinden)
    ch.box((cx, cy + 0.2, zb + 2.45), (1.05, 1.05, 0.12), 1)
    ch.box((cx, cy + 0.2, zb + 2.5), (0.6, 0.6, 0.1), 2)             # koyu ağız
    for s in (-1, 1):                                               # kapak direkleri + şapka
        ch.box((cx + s * 0.4, cy + 0.2, zb + 2.75), (0.08, 0.08, 0.5), 1)
    ch.box((cx, cy + 0.2, zb + 3.05), (1.3, 1.3, 0.1), 3, rot=(0, 0, 0))
ch.obj(root, "chimneys", [m_wall, m_wood_d, m_dark, m_tile_r], col=True)

# kırmızı kâğıt fenerler (kapı iki yanında, saçak kirişine kancalı, içi ışıklı) — sallanır
hk = P.MB()
for i, lx in enumerate((-DX - 0.6, DX + 0.6)):
    hk.box((lx, Y0 - 0.3, 3.0), (0.06, 0.6, 0.06), 0)
    P.hanging_lantern(root, "lantern_%d" % i, (lx, Y0 - 0.55, 2.35), 0.26, 0.62, [m_lantern, m_wood_d, m_ink], hang=0.3,
                      seed=11 + i, phase=i * 1.9)
hk.box((-DX - 0.6, Y0 - 0.55, 3.0), (0.06, 0.06, 0.06), 0)
hk.box((DX + 0.6, Y0 - 0.55, 3.0), (0.06, 0.06, 0.06), 0)
hk.obj(root, "lantern_hooks", [m_metal])

K.bevel_all(0.012)
P.bake_loop(NAME)
P.clear_outputs(NAME)
K.finish(root, NAME)
P.check_glb(NAME)
P.closeup(NAME, (0.0, 0.0, 3.2), 15.0, 25, 10)
