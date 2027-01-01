"""Kiraz (sakura) ağacı, ~7 m: kısa kalın gövde, yayvan pembe taç (leaf_sakura kartları), koyu kızıl-kahve kabuk."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import _trees
_trees.broadleaf("tree_sakura", seed=21, H=7.0, crown_w=8.5, trunk_r=0.30, n_clumps=6, lean=(0.5, 0.2),
                 leaf_tex="leaf_sakura", bark_tint=(0.80, 0.66, 0.64), crown_base_f=0.40, flat=0.62, card_f=0.80, top_f=0.72, low_branch=False, hue_exp=(0.55, 1.25, 0.85))
