"""Kumo silindir ev A (B-Ku1): tek katlı beyaz sıva kupa gövde (r 3,6 m), mavi bant + pirinç çember, ince metal
korkuluklu yuvarlak çatı terası + iç merdiven başı köşkü. Gövdenin ~%40'ı kaya rafının kenarından taşar; taşan kısmın
altında kayaya gömülü ahşap kirişler + uçurum yüzüne inen eğik payandalar. Kapı önünde taş eşik, kapı yanında fener,
terasta rüzgâr flaması (salınır).
Kaynak: refs/kumo/Kumogakure.png, kumogakure_koyler.png (kupa biçimli nervürlü yuvarlak yapılar, ince korkuluklu teras);
renk DUNYA_PLANI §5 B-Ku1. Orijin = kaya rafı üstü, gövde ekseni (kapı -Y'de).
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import big_kit as BK
import _kiri_kit as KK
import _kumo_kit as U
from mathutils import Vector

NAME = "kumo_house_cyl_a"
K.reset()
root = K.root(NAME)
p = U.pal()
KK.lantern_mat_paper_glow(p)
an = KK.Anim(root, NAME)
G = BK.Geo(root)

R = 3.6
EDGE = 0.9
rock = U.ledge_rock(root, p, EDGE, -9.0, -7.5, 6.5, 9.0, seed=3)
zt = U.drum_house(G, root, an, p, 0.0, 0.0, R, 0.0, 1, name="h")
n = U.cantilever(root, G, p, rock, 0.0, 0.0, R, 0.0, EDGE, n=5)
print("STRUTS", n)
U.door_lantern(an, root, p, 0.0, 0.0, R, -math.pi / 2, 0.0, side=1, name="lant")
U.streamer(an, root, p, "flag", (-2.6, 1.2, zt), 3.2, p["blue"], L=2.2, w=0.42, yaw=0.3)
G.flush()
an.build()
U.finish(root, NAME, an, view=(30, 15), zoom=0.8, ground=-9.5)
