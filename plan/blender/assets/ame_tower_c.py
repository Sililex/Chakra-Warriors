"""B-A1 Ame kulesi C (kare, 2 kademe, 34 m gövde + kısa çubuk tacı ≈ 53 m) — alçak doldurma kulesi.
Kaynak: refs/ame/Amegakure.png (soldaki tıknaz kuleler: duvara asılı kutular, yan borular, kısa taç), Jiraiya_infiltrates.png.
Plan §7: K1 (6 m) kapı + balkon güney, K2 (14 m) kapı + balkon doğu (iki ayrı yöne ızgara yol bağlanır). Hareket: kafes lambalar,
tepe kablosu, saçak borusundan göle akan su. Orijin = eksen, göl z=0."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _kiri_kit as KK
import _ame_kit as AK

NAME = "ame_tower_c"
K.reset()
root = K.root(NAME)
p = AK.pal()
an = KK.Anim(root, NAME)
spec = dict(shape="sq", secs=[(5.0, 20.0), (3.8, 34.0)],
            doors=[(3, 6.0), (0, 14.0)],
            pipes=[(1, 0.0, 0.4, 1, 3), (2, -2.5, 0.3, 1, 2), (2, 2.5, 0.5, 0), (0, -2.5, 0.25, 1)],
            organ=[(2, -4.0, 0.8, 9.0, 0.36)],
            annex=[(1, -3.0, 9.0, 14.0, 2.2, 1.6), (3, 2.6, 24.0, 29.0, 1.8, 1.3)],
            spout=(3, 2.5), crown=dict(h=10.0, rods=3))
info = AK.tower(root, p, an, spec, seed=37)
AK.lake_ctx(NAME, half=30)
AK.tower_finish(root, NAME, an, info, close_aim=(0, -7.0, 8.0))
