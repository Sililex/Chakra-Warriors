"""Konoha geniş yapraklı ağaç B: 9 m, ikiz gövde, geniş yayvan taç.
Kaynak ve yapı mantığı: _trees.py başı."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import _trees
_trees.broadleaf("tree_broadleaf_b", seed=11, H=9.0, crown_w=9.0, trunk_r=0.34, n_clumps=6, lean=(0.6, -0.3), twin=True, low_branch=False, crown_base_f=0.52)
