"""Çalı B: yayvan alçak (0,8 m), 2,2 m geniş, 5 küme, koyu ton (gölgeli orman zemini). Yapı mantığı: _bush.py."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import _bush
_bush.bush("bush_b", 9, [(0, 0, 0.45, 0.5, 0.7), (0.75, 0.25, 0.35, 0.42, 0.65), (-0.7, 0.3, 0.35, 0.40, 0.65), (0.3, -0.6, 0.3, 0.38, 0.65), (-0.35, -0.55, 0.32, 0.36, 0.65)], cards=62, dark=0.82)
