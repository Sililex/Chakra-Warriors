"""Nehir kıyısı modülü: beach. Nehir -X tarafında (su yüzü z=0, akış +u yönünde), kara +X tarafında. Kesit her iki uçta
aynı -> straight / curve / beach uç uca eklenir; karşı kıyı için 180 derece döndürülmüş kopya. Kaynak: Naruto animesi
nehir kıyıları (açık turkuaz su, kıyıda ince beyaz köpük çizgisi, koyu ıslak toprak şeridi, sazlar, yosunlu kaya).
Mantık: su kıyıya gömülür (havada kenar yok), ıslak çizgi su seviyesinin hemen üstünde, sazlar su çizgisinde ve suya
eğik, çim tutamları kıyı üstünde, kayalar yarı batık. Çarpışma: zemin + kayalar (-col); su, bitki, çakıl çarpışmasız.
  blender -b --python water_river_bank_beach.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import asset_kit as K
import _water_kit as W

NAME = "water_river_bank_beach"
K.reset()
root = K.root(NAME)
M = W.Mats()
B = W.Bank("beach", seed=5)
B.build(root, M, "bank")
B.rocks(root, M, "rock", n_edge=4, n_bank=2, n_pebble=170, seed=7)
rig, t = B.plants(root, M, "plants", n_reed=5, n_tuft=22, seed=8)
W.lower_preview_ground(-2.5)
W.export_loop(root, NAME, M, closeups=(("close", (2.0, 10, 0.2), (-5.0, 3.0, 2.5), 35),))
