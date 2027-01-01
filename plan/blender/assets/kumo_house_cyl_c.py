"""Kumo silindir ev C (B-Ku1): üç katlı kademeli yapı: alt geniş kupa gövde (r 4,8 m, 2 kat) + üstünde geri çekilmiş
dar gövde (r 3,0 m, 1 kat). Üst gövdenin kapısı alt gövdenin teras halkasına açılır (korkuluklu, yürünür); en üstte
köşk + teras. Alt gövde kaya kenarından taşar, altında ahşap kiriş + payandalar. Kapılarda fener, terasta flama.
Kaynak: refs/kumo/Kumogakure.png (üst üste binmiş kupa kademeleri); DUNYA_PLANI §5 B-Ku1. Orijin = kaya rafı üstü, alt gövde ekseni.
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

NAME = "kumo_house_cyl_c"
K.reset()
root = K.root(NAME)
p = U.pal()
KK.lantern_mat_paper_glow(p)
an = KK.Anim(root, NAME)
G = BK.Geo(root)
R = 4.8
EDGE = 2.0
rock = U.ledge_rock(root, p, EDGE, -10.5, -8.5, 7.5, 10.0, seed=8)
zt = U.drum_house(G, root, an, p, 0.0, 0.0, R, 0.0, 2, kiosk=False, name="lo")
UX, UY, UR = -1.0, 0.8, 3.0
zt2 = U.drum_house(G, root, an, p, UX, UY, UR, zt, 1, name="up")
print("STRUTS", U.cantilever(root, G, p, rock, 0.0, 0.0, R, 0.0, EDGE, n=6))
U.door_lantern(an, root, p, 0.0, 0.0, R, -math.pi / 2, 0.0, side=1, name="lant0")
U.door_lantern(an, root, p, UX, UY, UR, -math.pi / 2, zt, side=-1, name="lant1")
U.streamer(an, root, p, "flag", (3.0, 2.6, zt), 3.2, p["blue"], L=2.3, w=0.42, yaw=0.9)
G.flush()
an.build()
U.finish(root, NAME, an, view=(30, 15), zoom=0.8, ground=-10.5)
