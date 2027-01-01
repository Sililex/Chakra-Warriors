"""Nehir kıyısı modülü: straight. Nehir -X tarafında (su yüzü z=0, akış +u yönünde), kara +X tarafında. Kesit her iki uçta
aynı -> straight / curve / beach uç uca eklenir; karşı kıyı için 180 derece döndürülmüş kopya. Kaynak: Naruto animesi
nehir kıyıları (açık turkuaz su, kıyıda ince beyaz köpük çizgisi, koyu ıslak toprak şeridi, sazlar, yosunlu kaya).
Mantık: su kıyıya gömülür (havada kenar yok), ıslak çizgi su seviyesinin hemen üstünde, sazlar su çizgisinde ve suya
eğik, çim tutamları kıyı üstünde, kayalar yarı batık. Çarpışma: zemin + kayalar (-col); su, bitki, çakıl çarpışmasız.
  blender -b --python water_river_bank_straight.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import asset_kit as K
import _water_kit as W

NAME = "water_river_bank_straight"
K.reset()
root = K.root(NAME)
M = W.Mats()
B = W.Bank("straight", seed=8)
B.build(root, M, "bank")
B.rocks(root, M, "rock", n_edge=5, n_bank=2, seed=3)
rig, t = B.plants(root, M, "plants", n_reed=9, n_tuft=26, seed=4)
W.lower_preview_ground(-2.5)
W.export_loop(root, NAME, M, closeups=(("close", (0, 10, 0.3), (-5.0, 3.0, 2.2), 35),))
