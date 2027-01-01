"""Çam ağacı (Konoha ormanı / Ölüm Ormanı), 17 m. Kaynak ve yapı mantığı: _trees.py."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import _trees
_trees.pine("tree_pine", seed=5, H=17.0, trunk_r=0.42)
