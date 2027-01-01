"""Konoha geniş yapraklı ağaç A: 11 m, tek gövde, yuvarlak kümeli taç (8 küme + alçak dal).
Kaynak ve yapı mantığı: _trees.py başı."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import _trees
_trees.broadleaf("tree_broadleaf_a", seed=3, H=11.0, crown_w=8.0, trunk_r=0.38, n_clumps=7, lean=(0.4, 0.2), low_branch=True)   # akademi salıncağı "low" dalına asılı
