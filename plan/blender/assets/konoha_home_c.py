"""Konoha konut C (12 x 10 x 6 m): tek katlı geleneksel ev. Yükseltilmiş döşeme (taş ayaklar üstünde), önde engawa
(ahşap veranda) + saçak dikmeleri, ön cephe kayar shōji kapılar (kamoi/shikii rayları, üstte ranma kafesi),
yan/arka sıvalı ahşap iskelet, kafesli pencereler, yeşil kiremit kırma çatı.
Kaynak: refs/konoha_kat/Minato_safe_house (shōji kafesi, ahşap döşeme), refs/konoha_kat/Yamanaka_s_flower_shop
(kiremit saçak + krem sıva + koyu ahşap), refs/konoha/_sheet (Konohagakure: geleneksel kırma çatılı evler).
Orijin = giriş basamak taşı önü zemin, giriş -Y.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asset_kit as K
import _konoha_house_kit as H

NAME = "konoha_home_c"
K.reset()
root = K.root(NAME)
p = H.P()
T = 0.2
FL = 0.55                    # döşeme kotu
WT = 3.3                     # duvar üstü
X0, X1, Y0, Y1 = -5.0, 5.0, 1.4, 8.6
EY = 0.25                    # engawa ön kenarı

# temel: koyu iç etek + taş ayaklar
K.box(root, "skirt", (0, (Y0 + Y1) / 2, FL / 2), (X1 - X0 - 0.3, Y1 - Y0 - 0.3, FL), p["wood_dk"], col=True)
K.courses(root, "found", (0, Y1 - 0.12, 0.2), (X1 - X0, 0.26, 0.4), p["stone"], p["stone_dk"], block=(0.7, 0.4), axis='X', seed=4)
# döşeme kenar kirişi
for nm, c, s in (("sb", (0, Y0, FL - 0.1), (X1 - X0 + 0.1, 0.2, 0.2)), ("sbL", (X0, (Y0 + Y1) / 2, FL - 0.1), (0.2, Y1 - Y0, 0.2)),
                 ("sbR", (X1, (Y0 + Y1) / 2, FL - 0.1), (0.2, Y1 - Y0, 0.2))):
    K.box(root, nm, c, s, p["wood_dk"])

# engawa: kalasları ayrı, kenar kirişi, taş ayaklı dikmeler
K.box(root, "engawaBase", (0, (EY + Y0) / 2, FL - 0.06), (X1 - X0 + 0.4, Y0 - EY, 0.12), p["wood"], col=True)
nb = 9
for i in range(nb):
    y = EY + 0.06 + i * (Y0 - EY - 0.12) / (nb - 1)
    K.box(root, "deck%d" % i, (0, y, FL + 0.005), (X1 - X0 + 0.38, 0.11, 0.02), p["wood_lt"])
K.box(root, "engawaEdge", (0, EY + 0.05, FL - 0.15), (X1 - X0 + 0.45, 0.1, 0.18), p["wood_dk"])
posts = [-5.0, -2.5, 0.0, 2.5, 5.0]
for x in posts:
    K.box(root, "vpost%d" % int(x * 10), (x, EY + 0.12, (FL + WT) / 2), (0.16, 0.16, WT - FL + 0.25), p["wood"], col=True)
    K.cyl(root, "vfoot%d" % int(x * 10), (x, EY + 0.12, (FL - 0.12) / 2), 0.15, FL - 0.12, p["stone"], segs=8)
for x in (-3.75, -1.25, 1.25, 3.75):
    K.cyl(root, "dfoot%d" % int(x * 10), (x, EY + 0.5, (FL - 0.12) / 2), 0.13, FL - 0.12, p["stone"], segs=8)
K.box(root, "eaveBeam", (0, EY + 0.12, WT + 0.12), (X1 - X0 + 0.6, 0.18, 0.24), p["wood_dk"])
# giriş basamak taşları (kutsunugi-ishi)
K.box(root, "step0", (0, EY - 0.35, 0.14), (1.4, 0.6, 0.28), p["stone"], col=True)
K.box(root, "step1", (0, EY - 0.05, 0.38), (1.0, 0.3, 0.2), p["stone"], col=True)

# ön cephe: dikmeler arası 4 bölme, her biri 2 shōji kanadı + kamoi + ranma
for x in posts:
    K.box(root, "fpost%d" % int(x * 10), (x, Y0, (FL + WT) / 2), (0.18, 0.18, WT - FL), p["wood"], col=True)
K.box(root, "shikii", (0, Y0, FL + 0.03), (X1 - X0, 0.2, 0.06), p["wood_dk"])
K.box(root, "kamoi", (0, Y0, FL + 2.25), (X1 - X0, 0.2, 0.12), p["wood_dk"])
K.box(root, "nageshi", (0, Y0 - 0.06, FL + 2.38), (X1 - X0, 0.08, 0.1), p["wood"])
for b in range(4):
    bx0 = posts[b] + 0.09; bx1 = posts[b + 1] - 0.09; bw = (bx1 - bx0) / 2
    for k in range(2):
        cx = bx0 + bw * (k + 0.5) + (0.12 if (b == 1 and k == 1) else 0.0)
        yy = Y0 + (0.0 if k == 0 else 0.05)
        K.box(root, "shoji%d_%d" % (b, k), (cx, yy, FL + 0.06 + 1.07), (bw + 0.02, 0.04, 2.14), p["paper"], col=True)
        # kafes: dış çerçeve + 3 dikey + 6 yatay ince çıta
        for s in (-1, 1):
            K.box(root, "shF%d_%d_%d" % (b, k, s), (cx + s * bw / 2, yy - 0.03, FL + 1.13), (0.05, 0.05, 2.14), p["wood"])
        for j in range(1, 4):
            K.box(root, "shoji%d_%d_kv%d" % (b, k, j), (cx - bw / 2 + bw * j / 4, yy - 0.03, FL + 1.13), (0.025, 0.03, 2.1), p["wood"])
        for j in range(0, 8):
            K.box(root, "shoji%d_%d_kh%d" % (b, k, j), (cx, yy - 0.03, FL + 0.35 + j * 0.25), (bw, 0.03, 0.025), p["wood"])
        K.box(root, "shB%d_%d" % (b, k), (cx, yy - 0.03, FL + 0.2), (bw, 0.05, 0.28), p["wood"])
    # ranma: üst kafes
    K.box(root, "ranma%d" % b, ((bx0 + bx1) / 2, Y0 + 0.02, (FL + 2.43 + WT) / 2), (bx1 - bx0, 0.04, WT - FL - 2.43), p["paper"], col=True)
    for j in range(9):
        K.box(root, "ranma%d_kv%d" % (b, j), (bx0 + 0.12 + j * (bx1 - bx0 - 0.24) / 8, Y0 - 0.02, (FL + 2.43 + WT) / 2), (0.04, 0.04, WT - FL - 2.43), p["wood_dk"])
# kayar kapı: orta bölmede biri aralık (içerisi karanlık)
K.box(root, "dark", (0, Y0 + 0.3, FL + 1.1), (2.3, 0.05, 2.2), p["wood_dk"])

# yan + arka: sıvalı panel, ahşap iskelet (dikme + kuşak), kafesli pencereler
def side(axis, pos, out, u0, u1, wins, nm):
    holes = [H.window(root, "%s_w%d" % (nm, i), axis, pos, out, u, z, w, h, p, t=T, grid=(4, 2), sill=False) for i, (u, z, w, h) in enumerate(wins)]
    H.wall(root, nm, axis, pos - out * T / 2, u0, u1, FL, WT, T, p["plaster_w"], holes=holes)
    n = int(round((u1 - u0) / 1.8))
    for i in range(n + 1):
        u = u0 + (u1 - u0) * i / n
        if any(abs(u - w[0]) < w[2] / 2 + 0.2 for w in wins):
            continue
        H._bx(root, "%s_post%d" % (nm, i), axis, pos, out, u, (FL + WT) / 2, 0.16, WT - FL, -0.02, 0.05, p["wood"])
    H._bx(root, "%s_nuki" % nm, axis, pos, out, (u0 + u1) / 2, FL + 0.1, u1 - u0, 0.16, -0.02, 0.05, p["wood"])
    H._bx(root, "%s_top" % nm, axis, pos, out, (u0 + u1) / 2, WT - 0.1, u1 - u0, 0.2, -0.02, 0.06, p["wood"])
    H._bx(root, "%s_mid" % nm, axis, pos, out, (u0 + u1) / 2, FL + 2.4, u1 - u0, 0.1, -0.02, 0.05, p["wood"])

side('Y', X0, -1, Y0, Y1, [(3.4, 1.65, 1.4, 1.0), (6.6, 1.65, 1.4, 1.0)], "wl")
side('Y', X1, 1, Y0, Y1, [(5.0, 1.65, 1.8, 1.0)], "wr")
side('X', Y1, 1, X0, X1, [(-2.5, 1.75, 1.2, 0.8), (2.5, 1.65, 1.8, 1.0)], "wb")
# arka küçük kapı (mutfak)
# çatı
H.hip_roof(root, "roof", -6.0, 6.0, EY - 0.65, Y1 + 0.8, WT + 0.25, 2.1, kind="green", pal=p, spacing=0.3)
# saçak altı kirişleri (taruki uçları) ön yüzde
for i in range(25):
    x = -5.8 + i * 11.6 / 24
    H.beam(root, "taruki%d" % i, (x, EY + 0.2, WT + 0.05), (x, EY - 0.5, WT + 0.2), 0.08, 0.1, p["wood_dk"])
# saçakta asılı fener
H.lantern(root, "lantern", (1.0, EY + 0.12, WT - 0.55), p, r=0.2, h=0.45, red=False, hang=0.25)
# su fıçısı + yağmur zinciri köşede
# yağmur zinciri (kusari-doi): saçak köşesinden fıçıya
CHX, CHY = X1 + 0.5, EY - 0.2
for i in range(14):
    K.cyl(root, "chain%d" % i, (CHX, CHY, 0.78 + i * (WT + 0.1 - 0.78) / 13), 0.035, 0.12, p["metal"], segs=6, axis='X' if i % 2 else 'Y', cap=False)
K.cyl(root, "chainCup", (CHX, CHY, WT + 0.12), 0.09, 0.14, p["metal"], segs=8, r2=0.05)
K.cyl(root, "barrel", (CHX, CHY, 0.35), 0.3, 0.7, p["wood"], segs=12, col=True)
for z in (0.15, 0.55):
    K.cyl(root, "barrelBand%d" % int(z * 10), (CHX, CHY, z), 0.315, 0.05, p["metal"], segs=12, cap=False)

# mutfak bacası (iç plan: ocak sağ önde, alanlar.csv 0B)
H.chimney(root, "chimney", 2.35, 3.25, WT, H.hip_z(2.35, 3.25, -6.0, 6.0, EY - 0.65, Y1 + 0.8, WT + 0.25, 2.1), p, kind="green")
H.finalize_anim(NAME)
H.shift(root, 0.0, -(EY - 0.65))
H.bevel_some(0.015)
K.finish(root, NAME, video="--novideo" not in sys.argv)
H.report_tris(root)
