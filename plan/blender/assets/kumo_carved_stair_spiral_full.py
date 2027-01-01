"""Kumo oyma sarmal merdiven, örnek tam tur (B-Ku3): 4 adet 90° dilim (kumo_carved_stair_spiral) iğne gövdesini sarar,
z=0'dan 23,04 m'ye çıkar. Başta zemindeki giriş sahanlığı, sonda kayadan oyulmuş üst teras + iğnenin içine açılan kapı
(eşikli taş çerçeve; iğne içindeki geçide / yukarıdaki platforma çıkar), kapı yanında duvar dirseğinde fener (salınır).
Kaynak: refs/kumo/Kumogakure.png, DUNYA_PLANI §5 K3. Orijin = iğne ekseni, merdiven başı kotu z=0.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import big_kit as BK
import _pass_helpers as PH
import _kiri_kit as KK
import _kumo_kit as U
from mathutils import Vector

NAME = "kumo_carved_stair_spiral_full"
K.reset()
root = K.root(NAME)
p = U.pal()
KK.lantern_mat_paper_glow(p)
an = KK.Anim(root, NAME)
G = BK.Geo(root)
z = 0.0; a = 0.0
for k in range(4):
    z, a = U.stair_slice(G, root, p, a, z, name="s%d" % k, seed=1)
print("TOP", z, math.degrees(a))
RC = U.S_RI - 1.2
U.crag(root, "core", U.blob_outline(0, 0, RC, RC, 40, seed=6, amp=0.04), z + 7.0, -6.0, 6, p, taper=1.08, levels=10, jag=0.25)
# giriş sahanlığı (zemin, merdiven başı önü)
G.lathe(p["krock_lt"], 0, 0, [(U.S_RI - 1.6, -1.0), (U.S_RO + 0.6, -1.0), (U.S_RO + 0.6, 0.0), (U.S_RI - 1.6, 0.0)], segs=6,
        a0=-0.25, a1=0.0, smooth=False, col=True)
# üst teras (son sahanlıktan devam) + kapı
A0, A1 = a, a + 0.55
G.lathe(p["krock"], 0, 0, [(RC - 0.3, z - 4.0), (U.S_RO + 0.55, z - 3.2), (U.S_RO + 0.55, z - 0.4), (RC - 0.3, z - 0.4)], segs=8, a0=A0, a1=A1, col=True, smooth=False)
G.lathe(p["carved"], 0, 0, [(RC - 0.3, z - 0.4), (U.S_RO, z - 0.4), (U.S_RO, z), (RC - 0.3, z)], segs=8, a0=A0, a1=A1, smooth=False, col=True)
G.lathe(p["krock"], 0, 0, [(U.S_RO, z - 0.4), (U.S_RO + 0.5, z - 0.4), (U.S_RO + 0.5, z + 1.1), (U.S_RO, z + 1.1)], segs=8, a0=A0, a1=A1 + 0.02, col=True, smooth=False)
G.lathe(p["krock"], 0, 0, [(RC - 0.4, z), (U.S_RO + 0.5, z), (U.S_RO + 0.5, z + 1.1), (RC - 0.4, z + 1.1)], segs=1, a0=A1, a1=A1 + 0.03, col=True, smooth=False)
ad = A0 + 0.33
KK.door(root, "door", RC * math.cos(ad), RC * math.sin(ad), z, ad + math.pi / 2, p, w=1.3, h=2.4, mat=p["wood"])
# kapı çevresi oyma çerçeve (kayaya gömülü kemer taşı)
dv = Vector((math.cos(ad), math.sin(ad), 0)); tv = Vector((-dv.y, dv.x, 0))
G.obox(p["carved"], dv * (RC + 0.05) + Vector((0, 0, z + 2.85)), tv, Vector((0, 0, 1)), (2.6, 0.5, 0.35))
hook = PH.bracket(root, "lbr", dv * RC + tv * 1.3 + Vector((0, 0, z + 2.6)), dv, p["iron"], reach=0.5)
KK.hang_lantern(an, root, "lant", hook, p, phase=0.3)
G.flush()
an.build()
U.finish(root, NAME, an, view=(30, 18), zoom=0.85, ground=-0.02)
