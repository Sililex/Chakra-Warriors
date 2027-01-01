"""Kır çiçeği kümesi: 12 çiçek (beyaz / sarı / mor / pembe) + 40 ot yaprağı. Yapı mantığı: _grass.py."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import _grass
_grass.tuft("flowers", 5, 40, 0.40, 0.22, 0.38, flowers=12)
