"""Iwa Akademisi (yamaç terası): kaya yamacının önünde, kesme taş istinat duvarlı 3,84 m'lik teras (zeminden 12+12 rıhtlı,
2,4 m sahanlıklı orta merdiven). Terasta kaynaktaki Iwa yapı dili: iki katlı taş tambur ana bina (kat silmesi, küçük koyu
pencere sıraları, kemerli kapı, kapı üstünde Iwa simgeli yuvarlak levha, basamaklı mor konik başlık) + yanında iki katlı
dikdörtgen kanat (küçük turuncu başlıklı kule) + antrenman avlusu (kütük direkler, yuvarlak hedef tahtaları), teras
kenarında kemerli taş korkuluk. Kaynak: DUNYA_PLANI §6.3 (Akademi yamaç terası), refs/iwa/Iwagakure_no_Sato.png (tambur
gövdeler, renkli konik başlıklar, kemerli korkuluklu teraslar), Tsuchikage__guards.png (yuvarlak teras korkuluğu).
Hareket: iki kırmızı sancak dalgalanır, kapı feneri salınır. Orijin = merdiven dibi zemin ortası; bina +Y'de."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector, Matrix
import asset_kit as K
import big_kit as BK
import _iwa_kit as I
import _kiri_kit as KK
import _kumo_kit as U
import _suna_kit as S

NAME = "iwa_academy_iwa"
root, G = I.setup(NAME)
p = I.pal()
ZT = 24 * 0.16          # 3.84
YF = 0.0                # teras ön kenarı
YB = 22.0
XW = 15.0
T = I.TREAD
I.rock_block(G, p, 2 * XW + 6.0, 13.0, 9.0, seed=81, y0=YB - 0.4, rough=1.0)
# teras gövdesi (istinat duvarı) + döşeme
I.facade  # (kullanılmıyor; teras dolu kütle)
G.box(p["brick"], (0, (YF + YB) / 2, (ZT - 0.1) / 2), (2 * XW, YB - YF, ZT - 0.1), col=True)
G.box(p["carve_dk"], (0, YF - 0.15, ZT - 0.25), (2 * XW + 0.3, 0.4, 0.3), col=True)       # duvar başlığı
for k in range(7):
    x = -XW + 2.0 + k * (2 * XW - 4.0) / 6
    if abs(x) > 2.5:
        G.yprism(p["carve_dk"], [(x - 0.4, 0), (x + 0.4, 0), (x + 0.3, ZT - 0.4), (x - 0.3, ZT - 0.4)], YF - 0.6, YF + 0.01, col=True)   # payanda
G.box(p["pave"], (0, (YF + YB) / 2, ZT - 0.05), (2 * XW, YB - YF, 0.1), col=True)
# merdiven: 12 + sahanlık + 12
y0 = YF - 2 * 12 * T - I.LAND
top1, z1 = I.flight(G, root, p, "st1", (0, y0, 0.0), (0, 1, 0), 12, 3.0)
G.box(p["carve"], (0, top1.y + I.LAND / 2, (z1 - 0.06) / 2), (3.0, I.LAND, z1 - 0.06), col=True)
G.box(p["pave"], (0, top1.y + I.LAND / 2, z1 - 0.03), (3.0, I.LAND, 0.06), col=True)
top2, z2 = I.flight(G, root, p, "st2", (0, top1.y + I.LAND, z1), (0, 1, 0), 12, 3.0)
print("STAIR", round(z1, 2), round(z2, 2), round(top2.y, 2))
for sx in (-1, 1):
    I.slope_wall(G, root, p, "w1%d" % (sx > 0), (sx * 1.62, y0, 0.0), (sx * 1.62, top1.y, z1 - 0.16))
    I.arcade_rail(G, root, p, "wl%d" % (sx > 0), (sx * 1.62, top1.y, z1), (sx * 1.62, top1.y + I.LAND, z1))
    I.slope_wall(G, root, p, "w2%d" % (sx > 0), (sx * 1.62, top1.y + I.LAND, z1), (sx * 1.62, YF, ZT - 0.16))
# teras korkuluğu
I.arcade_rail(G, root, p, "tf0", (-XW + 0.12, YF + 0.12, ZT), (-1.7, YF + 0.12, ZT))
I.arcade_rail(G, root, p, "tf1", (1.7, YF + 0.12, ZT), (XW - 0.12, YF + 0.12, ZT))
for sx in (-1, 1):
    I.arcade_rail(G, root, p, "ts%d" % (sx > 0), (sx * (XW - 0.12), YF + 0.12, ZT), (sx * (XW - 0.12), YB - 0.5, ZT))

# ana bina: iki katlı tambur
CX, CY, R = -2.0, 13.0, 6.5
Z1 = ZT
G.lathe(p["brick"], CX, CY, [(0, Z1), (R, Z1), (R, Z1 + 7.6), (0, Z1 + 7.6)], 40, col=True)
for zb in (Z1 + 0.3, Z1 + 3.7, Z1 + 7.4):
    S.cushion(G, p["carve_dk"], CX, CY, R, zb, h=0.4, out=0.28, segs=40, col=False)
door_a = -math.pi / 2
skipd = lambda a: abs(((a - door_a + math.pi) % (2 * math.pi)) - math.pi) < 0.3
KK.slit_windows(root, "win1", CX, CY, R, [Z1 + 2.0], 10, 0.8, 1.0, p, a0=-math.pi / 2, skip=skipd)
KK.slit_windows(root, "win2", CX, CY, R, [Z1 + 5.5], 12, 0.8, 1.0, p, a0=-math.pi / 2 + 0.26)
I.cap(G, p["cap_purple"], CX, CY, Z1 + 7.6, R, 4.8, rings=4, finial=True, pal_=p)
# kapı (tambur önüne çıkıntı çerçeve) + Iwa simgeli levha
dy = CY - R
M = I.frame_x(CX, dy - 0.3, Z1)
S.arch_wall(G, p["carve"], M, -1.6, 1.6, 0.0, 3.5, 2.0, 2.0, -0.25, 0.7, col=True)   # kemerli açıklıklı kapı çıkıntısı
I.door(G, p, CX, dy - 0.3 + 0.25, Z1, w=2.0, h=3.0)
I.arch_mold(G, p["carve_dk"], CX, dy - 1.0, Z1, 2.1, 3.1, r=0.12)
Mp = Matrix.Translation((CX, dy - 0.55, Z1 + 4.6)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
G.cyl(p["carve"], (CX, dy - 0.2, Z1 + 4.6), 1.0, 0.7, segs=24, axis='Y')
G.cyl(p["medal"], (CX, dy - 0.56, Z1 + 4.6), 0.85, 0.06, segs=24, axis='Y')
# Iwa simgesi: iki üst üste dağ (üçgen) kabartma
def tri(cx_, cz_, b, h):
    G.yprism(p["carve"], [(cx_ - b / 2, cz_), (cx_ + b / 2, cz_), (cx_, cz_ + h)], dy - 0.68, dy - 0.58)
tri(CX - 0.18, Z1 + 4.15, 1.05, 0.62)
tri(CX + 0.28, Z1 + 4.15, 0.85, 0.95)
# kanat: dikdörtgen iki kat + köşe kulesi
WX, WY = 8.0, 14.0
G.box(p["brick"], (WX, WY, Z1 + 3.4), (8.0, 7.0, 6.8), col=True)
G.box(p["carve_dk"], (WX, WY, Z1 + 3.45), (8.3, 7.3, 0.3), col=True)
G.box(p["carve_dk"], (WX, WY, Z1 + 6.9), (8.4, 7.4, 0.3), col=True)
for zz in (Z1 + 1.8, Z1 + 5.2):
    for u in (-2.6, -0.9, 0.9, 2.6):
        G.box(p["glass"], (WX + u, WY - 3.52, zz), (0.8, 0.1, 1.0))
        G.box(p["stone_dk"], (WX + u, WY - 3.58, zz - 0.56), (1.0, 0.14, 0.08))
G.lathe(p["brick"], WX + 3.6, WY - 3.0, [(0, Z1 + 7.0), (1.4, Z1 + 7.0), (1.4, Z1 + 9.0), (0, Z1 + 9.0)], 20, col=True)
I.cap(G, p["cap_orange"], WX + 3.6, WY - 3.0, Z1 + 9.0, 1.4, 1.6, rings=2, finial=True, pal_=p)
# antrenman avlusu: kütük direkler + hedef tahtaları
for k, x in enumerate((-12.0, -10.5, -9.0)):
    G.cyl(p["wood"], (x, 5.0, ZT + 0.9), 0.18, 1.8, segs=10, col=True)
    G.cyl(p["rope"], (x, 5.0, ZT + 1.2), 0.2, 0.35, segs=10)
for k, x in enumerate((9.0, 12.0)):
    G.box(p["wood"], (x, 3.5, ZT + 0.75), (0.12, 0.12, 1.5), col=True)
    G.cyl(p["plank"], (x, 3.42, ZT + 1.6), 0.55, 0.08, segs=20, axis='Y')
    G.cyl(p["iwa_red"], (x, 3.37, ZT + 1.6), 0.32, 0.02, segs=16, axis='Y')
    G.cyl(p["cloth_w"], (x, 3.36, ZT + 1.6), 0.12, 0.02, segs=12, axis='Y')
G.flush()

an = KK.Anim(root, NAME)
for i, sx in enumerate((-1, 1)):
    U.streamer(an, root, p, "flag%d" % i, (sx * 4.5, 1.2, ZT), 7.0, p["iwa_red"], L=3.0, w=0.7, phase=i * 1.3, yaw=0.0)
I.wall_lantern(an, root, p, "lamp", (CX + 1.75, dy - 0.58, Z1 + 2.8), (0, -1, 0), phase=0.5)
an.build()
I.finish(root, NAME, an, view=(25, 18), zoom=0.85)
S.extra_shot(NAME, "door", (CX + 5.0, dy - 12.0, ZT + 3.5), (CX, dy, ZT + 2.8), lens=30)
