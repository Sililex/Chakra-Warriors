"""Konoha "mahalle ağacı" (02_KONOHA §6): her mahalle meydanında bir tane; kalın gövde, 7-8 m çaplı yuvarlak taç.
Kaynak: refs/konoha_kat/_sheet.jpg (köy içinde evlerin arasından taşan yuvarlak, yumru taçlı geniş yapraklı ağaçlar),
refs/konoha/_sheet.jpg sol üst (Hokage binası yanında kubbe taçlı ağaç), refs/konoha_kat/forest/_sheet.jpg (anime ağacı:
gri-kahve gövde, yüzeye yayılan kökler, birkaç büyük yuvarlak küme). Ağaç kurucusu onaylı nature_tree_broadleaf ile aynı
(_trees.broadleaf: kemikli taç, rüzgârda salınım '<ad>_loop'); meydan için dibine alçak taş oturma halkası eklenir.
Orijin = gövde dibi zemin. Kullanım: blender -b --python konoha_tree_neighbourhood.py
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import asset_kit as K
import big_kit as BK
import _prop_anim as A
import _trees

_orig = A.finish_anim


def _with_planter(root, name, rig, n, **kw):
    """Gövde dibine meydan oturma halkası (taş, içi toprak, kökler toprağın üstünde kalır). Katı."""
    G = BK.Geo(root)
    stone = K.mat("M_stone", (0.56, 0.53, 0.48))
    cap = K.mat("M_stone_cap", (0.66, 0.63, 0.58))
    soil = K.mat("M_soil", (0.36, 0.28, 0.20), rough=1.0)
    R0, R1, H = 2.3, 2.75, 0.45
    G.lathe(stone, 0, 0, [(R0, 0.0), (R1, 0.0), (R1, H), (R0, H)], segs=32, col=True)
    G.lathe(cap, 0, 0, [(R0 - 0.05, H), (R1 + 0.08, H), (R1 + 0.08, H + 0.07), (R0 - 0.05, H + 0.07)], segs=32)
    G.lathe(soil, 0, 0, [(0.0, 0.0), (R0, 0.0), (R0, H - 0.12), (0.0, H - 0.05)], segs=32)
    for k in range(16):   # derzler
        a = 2 * math.pi * k / 16
        G.seg_box(K.mat("M_stone_dark", (0.42, 0.40, 0.37)), (R1 * math.cos(a), R1 * math.sin(a), 0.02), (R1 * math.cos(a), R1 * math.sin(a), H - 0.02), 0.03, 0.02, up=(math.cos(a), math.sin(a), 0))
    G.flush()
    return _orig(root, name, rig, n, **kw)


A.finish_anim = _with_planter
_trees.broadleaf("konoha_tree_neighbourhood", seed=17, H=9.0, crown_w=8.8, trunk_r=0.55, n_clumps=9, lean=(0.2, -0.15),
                 crown_base_f=0.46, flat=0.66, clump_cards=120, top_f=0.78)
