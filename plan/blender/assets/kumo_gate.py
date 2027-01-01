"""Kumo giriş kapısı + nöbet (K0): iki beyaz kupa kule (r 2,7 m, 2 kat; Kumo ev diliyle aynı: nervür, mavi bant, pirinç
çember) arasında 6 m geçit. Kulelerin teras kotunda (7,0 m) iki kuleyi bağlayan korkuluklu nöbet köprüsü (yürünür,
kule teraslarına açılır); köprünün alnında mavi levha üstünde Kumo simgesi kabartması. Geçit tabanında taş eşik + döşeme;
iki yanında içe açılmış ağır ahşap kanatlar (menteşe kulede). Kulelerin geçide bakan zemin kapıları nöbetçi odasına,
sol kulenin terasındaki köşk iç merdivene. Önde nöbet kulübesi (pencere + tezgâh + kapı). Köprüden sarkan iki uzun
flama ve köprü altında iki fener (salınır).
Kaynak: Kumo ev / teras dili (refs/kumo/Kumogakure.png), cw02 yerler.txt "Ana geçit"; kanon kapı görüntüsü bulunamadı ->
tasarım köyün kendi yapı dilinden türetildi. Orijin = geçit ortası, eşik önü zemini (dışarısı -Y).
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

NAME = "kumo_gate"
K.reset()
root = K.root(NAME)
p = U.pal()
KK.lantern_mat_paper_glow(p)
an = KK.Anim(root, NAME)
G = BK.Geo(root)
R = 2.7
TX = 3.0 + R + 0.1          # kule ekseni (geçit yarı genişliği 3 m)
TY = 1.5
FH = 3.4
zt = 0.0
for s in (-1, 1):
    cx = s * TX
    da = math.pi if s > 0 else 0.0                     # geçide bakan kapı
    zt = U.drum_house(G, root, an, p, cx, TY, R, 0.0, 2, FH=FH, flare=0.6, door_a=da, kiosk=(s < 0),
                      rail_skip=(da - 0.42, da + 0.42), name="t%d" % (s + 1))
print("TERRACE", zt)
# döşeme + eşik
G.box(p["pave"], (0, TY, 0.04), (2 * TX + 2 * R + 2, 9.0, 0.08), col=True)
G.box(p["carved"], (0, TY - 1.0, 0.1), (6.0, 0.5, 0.2), col=True)
# kapı kanatları (içe açık, kulelere yaslı)
for s in (-1, 1):
    hx = s * 3.0
    G.box(p["wood"], (hx - s * 0.12, TY + 0.6, 2.4), (0.18, 2.9, 4.6), col=True)
    for z in (0.8, 2.4, 4.0):
        G.box(p["iron"], (hx - s * 0.23, TY + 0.6, z), (0.04, 2.9, 0.16))
    for z in (0.9, 3.9):
        G.cyl(p["iron"], (hx + s * 0.02, TY - 0.8, z), 0.09, 0.5, segs=8)
# nöbet köprüsü (kule terasları arası)
BW = 2.4
bx0 = -TX + R + 0.3; bx1 = TX - R - 0.3
G.box(p["white"], (0, TY, zt - 0.35), (bx1 - bx0 + 1.2, BW, 0.7), col=True)
G.box(p["pave"], (0, TY, zt + 0.02), (bx1 - bx0 + 1.2, BW - 0.2, 0.04))
G.box(p["blue"], (0, TY - BW / 2 - 0.02, zt - 0.4), (bx1 - bx0 + 1.2, 0.06, 0.35))
G.box(p["brass"], (0, TY - BW / 2 - 0.03, zt - 0.05), (bx1 - bx0 + 1.2, 0.06, 0.08))
for sy in (-1, 1):
    y = TY + sy * (BW / 2 - 0.1)
    U.rail_line(G, p["iron"], [Vector((bx0 - 0.4, y, zt)), Vector((bx1 + 0.4, y, zt))], h=1.1)
    U.col_path(root, "brc%d" % sy, [Vector((bx0 - 0.4, y, zt)), Vector((bx1 + 0.4, y, zt))])
# alın levhası (Kumo simgesi)
G.box(p["blue_dk"], (0, TY - BW / 2 - 0.12, zt - 1.45), (2.6, 0.12, 1.6))
G.box(p["brass"], (0, TY - BW / 2 - 0.1, zt - 1.45), (2.8, 0.08, 1.8))
U.kumo_symbol(G, p["white_flat"], (0, TY - BW / 2 - 0.19, zt - 1.4), 1.6, depth=0.06)
for sx in (-1, 1):
    G.tube(p["iron"], [Vector((sx * 1.1, TY - BW / 2 - 0.12, zt - 0.7)), Vector((sx * 1.1, TY - BW / 2 - 0.12, zt - 0.62))], 0.03, segs=4)
# köprü altı fenerler + flamalar
for i, sx in enumerate((-1.9, 1.9)):
    top = Vector((sx, TY, zt - 0.72))
    G.cyl(p["iron"], tuple(top + Vector((0, 0, 0.02))), 0.03, 0.06, segs=6)
    KK.hang_lantern(an, root, "lant%d" % i, top, p, phase=i * 1.4)
for i, sx in enumerate((-2.6, 2.6)):
    q = Vector((sx, TY - BW / 2 - 0.15, zt - 0.72))
    G.seg_box(p["iron"], q - Vector((0.35, 0, 0)), q + Vector((0.35, 0, 0)), 0.04, 0.04)
    cl = A.cloth(root, "flag%d" % i, 0.6, 3.6, 3, 8, [p["blue"] if i == 0 else p["cloth_w"]], origin=tuple(q), thick=0.01)
    an.sheet("fl%d" % i, cl, q - Vector((0.3, 0, 0)), q + Vector((0.3, 0, 0)), 3.6, cols=2, nseg=4, amp=7.0, k=1, lag=0.7, col_lag=0.5 + i)
# nöbet kulübesi (önde sağ)
KX, KY = 7.6, -4.2
G.box(p["white"], (KX, KY, 1.3), (2.4, 2.0, 2.6), col=True)
G.box(p["blue"], (KX, KY, 2.7), (2.8, 2.4, 0.2), col=True)
G.box(p["brass"], (KX, KY - 1.21, 2.62), (2.82, 0.04, 0.06))
G.box(p["stone_dk"], (KX, KY, 0.1), (2.6, 2.2, 0.2), col=True)
G.flat_window(p["glass_k"], p["frame_lt"], (KX - 1.2, KY, 1.6), 1.2, 0.9, face='-X', mull=1)
G.box(p["wood_lt"], (KX - 1.4, KY, 1.05), (0.4, 1.5, 0.06), col=True)
KK.door(root, "booth_door", KX, KY - 1.0, 0.2, 0.0, p, w=0.85, h=2.1, mat=p["blue_dk"])
hook = PH.bracket(root, "kbr", (KX - 1.2, KY - 0.95, 2.35), (-1, 0, 0), p["iron"], reach=0.4)
KK.hang_lantern(an, root, "lant_b", hook, p, phase=2.0)
G.flush()
an.build()
U.finish(root, NAME, an, view=(20, 14), zoom=0.85)
