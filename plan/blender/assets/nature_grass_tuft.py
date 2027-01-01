"""Çim öbeği: 90 yaprak, 0,3-0,55 m, ~0,7 m çap (üçgen bütçesi 300). Yapı mantığı: _grass.py."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import _grass
_grass.tuft("grass_tuft", 3, 90, 0.35, 0.30, 0.55)
