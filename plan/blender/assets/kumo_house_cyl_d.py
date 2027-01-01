"""Kumo silindir ev D (B-Ku1): iki silindir birleşik: A (r 4,0 m, 2 kat) + B (r 3,0 m, 1 kat) iç içe geçmiş.
A'nın ikinci kat kapısı B'nin çatı terasına açılır (B'nin korkuluğu A'nın içinde kalan yayda kesilir); A'nın çatısında köşk.
B kaya rafı kenarından taşar, altında ahşap kiriş + eğik payandalar. Kapı yanında fener, B terasında çamaşır, A'da flama.
Kaynak: refs/kumo/Kumogakure.png, kumogakure_koyler.png; DUNYA_PLANI §5 B-Ku1. Orijin = kaya rafı üstü, A ekseni.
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

NAME = "kumo_house_cyl_d"
K.reset()
root = K.root(NAME)
p = U.pal()
KK.lantern_mat_paper_glow(p)
an = KK.Anim(root, NAME)
G = BK.Geo(root)
RA = 4.0
BX, BY, RB = 5.4, 0.8, 3.0
EDGE = 6.4
rock = U.ledge_rock(root, p, EDGE, -7.5, -7.5, 7.5, 10.0, seed=11)
ab = math.atan2(BY, BX)
FH = 3.1
ztb_expected = FH + 0.3
ztA = U.drum_house(G, root, an, p, 0.0, 0.0, RA, 0.0, 2, extra_doors=[(ab, ztb_expected)], win_skip=[ab - 0.45, ab - 0.2, ab, ab + 0.2, ab + 0.45], name="A")
# B korkuluğu: A'nın içine düşen yay atlanır
rr = RB + 0.75 - 0.15
ins = [a for a in [2 * math.pi * i / 360 for i in range(360)] if math.hypot(BX + rr * math.cos(a), BY + rr * math.sin(a)) < RA + 0.9]
# A'ya bakan yay merkezi = ab + pi
c = ab + math.pi
half = max(U._angdist(a, c) for a in ins) + 0.05
ba = ab + math.pi
ztB = U.drum_house(G, root, an, p, BX, BY, RB, 0.0, 1, door_a=-math.pi / 2, kiosk=False, rail_skip=(c - half, c + half),
                   win_skip=[ba - 0.5, ba - 0.25, ba, ba + 0.25, ba + 0.5], name="B")
print("ZTB", ztB, ztb_expected, "half", half)
print("STRUTS", U.cantilever(root, G, p, rock, BX, BY, RB, 0.0, EDGE, n=5))
U.door_lantern(an, root, p, 0.0, 0.0, RA, -math.pi / 2, 0.0, side=1, name="lant0")
U.door_lantern(an, root, p, BX, BY, RB, -math.pi / 2, 0.0, side=1, name="lant1")
U.laundry(an, root, p, (BX + 0.6, BY - 2.6, ztB), (BX + 2.6, BY - 0.4, ztB), "ln", [(0.3, 0.6, 0.55, p["cloth_blue"]), (0.7, 0.7, 0.65, p["cloth_w"])])
U.streamer(an, root, p, "flag", (-2.4, 1.8, ztA), 3.0, p["blue"], L=2.2, w=0.4, yaw=-0.6)
G.flush()
an.build()
U.finish(root, NAME, an, view=(30, 15), zoom=0.8, ground=-10.5)
