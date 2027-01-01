"""Kumo hastanesi (K2, iğne tepesi düzlüğü): beyaz kupa ana gövde (r 8 m, 3 kat) + iç içe geçmiş yatak kanadı
(r 5 m, 2 kat; kanat terası ana gövdenin 3. kat kapısına açılır). Girişte sedye geçişine uygun eşiksiz geniş kapı + düz
saçak, saçak yanında dikey levhada 病院 (gerçek 3B kabartma). Ana terasta su deposu: çıkış borusu dirsekle köşk duvarına
girer. Kanat terasında çarşaf ipleri (beyaz çarşaflar salınır), girişte fenerler (salınır). Önde taş avlu.
Kaynak: Kumo yapı dili (refs/kumo/Kumogakure.png), DUNYA_PLANI §5 K2; kanon Kumo hastanesi görseli bulunamadı.
Orijin = avlu merkezi, zemin (giriş -Y).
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

NAME = "kumo_hospital"
K.reset()
root = K.root(NAME)
p = U.pal()
KK.lantern_mat_paper_glow(p)
an = KK.Anim(root, NAME)
G = BK.Geo(root)
FH = 3.4
MX, MY, MR = 0.0, 3.5, 8.0
WX, WY, WR = -9.0, 6.5, 5.0
G.lathe(p["pave"], -2.0, 3.0, [(0, -0.3), (16.0, -0.3), (16.0, 0.12), (0, 0.12)], segs=64, col=True)
G.ring_band(p["stone_dk"], -2.0, 3.0, 15.8, -0.3, 0.2, depth=0.25, segs=64, col=True)
Z0 = 0.12
aw = math.atan2(WY - MY, WX - MX)
ztw_exp = Z0 + 2 * FH + 0.3
ztm = U.drum_house(G, root, an, p, MX, MY, MR, Z0, 3, FH=FH, flare=0.9, door_a=-math.pi / 2,
                   extra_doors=[(aw, ztw_exp)], win_skip=[aw - 0.45, aw - 0.22, aw, aw + 0.22, aw + 0.45], name="M")
rr = WR + 0.75 - 0.15
c = aw + math.pi
half = 0.0
for i in range(360):
    a = 2 * math.pi * i / 360
    if math.hypot(WX + rr * math.cos(a) - MX, WY + rr * math.sin(a) - MY) < MR + 1.1:
        half = max(half, U._angdist(a, c))
ba = aw + math.pi
ztw = U.drum_house(G, root, an, p, WX, WY, WR, Z0, 2, FH=FH, door_a=-math.pi / 2 - 0.25, kiosk=False,
                   rail_skip=(c - half - 0.05, c + half + 0.05), win_skip=[ba - 0.5, ba - 0.25, ba, ba + 0.25, ba + 0.5], name="W")
print("ZT", ztm, ztw, ztw_exp)
# giriş saçağı + levha
EY = MY - MR
G.box(p["white"], (0, EY - 1.8, 3.6), (6.0, 4.0, 0.3), col=True)
G.box(p["blue"], (0, EY - 3.78, 3.55), (6.0, 0.06, 0.26))
for sx in (-2.6, 2.6):
    G.cyl(p["white_dk"], (sx, EY - 3.4, Z0 + 1.75), 0.2, 3.5, segs=14, col=True)
SX = 3.6
G.box(p["white_flat"], (SX, EY - 0.6, 2.6), (0.9, 0.14, 2.4), col=True)
G.box(p["blue"], (SX, EY - 0.6, 2.6), (1.02, 0.1, 2.52))
G.box(p["stone_dk"], (SX, EY - 0.6, 0.75), (0.4, 0.3, 1.3))
U.kanji(root, "kj_byo", "病", (SX, EY - 0.72, 3.15), 0.75, 0.06, p["red"])
U.kanji(root, "kj_in", "院", (SX, EY - 0.72, 2.1), 0.75, 0.06, p["red"])
for s in (-1, 1):
    hook = PH.bracket(root, "lbr%d" % s, (s * 2.6, EY - 3.22, 2.8), (0, -1, 0), p["iron"], reach=0.4)
    KK.hang_lantern(an, root, "lant%d" % s, hook, p, phase=0.6 * s)
# su deposu + köşke giren boru
T = Vector((MX + 3.0, MY + 2.6, 0))
zb, ztk = KK.tank(root, "tank", T.x, T.y, ztm, 0.9, 1.5, p, legs=0.7)
dirk = (T - Vector((MX, MY, 0))).normalized()
s0 = T - dirk * 0.92 + Vector((0, 0, zb + 0.3))
wpt = Vector((MX, MY, 0)) + dirk * 0.95 + Vector((0, 0, zb + 0.3))
KK.elbow_pipe(root, "pipe", [s0, (s0 + wpt) / 2, wpt - dirk * 0.02], 0.08, p, mat=p["iron"])
PH.pipe(root, "pipe_collar", wpt - dirk * 0.05, wpt + dirk * 0.08, 0.12, p["stone_dk"], segs=10)
# kanat terasında çarşaflar
U.laundry(an, root, p, (WX - 2.6, WY - 1.8, ztw), (WX + 0.8, WY - 3.2, ztw), "sh",
          [(0.2, 0.9, 1.2, p["cloth_w"]), (0.5, 0.9, 1.2, p["cloth_w"]), (0.8, 0.9, 1.2, p["cloth_w"])])
G.flush()
an.build()
U.finish(root, NAME, an, view=(25, 18), zoom=0.85)
