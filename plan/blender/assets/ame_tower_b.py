"""B-A1 Ame kulesi B (silindir, 3 kademe, 96 m gövde + iğne tacı ≈ 128 m) — kümenin uzun kulesi.
Kaynak: refs/ame/Amegakure.png (sağdaki ince yuvarlak kule: silindir kademeler, saçak halkaları, dikey boru demetleri, tepede
iğne + çapraz anten kolları), Jiraiya_infiltrates.png (iğne kule silueti). Plan §7: K1 (6 m) / K2 (14 m) kapı + balkon,
K3 halka damları, K4 taç. Hareket: kafes lambalar, tepe kabloları, saçak borusundan göle akan su. Orijin = eksen, göl z=0."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _kiri_kit as KK
import _ame_kit as AK

NAME = "ame_tower_b"
K.reset()
root = K.root(NAME)
p = AK.pal()
an = KK.Anim(root, NAME)
spec = dict(shape="cyl", secs=[(6.5, 38.0), (5.2, 72.0), (3.8, 96.0)],
            doors=[(-math.pi / 2, 6.0), (-math.pi / 2, 14.0)],
            pipes=[(2 * math.pi * 3 / 15, 0.0, 0.42, 2, 2), (2 * math.pi * 6 / 15, 0.0, 0.3, 1, 2), (2 * math.pi * 8 / 15, 0.0, 0.55, 2),
                   (2 * math.pi * 13 / 15, 0.0, 0.3, 1), (2 * math.pi * 0 / 15, 0.0, 0.35, 2)],
            organ=[(math.pi, -3.0, 3.0, 11.0, 0.4)],
            annex=[(math.pi * 0.25, 0.0, 44.0, 50.0, 2.4, 1.6), (math.pi * 1.15, 0.0, 22.0, 27.0, 2.2, 1.4)],
            spout=(-math.pi / 2 - 2 * math.pi * 2 / 15, 0.0), crown=dict(h=24.0, rods=5))
info = AK.tower(root, p, an, spec, seed=23)
AK.lake_ctx(NAME, half=40)
AK.tower_finish(root, NAME, an, info, close_aim=(0, -8.0, 8.0))
