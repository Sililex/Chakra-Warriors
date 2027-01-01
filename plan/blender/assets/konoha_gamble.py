"""Konoha chō-han (zar) evi (20 x 16 x 8 m). Tarif (plan): ana caddeden geri çekilmiş giriş, koyu çıtalı pencere,
kehribar duvar lambası.
Kaynak: refs/konoha_kat/shop_Zaji_Gambler2.png (kumarhane önü: koyu ahşap, dikey çıtalı pencere, koyu perde),
refs/konoha_kat/shop_Tsunades_Love.png (chō-han / hanafuda teması: zar). Kumarhanenin kendi dış görseli bulunamadı.
Mantık: iki kanat öne çıkar, giriş aradaki 3,3 m derin girintide (cadde çizgisinden geri); girintiyi kanatları
bağlayan kiriş + levha örter; taş basamak yolu kapıya götürür, kapıda eşik; iki yanda duvara vidalı konsollu
kehribar lamba (içi ışıklı); koyu noren kapı kirişinden sarkar ve salınır; levhanın üstündeki iki zar kirişe oturur.
Orijin = kapı önü zemin ortası (girintinin dibi), giriş -Y.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import asset_kit as K
import konoha_shop_parts as P
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import duz_cati

K.reset()
NAME = "konoha_gamble"
root = K.root(NAME)
m_wall = K.mat("M_wood_dark_wall", (0.36, 0.26, 0.19))
m_plaster = K.mat("M_plaster_dark", (0.70, 0.64, 0.55))
m_wood = K.mat("M_wood", (0.48, 0.33, 0.21))
m_wood_d = K.mat("M_wood_dark", (0.22, 0.15, 0.10))
m_dark = K.mat("M_interior_dark", (0.07, 0.06, 0.06))
m_tile = K.mat("M_roof_tile_slate", (0.30, 0.33, 0.40))
m_tile_r = K.mat("M_roof_tile_slate_dark", (0.22, 0.24, 0.30))
m_ridge = K.mat("M_roof_ridge_black", (0.14, 0.14, 0.16))
m_soffit = K.mat("M_wood_soffit", (0.30, 0.22, 0.16))
m_stone = K.mat("M_stone", (0.55, 0.53, 0.50))
m_gravel = K.mat("M_gravel", (0.66, 0.64, 0.60))
m_board = K.mat("M_sign_board_dark", (0.20, 0.14, 0.10))
m_gold = K.mat("M_ink_gold", (0.88, 0.70, 0.30), rough=0.4, metal=0.3)
m_amber = K.mat("M_lamp_amber_glow", (1.0, 0.66, 0.25), emit=(1.0, 0.6, 0.18))
m_metal = K.mat("M_metal_dark", (0.20, 0.20, 0.22), rough=0.5, metal=0.6)
m_noren = K.mat("M_cloth_black", (0.10, 0.10, 0.13))
m_white = K.mat("M_cloth_white", (0.93, 0.92, 0.88))
m_dice = K.mat("M_dice_ivory", (0.94, 0.92, 0.86), rough=0.4)
m_pip = K.mat("M_dice_pip_red", (0.75, 0.10, 0.10))

X0, X1 = -9.6, 9.6
YF, Y1 = -3.3, 11.8      # kanatların ön yüzü (cadde çizgisi) / arka
NX = 2.0                 # girinti yarı genişliği (x -2..2), dibi y=0
H = 4.4
HZ = 3.2                 # girinti kirişi altı
T = 0.24
DX = 0.9

# kanatların ön duvarları (girinti hariç) + girinti üstündeki kiriş duvarı
WINL, WINR = (-8.2, -3.6), (3.6, 8.2)
P.wall(root, "front", 'X', YF + T / 2, X0, X1, 0, H, T, m_wall,
       openings=[(-NX, NX, 0, HZ), (WINL[0], WINL[1], 1.0, 2.5), (WINR[0], WINR[1], 1.0, 2.5)])
# girinti yan duvarları ve dibi (kapı)
P.wall(root, "notch_l", 'Y', -NX - T / 2, YF + T, 0, 0, HZ, T, m_plaster)
P.wall(root, "notch_r", 'Y', NX + T / 2, YF + T, 0, 0, HZ, T, m_plaster)
P.wall(root, "notch_back", 'X', T / 2, -NX - T, NX + T, 0, HZ, T, m_plaster, openings=[(-DX, DX, 0, 2.3)])
P.wall(root, "left", 'Y', X0 + T / 2, YF, Y1, 0, H, T, m_wall, openings=[(2.0, 5.0, 1.2, 2.4), (7.0, 10.0, 1.2, 2.4)])
P.wall(root, "right", 'Y', X1 - T / 2, YF, Y1, 0, H, T, m_wall, openings=[(2.0, 5.0, 1.2, 2.4), (7.0, 10.0, 1.2, 2.4)])
P.wall(root, "back", 'X', Y1 - T / 2, X0, X1, 0, H, T, m_wall, openings=[(-1.0, 0.0, 0, 2.2)])
# iç katı kütleler (iç mekân ayrı): kanatlar + ana gövde
K.box(root, "core_main", (0, (0.9 + Y1 - T) / 2, H / 2), (X1 - X0 - 2 * T - 0.1, Y1 - T - 0.9, H - 0.02), m_dark, col=True)
for s in (-1, 1):
    K.box(root, "core_wing_%d" % (s + 1), (s * (NX + T + X1 - T) / 2, (YF + T + 0.3 + 0.9) / 2, H / 2),
          (X1 - T - NX - T - 0.1, 0.9 - (YF + T + 0.3), H - 0.02), m_dark, col=True)
K.box(root, "notch_ceiling", (0, YF / 2, HZ + 0.04), (2 * NX + 2 * T, -YF, 0.08), m_soffit)
K.box(root, "lid", (0, (YF + Y1) / 2, H - 0.03), (X1 - X0 - 0.1, Y1 - YF - 0.1, 0.06), m_dark)
duz_cati.kur(root, "roof", -10.00, 10.00, (YF + Y1) / 2 - 8.00, (YF + Y1) / 2 + 8.00, H, m_tile, m_tile_r, m_wall, tohum=16, esya=("kulube", "depo", "klima"))   # düz, yürünür çatı (sivri çatı yalnız önemli binada)

mb = P.MB()   # 0 ahşap 1 koyu ahşap 2 koyu 3 taş 4 kehribar 5 metal 6 sıva
# dikey ahşap kaplama çıtaları (koyu cephe)
for y, xs in ((YF - 0.015, None),):
    x = X0 + 0.3
    while x < X1:
        if not (-NX - 0.1 < x < NX + 0.1) and not (WINL[0] - 0.1 < x < WINL[1] + 0.1) and not (WINR[0] - 0.1 < x < WINR[1] + 0.1):
            mb.box((x, y, (0.6 + H) / 2), (0.05, 0.03, H - 0.6), 1)
        x += 0.45
for x in (X0, -NX - T, NX + T, X1):
    mb.box((x, YF, H / 2), (0.3, 0.3, H), 1)
for x in (X0, X1):
    mb.box((x, Y1, H / 2), (0.3, 0.3, H), 1)
mb.box((0, YF - 0.08, HZ + 0.15), (2 * NX + 0.8, 0.3, 0.3), 1)           # girinti kirişi
mb.box((0, YF - 0.07, H - 0.12), (X1 - X0 + 0.2, 0.14, 0.24), 1)
for xa, xb in ((X0 - 0.06, -1.12), (0.12, X1 + 0.06)):   # arka etek arka kapıda kesilir
    mb.box(((xa + xb) / 2, Y1 + 0.06, 0.3), (xb - xa, 0.12, 0.6), 3)
for sx in (-1, 1):   # ön etek girintide kesilir (giriş yolu açık)
    mb.box((sx * (NX + T + X1 + 0.06) / 2, YF - 0.06, 0.3), (X1 + 0.06 - NX - T, 0.12, 0.6), 3)
mb.box((0, YF / 2, 0.015), (2 * NX, -YF, 0.03), 7)   # girinti zemini: ince çakıl
for x in (X0 - 0.06, X1 + 0.06):
    mb.box((x, (YF + Y1) / 2, 0.3), (0.12, Y1 - YF + 0.12, 0.6), 3)
# girinti zemini: taş basamak yolu (cadde çizgisinden kapıya) + eşik
for k, yy in enumerate((-2.9, -2.1, -1.3, -0.55)):
    mb.box((0.12 * (-1) ** k, yy, 0.05), (1.1, 0.6, 0.1), 3)
mb.box((0, -0.22, 0.07), (2 * DX + 0.4, 0.44, 0.14), 3)
# kapı: pervaz + koyu derinlik + kapı kirişi
P.opening_frame(mb, 'X', 0.0, -DX, DX, 0, 2.3, 1, 2, depth=0.85, sill=False)
mb.box((0, -0.12, 2.55), (2 * DX + 0.6, 0.24, 0.2), 1)
# koyu çıtalı pencereler (sık dikey çıta, arkası koyu)
for a, b in (WINL, WINR):
    P.opening_frame(mb, 'X', YF, a, b, 1.0, 2.5, 1, 2, depth=0.4)
    P.lattice(mb, 'X', YF + 0.02, a, b, 1.0, 2.5, 1, n=int((b - a) / 0.08), bar=0.045, face=-1, horiz=2)
for x, s in ((X0, -1), (X1, 1)):
    for ya, yb in ((2.0, 5.0), (7.0, 10.0)):
        P.opening_frame(mb, 'Y', x, ya, yb, 1.2, 2.4, 1, 2, depth=0.3, face=s)
        P.lattice(mb, 'Y', x + s * 0.02, ya, yb, 1.2, 2.4, 1, n=int((yb - ya) / 0.08), bar=0.045, face=s, horiz=1)
P.opening_frame(mb, 'X', Y1, -1.0, 0.0, 0, 2.2, 1, 2, depth=0.3, face=1, sill=False)
mb.box((-0.5, Y1 + 0.25, 0.06), (1.3, 0.45, 0.12), 3)
# kehribar duvar lambaları: girinti yan duvarlarında, duvar levhası + konsol + kâğıt kutu (andon), içi ışıklı
for s in (-1, 1):
    wx = s * NX
    for ly in (-1.9,):
        mb.box((wx - s * 0.03, ly, 1.95), (0.04, 0.22, 0.3), 5)                       # duvar levhası
        mb.box((wx - s * 0.2, ly, 2.0), (0.34, 0.05, 0.05), 5)                         # konsol
        mb.box((wx - s * 0.36, ly, 1.75), (0.28, 0.28, 0.42), 4)                      # ışıklı kâğıt
        for dz in (-0.22, 0.22):
            mb.box((wx - s * 0.36, ly, 1.75 + dz), (0.32, 0.32, 0.04), 1)
        for dx in (-1, 1):
            for dy in (-1, 1):
                mb.box((wx - s * 0.36 + dx * 0.14, ly + dy * 0.14, 1.75), (0.03, 0.03, 0.42), 1)
# cephedeki iki lamba (pencerelerin yanında) — aynı tip
for lx in (-3.1, 3.1):
    mb.box((lx, YF - 0.03, 1.95), (0.22, 0.04, 0.3), 5)
    mb.box((lx, YF - 0.2, 2.0), (0.05, 0.34, 0.05), 5)
    mb.box((lx, YF - 0.36, 1.75), (0.28, 0.28, 0.42), 4)
    for dz in (-0.22, 0.22):
        mb.box((lx, YF - 0.36, 1.75 + dz), (0.32, 0.32, 0.04), 1)
mb.obj(root, "details", [m_wood, m_wood_d, m_dark, m_stone, m_amber, m_metal, m_plaster, m_gravel])

# girinti üstü levha (kirişe oturur) + üstünde iki zar (kabarık noktalar)
sg = P.MB()   # 0 tabla 1 çerçeve 2 yazı 3 zar 4 nokta
SZ = HZ + 0.76
P.sign(sg, (0, YF - 0.2, SZ), 4.4, 0.85, 0, 1, 2, 3, face='-Y', seed=400)
import mathutils
for cx, rz, face_pips in ((-1.85, 0.35, 5), (1.85, -0.3, 3)):
    S = 0.5   # tabla uçlarına gömülü, yarısı dışarı taşan zar (kabarık noktalar ön yüzde)
    cy = YF - 0.2 - 0.1
    sg.box((cx, cy, SZ), (S, S, S), 3, rot=(0, rz, 0))
    R = mathutils.Matrix.Rotation(rz, 3, 'Y')
    pips = {5: [(0, 0), (-1, -1), (1, 1), (-1, 1), (1, -1)], 3: [(0, 0), (-1, -1), (1, 1)]}[face_pips]
    for (u, v) in pips:
        p = R @ mathutils.Vector((u * 0.14, -S / 2, v * 0.14))
        base = mathutils.Vector((cx + p.x, cy + p.y, SZ + p.z))
        sg.tube(base + mathutils.Vector((0, 0.01, 0)), base + mathutils.Vector((0, -0.012, 0)), 0.042, 4, segs=8)
sg.obj(root, "dice_sign", [m_board, m_wood_d, m_gold, m_dice, m_pip])

# koyu noren (beyaz kabarık yazı) kapı kirişinden sarkar, salınır
P.noren_strips(root, "noren", -DX + 0.03, DX - 0.03, 2.45, 0.85, -0.27, 2, [m_noren, m_white, m_wood_d], gap=0.05,
               glyph_seed=410, amp=0.08)

K.bevel_all(0.012)
P.bake_loop(NAME)
P.clear_outputs(NAME)
K.finish(root, NAME)
P.check_glb(NAME)
P.closeup(NAME, (0.0, -2.0, 2.2), 13.0, 18, 8)
