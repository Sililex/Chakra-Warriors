"""Çalı A: yuvarlak 1,3 m yüksek, 1,8 m geniş, 4 küme. Yapı mantığı: _bush.py."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import _bush
_bush.bush("bush_a", 4, [(0, 0, 0.75, 0.62, 0.85), (0.55, 0.2, 0.55, 0.48, 0.8), (-0.5, -0.15, 0.5, 0.45, 0.8), (0.05, -0.5, 0.45, 0.42, 0.8)], cards=78)
