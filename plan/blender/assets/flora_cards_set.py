"""Kartlı Konoha florası (küre / topak taç yok, bkz. _flora_cards): akçaağaç (momiji) yeşil / kızıl, sakura x2,
geniş yapraklı sokak ağacı x3 (Zelkova / kafur benzeri 10-16 m, Konoha caddeleri), kuromatsu x2, çalı x3.
Kaynak: refs/flora_real (Wikimedia Commons fotoğrafları).
Kullanım: blender -b --python flora_cards_set.py -- <maple_a|maple_b|sakura_a|sakura_b|broadleaf_a|broadleaf_b|broadleaf_c|
          pine_jp_a|pine_jp_b|shrub_a|shrub_b|shrub_c>   -> flora_<ad>.glb, tek '<ad>_loop' rüzgâr animasyonu."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import _konoha_new_kit as KN
import _konoha_land_kit as L
import _flora_cards as FC

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
V = argv[0] if argv else "maple_a"
NAME = "flora_" + V

SPEC = {
    "maple_a": ("maple_green", 11, 6.0), "maple_b": ("maple_red", 12, 5.2),
    "sakura_a": ("sakura", 21, 7.5), "sakura_b": ("sakura", 27, 6.2),
    "broadleaf_a": ("broadleaf", 31, 13.0), "broadleaf_b": ("broadleaf", 38, 15.5), "broadleaf_c": ("broadleaf", 45, 10.5),
    "pine_jp_a": ("pine_jp", 51, 8.0), "pine_jp_b": ("pine_jp", 58, 6.0),
    "shrub_a": ("shrub_box", 61, 1.2), "shrub_b": ("shrub_azalea", 62, 1.0), "shrub_c": ("shrub_maple", 63, 1.6),
}
kind, seed, h = SPEC[V]
ctx = KN.Ctx(NAME, "dark")
tris = FC.tree(ctx.root, NAME, kind, seed, base=(0, 0, 0), h=h, yaw=0.4)
print("FLORA_TRIS", NAME, tris)
big = h > 3
L.finish(ctx, anim=True, views=((20, 8), (110, 8), (0, 70)) if big else ((25, 15), (-120, 15), (0, 70)),
         closeups=[((0, 0, h * 0.55), h * 1.0, 30, 8), ((0, 0, h * 0.15), h * 0.6, -40, 20)] if big
         else [((0, 0, h * 0.5), h * 1.6, 30, 15)])
