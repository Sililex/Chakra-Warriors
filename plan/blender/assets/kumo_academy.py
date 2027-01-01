"""Kumo akademisi (K2, iğne tepesi düzlüğü): büyük beyaz kupa ana gövde (r 9 m, 3 kat, nervürlü, mavi bant, pirinç
çember) + yanına geçmiş alçak sınıf kanadı (r 5,5 m, 2 kat; kanadın terası ana gövdenin 3. kat kapısına açılır).
Girişte iki sütunlu düz saçak (eşik + basamaklar), saçak alnında Kumo simgesi kabartması. Önde yuvarlak taş avlu.
Ana gövde terasında köşk (iç merdiven) + direkte mavi sancak (salınır); kanat terasında flama; giriş
yanlarında fenerler (salınır). Çarpışma: gövdeler, saçak (üstü çıkılabilir), avlu, korkuluklar.
Kaynak: refs/kumo/Kumogakure.png (yuvarlak kademeli yapılar), DUNYA_PLANI §5 K2; kanon akademi görseli bulunamadı ->
köyün kendi yapı dili. Orijin = avlu merkezi, zemin (giriş -Y).
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import big_kit as BK
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
import _kumo_kit as U
from mathutils import Vector

NAME = "kumo_academy"
K.reset()
root = K.root(NAME)
p = U.pal()
KK.lantern_mat_paper_glow(p)
an = KK.Anim(root, NAME)
G = BK.Geo(root)
FH = 3.4
MX, MY, MR = 0.0, 4.0, 9.0
WX, WY, WR = 10.5, 7.0, 5.5
# taban: taş avlu (r 15) + bordür
G.lathe(p["pave"], 2.0, 3.0, [(0, -0.3), (17.0, -0.3), (17.0, 0.12), (0, 0.12)], segs=64, col=True)
G.ring_band(p["stone_dk"], 2.0, 3.0, 16.8, -0.3, 0.2, depth=0.25, segs=64, col=True)
Z0 = 0.12
aw = math.atan2(WY - MY, WX - MX)
ztw_exp = Z0 + 2 * FH + 0.3
ztm = U.drum_house(G, root, an, p, MX, MY, MR, Z0, 3, FH=FH, flare=1.0, door_a=-math.pi / 2,
                   extra_doors=[(aw, ztw_exp)], win_skip=[aw - 0.4, aw - 0.2, aw, aw + 0.2, aw + 0.4], name="M")
# kanat korkuluğu: ana gövde içinde kalan yay atlanır
rr = WR + 0.75 - 0.15
c = aw + math.pi
half = 0.0
for i in range(360):
    a = 2 * math.pi * i / 360
    if math.hypot(WX + rr * math.cos(a) - MX, WY + rr * math.sin(a) - MY) < MR + 1.2:
        half = max(half, U._angdist(a, c))
ba = aw + math.pi
ztw = U.drum_house(G, root, an, p, WX, WY, WR, Z0, 2, FH=FH, door_a=-math.pi / 2 + 0.3, kiosk=False,
                   rail_skip=(c - half - 0.05, c + half + 0.05), win_skip=[ba - 0.5, ba - 0.25, ba, ba + 0.25, ba + 0.5], name="W")
print("ZT", ztm, ztw, ztw_exp)
# giriş saçağı
EY = MY - MR
G.box(p["white"], (0, EY - 1.6, 4.1), (5.0, 3.6, 0.35), col=True)
G.box(p["blue"], (0, EY - 3.38, 4.05), (5.0, 0.06, 0.3))
G.box(p["brass"], (0, EY - 3.42, 4.24), (5.05, 0.04, 0.06))
for sx in (-2.1, 2.1):
    G.cyl(p["white_dk"], (sx, EY - 3.0, Z0 + 2.0), 0.22, 4.0, segs=14, col=True)
    G.cyl(p["stone_dk"], (sx, EY - 3.0, Z0 + 0.15), 0.32, 0.3, segs=14)
for k in range(2):
    G.box(p["carved"], (0, EY - 1.3 - k * 0.34, Z0 + 0.08 + k * 0.0), (3.4 - k * 0.0, 2.4 + k * 0.68, 0.16 - 0.0), col=True)
U.kumo_symbol(G, p["blue_dk"], (0, EY - 3.45, 4.05), 0.6, depth=0.05)
G.box(p["white_flat"], (0, EY + 0.05, 5.3), (3.6, 0.1, 1.2))
U.kumo_symbol(G, p["blue_dk"], (0, EY - 0.02, 5.3), 0.9, depth=0.06)
for s in (-1, 1):
    hook = PH.bracket(root, "lbr%d" % s, (s * 2.1, EY - 2.82, 3.2), (0, -1, 0), p["iron"], reach=0.4)
    KK.hang_lantern(an, root, "lant%d" % s, hook, p, phase=0.7 * s)
# bayrak direği (ana teras) + flama (kanat terası)
fx, fy = MX + 5.5, MY - 4.5
U.streamer(an, root, p, "flag", (fx, fy, ztm), 7.0, p["blue"], L=2.6, w=1.2, yaw=0.4)
U.streamer(an, root, p, "strm", (WX + 2.5, WY - 3.2, ztw), 3.0, p["cloth_w"], L=2.0, w=0.4, yaw=-0.5)
G.flush()
an.build()
U.finish(root, NAME, an, view=(25, 18), zoom=0.85)
