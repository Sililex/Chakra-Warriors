"""Kumo silindir ev B (B-Ku1): iki katlı kupa gövde (r 4,2 m), kat bandı, iki sıra pencere, çatı terası + köşk.
Terasta su deposu: deponun çıkış borusu dirsekle köşk duvarına girer (iç tesisata bağlı). Terasta çamaşır ipi
(çamaşırlar salınır). Gövde kaya rafından ~%45 taşar; altında ahşap kiriş + eğik payandalar uçurum yüzüne gömülü.
Kaynak: refs/kumo/Kumogakure.png, kumogakure_koyler.png; DUNYA_PLANI §5 B-Ku1. Orijin = kaya rafı üstü, gövde ekseni.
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

NAME = "kumo_house_cyl_b"
K.reset()
root = K.root(NAME)
p = U.pal()
KK.lantern_mat_paper_glow(p)
an = KK.Anim(root, NAME)
G = BK.Geo(root)
R = 4.2
EDGE = 1.3
rock = U.ledge_rock(root, p, EDGE, -10.0, -8.0, 7.0, 10.0, seed=5)
zt = U.drum_house(G, root, an, p, 0.0, 0.0, R, 0.0, 2, name="h")
print("STRUTS", U.cantilever(root, G, p, rock, 0.0, 0.0, R, 0.0, EDGE, n=6))
U.door_lantern(an, root, p, 0.0, 0.0, R, -math.pi / 2, 0.0, side=-1, name="lant")
# depo + boru (köşke girer)
T = Vector((-2.3, 1.7, 0))
zb, ztk = KK.tank(root, "tank", T.x, T.y, zt, 0.7, 1.2, p, legs=0.6)
u = (-T).normalized()
s = T + u * 0.72 + Vector((0, 0, zb + 0.25))
w = T.normalized() * 0.95
KK.elbow_pipe(root, "pipe", [s - u * 0.05, (s + Vector((w.x, w.y, s.z))) / 2, Vector((w.x, w.y, s.z))], 0.07, p, mat=p["iron"])
PH.pipe(root, "pipe_collar", Vector((w.x, w.y, s.z)) - T.normalized() * 0.05, Vector((w.x, w.y, s.z)) + T.normalized() * 0.08, 0.11, p["stone_dk"], segs=10)
U.laundry(an, root, p, (0.9, -2.7, zt), (2.9, -0.7, zt), "ln", [(0.25, 0.7, 0.6, p["cloth_w"]), (0.55, 0.5, 0.45, p["cloth_blue"]), (0.8, 0.6, 0.7, p["cloth_w"])])
U.streamer(an, root, p, "flag", (-1.5, -3.2, zt), 3.0, p["blue"], L=2.0, w=0.4, yaw=2.6)
G.flush()
an.build()
U.finish(root, NAME, an, view=(30, 15), zoom=0.8, ground=-10.5)
