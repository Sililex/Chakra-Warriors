"""B-A1 Ame kulesi A (kare, 3 kademe, 62 m gövde + sivri çubuk tacı ≈ 87 m).
Kaynak: refs/ame/Amegakure.png (orta kule: kare gövde, kat saçakları, parmaklıklı pencere bölmeleri, cepheye tırmanan
yeşilimsi gri boru demeti, tepede incelen kademe + iğne + anten çubukları), Jiraiya_infiltrates.png (pencerelerde küçük
ışıklar). Plan §7: K1 (6 m) ve K2 (14 m) kapı + dış balkon (ön korkulukta ızgara yolun bağlandığı açıklık), K3 kademe
damları, K4 taç. Hareket: balkon kafes lambaları salınır, tepe çubukları arası kablo sallanır, saçak yağmur borusundan göle
su akar (köpük halkası). Orijin = kule ekseni, göl yüzü z=0 (gövde göl dibine -3 m iner)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _kiri_kit as KK
import _ame_kit as AK

NAME = "ame_tower_a"
K.reset()
root = K.root(NAME)
p = AK.pal()
an = KK.Anim(root, NAME)
spec = dict(shape="sq", secs=[(7.0, 24.0), (5.5, 46.0), (4.0, 62.0)],
            doors=[(3, 6.0), (3, 14.0)],
            pipes=[(0, 0.0, 0.45, 2, 3), (0, 3.5, 0.3, 1, 2), (1, -3.5, 0.4, 2, 2), (1, 0.0, 0.25, 1), (2, 0.0, 0.55, 2, 2),
                   (2, -3.5, 0.3, 1), (3, 3.5, 0.3, 0), (1, 3.5, 0.5, 1)],
            organ=[(0, -5.6, 5.6, 13.0, 0.42)],
            annex=[(2, 3.5, 29.0, 35.0, 2.6, 1.8), (1, -2.0, 50.0, 55.0, 2.2, 1.5), (0, -3.5, 16.0, 21.0, 2.0, 1.4)],
            spout=(3, -3.5), crown=dict(h=18.0, rods=4))
info = AK.tower(root, p, an, spec, seed=11)
AK.lake_ctx(NAME, half=40)
AK.tower_finish(root, NAME, an, info, close_aim=(0, -9.0, 8.0))
